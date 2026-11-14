# Tasks

## 1. Filters that reach every file their tool reads

- [x] 1.1 In `references/baseline.md`, write the justfile formatter's filter
  as `(?i)(^|/)\.?justfile$|\.just$` in both forms (design Decision 2).
  Verify: the filter matches `justfile`, `Justfile`, `.justfile` and
  `mod.just`, and not `justfile.bak`.
- [x] 1.2 In `references/agent-plugins.md`, write the validator entry as the
  run over every tracked Claude manifest with `pass_filenames: false` and the
  validator's file filter, and rewrite its bullets (Decision 1). Verify: the
  entry, run by hand in this repository, validates all ten manifests and
  exits 0; with a scratch plugin whose `hooks.json` holds an unknown event it
  exits non-zero.
- [x] 1.3 Add `tests/plugins/test_lint_topic_filters.py`, which reads the two
  entries from the topics and holds their filters against the names in 1.1
  and against `hooks/hooks.json`, `skills/x/SKILL.md` and
  `.claude-plugin/marketplace.json`. Verify: `uv run pytest
  tests/plugins/test_lint_topic_filters.py` passes, and fails against the old
  filters.
- [x] 1.4 Give the checker's canon `whole_program` and `filtered` for
  `claude-plugin-validate`, with a test that the old file-handed entry is
  reported and the new one is not. Verify: `uv run pytest tests/lintlint`.
- [x] 1.5 Give this repository's `.pre-commit-config.yaml` both new entries.
  Verify: `uv run lint-lint check` exits 0 and
  `uvx pre-commit validate-config` passes.

## 2. Versions, serial and the web formatter

- [x] 2.1 In `references/versions.md`, add the lychee include filter to the
  update command, replace the "check that the updater landed" step, and
  state what `pre-commit autoupdate` does (Decision 3). Verify: the command
  in the topic runs under `prek update --dry-run` without error.
- [x] 2.2 Remove `require_serial` from the web linter, formatter and type
  check in `references/web.md` and from both Ansible linter entries in
  `references/ansible.md`, with their false rationales; add it to the SQL
  fixer in `references/data.md` with its reason; add the
  `pass_filenames: false` sentence to `references/stages.md` (Decision 4).
  Verify: no topic entry carries both `pass_filenames: false` and
  `require_serial`.
- [x] 2.3 Drop `html` from the web formatter's types in `references/web.md`
  and say why beside the signal paragraph (Decision 5).
- [x] 2.4 Move the checker's canon: serial off for `eslint`, `prettier` and
  `ansible-lint`, on for `sqlfluff-fix`; update the fixtures and add tests
  for the three serial scenarios of the `lint-checking` delta. Verify:
  `uv run pytest tests/lintlint`.

## 3. The hosted Ansible linter's interpreter

- [x] 3.1 In `references/ansible.md`, give the hosted entry
  `language_version: python3` and its reason (Decision 6).
- [x] 3.2 Parse `language_version` into the hook record and report a hosted
  Ansible linter without one; update the hosted fixtures and add the
  scenario's test. Verify: `uv run pytest tests/lintlint`.

## 4. The checker follows the topics

- [x] 4.1 Name bandit, pyright and the hosted dependency-audit repository in
  `references/python.md`, and codespell and dprint in
  `references/markup.md` (Decision 7). Verify: every name in the checker's
  retired-tool tables appears in the topic each one cites.
- [x] 4.2 Add `mypy` to the development-group tools, with a test for the
  delta's scenario. Verify: `uv run pytest tests/lintlint`.
- [x] 4.3 Find the spelling and markdown linters' configuration under every
  name of Decision 8, reading rumdl's values under the found file's prefix;
  add tests for each name. Verify: `uv run pytest tests/lintlint`.
- [x] 4.4 Add `typos.toml`, `rumdl.toml`, `.ansible-lint.yml`,
  `.ansible-lint.yaml` and `.hadolint.yml` to the governed names, to the
  `paths:` of `baseline.md`, `applying.md`, `markup.md`, `ansible.md` and
  `dockerfile.md`, and to both edit events of `hooks/hooks.json`. Verify:
  `uv run pytest tests/plugins/test_lint_hook_filters.py` passes and
  `hooks.json` parses.

## 5. Minor text, version and integration

- [x] 5.1 Apply Decision 9 to `data.md`, `python.md`, `baseline.md`,
  `dockerfile.md`. Verify: no topic states a release number (`grep -nE
  '[0-9]+\.[0-9]+\.[0-9]+'` over the references finds none).
- [x] 5.2 Bump lint-rules to 0.7.0 in both manifests. Verify: `claude plugin
  validate --strict plugins/lint-rules/.claude-plugin/plugin.json` passes.
- [x] 5.3 Run the whole gate. Verify: `uv run pytest` passes, `prek run
  --all-files` passes, and `uv run lint-lint check` exits 0.

## Workflow follow-up

- Archive the change after it lands, syncing both delta specs.
- Tag `plugins/lint-rules` once the bump is on the trunk; pushing is the
  owner's call.
