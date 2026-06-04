"""
Alert Engine - Anomaly detection and custom alert rules for agent monitoring.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable
from enum import Enum

from .scanner import ProcessInfo


class AlertLevel(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertType(Enum):
    """Types of alerts."""
    HIGH_MEMORY = "high_memory"
    HIGH_CPU = "high_cpu"
    MANY_PORTS = "many_ports"
    MANY_CHILDREN = "many_children"
    LONG_RUNTIME = "long_runtime"
    HIGH_COST = "high_cost"
    ORPHAN_PORTS = "orphan_ports"
    CUSTOM = "custom"


@dataclass
class AlertRule:
    """Definition of an alert rule."""
    name: str
    alert_type: AlertType
    level: AlertLevel = AlertLevel.WARNING
    enabled: bool = True
    # Thresholds
    memory_mb_threshold: float = 2048.0
    cpu_percent_threshold: float = 90.0
    port_count_threshold: int = 10
    children_count_threshold: int = 20
    runtime_threshold: float = 3600.0  # 1 hour
    cost_threshold: float = 1.0  # $1
    # Custom check function
    custom_check: Optional[Callable[[ProcessInfo], bool]] = None
    custom_message: Optional[str] = None


@dataclass
class Alert:
    """An active alert instance."""
    rule: AlertRule
    agent_name: str
    pid: int
    message: str
    level: AlertLevel
    timestamp: float = field(default_factory=time.time)
    resolved: bool = False


class AlertEngine:
    """Monitors agent processes and generates alerts based on rules."""

    def __init__(self):
        self.rules: List[AlertRule] = []
        self.active_alerts: List[Alert] = []
        self.alert_history: List[Alert] = []
        self._setup_default_rules()

    def _setup_default_rules(self):
        """Set up default alert rules."""
        self.rules = [
            AlertRule(
                name="High Memory Usage",
                alert_type=AlertType.HIGH_MEMORY,
                level=AlertLevel.WARNING,
                memory_mb_threshold=2048.0,
            ),
            AlertRule(
                name="Critical Memory Usage",
                alert_type=AlertType.HIGH_MEMORY,
                level=AlertLevel.CRITICAL,
                memory_mb_threshold=4096.0,
            ),
            AlertRule(
                name="High CPU Usage",
                alert_type=AlertType.HIGH_CPU,
                level=AlertLevel.WARNING,
                cpu_percent_threshold=90.0,
            ),
            AlertRule(
                name="Excessive Open Ports",
                alert_type=AlertType.MANY_PORTS,
                level=AlertLevel.WARNING,
                port_count_threshold=10,
            ),
            AlertRule(
                name="Excessive Child Processes",
                alert_type=AlertType.MANY_CHILDREN,
                level=AlertLevel.WARNING,
                children_count_threshold=20,
            ),
            AlertRule(
                name="Long Runtime",
                alert_type=AlertType.LONG_RUNTIME,
                level=AlertLevel.INFO,
                runtime_threshold=3600.0,
            ),
            AlertRule(
                name="High Estimated Cost",
                alert_type=AlertType.HIGH_COST,
                level=AlertLevel.WARNING,
                cost_threshold=1.0,
            ),
        ]

    def add_rule(self, rule: AlertRule):
        """Add a custom alert rule."""
        self.rules.append(rule)

    def remove_rule(self, name: str):
        """Remove an alert rule by name."""
        self.rules = [r for r in self.rules if r.name != name]

    def enable_rule(self, name: str):
        """Enable an alert rule."""
        for rule in self.rules:
            if rule.name == name:
                rule.enabled = True

    def disable_rule(self, name: str):
        """Disable an alert rule."""
        for rule in self.rules:
            if rule.name == name:
                rule.enabled = False

    def check_process(self, proc: ProcessInfo) -> List[Alert]:
        """Check a process against all enabled rules."""
        new_alerts = []

        for rule in self.rules:
            if not rule.enabled:
                continue

            triggered = False
            message = ""

            if rule.alert_type == AlertType.HIGH_MEMORY:
                if proc.memory_mb >= rule.memory_mb_threshold:
                    triggered = True
                    message = (
                        f"{proc.agent_def.display_name} (PID:{proc.pid}) "
                        f"memory usage {proc.memory_mb:.0f}MB "
                        f"exceeds threshold {rule.memory_mb_threshold:.0f}MB"
                    )

            elif rule.alert_type == AlertType.HIGH_CPU:
                if proc.cpu_percent >= rule.cpu_percent_threshold:
                    triggered = True
                    message = (
                        f"{proc.agent_def.display_name} (PID:{proc.pid}) "
                        f"CPU usage {proc.cpu_percent:.0f}% "
                        f"exceeds threshold {rule.cpu_percent_threshold:.0f}%"
                    )

            elif rule.alert_type == AlertType.MANY_PORTS:
                if len(proc.open_ports) >= rule.port_count_threshold:
                    triggered = True
                    message = (
                        f"{proc.agent_def.display_name} (PID:{proc.pid}) "
                        f"has {len(proc.open_ports)} open ports "
                        f"(threshold: {rule.port_count_threshold})"
                    )

            elif rule.alert_type == AlertType.MANY_CHILDREN:
                if len(proc.children_pids) >= rule.children_count_threshold:
                    triggered = True
                    message = (
                        f"{proc.agent_def.display_name} (PID:{proc.pid}) "
                        f"has {len(proc.children_pids)} child processes "
                        f"(threshold: {rule.children_count_threshold})"
                    )

            elif rule.alert_type == AlertType.LONG_RUNTIME:
                if proc.runtime_seconds >= rule.runtime_threshold:
                    hours = proc.runtime_seconds / 3600
                    triggered = True
                    message = (
                        f"{proc.agent_def.display_name} (PID:{proc.pid}) "
                        f"running for {hours:.1f}h "
                        f"(threshold: {rule.runtime_threshold / 3600:.1f}h)"
                    )

            elif rule.alert_type == AlertType.HIGH_COST:
                if proc.estimated_cost >= rule.cost_threshold:
                    triggered = True
                    message = (
                        f"{proc.agent_def.display_name} (PID:{proc.pid}) "
                        f"estimated cost ${proc.estimated_cost:.2f} "
                        f"exceeds threshold ${rule.cost_threshold:.2f}"
                    )

            elif rule.alert_type == AlertType.CUSTOM:
                if rule.custom_check and rule.custom_check(proc):
                    triggered = True
                    message = rule.custom_message or f"Custom alert for {proc.agent_def.display_name}"

            if triggered:
                # Check if this alert already exists (avoid duplicates)
                is_duplicate = any(
                    a.rule.name == rule.name
                    and a.pid == proc.pid
                    and not a.resolved
                    for a in self.active_alerts
                )
                if not is_duplicate:
                    alert = Alert(
                        rule=rule,
                        agent_name=proc.agent_name,
                        pid=proc.pid,
                        message=message,
                        level=rule.level,
                    )
                    new_alerts.append(alert)
                    self.active_alerts.append(alert)
                    self.alert_history.append(alert)

        return new_alerts

    def check_all(self, processes: Dict[int, ProcessInfo]) -> List[Alert]:
        """Check all processes against rules."""
        all_new_alerts = []
        active_pids = set(processes.keys())

        # Resolve alerts for processes that no longer exist
        for alert in self.active_alerts:
            if alert.pid not in active_pids and not alert.resolved:
                alert.resolved = True

        # Check each active process
        for proc in processes.values():
            new_alerts = self.check_process(proc)
            all_new_alerts.extend(new_alerts)

        return all_new_alerts

    def get_active_alerts(self) -> List[Alert]:
        """Get all unresolved active alerts."""
        return [a for a in self.active_alerts if not a.resolved]

    def get_alerts_by_level(self, level: AlertLevel) -> List[Alert]:
        """Get alerts filtered by severity level."""
        return [a for a in self.active_alerts if a.level == level and not a.resolved]

    def resolve_alert(self, pid: int, rule_name: str):
        """Manually resolve an alert."""
        for alert in self.active_alerts:
            if alert.pid == pid and alert.rule.name == rule_name:
                alert.resolved = True

    def clear_resolved(self):
        """Remove all resolved alerts from active list."""
        self.active_alerts = [a for a in self.active_alerts if not a.resolved]

    def get_summary(self) -> Dict[str, int]:
        """Get alert summary counts."""
        active = self.get_active_alerts()
        return {
            "total_active": len(active),
            "info": len([a for a in active if a.level == AlertLevel.INFO]),
            "warning": len([a for a in active if a.level == AlertLevel.WARNING]),
            "critical": len([a for a in active if a.level == AlertLevel.CRITICAL]),
            "total_history": len(self.alert_history),
        }
