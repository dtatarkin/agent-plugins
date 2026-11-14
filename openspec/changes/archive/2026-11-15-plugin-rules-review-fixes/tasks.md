# Tasks

## 1. The contract test

- [x] 1.1 Add `tests/plugins/test_plugin_rules.py` with the requirement map,
  the binding-line check, the router-index check, the scope-superset check
  and the shipped-files check (design Decisions 1, 2, 5). Verify: `uv run
  pytest tests/plugins/test_plugin_rules.py` fails against v0.1.0, naming
  the missing `frontmatter-shape.md` and `scope.md` (no binding line), and
  nothing else.

## 2. The rule files

- [x] 2.1 Add `references/frontmatter-shape.md` stating the one-written-shape
  requirement with its rationale, `paths: ["**/skills/*/references/*.md"]`,
  and a router row. Verify: the requirement-map test passes for it, and
  `test_rule_frontmatter.py` passes.
- [x] 2.2 Give `scope.md` its binding line and rationale, and the Codex
  marketplace and narrowed manifest globs (Decisions 2, 3, 5). Verify: the
  binding and superset tests pass.
- [x] 2.3 Give the six conventions-only rule files the defining binding line
  (Decision 2). Verify: `grep -L "plugins whose skills carry rules"` over the
  references lists only `hooks.md`, `manifest-validation.md`,
  `portable-manifest.md` and `scope.md`.
- [x] 2.4 Name `.agents/plugins/marketplace.json` in `manifest-validation.md`
  and its `paths:` (Decision 5). Verify: the superset test passes.
- [x] 2.5 Add the manifest globs and "not inline in a manifest" to `hooks.md`,
  and narrow `portable-manifest.md`'s globs (Decisions 3, 4). Verify: no rule
  file's `paths:` holds `**/plugin.json`.
- [x] 2.6 Cut `SKILL.md`'s description to the line in Decision 6. Verify:
  `claude plugin validate --strict plugins/plugin-rules/.claude-plugin/plugin.json`
  passes.

## 3. Release

- [x] 3.1 Bump both manifests to 0.2.0. Verify: `uv run pytest tests/plugins`
  passes, `test_plugin_versions.py` included, and `prek run --all-files`
  passes.

## Workflow follow-up

- Commit the change on the trunk; tag it with `claude plugin tag
  plugins/plugin-rules`.
- Archive the change, syncing its delta into `openspec/specs/`, in its own
  commit. Do not push.
