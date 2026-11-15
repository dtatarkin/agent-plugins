"""`link-rules` — the opt-in linking of this repository's path-scoped rule files
into Claude Code's user-level rules directory. The rule-file-linking spec is
its contract.

Run from a clone as `uv run python -m agent_plugins.linkrules`. It is
deliberately not a console script: the links point into the clone it runs
from, so an installed copy, with no `plugins/` tree beside it, has nothing to
link and refuses to run.

Paths stay strings throughout: a link's ownership is a literal prefix
comparison of its unresolved target against the clone's physical
`plugins/` path, which `os.readlink` and `os.path.realpath` give as strings.

One public function per module, named after it; a private helper stays in the
module of its only caller instead of a file of its own, because it has no name
outside that caller.
"""
