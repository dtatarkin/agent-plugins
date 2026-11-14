---
paths:
  - "**/*.py"
---

# CLI

Defaults: deviate where a case warrants it, and say why beside the code.

1. Build CLIs with `typer`, not the standard-library `argparse`. Declare each
   command as a type-annotated function: Typer derives the arguments, options,
   help text, and validation from the signature and type hints, so there is no
   parser object to wire up and keep in sync with the function it feeds. The same
   annotations that document the function define the interface, and subcommands,
   shell completion, and coloured help come for free.
2. Use `argparse` only where the standard library is all a script may assume
   (`scripts.md`).
3. An entry point run on a hot path — a hook fired on every edit — pays
   typer's import on every call. Dispatch on its first argument by hand, and
   import and build the typer app only in the branch that needs it.
