# Spec Delta

## MODIFIED Requirements

### Requirement: A plugin may ship hooks

A plugin MAY ship hooks in `hooks/hooks.json` at its root, and SHALL declare
them nowhere else: not inline in a manifest, not at another path. Its hooks
SHALL run only in projects where the plugin is enabled, and each hook command
SHALL resolve to a script inside the plugin or to one of this repository's
console scripts. Each hook SHALL be declared in exec form — the command and its
arguments given separately — so that no shell, and no shell prefix a project
sets, stands between the harness and the command. Because a hook that fails
does so silently, a plugin's hooks SHALL be proven by observing their effect in
a running session, never inferred from the file's presence.

#### Scenario: A plugin with hooks is enabled

- **WHEN** a plugin shipping `hooks/hooks.json` is enabled in a project
- **THEN** its hooks run in that project's sessions, including their subagents,
  and in no project where the plugin is not enabled

#### Scenario: A hook is declared outside the hook file

- **WHEN** a plugin declares a hook inline in its manifest, or in a file other
  than `hooks/hooks.json`
- **THEN** the hooks rule is broken, and the hook moves into
  `hooks/hooks.json`

#### Scenario: A project wraps shell commands in a prefix

- **WHEN** a plugin hook runs in a project whose settings route shell commands
  through a shell prefix
- **THEN** the hook's command runs directly, unwrapped, and its output reaches
  the harness unmixed with the prefix's

#### Scenario: A hook command does not resolve

- **WHEN** a hook names a command that is not installed on the machine
- **THEN** the failure is found by observing in a session that the hook's
  effect is missing, not assumed away because the file exists

#### Scenario: A hook is in shell form or names nothing that resolves

- **WHEN** a plugin's `hooks/hooks.json` declares a hook without separate
  arguments, or one whose command is neither a file inside the plugin nor a
  console script this repository installs
- **THEN** the repository's tests fail, naming the event and the command

### Requirement: Manifests are validated before commit

Both marketplace manifests — `.claude-plugin/marketplace.json` and
`.agents/plugins/marketplace.json` — every plugin manifest, and every plugin's
`hooks/hooks.json` SHALL be confirmed to parse before being committed, because
a malformed file of any of these kinds fails plugin discovery silently rather
than loudly.

#### Scenario: A manifest is added or edited

- **WHEN** `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`
  or any `.claude-plugin/plugin.json` is created or changed
- **THEN** the file SHALL be parsed successfully before the change is committed

#### Scenario: A hook file is added or edited

- **WHEN** any plugin's `hooks/hooks.json` is created or changed
- **THEN** the file SHALL be parsed successfully before the change is committed

### Requirement: The authoring requirements are delivered as the conventions plugin plugin-rules

This spec's requirements and those of `rule-file-frontmatter` SHALL be
delivered as the portable conventions plugin `plugin-rules`: one router skill,
`plugin-rules:plugin`, whose body is a topic index, and exactly one rule file
per requirement, each tool-neutral in the sense above and stating its
rationale inline. Two requirements describe the plugin itself and have no rule
file: this one, and "The authoring rules attach on the plugin files they
govern". The plugin SHALL ship no hooks and no checker: nothing but its two
manifests, its router and its rule files. The repository's tests SHALL hold
this, naming the requirement or file at fault.

#### Scenario: A rule of the authoring contract is looked for

- **WHEN** any requirement of this spec or of `rule-file-frontmatter`, but the
  two that describe the plugin itself, is looked for in its working form
- **THEN** it is stated in exactly one rule file of `plugin-rules`, and the
  router names that file without restating it

#### Scenario: A requirement is added or removed

- **WHEN** a requirement is added to or removed from this spec or
  `rule-file-frontmatter`
- **THEN** the same change adds or removes its rule file in `plugin-rules` and
  the router's index entry for it

#### Scenario: A requirement has no rule file

- **WHEN** a requirement of either spec, but the two that describe the plugin
  itself, is stated in no rule file of `plugin-rules`, or a rule file states
  no requirement
- **THEN** the repository's tests fail, naming the requirement or the file

#### Scenario: The router misses a rule file

- **WHEN** a rule file of `plugin-rules` has no row in the router's index, or
  a row names a file that does not exist
- **THEN** the repository's tests fail, naming the file

#### Scenario: The plugin ships something else

- **WHEN** `plugins/plugin-rules/` holds a file other than its two manifests,
  its `SKILL.md` and its `references/*.md`
- **THEN** the repository's tests fail, naming the file

#### Scenario: The plugin is enabled

- **WHEN** a project enables `plugin-rules`
- **THEN** its router is available and no hook of the plugin runs, because it
  ships none

### Requirement: The authoring rules attach on the plugin files they govern

Each rule file of `plugin-rules` SHALL carry `paths:` frontmatter naming the
plugin files its requirement governs: a skill's `SKILL.md`, its references,
plugin or marketplace manifests, or `hooks/hooks.json`. A root `plugin.json`
is named only where a plugin keeps it — at the project root, or in a directory
under a `plugins/` directory — so the rules stay off unrelated `plugin.json`
files. The manifest and hook rules SHALL bind every plugin; the router and
rule-file rules SHALL bind conventions plugins only — plugins whose skills
carry rules for an agent to follow — and each rule file SHALL open its body by
saying which it binds, defining a conventions plugin where it binds those
only. The repository's tests SHALL fail on a rule file that does not.

#### Scenario: A plugin's skill or rule file is read

- **WHEN** path-scoped attachment of the rule files is set up and an agent
  reads a `SKILL.md` or a file under a skill's `references/`
- **THEN** the rules on router skills and rule files attach, together with the
  scope statement
- **AND** each says it binds conventions plugins only, and what one is

#### Scenario: A plugin manifest or hook file is read

- **WHEN** path-scoped attachment of the rule files is set up and an agent
  reads a plugin manifest, a marketplace manifest or a `hooks/hooks.json`
- **THEN** the rules on manifests, hooks and their validation attach,
  whatever kind of plugin the file belongs to
- **AND** the hooks rule is among them when the file is a plugin manifest

#### Scenario: An unrelated plugin.json is read

- **WHEN** path-scoped attachment of the rule files is set up and an agent
  reads a `plugin.json` that is neither at the project root, nor in a
  `.claude-plugin/` directory, nor in a directory under a `plugins/` directory
- **THEN** no rule file of `plugin-rules` attaches

#### Scenario: A rule file does not say what it binds

- **WHEN** the first line of a `plugin-rules` rule file's body after its
  heading does not open with `Binds`
- **THEN** the repository's tests fail, naming the file

#### Scenario: A session has no path-scoped attachment

- **WHEN** a session has no path-scoped attachment of the rule files
- **THEN** reading a plugin file attaches nothing, and the router delivers the
  rules in projects that enable the plugin
