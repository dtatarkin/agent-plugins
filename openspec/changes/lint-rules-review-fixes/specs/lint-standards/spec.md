# Spec Delta

## ADDED Requirements

### Requirement: A hook's filter reaches every file its tool reads

A house hook's file filter SHALL match every file its tool reads for the
check it performs: each file name the tool accepts, and, for a check that
validates a unit of several files, any file of that unit. A commit that
changes such a file SHALL run the hook.

#### Scenario: A justfile under another accepted name

- **WHEN** a repository's justfile is named `Justfile` or `.justfile`
- **THEN** the justfile formatter's filter matches it, and a commit changing
  it runs the formatter

#### Scenario: A plugin's hooks or skill change alone

- **WHEN** a commit changes only a plugin's `hooks/hooks.json` or a skill's
  `SKILL.md` beside a tracked `.claude-plugin/plugin.json`
- **THEN** the Claude manifest validator runs, over every tracked Claude
  manifest of the repository

### Requirement: The web formatter reads code, not templates

The web formatter SHALL be handed TypeScript, JavaScript and stylesheets, and
SHALL NOT be handed HTML: in a server-rendered project HTML is template
source in another language's syntax, which the web set's signal already
leaves out.

#### Scenario: A server-rendered project carries the web set

- **WHEN** a repository with HTML templates also derives the web set
- **THEN** the formatter's type list excludes HTML, and no template is
  rewritten by it

### Requirement: Serial is stated only where it has effect and a reason

A house entry SHALL carry `require_serial: true` only where the hook is
handed files and its tool writes shared state or would interleave its
output, and SHALL NOT carry it on a hook with `pass_filenames: false`, which
runs once whatever the key says.

#### Scenario: A whole-program check

- **WHEN** a house entry runs with `pass_filenames: false`
- **THEN** it carries no `require_serial`

#### Scenario: The SQL fixer

- **WHEN** the SQL fixer is written
- **THEN** it carries `require_serial: true`, because its templater writes
  the dbt project's partial-parse cache and one run already spans every core

#### Scenario: A file-handed tool with no shared state

- **WHEN** the web linter or the web formatter is written
- **THEN** it carries no `require_serial`, because the runner hands parallel
  batches disjoint files

### Requirement: A hosted hook runs under an interpreter the reference runner finds

Where an upstream hook manifest pins its interpreter to one minor release, the
hosted house entry SHALL state an interpreter the reference runner finds on
any machine with a Python, so that a commit does not fail for want of that
one release.

#### Scenario: The hosted Ansible linter

- **WHEN** the Ansible linter is hosted from its upstream repository
- **THEN** the entry states `language_version: python3`

### Requirement: The link checker's pin stays on its release tags

The version procedure's update command SHALL restrict the link checker's
repository to its `lychee-v*` release tags, so that the updater cannot land
the pin on a library-crate tag, a bare tag or the moving pre-release.

#### Scenario: The pins are updated

- **WHEN** the update command of the version topic runs on a configuration
  carrying the link checker
- **THEN** the pin it writes for that repository is a `lychee-v*` tag
