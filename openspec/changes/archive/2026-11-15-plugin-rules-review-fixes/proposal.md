# Proposal

## Why

A review of the plugin-rules plugin against its two specs found a requirement
with no rule file, a rule file that breaks the plugin's own prose and binding
rules, rules that miss files they govern or attach on files they do not, and
no test holding the plugin to its spec. The plugin is the authoring contract
every other plugin here follows, so each gap is copied wherever it is read.

## What Changes

- **The frontmatter-shape requirement gains its rule file.** `rule-file-frontmatter`
  gained "A rule file's frontmatter has one written shape" after plugin-rules
  shipped, and no rule file states it. A new `references/frontmatter-shape.md`
  does, with a router row.
- **`scope.md` states what it binds and why.** It says neither, though every
  rule file must say which plugins it binds and give its rationale inline.
- **"Conventions plugin" is defined where it binds.** Six rule files bind
  "conventions plugins only" and none says what one is; each binding line
  gains a short definition, so a file read alone still says whom it binds.
- **The manifest-validation rule covers the Codex marketplace.**
  `.agents/plugins/marketplace.json` is the file Codex prefers, and a
  malformed one fails discovery as silently as the Claude one.
- **The hooks rule attaches on plugin manifests**, where an inline `hooks`
  field — which the rule forbids — would be written, and says so in its text.
- **The broad `**/plugin.json` glob narrows** to a root `plugin.json` and
  `**/plugins/*/plugin.json`, so the rules stop attaching on an unrelated
  `plugin.json` in any project.
- **The router's description is cut to a sharp line** that says when to load
  it.
- **A test holds plugin-rules to its spec**: every requirement of the two
  specs maps to exactly one rule file (two describing the plugin itself
  excepted), every rule file states what it binds, the router indexes every
  rule file, the scope file's globs cover every other file's, and the plugin
  ships nothing but its manifests, router and rule files.
- The plugin's version is bumped to 0.2.0.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `agent-rules-authoring`: the hooks requirement forbids hooks declared
  anywhere but `hooks/hooks.json`; manifest validation covers the Codex
  marketplace; the delivery requirement names the two requirements that have
  no rule file and is held by a test; the attachment requirement defines a
  conventions plugin, attaches the hooks rule on manifests and keeps the
  manifest rules off unrelated `plugin.json` files.

## Impact

- `plugins/plugin-rules/`: `skills/plugin/SKILL.md`, every file under
  `skills/plugin/references/` but `brevity.md` and `canonical-copy.md` beyond
  their binding line, a new `references/frontmatter-shape.md`, both
  manifests.
- `tests/plugins/test_plugin_rules.py`, new.
- Consumers: a plugin that declares hooks inline in its manifest is now told
  not to; a link set made by `scripts/link-rules` picks up the new rule file
  on its next run.
