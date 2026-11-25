# Design

## Context

Measured against a React and TypeScript package kept in a subdirectory of a
repository whose root holds a Python project:

- The hook runners run every hook from the repository's root and hand it
  root-relative names. The package manager's executor finds its manifest,
  and each tool its configuration, from the working directory.
- `pnpm --dir <dir>`, `npm --prefix <dir>` and `yarn --cwd <dir>` change the
  directory a command runs in; none rewrites file arguments.
- eslint handed a file its own configuration ignores does not fail: it
  prints a warning for that file on every run. prettier skips such a file
  silently.
- `typescript-eslint`'s type-checked sets need type information
  (`parserOptions.projectService`), and a file outside the TypeScript
  project, such as the linter's own configuration, has none: linted under
  those sets it is an error, not a finding.
- A flat configuration extending the core recommended set,
  `strictTypeChecked`, `stylisticTypeChecked` and the React hooks plugin's
  recommended set loads and lints such a package; none of those sets
  carries a formatting rule.
- `lint-lint check` reports nothing on a configuration whose web entries
  are wrapped in `bash -c 'cd <dir> && exec <executor> …'`: the executor's
  name is still visible in the entry.

## Goals / Non-Goals

**Goals:**

- The three gaps ruled in the web topic, each with its reason, and the
  checkable one, the subdirectory entry form, held by a test.

**Non-Goals:**

- Several web packages in one repository. The hook ids are the set's, one
  each; how a second package's hooks are named is left until a repository
  has one.
- A checker rule for the linter's configuration. It is JavaScript, and the
  checker does not evaluate code; the baseline is held by the rule text.
- Attaching the topic on `.prettierignore`: an ignore file is an exclusion,
  which is the project's, and the ratchet has nothing to compare it with.
- Converging any repository to the new baseline.

## Decisions

### 1. File-handed hooks enter the directory in a shell; the whole-program hook uses the executor's flag

`bash -c 'cd web && exec pnpm exec eslint --fix "${@#web/}"' --`, with
`files: ^web/`. No executor flag strips a prefix from file arguments, so
the file-handed hooks need the shell; the idiom is the one the justfile
formatter's entry already uses. The type check is handed no names, so it
needs no shell: `pnpm --dir web run typecheck`.

`files:` is stated on all three. Without it a TypeScript file elsewhere in
the repository is handed over with a name the strip leaves unchanged, and
that name then resolves inside the package's directory, to nothing or to
another file.

Alternative considered: one `cd` idiom for all three. Rejected: it wraps a
command in a shell that has no argument to rewrite, and the substitution
table already varies by package manager.

### 2. Generated files are named twice

In the hook's `exclude:`, because the rule that a generated tree is excluded
from every hook that rewrites binds the configuration, and because eslint
warns on every commit about an ignored file it is handed. In each tool's own
ignore, because the editor and the package's scripts run without the hook's
filter and the topic's first reason for local hooks is that the gate and the
editor agree. Exactly the files, never the directory, as the applying topic
already rules. The type check keeps reading them: it rewrites nothing, and
generated types are part of the program.

### 3. Tests and the in-step check are not derived (owner's decision)

No set of the standard carries a test run, and the applying topic already
calls a generated-file check the project's. The topic gives only the form,
which follows from the stages topic: whole-program, a type filter or, for
the in-step check, the path list of the generator's inputs and outputs; at
commit only when offline and in-process.

### 4. The type-checked strict sets are the baseline (owner's decision)

`strictTypeChecked` and `stylisticTypeChecked` over the files of the
TypeScript project. The type-aware rules are the ones the type check cannot
report, because what they find is not a type error: a promise nobody
awaits, a value of type `any` flowing onward. Cost: each batch of files
builds the type program, so the hook is slower than the syntactic sets.
Alternatives considered: `recommended` (what a bundler's template ships;
no type-aware rule) and `recommendedTypeChecked` (same cost, fewer rules).

Files outside the TypeScript project get the core recommended set alone.
The React hooks set joins where React is a dependency. A bundler's or a
framework's own plugin is the project's.

## Risks / Trade-offs

- [The baseline cannot be checked mechanically] → held by the rule text,
  which attaches on the linter's configuration file.
- [A repository on the syntactic sets meets many findings at its next
  convergence] → convergence is on request, and a rule that fires on
  correct code is switched off once, in the configuration, with its reason.
- [The entry form needs bash] → the baseline set's justfile formatter
  already does.

## House rules

- lint-rules: this repository carries no web signal; its configuration is
  unchanged.
- plugin-rules: two rule texts and both manifests change; the frontmatter
  is untouched.
- python-rules: one test module under `tests/plugins/`.

None broken.
