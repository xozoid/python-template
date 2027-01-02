from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable


class CallableInstance:
    def __call__(self) -> int:
        return 1


@pytest.mark.parametrize("value", [CallableInstance(), partial(int, "1")])
def test_unnamed_callable_uses_default_id(
    value: Callable[[], int],
    request: pytest.FixtureRequest,
) -> None:
    assert request.node.name.startswith("test_unnamed_callable_uses_default_id[value")
    assert value() == 1


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        pytest.param("", "", id="empty"),
        pytest.param("short", "short", id="short"),
        pytest.param("a" * 39, "a" * 39, id="under-40"),
        pytest.param("a" * 40, "a" * 40, id="exactly-40"),
        pytest.param("a" * 41, "a" * 40 + "...", id="over-40"),
        pytest.param("first\nsecond", "first...", id="lf"),
        pytest.param("first\n", "first...", id="trailing-newline"),
        pytest.param("\nsecond", "...", id="leading-newline"),
        pytest.param("first\r\nsecond", "first...", id="crlf"),
        pytest.param("first\rsecond", "first...", id="cr"),
        pytest.param(
            "a" * 40 + "\nsecond",
            "a" * 40 + "...",
            id="exactly-40-before-newline",
        ),
        pytest.param(
            "a" * 41 + "\nsecond",
            "a" * 40 + "...",
            id="over-40-before-newline",
        ),
        pytest.param("é" * 41, "é" * 40 + "...", id="unicode-over-40"),
    ],
)
def test_string_parametrize_id(
    pytestconfig: pytest.Config,
    value: str,
    expected: str,
) -> None:
    result = pytestconfig.hook.pytest_make_parametrize_id(
        config=pytestconfig,
        val=value,
        argname="value",
    )

    assert result == expected
