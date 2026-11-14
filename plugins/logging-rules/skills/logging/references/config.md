# Logging — configuration

Recommendations for wiring up logging. Prefer these defaults; deviate when a
situation genuinely warrants it.

1. Configure logging once, centrally: a single `dictConfig` whose structlog
   `ProcessorFormatter` renders stdlib records as JSON in production and as a
   colored console in development. Share it across every entrypoint (web
   server, workers, tasks); never hand-roll handlers or formatters per service
   or per entrypoint. One configuration gives every process one output shape,
   which the log store parses alike; hand-rolled copies drift apart.

2. Give the formatter's processor chain the enrichment every record needs:
   timestamp, log level, logger name, callsite, and merged context variables.
   Added once here, they reach every record whatever its call site wrote.

3. Make the chain surface the call-site payload: copy the record's `extra`
   attributes into the event (structlog's `ExtraAdder`) and lift the `data`
   dict's keys to the event's top level, keys already in the event winning.
   `ProcessorFormatter` builds the event from the message alone, so without
   this step every call site's context is dropped without an error.

4. Drive the configuration from environment variables with a `LOG_` prefix:
   root level, formatter, and per-logger level overrides. An operator then
   changes verbosity or output per deployment without a code change.

5. Use the canonical implementation rather than writing another:
   `biased.logging.configure.configure_logging`, applied once per
   entrypoint and driven by `LoggingConfig` (`LOG_LEVEL`, `LOG_FORMATTER`,
   `LOG_LEVELS__<logger>`, `LOG_COLORS`).

6. A service that needs other defaults subclasses `LoggingConfig` and
   overrides the field defaults. It does not pass them as keyword arguments:
   init keyword arguments beat the environment, so they would silence the
   variables.
