"""Holidays H1 prototype — market calendars for XKLS, XSTO and XPHS.

Stdlib-only. Mirrors the ``holidays`` library's dict-like API:
``cal[date]`` returns the holiday name (or raises KeyError), ``date in cal``
tests for a full-day closure, ``cal.get(date)`` returns ``None`` when open.

Scope (see README): this prototype covers ONLY exchanges the GSoC 2026
financial-markets project did NOT do — Bursa Malaysia (XKLS), Nasdaq
Stockholm (XSTO) and the Philippine Stock Exchange (XPHS, in
``philippine_stock_exchange.py``) — plus the business-day engine that
project did not build.

Upstream status (3 Dec 2026 — read before touching the real repo):
XKLS has open PR #4279 (yashgoyal0110) and XSTO was merged upstream
via PR #4278, so both are demo-only here, NOT claims. XPHS is the
honest first lane: no upstream file, no open PR or issue for it.
"""

from __future__ import annotations

import datetime as _dt

__all__ = ["MarketCalendar", "BursaMalaysia", "NasdaqStockholm",
           "PhilippineStockExchange", "MARKETS", "easter_sunday"]


def easter_sunday(year: int) -> _dt.date:
    """Gregorian Easter Sunday (Anonymous / Meeus-Jones-Butcher algorithm)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return _dt.date(year, month, day)


class MarketCalendar:
    """Base class: a dict-like, offline market calendar.

    Subclasses fill ``closures`` (full-day) and ``half_days`` (early close)
    for the years they cover. ``half_day_close`` is the local early-close
    time as an ``HH:MM`` string.
    """

    mic: str = ""
    name: str = ""
    country: str = ""
    timezone: str = ""
    open_time: str = ""
    close_time: str = ""
    half_day_close: str = ""
    # Years for which the calendar is complete (tabulated + computed).
    supported_years: frozenset = frozenset()

    def closures_for_year(self, year: int) -> dict[_dt.date, str]:
        raise NotImplementedError

    def half_days_for_year(self, year: int) -> dict[_dt.date, str]:
        return {}

    # -- dict-like API (mirrors `holidays`) --------------------------------
    def __contains__(self, day) -> bool:
        day = _as_date(day)
        return day in self.closures_for_year(day.year)

    def __getitem__(self, day) -> str:
        day = _as_date(day)
        return self.closures_for_year(day.year)[day]

    def get(self, day, default=None):
        day = _as_date(day)
        return self.closures_for_year(day.year).get(day, default)

    def is_half_day(self, day) -> bool:
        day = _as_date(day)
        return day in self.half_days_for_year(day.year)

    def is_trading_day(self, day) -> bool:
        """A trading day is a weekday that is not a full closure.

        Half-days ARE trading days (shortened session)."""
        day = _as_date(day)
        return day.weekday() < 5 and day not in self

    def trading_days(self, year: int) -> list[_dt.date]:
        """Every trading day of a year, in order (half-days included)."""
        first = _dt.date(year, 1, 1)
        last = _dt.date(year, 12, 31)
        out, day = [], first
        while day <= last:
            if self.is_trading_day(day):
                out.append(day)
            day += _dt.timedelta(days=1)
        return out

    def as_holidays_dict(self, year: int) -> dict[_dt.date, str]:
        """Upstream adapter: the ``{date: name}`` mapping a ``holidays``
        financial-calendar class yields for one year.

        Upstream shape (vacanza/holidays, ``holidays/financial/``):
        each market is a class such as ``NewYorkStockExchange`` with a
        ``_populate`` that fills exactly this kind of mapping, and the
        half-day/early-close data lives alongside it. Porting this
        prototype upstream means moving ``closures_for_year`` into
        ``_populate`` and ``half_days_for_year`` into the market's
        early-close table — no rule changes, only the class shell.
        """
        return self.closures_for_year(year)


def _as_date(day) -> _dt.date:
    if isinstance(day, _dt.datetime):
        return day.date()
    return day


# ---------------------------------------------------------------------------
# Bursa Malaysia — XKLS
# ---------------------------------------------------------------------------
# Primary source: Bursa Malaysia's own closure notices, as republished by
# Bursa's trading-participant circulars and reported from the Exchange's
# media notifications:
#   * "Closure of Bursa Malaysia in conjunction with Thaipusam / Federal
#     Territory" — closed Mon 2 Feb 2026, resume Tue 3 Feb 2026
#     (Phillip Capital archive of Bursa notices,
#     https://www.phillip.com.my/announcement-category/cfd/)
#   * Bursa Malaysia Derivatives TP Circular 12/2026 (18 Mar 2026):
#     closed Fri 20 Mar and Mon 23 Mar 2026 for Hari Raya Aidilfitri
#     (https://www.phillip.com.my/wp-content/uploads/2026/03/TP_Circular_-_122026_CLOSURE_OF_THE_EXCHANGE_FOR_HARI_RAYA_AIDILFITRI_HOLIDAYS_2026.pdf)
#   * Bursa media notification, 20 May 2026 (via BusinessToday,
#     https://www.businesstoday.com.my/2026/05/20/bursa-closure-for-upcoming-king-birthday-and-wesak-public-holidays/):
#     closed Wed 27 May, Mon 1 Jun and Tue 2 Jun 2026, resume 28 May / 3 Jun.
#   * Bursa notice via Phillip: closed Wed 16 Sep 2026 (Malaysia Day).
#   * Bursa notice via Phillip: closed Fri 1 May 2026 (Labour Day).
# Trading hours: Mon-Fri 09:00-12:30 and 14:30-17:00 Asia/Kuala_Lumpur.
# Half-day rule (morning session only, close 12:30): eve of Chinese New
# Year and eve of Hari Raya Aidilfitri — attested by Bursa half-day trading
# on Fri 9 Feb 2024 (eve of CNY) and Tue 4 Jun 2019 (eve of Hari Raya),
# and corroborated by pandas_market_calendars. The eve-of-Hari-Raya
# half-day for 2026 is AMBIGUOUS (the festival date was announced late and
# the derivatives circular closes the day itself), so it is NOT claimed
# for 2026 — see validation_report.md.
# Observed-shift rule: a Federal Territory (Kuala Lumpur) public holiday
# falling on Sunday is observed the following Monday; two holidays
# falling on the same Sunday give ONE observed day (2 Feb 2026 covers
# both Thaipusam and Federal Territory Day, both Sun 1 Feb 2026).
# Bursa follows KL federal holidays, NOT state-only holidays
# (e.g. Good Friday in Sabah/Sarawak is not a Bursa closure).

_XKLS_CLOSURES: dict[int, dict[_dt.date, str]] = {
    # 2018 is transcribed from pandas_market_calendars' XKLS calendar,
    # NOT from Bursa notices — it is included so the GE14 specials sit
    # in a complete year, and is flagged in validation_report.md as
    # needing Bursa-notice confirmation before any upstream use.
    2018: {
        _dt.date(2018, 1, 1): "New Year's Day",
        _dt.date(2018, 1, 31): "Thaipusam",
        _dt.date(2018, 2, 1): "Federal Territory Day",
        _dt.date(2018, 2, 16): "Chinese New Year",
        _dt.date(2018, 5, 1): "Labour Day",
        _dt.date(2018, 5, 29): "Wesak Day",
        _dt.date(2018, 6, 15): "Hari Raya Aidilfitri",
        _dt.date(2018, 8, 22): "Hari Raya Haji (Aidiladha)",
        _dt.date(2018, 8, 31): "National Day",
        _dt.date(2018, 9, 10): "Birthday of Yang di-Pertuan Agong (observed)",
        _dt.date(2018, 9, 11): "Awal Muharram",
        _dt.date(2018, 9, 17): "Malaysia Day (observed)",
        _dt.date(2018, 11, 6): "Deepavali",
        _dt.date(2018, 11, 20): "Prophet Muhammad's Birthday (Maulidur Rasul)",
        _dt.date(2018, 12, 25): "Christmas Day",
    },
    2026: {
        _dt.date(2026, 1, 1): "New Year's Day",
        _dt.date(2026, 2, 2): "Thaipusam and Federal Territory Day (observed)",
        _dt.date(2026, 2, 17): "Chinese New Year",
        _dt.date(2026, 2, 18): "Chinese New Year (2nd day)",
        _dt.date(2026, 3, 20): "Hari Raya Aidilfitri",
        _dt.date(2026, 3, 23): "Hari Raya Aidilfitri (observed)",
        _dt.date(2026, 5, 1): "Labour Day",
        _dt.date(2026, 5, 27): "Hari Raya Haji (Aidiladha)",
        _dt.date(2026, 6, 1): "Birthday of Yang di-Pertuan Agong",
        _dt.date(2026, 6, 2): "Wesak Day (observed)",
        _dt.date(2026, 6, 17): "Awal Muharram",
        _dt.date(2026, 8, 25): "Prophet Muhammad's Birthday (Maulidur Rasul)",
        _dt.date(2026, 8, 31): "National Day",
        _dt.date(2026, 9, 16): "Malaysia Day",
        _dt.date(2026, 11, 9): "Deepavali (observed)",
        _dt.date(2026, 12, 25): "Christmas Day",
    },
    2027: {
        # 2027 Islamic/Chinese dates are PROVISIONAL: they follow the
        # published Malaysian public-holiday list for 2027, but Bursa's
        # own 2027 closure notices had not been issued at build time
        # (28 Nov 2026). Confirm against Bursa notices before relying on
        # them — see README "Honest limits".
        _dt.date(2027, 1, 1): "New Year's Day",
        _dt.date(2027, 1, 22): "Thaipusam",
        _dt.date(2027, 2, 1): "Federal Territory Day",
        _dt.date(2027, 2, 8): "Chinese New Year (observed)",
        _dt.date(2027, 2, 24): "Nuzul Al-Quran",
        _dt.date(2027, 3, 9): "Hari Raya Aidilfitri",
        _dt.date(2027, 3, 10): "Hari Raya Aidilfitri (2nd day)",
        _dt.date(2027, 5, 17): "Hari Raya Haji (Aidiladha)",
        _dt.date(2027, 5, 20): "Wesak Day",
        _dt.date(2027, 6, 7): "Birthday of Yang di-Pertuan Agong",
        _dt.date(2027, 8, 16): "Prophet Muhammad's Birthday (Maulidur Rasul)",
        _dt.date(2027, 8, 31): "National Day",
        _dt.date(2027, 9, 16): "Malaysia Day",
        _dt.date(2027, 10, 28): "Deepavali",
        # Labour Day (Sat 1 May 2027) and Christmas Day (Sat 25 Dec 2027)
        # fall on Saturdays: no weekday closure, no observed shift.
    },
}

_XKLS_HALF_DAYS: dict[int, dict[_dt.date, str]] = {
    2018: {
        _dt.date(2018, 2, 15): "Eve of Chinese New Year",
        _dt.date(2018, 6, 14): "Eve of Hari Raya Aidilfitri",
    },
    2026: {_dt.date(2026, 2, 16): "Eve of Chinese New Year"},
    2027: {
        _dt.date(2027, 2, 5): "Eve of Chinese New Year",
        _dt.date(2027, 3, 8): "Eve of Hari Raya Aidilfitri",
    },
}

# One-off historical closure: GE14. Bursa Malaysia and its subsidiaries
# were closed Thu 10 and Fri 11 May 2018 for the special public holidays
# declared after the 14th General Election, resuming Mon 14 May 2018
# (ASEAN News Today, 11 May 2018: "Bursa to resume on May 14 ... closed
# for two days starting on Thursday, May 10";
# https://aseannewstoday.com/2018/malaysia-morning-news-for-may-11-2/ ;
# UOB Global Economics & Markets Research, 10 May 2018, likewise records
# Malaysian local markets closed 10-11 May;
# https://www.uobgroup.com/web-resources/uobgroup/pdf/research/MO_180510.pdf).
# Polling day Wed 9 May 2018 was itself a public holiday and Bursa was
# closed that day too. These three dates are the prototype's
# historical-closure case: they cannot be derived from any recurring rule.
_XKLS_SPECIAL_CLOSURES: dict[_dt.date, str] = {
    _dt.date(2018, 5, 9): "General Election polling day (public holiday)",
    _dt.date(2018, 5, 10): "Special public holiday — 14th General Election",
    _dt.date(2018, 5, 11): "Special public holiday — 14th General Election",
}

# Fixed-date KL federal holidays, computable for any year. A fixed holiday
# falling on Sunday is observed the following Monday.
_XKLS_FIXED = {
    (1, 1): "New Year's Day",
    (2, 1): "Federal Territory Day",
    (5, 1): "Labour Day",
    (8, 31): "National Day",
    (9, 16): "Malaysia Day",
    (12, 25): "Christmas Day",
}


class BursaMalaysia(MarketCalendar):
    mic = "XKLS"
    name = "Bursa Malaysia"
    country = "Malaysia"
    timezone = "Asia/Kuala_Lumpur"
    open_time = "09:00"
    close_time = "17:00"
    half_day_close = "12:30"
    supported_years = frozenset({2018, 2026, 2027})

    def closures_for_year(self, year: int) -> dict[_dt.date, str]:
        if year in _XKLS_CLOSURES:
            out = dict(_XKLS_CLOSURES[year])
        else:
            # Fixed-date holidays only; lunar/Islamic dates are NOT
            # computable from first principles, so any other year is
            # explicitly partial (see README).
            out = {}
            for (month, day), label in _XKLS_FIXED.items():
                d = _dt.date(year, month, day)
                if d.weekday() == 6:  # Sunday -> observed Monday
                    d = d + _dt.timedelta(days=1)
                out[d] = label + (" (observed)" if d.day != day else "")
        for d, label in _XKLS_SPECIAL_CLOSURES.items():
            if d.year == year:
                out[d] = label
        return dict(sorted(out.items()))

    def half_days_for_year(self, year: int) -> dict[_dt.date, str]:
        return dict(_XKLS_HALF_DAYS.get(year, {}))


# ---------------------------------------------------------------------------
# Nasdaq Stockholm — XSTO
# ---------------------------------------------------------------------------
# Primary source: Nasdaq Nordic Market Model 2026:01 (valid from 2 Mar 2026),
# section 3.6 "Schedule for Holidays": "An Excel file containing all
# non-trading days and half days for current and next year is available at
# Nasdaq Nordic website (http://www.nasdaqomxnordic.com/tradinghours).
# First North follows the main market non-trading days in respective
# country." Half days: pre-close 12:55 CET, closing auction 13:00 CET.
# (https://www.nasdaq.com/docs/2026/03/02/Nasdaq-Nordic-Market-Model-2026-01.pdf)
# Trading hours: Mon-Fri 09:00-17:30 Europe/Stockholm, no lunch break.
# Settlement: T+2; the EU moves to T+1 on 11 Oct 2027 (see engine.py).
#
# Rules, all computable (no tabulation needed):
#   closures: Jan 1, Jan 6 (Epiphany), Good Friday, Easter Monday,
#     May 1, Ascension Day, Jun 6 (National Day), Midsummer Eve (the
#     Friday falling 19-25 Jun), Dec 24, Dec 25, Dec 26 (Boxing Day),
#     Dec 31.
#   half-days (13:00 close): Jan 5 (Epiphany Eve), Maundy Thursday,
#     Apr 30 (Walpurgis Eve), Ascension Eve, day before All Saints' Day
#     (the Friday before the Saturday falling 31 Oct-6 Nov).
#   NO observed shift: a holiday falling on a weekend simply produces no
#   weekday closure (e.g. National Day Sat 6 Jun 2026, Boxing Day Sat
#   26 Dec 2026 — both absent from the 2026 calendar; verified against
#   pandas_market_calendars 2018-2027).
# Historical case (negative): on the COVID crash of 12 Mar 2020 — the
# largest one-day OMXSPI fall in modern times — Nasdaq Stockholm stayed
# OPEN. Nasdaq's President of European Markets, Bjorn Sibbern, 26 Mar 2020:
# "We have no plans on closing our markets at this point"
# (https://www.nasdaq.com/articles/nasdaqs-bjorn-sibbern-on-the-state-of-the-european-markets-2020-03-26).
# The engine must therefore NOT invent a COVID closure; test asserts
# 2020-03-12 is a trading day.

def _midsummer_eve(year: int) -> _dt.date:
    day = _dt.date(year, 6, 19)
    while day.weekday() != 4:  # Friday
        day += _dt.timedelta(days=1)
    return day


def _all_saints_eve(year: int) -> _dt.date:
    # All Saints' Day (Sweden) is the Saturday falling 31 Oct-6 Nov.
    day = _dt.date(year, 10, 31)
    while day.weekday() != 5:  # Saturday
        day += _dt.timedelta(days=1)
    return day - _dt.timedelta(days=1)  # the Friday before it


class NasdaqStockholm(MarketCalendar):
    mic = "XSTO"
    name = "Nasdaq Stockholm"
    country = "Sweden"
    timezone = "Europe/Stockholm"
    open_time = "09:00"
    close_time = "17:30"
    half_day_close = "13:00"
    supported_years = frozenset(range(2000, 2100))

    def closures_for_year(self, year: int) -> dict[_dt.date, str]:
        easter = easter_sunday(year)
        raw = {
            _dt.date(year, 1, 1): "New Year's Day",
            _dt.date(year, 1, 6): "Epiphany",
            easter - _dt.timedelta(days=2): "Good Friday",
            easter + _dt.timedelta(days=1): "Easter Monday",
            _dt.date(year, 5, 1): "Labour Day",
            easter + _dt.timedelta(days=39): "Ascension Day",
            _dt.date(year, 6, 6): "National Day",
            _midsummer_eve(year): "Midsummer Eve",
            _dt.date(year, 12, 24): "Christmas Eve",
            _dt.date(year, 12, 25): "Christmas Day",
            _dt.date(year, 12, 26): "Boxing Day",
            _dt.date(year, 12, 31): "New Year's Eve",
        }
        # No observed shift: keep only closures that fall on weekdays.
        return {d: n for d, n in sorted(raw.items()) if d.weekday() < 5}

    def half_days_for_year(self, year: int) -> dict[_dt.date, str]:
        easter = easter_sunday(year)
        raw = {
            _dt.date(year, 1, 5): "Epiphany Eve",
            easter - _dt.timedelta(days=3): "Maundy Thursday",
            _dt.date(year, 4, 30): "Walpurgis Eve",
            easter + _dt.timedelta(days=38): "Ascension Eve",
            _all_saints_eve(year): "Day before All Saints' Day",
        }
        return {d: n for d, n in sorted(raw.items()) if d.weekday() < 5}


# Imported here, not at the top: philippine_stock_exchange imports
# MarketCalendar and easter_sunday from this module, so it can only
# load once those names exist.
from .philippine_stock_exchange import PhilippineStockExchange  # noqa: E402

MARKETS: dict[str, MarketCalendar] = {
    "XKLS": BursaMalaysia(),
    "XSTO": NasdaqStockholm(),
    # XPHS lives in philippine_stock_exchange.py (its own module: the
    # proclamation-based table and its citations are long enough to
    # deserve the file). Registered here so the engine, CLI and
    # validation harness pick it up with no other change.
    "XPHS": PhilippineStockExchange(),
}
