# Choices taken for the user to review (2026-11-12, Claude)

**Reviewed 2026-11-12: the user accepted all 19 as taken** (`state/decisions.md`).

The user asked for D14, D15's open items, phases 3-4 and a multi-year backtest to be completed autonomously, taking the
recommended path on open decisions and listing them here for review. None of this is canon; all of it is engine
behaviour from 1956-01 (phases 3-4 from 1957-01). 1947-55 replay unchanged. Each line: what was taken, the alternative,
and where it is set.

## D14, named entities (T-0106, T-0110; reports `collab/reports/T-0106.md`, `T-0110.md`)
1. **Vacant portfolios are filled by the appointment rule from 1956** (taken). It is the only D14 change that moves a
   number: 19 legislature session counts from 1956-07 in the test run. Alternative: leave portfolios empty until the
   steering file names a minister. `params/actors.yaml`.
2. **Feedback channels A-NE1 to 7 are built and off** (your U3). Turning each on, one at a time, after the 1956 run is
   your call. At default priors their on/off effects are tiny or nil.
3. Wiki "altered-real" maps to (◇), "alternate" to (◆) with source `story`.
4. Names are matched exactly: a wiki person spelled differently from the roster becomes a second entity.
5. A real person's death month is drawn from their id where only the year is researched.
6. The 20 largest firms are tier A, sized from 1960-64 worker counts (R-ACT-1 has no 1950s counts).
7. Run-review limits in `params/checks.yaml` are Claude's: a 50% December-January jump, 0.5% band slack.
8. Page lint (report only, nothing edited): 58 meta phrases and 103 broken links in the wiki; 7/1/1/1 meta phrases in
   1952-55. Several broken links are people with no page (stubs are your call).
9. Ministry table `sim/data/manual/ministers_kerala_1957_2021.csv` came through a summarising fetch: spot-check dates
   (Achutha Menon I may end 1970-08-01, not 08-03).
10. R-ACT-3 (1956 departments) is thin: staff and budgets NOT FOUND. Agencies are seeded with names only.

## D15, economy (T-0108, T-0109; reports `collab/reports/T-0108.md`, `T-0109.md`)
11. **Rubber's share of plantation value added cut from 0.30 to 0.09 from 1956 (A-TR-7)**: rubber exports 1.97% of GDP
    (real about 1.8%). As a result **trade is 19-20% of GDP each way**, under the real all-routes estimate (24-26%).
    Taken: accept and report. Alternative: raise other export lines (coconut products, cashew, coir) to restore about
    24%, which needs a sourced reason per line. Recommended next: check those lines against the port tables.
12. **Reserves climb above the 9-month target** (non-India cover 13-17 months by 1960) and nothing pulls them down:
    the rule acts below 4 months and only reports above 15, and import licences are off by default. Taken: as decided
    on 2026-11-11 (maximum cover, undervalued peg). Alternative: ease imports or lower the planned surplus when over
    target. `params/reserve_policy.yaml`.
13. **Growers are paid partly in notes from 1956 (A-FL-10)**: fixes a one-way note drain; the 1956 deposit swing is now
    12% of the mean (was 40%).
14. **Phases 3-4 are live from 1957** (shadow in 1956). Live growth 1957-60: -0.2, 1.6, 4.2, 5.3% (old path 1.8, 2.9,
    2.5, 2.2), unemployment up about 1 point and poverty up 1.5 points in 1957-58. Cause: households save about 5.8%
    of GDP instead of the plan's 3.6% (India's rate 5-10%), so non-traded demand falls first. Taken: accept.
    Alternatives: damp the pass-through (now 1.0) or keep phases 3-4 in shadow (`params/phase34.yaml`, `live_from: 9999`).
15. Government purchase and investment shares by sector (A-EC-P3-2), the 0.80-1.15 output band, participation rates
    and employment elasticities are judgement (no source). Large firms add output but no jobs.
16. Agriculture's wage share is about 50% of value (all labour, the plan's beta) against 16% in the 1957-58 Kerala
    accounts (hired wages only): a definitional gap, not changed.
17. Poverty 44% to 48% in 1957-58 with positive growth: population grows about 2.4% a year, so per-head growth is near
    zero. Treated as a result, not a fault.
18. **Real-mode backtest (1960-90) still 16 of 24.** One extra check got worse: the largest one-year CPI fall (-4.0
    against -6.1), from A-TR-6 (the year-aware price exposure). Alternative: limit A-TR-6 to sovereign mode.
    REPORT_econ.md was not refreshed.
19. Currency is 56% of money (India's cash share 0.61) against Ceylon's 36-41%: a guide only, left.

## Five-year check (phases 0-2, phases 3-4 in shadow; 5 seeds, NOT CANON test steering)
| year | growth % | exports/GDP | imports/GDP | money/GDP | non-India cover (months) | debt/GDP | poverty % |
|---|---|---|---|---|---|---|---|
| 1956 | 3.0 | 19.2 | 19.8 | 17.4 | 13.4 | 5.4 | 44.4 |
| 1957 | 1.8 | 19.1 | 19.8 | 20.6 | 14.5 | 6.7 | 47.5 |
| 1958 | 2.9 | 18.8 | 20.2 | 22.6 | 14.3 | 8.0 | 48.2 |
| 1959 | 2.5 | 19.2 | 19.9 | 23.4 | 15.1 | 9.1 | 47.5 |
| 1960 | 2.2 | 19.4 | 19.7 | 24.2 | 17.0 | 9.7 | 46.1 |
Nothing runs to a limit; the RBK rule fires correctly in a stress run (tightens, devalues 10%, holds at 1.10).
Repeat with `python tools/multi_year.py run|compare|show` (test: `sim/tests/test_multi_year.py`, 5 seeds with
`KSIM_SLOW=1`).
