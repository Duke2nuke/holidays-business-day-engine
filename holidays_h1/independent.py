"""Independent second implementation, for the validation harness.

This file is deliberately written WITHOUT importing calendars.py: it
re-derives both markets' closures from the source lists by a different
route (a flat, hand-transcribed per-year table for XKLS, and a from-scratch
Easter/Midsummer computation for XSTO), so that a bug in the main
implementation's rule code cannot silently agree with itself.

It is the fallback cross-check when pandas_market_calendars is not
installed. It is NOT an external source — the README says so plainly.
"""

from __future__ import annotations

import datetime as _dt

# XKLS: flat transcription of the Bursa closure notices (see calendars.py
# for the per-notice citations). Kept as plain "YYYY-MM-DD: name" strings
# so a transcription error here shows up as a mismatch, not as shared code.
_XKLS_TEXT = """
2018-01-01 New Year's Day
2018-01-31 Thaipusam
2018-02-01 Federal Territory Day
2018-02-16 Chinese New Year
2018-05-01 Labour Day
2018-05-29 Wesak Day
2018-06-15 Hari Raya Aidilfitri
2018-08-22 Hari Raya Haji (Aidiladha)
2018-08-31 National Day
2018-09-10 Birthday of Yang di-Pertuan Agong (observed)
2018-09-11 Awal Muharram
2018-09-17 Malaysia Day (observed)
2018-11-06 Deepavali
2018-11-20 Prophet Muhammad's Birthday (Maulidur Rasul)
2018-12-25 Christmas Day
2026-01-01 New Year's Day
2026-02-02 Thaipusam and Federal Territory Day (observed)
2026-02-17 Chinese New Year
2026-02-18 Chinese New Year (2nd day)
2026-03-20 Hari Raya Aidilfitri
2026-03-23 Hari Raya Aidilfitri (observed)
2026-05-01 Labour Day
2026-05-27 Hari Raya Haji (Aidiladha)
2026-06-01 Birthday of Yang di-Pertuan Agong
2026-06-02 Wesak Day (observed)
2026-06-17 Awal Muharram
2026-08-25 Prophet Muhammad's Birthday (Maulidur Rasul)
2026-08-31 National Day
2026-09-16 Malaysia Day
2026-11-09 Deepavali (observed)
2026-12-25 Christmas Day
2027-01-01 New Year's Day
2027-01-22 Thaipusam
2027-02-01 Federal Territory Day
2027-02-08 Chinese New Year (observed)
2027-02-24 Nuzul Al-Quran
2027-03-09 Hari Raya Aidilfitri
2027-03-10 Hari Raya Aidilfitri (2nd day)
2027-05-17 Hari Raya Haji (Aidiladha)
2027-05-20 Wesak Day
2027-06-07 Birthday of Yang di-Pertuan Agong
2027-08-16 Prophet Muhammad's Birthday (Maulidur Rasul)
2027-08-31 National Day
2027-09-16 Malaysia Day
2027-10-28 Deepavali
2018-05-09 General Election polling day (public holiday)
2018-05-10 Special public holiday — 14th General Election
2018-05-11 Special public holiday — 14th General Election
"""

_XKLS_HALF_TEXT = """
2018-02-15 Eve of Chinese New Year
2018-06-14 Eve of Hari Raya Aidilfitri
2026-02-16 Eve of Chinese New Year
2027-02-05 Eve of Chinese New Year
2027-03-08 Eve of Hari Raya Aidilfitri
"""


def _parse(text: str) -> dict[_dt.date, str]:
    out = {}
    for line in text.strip().splitlines():
        datestr, _, name = line.strip().partition(" ")
        out[_dt.date.fromisoformat(datestr)] = name
    return out


def _easter(year: int) -> _dt.date:
    # Deliberately a different spelling of the same algorithm: the
    # Computus via the "Anonymous Gregorian" table form.
    y = year
    g = y % 19
    c = y // 100
    h = (c - c // 4 - (8 * c + 13) // 25 + 19 * g + 15) % 30
    i = h - (h // 28) * (1 - (h // 28) * (29 // (h + 1)) * ((21 - g) // 11))
    j = (y + y // 4 + i + 2 - c + c // 4) % 7
    l = i - j
    month = 3 + (l + 40) // 44
    day = l + 28 - 31 * (month // 4)
    return _dt.date(y, month, day)


def xkls_closures(year: int) -> set[_dt.date]:
    return {d for d in _parse(_XKLS_TEXT) if d.year == year}


def xkls_half_days(year: int) -> set[_dt.date]:
    return {d for d in _parse(_XKLS_HALF_TEXT) if d.year == year}


# XPHS: flat transcription of the proclamation tables (see
# philippine_stock_exchange.py for the per-date citations). Only the
# tabulated years (2026, 2027) — the 2020 COVID specials and the
# law-fixed fallback are covered by the unit tests, not this table.
_XPHS_TEXT = """
2026-01-01 New Year's Day
2026-02-17 Chinese New Year
2026-03-20 Eid'l Fitr
2026-04-02 Maundy Thursday
2026-04-03 Good Friday
2026-04-09 Araw ng Kagitingan
2026-05-01 Labor Day
2026-05-27 Eid'l Adha
2026-06-12 Independence Day
2026-08-21 Ninoy Aquino Day
2026-08-31 National Heroes Day
2026-11-02 All Souls' Day
2026-11-30 Bonifacio Day
2026-12-08 Feast of the Immaculate Conception
2026-12-24 Christmas Eve
2026-12-25 Christmas Day
2026-12-30 Rizal Day
2026-12-31 Last Day of the Year
2027-01-01 New Year's Day
2027-03-25 Maundy Thursday
2027-03-26 Good Friday
2027-04-09 Araw ng Kagitingan
2027-08-30 National Heroes Day
2027-11-01 All Saints' Day
2027-11-02 All Souls' Day
2027-11-30 Bonifacio Day
2027-12-08 Feast of the Immaculate Conception
2027-12-24 Christmas Eve
2027-12-30 Rizal Day
2027-12-31 Last Day of the Year
"""


def xphs_closures(year: int) -> set[_dt.date]:
    return {d for d in _parse(_XPHS_TEXT) if d.year == year}


def xphs_half_days(year: int) -> set[_dt.date]:
    # No regularly scheduled half-days in the supported years
    # (see philippine_stock_exchange.py).
    return set()


def xsto_closures(year: int) -> set[_dt.date]:
    e = _easter(year)
    # Midsummer Eve: the Friday falling 19-25 June.
    midsummer = _dt.date(year, 6, 19)
    while midsummer.weekday() != 4:
        midsummer += _dt.timedelta(days=1)
    candidates = [
        _dt.date(year, 1, 1), _dt.date(year, 1, 6),
        e - _dt.timedelta(days=2), e + _dt.timedelta(days=1),
        _dt.date(year, 5, 1), e + _dt.timedelta(days=39),
        _dt.date(year, 6, 6), midsummer,
        _dt.date(year, 12, 24), _dt.date(year, 12, 25),
        _dt.date(year, 12, 26), _dt.date(year, 12, 31),
    ]
    return {d for d in candidates if d.weekday() < 5}


def xsto_half_days(year: int) -> set[_dt.date]:
    e = _easter(year)
    # All Saints' Day (Sweden): the Saturday falling 31 Oct-6 Nov.
    all_saints = _dt.date(year, 10, 31)
    while all_saints.weekday() != 5:
        all_saints += _dt.timedelta(days=1)
    candidates = [
        _dt.date(year, 1, 5), e - _dt.timedelta(days=3),
        _dt.date(year, 4, 30), e + _dt.timedelta(days=38),
        all_saints - _dt.timedelta(days=1),
    ]
    return {d for d in candidates if d.weekday() < 5}
