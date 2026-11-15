## ADDED Requirements

### Requirement: The guard runs in the project environment and fails closed when it cannot start

Each of the guard's commit hooks SHALL run the guard through the project's
environment runner, as the repository's other local hooks run their tools. A
hook that cannot start the guard, because the runner is missing or the
environment cannot be built, SHALL fail the commit and SHALL NOT pass it.
Installing the package SHALL put no command for the guard on `PATH`.

#### Scenario: The hooks run the guard through the runner

- **WHEN** the hook configuration is read
- **THEN** every hook that runs the guard invokes it through the project's
  environment runner, with no fallback that lets the hook pass without
  running it

#### Scenario: The runner is missing

- **WHEN** a committer commits with the hooks installed and the environment
  runner is not on `PATH`
- **THEN** the guard's hooks fail, and the commit is not made

#### Scenario: The package is installed as a tool

- **WHEN** a user installs the repository's package as a tool
- **THEN** no command that runs the guard is added to `PATH`
