# Logging — call sites

Recommendations for emitting logs. Prefer these defaults; deviate when a
situation genuinely warrants it.

1. Obtain loggers from the stdlib: `from logging import getLogger` and a
   module-level `log = getLogger(__name__)`. Name the variable `log` (not
   `logger`) in every module, so one name finds every call site, and always
   pass `__name__`, so per-logger level overrides address the module by its
   import path. Do not call `structlog.get_logger()` in application code —
   structured rendering is wired at the formatter layer, so application code
   logs through plain stdlib loggers.

2. The message is a constant snake_case **event identifier** (e.g.
   `"webhook_received"`), not a human-readable sentence: lowercase, no spaces.
   It is the only positional argument — no `%`-style arguments, no f-string,
   no `.format()`, no concatenation. A log store groups and counts by the
   event; a value interpolated into it splits one event into as many as there
   are values and hides the value from field queries. Values belong in
   structured data (rule 3).

3. Attach contextual key/value data through stdlib's `extra`, under a single
   `data` key: `extra=dict(data=dict(field=value, ...))`. The `data` wrapper
   keeps context keys clear of `LogRecord`'s own attributes — a top-level
   `extra` key such as `name`, `message` or `args` raises `KeyError` at the
   call — and gives the formatter one key to lift into the event. Build both
   dicts with the `dict(...)` constructor, not `{...}` literals: keyword
   arguments force each field name to be a valid identifier, which keeps it
   queryable in the log store without quoting.

4. Serialize pydantic models with `.model_dump(mode="json")` before logging —
   never pass the model object, and never the default Python-mode dump. Both
   leave `datetime`, `UUID` and `Decimal` objects in the payload, which a
   renderer without a custom encoder prints as their `repr`; the JSON-mode
   dump renders the same under every renderer.

5. Never add the fields the configured processor chain already adds to every
   record — timestamp, level, logger name, callsite, bound context variables —
   and never use their keys (`event`, `level`, `timestamp`, `logger`) as
   `data` fields. A manual copy duplicates or contradicts the enriched value,
   and a `data` field whose key the event already holds is dropped when the
   payload is lifted.

6. In `except` blocks, log a snake_case event named `<operation>_error`. Use
   `log.exception(event, ...)` to capture the active exception implicitly, or
   pass `exc_info=exc` explicitly when logging a caught exception below ERROR
   level (e.g. `log.debug("validate_cache_record_error", exc_info=exc)` for
   expected, recoverable noise).

7. Choose level by intent:
   - `debug` — expected, recoverable noise (e.g. cache-record validation failures).
   - `info` — normal lifecycle events (received, processed, completed).
   - `warning` — recoverable anomalies, retried conditions, and input a caller
     sent that was rejected: the caller caused it, so it must not page anyone.
   - `error` — unexpected but handled states the service itself should never
     reach (an unknown status from upstream, a record that must exist but
     does not).
   - `exception` — a caught exception inside an `except` block.

   Never use `log.warn` — a deprecated alias of `warning`. Never use
   `critical`: a state the process cannot survive is signalled by raising and
   letting it fail, which the top-level handler logs, and a level above
   `error` gives alerting nothing to act on that `error` does not.
