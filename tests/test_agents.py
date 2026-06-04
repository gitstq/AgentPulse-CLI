"""Tests for Agent Registry module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentpulse.agents import (
    AGENT_REGISTRY,
    get_agent_by_name,
    get_all_agents,
    get_agents_by_category,
    get_categories,
)


def test_registry_not_empty():
    """Registry should have at least 20 agents."""
    assert len(AGENT_REGISTRY) >= 20, f"Expected >= 20 agents, got {len(AGENT_REGISTRY)}"


def test_get_agent_by_name():
    """Should retrieve known agents by name."""
    claude = get_agent_by_name("claude-code")
    assert claude is not None
    assert claude.display_name == "Claude Code"
    assert claude.icon == "🟣"

    cursor = get_agent_by_name("cursor")
    assert cursor is not None
    assert cursor.display_name == "Cursor"

    unknown = get_agent_by_name("nonexistent-agent")
    assert unknown is None


def test_get_all_agents():
    """Should return all agents."""
    agents = get_all_agents()
    assert len(agents) == len(AGENT_REGISTRY)
    assert all(hasattr(a, 'name') for a in agents)


def test_get_agents_by_category():
    """Should filter agents by category."""
    github_agents = get_agents_by_category("github")
    assert len(github_agents) >= 2
    assert all(a.category == "github" for a in github_agents)

    editor_agents = get_agents_by_category("editor")
    assert len(editor_agents) >= 2


def test_get_categories():
    """Should return unique categories."""
    cats = get_categories()
    assert len(cats) >= 5
    assert "github" in cats
    assert "editor" in cats
    assert "open-source" in cats


def test_agent_definitions_complete():
    """All agents should have required fields."""
    for name, agent in AGENT_REGISTRY.items():
        assert agent.name == name
        assert agent.display_name
        assert agent.icon
        assert agent.category
        assert agent.chars_per_token > 0
        assert agent.cost_per_million_tokens >= 0


if __name__ == "__main__":
    test_registry_not_empty()
    test_get_agent_by_name()
    test_get_all_agents()
    test_get_agents_by_category()
    test_get_categories()
    test_agent_definitions_complete()
    print("✅ All agent registry tests passed!")
