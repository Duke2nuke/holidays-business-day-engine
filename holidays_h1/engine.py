"""Business-day engine — the API layer the GSoC 2026 project did not build.

Functions (all stdlib-only, all offline):

    is_business_day(day, market)      True on a full trading day OR a half-day
    market_status(day, market)        "open" | "half-day" | "closed-weekend"
                                      | "closed-holiday"
    next_business_day(day, market, n=1)
    previous_business_day(day, market, n=1)
    add_business_days(day, market, n) n may be negative; n=0 returns the day
                                      itself if it is a business day, else the
                                      next business day
    business_days_between(start, end, market)
    settlement_date(trade_date, market, lag=2)
                                      T+lag business days. Default T+2, the
                                      settlement cycle for both XKLS and XSTO
                                      in 2026. NOTE: the EU moves to T+1 on
                                      11 Oct 2027, so callers settling XSTO
                                      trades on/after that date must pass
                                      lag=1 — the engine does not silently
                                      switch a convention it has not verified
                                      against the exchange's own notice.
    trading_day_table(market, year, month)
                                      one row per calendar day of the month

``market`` is a MIC string ("XKLS" / "XSTO") or a MarketCalendar instance.
"""

from __future__ import annotations

import datetime as _dt

from .calendars import MARKETS, MarketCalendar

__all__ = [
    "is_business_day", "market_status", "next_business_day",
    "previous_business_day", "add_business_days", "business_days_between",
    "settlement_date", "trading_day_table",
]


def _cal(market) -> MarketCalendar:
    if isinstance(market, MarketCalendar):
        return market
    try:
        return MARKETS[market.upper()]
    except (AttributeError, KeyError):
        raise ValueError(
            f"unknown market {market!r}; supported: {sorted(MARKETS)}"
        ) from None


def _as_date(day) -> _dt.date:
    if isinstance(day, _dt.datetime):
        return day.date()
    if isinstance(day, str):
        return _dt.date.fromisoformat(day)
    return day


def market_status(day, market) -> str:
    """One of "open", "half-day", "closed-weekend", "closed-holiday"."""
    cal = _cal(market)
    day = _as_date(day)
    if day.weekday() >= 5:
        return "closed-weekend"
    if day in cal:
        return "closed-holiday"
    if cal.is_half_day(day):
        return "half-day"
    return "open"


def is_business_day(day, market) -> bool:
    """True if the market trades that day — including half-days.

    A half-day is a business day for settlement purposes: trades made
    that morning still settle, and the day still counts in T+N counts.
    """
    return market_status(day, market) in ("open", "half-day")


def _step(day: _dt.date, cal: MarketCalendar, direction: int) -> _dt.date:
    day = day + _dt.timedelta(days=direction)
    while not cal.is_trading_day(day):
        day += _dt.timedelta(days=direction)
    return day


def next_business_day(day, market, n: int = 1) -> _dt.date:
    """The n-th business day strictly after ``day`` (n >= 1)."""
    if n < 1:
        raise ValueError("n must be >= 1 for next_business_day")
    cal, day = _cal(market), _as_date(day)
    for _ in range(n):
        day = _step(day, cal, +1)
    return day


def previous_business_day(day, market, n: int = 1) -> _dt.date:
    """The n-th business day strictly before ``day`` (n >= 1)."""
    if n < 1:
        raise ValueError("n must be >= 1 for previous_business_day")
    cal, day = _cal(market), _as_date(day)
    for _ in range(n):
        day = _step(day, cal, -1)
    return day


def add_business_days(day, market, n: int) -> _dt.date:
    """Add n business days. n=0 returns the day itself if it trades,
    otherwise the next business day; negative n walks backwards."""
    cal, day = _cal(market), _as_date(day)
    if n == 0:
        return day if cal.is_trading_day(day) else _step(day, cal, +1)
    direction = +1 if n > 0 else -1
    for _ in range(abs(n)):
        day = _step(day, cal, direction)
    return day


def business_days_between(start, end, market) -> int:
    """Business days in (start, end] — i.e. how many trading days you
    wait if you trade on ``start`` and count forward to ``end``."""
    cal = _cal(market)
    start, end = _as_date(start), _as_date(end)
    if end < start:
        return -business_days_between(end, start, market)
    count, day = 0, start
    while day < end:
        day += _dt.timedelta(days=1)
        if cal.is_trading_day(day):
            count += 1
    return count


def settlement_date(trade_date, market, lag: int = 2) -> _dt.date:
    """Trade date + ``lag`` business days (T+lag).

    Default lag=2 (T+2) is correct for XKLS and for XSTO in 2026.
    The EU's move to T+1 on 11 Oct 2027 is NOT auto-applied: pass
    lag=1 explicitly for XSTO trades settling on/after that date.
    """
    if lag < 0:
        raise ValueError("settlement lag must be >= 0")
    trade_date = _as_date(trade_date)
    if lag == 0:
        return trade_date
    return add_business_days(trade_date, market, lag)


def trading_day_table(market, year: int, month: int) -> list[dict]:
    """One row per calendar day: date, weekday, status, holiday name."""
    cal = _cal(market)
    first = _dt.date(year, month, 1)
    if month == 12:
        last = _dt.date(year, 12, 31)
    else:
        last = _dt.date(year, month + 1, 1) - _dt.timedelta(days=1)
    rows, day = [], first
    while day <= last:
        status = market_status(day, market)
        rows.append({
            "date": day,
            "weekday": day.strftime("%a"),
            "status": status,
            "holiday": cal.get(day) or (
                cal.half_days_for_year(day.year).get(day, "") if status == "half-day" else ""
            ),
        })
        day += _dt.timedelta(days=1)
    return rows
