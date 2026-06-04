"""Tests for TUI module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentpulse.tui import (
    format_duration,
    format_bytes,
    format_cost,
    render_progress_bar,
    render_status_badge,
    THEMES,
    get_terminal_size,
)


def test_format_duration():
    """Duration formatting."""
    assert format_duration(30) == "30s"
    assert format_duration(90) == "1m 30s"
    assert format_duration(3700) == "1h 1m"
    assert format_duration(0) == "0s"


def test_format_bytes():
    """Byte formatting."""
    assert "KB" in format_bytes(0.5)
    assert "MB" in format_bytes(100.5)
    assert "GB" in format_bytes(2048.0)


def test_format_cost():
    """Cost formatting."""
    assert format_cost(0.001) == "$1.0m"
    assert format_cost(0.5) == "$0.50"
    assert format_cost(5.0) == "$5.0"


def test_render_progress_bar():
    """Progress bar rendering."""
    bar = render_progress_bar(50, 100, width=20)
    assert "█" in bar
    assert len(bar) > 0

    bar_empty = render_progress_bar(0, 100, width=20)
    assert len(bar_empty) > 0

    bar_full = render_progress_bar(100, 100, width=20)
    assert len(bar_full) > 0


def test_render_status_badge():
    """Status badge rendering."""
    badge = render_status_badge("running")
    assert "RUNNING" in badge

    badge = render_status_badge("idle")
    assert "IDLE" in badge

    badge = render_status_badge("blocked")
    assert "BLOCKED" in badge

    badge = render_status_badge("completed")
    assert "DONE" in badge


def test_themes():
    """Theme definitions."""
    assert len(THEMES) >= 6
    assert "default" in THEMES
    assert "dracula" in THEMES
    assert "catppuccin" in THEMES

    for name, theme in THEMES.items():
        assert "title" in theme
        assert "border" in theme
        assert "status_running" in theme


def test_terminal_size():
    """Terminal size should return positive values."""
    cols, rows = get_terminal_size()
    assert cols > 0
    assert rows > 0


if __name__ == "__main__":
    test_format_duration()
    print("✅ format_duration test passed!")
    test_format_bytes()
    print("✅ format_bytes test passed!")
    test_format_cost()
    print("✅ format_cost test passed!")
    test_render_progress_bar()
    print("✅ render_progress_bar test passed!")
    test_render_status_badge()
    print("✅ render_status_badge test passed!")
    test_themes()
    print("✅ themes test passed!")
    test_terminal_size()
    print("✅ terminal_size test passed!")
    print("\n✅ All TUI tests passed!")
