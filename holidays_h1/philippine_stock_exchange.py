"""Philippine Stock Exchange — XPHS.

Stdlib-only, same shape as the other calendars in this prototype
(see ``calendars.py`` for the base class and the dict-like API).

Why this market is the hard one: almost nothing about the PSE calendar
is computable from first principles. The dates come from an annual
presidential proclamation, and the two Eid dates are set by a *separate*
proclamation issued only weeks ahead, once the Islamic dates are
determined. A rule table that pretends to compute them is a fake.
So this calendar is honest about what it is: a tabulated year for
every year the proclamation exists, a fixed-date fallback for other
years that is explicitly partial, and nothing invented.

Sources (primary first):
  * Proclamation No. 1006, 3 Sep 2025 — regular holidays and special
    (non-working) days for 2026: 10 regular holidays, 8 special
    non-working days, EDSA People Power Anniversary (25 Feb) as a
    special *working* day (market open), Eid'l Fitr / Eid'l Adha to be
    declared separately.
    (Supreme Court E-Library,
    https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/7/99678)
  * Proclamation No. 1427, 8 Sep 2026 — the same list for 2027: 10
    regular holidays, 4 special non-working days, 4 additional special
    non-working days, EDSA (25 Feb) again a special working day, Eid
    dates again to be declared separately.
    (https://batas.org/library/6ead5118fbcc/pdf/)
  * PSE memoranda (the exchange's own notices, issued month by month):
      - CN-No. 2026-0034, 27 Jul 2026: no trading Fri 21 Aug 2026
        (Ninoy Aquino Day) and Mon 31 Aug 2026 (National Heroes Day).
      - CN-No. 2026-0052, 26 Oct 2026: no trading Mon 2 Nov 2026
        (All Souls' Day) and Mon 30 Nov 2026 (Bonifacio Day), per
        Proclamation No. 1006.
      - CN-No. 2026-0059, 23 Nov 2026: no trading Tue 8 Dec 2026
        (Feast of the Immaculate Conception), Thu 24 Dec 2026
        (Christmas Eve), Fri 25 Dec 2026 (Christmas Day), Wed 30 Dec
        2026 (Rizal Day), Thu 31 Dec 2026 (Last Day of the Year),
        Fri 1 Jan 2027 (New Year's Day), per Proclamations
        Nos. 1006 and 1427.
  * Eid dates for 2026 (Fri 20 Mar 2026 Eid'l Fitr, Wed 27 May 2026
    Eid'l Adha): declared by proclamation; transcribed in
    https://pseye.site/trading-holidays and independently matched by
    the ummalqura-based tables in exchange_calendars' XPHS calendar
    (2026-03-20 and 2026-05-27). Two independent sources agree.
  * Trading hours Mon-Fri 09:30-15:30 Asia/Manila
    (exchange_calendars XPHS docstring; marketcalendars.com PSE page).
  * Half-days: the market has no regularly scheduled half-days —
    a day is a full session or a full closure
    ("The exchange either runs a full session or is closed for the
    whole day", https://pseye.site/trading-holidays; the
    exchange_calendars XPHS docstring likewise lists
    "Early Closes: None"). Exception: two shortened sessions,
    24 and 31 Dec 2021, recorded in upstream PR #4364 — outside
    this prototype's supported years (2026-2027), so not encoded here.

Rules that shape the table:
  * Regular holidays AND special (non-working) days are both full
    closures. The EDSA anniversary is a special *working* day, so the
    market is OPEN on 25 Feb in both years — a test locks this in.
  * NO observed shift: a holiday falling on a weekend simply produces
    no weekday closure. 2026: Black Saturday (Sat 4 Apr) and All
    Saints' Day (Sun 1 Nov) are not weekday closures. 2027: Chinese
    New Year (Sat 6 Feb), Black Saturday (Sat 27 Mar), Labor Day
    (Sat 1 May), Independence Day (Sat 12 Jun), Ninoy Aquino Day
    (Sat 21 Aug) and Christmas Day (Sat 25 Dec) are not weekday
    closures. This is the opposite of Bursa's Sunday-to-Monday shift
    and is the point: the rule has to be read off the proclamation,
    not assumed from another market.
  * National Heroes Day is the last Monday of August (RA 9492) —
    the one movable fixed-date rule in the set.
  * 2027 Eid dates are NOT in this table: Proclamation No. 1427
    says they "shall hereafter be issued after the approximate dates
    of the Islamic holidays have been determined". The
    exchange_calendars XPHS calendar *estimates* them (Eid'l Fitr
    10 Mar 2027, Eid'l Adha 17 May 2027, ummalqura-based) and so does
    marketcalendars.com — this prototype does NOT copy an estimate
    into a closure list. See validation_report.md: the 2027
    cross-check flags exactly those two dates.
  * 2027 trading-day count (249) is therefore provisional: it drops
    by 1-2 if the Eid proclamations land on weekdays.

Historical case — the COVID suspension, 17-18 Mar 2020. The PSE
suspended trading for two days when Luzon went into enhanced
community quarantine — the first market in the world to shut
entirely for COVID-19 — and resumed Thu 19 Mar 2020 with shortened
hours (09:30-13:00) and remote-only trading:
  * PSE Memorandum CN-No. 2020-0021, 16 Mar 2020 (suspension);
  * PSE Memorandum CN-No. 2020-0025, 17 Mar 2020 (resumption):
    "trading ... will resume on Thursday, March 19, 2020. The
    shortened trading hours to be observed shall be as follows:
    9:00 a.m. Pre-Open, 9:30 a.m. Market Open, ... 1:00 p.m.
    Market Close"
    (https://documents.pse.com.ph/CircularOPSPDF/CN-2020-0025.pdf)
  No recurring rule produces these two dates; they are tabulated as
  specials, exactly like the XKLS GE14 case. 19 Mar 2020 itself
  traded (shortened session), so it is NOT a closure — a test
  asserts it is a trading day. 2020 as a whole is NOT a complete
  year in this prototype (only the specials plus the law-fixed
  fallback); supported_years is {2026, 2027}.
"""

from __future__ import annotations

import datetime as _dt

from .calendars import MarketCalendar, easter_sunday

__all__ = ["PhilippineStockExchange"]


_XPHS_CLOSURES: dict[int, dict[_dt.date, str]] = {
    # 2026 — Proclamation No. 1006 (10 regular + 8 special
    # non-working days) plus the two Eid dates declared by separate
    # proclamation. 18 weekday closures; Black Saturday (Sat 4 Apr)
    # and All Saints' Day (Sun 1 Nov) fall on weekends and produce no
    # weekday closure (no observed shift — see module docstring).
    2026: {
        _dt.date(2026, 1, 1): "New Year's Day",
        _dt.date(2026, 2, 17): "Chinese New Year",
        _dt.date(2026, 3, 20): "Eid'l Fitr",
        _dt.date(2026, 4, 2): "Maundy Thursday",
        _dt.date(2026, 4, 3): "Good Friday",
        _dt.date(2026, 4, 9): "Araw ng Kagitingan",
        _dt.date(2026, 5, 1): "Labor Day",
        _dt.date(2026, 5, 27): "Eid'l Adha",
        _dt.date(2026, 6, 12): "Independence Day",
        _dt.date(2026, 8, 21): "Ninoy Aquino Day",
        _dt.date(2026, 8, 31): "National Heroes Day",
        _dt.date(2026, 11, 2): "All Souls' Day",
        _dt.date(2026, 11, 30): "Bonifacio Day",
        _dt.date(2026, 12, 8): "Feast of the Immaculate Conception",
        _dt.date(2026, 12, 24): "Christmas Eve",
        _dt.date(2026, 12, 25): "Christmas Day",
        _dt.date(2026, 12, 30): "Rizal Day",
        _dt.date(2026, 12, 31): "Last Day of the Year",
    },
    # 2027 — Proclamation No. 1427. 12 weekday closures. Eid'l Fitr
    # and Eid'l Adha are NOT yet proclaimed and are NOT in this table
    # (see module docstring); the 249 trading-day count is
    # provisional until they are declared. Weekend holidays with no
    # weekday closure: Chinese New Year (Sat 6 Feb), Black Saturday
    # (Sat 27 Mar), Labor Day (Sat 1 May), Independence Day
    # (Sat 12 Jun), Ninoy Aquino Day (Sat 21 Aug), Christmas Day
    # (Sat 25 Dec).
    2027: {
        _dt.date(2027, 1, 1): "New Year's Day",
        _dt.date(2027, 3, 25): "Maundy Thursday",
        _dt.date(2027, 3, 26): "Good Friday",
        _dt.date(2027, 4, 9): "Araw ng Kagitingan",
        _dt.date(2027, 8, 30): "National Heroes Day",
        _dt.date(2027, 11, 1): "All Saints' Day",
        _dt.date(2027, 11, 2): "All Souls' Day",
        _dt.date(2027, 11, 30): "Bonifacio Day",
        _dt.date(2027, 12, 8): "Feast of the Immaculate Conception",
        _dt.date(2027, 12, 24): "Christmas Eve",
        _dt.date(2027, 12, 30): "Rizal Day",
        _dt.date(2027, 12, 31): "Last Day of the Year",
    },
}

# One-off historical closure: the COVID-19 suspension, Tue 17 and
# Wed 18 Mar 2020 (see module docstring). Trading resumed Thu 19 Mar
# 2020 on shortened hours — that day is a trading day, not a closure.
_XPHS_SPECIAL_CLOSURES: dict[_dt.date, str] = {
    _dt.date(2020, 3, 17): "COVID-19 lockdown — trading suspended",
    _dt.date(2020, 3, 18): "COVID-19 lockdown — trading suspended",
}

# Fixed by law, so computable for any year. RA 9492 fixes National
# Heroes Day to the last Monday of August; RA 10966 fixes 8 December
# as a special non-working holiday. Everything else in the
# proclamation — Chinese New Year, Black Saturday, All Souls' Day,
# Christmas Eve, Last Day of the Year, Ninoy Aquino Day, All Saints'
# Day, and both Eid dates — is declared annually and is NOT in this
# fallback: any non-tabulated year is explicitly partial.
_XPHS_FIXED = {
    (1, 1): "New Year's Day",
    (5, 1): "Labor Day",
    (6, 12): "Independence Day",
    (11, 30): "Bonifacio Day",
    (12, 8): "Feast of the Immaculate Conception",
    (12, 25): "Christmas Day",
    (12, 30): "Rizal Day",
}


def _last_monday_of_august(year: int) -> _dt.date:
    day = _dt.date(year, 8, 31)
    while day.weekday() != 0:  # Monday
        day -= _dt.timedelta(days=1)
    return day


class PhilippineStockExchange(MarketCalendar):
    mic = "XPHS"
    name = "Philippine Stock Exchange"
    country = "Philippines"
    timezone = "Asia/Manila"
    open_time = "09:30"
    close_time = "15:30"
    half_day_close = ""
    supported_years = frozenset({2026, 2027})

    def closures_for_year(self, year: int) -> dict[_dt.date, str]:
        if year in _XPHS_CLOSURES:
            out = dict(_XPHS_CLOSURES[year])
        else:
            # Law-fixed dates only; a holiday falling on a weekend
            # produces NO weekday closure (no observed shift).
            out = {}
            for (month, day), label in _XPHS_FIXED.items():
                d = _dt.date(year, month, day)
                if d.weekday() < 5:
                    out[d] = label
            out[_last_monday_of_august(year)] = "National Heroes Day"
            easter = easter_sunday(year)
            out[easter - _dt.timedelta(days=3)] = "Maundy Thursday"
            out[easter - _dt.timedelta(days=2)] = "Good Friday"
        for d, label in _XPHS_SPECIAL_CLOSURES.items():
            if d.year == year:
                out[d] = label
        return dict(sorted(out.items()))

    def half_days_for_year(self, year: int) -> dict[_dt.date, str]:
        # No regularly scheduled half-days: a day is a full session or
        # a full closure (see module docstring). The two shortened
        # sessions of 24 and 31 Dec 2021 are outside the supported
        # years (2026-2027), so they are not encoded here. The Mar-Apr
        # 2020 shortened sessions (09:30-13:00) were a temporary
        # emergency schedule, not calendar half-days, so they are not
        # encoded here either.
        return {}
