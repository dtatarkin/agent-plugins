# Design

## Context

plugin-rules v0.1.0 has ten rule files under
`plugins/plugin-rules/skills/plugin/references/`, one per requirement of
`agent-rules-authoring` and `rule-file-frontmatter` as they stood on
2026-11-12. The frontmatter-shape requirement landed later the same day
(65251c3) without a rule file, and nothing noticed: the existing tests
(`test_rule_frontmatter.py`, `test_portable_manifests.py`, the marketplace
and version tests) hold rule-file frontmatter and manifests for every plugin,
but nothing holds plugin-rules to the spec it delivers. See proposal.md for
the full list of findings.

## Goals / Non-Goals

**Goals:**

- Every finding of the review fixed in the plugin's text or frontmatter.
- A test that would have caught the missing rule file and the unbound
  `scope.md`.

**Non-Goals:**

- Rewording rules beyond the findings, or changing other plugins' routers,
  whose descriptions share the long style.
- Checking glob semantics against a running host; the narrowed globs follow
  the same `**/` form the existing ones use.

## Decisions

### 1. The requirement-to-file map lives in the test

The test holds a literal map from each requirement title of the two specs to
its rule file, plus the set of two requirements that describe the plugin
itself. It reads the requirement titles from the main specs under
`openspec/specs/` and fails on a title the map does not know, a mapped title
the specs no longer hold, a mapped file that does not exist, a rule file no
title maps to, or two titles mapping to one file.

Alternative: a marker in each rule file naming its requirement. Rejected —
a rule file names no consuming project and refers to no repository machinery
(`prose.md`), and a spec title is both.

The test reads the main specs, so during this change it sees the requirement
titles as they are before archive. This change modifies requirements but adds
or renames none, so the map is the same on both sides of the archive.

### 2. The binding line opens every rule file's body

Every rule file's first line after its heading opens with `Binds`; the test
checks that string and nothing more. A conventions plugin is defined inline
on every line that binds conventions plugins only:

> Binds conventions plugins only — plugins whose skills carry rules for an
> agent to follow; a plugin whose skills operate a tool is not held to it.

The six files repeat it. That is not a second copy of a rule in the sense of
`canonical-copy.md`: it is each file's statement of its own reach, and a file
attached alone must carry it.

`scope.md` binds "every plugin the rules beside it bind": its globs cover
every file the other rules govern, and it narrows their application rather
than adding a reach of its own.

### 3. Narrowed globs for the root manifest

`**/plugin.json` becomes `plugin.json` and `**/plugins/*/plugin.json` in
`portable-manifest.md`, `scope.md` and the new hook-rule globs. These are the
two places a plugin's root manifest sits: a single-plugin repository's root,
and a marketplace repository's `plugins/<name>/`. `**/.claude-plugin/plugin.json`
stays as it is, since that directory name is specific.

Alternative: keep `**/plugin.json` and accept the noise. Rejected — attachment
is opt-in precisely because every attached word costs attention, and a
Grafana or editor `plugin.json` is common.

### 4. The hooks rule attaches on manifests

`hooks.md` gains `plugin.json`, `**/plugins/*/plugin.json` and
`**/.claude-plugin/plugin.json` in its `paths:`, and its first bullet says
"not inline in a manifest". Writing an inline `hooks` field is the moment the
rule must be in view.

### 5. The Codex marketplace in validation and scope

`manifest-validation.md` names `.agents/plugins/marketplace.json` beside the
Claude marketplace, and gains `**/.agents/plugins/marketplace.json` in its
`paths:`; `scope.md` gains the same glob so it still covers every governed
kind. The test checks that `scope.md`'s globs are a superset of every other
rule file's.

### 6. A sharper router description

`SKILL.md`'s description becomes: "Agent plugin authoring conventions — rule
files, router skills, manifests and hooks. Load when writing or changing a
plugin's skill, rule files, manifests, marketplace or hooks." The manifests
keep their longer description: it is the marketplace listing, not
always-on context, and `test_marketplace_descriptions.py` holds the
marketplace copy to it.

### 7. Version 0.2.0

A new rule file and new attachment are a feature, not a fix: minor bump, in
both manifests, in the commit that changes the plugin. Tagged
`plugin-rules--v0.2.0` once on the trunk.

## Risks / Trade-offs

- [A plugin root manifest in another layout, such as `packages/<name>/plugin.json`,
  no longer attaches the manifest rules] → The router still delivers them;
  attachment is a convenience, not the delivery path.
- [The test's map must be edited whenever a requirement is added or renamed]
  → That is the point: the edit is where the rule file is remembered. The
  failure names the requirement.
- [`plugin.json` as a glob assumes a host matches `paths:` against the path
  relative to the project root] → That is how the existing `**/` globs are
  already read; a host that matched differently would miss them too.

## House rules

- **plugin-rules**: every rule followed — the change is to its own files.
  None broken.
- **python-rules** (the new test): None broken.
- lint-rules and just-rules: not touched.
