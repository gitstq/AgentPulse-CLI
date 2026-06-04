# Contributing to AgentPulse-CLI

Thank you for your interest in contributing to AgentPulse-CLI! 🦞

## Development Setup

1. **Fork** the repository
2. **Clone** your fork locally
3. **Create** a virtual environment: `python -m venv venv && source venv/bin/activate`
4. **Install** in development mode: `pip install -e .`
5. **Run** tests: `python -m pytest tests/`

## Code Style

- Follow PEP 8 conventions
- Use type hints where possible
- Keep zero external dependencies for core functionality
- Add docstrings to all public functions and classes

## Commit Convention

We follow the Angular commit convention:

- `feat: add new feature`
- `fix: fix a bug`
- `docs: update documentation`
- `refactor: code refactoring`
- `test: add or update tests`
- `chore: build process or auxiliary tool changes`

## Adding New Agent Support

To add support for a new AI coding agent:

1. Add a new `AgentDefinition` in `src/agentpulse/agents.py`
2. Add process patterns, CLI patterns, and window title patterns
3. Set appropriate token estimation factors and cost parameters
4. Submit a PR with the changes

## Reporting Issues

When reporting issues, please include:

- OS and Python version
- Agent type you're trying to monitor
- Steps to reproduce
- Expected vs actual behavior
- Terminal emulator and shell

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Ensure all tests pass
4. Update documentation if needed
5. Submit PR with clear description

Thank you for contributing! 🎉
