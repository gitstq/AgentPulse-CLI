"""
Process Scanner - Discovers and monitors AI coding agent processes.
Cross-platform process scanning with zero external dependencies.
"""

import os
import time
import signal
import platform
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .agents import AGENT_REGISTRY, AgentDefinition


@dataclass
class ProcessInfo:
    """Information about a discovered agent process."""
    pid: int
    agent_name: str
    agent_def: AgentDefinition
    command: str = ""
    cpu_percent: float = 0.0
    memory_mb: float = 0.0
    status: str = "running"  # running, idle, blocked, completed
    start_time: float = 0.0
    runtime_seconds: float = 0.0
    working_dir: str = ""
    terminal: str = ""
    children_pids: List[int] = field(default_factory=list)
    open_ports: List[int] = field(default_factory=list)
    file_descriptors: int = 0
    estimated_tokens: int = 0
    estimated_cost: float = 0.0


class ProcessScanner:
    """Cross-platform process scanner for AI coding agents."""

    def __init__(self):
        self.system = platform.system()
        self._cache: Dict[int, ProcessInfo] = {}
        self._cache_time: float = 0.0
        self._cache_ttl: float = 2.0  # Cache TTL in seconds

    def _parse_proc_stat(self, stat_line: str) -> Tuple[str, str, int, int, int, int, int]:
        """Parse a line from /proc/[pid]/stat."""
        parts = stat_line.split()
        if len(parts) < 22:
            return ("", "", 0, 0, 0, 0, 0)
        # comm is in parentheses, may contain spaces
        comm_start = stat_line.index('(') + 1
        comm_end = stat_line.index(')')
        comm = stat_line[comm_start:comm_end]
        state = parts[2]
        ppid = int(parts[3])
        utime = int(parts[13])
        stime = int(parts[14])
        starttime = int(parts[21])
        return (comm, state, ppid, utime, stime, starttime, 0)

    def _get_proc_cmdline(self, pid: int) -> str:
        """Read /proc/[pid]/cmdline."""
        try:
            with open(f"/proc/{pid}/cmdline", "r", errors="replace") as f:
                return f.read().replace("\x00", " ").strip()
        except (OSError, IOError):
            return ""

    def _get_proc_cwd(self, pid: int) -> str:
        """Read /proc/[pid]/cwd symlink."""
        try:
            return os.readlink(f"/proc/{pid}/cwd")
        except (OSError, IOError):
            return ""

    def _get_proc_statm(self, pid: int) -> int:
        """Read /proc/[pid]/statm for memory info (in pages)."""
        try:
            with open(f"/proc/{pid}/statm", "r") as f:
                parts = f.read().split()
                if parts:
                    page_size = os.sysconf("SC_PAGE_SIZE")
                    return int(parts[1]) * page_size  # RSS in bytes
        except (OSError, IOError):
            return 0
        return 0

    def _get_proc_fd_count(self, pid: int) -> int:
        """Count open file descriptors for a process."""
        try:
            return len(os.listdir(f"/proc/{pid}/fd"))
        except (OSError, IOError):
            return 0

    def _get_proc_net_ports(self, pid: int) -> List[int]:
        """Get network ports opened by a process."""
        ports = []
        try:
            fd_dir = f"/proc/{pid}/fd"
            for fd in os.listdir(fd_dir):
                try:
                    link = os.readlink(os.path.join(fd_dir, fd))
                    if "socket:" in link:
                        inode = link.split("[")[1].rstrip("]")
                        # Check TCP/UDP for this inode
                        for proto in ["tcp", "tcp6", "udp", "udp6"]:
                            try:
                                with open(f"/proc/net/{proto}", "r") as f:
                                    for line in f:
                                        if inode in line:
                                            parts = line.split()
                                            if len(parts) >= 2:
                                                addr_port = parts[1]
                                                if ":" in addr_port:
                                                    port = int(addr_port.split(":")[-1], 16)
                                                    if port > 1024:
                                                        ports.append(port)
                            except (OSError, IOError):
                                pass
                except (OSError, IOError):
                    pass
        except (OSError, IOError):
            pass
        return ports

    def _get_uptime_ticks(self) -> float:
        """Get system uptime in clock ticks."""
        try:
            with open("/proc/uptime", "r") as f:
                uptime_sec = float(f.read().split()[0])
                hz = os.sysconf("SC_CLK_TCK")
                return uptime_sec * hz
        except (OSError, IOError):
            return 0.0

    def _get_children(self, pid: int) -> List[int]:
        """Get child process IDs."""
        children = []
        try:
            for entry in os.listdir("/proc"):
                if not entry.isdigit():
                    continue
                try:
                    with open(f"/proc/{entry}/stat", "r") as f:
                        parts = f.read().split()
                        if len(parts) >= 4 and int(parts[3]) == pid:
                            children.append(int(entry))
                except (OSError, IOError, ValueError):
                    pass
        except (OSError, IOError):
            pass
        return children

    def _identify_agent(self, cmdline: str, comm: str) -> Optional[AgentDefinition]:
        """Identify which agent a process belongs to."""
        cmdline_lower = cmdline.lower()
        comm_lower = comm.lower()

        for agent_def in AGENT_REGISTRY.values():
            # Check CLI patterns first (most specific)
            for pattern in agent_def.cli_patterns:
                if pattern.lower() in cmdline_lower:
                    return agent_def
            # Check process patterns
            for pattern in agent_def.process_patterns:
                if pattern.lower() in cmdline_lower or pattern.lower() in comm_lower:
                    return agent_def

        return None

    def scan_processes(self) -> Dict[int, ProcessInfo]:
        """Scan all processes and identify AI coding agents."""
        if self.system == "Linux":
            return self._scan_linux()
        elif self.system == "Darwin":
            return self._scan_macos()
        elif self.system == "Windows":
            return self._scan_windows()
        return {}

    def _scan_linux(self) -> Dict[int, ProcessInfo]:
        """Scan processes on Linux using /proc filesystem."""
        now = time.time()
        if now - self._cache_time < self._cache_ttl and self._cache:
            return self._cache

        results: Dict[int, ProcessInfo] = {}
        uptime_ticks = self._get_uptime_ticks()
        hz = os.sysconf("SC_CLK_TCK")

        try:
            for entry in os.listdir("/proc"):
                if not entry.isdigit():
                    continue
                pid = int(entry)
                try:
                    # Read process stat
                    with open(f"/proc/{pid}/stat", "r", errors="replace") as f:
                        stat_line = f.read()

                    comm, state, ppid, utime, stime, starttime, _ = self._parse_proc_stat(stat_line)
                    cmdline = self._get_proc_cmdline(pid)

                    if not cmdline:
                        continue

                    # Identify agent
                    agent_def = self._identify_agent(cmdline, comm)
                    if agent_def is None:
                        continue

                    # Gather process info
                    memory_bytes = self._get_proc_statm(pid)
                    memory_mb = memory_bytes / (1024 * 1024)
                    cwd = self._get_proc_cwd(pid)
                    fd_count = self._get_proc_fd_count(pid)
                    children = self._get_children(pid)
                    ports = self._get_proc_net_ports(pid)

                    # Calculate runtime
                    if uptime_ticks > 0 and starttime > 0:
                        elapsed_ticks = uptime_ticks - starttime
                        runtime_seconds = elapsed_ticks / hz
                    else:
                        runtime_seconds = 0.0

                    # Determine status
                    status = "running"
                    if state == "S":
                        status = "idle"
                    elif state == "T":
                        status = "blocked"
                    elif state == "Z":
                        status = "completed"

                    # Estimate tokens and cost
                    total_cpu_time = (utime + stime) / hz
                    estimated_chars = int(total_cpu_time * 1000)  # rough estimation
                    estimated_tokens = int(estimated_chars / agent_def.chars_per_token)
                    estimated_cost = (estimated_tokens / 1_000_000) * agent_def.cost_per_million_tokens

                    proc_info = ProcessInfo(
                        pid=pid,
                        agent_name=agent_def.name,
                        agent_def=agent_def,
                        command=cmdline[:200],
                        memory_mb=round(memory_mb, 1),
                        status=status,
                        start_time=starttime / hz if hz > 0 else 0,
                        runtime_seconds=round(runtime_seconds, 1),
                        working_dir=cwd,
                        children_pids=children,
                        open_ports=ports,
                        file_descriptors=fd_count,
                        estimated_tokens=estimated_tokens,
                        estimated_cost=round(estimated_cost, 4),
                    )
                    results[pid] = proc_info

                except (OSError, IOError, ValueError, IndexError):
                    continue
        except (OSError, IOError):
            pass

        self._cache = results
        self._cache_time = now
        return results

    def _scan_macos(self) -> Dict[int, ProcessInfo]:
        """Scan processes on macOS using ps command."""
        import subprocess
        results: Dict[int, ProcessInfo] = {}

        try:
            # Get all process info via ps
            output = subprocess.check_output(
                ["ps", "aux"],
                text=True,
                timeout=10,
            )
            lines = output.strip().split("\n")[1:]  # Skip header

            for line in lines:
                parts = line.split(None, 10)
                if len(parts) < 11:
                    continue

                user, pid_str, cpu_pct, mem_pct, vsz, rss, tty, stat, start, time_str, cmd = parts
                pid = int(pid_str)

                agent_def = self._identify_agent(cmd, "")
                if agent_def is None:
                    continue

                try:
                    # Get working directory
                    cwd_result = subprocess.check_output(
                        ["lsof", "-p", str(pid), "-Fn", "-a"],
                        text=True,
                        timeout=5,
                        stderr=subprocess.DEVNULL,
                    )
                    cwd = ""
                    for cwd_line in cwd_result.split("\n"):
                        if cwd_line.startswith("n/"):
                            cwd = cwd_line[1:]
                            break
                except (subprocess.SubprocessError, OSError):
                    cwd = ""

                # Parse runtime
                runtime_seconds = self._parse_time_str(time_str)

                status = "running"
                if "S" in stat:
                    status = "idle"
                elif "T" in stat:
                    status = "blocked"
                elif "Z" in stat:
                    status = "completed"

                memory_mb = float(rss) / 1024.0

                proc_info = ProcessInfo(
                    pid=pid,
                    agent_name=agent_def.name,
                    agent_def=agent_def,
                    command=cmd[:200],
                    cpu_percent=float(cpu_pct),
                    memory_mb=round(memory_mb, 1),
                    status=status,
                    runtime_seconds=runtime_seconds,
                    working_dir=cwd,
                )
                results[pid] = proc_info

        except (subprocess.SubprocessError, OSError):
            pass

        return results

    def _scan_windows(self) -> Dict[int, ProcessInfo]:
        """Scan processes on Windows using tasklist."""
        import subprocess
        results: Dict[int, ProcessInfo] = {}

        try:
            output = subprocess.check_output(
                ["tasklist", "/FO", "CSV", "/NH"],
                text=True,
                timeout=10,
            )
            for line in output.strip().split("\n"):
                parts = line.strip().strip('"').split('","')
                if len(parts) < 5:
                    continue

                name, pid_str, session, mem_str, _ = parts
                pid = int(pid_str)

                agent_def = self._identify_agent(name, "")
                if agent_def is None:
                    continue

                mem_mb = 0.0
                try:
                    mem_mb = float(mem_str.replace(",", "").replace(" K", "")) / 1024.0
                except ValueError:
                    pass

                proc_info = ProcessInfo(
                    pid=pid,
                    agent_name=agent_def.name,
                    agent_def=agent_def,
                    command=name,
                    memory_mb=round(mem_mb, 1),
                    status="running",
                )
                results[pid] = proc_info

        except (subprocess.SubprocessError, OSError):
            pass

        return results

    @staticmethod
    def _parse_time_str(time_str: str) -> float:
        """Parse time string like '1:23.45' or '12:34:56' to seconds."""
        parts = time_str.split(":")
        try:
            if len(parts) == 3:
                h, m, s = parts
                return int(h) * 3600 + int(m) * 60 + float(s)
            elif len(parts) == 2:
                m, s = parts
                return int(m) * 60 + float(s)
        except ValueError:
            pass
        return 0.0

    def get_agent_summary(self) -> Dict[str, List[ProcessInfo]]:
        """Group discovered agents by name."""
        processes = self.scan_processes()
        summary: Dict[str, List[ProcessInfo]] = {}
        for proc in processes.values():
            if proc.agent_name not in summary:
                summary[proc.agent_name] = []
            summary[proc.agent_name].append(proc)
        return summary

    def get_total_stats(self) -> Dict[str, float]:
        """Get aggregate statistics across all agents."""
        processes = self.scan_processes()
        total_memory = sum(p.memory_mb for p in processes.values())
        total_tokens = sum(p.estimated_tokens for p in processes.values())
        total_cost = sum(p.estimated_cost for p in processes.values())
        total_children = sum(len(p.children_pids) for p in processes.values())
        total_ports = sum(len(p.open_ports) for p in processes.values())

        return {
            "total_agents": len(processes),
            "total_memory_mb": round(total_memory, 1),
            "total_estimated_tokens": total_tokens,
            "total_estimated_cost_usd": round(total_cost, 4),
            "total_children": total_children,
            "total_open_ports": total_ports,
        }
