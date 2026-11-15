import os

from agent_plugins.linkrules.errors import LinkRulesCannotRun


def rules_dir() -> str:
    """`${CLAUDE_CONFIG_DIR:-$HOME/.claude}/rules`."""
    configured = os.environ.get("CLAUDE_CONFIG_DIR", "")
    if configured:
        return f"{configured}/rules"
    home = os.environ.get("HOME", "")
    if home:
        return f"{home}/.claude/rules"
    raise LinkRulesCannotRun("neither CLAUDE_CONFIG_DIR nor HOME is set")
