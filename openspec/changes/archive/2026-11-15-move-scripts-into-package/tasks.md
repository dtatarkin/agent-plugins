# Tasks

## 1. The guard as a package

- [x] 1.1 Create `src/agent_plugins/privatenames/` with the modules of design
  Decision 2. Port the logic from `scripts/check-private-names` unchanged.
  Turn `die()` and `no_list()` into `GuardCannotRun` and `NoUsableList`
  (Decision 3), and drop the runtime version check. Verify: `uv run mypy`,
  `uv run ty check src tests` and `uv run ruff check src` pass.
- [x] 1.2 Write `cli.py` and `__main__.py`: one typer command with `paths`,
  `--message` and `--history`, mutually exclusive, with `prog_name`
  `check-private-names` (Decision 4). Verify: `uv run python -m
  agent_plugins.privatenames --history` behaves exactly as
  `scripts/check-private-names --history` on this clone, with the same
  stdout, stderr and exit code.
- [x] 1.3 Move the tests and the fixture to `tests/privatenames/test_cli.py`
  and `tests/fixtures/privatenames/repo.py`. Run the guard as
  `[sys.executable, "-m", "agent_plugins.privatenames", ...]`, and update
  `tests/conftest.py`. Verify: `uv run pytest tests/privatenames` passes with
  every existing test, including `test_an_unknown_option_cannot_run`.
- [x] 1.4 Add a test that a path starting with `-` after `--` is read as a
  path (Decision 4). Verify: it passes when run through `uv run python -m
  agent_plugins.privatenames -- -x.txt`.

## 2. The guard's hooks

- [x] 2.1 Switch `check-private-names` and `check-private-names-message` to
  `language: system`, `entry: uv run python -m agent_plugins.privatenames`
  (with `--` and `--message` respectively), and point the self-test's
  `files:` at `src/agent_plugins/privatenames/`, `tests/privatenames/` and
  `tests/fixtures/privatenames/` (Decision 5). Verify: `prek run
  check-private-names --all-files` passes, and a trial commit whose message
  holds a synthetic pattern from a temporary list is refused.
- [x] 2.2 Add the private-names-guard delta's tests: every guard hook entry
  starts with `uv run` and none uses `language: script`; `[project.scripts]`
  names no guard; and the no-workflow test also looks for
  `agent_plugins.privatenames`. Verify: `uv run pytest tests/privatenames`
  passes, and fails when one entry is set back to `scripts/...`.
- [x] 2.3 Delete `scripts/check-private-names`. Drop it from ruff's
  `extend-include`, from mypy's `files` and from the `ty` entry, together
  with the comments that explain them. Verify: `prek run --all-files`
  passes.
- [x] 2.4 Rewrite the README's guard section: the commands to run, the need
  for `uv` in place of `python3` 3.12, and the `--history` command. Verify:
  the documented `--history` command runs as written from the clone, and
  `prek run rumdl-check lychee --all-files` passes.

## 3. The linker as a package

- [x] 3.1 Before changing anything, record the set of links that
  `scripts/link-rules` makes from this clone into a temporary
  `CLAUDE_CONFIG_DIR`, and save it to the scratchpad for task 3.5.
  Verify: the file lists one link per scoped rule file.
- [x] 3.2 Move `declares_paths` and its `_frontmatter` helper from
  `tests/plugins/test_rule_frontmatter.py` to
  `src/agent_plugins/linkrules/frontmatter.py`. Import them in the contract
  test, and drop the `scripts/link-rules` pointer from `shape_violations`'
  docstring (Decision 7). Verify: `uv run pytest tests/plugins` passes.
- [x] 3.3 Create the rest of `src/agent_plugins/linkrules/` (Decisions 2, 3
  and 6):
  - `clone_root(module_file)`, which raises `NotAClone`;
  - the rules-directory resolution;
  - link, prune and unlink, ported unchanged except that `is_scoped` becomes
    `declares_paths`;
  - `cli.build_app(root)`, with `-h` and `--help` and `prog_name`
    `link-rules`;
  - `__main__.py`.

  Verify: mypy, ty and ruff pass.
- [x] 3.4 Move the tests and the fixture to `tests/linkrules/test_cli.py` and
  `tests/fixtures/linkrules/tree.py`. The fixture builds the tree without
  copying a script, and the tests invoke `build_app(tree)` through
  `typer.testing.CliRunner`. Remove `TestInterpreter`, `TestDetection` and
  the `("alpha-rules", "--unlink")` case. Add tests for "Run outside a
  clone" and for "the package is installed as a tool" (`[project.scripts]`
  names no linker). Verify: `uv run pytest tests/linkrules` passes, and
  every scenario of the rule-file-linking delta maps to a test.
- [x] 3.5 Make `TestRealTree` run `python -m agent_plugins.linkrules` as a
  subprocess. Verify: it passes, and the links it makes equal the set
  recorded in 3.1.
- [x] 3.6 Delete `scripts/link-rules` and the now-empty `scripts/`. Remove
  the `mypy-link-rules` hook, ruff's `extend-include` and the script path in
  the `ty` entry, which becomes `uv run ty check src tests`, together with
  their comments. Verify: `prek run --all-files` passes, and `git grep -n
  'scripts/\(check-private-names\|link-rules\)'` finds nothing outside
  `openspec/changes/`.
- [x] 3.7 Rewrite the README's rule-linking section with the `uv run python
  -m agent_plugins.linkrules` commands, the need for `uv`, and the
  outside-a-clone refusal. Verify: each documented command runs as written
  against a temporary `CLAUDE_CONFIG_DIR`.

## 4. Repository instructions and integration

- [x] 4.1 In `AGENTS.md`, drop `scripts/` from the python-rules row, and drop
  the paragraph on suffix-less scripts. Verify: `git grep -n "scripts/"
  AGENTS.md` finds nothing.
- [x] 4.2 Name the file-organization deviation (design, House rules) in a
  comment in each new package's `__init__.py`. Verify: both docstrings
  carry it.
- [x] 4.3 Run the full gate. Verify: `uv run pytest` passes, `prek run
  --all-files` passes, `openspec validate move-scripts-into-package
  --strict` passes, and no file under `plugins/` changed (`git diff --stat
  -- plugins/` is empty, so no version bump is due).

## Workflow follow-up

- Commit the change as one milestone commit on the trunk. The guard hooks
  run on that commit, which is their first real use.
- Archive the change, syncing both delta specs into `openspec/specs/`, in a
  separate commit.
