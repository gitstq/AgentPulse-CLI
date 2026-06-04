"""
Agent Registry - Defines supported AI coding agents with detection patterns.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class AgentDefinition:
    """Definition of a supported AI coding agent."""
    name: str
    display_name: str
    process_patterns: List[str] = field(default_factory=list)
    window_title_patterns: List[str] = field(default_factory=list)
    cli_patterns: List[str] = field(default_factory=list)
    icon: str = "🤖"
    category: str = "general"
    description: str = ""
    # Token estimation factors (chars per token approximation)
    chars_per_token: float = 4.0
    # Default cost per 1M tokens (USD) - input/output average
    cost_per_million_tokens: float = 0.0


# Complete registry of 20+ supported AI coding agents
AGENT_REGISTRY: Dict[str, AgentDefinition] = {
    "claude-code": AgentDefinition(
        name="claude-code",
        display_name="Claude Code",
        process_patterns=["claude", "claude-code", "claude_desktop"],
        window_title_patterns=["Claude", "claude-code"],
        cli_patterns=["claude"],
        icon="🟣",
        category="anthropic",
        description="Anthropic Claude Code CLI agent",
        chars_per_token=3.5,
        cost_per_million_tokens=15.0,
    ),
    "cursor": AgentDefinition(
        name="cursor",
        display_name="Cursor",
        process_patterns=["Cursor", "cursor"],
        window_title_patterns=["Cursor"],
        cli_patterns=["cursor"],
        icon="📝",
        category="editor",
        description="Cursor AI-powered code editor",
        chars_per_token=4.0,
        cost_per_million_tokens=20.0,
    ),
    "copilot-cli": AgentDefinition(
        name="copilot-cli",
        display_name="GitHub Copilot CLI",
        process_patterns=["gh copilot", "github-copilot-cli"],
        window_title_patterns=["Copilot"],
        cli_patterns=["gh copilot"],
        icon="🐙",
        category="github",
        description="GitHub Copilot command-line interface",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "copilot-chat": AgentDefinition(
        name="copilot-chat",
        display_name="GitHub Copilot Chat",
        process_patterns=["copilot-chat"],
        window_title_patterns=["Copilot Chat"],
        cli_patterns=["copilot-chat"],
        icon="💬",
        category="github",
        description="GitHub Copilot Chat in VS Code",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "aider": AgentDefinition(
        name="aider",
        display_name="Aider",
        process_patterns=["aider"],
        window_title_patterns=["aider"],
        cli_patterns=["aider"],
        icon="🦙",
        category="open-source",
        description="Aider AI pair programming in terminal",
        chars_per_token=4.0,
        cost_per_million_tokens=5.0,
    ),
    "continue": AgentDefinition(
        name="continue",
        display_name="Continue",
        process_patterns=["continue"],
        window_title_patterns=["Continue"],
        cli_patterns=["continue"],
        icon="⚡",
        category="open-source",
        description="Continue open-source AI code assistant",
        chars_per_token=4.0,
        cost_per_million_tokens=5.0,
    ),
    "codex-cli": AgentDefinition(
        name="codex-cli",
        display_name="Codex CLI",
        process_patterns=["codex", "codex-cli"],
        window_title_patterns=["Codex"],
        cli_patterns=["codex"],
        icon="🔵",
        category="openai",
        description="OpenAI Codex CLI agent",
        chars_per_token=3.5,
        cost_per_million_tokens=30.0,
    ),
    "cline": AgentDefinition(
        name="cline",
        display_name="Cline",
        process_patterns=["cline"],
        window_title_patterns=["Cline"],
        cli_patterns=["cline"],
        icon="🏔️",
        category="open-source",
        description="Cline autonomous coding agent for VS Code",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "roo-code": AgentDefinition(
        name="roo-code",
        display_name="Roo Code",
        process_patterns=["roo-code", "roo"],
        window_title_patterns=["Roo Code"],
        cli_patterns=["roo"],
        icon="🦘",
        category="open-source",
        description="Roo Code autonomous coding agent",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "opencode": AgentDefinition(
        name="opencode",
        display_name="OpenCode",
        process_patterns=["opencode"],
        window_title_patterns=["OpenCode"],
        cli_patterns=["opencode"],
        icon="🔓",
        category="open-source",
        description="OpenCode terminal-based coding agent",
        chars_per_token=4.0,
        cost_per_million_tokens=5.0,
    ),
    "amp": AgentDefinition(
        name="amp",
        display_name="Amp",
        process_patterns=["amp"],
        window_title_patterns=["Amp"],
        cli_patterns=["amp"],
        icon="🎸",
        category="open-source",
        description="Amp AI coding assistant",
        chars_per_token=4.0,
        cost_per_million_tokens=8.0,
    ),
    "devika": AgentDefinition(
        name="devika",
        display_name="Devika",
        process_patterns=["devika"],
        window_title_patterns=["Devika"],
        cli_patterns=["devika"],
        icon="👩‍💻",
        category="open-source",
        description="Devika AI software engineer",
        chars_per_token=4.0,
        cost_per_million_tokens=5.0,
    ),
    "openhands": AgentDefinition(
        name="openhands",
        display_name="OpenHands",
        process_patterns=["openhands", "open-hands"],
        window_title_patterns=["OpenHands"],
        cli_patterns=["openhands"],
        icon="🤲",
        category="open-source",
        description="OpenHands autonomous AI software engineer",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "sweep": AgentDefinition(
        name="sweep",
        display_name="Sweep",
        process_patterns=["sweep"],
        window_title_patterns=["Sweep"],
        cli_patterns=["sweep"],
        icon="🧹",
        category="open-source",
        description="Sweep AI code review agent",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "tabby": AgentDefinition(
        name="tabby",
        display_name="Tabby",
        process_patterns=["tabby"],
        window_title_patterns=["Tabby"],
        cli_patterns=["tabby"],
        icon="🐱",
        category="open-source",
        description="Tabby self-hosted AI coding assistant",
        chars_per_token=4.0,
        cost_per_million_tokens=0.0,
    ),
    "pearai": AgentDefinition(
        name="pearai",
        display_name="PearAI",
        process_patterns=["pearai", "pear-ai"],
        window_title_patterns=["PearAI"],
        cli_patterns=["pearai"],
        icon="🍐",
        category="open-source",
        description="PearAI open-source AI code editor",
        chars_per_token=4.0,
        cost_per_million_tokens=8.0,
    ),
    "windsurf": AgentDefinition(
        name="windsurf",
        display_name="Windsurf",
        process_patterns=["windsurf", "Windsurf"],
        window_title_patterns=["Windsurf"],
        cli_patterns=["windsurf"],
        icon="🏄",
        category="editor",
        description="Windsurf AI-powered code editor",
        chars_per_token=4.0,
        cost_per_million_tokens=15.0,
    ),
    "zed-copilot": AgentDefinition(
        name="zed-copilot",
        display_name="Zed Copilot",
        process_patterns=["zed"],
        window_title_patterns=["Zed"],
        cli_patterns=["zed"],
        icon="⚡",
        category="editor",
        description="Zed editor with AI copilot",
        chars_per_token=4.0,
        cost_per_million_tokens=12.0,
    ),
    "trae": AgentDefinition(
        name="trae",
        display_name="Trae",
        process_patterns=["trae", "Trae"],
        window_title_patterns=["Trae"],
        cli_patterns=["trae"],
        icon="🌊",
        category="editor",
        description="Trae AI coding agent",
        chars_per_token=4.0,
        cost_per_million_tokens=10.0,
    ),
    "bolt": AgentDefinition(
        name="bolt",
        display_name="Bolt",
        process_patterns=["bolt"],
        window_title_patterns=["Bolt"],
        cli_patterns=["bolt"],
        icon="⚡",
        category="web",
        description="Bolt AI web development agent",
        chars_per_token=4.0,
        cost_per_million_tokens=15.0,
    ),
    "lovable": AgentDefinition(
        name="lovable",
        display_name="Lovable",
        process_patterns=["lovable"],
        window_title_patterns=["Lovable"],
        cli_patterns=["lovable"],
        icon="❤️",
        category="web",
        description="Lovable AI full-stack engineer",
        chars_per_token=4.0,
        cost_per_million_tokens=15.0,
    ),
    "v0": AgentDefinition(
        name="v0",
        display_name="v0",
        process_patterns=["v0"],
        window_title_patterns=["v0"],
        cli_patterns=["v0"],
        icon="🅰️",
        category="web",
        description="v0 by Vercel AI UI generator",
        chars_per_token=4.0,
        cost_per_million_tokens=15.0,
    ),
}


def get_agent_by_name(name: str) -> Optional[AgentDefinition]:
    """Get agent definition by name."""
    return AGENT_REGISTRY.get(name)


def get_all_agents() -> List[AgentDefinition]:
    """Get all registered agent definitions."""
    return list(AGENT_REGISTRY.values())


def get_agents_by_category(category: str) -> List[AgentDefinition]:
    """Get agents filtered by category."""
    return [a for a in AGENT_REGISTRY.values() if a.category == category]


def get_categories() -> List[str]:
    """Get all unique agent categories."""
    categories = set()
    for agent in AGENT_REGISTRY.values():
        categories.add(agent.category)
    return sorted(list(categories))
