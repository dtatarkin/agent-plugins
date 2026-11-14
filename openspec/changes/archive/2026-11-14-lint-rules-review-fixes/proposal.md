# Proposal

## Why

A review of the lint-rules plugin against the hook manifests upstream ships,
prek, pre-commit and the Claude plugin validator found entries that miss files
their tool reads, rationales that are false, and a checker that enforces rules
the topics never state. Each is a gap in the gate or a reason an agent would
copy into another repository, so they are fixed together before the next
convergence carries them further.

## What Changes

- **The host validator misses most of what it validates.** The standard's
  `claude-plugin-validate` entry fires only on `.claude-plugin/*.json`, while
  `claude plugin validate` also checks the plugin's `hooks/hooks.json` and
  its skills' frontmatter. A commit that changes only those runs no
  validation. The entry becomes one run over every tracked Claude manifest,
  triggered by any file the validator reads.
- **The justfile formatter misses `Justfile` and `.justfile`**, two names
  `just` reads. Its filter takes every name `just` reads.
- **`versions.md` misstates `pre-commit autoupdate`.** It prefers a tag with a
  dot over the moving major tag; its real hazard is landing on the link
  checker's library-crate tag. The updater command gains an include filter
  that keeps the link checker's pin on `lychee-v*` tags.
- **Serial rationales that do not hold are removed with their keys.** Hook
  runners split the file list into disjoint batches, and a hook with
  `pass_filenames: false` runs once, so `require_serial` on the type check and
  the Ansible linter does nothing, and on eslint and prettier rests on a race
  that cannot happen. `stages.md` says so. The SQL fixer, whose dbt templater
  writes the project's partial-parse cache and which already spreads one run
  over every core, becomes serial.
- **The web formatter stops reading HTML**, which in a server-rendered
  project is template source the topic already says the web hooks do not
  read.
- **The hosted Ansible linter states its interpreter.** Upstream pins
  `language_version` to one Python minor, which plain pre-commit cannot find
  on most machines.
- **The topics name every tool the checker retires**: pyright, codespell,
  dprint and the hosted dependency-audit repository.
- **The checker follows the topics.** It asks for mypy in the development
  group beside ty, accepts every configuration file name the spelling and
  markdown linters read, and attaches the ratchet on the further names the
  Ansible linter and hadolint read.
- **Minor text**: a pointer in `data.md` names the wrong entry; `python.md`
  states a release number the standard forbids; two topics keep provenance
  narration; `python.md` does not say that mypy needs a target.
- The plugin's version is bumped; this repository's own configuration takes
  the new entries.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `lint-checking`: canonical serial keys change; the host validator is a
  whole-program check; the hosted Ansible linter owes an interpreter; the
  development group carries mypy; linter configuration is found under every
  name its tool reads.
- `lint-standards`: hook filters reach every file their tool reads; serial is
  stated only where it has effect and a reason; the link checker's pin is
  kept on its release tags by the updater.

## Impact

- `plugins/lint-rules/`: `skills/lint/references/` (agent-plugins, baseline,
  versions, stages, web, ansible, data, python, markup, dockerfile and the
  `paths:` of the topics whose linters gain file names), `hooks/hooks.json`,
  both manifests.
- `src/agent_plugins/lintlint/` (`consts.py`, `rules.py`, `config.py`,
  `types.py`, `config` parsing of `language_version`) and tests under
  `tests/lintlint/` and `tests/plugins/`.
- `.pre-commit-config.yaml` of this repository.
- Consumers: a configuration that follows the old entries gets new findings
  on the host validator (now whole-program) and on a hosted Ansible linter
  without an interpreter; a `require_serial` it states on eslint, prettier,
  the type check or the Ansible linter is no longer asked for and is not
  reported; a missing one on the SQL fixer is.
