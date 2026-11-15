# Proposal

## Why

The repository's two maintenance tools, `scripts/check-private-names` (about
470 lines) and `scripts/link-rules` (about 260), are standalone files with no
`.py` suffix, held to the standard library. The scripts' own docstrings give
the reasons. The guard must run in a clone that has no virtual environment.
The linker must need nothing but `python3`, and must parse as Python 3.9 so
that an older interpreter reaches its version check. Neither reason holds any
more:

- A commit already needs `uv`, because the type checkers, the plugin-version
  test and the guard's own self-test all run through `uv run`.
- `uv` supplies an interpreter that meets `requires-python`.

What the constraint still costs:

- Hand-parsed argv instead of `typer`.
- Runtime version checks, and a Python 3.9 syntax test.
- `extend-include` for the linter, plus a separate mypy hook, because mypy
  names every suffix-less script `__main__`.
- Script paths named one by one in the type-checker hooks.
- A test fixture that copies a script into a throwaway repository to give it
  a fake clone.
- A line-based frontmatter reader that must be tested to agree with the YAML
  reader the contract test uses.

## What Changes

- **Move the guard into the package.** `scripts/check-private-names` becomes
  the package `agent_plugins.privatenames`, run as
  `uv run python -m agent_plugins.privatenames`. Its commit hooks run it
  through `uv run`. Its modes, list sources, findings, messages and exit codes
  stay as they are.
- **Move the linker into the package.** `scripts/link-rules` becomes the
  package `agent_plugins.linkrules`, run from a clone as
  `uv run python -m agent_plugins.linkrules`. Its behaviour stays as it is,
  except for the environment it needs and these two changes:
  - **BREAKING:** it needs `uv` and a clone, no longer a bare `python3`, and
    the "interpreter too old" behaviour is gone.
  - `--unlink` may appear anywhere among the arguments, not only first.
- **Share one frontmatter reader.** The linker decides whether a rule file is
  scoped with the YAML reader that the frontmatter contract test already uses.
  That reader moves into the package and both import it, so the agreement
  test between two readers goes away.
- **Install neither as a command.** Neither package is registered under
  `[project.scripts]`, so `uv tool install` does not put a repository-only
  guard, or a linker that is broken outside a clone, on a user's `PATH`.
- **Delete `scripts/`** together with its workarounds:
  - the `extend-include` setting for ruff;
  - the scripts in mypy's `files`;
  - the `mypy-link-rules` hook;
  - the script paths in the `ty` entry;
  - the `scripts/` row and paragraph in `AGENTS.md`.
- **Move the tests to match the source layout.** They go to
  `tests/privatenames/` and `tests/linkrules/`, with their fixtures under
  `tests/fixtures/`.
- **Update the README.** Its instructions for both tools change to the new
  commands.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rule-file-linking`: the requirements change in four ways:
  - The linker is run from a clone, through `uv`, instead of as
    `scripts/link-rules` under a bare `python3`.
  - The interpreter requirement and its "too old" scenario are replaced by a
    requirement to refuse to run outside a clone.
  - The opt-in requirement adds that installing the package puts no
    `link-rules` command on `PATH`.
  - Scenarios that name `scripts/link-rules` name the new command.
- `private-names-guard`: a new requirement states what the
  standard-library-only constraint used to guarantee. The guard runs in the
  project's environment, and a guard that cannot start blocks the commit
  instead of passing it. The requirement also states that the package
  installs no guard command.

## Impact

- **Code:**
  - new `src/agent_plugins/privatenames/` and `src/agent_plugins/linkrules/`;
  - `scripts/` deleted;
  - `tests/scripts/` and `tests/fixtures/scripts/` moved;
  - `tests/conftest.py` and `tests/plugins/test_rule_frontmatter.py` updated.
- **Configuration:** `.pre-commit-config.yaml` (the guard's three hooks, the
  mypy and ty entries) and `pyproject.toml` (ruff `extend-include`, mypy
  `files`).
- **Dependencies:** none added. `typer` and `ruamel.yaml` are already runtime
  dependencies.
- **Users:** a committer needs `uv` on `PATH`, as they already do. A reader
  linking rule files runs a new command from their clone, and also needs `uv`.
- **Plugins:** no file under `plugins/` changes, so no version bump and no
  tag.
