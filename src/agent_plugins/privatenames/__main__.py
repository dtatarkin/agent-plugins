"""Run as `uv run python -m agent_plugins.privatenames`. Deliberately not a
console script: installing the package must not put a repository-only guard on
a user's `PATH`.
"""

from agent_plugins.privatenames.cli import app

app(prog_name="check-private-names")
