"""
Exporter - Multi-format export for agent monitoring data.
Supports JSON, CSV, and Markdown export formats.
"""

import json
import csv
import os
import time
from typing import Dict, List, Any, Optional
from datetime import datetime

from .scanner import ProcessInfo


class ExportManager:
    """Manages multi-format export of agent monitoring data."""

    def __init__(self, output_dir: str = "."):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def _generate_filename(self, extension: str) -> str:
        """Generate timestamped filename."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self.output_dir, f"agentpulse_{timestamp}.{extension}")

    def export_json(
        self,
        processes: Dict[int, ProcessInfo],
        stats: Dict[str, float],
        filepath: Optional[str] = None,
    ) -> str:
        """Export monitoring data as JSON."""
        if filepath is None:
            filepath = self._generate_filename("json")

        data = {
            "timestamp": datetime.now().isoformat(),
            "summary": stats,
            "agents": [],
        }

        for proc in processes.values():
            agent_data = {
                "pid": proc.pid,
                "agent_name": proc.agent_name,
                "agent_display_name": proc.agent_def.display_name,
                "agent_icon": proc.agent_def.icon,
                "category": proc.agent_def.category,
                "status": proc.status,
                "command": proc.command,
                "memory_mb": proc.memory_mb,
                "cpu_percent": proc.cpu_percent,
                "runtime_seconds": proc.runtime_seconds,
                "working_dir": proc.working_dir,
                "children_pids": proc.children_pids,
                "open_ports": proc.open_ports,
                "file_descriptors": proc.file_descriptors,
                "estimated_tokens": proc.estimated_tokens,
                "estimated_cost_usd": proc.estimated_cost,
            }
            data["agents"].append(agent_data)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return filepath

    def export_csv(
        self,
        processes: Dict[int, ProcessInfo],
        stats: Dict[str, float],
        filepath: Optional[str] = None,
    ) -> str:
        """Export monitoring data as CSV."""
        if filepath is None:
            filepath = self._generate_filename("csv")

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Timestamp",
                "PID",
                "Agent Name",
                "Display Name",
                "Category",
                "Status",
                "Memory (MB)",
                "CPU (%)",
                "Runtime (s)",
                "Working Directory",
                "Children Count",
                "Open Ports",
                "File Descriptors",
                "Est. Tokens",
                "Est. Cost (USD)",
                "Command",
            ])

            timestamp = datetime.now().isoformat()
            for proc in processes.values():
                writer.writerow([
                    timestamp,
                    proc.pid,
                    proc.agent_name,
                    proc.agent_def.display_name,
                    proc.agent_def.category,
                    proc.status,
                    proc.memory_mb,
                    proc.cpu_percent,
                    proc.runtime_seconds,
                    proc.working_dir,
                    len(proc.children_pids),
                    ",".join(str(p) for p in proc.open_ports),
                    proc.file_descriptors,
                    proc.estimated_tokens,
                    proc.estimated_cost,
                    proc.command,
                ])

        return filepath

    def export_markdown(
        self,
        processes: Dict[int, ProcessInfo],
        stats: Dict[str, float],
        filepath: Optional[str] = None,
    ) -> str:
        """Export monitoring data as Markdown report."""
        if filepath is None:
            filepath = self._generate_filename("md")

        lines = []
        lines.append(f"# 🦞 AgentPulse-CLI Monitoring Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # Summary section
        lines.append("## 📊 Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Active Agents | {int(stats.get('total_agents', 0))} |")
        lines.append(f"| Total Memory | {stats.get('total_memory_mb', 0):.1f} MB |")
        lines.append(f"| Est. Tokens | {int(stats.get('total_estimated_tokens', 0)):,} |")
        lines.append(f"| Est. Cost | ${stats.get('total_estimated_cost_usd', 0):.4f} |")
        lines.append(f"| Open Ports | {int(stats.get('total_open_ports', 0))} |")
        lines.append(f"| Child Processes | {int(stats.get('total_children', 0))} |")
        lines.append("")

        # Agent details section
        if processes:
            lines.append("## 🤖 Active Agents")
            lines.append("")
            lines.append("| Agent | PID | Status | Memory | Tokens | Cost | Runtime |")
            lines.append("|-------|-----|--------|--------|--------|------|---------|")

            proc_list = sorted(
                processes.values(),
                key=lambda p: (0 if p.status == "running" else 1, -p.memory_mb),
            )

            for proc in proc_list:
                status_icon = {
                    "running": "🟢",
                    "idle": "🟡",
                    "blocked": "🔴",
                    "completed": "⚪",
                }.get(proc.status, "⚪")

                runtime_str = f"{proc.runtime_seconds:.0f}s"
                if proc.runtime_seconds >= 60:
                    m = int(proc.runtime_seconds // 60)
                    s = int(proc.runtime_seconds % 60)
                    runtime_str = f"{m}m {s}s"

                lines.append(
                    f"| {proc.agent_def.icon} {proc.agent_def.display_name} "
                    f"| {proc.pid} "
                    f"| {status_icon} {proc.status} "
                    f"| {proc.memory_mb:.1f} MB "
                    f"| {proc.estimated_tokens:,} "
                    f"| ${proc.estimated_cost:.4f} "
                    f"| {runtime_str} |"
                )
            lines.append("")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return filepath

    def export_all(
        self,
        processes: Dict[int, ProcessInfo],
        stats: Dict[str, float],
    ) -> Dict[str, str]:
        """Export in all formats."""
        return {
            "json": self.export_json(processes, stats),
            "csv": self.export_csv(processes, stats),
            "markdown": self.export_markdown(processes, stats),
        }
