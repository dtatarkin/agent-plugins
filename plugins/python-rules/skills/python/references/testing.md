---
paths:
  - "**/tests/**/*.py"
  - "**/test_*.py"
  - "**/*_test.py"
  - "**/conftest.py"
---

# Testing

Defaults: deviate where a case warrants it, and say why beside the code.

1. Prefer pytest with plain `assert`. Pytest rewrites the assertion to show
   both sides on failure, so no `assertEqual` family is needed to get a useful
   message.
2. Mirror the source layout under `tests/`; prefix files `test_<thing>.py`, group
   scenarios in `class Test...`, name methods `test_<scenario>`. The tests for a
   module are then found from its path, and a failure's node id reads as the
   thing and the scenario that broke.
3. Mock external HTTP at the boundary (e.g. pytest-httpserver, requests-mock,
   moto), loading canned responses from a `data/` directory. The code under
   test runs unchanged down to the wire, and tests stay fast and deterministic
   without the network.
4. Build test objects via callable `<thing>_builder` fixtures (sensible
   defaults) plus a concrete `<thing>` fixture, kept in modules under a
   `fixtures/` directory. A test then states only the fields it is about.
5. Register those modules in `pytest_plugins` in the top-level `conftest.py`,
   and nowhere else: pytest refuses `pytest_plugins` in a nested conftest.
   Every test file then shares the same builders without importing them.
6. Give `tests/` no `__init__.py`, and run pytest with
   `--import-mode=importlib` and the rootdir on `pythonpath`. Mirrored suites
   share basenames such as `test_cli.py`, which the default import mode
   refuses without package markers; importlib mode imports each file under a
   unique name, and the rootdir on the path keeps the `pytest_plugins` entries
   importable. A test file then cannot import another, so shared code lives
   in `fixtures/`.
