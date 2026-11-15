---
paths:
  - "**/*.py"
---

# File organization

Defaults: deviate where a case warrants it, and say why beside the code.

1. Prefer one class or function per file, named after it. An entity is then
   found from its name alone, and a diff touches only the file of what
   changed. A private helper stays in the module of its only caller: it has
   no name outside that caller to be found by.
2. Re-export a class from its package's `__init__.py`, so callers import from
   the package without depending on its internal layout. Its file's
   snake_case name never equals its CamelCase one, so nothing collides.
3. Import a function from its own module; never re-export it. A function
   shares its file's name, so a re-export replaces the submodule on the
   package: `import pkg.make_invoice as m` and a dotted patch target such as
   `pkg.make_invoice.clock` then reach the function instead of the module,
   and the patch fails.
4. Keep a per-package `types.py` (enums, state) and `consts.py` (module
   constants); put cross-cutting types and consts at the top level. Shared
   definitions then have one predictable home, and modules that need them
   import it without importing each other in a cycle.
5. Give a package an `__init__.py` only for code: re-exports, `__all__`.
   Without one the directory is a namespace package, and an `__init__.py`
   holding only a docstring restates what its modules and spec already say,
   a copy that drifts. A fact about the package belongs in the module where
   it applies, or in the spec. This needs a build backend that names its
   packages rather than finding them by `__init__.py`, and a type checker
   told the source roots (mypy's `explicit_package_bases`). A published
   library keeps its package docstring: `help()` shows it to callers.
