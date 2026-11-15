## MODIFIED Requirements

### Requirement: The script links every scoped rule file

The link script, run from a clone of the repository as
`uv run python -m agent_plugins.linkrules`, SHALL link each plugin rule file
(`plugins/*/skills/*/references/*.md`) carrying `paths:` frontmatter into the
rules directory `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/rules`, creating it when
absent. Each link SHALL be a symbolic link named `<plugin>--<topic>.md` whose
absolute target is the rule file in the repository the script belongs to. A
rule file without `paths:` SHALL NOT be linked.

#### Scenario: First run

- **WHEN** a user runs `uv run python -m agent_plugins.linkrules` from a clone,
  with no argument, and the rules directory does not exist
- **THEN** the directory is created and holds one symbolic link per scoped rule
  file, named `<plugin>--<topic>.md` and resolving to that file
- **AND** the script prints `linked <name>` for each and exits 0

#### Scenario: An unscoped rule file

- **WHEN** a rule file has no frontmatter, or frontmatter without `paths:`
- **THEN** no link is made for it

#### Scenario: The configuration directory is moved

- **WHEN** `CLAUDE_CONFIG_DIR` is set
- **THEN** the links are made under `$CLAUDE_CONFIG_DIR/rules`, and nothing is
  written under `$HOME/.claude`

#### Scenario: The clone is updated

- **WHEN** a linked rule file's content changes in the repository
- **THEN** the attached rule reflects the change without a re-run, because the
  link is not a copy

### Requirement: Plugin names narrow the selection

When given plugin names as arguments, the script SHALL link only the scoped rule
files of those plugins. An argument that names no plugin of the repository SHALL
be a usage error: the script SHALL change nothing and exit 2.

#### Scenario: One plugin named

- **WHEN** a user runs `uv run python -m agent_plugins.linkrules <plugin>`
- **THEN** only that plugin's scoped rule files are linked

#### Scenario: An unknown plugin named

- **WHEN** an argument names no plugin directory of the repository
- **THEN** the script exits 2 with a message naming the argument, and the rules
  directory is unchanged

### Requirement: Unlink removes only the script's own links

`uv run python -m agent_plugins.linkrules --unlink` SHALL remove every own link
from the rules directory, and with plugin names SHALL remove only those
plugins' own links. It SHALL remove nothing else and SHALL make no link.

#### Scenario: Opting out

- **WHEN** a user runs `uv run python -m agent_plugins.linkrules --unlink`
- **THEN** every own link is removed, each reported as `unlinked <name>`, and
  every other entry in the rules directory remains

#### Scenario: Opting out of one plugin

- **WHEN** a user runs `uv run python -m agent_plugins.linkrules --unlink <plugin>`
- **THEN** only that plugin's own links are removed

## REMOVED Requirements

### Requirement: Linking is opt-in and Claude Code only

**Reason**: The script no longer runs under a bare `python3` with no virtual
environment, so the interpreter requirement and its "too old" scenario no
longer hold. The opt-in rules carry over unchanged into "Linking is opt-in,
Claude Code only, and runs from a clone".

**Migration**: Run `uv run python -m agent_plugins.linkrules` from a clone,
with `uv` on `PATH`; `uv` supplies a Python that meets the project's floor.

## ADDED Requirements

### Requirement: Linking is opt-in, Claude Code only, and runs from a clone

Nothing SHALL run the script on a user's behalf: no plugin ships it, no hook
invokes it, and installing the package puts no command for it on `PATH`. It
serves Claude Code's user-level rules directory only, on POSIX systems with
symbolic links. It SHALL run from a clone, in the clone's project
environment; without a `plugins/` tree beside it, it SHALL change nothing and
exit 2 with a message saying it must run from a clone.

#### Scenario: A plugin is installed

- **WHEN** a user installs a plugin of this repository and never runs the script
- **THEN** nothing is written to the rules directory, and the plugin's rules
  reach the agent through its router skill alone

#### Scenario: The package is installed as a tool

- **WHEN** a user installs the repository's package as a tool
- **THEN** no command that links rule files is added to `PATH`

#### Scenario: Run outside a clone

- **WHEN** the script runs from an installation that has no `plugins/` tree
  beside it
- **THEN** it exits 2 with a message saying it must run from a clone, and the
  rules directory is unchanged
