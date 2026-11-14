---
paths:
  - "**/*.py"
---

# Services / use-cases

Defaults: deviate where a case warrants it, and say why beside the code.

1. Put each service in its own file under `services/`. Business logic then
   has one home, reachable from a request, a command, a task or a test
   without any of them in the way.
2. Write a use-case as a verb-named function: it is an operation, run once
   per call, with nothing to hold between calls. Write a `<Noun>Service`
   class only to wrap a stateful external client, so the connection or
   session is built once and shared through its binding. Callers import
   either one as `file-organization.md` says.
3. Keep a helper that serves one service private (`_`-prefixed) in that
   service's file. It then stays beside its only caller and out of the
   package's import surface.
4. Raise one domain error type, carrying a machine-readable `code`, a
   human-readable `message` and structured `details`. The boundary — an API
   handler, a command — then maps every domain failure to a response or exit
   status in one place.
5. Convert a third-party exception into the domain error at the call that
   raises it, through one converter helper. Callers then depend on no
   vendor's exception hierarchy, and replacing the vendor changes the
   converter alone.
6. Hand long-running work to a task queue instead of running it inside the
   service call. The caller then returns in bounded time, and the work gets
   the queue's retries.
