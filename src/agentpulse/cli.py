"""
CLI Entry Point - Command-line interface for AgentPulse-CLI.
"""

import sys
import os
import argparse
import platform
import signal

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from agentpulse import __version__
from agentpulse.scanner import ProcessScanner
from agentpulse.agents import AGENT_REGISTRY, get_all_agents, get_categories
from agentpulse.tui import Dashboard, THEMES, clear_screen, Colors
from agentpulse.exporter import ExportManager
from agentpulse.alerts import AlertEngine, AlertLevel


def cmd_version(args):
    """Show version information."""
    print(f"🦞 AgentPulse-CLI v{__version__}")
    print(f"   Python {platform.python_version()} on {platform.system()} {platform.release()}")
    print(f"   Zero Dependencies | Cross-Platform")


def cmd_list(args):
    """List all supported agent types."""
    agents = get_all_agents()
    categories = get_categories()

    print(f"\n🦞 AgentPulse-CLI — Supported AI Coding Agents ({len(agents)} types)\n")

    for cat in categories:
        cat_agents = [a for a in agents if a.category == cat]
        cat_label = cat.upper()
        print(f"  {Colors.BRIGHT_CYAN}━━ {cat_label} ({len(cat_agents)}) ━━{Colors.RESET}")
        for agent in cat_agents:
            cost_str = f"${agent.cost_per_million_tokens:.0f}/M tokens" if agent.cost_per_million_tokens > 0 else "Free/Self-hosted"
            print(f"    {agent.icon} {agent.display_name:<22} {Colors.DIM}{cost_str}{Colors.RESET}")
        print()

    print(f"  {Colors.DIM}Total: {len(agents)} agent types across {len(categories)} categories{Colors.RESET}\n")


def cmd_scan(args):
    """Scan and display current agent processes."""
    scanner = ProcessScanner()
    processes = scanner.scan_processes()
    stats = scanner.get_total_stats()

    if not processes:
        print(f"\n  🦞 AgentPulse-CLI — No AI coding agents detected.\n")
        if args.verbose:
            print(f"  {Colors.DIM}Tip: Make sure your AI coding agent is running.{Colors.RESET}\n")
        return

    print(f"\n🦞 AgentPulse-CLI — Agent Scan Results\n")
    print(f"  {Colors.BRIGHT_CYAN}Summary{Colors.RESET}")
    print(f"  {'─' * 40}")
    print(f"  Active Agents:  {Colors.BRIGHT_WHITE}{stats['total_agents']}{Colors.RESET}")
    print(f"  Total Memory:   {Colors.BRIGHT_CYAN}{stats['total_memory_mb']:.1f} MB{Colors.RESET}")
    print(f"  Est. Tokens:    {Colors.BRIGHT_WHITE}{stats['total_estimated_tokens']:,}{Colors.RESET}")
    print(f"  Est. Cost:      {Colors.BRIGHT_YELLOW}${stats['total_estimated_cost_usd']:.4f}{Colors.RESET}")
    print(f"  Open Ports:     {Colors.BRIGHT_MAGENTA}{int(stats['total_open_ports'])}{Colors.RESET}")
    print()

    print(f"  {Colors.BRIGHT_CYAN}Active Processes{Colors.RESET}")
    print(f"  {'─' * 80}")

    proc_list = sorted(
        processes.values(),
        key=lambda p: (0 if p.status == "running" else 1, -p.memory_mb),
    )

    for proc in proc_list:
        status_icon = {
            "running": f"{Colors.BRIGHT_GREEN}●{Colors.RESET}",
            "idle": f"{Colors.BRIGHT_YELLOW}◐{Colors.RESET}",
            "blocked": f"{Colors.BRIGHT_RED}■{Colors.RESET}",
            "completed": f"{Colors.GRAY}✓{Colors.RESET}",
        }.get(proc.status, "●")

        runtime = f"{proc.runtime_seconds:.0f}s"
        if proc.runtime_seconds >= 60:
            m = int(proc.runtime_seconds // 60)
            s = int(proc.runtime_seconds % 60)
            runtime = f"{m}m {s}s"

        print(
            f"  {status_icon} {proc.agent_def.icon} {proc.agent_def.display_name:<18} "
            f"PID:{proc.pid:<6} "
            f"MEM:{proc.memory_mb:>8.1f}MB "
            f"Tokens:{proc.estimated_tokens:>10,} "
            f"Cost:${proc.estimated_cost:.4f} "
            f"Time:{runtime:>8}"
        )

        if args.verbose:
            if proc.working_dir:
                print(f"    {Colors.DIM}  Working Dir: {proc.working_dir}{Colors.RESET}")
            if proc.open_ports:
                print(f"    {Colors.DIM}  Open Ports:  {', '.join(str(p) for p in proc.open_ports)}{Colors.RESET}")
            if proc.children_pids:
                print(f"    {Colors.DIM}  Children:    {len(proc.children_pids)} processes{Colors.RESET}")

    print()


def cmd_export(args):
    """Export monitoring data to file."""
    scanner = ProcessScanner()
    processes = scanner.scan_processes()
    stats = scanner.get_total_stats()

    exporter = ExportManager(output_dir=args.output)
    fmt = args.format.lower()

    if fmt == "json":
        path = exporter.export_json(processes, stats, args.file)
    elif fmt == "csv":
        path = exporter.export_csv(processes, stats, args.file)
    elif fmt == "markdown" or fmt == "md":
        path = exporter.export_markdown(processes, stats, args.file)
    elif fmt == "all":
        paths = exporter.export_all(processes, stats)
        for fmt_name, filepath in paths.items():
            print(f"  {Colors.BRIGHT_GREEN}✓{Colors.RESET} {fmt_name}: {filepath}")
        return
    else:
        print(f"  {Colors.BRIGHT_RED}✗{Colors.RESET} Unknown format: {fmt}")
        print(f"  Supported formats: json, csv, markdown, all")
        return

    print(f"\n  {Colors.BRIGHT_GREEN}✓{Colors.RESET} Exported to: {path}\n")


def cmd_monitor(args):
    """Launch the TUI monitoring dashboard."""
    theme = args.theme if args.theme in THEMES else "default"
    refresh = args.refresh

    dashboard = Dashboard(theme_name=theme, refresh_interval=refresh)
    dashboard.run()


def cmd_alerts(args):
    """Show and manage alerts."""
    scanner = ProcessScanner()
    processes = scanner.scan_processes()

    engine = AlertEngine()
    engine.check_all(processes)

    active = engine.get_active_alerts()
    summary = engine.get_summary()

    print(f"\n🦞 AgentPulse-CLI — Alert Summary\n")
    print(f"  {Colors.BRIGHT_CYAN}{'─' * 40}{Colors.RESET}")
    print(f"  Active Alerts:  {Colors.BRIGHT_WHITE}{summary['total_active']}{Colors.RESET}")
    print(f"  Info:           {Colors.BRIGHT_BLUE}{summary['info']}{Colors.RESET}")
    print(f"  Warning:        {Colors.BRIGHT_YELLOW}{summary['warning']}{Colors.RESET}")
    print(f"  Critical:       {Colors.BRIGHT_RED}{summary['critical']}{Colors.RESET}")
    print(f"  History Total:  {Colors.DIM}{summary['total_history']}{Colors.RESET}")
    print()

    if active:
        for alert in active:
            level_icon = {
                AlertLevel.INFO: f"{Colors.BRIGHT_BLUE}ℹ{Colors.RESET}",
                AlertLevel.WARNING: f"{Colors.BRIGHT_YELLOW}⚠{Colors.RESET}",
                AlertLevel.CRITICAL: f"{Colors.BRIGHT_RED}✖{Colors.RESET}",
            }.get(alert.level, "●")

            time_str = time.strftime("%H:%M:%S", time.localtime(alert.timestamp))
            print(f"  {level_icon} [{time_str}] {alert.message}")
    else:
        print(f"  {Colors.BRIGHT_GREEN}✓ No active alerts{Colors.RESET}")

    print()


def cmd_themes(args):
    """List available themes."""
    print(f"\n🦞 AgentPulse-CLI — Available Themes\n")
    for name in THEMES:
        print(f"  {Colors.BRIGHT_CYAN}•{Colors.RESET} {name}")
    print(f"\n  {Colors.DIM}Usage: agentpulse monitor --theme <name>{Colors.RESET}\n")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="agentpulse",
        description="🦞 AgentPulse-CLI — Lightweight Terminal AI Coding Agent Session Intelligent Monitoring Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  agentpulse scan              Scan for active AI coding agents
  agentpulse scan -v           Scan with verbose details
  agentpulse monitor            Launch TUI monitoring dashboard
  agentpulse monitor -t dracula  Monitor with Dracula theme
  agentpulse export -f json     Export data as JSON
  agentpulse export -f all      Export in all formats
  agentpulse list               List all supported agent types
  agentpulse alerts             Show active alerts
  agentpulse themes             List available themes
  agentpulse version            Show version info
        """,
    )

    parser.add_argument("-v", "--version", action="store_true", help="Show version and exit")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # scan command
    scan_parser = subparsers.add_parser("scan", help="Scan for active AI coding agents")
    scan_parser.add_argument("-v", "--verbose", action="store_true", help="Show verbose details")

    # monitor command
    monitor_parser = subparsers.add_parser("monitor", help="Launch TUI monitoring dashboard")
    monitor_parser.add_argument(
        "-t", "--theme",
        default="default",
        help="TUI theme (default, catppuccin, gruvbox, tokyo-night, dracula, nord)",
    )
    monitor_parser.add_argument(
        "-r", "--refresh",
        type=float,
        default=2.0,
        help="Refresh interval in seconds (default: 2.0)",
    )

    # export command
    export_parser = subparsers.add_parser("export", help="Export monitoring data")
    export_parser.add_argument(
        "-f", "--format",
        default="json",
        help="Export format: json, csv, markdown, all (default: json)",
    )
    export_parser.add_argument(
        "-o", "--output",
        default=".",
        help="Output directory (default: current directory)",
    )
    export_parser.add_argument(
        "--file",
        default=None,
        help="Specific output file path",
    )

    # list command
    subparsers.add_parser("list", help="List all supported agent types")

    # alerts command
    subparsers.add_parser("alerts", help="Show active alerts")

    # themes command
    subparsers.add_parser("themes", help="List available themes")

    # version command
    subparsers.add_parser("version", help="Show version information")

    args = parser.parse_args()

    if args.version or args.command == "version":
        cmd_version(args)
    elif args.command == "scan":
        cmd_scan(args)
    elif args.command == "monitor":
        cmd_monitor(args)
    elif args.command == "export":
        cmd_export(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "alerts":
        cmd_alerts(args)
    elif args.command == "themes":
        cmd_themes(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
