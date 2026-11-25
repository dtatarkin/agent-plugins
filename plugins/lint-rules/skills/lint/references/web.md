---
paths:
  - "**/.pre-commit-config.yaml"
  - "**/eslint.config.*"
  - "**/.eslintrc*"
  - "**/.prettierrc*"
  - "**/prettier.config.*"
---

# Web

Signal: a package manifest beside a package manager's lockfile, with a
TypeScript or JavaScript file (`.ts`, `.tsx`, `.mts`, `.cts`, `.js`, `.jsx`,
`.mjs` or `.cjs`) anywhere under the manifest's directory that the
configuration's top-level exclusion leaves to the hooks. A manifest that pins
only a command-line tool derives nothing — the hooks below would have nothing
to read — though its lockfile still counts as one the repository tracks. A
hook's own `exclude:` does not take a file out of the signal; only the
top-level one does. Stylesheets and HTML templates do not carry the signal:
a server-rendered project's templates are not the web hooks' to read.

Every hook here is **local and runs through the package manager's executor**.
The tools are already pinned in the repository's own lockfile, so a hook
repository would install a second, unrelated copy — and then the gate and the
editor would disagree about the same file.

```yaml
  - repo: local
    hooks:
      - id: eslint
        name: eslint
        entry: pnpm exec eslint --fix
        language: system
        types_or: [ts, tsx, javascript, jsx]

      - id: prettier
        name: prettier
        entry: pnpm exec prettier --write --ignore-unknown
        language: system
        types_or: [ts, tsx, javascript, jsx, css]

      - id: typecheck
        name: typecheck
        entry: pnpm run typecheck
        language: system
        types_or: [ts, tsx]
        pass_filenames: false
```

## The formatter is scoped to code

**Markdown, YAML and JSON are deliberately absent** from the formatter's type
list. Each has a house tool in the markup and baseline topics, and a repository
that lets this formatter near them ends up with two tools rewriting one file in
opposite directions on alternate commits.

**So is HTML.** In a server-rendered project an HTML file is a template, written
in its engine's syntax rather than HTML's, and the signal above already leaves
templates out of this set; a formatter handed one rewrites the template
language it cannot parse.

## The type check is whole-program

`pass_filenames: false`, because the checker reasons about the whole project
and a per-file invocation reports errors that depend on which files were
staged. The type filter keeps it inert on a commit that touches none.

It goes through the package's own script rather than calling the compiler
directly: the script carries the flags the project has agreed on, and
duplicating them in a hook entry is one more copy to drift.

## A package in a subdirectory

The entries above are for a manifest at the repository's root. Where the
package sits in a directory of its own — a client beside a backend in another
language — the runner still starts every hook at the root and hands it names
from the root, while the executor finds its manifest, and each tool its
configuration, from the directory it runs in. So **the hooks that are handed
files enter the manifest's directory and strip its prefix from the names**:

```yaml
      - id: eslint
        name: eslint
        entry: bash -c 'cd web && exec pnpm exec eslint --fix "${@#web/}"' --
        language: system
        files: ^web/
        types_or: [ts, tsx, javascript, jsx]

      - id: prettier
        name: prettier
        entry: bash -c 'cd web && exec pnpm exec prettier --write --ignore-unknown "${@#web/}"' --
        language: system
        files: ^web/
        types_or: [ts, tsx, javascript, jsx, css]

      - id: typecheck
        name: typecheck
        entry: pnpm --dir web run typecheck
        language: system
        files: ^web/
        types_or: [ts, tsx]
        pass_filenames: false
```

`web` stands for the manifest's directory, which is the project's to name.

- **The shell is there for the names, and only for them.** No package manager
  has a flag that rewrites file arguments, so the hooks that take files need
  it. The type check takes none, and names the directory through the
  executor's own flag — the substitutions give it for each package manager.
- **`files:` bounds all three to the directory, beside the type filter.** The
  strip leaves a name outside the directory as it was, and that name then
  resolves inside it — to nothing, or to another file. The boundary is a
  path, which is the case the stages topic keeps `files:` for.

## Generated files

A file a generator writes into the package — types generated from an API
description, a generated client — is **named twice, exactly**:

- **in the `exclude:` of the linter's and the formatter's hooks**, because
  both rewrite and a generated tree is kept from every hook that rewrites.
  The applying topic gives the test that confirms the paths;
- **in each tool's own ignore** — the linter's configuration, the formatter's
  ignore file — because the editor and the package's scripts run without the
  hook's filter, and the gate and the editor must agree here as everywhere.

Neither stands in for the other. With the hook's exclusion alone, the editor
reformats the file on save and the generator puts it back. With the tool's
ignore alone, the linter is handed a file it ignores and says so with a
warning on every commit.

The hook names the file from the repository's root and the tool from the
package's directory. Both name the file, never the directory around it.

**The type check still reads generated files.** It rewrites nothing, and
generated types are part of the program it checks.

## Tests and in-step checks are the project's

**The set carries no test run**, here or in any other topic: how long a
project's tests take, and what they need, is its own to weigh. Nor does it
carry a check that generated code is in step with its source: which generator
and which source is the project's knowledge. A convergence neither adds one
nor takes one away.

Where a project gates a commit on either, the form is the stages topic's
whole-program one, through the package's own script, for the type check's
reasons:

```yaml
      - id: vitest
        name: vitest
        entry: pnpm run test
        language: system
        types_or: [ts, tsx, javascript, jsx, css]
        pass_filenames: false

      - id: client-in-step
        name: client in step with its source
        entry: pnpm run client:check
        language: system
        files: ^(openapi\.json|package\.json|pnpm-lock\.yaml|scripts/generate-client\.mjs|src/api/schema\.d\.ts)$
        pass_filenames: false
```

The ids, the script names and the paths are the project's; a package in a
subdirectory takes the directory flag and the prefix as above.

- **A test run blocks at commit only if it stays inside its own process** —
  no browser, no server, no network. One that needs any of them is not a
  commit check: it runs in the manual stage or outside the hooks.
- **An in-step check compares and writes nothing.** It regenerates, holds the
  result against the committed files, and fails on a difference. Regenerating
  changes what the rest of the package compiles against, so it is run on
  purpose, with the generator's own command, and not as a side effect of a
  commit.
- **It is triggered by exactly the generator's inputs and outputs**: the
  source document, the generator's script, the manifest and the lockfile —
  the generator's version shapes its output — and the generated files, so
  that an edit by hand fails it too. A path list, not a type filter: the
  boundary is those files.

## The linter's configuration

The hook only runs the linter; what it holds a file to is the flat
configuration, `eslint.config.js`, beside the manifest. The baseline:

```js
import js from '@eslint/js'
import { defineConfig, globalIgnores } from 'eslint/config'
import reactHooks from 'eslint-plugin-react-hooks'
import globals from 'globals'
import tseslint from 'typescript-eslint'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      js.configs.recommended,
      tseslint.configs.strictTypeChecked,
      tseslint.configs.stylisticTypeChecked,
      reactHooks.configs.flat.recommended,
    ],
    languageOptions: {
      globals: globals.browser,
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
  },
  {
    files: ['**/*.{js,mjs,cjs}'],
    extends: [js.configs.recommended],
    languageOptions: { globals: globals.node },
  },
])
```

- **The type-checked sets, not the syntactic ones a bundler's template
  ships.** The rules that need types are the ones nothing else in the gate
  has: a promise nobody awaits and a value of type `any` flowing onward are
  not type errors, so the type check passes them. The price is that each
  batch of files builds the type program; the linter is the slower for it,
  and that is accepted.
- **Strict and stylistic together**, as the Python side runs its type gate
  strict. A rule of either that fires on correct code is switched off once,
  in the configuration, with its reason — not suppressed line after line.
- **The type-checked sets cover the files of the TypeScript project, and no
  others.** A file the project's `tsconfig` does not include — the linter's
  own configuration, a build script — has no type information, and linting
  it under those sets is an error rather than a finding. It gets the core
  recommended set, or it joins the project.
- **The hooks set joins where React is a dependency**, and only there. What
  it holds — the order hooks are called in, the dependencies an effect names
  — is invisible to the type check.
- **No formatting rule, and so no bridge to the formatter.** None of these
  sets carries one. Formatting is the formatter's; a formatting rule added
  to the linter is the second tool rewriting one file.
- **The globals follow where the code runs**: the browser's for the
  application, node's for configuration and scripts.

**What a project adds sits after the baseline, in configuration objects of
its own**, each under a comment that gives its reason: a bundler's or a
framework's plugin, an accessibility set, a restriction on an import or a
syntax form the project has decided against — `no-restricted-imports`,
`no-restricted-syntax` — with a message that names what to use instead. They
are the project's, as an allowlist is, and a convergence writes the baseline
and leaves them as they are. **The baseline is never weakened in place**: a
rule switched off goes into such an object, with its reason, where the next
reader finds it.

## Substitutions

The executor follows the lockfile, and nothing else:

| Lockfile | Executor | Script runner | In a directory |
|---|---|---|---|
| pnpm's | `pnpm exec` | `pnpm run` | `pnpm --dir <dir>` |
| npm's | `npm exec` | `npm run` | `npm --prefix <dir>` |
| yarn's | `yarn` | `yarn` | `yarn --cwd <dir>` |

The last column is the whole-program hook's, for a package in a subdirectory;
the flag goes before the command.

None of the three is serial. The first two are handed files, and the hook
runner splits those into batches that share no file, so two copies never
rewrite one file; the third runs once, whole-program.

The justfile formatter of the baseline set calls the task runner **by name**
here: a node lockfile cannot pin it, and the resolution rule says a tool no
lockfile of the repository pins is called by name. No lockfile is added for
lint's sake.
