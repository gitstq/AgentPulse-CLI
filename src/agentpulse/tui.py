"""
TUI Dashboard - Terminal User Interface for real-time agent monitoring.
Zero external dependencies, uses ANSI escape codes for rendering.
"""

import os
import sys
import time
import signal
import threading
import platform
from typing import Dict, List, Optional, Tuple

from .agents import AgentDefinition
from .scanner import ProcessScanner, ProcessInfo


# ANSI Color Codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"

    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"

    # Bright foreground colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"
    BG_GRAY = "\033[100m"


# Theme definitions
THEMES = {
    "default": {
        "title": Colors.BRIGHT_CYAN + Colors.BOLD,
        "header": Colors.BRIGHT_WHITE + Colors.BOLD,
        "border": Colors.BRIGHT_BLUE,
        "status_running": Colors.BRIGHT_GREEN,
        "status_idle": Colors.BRIGHT_YELLOW,
        "status_blocked": Colors.BRIGHT_RED,
        "status_completed": Colors.GRAY,
        "value": Colors.BRIGHT_WHITE,
        "label": Colors.CYAN,
        "highlight": Colors.BRIGHT_MAGENTA + Colors.BOLD,
        "progress_bg": Colors.BG_GRAY,
        "progress_fg": Colors.BRIGHT_GREEN,
        "progress_warn": Colors.BRIGHT_YELLOW,
        "progress_crit": Colors.BRIGHT_RED,
        "cost": Colors.BRIGHT_YELLOW,
        "memory": Colors.BRIGHT_CYAN,
        "time": Colors.BRIGHT_BLUE,
        "port": Colors.BRIGHT_MAGENTA,
    },
    "catppuccin": {
        "title": Colors.BRIGHT_BLUE + Colors.BOLD,
        "header": Colors.BRIGHT_WHITE + Colors.BOLD,
        "border": Colors.MAGENTA,
        "status_running": Colors.BRIGHT_GREEN,
        "status_idle": Colors.BRIGHT_YELLOW,
        "status_blocked": Colors.BRIGHT_RED,
        "status_completed": Colors.GRAY,
        "value": Colors.WHITE,
        "label": Colors.BRIGHT_BLUE,
        "highlight": Colors.BRIGHT_MAGENTA + Colors.BOLD,
        "progress_bg": Colors.BG_GRAY,
        "progress_fg": Colors.BRIGHT_GREEN,
        "progress_warn": Colors.BRIGHT_YELLOW,
        "progress_crit": Colors.BRIGHT_RED,
        "cost": Colors.BRIGHT_YELLOW,
        "memory": Colors.BRIGHT_CYAN,
        "time": Colors.BRIGHT_BLUE,
        "port": Colors.BRIGHT_MAGENTA,
    },
    "gruvbox": {
        "title": Colors.BRIGHT_YELLOW + Colors.BOLD,
        "header": Colors.BRIGHT_WHITE + Colors.BOLD,
        "border": Colors.BRIGHT_YELLOW,
        "status_running": Colors.BRIGHT_GREEN,
        "status_idle": Colors.BRIGHT_YELLOW,
        "status_blocked": Colors.BRIGHT_RED,
        "status_completed": Colors.GRAY,
        "value": Colors.WHITE,
        "label": Colors.BRIGHT_YELLOW,
        "highlight": Colors.BRIGHT_RED + Colors.BOLD,
        "progress_bg": Colors.BG_GRAY,
        "progress_fg": Colors.BRIGHT_GREEN,
        "progress_warn": Colors.BRIGHT_YELLOW,
        "progress_crit": Colors.BRIGHT_RED,
        "cost": Colors.BRIGHT_YELLOW,
        "memory": Colors.BRIGHT_CYAN,
        "time": Colors.BRIGHT_BLUE,
        "port": Colors.BRIGHT_MAGENTA,
    },
    "tokyo-night": {
        "title": Colors.BRIGHT_MAGENTA + Colors.BOLD,
        "header": Colors.BRIGHT_WHITE + Colors.BOLD,
        "border": Colors.BRIGHT_MAGENTA,
        "status_running": Colors.BRIGHT_GREEN,
        "status_idle": Colors.BRIGHT_YELLOW,
        "status_blocked": Colors.BRIGHT_RED,
        "status_completed": Colors.GRAY,
        "value": Colors.WHITE,
        "label": Colors.BRIGHT_MAGENTA,
        "highlight": Colors.BRIGHT_CYAN + Colors.BOLD,
        "progress_bg": Colors.BG_GRAY,
        "progress_fg": Colors.BRIGHT_GREEN,
        "progress_warn": Colors.BRIGHT_YELLOW,
        "progress_crit": Colors.BRIGHT_RED,
        "cost": Colors.BRIGHT_YELLOW,
        "memory": Colors.BRIGHT_CYAN,
        "time": Colors.BRIGHT_BLUE,
        "port": Colors.BRIGHT_MAGENTA,
    },
    "dracula": {
        "title": Colors.BRIGHT_GREEN + Colors.BOLD,
        "header": Colors.BRIGHT_WHITE + Colors.BOLD,
        "border": Colors.BRIGHT_GREEN,
        "status_running": Colors.BRIGHT_GREEN,
        "status_idle": Colors.BRIGHT_YELLOW,
        "status_blocked": Colors.BRIGHT_RED,
        "status_completed": Colors.GRAY,
        "value": Colors.WHITE,
        "label": Colors.BRIGHT_GREEN,
        "highlight": Colors.BRIGHT_CYAN + Colors.BOLD,
        "progress_bg": Colors.BG_GRAY,
        "progress_fg": Colors.BRIGHT_GREEN,
        "progress_warn": Colors.BRIGHT_YELLOW,
        "progress_crit": Colors.BRIGHT_RED,
        "cost": Colors.BRIGHT_YELLOW,
        "memory": Colors.BRIGHT_CYAN,
        "time": Colors.BRIGHT_BLUE,
        "port": Colors.BRIGHT_MAGENTA,
    },
    "nord": {
        "title": Colors.BRIGHT_CYAN + Colors.BOLD,
        "header": Colors.BRIGHT_WHITE + Colors.BOLD,
        "border": Colors.BRIGHT_CYAN,
        "status_running": Colors.BRIGHT_GREEN,
        "status_idle": Colors.BRIGHT_YELLOW,
        "status_blocked": Colors.BRIGHT_RED,
        "status_completed": Colors.GRAY,
        "value": Colors.WHITE,
        "label": Colors.BRIGHT_CYAN,
        "highlight": Colors.BRIGHT_MAGENTA + Colors.BOLD,
        "progress_bg": Colors.BG_GRAY,
        "progress_fg": Colors.BRIGHT_GREEN,
        "progress_warn": Colors.BRIGHT_YELLOW,
        "progress_crit": Colors.BRIGHT_RED,
        "cost": Colors.BRIGHT_YELLOW,
        "memory": Colors.BRIGHT_CYAN,
        "time": Colors.BRIGHT_BLUE,
        "port": Colors.BRIGHT_MAGENTA,
    },
}


def get_terminal_size() -> Tuple[int, int]:
    """Get terminal dimensions (width, height)."""
    try:
        cols, rows = os.get_terminal_size()
        return cols, rows
    except OSError:
        return 80, 24


def clear_screen():
    """Clear the terminal screen."""
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def move_cursor(row: int, col: int):
    """Move cursor to specific position."""
    sys.stdout.write(f"\033[{row};{col}H")
    sys.stdout.flush()


def hide_cursor():
    """Hide terminal cursor."""
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor():
    """Show terminal cursor."""
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def format_duration(seconds: float) -> str:
    """Format seconds into human-readable duration."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        m = int(seconds // 60)
        s = int(seconds % 60)
        return f"{m}m {s}s"
    else:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        return f"{h}h {m}m"


def format_bytes(mb: float) -> str:
    """Format memory in MB to human-readable string."""
    if mb < 1:
        return f"{mb * 1024:.0f}KB"
    elif mb < 1024:
        return f"{mb:.1f}MB"
    else:
        return f"{mb / 1024:.1f}GB"


def format_cost(cost: float) -> str:
    """Format cost in USD."""
    if cost < 0.01:
        return f"${cost * 1000:.1f}m"
    elif cost < 1:
        return f"${cost:.2f}"
    else:
        return f"${cost:.1f}"


def render_progress_bar(value: float, max_value: float, width: int = 20, theme: dict = None) -> str:
    """Render a progress bar with ANSI colors."""
    if theme is None:
        theme = THEMES["default"]

    if max_value <= 0:
        ratio = 0
    else:
        ratio = min(value / max_value, 1.0)

    filled = int(ratio * width)
    empty = width - filled

    # Choose color based on ratio
    if ratio < 0.6:
        fg = theme["progress_fg"]
    elif ratio < 0.85:
        fg = theme["progress_warn"]
    else:
        fg = theme["progress_crit"]

    bar = f"{theme['progress_bg']}{' ' * width}{Colors.RESET}"
    if filled > 0:
        bar = f"{fg}{'█' * filled}{theme['progress_bg']}{' ' * empty}{Colors.RESET}"

    return bar


def render_status_badge(status: str, theme: dict = None) -> str:
    """Render a status badge with color."""
    if theme is None:
        theme = THEMES["default"]

    status_map = {
        "running": (theme["status_running"], "● RUNNING"),
        "idle": (theme["status_idle"], "◐ IDLE"),
        "blocked": (theme["status_blocked"], "■ BLOCKED"),
        "completed": (theme["status_completed"], "✓ DONE"),
    }

    color, text = status_map.get(status, (Colors.WHITE, status.upper()))
    return f"{color}{text}{Colors.RESET}"


class Dashboard:
    """Real-time TUI dashboard for agent monitoring."""

    def __init__(self, theme_name: str = "default", refresh_interval: float = 2.0):
        self.scanner = ProcessScanner()
        self.theme_name = theme_name
        self.theme = THEMES.get(theme_name, THEMES["default"])
        self.refresh_interval = refresh_interval
        self._running = False
        self._selected_index = 0
        self._scroll_offset = 0
        self._show_details = False
        self._detail_pid: Optional[int] = None
        self._last_update: float = 0
        self._processes: Dict[int, ProcessInfo] = {}
        self._stats: Dict[str, float] = {}
        self._alerts: List[str] = []

    def _update_data(self):
        """Refresh process data."""
        self._processes = self.scanner.scan_processes()
        self._stats = self.scanner.get_total_stats()
        self._check_alerts()
        self._last_update = time.time()

    def _check_alerts(self):
        """Check for alert conditions."""
        self._alerts = []

        for proc in self._processes.values():
            # High memory usage alert (>2GB)
            if proc.memory_mb > 2048:
                self._alerts.append(
                    f"⚠ {proc.agent_def.display_name} (PID:{proc.pid}) "
                    f"high memory: {format_bytes(proc.memory_mb)}"
                )
            # Many open ports alert
            if len(proc.open_ports) > 10:
                self._alerts.append(
                    f"⚠ {proc.agent_def.display_name} (PID:{proc.pid}) "
                    f"many open ports: {len(proc.open_ports)}"
                )
            # Many child processes alert
            if len(proc.children_pids) > 20:
                self._alerts.append(
                    f"⚠ {proc.agent_def.display_name} (PID:{proc.pid}) "
                    f"many child processes: {len(proc.children_pids)}"
                )

    def _render_header(self, width: int) -> str:
        """Render dashboard header."""
        t = self.theme
        lines = []

        # Title line
        title = f"  🦞 AgentPulse-CLI — AI Coding Agent Monitor"
        lines.append(f"{t['title']}{title}{Colors.RESET}")
        lines.append("")

        # Stats bar
        stats_parts = [
            f"{t['label']}Agents:{Colors.RESET} {t['value']}{self._stats.get('total_agents', 0)}{Colors.RESET}",
            f"{t['label']}Memory:{Colors.RESET} {t['memory']}{format_bytes(self._stats.get('total_memory_mb', 0))}{Colors.RESET}",
            f"{t['label']}Tokens:{Colors.RESET} {t['value']}{self._stats.get('total_estimated_tokens', 0):,}{Colors.RESET}",
            f"{t['label']}Cost:{Colors.RESET} {t['cost']}{format_cost(self._stats.get('total_estimated_cost_usd', 0))}{Colors.RESET}",
            f"{t['label']}Ports:{Colors.RESET} {t['port']}{int(self._stats.get('total_open_ports', 0))}{Colors.RESET}",
        ]
        stats_line = "  ".join(stats_parts)
        lines.append(f"  {stats_line}")

        # Separator
        lines.append(f"  {t['border']}{'─' * (width - 4)}{Colors.RESET}")
        return lines

    def _render_agent_list(self, width: int, height: int) -> List[str]:
        """Render the agent list panel."""
        t = self.theme
        lines = []

        # Column header
        header = (
            f"  {t['header']}{'STATUS':<14}{'AGENT':<20}{'PID':>6}{'MEM':>8}"
            f"{'TOKENS':>12}{'COST':>8}{'RUNTIME':>10}{'PORTS':>6}{Colors.RESET}"
        )
        lines.append(header)
        lines.append(f"  {t['border']}{'─' * (width - 4)}{Colors.RESET}")

        proc_list = list(self._processes.values())
        # Sort: running first, then by memory
        proc_list.sort(key=lambda p: (0 if p.status == "running" else 1, -p.memory_mb))

        # Calculate visible area
        max_visible = height - 15  # Reserve space for header/footer
        start = self._scroll_offset
        end = min(start + max_visible, len(proc_list))

        for i in range(start, end):
            proc = proc_list[i]
            is_selected = (i == self._selected_index)
            marker = f"{t['highlight']}▸{Colors.RESET} " if is_selected else "  "

            status_badge = render_status_badge(proc.status, t)
            name = f"{t['value']}{proc.agent_def.icon} {proc.agent_def.display_name[:16]}{Colors.RESET}"
            pid = f"{t['value']}{proc.pid:>6}{Colors.RESET}"
            mem = f"{t['memory']}{format_bytes(proc.memory_mb):>8}{Colors.RESET}"
            tokens = f"{t['value']}{proc.estimated_tokens:>12,}{Colors.RESET}"
            cost = f"{t['cost']}{format_cost(proc.estimated_cost):>8}{Colors.RESET}"
            runtime = f"{t['time']}{format_duration(proc.runtime_seconds):>10}{Colors.RESET}"
            ports = f"{t['port']}{len(proc.open_ports):>6}{Colors.RESET}"

            line = f"{marker}{status_badge:<14}{name:<20}{pid}{mem}{tokens}{cost}{runtime}{ports}"
            lines.append(line)

        # Scroll indicator
        if len(proc_list) > max_visible:
            scroll_info = f"  {t['label']}[{start + 1}-{end}/{len(proc_list)}] ↑↓ scroll{Colors.RESET}"
            lines.append(scroll_info)

        return lines

    def _render_detail_panel(self, proc: ProcessInfo, width: int) -> List[str]:
        """Render detailed info for a selected process."""
        t = self.theme
        lines = []

        lines.append("")
        lines.append(f"  {t['highlight']}═══ {proc.agent_def.icon} {proc.agent_def.display_name} Detail ═══{Colors.RESET}")
        lines.append("")
        lines.append(f"  {t['label']}Process ID:{Colors.RESET}    {t['value']}{proc.pid}{Colors.RESET}")
        lines.append(f"  {t['label']}Status:{Colors.RESET}        {render_status_badge(proc.status, t)}")
        lines.append(f"  {t['label']}Runtime:{Colors.RESET}       {t['time']}{format_duration(proc.runtime_seconds)}{Colors.RESET}")
        lines.append(f"  {t['label']}Memory:{Colors.RESET}        {t['memory']}{format_bytes(proc.memory_mb)}{Colors.RESET}")
        lines.append(f"  {t['label']}Est. Tokens:{Colors.RESET}   {t['value']}{proc.estimated_tokens:,}{Colors.RESET}")
        lines.append(f"  {t['label']}Est. Cost:{Colors.RESET}     {t['cost']}{format_cost(proc.estimated_cost)}{Colors.RESET}")
        lines.append(f"  {t['label']}Children:{Colors.RESET}       {t['value']}{len(proc.children_pids)}{Colors.RESET}")
        lines.append(f"  {t['label']}Open Ports:{Colors.RESET}     {t['port']}{', '.join(str(p) for p in proc.open_ports[:5])}{'...' if len(proc.open_ports) > 5 else ''}{Colors.RESET}")
        lines.append(f"  {t['label']}File Descs:{Colors.RESET}    {t['value']}{proc.file_descriptors}{Colors.RESET}")

        if proc.working_dir:
            cwd_display = proc.working_dir if len(proc.working_dir) < width - 20 else "..." + proc.working_dir[-(width - 23):]
            lines.append(f"  {t['label']}Working Dir:{Colors.RESET}   {t['value']}{cwd_display}{Colors.RESET}")

        if proc.command:
            cmd_display = proc.command if len(proc.command) < width - 20 else "..." + proc.command[-(width - 23):]
            lines.append(f"  {t['label']}Command:{Colors.RESET}       {t['dim']}{cmd_display}{Colors.RESET}")

        # Memory usage bar
        lines.append("")
        mem_bar = render_progress_bar(proc.memory_mb, 4096, width=30, theme=t)
        lines.append(f"  {t['label']}Memory Usage:{Colors.RESET}  {mem_bar} {t['memory']}{format_bytes(proc.memory_mb)}{Colors.RESET}")

        return lines

    def _render_alerts(self, width: int) -> List[str]:
        """Render alert panel."""
        t = self.theme
        lines = []

        if self._alerts:
            lines.append(f"  {t['border']}{'─' * (width - 4)}{Colors.RESET}")
            for alert in self._alerts[:3]:  # Max 3 alerts
                lines.append(f"  {Colors.BRIGHT_YELLOW}{alert}{Colors.RESET}")

        return lines

    def _render_footer(self, width: int) -> str:
        """Render dashboard footer."""
        t = self.theme
        controls = (
            f"{t['label']}↑↓{Colors.RESET} Navigate  "
            f"{t['label']}Enter{Colors.RESET} Details  "
            f"{t['label']}q{Colors.RESET} Quit  "
            f"{t['label']}r{Colors.RESET} Refresh  "
            f"{t['label']}t{Colors.RESET} Theme  "
            f"{t['label']}e{Colors.RESET} Export"
        )
        return f"  {controls}"

    def render(self):
        """Render the full dashboard."""
        clear_screen()
        width, height = get_terminal_size()

        all_lines = []

        # Header
        all_lines.extend(self._render_header(width))

        # Agent list
        all_lines.extend(self._render_agent_list(width, height))

        # Detail panel if selected
        proc_list = list(self._processes.values())
        proc_list.sort(key=lambda p: (0 if p.status == "running" else 1, -p.memory_mb))

        if self._show_details and proc_list:
            idx = min(self._selected_index, len(proc_list) - 1)
            all_lines.extend(self._render_detail_panel(proc_list[idx], width))

        # Alerts
        all_lines.extend(self._render_alerts(width))

        # Footer
        all_lines.append("")
        all_lines.append(self._render_footer(width))

        # Theme indicator
        all_lines.append(
            f"  {Colors.DIM}Theme: {self.theme_name} | "
            f"Updated: {time.strftime('%H:%M:%S')} | "
            f"Refresh: {self.refresh_interval}s{Colors.RESET}"
        )

        # Print all lines (respect terminal height)
        output = "\n".join(all_lines[:height])
        sys.stdout.write(output)
        sys.stdout.flush()

    def handle_key(self, key: str):
        """Handle keyboard input."""
        proc_list = list(self._processes.values())
        proc_list.sort(key=lambda p: (0 if p.status == "running" else 1, -p.memory_mb))

        if key == "q" or key == "\x03":  # q or Ctrl+C
            self._running = False
        elif key == "r":
            self._update_data()
        elif key == "\x1b[A" or key == "k":  # Up arrow or k
            if self._selected_index > 0:
                self._selected_index -= 1
                if self._selected_index < self._scroll_offset:
                    self._scroll_offset = self._selected_index
        elif key == "\x1b[B" or key == "j":  # Down arrow or j
            if self._selected_index < len(proc_list) - 1:
                self._selected_index += 1
                _, height = get_terminal_size()
                max_visible = height - 15
                if self._selected_index >= self._scroll_offset + max_visible:
                    self._scroll_offset = self._selected_index - max_visible + 1
        elif key == "\r" or key == "\n":  # Enter
            self._show_details = not self._show_details
        elif key == "t":
            # Cycle theme
            theme_names = list(THEMES.keys())
            idx = theme_names.index(self.theme_name) if self.theme_name in theme_names else 0
            self.theme_name = theme_names[(idx + 1) % len(theme_names)]
            self.theme = THEMES[self.theme_name]
        elif key == "e":
            self._export_snapshot()

    def _export_snapshot(self):
        """Export current snapshot to file."""
        from .exporter import ExportManager
        exporter = ExportManager()
        path = exporter.export_json(self._processes, self._stats)
        # Brief flash message
        _, height = get_terminal_size()
        move_cursor(height - 1, 0)
        sys.stdout.write(f"  {Colors.BRIGHT_GREEN}✓ Snapshot exported to {path}{Colors.RESET}    ")
        sys.stdout.flush()

    def run(self):
        """Run the dashboard main loop."""
        self._running = True

        # Set up signal handlers
        original_sigint = signal.getsignal(signal.SIGINT)
        signal.signal(signal.SIGINT, lambda s, f: setattr(self, '_running', False))

        # Check if terminal supports interaction
        if not sys.stdin.isatty():
            # Non-interactive mode: just print and exit
            self._update_data()
            self.render()
            show_cursor()
            return

        hide_cursor()

        try:
            # Set stdin to non-blocking on Unix
            if platform.system() != "Windows":
                import tty
                import termios
                old_settings = termios.tcgetattr(sys.stdin)
                tty.setraw(sys.stdin)

            while self._running:
                self._update_data()
                self.render()

                # Wait for input with timeout
                if platform.system() != "Windows":
                    import select
                    ready, _, _ = select.select([sys.stdin], [], [], self.refresh_interval)
                    if ready:
                        key = sys.stdin.read(1)
                        if key == "\x1b":  # Escape sequence
                            key2 = sys.stdin.read(1) if select.select([sys.stdin], [], [], 0.1)[0] else ""
                            key3 = sys.stdin.read(1) if select.select([sys.stdin], [], [], 0.1)[0] else ""
                            if key2 == "[":
                                key = f"\x1b[{key3}"
                            else:
                                key = "\x1b"
                        self.handle_key(key)
                else:
                    time.sleep(self.refresh_interval)

        except Exception:
            pass
        finally:
            show_cursor()
            if platform.system() != "Windows":
                try:
                    import termios
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                except Exception:
                    pass
            signal.signal(signal.SIGINT, original_sigint)

        # Final render on exit
        clear_screen()
        print(f"\n  🦞 AgentPulse-CLI — Session ended. {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
