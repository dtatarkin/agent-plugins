# Tasks

## 1. The web topic

- [x] 1.1 In `references/web.md`, add the subdirectory section with its
  three entries and the directory flag column of the substitution table
  (design Decision 1). Verify: the entries parse as YAML and each carries
  `files: ^web/`.
- [x] 1.2 Add the generated-files section (Decision 2) and the section on a
  project's test run and in-step check (Decision 3).
- [x] 1.3 Add the linter-configuration section with the baseline block
  (Decision 4).
- [x] 1.4 In `references/applying.md`, name a test run among the hooks that
  belong to the project.

## 2. Checks and release

- [x] 2.1 In `tests/plugins/test_lint_topic_filters.py`, run the topic's
  subdirectory linter and formatter entries against a stand-in executor and
  hold the working directory, the stripped names and the `files:` of all
  three. Verify: `uv run pytest tests/plugins/test_lint_topic_filters.py`
  passes, and fails with the strip removed from the topic.
- [x] 2.2 Bump the plugin's version in both manifests. Verify:
  `uv run pytest tests/plugins` passes.
- [x] 2.3 Run every hook on the changed files. Verify: all pass.
