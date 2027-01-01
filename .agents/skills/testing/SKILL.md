---
name: testing
description: >-
  Adds or updates pytest tests and selects focused verification for changed source,
  fixtures, or test helpers in this repository.
---

# Testing

Read the applicable `conftest.py` files before adding fixtures, and reuse existing
fixtures when they fit the behavior under test. Keep tests organized around the source
they cover; update isolated coverage mappings in `pyproject.toml` when a source file
needs a nonstandard test path.

When changing shared fixtures or test helpers, include affected consumers in focused
verification. Follow `CONTRIBUTING.md` for test and coverage commands, and preserve the
configured coverage gates.
