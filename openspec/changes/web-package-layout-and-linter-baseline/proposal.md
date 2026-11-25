# Proposal

## Why

The web topic of the lint standard was written against a package at the
repository's root with nothing generated in it. A TypeScript and React
client kept in a subdirectory beside a backend in another language met
three points the topic does not rule on, and each had to be improvised:
entries that only work from the root, generated code the linter and the
formatter must not rewrite, and a linter whose hook is named while its
configuration is left to whatever a bundler's template ships.

## What Changes

- **A package in a subdirectory.** The topic gains the entry form for a
  manifest that is not at the root: the file-handed hooks enter the
  manifest's directory and strip its prefix from the names the runner hands
  over, every web hook is bounded by `files:` to that directory, and the
  whole-program hook names the directory through the package manager's own
  flag. The substitution table gains that flag per package manager.
- **Generated files.** The files a generator writes are named in the
  `exclude:` of the linter and the formatter and, the same files, in each
  tool's own ignore, so that the gate, the editor and the package's scripts
  agree. The type check still reads them.
- **Further gates are the project's, in a stated form.** A unit-test run and
  a check that generated code is in step with its source are not derived by
  the standard. Where a project gates on either, the topic gives the form:
  whole-program, through the package's script, at commit only when it needs
  no browser, server or network; the in-step check compares and writes
  nothing, and is triggered by exactly the generator's inputs and outputs.
  The applying topic's list of what belongs to the project names a test run.
- **The linter's configuration.** The topic states what the flat
  configuration holds: the core recommended set, `typescript-eslint`'s
  `strictTypeChecked` and `stylisticTypeChecked` sets over the files of the
  TypeScript project, the React hooks plugin's recommended set where React
  is a dependency, no formatting rule and so no bridge to the formatter, and
  project restrictions in their own commented configuration objects after
  the baseline.
- The plugin's version is bumped.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `lint-standards`: the web hooks of a package in a subdirectory; the
  exclusion of generated web code; the form of a project's test and in-step
  gates; the web linter's baseline configuration.

## Impact

- `plugins/lint-rules/`: `skills/lint/references/web.md` and `applying.md`,
  both manifests.
- `tests/plugins/test_lint_topic_filters.py`: the subdirectory entries are
  run against a stand-in executor.
- The checker is unchanged: it already accepts the subdirectory form, and
  it does not read a JavaScript configuration.
- Consumers: a repository that follows the topic is asked for nothing new by
  the checker. One whose linter runs the syntactic sets meets new findings
  when it is next converged, which is on request only.
