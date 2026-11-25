# Spec Delta

## ADDED Requirements

### Requirement: The web hooks of a package in a subdirectory run inside it

Where the package manifest that carries the web signal is not at the
repository's root, each web hook SHALL be bounded by `files:` to the
manifest's directory. The hooks that are handed files SHALL enter that
directory and strip its prefix from the names they are handed, and the
whole-program hook SHALL name the directory through the package manager's
own flag.

#### Scenario: The linter is handed a file of the package

- **WHEN** the runner hands the web linter `web/src/main.ts` in a repository
  whose manifest is `web/package.json`
- **THEN** the tool runs with `web` as its working directory and is given
  `src/main.ts`

#### Scenario: A TypeScript file sits outside the package

- **WHEN** a commit changes a TypeScript file that is not under the
  manifest's directory
- **THEN** no web hook runs on it

#### Scenario: The type check of a package in a subdirectory

- **WHEN** the web type check is written for a manifest in `web/`
- **THEN** its entry names the directory through the executor's flag, is
  handed no file names, and is filtered to that directory

### Requirement: Generated web code is excluded in the hook and in the tools

The files a generator writes into a web package SHALL be named in the
`exclude:` of the web linter and the web formatter and, the same files, in
each tool's own ignore, so that the gate, the editor and the package's
scripts leave the same files alone. The web type check SHALL still read
them.

#### Scenario: Types generated from an API description

- **WHEN** a web package holds a file of types its generator writes
- **THEN** the linter's and the formatter's hooks exclude exactly that file,
  the linter's configuration and the formatter's ignore file name it too,
  and the type check reads it

### Requirement: A test run and an in-step check are the project's, in whole-program form

The standard SHALL NOT derive a test run or a check that generated code is
in step with its source. Where a project gates a commit on either, the hook
SHALL run the package's own script through the script runner with
`pass_filenames: false`, and SHALL run at commit only if it needs no
browser, no server and no network. An in-step check SHALL write nothing and
SHALL be triggered by exactly the generator's inputs and outputs.

#### Scenario: A repository is converged with a test hook

- **WHEN** a repository whose configuration carries a unit-test hook is
  converged
- **THEN** the hook is neither required nor removed

#### Scenario: A commit changes the generator's source alone

- **WHEN** a commit changes the document a client is generated from and not
  the generated files
- **THEN** the in-step check runs, fails, and has rewritten nothing

### Requirement: The web linter's configuration holds the house baseline

The web linter's flat configuration SHALL extend the core recommended set
for every file it lints; `typescript-eslint`'s `strictTypeChecked` and
`stylisticTypeChecked` sets, with type information from the project
service, for the files of the TypeScript project; and the React hooks
plugin's recommended set where React is a dependency. It SHALL carry no
formatting rule.

#### Scenario: A TypeScript and React package

- **WHEN** the linter's configuration is written for a package that depends
  on React
- **THEN** its TypeScript files are linted under the two type-checked sets
  and the hooks set, and a file outside the TypeScript project under the
  core recommended set alone

### Requirement: A project's linter rules sit after the baseline, with their reasons

A project's own restrictions and further rule sets SHALL sit in their own
configuration objects after the baseline, each with its reason, and a
baseline rule SHALL be switched off only there, with a reason.

#### Scenario: A project forbids a construct

- **WHEN** a project forbids an import or a syntax form of its own
- **THEN** the restriction is a configuration object of its own after the
  baseline, with a comment giving the reason, and a convergence leaves it
  as it is
