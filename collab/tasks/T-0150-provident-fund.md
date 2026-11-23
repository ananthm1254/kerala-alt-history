status: open
runner: agy (Gemini Flash), branch agy/T-0150 from exp/core-v3
created: 2026-11-24 by Claude (Neon growth review G, item G8)

# T-0150: Core v3 Provident Fund: payroll saving that finances the Plan without the bank (`pf.on`, V3-281)

Why: a 5% Plan raises CPI 2.14x over 1962-71 (baseline 1.76x) because it is financed by the bank. Neon review G (condensed in
`collab/core-v3/GROWTH-REVIEW-G.md`, row G8) asks for a non-inflationary financing instrument the year run can switch on: an
Employees' Provident Fund (India's EPF Act 1952; Malaysia's EPF 1951; Singapore's CPF 1955) whose balances the state borrows for the Plan.
It is a **policy instrument: default off** (`pf.on` 0); a year run turns it on with a dated change at a halt.

## Rules
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe`, from `sim/` with `PYTHONPATH=.`.
  Build: `lv = Levers.load(); lv.set(name, value, "1962-01"); sim = build(seed=1962, levers=lv)`. **Always set scenario levers as dated
  changes after the cutover** (`lv.set(..., "1962-01")`), never by overwriting the value: the cutover calibrations must see 1961 values.
- With `pf.on` 0 the run is **bit-identical** to today (60 months of gdp, cpi, cover with `==`; take the reference numbers before your edit).
- Every number is a lever in `sim/policy/params/core_v3.yaml` (value, unit, tier, note citing V3-281). Files are CRLF or mixed: edit with a
  Python **byte** replace keeping the file's line ending; no `sed -i`, no text-mode rewrite; check `git diff --stat` after each edit.
  Add V3-281 at the end of `collab/core-v3/ASSUMPTIONS.md`.
- Test file `sim/tests/test_core_v3_pf.py` (`pytestmark = pytest.mark.xdist_group("pf")`). Run only your test file plus
  `tests/test_core_v3_r12cores.py tests/test_core_v3_aid_extra.py` (`-n 4 --dist loadgroup`); not the full suite. Cap output (`| tail -20`).
  The ledger check (`sim.ledger.check`, called each month in tick) must stay clean.
- Commit on `agy/T-0150`; never switch branch, push or merge. Another worker (T-0149) is editing `market_trade.py`: do not touch it.

## Scope
`sim/kerala_sim/core_v3/households.py` (consumption: disposable income near line 439), `fiscal.py` (Plan financing, the `plan.v2.on` branch
near lines 120-140, and the July tax-step gap near line 84), `portfolio.py` only if needed to keep PF balances out of the household
portfolio's rebalancing, `finance.py` only for posting, the yaml, ASSUMPTIONS.md, your test, `collab/reports/T-0150.md`.

## Build (when `pf.on` > 0)
1. Covered payroll: `W_cov = pf.formal_share (0.35) x (private wage bill of sectors 6-10 and 12, sec.wage_bill) + m["W_pub"]` (state
   employees are covered; say in the report if W_pub already sits inside sec.wage_bill and avoid counting it twice).
2. Contributions a month: employee `pf.rate_ee` 0.05 x W_cov (deducted from households' disposable income) and employer `pf.rate_er` 0.05
   x W_cov (a cost to firms: a payment firm -> PF; it may raise prices through the existing unit-cost channel if wages there include it;
   keep it simple and state what you did).
3. The fund: the contributions are a household asset and a government liability, outside the household portfolio's rebalancing (so the
   portfolio does not undo them). Pick the cleanest ledger route and explain it: e.g. post as `small_sav` while keeping a separate
   `h["pf_stock"]` that the portfolio's small-savings target ignores, or use households' `gov_debt_dom` holding. Interest `pf.rate` 0.04
   a year credited to the balance (a government interest flow). Withdrawals `pf.withdraw` 0.02 a year of the balance (retirement), paid
   back to households.
4. Crowd-out: households cut their other saving by `pf.crowd_out` 0.35 of the employee contribution, i.e. consumption falls by
   (1 - 0.35) x the employee contribution, not the whole of it. Implement as the deduction from disposable income x (1 - crowd_out) and
   say how.
5. Plan financing: `plan.pf_pass` 0.85 x the month's net PF inflow (contributions + interest credited - withdrawals) is added to `m["Plan"]`
   in the `plan.v2.on` branch, and the same amount joins `h["ext_fin"]` (the V3-275 ring that the July tax step deducts from the gap),
   so PF-financed Plan spending does not trigger a tax rise. The other 15% lowers government borrowing from the bank (no posting needed if
   the fund's cash already reduces the government's borrowing need: check how gov financing is closed in `finance.py`).
6. Publish `m["pf"] = {"W_cov", "ee", "er", "stock", "to_plan"}`.
7. Tests: off path bit-identical (60 months); with `pf.on` 1 from 1962-01 the PF stock grows and `m["pf"]["to_plan"] > 0`; over 120
   months `plan.target_gdp` 0.05 with `pf.on` 1 has a **lower CPI 1971/1962** than `plan.target_gdp` 0.05 alone and real output 1971
   within -2% of it or better; the ledger check passes every month.
8. Report `collab/reports/T-0150.md`: 1962-71 growth, CPI 71/62, cover 1971, PF stock/GDP 1971, and Plan/GDP for baseline, 5% Plan,
   5% Plan + PF, baseline + PF; a code map. Set status: done. Stop and report if tests fail after two fix attempts.
