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

Keep fixture definitions in the nearest applicable `conftest.py`, alongside any pytest
hooks. Put supporting classes, custom types, builders, and substantial helper logic in a
sibling `helpers.py`, and import them into `conftest.py` or tests as needed. Keep simple
setup directly in the fixture; do not create a helper module for trivial fixture bodies.
Tests must not import helpers or types from `conftest.py`.

Reusable fixture bundles may live under `tests/fixtures/` and register through
`pytest_plugins` in the root `conftest.py`. The clock fixtures in `clocks.py` provide
fixed UTC values; request `utc_frozen` when the test also needs the clock frozen.

Bundle shared fixtures when they remove repeated setup or manage a resource lifetime. Do
not add a catalog of unused random values or current dates to the template. Prefer
explicit, deterministic test inputs; add factories or clock-control fixtures when tests
need their behavior. Reuse an existing data-directory fixture rather than adding an
alias for the same path.

When changing shared fixtures or test helpers, include affected consumers in focused
verification. Follow `CONTRIBUTING.md` for test and coverage commands, and preserve the
configured coverage gates.
