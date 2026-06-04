"""Tests for Alert Engine module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentpulse.alerts import (
    AlertEngine, AlertRule, AlertLevel, AlertType, Alert
)
from agentpulse.scanner import ProcessInfo
from agentpulse.agents import AgentDefinition


def _make_agent_def(name="test") -> AgentDefinition:
    return AgentDefinition(
        name=name,
        display_name=f"Test {name}",
        icon="🧪",
        category="test",
    )


def _make_process(**kwargs) -> ProcessInfo:
    defaults = {
        "pid": 1000,
        "agent_name": "test",
        "agent_def": _make_agent_def(),
        "memory_mb": 512.0,
        "cpu_percent": 10.0,
        "status": "running",
        "runtime_seconds": 60.0,
        "open_ports": [],
        "children_pids": [],
        "estimated_tokens": 5000,
        "estimated_cost": 0.05,
    }
    defaults.update(kwargs)
    return ProcessInfo(**defaults)


def test_default_rules():
    """Alert engine should have default rules."""
    engine = AlertEngine()
    assert len(engine.rules) >= 5


def test_high_memory_alert():
    """Should trigger high memory alert."""
    engine = AlertEngine()
    proc = _make_process(memory_mb=3000.0)  # Above 2048 threshold

    alerts = engine.check_process(proc)
    assert len(alerts) >= 1
    assert any(a.rule.alert_type == AlertType.HIGH_MEMORY for a in alerts)


def test_no_alert_for_normal():
    """Should not trigger alerts for normal values."""
    engine = AlertEngine()
    proc = _make_process(memory_mb=256.0, cpu_percent=5.0)

    alerts = engine.check_process(proc)
    # Only long_runtime might trigger at 60s if threshold is low enough
    memory_alerts = [a for a in alerts if a.rule.alert_type == AlertType.HIGH_MEMORY]
    assert len(memory_alerts) == 0


def test_custom_rule():
    """Should support custom alert rules."""
    engine = AlertEngine()

    custom_rule = AlertRule(
        name="Custom Test Rule",
        alert_type=AlertType.CUSTOM,
        level=AlertLevel.INFO,
        custom_check=lambda p: p.memory_mb > 100,
        custom_message="Memory exceeds 100MB",
    )
    engine.add_rule(custom_rule)

    proc = _make_process(memory_mb=200.0)
    alerts = engine.check_process(proc)

    custom_alerts = [a for a in alerts if a.rule.name == "Custom Test Rule"]
    assert len(custom_alerts) == 1


def test_remove_rule():
    """Should be able to remove rules."""
    engine = AlertEngine()
    initial_count = len(engine.rules)
    engine.remove_rule("High Memory Usage")
    assert len(engine.rules) == initial_count - 1


def test_enable_disable_rule():
    """Should be able to enable/disable rules."""
    engine = AlertEngine()
    engine.disable_rule("High Memory Usage")

    proc = _make_process(memory_mb=3000.0)  # Between 2048 and 4096
    alerts = engine.check_process(proc)
    # Only "High Memory Usage" rule should match (not "Critical" at 4096)
    memory_alerts = [a for a in alerts if a.rule.name == "High Memory Usage"]
    assert len(memory_alerts) == 0

    engine.enable_rule("High Memory Usage")
    alerts = engine.check_process(proc)
    memory_alerts = [a for a in alerts if a.rule.name == "High Memory Usage"]
    assert len(memory_alerts) >= 1


def test_alert_summary():
    """Should generate correct summary."""
    engine = AlertEngine()
    summary = engine.get_summary()
    assert "total_active" in summary
    assert "info" in summary
    assert "warning" in summary
    assert "critical" in summary


def test_resolve_alert():
    """Should be able to resolve alerts."""
    engine = AlertEngine()
    proc = _make_process(memory_mb=3000.0)  # Only triggers "High Memory Usage"
    engine.check_process(proc)

    active = engine.get_active_alerts()
    assert len(active) >= 1

    engine.resolve_alert(proc.pid, "High Memory Usage")
    active = engine.get_active_alerts()
    memory_alerts = [a for a in active if a.rule.name == "High Memory Usage"]
    assert len(memory_alerts) == 0


if __name__ == "__main__":
    test_default_rules()
    print("✅ Default rules test passed!")
    test_high_memory_alert()
    print("✅ High memory alert test passed!")
    test_no_alert_for_normal()
    print("✅ No alert for normal test passed!")
    test_custom_rule()
    print("✅ Custom rule test passed!")
    test_remove_rule()
    print("✅ Remove rule test passed!")
    test_enable_disable_rule()
    print("✅ Enable/disable rule test passed!")
    test_alert_summary()
    print("✅ Alert summary test passed!")
    test_resolve_alert()
    print("✅ Resolve alert test passed!")
    print("\n✅ All alert engine tests passed!")
