---
paths:
  - "**/*.py"
---

# Dependency injection

Defaults: deviate where a case warrants it, and say why beside the code.

1. Inject dependencies with the `injector` library: `@inject` on
   constructors, each package's bindings in a `Module` subclass
   (`injector.py`), composed into one top-level `Injector`. A class then
   declares what it needs instead of constructing it, so a test or another
   deployment swaps an implementation by changing a binding, not the class.
2. Build the injector once at startup, so bindings are wired in a single
   place. A singleton belongs to the injector that made it, so a second
   injector would quietly create a second instance.
3. Call `Injector.get(Type)` only at the composition root: an entry point, or
   a framework hook that cannot take constructor arguments. A class that
   looks up its own dependencies hides them from its signature, which is
   what injection exists to show.
