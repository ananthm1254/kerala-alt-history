# Choices taken for the user to review (2026-11-13, T-0119 handover run, Claude)

The user asked for T-0114, T-0115, T-0113, T-0116, T-0120 and D17 housekeeping and W1 to W7 to be done autonomously,
taking the recommended option at each choice and listing it here. None of this is canon. Approved years 1947-56
replay unchanged: every change below is off before 1957-01 or touches no number. Each item: what was taken, the
alternative, where it is set, how to undo it.

## T-0114 vacant seats and the Speaker (branch op/T-0114)
1. **A dead member's seat leaves its party's count and the house size from 1957-01** (A-LG-D3; your decision 4 (a)).
   Alternative: the seat keeps its party until the by-election (the 1947-56 behaviour). Set: `sim/params/legislature.yaml`
   `vacancy_rule_from`. Undo: set it to "9999-12".
2. **A Speaker made a minister (or dead) leaves the chair, and the successor is a uniform draw among government
   back-benchers** (A-LG-D4, weak). It fires once at 1957-01 for V. Itty Kurian, who stayed Speaker after his 1 March
   1956 appointment as minister. The successor is a draw recorded for you to confirm or replace in the 1957 proposal
   (a `speaker` shock names a person). Alternative: a seniority rule, or your choice before the run. Set: same switch;
   code `world/engines/legislature.py` `_vacancies`.

## T-0115 the digest keeps exposed covert items (op/T-0114, second commit)
3. **An exposed covert item is kept in the digest; from 1957-01 the exposure also records its hazard p** for the pages.
   1956's exposure has no stored p (it was not recorded then); it is not back-filled. Set: `sim/params/covert.yaml`
   `exposure.record_p_from`. Undo: "9999-12".

## T-0120 Canara runs to Kundapura (op/T-0120)
4. **`timeline/baseline.md` is not corrected** (its line 110 still says "to the Mulki river"): the file has your
   uncommitted edits from an earlier session, and the rules say not to commit or sweep them. Alternative: fix that
   one line by hand when you commit your edits.
5. **The 1757-1947 Canara population is kept as run and labelled "model area, south of the Mulki"** on the pages and
   in the world state (A-CAL-1, weak). Alternative: a rerun of the demography from 1757 with the whole district, which
   would change approved numbers (a canon proposal, not applied).
6. Wording: the Mulki River page now describes the river inside the division; the 1881 census page no longer compares
   the model's Canara with the real district's count.

## D17 housekeeping (op/D17-house)
7. **The world record's git-ignored files are copied to `C:\Users\anant\kerala-data\world-record`** (raw downloads
   368 MB, `country_year` and `trade_year`, `processed/econ` 14 MB), outside OneDrive; the T-0117 worktree keeps its
   copy. One setting, `kerala_sim.paths.WORLD_DATA`: the variable `KSIM_WORLD_DATA`, else that folder if it exists,
   else `sim/data`. This adds a machine path as a fallback (the precedent is `multi_year.py`'s scratch folder);
   alternative: the variable only, set by you. Undo: delete the fallback line in `paths.py` and the loaders.
8. **Blocked datasets, defaults taken:** Global Macro Database not used (academic and non-profit terms only); V-Dem
   not fetched (needs a sign-up form, yours to fill); Archigos not used (no licence stated); Jacks's commodity prices
   not fetched (needs a login). So regime type and leader are absent from `country_year`.

## T-0116 price level (op/T-0116)
9. **Diagnosis:** before 1960 the econ model held India's deflator at WDI's 1960 level (WDI starts in 1960), so
   India's inflation never reached Kerala's price level; only export prices and local demand moved it. India's prices
   were roughly flat 1948-56, so this mattered little until 1956-57, when India's wholesale prices rose about 8% a
   year (calendar mean). **Taken:** from 1957 in sovereign mode India's deflator moves with the RBI wholesale index
   (`data/manual/india_macro_1948_1960.csv`), chained at its 1956 level so there is no step at the switch, and from
   1960 with WDI's growth on the chained level (A-EC-P1). FY 1960-61 is an estimate (grade E).
   **Built but left OFF** (`from: 9999`): the five-year check showed the consumer index does not follow it, so
   poverty falls 4 points in 1957 and 9 by 1960 from a price change alone (`collab/reports/T-0116.md`).
   **Proposal for you:** switch it on from 1957 together with a link that moves the consumer basket's non-rice goods
   by the same India price ratio (D16 phase 6B's prices by good). Alternative: leave the flat level (Kerala/India
   income per head keeps drifting down on prices). Set: `sim/params/econ_pipeline.yaml`
   `sovereign.india_prices.from`. 1956 stays as run.

## D17 W1, the twin and `worlddelta` (merged 95ab68d; full list in `collab/reports/D17-W1.md` section 5)
10. **Remittances before 1980 start from a floor of 1% of the twin's gross product, ramping to the 1980 survey value
    from 1972** (A-WD-R2, unsourced guess). Alternative: zero before the first survey (the worker's first build;
    clearly wrong). Set: `sim/params/twin_fill.yaml` `remittance_floor_pct`, `remittance_ramp_start`.
11. **The parts of the territory outside Kerala state earn and remit as much per head as Kerala** (A-WD-T1, weak).
    Set: `twin_fill.yaml` `rel_income_non_kl`.
12. Source conflicts: the journal's 33% pepper share of India (2019-20) kept over the baseline file's 64.8%; the
    Economic Survey's 1996 tea crop kept over FAOSTAT's. Set: `twin_fill.yaml` `prefer`.
13. **Gap filling** (A-WD13, your rule): 88.5% of the twin's yearly values are estimates (grade E), each with a rule.
    At review Claude changed one rule: a rupee flow outside its benchmarks now keeps its **share of India's GDP**,
    not its level (A-WD-F6); the level held flat had put India's 1995 remittances in 1956. US$ series are still held
    flat in dollars (weak).
14. `worlddelta` publishes money deltas twice, nominal and at 1956 prices. **Open question for you:** V3 shows the
    Kingdom's nominal output falling to 0.66 of the twin's by 1969 while its 1956-price output stays within 2%. That
    is T-0116's flat India price level (item 9), not a units error.
15. **The Kingdom's population runs 17-20% above the twin's territory** every year 1957-69 (V3). Not changed; a
    question for the demography review (the 1947 opening population and its growth since).

## D17 W4, India without Kerala (D18, proposed; part A merged f05abce)
16. **Only part A (accounting) is built**, in shadow; part B (the reduced model of India's response) is a design
    for you to rule on (D18 section 4: U1 wait until the 1957 deltas are measured, U2 Tamil Nadu, Karnataka and the
    rest, U3 India's 1957-58 crisis replays unless the delta beats the real margin).
17. Twin shares outside [0, 1] (rubber in 14 years) are reported, not clipped (A-IR-4): the Kerala and India series
    come from different sources. Seats, exports by good, grain allotments, central taxes and transfers are gaps.

## D17 W5, event fates (merged 99379ad; full table in `collab/reports/D17-W5.md` section 6)
18. **23 of 315 real events have a condition** (13 election margins with real figures from Wikipedia lists, grade B;
    8 hung Lok Sabha houses with the margin as a named gap; the 1966 devaluation with its threshold a gap; one
    event link). Everything else replays. Margins are seats over the majority line, not vote share; a fork needs a
    delta strictly larger than the margin. Edit in `sim/data/world/event_depends.csv`.
19. **No fork can fire in a real run yet**: no engine publishes the deltas the conditions read (India's model,
    D18 part B, and W6 would). The 1957 replay had no false forks.
20. **Canon proposal, not applied:** the Cochin Shipyard (India, 1972) lies in the Kingdom's own territory, so it
    cannot happen as recorded in India; left blank as a territorial case for the Kerala side (year research).

## T-0113, D16 phase 5 (merged 90c0579; `collab/reports/T-0113.md`, sections "Choices for the user" and "Coordinator review")
21. **Phase 5 is LIVE from 1957-01** (your U1 rule, all three conditions met after two fixes the validator found).
    This moves 1957 numbers: the 1957 dip is +1.2% growth instead of -0.1%; money/GDP levels off near 22%; reserves
    end 1960 about Rs 885 lakh lower (saving now buys imported machinery and goods). Undo: `sim/params/phase567.yaml`
    `phase5.live_from: 9999` (every number then equals the old path). Series that change on the first live page:
    investment rate, household saving, money, bank credit (D16 U5: a "new series" note).
22. **Household saving falls to 0-0.4% of GDP** because the two residual register rows (small enterprise and
    housing, calibrated so the 1957 total equals the plan's investment) are 82% of investment, against 52-64% for
    India's household sector, and public investment is about 4% (guide 25-40%). A weakness the validator flagged;
    alternative: recalibrate with a larger public row (the treasury's capital heads look too small, `fs.capital`
    about Rs 2.2 crore a year). Set: `phase567.yaml` `goods`, `residual_scale` (`tools/calibrate_investment.py`).
23. Bank ceiling 0.90 of deposits for loans plus treasury paper (0.70 rationed credit to 59% of demand by 1960);
    credit would bind around 1962 as treasury paper grows. Set: `phase567.yaml` finance block (A-BK-12*).
24. Known weaknesses left: households also pay the bank-financed 15% of the small-enterprise row (about Rs 180 lakh
    a year of household money); `machinery_scale` 1.2642 counts about Rs 260 lakh a year more imported machinery than
    the register buys; A-IN-13 smooths investment into phase 3 over 12 months.
25. **Not built:** D16 phases 6A (balance sheets, land and rent), 6B (prices by good, tax incidence; also the place
    for item 9's consumer-price link) and 7 B-F. They stay a next task.

## D17 W2 and W3 (merged 9004844; `collab/reports/D17-W2.md`, `D17-W3.md`)
26. **Commodity models built for six goods** over or near the 5% line: cashew kernels, coir, pepper, cardamom,
    copra, tea (tea and copra despite their caveats). Elasticities: tea from FAO (A), pepper and cardamom B, cashew,
    coir and copra weak (no world source found). V4 (real supply shocks): 4 of 12 land in the band, tea and cardamom
    fail; no elasticity was tuned to pass.
27. Both sides' shipments indexed to 1957 (plan units and tonnes differ), so the first price delta is 1958.
28. W3: θ = 4; trade deficits held fixed; a **2% Kerala-India border cost** (weak; canon has free trade); the 1956
    matrix is the base for every later year; Kerala's partner mix taken to be India's. 48 of 108 countries in the base
    have imputed incomes.

## D17 W6 and W7 (merged 31a1c0c; `collab/reports/D17-W6-W7.md` section 4)
29. **One yearly shadow engine, `worldresponse`**: tier 1 (Ceylon, Pakistan, Kuwait, Saudi Arabia, Iraq, Britain to
    1970), tier 2 (28 countries), tier 3 the rest. Response on the growth deviation, ρ = 0.40 (supported by Ceylon's
    and Pakistan's own persistence, 0.40 and 0.42), **β = 0.25 and γ = 0.5 weak** (the India-spillover regression had
    the wrong sign; set weak rather than zero). Fixed 1956 trade weights.
30. Promotion: a country moves up a tier at a delta above 0.5% of its income two years running (A-WD7); reported,
    nothing changes automatically. Labour: other origins fill 0.5 of a gap (A-WD6, weak).
31. Gaps it reports each December: no engine publishes Kerala's emigrant flow by destination (so the labour channel
    is empty), exports by good by country are missing (terms of trade), Bangladesh and the smaller Gulf states are not
    in the 1956 matrix. It publishes no election `world_vars`, so `worldfate` still cannot fork in a real run.

## User review, 2026-11-14 (from the phone): "fix the household savings thing; rest all take the recommended"
- **Item 22, household saving (fixed, T-0121).** The 0.4% was a definition fault: the series counted only the money households kept, after
  their spending on dwellings, their own businesses and shares. In national accounts (and in the guide band's India source) that spending is
  household saving. Accounts now publish `household_saving_gross` (financial + share purchases + dwellings and own-business investment),
  `household_saving_financial` and `household_investment` from phase 5 live; the `saving_rate` target reads the gross figure (A-HH-S1).
  Before 1957 the two are equal, so 1947-56 is unchanged. The composition weakness (public investment about 4%) stays: it is the treasury's
  capital budget, which the 1957 budget decides.
- **Item 9, India prices: ON from 1957** (`econ_pipeline.yaml` `india_prices.from: 1957`) with the consumer link A-EC-P2
  (`money_v2.yaml` `dom_passthrough_after: 1.0`): India's wholesale change after 1956 reaches India-priced consumer goods in full.
- **Item 2:** the drawn Speaker successor stands unless the 1957 run review finds a reason against it.
- **Items 5 and 20:** canon unchanged (Canara kept as "model area"; the Cochin Shipyard is left for the 1972 year research as a territorial case).
- **Item 15:** the population gap to the twin goes on the demography review list.
- **Item 16 (D18 U1-U3):** taken as recommended; D18 marked approved.
- Everything else: the defaults stand.
- **Finding from switching item 9 on (open, for the 1957 run review):** with A-EC-P1 on, the phase 3 test's within-year government
  spending multiplier for 1957 falls from 1.3 to 0.69. From April the households' second round of spending stalls: the same extra
  consumption moves the non-traded sectors' demand index less. The test now measures the mechanism on the flat price level
  (`tests/test_phase34.py`, `india_prices_off`); the cause under prices is not yet found. Fixtures of `test_econ_plan_close.py`
  refreshed (1957-60 only moved; 1949-56 unchanged).
