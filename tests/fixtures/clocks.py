from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from time_machine import TimeMachineFixture


@pytest.fixture(scope="session")
def utc() -> dt.datetime:
    """Return a fixed UTC instant without changing the system clock."""
    return dt.datetime(2024, 2, 28, 12, tzinfo=dt.UTC)


@pytest.fixture(scope="session")
def today(utc: dt.datetime) -> dt.date:
    """Return the date of the fixed UTC instant."""
    return utc.date()


@pytest.fixture(scope="session")
def yesterday(today: dt.date) -> dt.date:
    """Return the day before the fixed UTC date."""
    return today - dt.timedelta(days=1)


@pytest.fixture(scope="session")
def tomorrow(today: dt.date) -> dt.date:
    """Return the day after the fixed UTC date."""
    return today + dt.timedelta(days=1)


@pytest.fixture(scope="session")
def month(today: dt.date) -> dt.date:
    """Return the first day of the fixed UTC month."""
    return today.replace(day=1)


@pytest.fixture
def utc_frozen(utc: dt.datetime, time_machine: TimeMachineFixture) -> dt.datetime:
    """Freeze the clock at the fixed UTC instant for this test.

    Returns:
        The frozen UTC instant.
    """
    time_machine.move_to(utc, tick=False)
    return utc
