# sim-validator review: T-0041 (ledger) and T-0045 (econ plan/close, econ_m)

Reviewer: sim-validator (Opus), 2026-10-24. Read-only. Probes:
- an in-memory native World replay, 1951-03 to 1953-12 (`periods/y1951.load_world`, `runner.run`, nothing written to disk);
- the sovereign econ `Model` with the policy ledger, 1949-1960;
- ledger edge cases in a scratch script.

## Verdict: sound with issues
- **Sound.**
  - `Ledger.apply` is correct double entry (`world/ledger.py:153-175`).
  - I-2 is a real check: a wrong explicit `direction` breaks it.
  - On the 1951-53 replay the ledger fund equals the commodities fund to rounding every month.
  - Spreading by the flat or seasonal profile keeps every annual total.
  - Annual parity is honest (pre-refactor fixture).
- **Not sound yet.**
  - One live post creates debt that does not exist (F1).
  - The opening sheet’s largest private stock rests on a mislabelled source (F2).
  - econ_m’s posts disagree with econ’s own SAM (F3), and its spreading rule will misbehave once shocks are wired (F4).

## Findings (by severity)

**F1. HIGH. Grants and supplier credit are posted as external debt.**
- `world/engines/development.py:267-275` posts `out["external_secured_lakh"]` as a `loan` on `gov_debt_ext`.
- The kit adds every secured finance entry to that figure (`world/kits/development.py:402, 473`), whatever its kind. Only
  `DEBT_KINDS` (`:31`) become loans.
- Replay result: 1952-11 posts a 113.2 lakh "loan", the Colombo Plan grants (`params/projects.yaml:35, 43`). At 1953-12 the
  ledger’s `gov_debt_ext` is **140.06 lakh**, against 26.85 lakh in the kit’s `loans`.
- **Fix.**
  - The kit returns `external_loan_lakh` (DEBT_KINDS only) and `external_grant_lakh`.
  - Post loans on `gov_debt_ext`, and grants as `aid_grant` row to gov with `capital: True`.
  - Add a test: ledger `gov_debt_ext` equals the sum of `loans[].outstanding` every month.

**F2. HIGH. The bank credit opening line uses net liabilities, not credit.**
- `params/ledger_opening.yaml:72-83` (and :223-234) sets firm loans of 4807.3 lakh from a "credit-deposit ratio" of
  855.83/877.59 = 97.5%.
- The CSV row it cites (`data/manual/finance_stocks_1948_1955.csv:21`) is tagged `bank_credit`. Its own note says
  "Net liabilities of scheduled banks". So the ratio is net to gross deposits, not credit to deposits.
- India’s scheduled banks lent well under 100% of deposits in 1950-51. I think it was nearer 60-70%, but I have not
  verified that.
- So the opening loans, and the bank and firm net worth, are overstated by roughly a third.
- **Fix.**
  - Relabel CSV row 21 as `net_liabilities`.
  - Add the scheduled-bank advances figure from the same RBI Report on Currency and Finance (1955-56) statement, and
    recompute.
  - Mark the line `assumption: A-LD1` until a Travancore-Cochin figure exists.

**F3. HIGH. econ_m sends government wages to firms.**
- econ’s SAM pays government wages `gw = govt_wage_share x G` to households (`econ/pipeline.py:262`, SAM cell (H,G) at
  `:63`).
- `econ/monthly.py:88-91, 137` instead posts all of `G` as `gov_purchase:budget` gov to firm. In 1952 gw is 15.16 of
  25.27 crore (60%).
- The amount is in the plan, so this is not a MISSING-FLOW.
- **Fix.** Post `wage:public` (gov to hh) for gw and `gov_purchase:budget` for G − gw. Test both against the SAM cells.

**F4. HIGH (phase B). One aggregate scale moves every flow.**
- `econ/monthly.py:106-109` scales wages, taxes, government purchases and transfers by the economy-wide value-weighted
  utilisation.
- Totals are kept only while every sector’s weights average 1 and all multipliers are 1. That holds today, and the
  shape tests pass.
- With sector shocks (probe, a 50% labour-day cut in one month):
  - a public-administration strike cuts private wages by 5.35% (correct: 0%);
  - a cashew cut lowers wages by 1.65% (sector-consistent figure: 2.50%) and government purchases by 1.65% (should be
    unchanged).
- Even today, budget purchases and taxes follow the rice harvest: December is 18.6% above November in 1952.
- This is not D2 §6.2, which says `fiscal` posts spending from a release profile.
- **Fix.**
  - Wages: by sector, `beta x va x u` summed over private sectors.
  - Taxes: by their `econ_fiscal.yaml` bases.
  - G and transfers: by a budget release profile, flat until D5 §5. Keep the year-total test per flow.

**F5. MEDIUM. Phase order, and a year that can be planned twice.**
- January is never posted: the replay shows 0 econ_m posts in 1952-01 and 1953-01. But `run_year` builds all 12 months
  (`world/engines/econ_m.py:46`), and the December `year_totals` (`:61`) includes January. So in native mode, `realised`
  is 1/12 larger than what the ledger saw.
- `close()` stores `realised` only in meta (`pipeline.py:391-392`). The annual accounts ignore the months, so D2 §6.3 is
  not built yet.
- `world/engines/econ.py:50-54` plans again if a December close was missed (for example, a World loaded mid-year: the
  report says econ_m is then inactive). Year y would silently never be closed.
- **Fix.**
  - Run a `plan` step before the market phase, or give econ a January `plan` phase.
  - `plan()` raises if `last_plan` has not been closed.
  - `realised` sums only the posted months.

**F6. MEDIUM. Export duty is posted as paid by the rest of the world.**
- `commodities.py:113-118` posts `tax:export_duty` row to gov.
- T-0045 says taxes come from hh, firm or se. Econ’s exports X exclude the duty, and econ’s private incomes never deduct
  it.
- Once phase B posts `export:` row to firm at border value, row pays twice.
- **Disjointness.**
  - Budget indirect tax and the windfall duty are disjoint as heads: no windfall revenue enters econ (grep of the econ
    params and code).
  - But both tax plantations and coir value added (`econ_fiscal.yaml:12-19`). Effective rates should be shown together.
- **Fix.** Post the duty from firm (exporters) to gov, and have econ deduct it from those sectors’ incomes.

**F7. MEDIUM. Development Fund balances are not tracked, against the D8 A-4 done-criterion.**
- `design/D8-build-phase-A.md:20` says the development balances must equal the engine state.
- The ledger’s Development Fund deposits are fixed at their opening values (`ledger_opening.yaml:163-186`). Spending,
  credits and reimbursements never move them, and there is no test like the fund test.
- Fund releases cut gov’s fund asset with no counterpart (`commodities.py:129-138`), yet `release_lakh` is known.
- **Fix.**
  - Post the Fund credit as fund (rbk) to gov deposits, and spending as gov deposits to firm deposits.
  - Post releases as `transfer:fund_release` gov to hh.
  - Test ledger accounts against `development.month.accounts`.

**F8. MEDIUM. Engines disagree on the same stocks.**
- RBK notes and reserves: money says Rs 49.0 crore (constant 1951-53, `economy_m.py:153`, A-MO4). econ says **20.62
  crore** at 1951 (seeded from the canon 19.6 at 1948-12, `econ/external.py:85-96`). D2 §7 itself cites 19.6. The ledger
  takes money’s figure.
- Public debt holder: the ledger sheet says banks hold it. econ’s `nfa` says households (`pipeline.py:205`).
- **Fix.** Implement I-5 (no World code checks I-5 or I-6 yet), name one owner for notes and reserves, and log the
  choice.

**F9. MEDIUM. Weak or mislabelled lines in the opening sheet.**
- `gov_debt_dom` 534.06 lakh (`:44-56`) is rebuilt from a rounded ratio times a different GDP. econ’s state debt is
  532.33 lakh (1951).
  - It is also the end-1951 planned stock, used at end-Feb 1951. The end-1950 stock is 492.64 lakh.
  - The holder (banks) is an assumption, but the line is labelled `source`.
- Deposits use India’s 9.21%. That is the annual average of gross deposits over national income (NNP), applied to
  Kerala GDP.
  - D2 §7 names a Ceylon analogue. The switch is not logged.
  - Travancore-Cochin’s dense banking (CSV rows 11-13) suggests the ratio could be higher.
- Co-op loans (13,438 thousand) are loans issued in the year, a flow: see the note at CSV row 46. They are not loans
  outstanding.
- Equity is said to be "~5% of GDP", but 2500 lakh is 4.67%.
- The 1952-01 `row gov_debt_ext` cites `external_secured_lakh`, a monthly flow that only happens to equal the stock in
  1951-12.
- Balance sheets that don’t add up:
  - The bank has negative net worth (−350 lakh at 1952-01) with no reserves at the RBK.
  - The RBK fund has no counter-asset.
- **Fix.**
  - Read stocks directly from the state; use the end-1950 stock (or interpolate) for 1951-03.
  - Relabel holder lines as `assumption`, and log the India-for-Ceylon switch under A-LD1.

**F10. MEDIUM. Checks that pass silently** (`world/ledger.py`, `world/runner.py:28-46`).
- A NaN amount passes I-1 and I-2, because `abs(nan) > tol` is False.
- Unknown institution names get balances that I-2 never sums.
- Negative stocks pass, for example repaying more than is owed.
- Default sides by institution (`ledger.py:11-20`) book government lending to firms, such as the Fund’s private credit
  line, as a negative gov liability. NFA stays right, but the balance reads wrong.
- **Fix.**
  - The runner validates `frm`/`to` against INSTITUTIONS, `instrument` against INSTRUMENTS, and amounts as finite and at
    least 0.
  - `check` raises on non-finite values and warns on negative stocks.
  - Require an explicit side for loans and equity when the holder can play either role.

**F11. MEDIUM. Debt service is in the wrong year.**
- December of y posts the service due in y+1 (`development.py:175-176, 277-293`; kit `debt_service(state, year+1)`).
- The budget books it in y+1 (`debt_entry`, a non-consumption head, `econ_fiscal.yaml:76`), and econ’s SAM pays it
  abroad again in its (W,G) cell.
- **Fix.** Post the service in the year it is due (monthly, or in December of y+1). In phase B, econ must not also post
  the non-consumption head.

**F12. LOW. Smaller points.**
- **A-EM1 is reused.** D2 §6.2 defines A-EM1 as consumption smoothing. `econ_monthly.yaml:4` uses it for harvest
  smoothing, and consumption is not modelled. Neither A-EM1 nor A-LD1 is in the `sim/ENGINES.md` register. Name the
  harvest smoothing A-EM2 and register both.
- **The rice profile is too sharp.** Smoothed weights are 0.0 in June and 0.3 in May (`smooth` is correct: matches a
  manual circular average to 4e-16). They apply to all of `rice_food`, including tapioca and other food crops, and to
  incomes that are partly paid at transplanting and weeding. Apply the profile to the paddy share of the sector only, or
  set a floor. Also, an even `smooth_months` would shift the profile by half a month.
- **close() changes the plan.** `drop_before_year` (`econ/ledger.py:148-161`) edits `plan.fs` in place. The shadow
  econ_m reads it after the January close: 1951 `rev_spend` drops from 27.02 to 26.84 crore. Harmless now only because
  transfers clip at 0. Copy `fs` into `Plan`.
- **econ_m reads econ’s internals.** It reads `world.by_key["econ"].model.last_plan` (`econ_m.py:29-35`), outside its
  declared reads: the pattern T-0041 fix 5 removed. Publish the plan as `econ.plan`.
- **The I-6 test is nearly circular.** It checks the month sums against `annual_flows` itself
  (`tests/test_econ_plan_close.py:45-47`), not against the SAM’s T_ind, T_dir and other_tr.
- **Rice stock can go negative.** It can fall below zero (`monthly/economy_m.py:124`, no clamp) and I-4 still passes.
  A-FB4’s 5% handling loss is not in the physical account.
- **Mapping and calendar.**
  - Development spending goes to `firm`; the state ventures should be `se`.
  - econ’s year is the calendar year, while the canon budget was ME 1124. Monthly releases should follow the budget year
    once D5 §5 exists.

## Sourcing table
| Item | Value | Where from | Grade |
|---|---|---|---|
| A-FB4 rice import cost | Rs 600/t landed, all years | `params/econ_benchmark_1948.yaml:73`, "canon budget assumption" (ENGINES.md A-FB1–FB4, weak) | C. Real-world check: in 1952 India paid Rs 20.75 crore for 349,861 t of Burma rice, about Rs 593/t ([Rajya Sabha PQ 2 Mar 1953](https://rsdebate.nic.in/bitstream/123456789/588906/1/PQ_03_02031953_S150_p1383_p1386.pdf)). Government contracts in 1953 were £50–60/t, about Rs 670–800 ([Lok Sabha 1953](https://eparlib.nic.in/bitstream/123456789/1062975/1/01_IV_04-08-1953_p29_p30_s80.pdf)). Plausible for 1948–52, low from 1953. Index it to the drivers’ rice price. |
| A-EM1 harvest smoothing, 3 months | 3 | Claude, weak; reuses D2’s consumption-smoothing id | C, unregistered |
| Rice calendar shares 0.40/0.45/0.15, harvest months | `economy_m.CROPS` (A-AG2) | "prior knowledge of Kerala’s seasons" | C. Shape is right (virippu Aug–Sep, mundakan Dec–Jan, puncha Mar–Apr). Shares need Travancore-Cochin season-wise area data. |
| Currency / reserves | 4900 lakh | saved World `money.month` (checked: 49.0 / 49.0) | Traceable. Conflicts with econ’s 20.6 crore (F8). |
| Stabilisation Fund | 567.70 / 390.62 lakh | saved Worlds (checked exactly) | A (internal) |
| Rice stock | 443,373.8 t / 284,470.1 t | saved Worlds (checked exactly) | A (internal) |
| Development accounts, external debt | 762.28 / 32.22 lakh | 1951 World (checked; the debt row cites a flow field) | A (internal), mislabelled |
| Domestic debt | 534.06 lakh | ratio x GDP; econ’s own state value is 532.33 | Derivation error, wrong date (F9) |
| Bank deposits | 4929.58 lakh | India 9.21% (CSV row 25, a Claude-computed ratio) applied to Kerala GDP | A-LD1 analogue, should say so |
| Bank loans | 4807.30 lakh | CSV row 21: net liabilities, mislabelled as credit | Wrong (F2) |
| Co-op deposits | 106.26 lakh | CSV row 45, Statistical Abstract 1952-53 | A |
| Co-op loans | 134.38 lakh | CSV row 46: loans issued (a flow) | Mislabelled (F9) |
| Equity | 2500 lakh | A-LD1 "~5% of GDP" (it is 4.67%) | C, labelled |

No number in the reviewed code is invented without a label. The weak points are mislabelled sources (F2, F9) and unregistered ids (F12).

## Phase-B risks (when econ_m goes native and the money legs are added)
1. **Phase order (F5).** January is lost, `realised` counts 12 months, and a missed close lets the year be planned
   twice. Gate: a native 1952 replay with the ledger posts summed per flow equal to `close`’s year (a real I-6).
2. **Double posting at the boundary.**
   - Rice imports: agriculture posts about 360 lakh a month (60,000 t at the cap through 1952-53) gov to row, and econ’s
     M will close the goods market including rice. Interaction matrix A03 already says "imports outside the BoP".
   - Export duty: row to gov plus `export:` (F6).
   - Development debt service: development’s posts plus econ’s `fsvc` (F11).
   - Development running costs in budget G against fund-paid programme `annual_lakh`: disjoint by construction today
     (`projects.yaml` programmes have running_cost 0), but nothing enforces it.
   - Gate each with a test that sums each kind across engines against one owner.
3. **Timing changes on promotion.** In shadow, econ closes year y in January and publishes `econ.year` and
   `econ.budget` then: a full year of look-ahead. Native publishes them in December, so development’s revenue cap
   (its optional `econ.budget` read) and the legislature see the year-old budget. Parity P will move by design; the
   expected diffs should be written down first.
4. **Money legs and sides.** Adding deposit legs needs firms to hold deposits (the sheet gives all deposits to hh), and
   explicit sides for gov lending and equity (F10). Otherwise I-2 will pass while balances read wrong.
5. **Shocks.** Once the multipliers are not all 1, the aggregate scale (F4) puts sector shocks into budget flows and into
   the wrong wage bill. `close()` must then use `realised` in the SAM (D2 §6.3), or I-6 and the SAM split apart.
6. **I-3 gaps.** They grow (1953-12: gov +378, row −362, rbk +18, firm −34 lakh a month). Fix F1 and F7 first, or the
   legs will be fitted to wrong flows.

Sources: [Rajya Sabha PQ, 2 Mar 1953](https://rsdebate.nic.in/bitstream/123456789/588906/1/PQ_03_02031953_S150_p1383_p1386.pdf);
[Lok Sabha debate, 4 Aug 1953](https://eparlib.nic.in/bitstream/123456789/1062975/1/01_IV_04-08-1953_p29_p30_s80.pdf).
