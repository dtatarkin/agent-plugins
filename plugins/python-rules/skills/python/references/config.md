---
paths:
  - "**/*.py"
---

# Configuration

Defaults: deviate where a case warrants it, and say why beside the code.

1. Validate env-bound configuration through `pydantic-settings` `BaseSettings`
   DTOs — never bare `os.getenv` or untyped config dicts. A missing or malformed
   value then fails once, at startup, with the variable named, instead of deep
   in a request as a `None` or a string where a number was meant.
2. A script held to the standard library (`scripts.md`) has no
   `pydantic-settings`. It reads `os.environ` once, at startup, into typed
   values, and fails there with the variable named — the same guarantee by
   hand.
3. Convert to the units an API expects (e.g. seconds) only at the boundary
   that requires it, so the rest of the code works in one typed
   representation.
