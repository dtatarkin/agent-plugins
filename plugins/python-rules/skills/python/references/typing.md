---
paths:
  - "**/*.py"
---

# Typing

Defaults: deviate where a case warrants it, and say why beside the code.

1. Lean on the type checker and modern typed Python: `X | None`, `StrEnum`,
   `datetime.timedelta` for durations, and `NamedTuple`/`dataclass`/Pydantic
   models for structured returns. A precise type lets the checker catch a
   misuse before it runs, and a named field or unit says what a bare tuple,
   string or number of seconds leaves the reader to guess.
2. Check the target version: `X | None` evaluates at runtime from 3.10,
   `StrEnum` exists from 3.11. Below those, write `Optional[X]` where the
   annotation is evaluated, and a `(str, Enum)` subclass.
