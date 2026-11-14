---
paths:
  - "**/*.py"
---

# Error handling

Defaults: deviate where a case warrants it, and say why beside the code.

1. Signal failure by raising an exception — never by returning it. No error
   sentinels, status codes, `(value, error)` tuples, or `Result`/`Either`
   wrappers. Raising keeps the happy path free of error-checking, makes a failure
   impossible to ignore silently, and unwinds to the nearest handler without
   manual propagation. A returned `None`/empty value is for an expected
   *absence*, not a failure.
