from __future__ import annotations

import datetime as dt
from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    import pytest

pytest_plugins = (
    "tests.fixtures.clocks",
    "tests.fixtures.data",
)


def pytest_make_parametrize_id(
    config: pytest.Config,
    val: object,
    argname: str,
) -> str | None:
    if isinstance(val, str):
        first_line = val.splitlines()[0] if val else ""
        prefix = first_line.strip()[:40]
        return prefix + "..." if prefix != val else prefix
    if isinstance(val, dt.date):
        return val.isoformat()
    if isinstance(val, Iterable | Decimal | Path):
        return str(cast("object", val))
    if callable(val):
        name: object = getattr(val, "__name__", None)
        return name if isinstance(name, str) else None
    return None
