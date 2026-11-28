"""Snapshot tests for the Holidays H1 prototype (stdlib unittest only).

Every date below is a snapshot: if a rule changes, the test fails and
the change has to be justified against the exchange notice, not by
editing the expectation to match the code.
"""

import datetime as dt
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from holidays_h1 import (  # noqa: E402
    MARKETS, add_business_days, business_days_between, is_business_day,
    market_status, next_business_day, previous_business_day,
    settlement_date, trading_day_table,
)
from holidays_h1.calendars import easter_sunday  # noqa: E402

D = dt.date


# --- XKLS snapshots ---------------------------------------------------------

class TestXKLS2026(unittest.TestCase):
    def test_closures_exact(self):
        got = MARKETS["XKLS"].closures_for_year(2026)
        self.assertEqual([d.isoformat() for d in got], [
            "2026-01-01", "2026-02-02", "2026-02-17", "2026-02-18",
            "2026-03-20", "2026-03-23", "2026-05-01", "2026-05-27",
            "2026-06-01", "2026-06-02", "2026-06-17", "2026-08-25",
            "2026-08-31", "2026-09-16", "2026-11-09", "2026-12-25",
        ])

    def test_trading_day_count(self):
        # 261 weekdays - 16 closures = 245 trading days (incl. half-days).
        self.assertEqual(len(MARKETS["XKLS"].trading_days(2026)), 245)

    def test_half_day_eve_of_cny(self):
        cal = MARKETS["XKLS"]
        self.assertTrue(cal.is_half_day(D(2026, 2, 16)))
        self.assertEqual(cal.half_days_for_year(2026),
                         {D(2026, 2, 16): "Eve of Chinese New Year"})
        # A half-day IS a business day.
        self.assertTrue(is_business_day(D(2026, 2, 16), "XKLS"))

    def test_weekend_falling_holiday_no_extra_closure(self):
        # Nuzul Al-Quran Sat 7 Mar 2026 and Wesak Sun 31 May 2026 fall on
        # weekends; neither creates a weekday closure of its own.
        self.assertNotIn(D(2026, 3, 7), MARKETS["XKLS"])
        self.assertNotIn(D(2026, 5, 31), MARKETS["XKLS"])

    def test_names(self):
        cal = MARKETS["XKLS"]
        self.assertEqual(cal[D(2026, 2, 2)],
                         "Thaipusam and Federal Territory Day (observed)")
        self.assertEqual(cal[D(2026, 6, 2)], "Wesak Day (observed)")
        with self.assertRaises(KeyError):
            _ = cal[D(2026, 2, 3)]  # ordinary trading day


class TestXKLS2027(unittest.TestCase):
    def test_closures_exact(self):
        got = MARKETS["XKLS"].closures_for_year(2027)
        self.assertEqual([d.isoformat() for d in got], [
            "2027-01-01", "2027-01-22", "2027-02-01", "2027-02-08",
            "2027-02-24", "2027-03-09", "2027-03-10", "2027-05-17",
            "2027-05-20", "2027-06-07", "2027-08-16", "2027-08-31",
            "2027-09-16", "2027-10-28",
        ])

    def test_trading_day_count(self):
        self.assertEqual(len(MARKETS["XKLS"].trading_days(2027)), 247)

    def test_half_days(self):
        self.assertEqual(
            MARKETS["XKLS"].half_days_for_year(2027),
            {D(2027, 2, 5): "Eve of Chinese New Year",
             D(2027, 3, 8): "Eve of Hari Raya Aidilfitri"})


class TestXKLSHistorical(unittest.TestCase):
    def test_2018_full_year(self):
        # 2018 transcribed from pandas_market_calendars (see calendars.py):
        # 18 closures incl. the 3 GE14 specials; 243 trading days.
        cal = MARKETS["XKLS"]
        self.assertEqual(len(cal.closures_for_year(2018)), 18)
        self.assertEqual(len(cal.trading_days(2018)), 243)
        self.assertEqual(cal.half_days_for_year(2018), {
            D(2018, 2, 15): "Eve of Chinese New Year",
            D(2018, 6, 14): "Eve of Hari Raya Aidilfitri"})

    def test_ge14_one_off_closure(self):
        # The one-off historical case: GE14 special public holidays.
        cal = MARKETS["XKLS"]
        for d in (D(2018, 5, 9), D(2018, 5, 10), D(2018, 5, 11)):
            self.assertIn(d, cal)
        self.assertEqual(cal[D(2018, 5, 10)],
                         "Special public holiday — 14th General Election")
        # Market resumed Mon 14 May 2018.
        self.assertTrue(is_business_day(D(2018, 5, 14), "XKLS"))
        self.assertFalse(is_business_day(D(2018, 5, 11), "XKLS"))


# --- XSTO snapshots ---------------------------------------------------------

class TestXSTO2026(unittest.TestCase):
    def test_closures_exact(self):
        got = MARKETS["XSTO"].closures_for_year(2026)
        self.assertEqual([d.isoformat() for d in got], [
            "2026-01-01", "2026-01-06", "2026-04-03", "2026-04-06",
            "2026-05-01", "2026-05-14", "2026-06-19", "2026-12-24",
            "2026-12-25", "2026-12-31",
        ])

    def test_half_days_exact(self):
        got = MARKETS["XSTO"].half_days_for_year(2026)
        self.assertEqual([d.isoformat() for d in got], [
            "2026-01-05", "2026-04-02", "2026-04-30", "2026-05-13",
            "2026-10-30",
        ])
        self.assertEqual(got[D(2026, 10, 30)], "Day before All Saints' Day")

    def test_trading_day_count(self):
        self.assertEqual(len(MARKETS["XSTO"].trading_days(2026)), 251)

    def test_no_observed_shift(self):
        # National Day Sat 6 Jun 2026 and Boxing Day Sat 26 Dec 2026
        # produce NO Monday closure — Stockholm does not shift.
        self.assertNotIn(D(2026, 6, 6), MARKETS["XSTO"])
        self.assertNotIn(D(2026, 6, 8), MARKETS["XSTO"])
        self.assertNotIn(D(2026, 12, 26), MARKETS["XSTO"])
        self.assertNotIn(D(2026, 12, 28), MARKETS["XSTO"])

    def test_easter_computation(self):
        self.assertEqual(easter_sunday(2026), D(2026, 4, 5))
        self.assertEqual(easter_sunday(2027), D(2027, 3, 28))


class TestXSTO2027(unittest.TestCase):
    def test_closures_exact(self):
        got = MARKETS["XSTO"].closures_for_year(2027)
        self.assertEqual([d.isoformat() for d in got], [
            "2027-01-01", "2027-01-06", "2027-03-26", "2027-03-29",
            "2027-05-06", "2027-06-25", "2027-12-24", "2027-12-31",
        ])

    def test_half_days_exact(self):
        got = MARKETS["XSTO"].half_days_for_year(2027)
        self.assertEqual([d.isoformat() for d in got], [
            "2027-01-05", "2027-03-25", "2027-04-30", "2027-05-05",
            "2027-11-05",
        ])

    def test_trading_day_count(self):
        self.assertEqual(len(MARKETS["XSTO"].trading_days(2027)), 253)


class TestXSTOHistorical(unittest.TestCase):
    def test_covid_crash_day_market_open(self):
        # Negative historical case: 12 Mar 2020, the largest OMXSPI
        # one-day fall in modern times — Nasdaq Stockholm stayed open.
        self.assertTrue(is_business_day(D(2020, 3, 12), "XSTO"))

    def test_boxing_day_and_national_day_weekday_years(self):
        # The same holidays DO close the market when they fall on weekdays.
        self.assertIn(D(2025, 12, 26), MARKETS["XSTO"])  # Friday
        self.assertIn(D(2025, 6, 6), MARKETS["XSTO"])    # Friday


# --- Business-day engine ----------------------------------------------------

class TestEngine(unittest.TestCase):
    def test_statuses(self):
        self.assertEqual(market_status(D(2026, 6, 1), "XKLS"), "closed-holiday")
        self.assertEqual(market_status(D(2026, 6, 6), "XKLS"), "closed-weekend")
        self.assertEqual(market_status(D(2026, 2, 16), "XKLS"), "half-day")
        self.assertEqual(market_status(D(2026, 6, 3), "XKLS"), "open")
        self.assertEqual(market_status(D(2026, 10, 30), "XSTO"), "half-day")

    def test_next_business_day_skips_holiday_cluster(self):
        # Fri 29 May 2026 XKLS -> Mon 1 Jun and Tue 2 Jun are holidays.
        self.assertEqual(next_business_day(D(2026, 5, 29), "XKLS"), D(2026, 6, 3))
        self.assertEqual(next_business_day(D(2026, 5, 29), "XKLS", 2), D(2026, 6, 4))

    def test_previous_business_day(self):
        self.assertEqual(previous_business_day(D(2026, 6, 3), "XKLS"), D(2026, 5, 29))
        self.assertEqual(previous_business_day(D(2027, 1, 4), "XSTO"), D(2026, 12, 30))
        # 31 Dec 2026 is itself a closure; previous trading day is 30 Dec.
        self.assertEqual(previous_business_day(D(2027, 1, 1), "XSTO"), D(2026, 12, 30))

    def test_add_business_days(self):
        self.assertEqual(add_business_days(D(2026, 5, 26), "XKLS", 2), D(2026, 5, 29))
        self.assertEqual(add_business_days(D(2026, 5, 26), "XKLS", -1), D(2026, 5, 25))
        # n=0 on a holiday rolls forward to the next business day.
        self.assertEqual(add_business_days(D(2026, 6, 1), "XKLS", 0), D(2026, 6, 3))
        self.assertEqual(add_business_days(D(2026, 6, 3), "XKLS", 0), D(2026, 6, 3))

    def test_business_days_between(self):
        self.assertEqual(business_days_between(D(2026, 5, 26), D(2026, 5, 29), "XKLS"), 2)
        self.assertEqual(business_days_between(D(2026, 5, 29), D(2026, 6, 3), "XKLS"), 1)
        self.assertEqual(business_days_between(D(2026, 12, 22), D(2026, 12, 23), "XSTO"), 1)

    def test_settlement_t2(self):
        # XKLS: trade Tue 26 May 2026 -> T+2 = Fri 29 May (27 May holiday).
        self.assertEqual(settlement_date(D(2026, 5, 26), "XKLS"), D(2026, 5, 29))
        # XKLS: trade Fri 29 May -> T+2 skips Mon 1 Jun + Tue 2 Jun holidays.
        self.assertEqual(settlement_date(D(2026, 5, 29), "XKLS"), D(2026, 6, 4))
        # XSTO: trade Tue 22 Dec 2026 -> T+2 = Mon 28 Dec (24/25 closed,
        # 26-27 weekend).
        self.assertEqual(settlement_date(D(2026, 12, 22), "XSTO"), D(2026, 12, 28))
        # Explicit T+1 (the EU convention from 11 Oct 2027) is honoured.
        self.assertEqual(settlement_date(D(2026, 12, 22), "XSTO", lag=1), D(2026, 12, 23))
        with self.assertRaises(ValueError):
            settlement_date(D(2026, 12, 22), "XSTO", lag=-1)

    def test_half_day_counts_for_settlement(self):
        # Trade on a half-day still settles T+2 over real trading days:
        # Mon 16 Feb -> +1 Thu 19 Feb (17-18 CNY closed) -> +2 Fri 20 Feb.
        self.assertEqual(settlement_date(D(2026, 2, 16), "XKLS"), D(2026, 2, 20))

    def test_unknown_market(self):
        with self.assertRaises(ValueError):
            is_business_day(D(2026, 6, 3), "XNYS")

    def test_month_table_june_2026_xkls(self):
        rows = trading_day_table("XKLS", 2026, 6)
        self.assertEqual(len(rows), 30)
        by_date = {r["date"]: r for r in rows}
        self.assertEqual(by_date[D(2026, 6, 1)]["status"], "closed-holiday")
        self.assertEqual(by_date[D(2026, 6, 2)]["status"], "closed-holiday")
        self.assertEqual(by_date[D(2026, 6, 17)]["status"], "closed-holiday")
        self.assertEqual(by_date[D(2026, 6, 3)]["status"], "open")
        self.assertEqual(by_date[D(2026, 6, 6)]["status"], "closed-weekend")
        # 22 weekdays - 3 closures (1, 2, 17 Jun) = 19 trading days.
        self.assertEqual(sum(r["status"] in ("open", "half-day") for r in rows), 19)


class TestUpstreamAdapter(unittest.TestCase):
    def test_as_holidays_dict_shape(self):
        d = MARKETS["XSTO"].as_holidays_dict(2026)
        self.assertEqual(d[D(2026, 6, 19)], "Midsummer Eve")
        self.assertEqual(len(d), 10)
        self.assertEqual(len(MARKETS["XKLS"].as_holidays_dict(2026)), 16)


class TestCLI(unittest.TestCase):
    def test_cli_demo_runs_and_mentions_both_markets(self):
        out = subprocess.run([sys.executable, "-m", "holidays_h1.cli", "--demo"],
                             cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Bursa Malaysia (XKLS)", out.stdout)
        self.assertIn("Nasdaq Stockholm (XSTO)", out.stdout)
        self.assertIn("2026-06-01", out.stdout)
        self.assertIn("settles 2026-06-04", out.stdout)
        # Third demo table: XKLS Feb 2026 shows the half-day + CNY cluster.
        self.assertIn("2026-02-16", out.stdout)
        self.assertIn("half-day", out.stdout)

    def test_cli_single_month(self):
        out = subprocess.run([sys.executable, "-m", "holidays_h1.cli",
                              "--market", "XSTO", "--month", "2026-12"],
                             cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Trading days: 20", out.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
