"""`check-private-names` — the commit guard that keeps the names on a list held
outside the repository from being published. The private-names-guard spec is
its contract.

Run as `uv run python -m agent_plugins.privatenames`. It is deliberately not a
console script: installing the package must not put a repository-only guard on
a user's `PATH`.

One public class or function per module, named after it; a private helper
stays in the module of its only caller instead of a file of its own, because
it has no name outside that caller.
"""

from agent_plugins.privatenames.history import History
from agent_plugins.privatenames.objects import Objects
from agent_plugins.privatenames.report import Report

__all__ = ["History", "Objects", "Report"]
