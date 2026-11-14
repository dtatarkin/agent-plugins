# Design

## Context

See proposal.md for the defects. What shapes the fixes:

- `claude plugin validate` accepts a manifest path or a plugin directory.
  Handed a `hooks/hooks.json` directly it parses it as a manifest and fails
  on a missing `name`; handed the plugin, it validates the manifest, the
  hooks file and each skill's frontmatter. Measured: a broken `hooks.json`
  or a `SKILL.md` without a description fails `--strict` through the
  manifest.
- pre-commit 4.5.1's `get_best_candidate_tag` picks the first tag with a dot
  among those on the chosen commit, so the moving `v1` loses to a release;
  `lychee-lib-v*` sorts before `lychee-v*` and wins. prek 0.5.7 has
  `--repo-include-tag <REPO=PATTERN>`; a dry run with
  `https://github.com/lycheeverse/lychee=lychee-v*` was accepted and kept the
  current `lychee-v` pin.
- The runners hand a hook's matched files to parallel invocations in
  disjoint batches, and run different hooks one after another unless prek's
  `priority` says otherwise. A hook with `pass_filenames: false` is invoked
  once.
- Upstream's ansible-lint manifest sets `language_version: python3.14`.
  Upstream's checkov manifest sets none.
- The tools' own configuration lookups: typos reads `typos.toml`,
  `_typos.toml`, `.typos.toml` and `[tool.typos]` in `pyproject.toml`; rumdl
  reads `.rumdl.toml` > `rumdl.toml` > `.config/rumdl.toml` > `[tool.rumdl]`
  in `pyproject.toml`, first found wins, keys in either case style;
  ansible-lint reads `.ansible-lint`, `.ansible-lint.yml`,
  `.ansible-lint.yaml` and two `.config/` names; hadolint reads
  `.hadolint.yaml` or `.hadolint.yml`.
- `just` reads `justfile` under any letter case, and `.justfile`.
- The ratchet's governed names are matched against a path's final component
  only, and a test holds them equal to the topics' `paths:` and to the `if`
  filters of `hooks.json`.

## Goals / Non-Goals

**Goals:**

- Every requirement of the two delta specs held by the topics, the checker
  and this repository's configuration, each checkable one with a test.

**Non-Goals:**

- Attaching any topic on `pyproject.toml`: the checker already reads it, and
  the Python rules own its attachment.
- The `.config/ansible-lint.y*ml` names and the Cargo metadata tables typos
  reads: matching by final component cannot tell `.config/ansible-lint.yml`
  from any other `ansible-lint.yml`, and no set of the standard derives from
  a Cargo project.
- Re-checking the claims the review did not reach: the workflow auditor's
  filter, uv's zero-day per-package span, hadolint and trivy.

## Decisions

1. **The host validator runs over every tracked Claude manifest.** Entry:
   `git ls-files -z` for `*.claude-plugin/plugin.json` and
   `*.claude-plugin/marketplace.json`, piped to `xargs -0 -r -n1 claude
   plugin validate --strict`, with `pass_filenames: false` and a filter on
   the files the validator reads: `.claude-plugin/*.json`,
   `hooks/hooks.json`, `skills/*/SKILL.md`, `agents/*.md`,
   `commands/*.md`. `xargs` validates each manifest and exits non-zero if
   any failed, so one bad plugin does not hide the next. Written as a folded
   scalar for the house width. *Alternative:* map each changed file to its
   plugin's manifest inside the entry — rejected: a directory walk and a
   de-duplication in a one-line shell entry, for a saving of seconds. Cost
   measured on this repository: 6.5 s for ten manifests, only on commits
   that touch a plugin file. The checker's canon gains `whole_program` and
   `filtered` for the hook.
2. **The justfile filter is `(?i)(^|/)\.?justfile$|\.just$`.** Python's
   inline flag is read by both runners. A test extracts the entry from
   `baseline.md` and holds it against the names `just` reads; another holds
   the validator's filter against the files the validator reads.
3. **The update command gains
   `--repo-include-tag 'https://github.com/lycheeverse/lychee=lychee-v*'`**,
   and the "check that the updater landed on one" step becomes a check that
   the pin moved with the override. `versions.md` states what
   `pre-commit autoupdate` actually does: no cooldown, and it can land the
   link checker on its library tag.
4. **Serial goes where it has effect.** Removed from `eslint`, `prettier`,
   `typecheck` and both `ansible-lint` entries; added to `sqlfluff-fix`.
   `stages.md` says a hook run with `pass_filenames: false` takes no serial
   key. The checker's canon follows; it never reported a stated key, so
   configurations carrying the old keys stay clean.
   *Alternative:* keep eslint serial for type-aware linting's per-process
   start-up cost — rejected: a cost is not one of the two reasons the stages
   topic admits, and a project with that cost can say so on its own entry.
5. **The web formatter's types are `[ts, tsx, javascript, jsx, css]`.**
   *Alternative:* keep `html` and exclude templates by path — rejected: the
   paths are the project's to name and a new template directory would be
   formatted until someone did.
6. **The hosted Ansible linter states `language_version: python3`.** The
   checker parses `language_version` into the hook record and reports the
   hosted Ansible linter without one, under the existing hook-args rule.
   Any stated value satisfies it: a project that pins an interpreter it
   knows every committer has is not overruled.
7. **The topics name the retired tools** — bandit and pyright in
   `python.md` beside their replacements, the hosted `pypa/pip-audit`
   repository beside the local audit, codespell and dprint in `markup.md`'s
   "Tools that leave" — so every retirement the checker reports has its
   reason in the topic it cites.
8. **Linter files are found where their tools find them.** The spelling
   checker's names gain `typos.toml` and a `[tool.typos]` table; the
   markdown linter's lookup follows rumdl's order, reading the house values
   under the found file's prefix (`tool.rumdl.` for the project file), and
   the absent-file finding still asks for `.rumdl.toml`. The development
   group's tools gain `mypy`. The governed names, the topics' `paths:` and
   `hooks.json` gain `typos.toml`, `rumdl.toml`, `.ansible-lint.yml`,
   `.ansible-lint.yaml` and `.hadolint.yml`.
9. **Minor text.** `data.md` points at the manifest section; `python.md`
   drops the release number from a measurement and says mypy without a path
   argument needs `files` in its section; `baseline.md` and `dockerfile.md`
   keep their verification and drop the provenance clause;
   `agent-plugins.md` describes the new validator entry and drops the claim
   that a skill's content is outside the check.
10. **Version.** lint-rules goes to 0.7.0: house entries change, so a
    converged repository meets new findings.

## Risks / Trade-offs

- [`xargs -r` is a GNU extension] → BSD `xargs` accepts `-r` as a no-op and
  never runs on empty input, so the entry behaves the same on macOS.
- [A consumer's configuration still on the old validator entry] → reported
  once as a whole-program finding; the fix is the topic's entry.
- [The dbt templater's cache write is the serial reason, not measured here]
  → the second reason, that `--processes 0` already uses every core, holds
  without it.

## House rules

- lint-rules: this repository's `.pre-commit-config.yaml` takes the new
  validator and justfile entries.
- plugin-rules: rule texts, `paths:` frontmatter, `hooks/hooks.json` and both
  manifests change; manifests parse, hooks stay in exec form.
- python-rules: `src/agent_plugins/lintlint/` and its tests.

None broken.
