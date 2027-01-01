from __future__ import annotations

import datetime as dt
import time


def test_utc_is_timezone_aware(utc: dt.datetime) -> None:
    assert utc.tzinfo is dt.UTC


def test_today_uses_utc_date(today: dt.date, utc: dt.datetime) -> None:
    assert today == utc.date()


def test_yesterday_follows_today(yesterday: dt.date, today: dt.date) -> None:
    assert today - yesterday == dt.timedelta(days=1)


def test_tomorrow_follows_today(tomorrow: dt.date, today: dt.date) -> None:
    assert tomorrow - today == dt.timedelta(days=1)


def test_month_starts_on_first_day(month: dt.date, today: dt.date) -> None:
    assert month.day == 1
    assert month.month == today.month
    assert month.year == today.year


def test_utc_frozen_stops_clock(utc_frozen: dt.datetime, utc: dt.datetime) -> None:
    first = dt.datetime.now(dt.UTC)
    second = dt.datetime.now(dt.UTC)

    assert utc_frozen == utc
    assert first == utc_frozen
    assert second == first
    assert time.time() == utc_frozen.timestamp()
