"""The guard's failures. Each one means the guard cannot run, and the CLI exits
2 on it: a commit is never passed because the check could not be made.
"""

from agent_plugins.privatenames.consts import FALLBACK_DISPLAY, VARIABLE


class GuardCannotRun(Exception):
    """The check cannot be made: a git error, an unreadable message file."""


class NoUsableList(GuardCannotRun):
    """There is no list to match, or one of its patterns cannot be used."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"{reason}; give the list through {VARIABLE} or {FALLBACK_DISPLAY}")
