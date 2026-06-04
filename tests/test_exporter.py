"""Tests for Exporter module."""

import sys
import os
import json
import tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentpulse.exporter import ExportManager
from agentpulse.scanner import ProcessInfo
from agentpulse.agents import AgentDefinition


def _make_mock_process(pid=1234) -> ProcessInfo:
    """Create a mock ProcessInfo for testing."""
    agent_def = AgentDefinition(
        name="test-agent",
        display_name="Test Agent",
        icon="🧪",
        category="test",
        description="Test agent for unit tests",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    )
    return ProcessInfo(
        pid=pid,
        agent_name="test-agent",
        agent_def=agent_def,
        command="test-agent --verbose",
        cpu_percent=5.0,
        memory_mb=256.0,
        status="running",
        runtime_seconds=120.0,
        working_dir="/home/user/project",
        children_pids=[5678, 5679],
        open_ports=[8080, 3000],
        file_descriptors=42,
        estimated_tokens=10000,
        estimated_cost=0.1,
    )


def test_export_json():
    """JSON export should produce valid JSON."""
    with tempfile.TemporaryDirectory() as tmpdir:
        exporter = ExportManager(output_dir=tmpdir)
        proc = _make_mock_process()
        stats = {"total_agents": 1, "total_memory_mb": 256.0}

        path = exporter.export_json({1234: proc}, stats)
        assert os.path.exists(path)

        with open(path, "r") as f:
            data = json.load(f)
        assert data["summary"]["total_agents"] == 1
        assert len(data["agents"]) == 1
        assert data["agents"][0]["pid"] == 1234


def test_export_csv():
    """CSV export should produce valid CSV."""
    import csv as csv_mod

    with tempfile.TemporaryDirectory() as tmpdir:
        exporter = ExportManager(output_dir=tmpdir)
        proc = _make_mock_process()
        stats = {"total_agents": 1}

        path = exporter.export_csv({1234: proc}, stats)
        assert os.path.exists(path)

        with open(path, "r") as f:
            reader = csv_mod.reader(f)
            rows = list(reader)
        assert len(rows) >= 2  # header + data
        assert "PID" in rows[0][1]


def test_export_markdown():
    """Markdown export should produce valid Markdown."""
    with tempfile.TemporaryDirectory() as tmpdir:
        exporter = ExportManager(output_dir=tmpdir)
        proc = _make_mock_process()
        stats = {"total_agents": 1}

        path = exporter.export_markdown({1234: proc}, stats)
        assert os.path.exists(path)

        with open(path, "r") as f:
            content = f.read()
        assert "# " in content
        assert "AgentPulse" in content
        assert "Test Agent" in content


def test_export_all():
    """Export all should produce all three formats."""
    with tempfile.TemporaryDirectory() as tmpdir:
        exporter = ExportManager(output_dir=tmpdir)
        proc = _make_mock_process()
        stats = {"total_agents": 1}

        paths = exporter.export_all({1234: proc}, stats)
        assert "json" in paths
        assert "csv" in paths
        assert "markdown" in paths
        for fmt, path in paths.items():
            assert os.path.exists(path)


if __name__ == "__main__":
    test_export_json()
    print("✅ JSON export test passed!")
    test_export_csv()
    print("✅ CSV export test passed!")
    test_export_markdown()
    print("✅ Markdown export test passed!")
    test_export_all()
    print("✅ Export all test passed!")
    print("\n✅ All exporter tests passed!")
