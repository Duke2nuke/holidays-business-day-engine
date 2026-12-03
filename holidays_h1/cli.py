"""CLI demo: print a trading-day table for a sample month.

Usage (from the prototype directory, stdlib only — no install needed):
    python3 -m holidays_h1.cli --market XKLS --month 2026-06
    python3 -m holidays_h1.cli --demo        # sample tables for both markets
    python3 -m holidays_h1.cli --market XSTO --month 2026-12 --settle 2026-12-22
"""

from __future__ import annotations

import argparse
import datetime as _dt
import sys

from .calendars import MARKETS
from .engine import (
    market_status, settlement_date, trading_day_table,
)


def _render_table(market: str, year: int, month: int) -> str:
    cal = MARKETS[market]
    rows = trading_day_table(market, year, month)
    title = (f"{cal.name} ({cal.mic}) — {year}-{month:02d}  "
             f"[{cal.timezone}, {cal.open_time}-{cal.close_time} local"
             f"{', half-day close ' + cal.half_day_close if cal.half_day_close else ''}]")
    lines = [title, "-" * len(title),
             f"{'Date':<12}{'Day':<5}{'Status':<16}Holiday / note",
             "-" * len(title)]
    n_open = n_half = n_closed = 0
    for r in rows:
        status = r["status"]
        n_open += status == "open"
        n_half += status == "half-day"
        n_closed += status.startswith("closed")
        lines.append(f"{r['date'].isoformat():<12}{r['weekday']:<5}{status:<16}{r['holiday']}")
    lines.append("-" * len(title))
    lines.append(f"Trading days: {n_open + n_half} "
                 f"({n_open} full + {n_half} half-day), closed days: {n_closed}")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--market", choices=sorted(MARKETS), default="XKLS")
    parser.add_argument("--month", default="2026-06",
                        help="YYYY-MM, e.g. 2026-06")
    parser.add_argument("--demo", action="store_true",
                        help="print sample tables for both markets")
    parser.add_argument("--settle", default=None,
                        help="trade date YYYY-MM-DD: also print T+2 settlement")
    args = parser.parse_args(argv)

    out: list[str] = []
    if args.demo:
        for mic, ym in (("XKLS", (2026, 6)), ("XSTO", (2026, 12)),
                        ("XKLS", (2026, 2)), ("XPHS", (2026, 4))):
            out.append(_render_table(mic, *ym))
            out.append("")
        # Settlement examples across a holiday cluster (Bursa, June 2026)
        # and across Christmas (Stockholm, Dec 2026), plus the PSE Holy
        # Week cluster (Maundy Thursday + Good Friday, Apr 2026).
        out.append("Settlement examples (T+2):")
        for mic, trade in (("XKLS", "2026-05-26"), ("XKLS", "2026-05-29"),
                           ("XSTO", "2026-12-22"), ("XSTO", "2026-12-23"),
                           ("XPHS", "2026-04-01"), ("XPHS", "2026-03-19")):
            t = _dt.date.fromisoformat(trade)
            out.append(f"  {mic} trade {trade} ({market_status(t, mic)})"
                       f" -> settles {settlement_date(t, mic)}")
    else:
        year, month = (int(p) for p in args.month.split("-"))
        out.append(_render_table(args.market, year, month))
        if args.settle:
            t = _dt.date.fromisoformat(args.settle)
            out.append("")
            out.append(f"Trade {t} ({market_status(t, args.market)}) -> "
                       f"T+2 settlement {settlement_date(t, args.market)}")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
