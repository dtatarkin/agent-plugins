# Design

## Context

See proposal.md, "Why", for the motivation. The current state that shapes
the approach:

- **The package and how it ships.** `src/agent_plugins` already holds two
  packages, `justlint` and `lintlint`. Both are split into modules by role
  (`cli`, `errors`, `types`, `consts`, and so on), and both are exposed as
  console scripts. The wheel is what users get from
  `uv tool install git+<remote>`, and it carries everything under
  `src/agent_plugins`.
- **The guard's hooks.** The guard runs at the `pre-commit` and `commit-msg`
  stages through `language: script`. Its self-test, and every other local
  hook, already runs through `uv run`.
- **The guard's tests.** They drive it as a subprocess, black-box, inside a
  throwaway git repository whose environment is built from scratch.
- **The linker's clone.** It locates its clone from `__file__/..`, so its
  fixture copies the script into a fake clone. A line-based frontmatter
  reader decides whether a rule file is scoped, and `TestDetection` holds
  that reader to agree with the YAML reader in
  `tests/plugins/test_rule_frontmatter.py`.
- **The project's tools.** `typer` and `ruamel.yaml` are already runtime
  dependencies, and `uv run` installs the project in editable mode.

## Goals / Non-Goals

**Goals:**

- Both tools become ordinary, typed modules that the project's ruff, mypy
  and ty configuration reaches with no per-file exceptions.
- Every observable behaviour stays the same: messages, their
  `check-private-names:` and `link-rules:` prefixes, exit codes, output
  formats and modes. The only exceptions are the ones the delta specs name.
- Every existing test keeps passing once its invocation is updated, except
  the tests of behaviour that is removed on purpose.

**Non-Goals:**

- Changing what the guard matches, or how it reads git.
- Changing the frontmatter contract, including the written-shape requirement
  of `rule-file-frontmatter`. Hosts other than the linker may still read
  frontmatter line by line.
- Adding console scripts, or a task runner, for either tool.

## Decisions

### 1. Packages `privatenames` and `linkrules`, run as modules

The two packages sit beside `justlint` and `lintlint` and follow the same
naming, with no underscore. Each gets a `__main__.py`, so it runs as
`uv run python -m agent_plugins.<name>`. The user-facing program names
`check-private-names` and `link-rules` stay as they are: as the prefix of
every message, as `prog_name`, and as hook ids.

*Alternative: console scripts in `[project.scripts]`.* Rejected. They would
install a repository-only guard, and a linker that cannot work outside a
clone, on the `PATH` of every user of `just-lint` and `lint-lint` (see the
specs). A `python -m` invocation is longer to type, but it is typed in two
places only: the hook entries and the README.

*Alternative: a uv workspace member, such as `tools/`, with its own console
scripts.* Rejected. It keeps the commands off users' `PATH`, but it adds a
second project file and a workspace for two modules. It also goes against
the request to put them under `src/agent_plugins`.

### 2. Modules by role; private helpers stay with their one caller

Each package is laid out like `justlint`:

- `__init__.py`: a docstring, and no imports;
- `__main__.py`;
- `cli.py`: the typer app;
- `errors.py`;
- `consts.py`;
- `types.py`, for the guard's `Hit`, `Scan`, `Entry` and `Findings`.

Each public class or function then gets a file named after it:

- for the guard: `load_list`, `Report`, `Objects`, `git`, `staged`,
  `message`, `History`, and the shared `decode` and `readable_file`;
- for the linker: `clone_root`, `rules_dir`, `link_files`, `unlink_all`,
  `prune`, `remove`, `is_own`, `is_scoped`, `md_links`, `declares_paths`
  and `frontmatter_block`.

The guard's package re-exports its three classes from `__init__.py`. A
private helper, such as `_posix_only` or `_link_one`, lives in the file of
the one public function that calls it. The house-rules section below records
this as a deviation.

### 3. Failures raise; the CLI maps them to exit 2

The guard's `die()` and `no_list()`, and the linker's `die()`, both write a
message and call `sys.exit(2)` from deep in the call stack. They become typed
exceptions in `errors.py`:

- `GuardCannotRun`, and its subclass `NoUsableList`;
- `LinkRulesCannotRun`, and its subclass `NotAClone`.

`cli.py` catches its own base class, writes `<prog>: <message>` to stderr and
exits 2. That matches today's output byte for byte. Findings still exit 1. A
skipped name in the linker still exits 1 once the rest of the run is done.
Typer's own usage errors exit 2, which agrees with both tools' contract.
They carry click's wording, such as `No such option: --bogus` in place of
the hand-written `unknown option '--bogus'`, and print as plain text, not a
rich panel (`rich_markup_mode=None`). Rich tracebacks are off as well
(`pretty_exceptions_enable=False`): a traceback rendered with its locals
would print the guard's combined list.

### 4. The guard's CLI: one command, three mutually exclusive modes

The command takes `paths: list[str]`, `--message FILE` and `--history`. It
refuses `--message` or `--history` together with paths or with each other,
as a usage error that exits 2, as the hand-written parser does today. The
`--` in the hook entry
(`uv run python -m agent_plugins.privatenames --`) reaches click unchanged,
because `uv run` stops reading its own options at the command name. A task
verifies that against a path that starts with `-`.

The guard imports typer at each commit, at both stages. `python-rules`
`cli.md` rule 3 reserves hand dispatch for a hook fired on every edit, and a
commit hook is not one. The cost, roughly 0.1–0.2 s per stage, is accepted.

### 5. The guard's hooks run through `uv run`

`check-private-names` and `check-private-names-message` become
`language: system` with `entry: uv run python -m agent_plugins.privatenames`,
which is the runner form `lint-rules` gives to local hooks in a repository
that tracks a lockfile. If `uv` is absent, pre-commit cannot start the hook
and fails it, so the guard still fails closed (see the private-names-guard
delta). The self-test hook's `files:` pattern moves to the new source and test
paths.

### 6. The linker finds its clone from the package location, and is told it in tests

`clone_root(module_file: Path) -> Path` returns `module_file.parents[3]`
(`linkrules/` → `agent_plugins/` → `src/` → the clone). It raises `NotAClone`
when that directory has no `plugins/` tree. Under `uv run` the install is
editable, so this is the working clone. Under a non-editable install it is
`site-packages/..`, which has no `plugins/`, and the linker refuses to run
there.

`cli.build_app(module_file: Path) -> typer.Typer` takes the path of a module
inside the package, and the command calls `clone_root` on it when it runs, so
a run outside a clone fails with exit 2 like any other refusal, and `--help`
still works there. `__main__.py` composes `build_app(Path(__file__))`. The
tests build the app for a module path inside a throwaway tree and invoke it
through `typer.testing.CliRunner`,
so nothing is copied and no hidden option or environment variable becomes a
public seam. Two tests still run the real
`python -m agent_plugins.linkrules` as a subprocess:

- `TestRealTree`, against this clone;
- a test that calls `clone_root` on a path with no `plugins/`.

Typer's help is configured as `-h` and `--help`, so both flags keep working.
Because `--unlink` becomes a typer option, it is accepted anywhere among the
arguments. The test case that expected `alpha-rules --unlink` to fail is
dropped.

*Alternative: a `--root` option.* Rejected. It is a public surface whose
only purpose is testing, and pointing it at the wrong tree would let the
linker prune "own" links into a different clone.

### 7. One frontmatter reader, owned by the package

`agent_plugins.linkrules.declares_paths` holds the YAML-based reader moved
from `tests/plugins/test_rule_frontmatter.py`, and `frontmatter_block` its
helper, which the contract test also uses and which is therefore public. The linker calls it to decide whether a file is
scoped. The contract test imports it instead of defining its own. Linking
and the contract can then no longer disagree, so the line-based `is_scoped`,
`TestDetection` and its `EDGE_CASES` are removed.

`shape_violations` stays: it is the `rule-file-frontmatter` requirement for
hosts that read line by line. Only its docstring loses the pointer to
`scripts/link-rules`.

The linker reads files as text, through `is_scoped`. A file that cannot be
read, decoded or parsed counts as unscoped, which is how the line-based
reader treated an unreadable file; `declares_paths` itself raises, so the
contract test fails loudly on such a file.

### 8. Tests mirror the new layout

The tests and fixtures move:

| From | To |
|------|----|
| `tests/scripts/test_check_private_names.py` | `tests/privatenames/test_cli.py` |
| `tests/scripts/test_link_rules.py` | `tests/linkrules/test_cli.py` |
| `tests/fixtures/scripts/check_private_names.py` | `tests/fixtures/privatenames/repo.py` |
| `tests/fixtures/scripts/link_rules.py` | `tests/fixtures/linkrules/tree.py` |

`tests/conftest.py`'s `pytest_plugins` follows the fixtures. The guard's
fixture runs `[sys.executable, "-m", "agent_plugins.privatenames", ...]`.
The venv interpreter finds the editable install with nothing in its
environment but `PATH`, so the from-scratch environment stays intact.

The tests that held removed behaviour go:

- `TestInterpreter`, both tests;
- `TestDetection`.

New tests cover the delta specs' new scenarios:

- `[project.scripts]` installs neither tool;
- every guard hook entry starts with `uv run`, and none uses
  `language: script`;
- the linker refuses to run outside a clone.

## Risks / Trade-offs

- [The guard now depends on `uv` and on a buildable environment] → Commits
  already depend on both. A failure blocks the commit, it never passes one.
  The guard runs only on a committer's machine, never in CI, so a slow
  first-time environment build is a one-off.
- [Readers who link rules must install `uv`] → `uv` is already how the README
  installs the checkers. The README shows the one command.
- [Changing the linker's reader to YAML could change which existing files
  are linked] → The contract test already fails any file on which the two
  readers could differ. A task runs the real tree before and after the move
  and compares the set of links.
- [CliRunner hides a difference between in-process and real-process
  behaviour, such as signals or the `sys.argv[0]` program name] → Every
  message carries a fixed `prog_name`, and `TestRealTree` runs the real
  module.
- [`uv run` re-locks or syncs at commit time] → It does so for the other
  local hooks already. The `uv-lock` hook keeps the lockfile in step.

## Migration Plan

The move lands as one commit:

1. new packages;
2. tests moved and passing;
3. hooks and `pyproject.toml` switched;
4. `scripts/` deleted;
5. README and AGENTS.md updated.

Committing it exercises the new guard hooks themselves. Anyone with existing
`link-rules` links needs to do nothing: the links' targets under `plugins/`
are unchanged, so the new command treats them as its own. Rollback is a
revert of that commit.

## House rules

The change touches `python-rules` (new modules, CLIs and tests) and
`lint-rules` (`.pre-commit-config.yaml` and the tool sections of
`pyproject.toml`). It does not touch `plugin-rules` or `just-rules`: no file
under `plugins/` changes, and the repository has no justfile.

Broken deliberately:

- **`python-rules` `file-organization.md` rule 1** (one class or function per
  file): a private helper lives in the file of its sole public caller, not
  in a file of its own. Such a helper has no name outside that caller, so a
  file of its own would scatter one flow over about thirty files and would
  not make anything easier to find by name. A comment in each package's
  `__init__.py` says so.

Kept by this change (the deviations it removes):

- `python-rules` `cli.md` rules 1–2 and `scripts.md` rule 4: argparse and
  hand-parsed argv give way to typer.
- `lint-rules` `python.md`: the guard's hooks take the runner form, and `ty`
  is scoped by `src tests` alone, the canonical entry.
- `python-rules` `dependency-injection.md`: does not apply. No class takes
  collaborators; the clone root is an ordinary function argument at the
  composition root (`__main__.py`).
