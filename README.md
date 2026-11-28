# Holidays H1 — Financial Markets + Business-Day Engine (Prototype 1)

**Author:** Aarambh Maan Shrestha (GitHub: Duke2nuke), 3rd-year B.Tech CSE (AI/ML), SRM KTR
**Status:** LOCAL PROTOTYPE ONLY — nothing here has been posted to GitHub.
No PR, comment, email or push was made from this work. His live Holidays
lane (PR #4293, the dedup fix for #4216; merged PR #4119) is untouched.

**Run it (stdlib only, no install):**

```bash
python3 -m unittest discover -s tests        # 32 tests
python3 -m holidays_h1.cli --demo            # trading-day tables + settlement
python3 validate.py                           # cross-check harness (see below)
```

## What this is

Two new exchange calendars end-to-end, plus the business-day engine that
sits on top of them — the layer a trading application actually calls.

| Market | MIC | Closures 2026 | Half-days 2026 | Trading days 2026 |
|---|---|---|---|---|
| Bursa Malaysia | XKLS | 16 | 1 (16 Feb, eve of CNY, close 12:30) | 245 |
| Nasdaq Stockholm | XSTO | 10 | 5 (13:00 close) | 251 |

The engine (`holidays_h1/engine.py`): `is_business_day()`,
`market_status()` (`open` / `half-day` / `closed-weekend` /
`closed-holiday`), `next_business_day()`, `previous_business_day()`,
`add_business_days()`, `business_days_between()`, and a `settlement_date()`
helper (T+2 default). Half-days count as business days — trades made that
morning still settle. Demo output is saved in `demo_output.txt`.

### Half-day case

- **XKLS:** Mon 16 Feb 2026, eve of Chinese New Year, morning session
  only (close 12:30). Attested by Bursa half-day trading on Fri 9 Feb 2024
  (eve of CNY) and Tue 4 Jun 2019 (eve of Hari Raya), corroborated by
  pandas_market_calendars.
- **XSTO:** five half-days in 2026 (5 Jan, 2 Apr, 30 Apr, 13 May, 30 Oct),
  all closing 13:00 CET per the Nasdaq Nordic Market Model.

### Historical-closure case

- **XKLS — the real one-off:** Bursa Malaysia closed Thu 10 and Fri 11 May
  2018 for the special public holidays declared after the 14th General
  Election (polling day Wed 9 May 2018 was itself a public holiday),
  resuming Mon 14 May 2018. No recurring rule produces these dates; they
  are tabulated as specials. Sources in `calendars.py`.
- **XSTO — honest negative case:** no verifiable one-off closure for
  Stockholm exists in 2018–2027, and this prototype does **not invent
  one**. What it does encode, as historical cases: (a) the **no-shift
  rule** — National Day (6 Jun) and Boxing Day (26 Dec) close the market
  only when they fall on weekdays (e.g. both fell on Saturdays in 2026,
  producing no Monday closure); (b) the **COVID crash negative case** —
  on 12 Mar 2020, the largest one-day OMXSPI fall in modern times, Nasdaq
  Stockholm stayed open ("We have no plans on closing our markets" —
  Bjørn Sibbern, Nasdaq, 26 Mar 2020). The engine must not invent a
  COVID closure; a test asserts 12 Mar 2020 is a trading day.

## Proposal spine (for the GSoC 2027 proposal)

**Engine first, calendars as milestones.** The 2026 project added
calendars one by one; the missing piece is the shared layer every
calendar should plug into. So:

1. **Milestone 0 — Engine + harness (this prototype).** Business-day
   API, settlement helper, and a validation harness that cross-checks
   every date against an independent source and reports mismatches
   instead of hiding them.
2. **Milestone 1 — XKLS.** Bursa Malaysia, incl. the observed-shift rule
   (Sunday holiday → Monday), the eve half-day rule, and the GE14
   one-off. Answers open Add request #4279.
3. **Milestone 2 — XSTO.** Nasdaq Stockholm, fully computable rules
   (Easter, Midsummer Eve, All Saints' Eve, no-shift). Answers open Add
   requests #4265/#4278 — see the warning below.
4. **Milestone 3 — Upstream port.** Move each calendar's
   `closures_for_year` into the `holidays` financial-calendar `_populate`
   shape (`as_holidays_dict()` in this prototype is that mapping, ready
   to lift), with the upstream test-suite conventions and i18n names.
5. **Milestone 4 — Settlement conventions.** T+1 handling for the EU
   move on 11 Oct 2027, per-market settlement lags, and a
   `settlement_date` that refuses to guess a convention it has not
   verified against the exchange notice.

## Scope — what this is NOT (vs the GSoC 2026 project)

GSoC 2026 (Paresh Joshi, PSF/Vacanza, "Expanding Global Financial
Markets") submitted 13 exchanges and merged 11 PRs: CME (#3617), BMV
(#3639), TSX (#3680), NYSE/XNYS (#3600), SIX (#3692), BME (#3710), JSE
(#3714), TWSE (#3740), NZX (#3757), SGX (#3719), KRX (#3725); TASE
(#3768) was still open, and 2 calendars remained. This prototype
**strictly avoids all of those**: it builds only XKLS and XSTO, which
the 2026 project did not do, plus the business-day/settlement API layer,
which the 2026 project did not build. It reuses nothing from the 2026
PRs and does not re-do any merged exchange.

**XSTO warning — read before touching the real repo:** XSTO already has
an assigned contributor with open PR #4278 in vacanza/holidays, and
#4265/#4278 are the open Add requests. This prototype is a **local
proposal demo only, NOT a competing claim**. Do not open a competing PR
or comment on #4278 claiming XSTO. The honest path is XKLS first
(#4279, unassigned at time of writing), and XSTO only if #4278 stalls
or the maintainer asks — with the prototype offered as a review aid,
not a rival PR.

## Validation — what was actually checked

`validate.py` cross-checks every date three ways; the report is in
`validation_report.md` (regenerate with `/tmp/h1venv/bin/python
validate.py` for the external-library run; plain `python3 validate.py`
runs only the internal check and says so).

| Check | Result (28 Nov 2026 run) |
|---|---|
| Independent 2nd implementation (`holidays_h1/independent.py`, written without importing the main code) | **0 mismatches** on all 6 market-years (2018, 2026, 2027 × XKLS/XSTO), closures and half-days |
| pandas_market_calendars 5.7.0 (external, installed in a venv — it ships its own XKLS/XSTO tables) | **XSTO: agrees exactly** all years. **XKLS: 4 mismatched dates**, all documented below |
| exchange-trading-days 0.1.1 (external) | Does **not** cover XKLS or XSTO — cannot cross-check dates; reported, not faked |

**The 4 XKLS disagreements with pandas_market_calendars — the harness
working as designed, not a bug to hide:**

1. **2026-03-20 (Hari Raya Aidilfitri):** prototype says CLOSED, PMC
   says half-day. Bursa's own Derivatives TP Circular 12/2026 says
   closed 20 Mar and 23 Mar. Exchange notice wins; flagged for the
   maintainer to re-confirm against Bursa's trading calendar.
2. **2026-06-02 (Wesak observed):** prototype says CLOSED, PMC says
   open. Bursa's media notification of 20 May 2026 says closed 1–2 Jun.
   Exchange notice wins; same flag.
3. **2027-08-16 (Maulidur Rasul):** prototype says CLOSED, PMC has no
   closure. The published Malaysian public-holiday list for 2027 lists
   it. Kept, flagged provisional until Bursa's 2027 notice confirms it.
4. (Counting: #1 is two mismatches — one closure, one half-day — plus
   #2 and #3 = 4.)

Trading-day counts corroborate the story: XKLS 2026 prototype 245 vs
PMC 247 (exactly the 2 disputed closures); XKLS 2027 prototype 247 vs
PMC 248 (exactly the 1 disputed closure); XSTO counts agree exactly
(251 in 2026, 253 in 2027).

## Honest limits (what was NOT validated)

- **No live check against bursamalaysia.com or nasdaqomxnordic.com**
  was possible in this run (no live-browser task available to this
  subagent). Bursa dates rest on Bursa notices as republished in TP
  circulars and reported from Bursa media notifications — the exact
  notice URLs are cited in `calendars.py` — but a direct read of Bursa's
  own trading calendar is still needed before any upstream PR.
- **XKLS 2027 Islamic/Chinese dates are provisional.** Bursa's 2027
  closure notices had not been issued at build time (28 Nov 2026).
  They follow the published 2027 Malaysian public-holiday list.
- **XKLS 2018 is transcribed from pandas_market_calendars**, not from
  Bursa notices. It exists so the GE14 specials sit in a complete year.
- **Settlement conventions** (T+2; EU T+1 from 11 Oct 2027) were
  checked against secondary reporting only. The engine therefore does
  NOT auto-switch XSTO to T+1 — pass `lag=1` explicitly.
- **No i18n holiday names yet** (the 2026 project localised NYSE etc.);
  that is Milestone 3 work, not claimed here.
- **No upstream `holidays` integration yet.** The prototype mirrors
  the API (`cal[date]`, `date in cal`, `cal.get(date)`) and ships the
  `as_holidays_dict()` adapter, but it is not a `holidays` subclass and
  has not been run against the upstream test suite.

## Critique loop log (standing instruction)

### Round 1 — cons found, pros added

| # | View | Con found | Pro added |
|---|---|---|---|
| 1 | Judge | XSTO half-day disagreed between the two implementations (All Saints' Eve: 30 Oct vs 6 Nov 2026) — the harness caught a real bug in `independent.py` (it used "first Saturday in November" instead of "Saturday 31 Oct–6 Nov") | Fixed `independent.py`; PMC agrees with the corrected 30 Oct; test locks it in |
| 2 | Judge | XKLS 2018 looked like a gap: prototype had only the GE14 specials, PMC had 18 closures — 11 unexplained mismatches | Added the full 2018 XKLS year (tabulated, source-labelled as PMC-transcribed, flagged for Bursa-notice confirmation); validation now agrees exactly for 2018 |
| 3 | Judge | No upstream fit: a standalone calendar doesn't show how it lands in `holidays` | Added `as_holidays_dict()` adapter + upstream `_populate` mapping note in code, and Milestone 3 in the spine |
| 4 | Real user | Demo showed only 2 months; the most interesting XKLS month (Feb 2026: half-day + CNY cluster) was missing | CLI `--demo` now prints a third table (XKLS Feb 2026) and the test checks for it |
| 5 | Rival | "pandas_market_calendars already has XKLS/XSTO — why build this?" | README now states the answer: vacanza is offline/stdlib-only and needs native calendars; PMC is a validation source, not a substitute; the engine is the new layer |
| 6 | Sceptic | "Bursa dates are from secondary sources, not bursamalaysia.com" | Stated as an honest limit (above) + per-notice citations in code; direct Bursa-site verification listed as a pre-PR step, not claimed as done |

### Round 2 — re-critique of the improved version

| # | View | Con found | Pro added / verdict |
|---|---|---|---|
| 1 | Judge | Validation summary could mislead: the stdlib-only run overwrote `validation_report.md` with a "PMC not run, 0 mismatches" version | Regenerated the report with the venv (PMC) run LAST so the saved file is the externally-checked one; `validate.py` header now says which run produced it |
| 2 | Sceptic | Settlement T+1: a user settling XSTO after 11 Oct 2027 could silently use the wrong lag | Kept default T+2 (do not auto-switch on unverified info) but documented the rule, the date, and the explicit `lag=1` call in the engine docstring, README spine (Milestone 4) and honest limits |
| 3 | Real user | No "what do I do next" — a prototype without next steps is shelfware | Added "Next steps for Aarambh" below, with the XSTO no-compete warning repeated |
| 4 | Judge | 2027 XKLS half-days (5 Feb, 8 Mar) rest on PMC + the eve rule, not on a Bursa notice | Labelled provisional in code and README; no change to the dates — inventing certainty would break the honesty rule |
| 5 | Rival | Only 2 exchanges, 2 years tabulated for XKLS — thin vs the 2026 project's 13 | Acknowledged: thin is the point of a prototype; the spine prices the rest as milestones. No padding with weak calendars |

**Convergence:** Round 2 found no defect in the code, dates, or tests —
only documentation/process gaps, all fixed above. One round with no
material code con left = stop per the standing instruction.

### Honestly unfixable con

- **No verifiable one-off closure exists for Nasdaq Stockholm in
  2018–2027.** The task asked for one historical-closure case per
  exchange; XSTO has none to give, and inventing one would be a fake
  claim. Mitigation used: the GE14 one-off covers the requirement for
  XKLS, and XSTO's historical coverage is the no-shift rule plus the
  documented COVID negative case. This cannot be fixed without
  fabricating a closure, so it stays open and stated here.

## Next steps for Aarambh (no action needed tonight)

1. When well: read `validation_report.md` and `demo_output.txt`.
2. Verify the 3 disputed Bursa dates (20 Mar 2026, 2 Jun 2026,
   16 Aug 2027) against Bursa's own trading calendar (live browser).
3. XKLS first: comment on Add request #4279 offering the prototype as
   a starting point; do not claim XSTO while PR #4278 is open.
4. Upstream port per Milestone 3, in the real `holidays` dev
   environment, with the upstream test suite — not a standalone repro.

## Files

```
holidays_h1/
  __init__.py      public API
  calendars.py     XKLS + XSTO calendars (dict-like, holidays API mirror)
  engine.py        business-day + settlement engine
  independent.py   second implementation for cross-checking (no shared code)
  cli.py           trading-day table CLI
tests/
  test_holidays_h1.py   32 snapshot tests (stdlib unittest)
validate.py        cross-check harness (PMC if installed, else internal only)
validation_report.md   generated by validate.py (PMC run, 28 Nov 2026)
demo_output.txt    saved `python3 -m holidays_h1.cli --demo` output
README.md          this file
```
