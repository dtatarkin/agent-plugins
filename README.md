# agent-plugins

Agent plugins that carry coding conventions, for Claude Code, Codex and the
Antigravity CLI.

## Plugins

- `python-rules`: general Python conventions, from typing to tests.
- `logging-rules`: log call sites and centralized logging configuration.
- `lint-rules`: the house lint standard, with hooks that check lint
  configuration as it is edited.
- `clickhouse-rules`: reading deduplicated ClickHouse tables, table design, and
  joins.
- `django-rules`: Django models, django-ninja APIs, admin, settings, app layout
  and tests.
- `just-rules`: justfile conventions, with hooks that check justfiles as they
  are edited.
- `metabase-rules`: Metabase queries, collections, and the Terraform root for
  Metabase content.
- `redis-rules`: distributed locking with Redis.
- `plugin-rules`: how an agent plugin is authored (rule files, router skills,
  manifests and hooks).

## Install in Claude Code

```text
/plugin marketplace add dtatarkin/agent-plugins
/plugin install <name>@agent-plugins
```

## Install in Codex

```sh
codex plugin marketplace add dtatarkin/agent-plugins
codex plugin add <name>@agent-plugins
```

## Install in the Antigravity CLI

```sh
git clone https://github.com/dtatarkin/agent-plugins
agy plugin install agent-plugins/plugins/<name>
```

The install copies that one plugin into the Antigravity CLI's plugin folder, so
the clone need not stay in place; re-run the install from an updated clone to
update the plugin.

[`docs/host-support.md`](docs/host-support.md) records what each host does with
these plugins, as last verified.

## Install the checkers

`lint-rules` and `just-rules` run their checks through two console scripts,
`lint-lint` and `just-lint`, which this repository's Python package provides:

```sh
uv tool install git+https://github.com/dtatarkin/agent-plugins
```

Both plugins work without them: their hooks then check nothing, and one notice
at session start says so.

The hooks run in Claude Code only. Codex and the Antigravity CLI install these
plugins' skills but did not load their hooks; what each host did with them is
in [`docs/host-support.md`](docs/host-support.md).

## Attach rules on touch (Claude Code)

Some plugins carry rule files that name the paths they govern, in `paths:`
frontmatter. Claude Code attaches such a file when a matching file is read, but
only from its user-level rules directory, and installing a plugin puts nothing
there. This step is optional: without it, each plugin's rules still reach the
agent through its skill.

From your clone of this repository, link every scoped rule file into
`~/.claude/rules`, one symbolic link per file named `<plugin>--<topic>.md`.
The command needs `uv` on `PATH`, which supplies the Python it runs on. It
links the clone it runs from; run from anywhere without a `plugins/` tree
beside it, such as an installed copy of the package, it changes nothing and
exits 2:

```sh
uv run python -m agent_plugins.linkrules
```

Name plugins to link only theirs:

```sh
uv run python -m agent_plugins.linkrules lint-rules just-rules
```

The links point into the clone, so a `git pull` updates the rules in place.
Re-run the same command after an update: it links new rule files and removes
its links to rule files that are gone or no longer scoped. A converged run
prints nothing.

To opt out, remove the links, all of them or those of the named plugins:

```sh
uv run python -m agent_plugins.linkrules --unlink
```

```sh
uv run python -m agent_plugins.linkrules --unlink lint-rules
```

Unlink before moving or deleting the clone; a link left behind dangles, and
Claude Code ignores it.

When `CLAUDE_CONFIG_DIR` is set, the links go to `$CLAUDE_CONFIG_DIR/rules`
instead. The command never replaces a file or a link it did not make: when one
already holds a name it would use, it leaves it, says so, and exits 1 once the
rest is linked.

## Development

```sh
uv sync
uv run pytest
```

## Contributing

Install the hooks once per clone, with either runner:

```sh
prek install
# or
pre-commit install
```

One install enables both the pre-commit and the commit-msg hooks.

The hooks include a guard that fails any commit whose paths, content or
message match a list of names that must not be published. Give it the list
in one of two ways:

- the file named by the `AGENT_PLUGINS_PRIVATE_NAMES` environment variable,
  when the variable is set; or
- `~/.config/agent-plugins/private-names`, when it is not.

The file holds one Python regular expression (`re` syntax) per line, matched
case-sensitively; lines starting with `#` and empty lines are ignored. Without a
list, every commit fails. Constructs that a POSIX extended regular expression
reads differently are refused, and the guard names the line so you can rewrite
it: a bracket expression such as `[[:alpha:]]` (write `[A-Za-z]`), `[[.x.]]`
or `[[=x=]]`; `\<` and `\>` (write `\b`); and `` \` `` and `\'` (write `\A` and
`\Z`). The guard runs through `uv`, like the other hooks, so `uv` must be on
`PATH`; without it the hook cannot start and the commit fails.

To run the same check over every commit reachable from any ref:

```sh
uv run python -m agent_plugins.privatenames --history
```

## Licence

MIT; see [LICENSE](LICENSE).
