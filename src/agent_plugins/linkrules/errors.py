"""The linker's failures. Each one means the run cannot go on, and the CLI
exits 2 on it.
"""


class LinkRulesCannotRun(Exception):
    """A usage error, or a rules directory that cannot be written."""


class NotAClone(LinkRulesCannotRun):
    """The package runs from an installation with no `plugins/` tree beside it."""
