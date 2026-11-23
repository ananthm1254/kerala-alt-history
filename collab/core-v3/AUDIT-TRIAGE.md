# Audit triage: what to do with each AUDIT-OLD-ENGINE finding (2026-11-23)

Rule for the order "get to a state that can start 1962": anything approved 1952-61 canon depended on (a canon-live drop)
or that makes a 1962 halt answer a silent no-op is **build now**. New capabilities that were shadow-only in the old engine
(links dated 9999) are **needs Gemini design** (a new core) or **later**. Each row also carries the issue class
(bug / engine fault / policy decision, see memory rule).

## Build now (before 1962, v3 rules: on-switch default 1, off path bit-identical, levers, V3-n, tests)

| Audit row | Item | Class | Why now |
|---|---|---|---|
| 21 | Hazard deaths into the cohort array | Engine fault | canon-live in the old engine; population too high after floods |
| 20 | Switch and build effects of Acts (`legislature_core` logs them `held`) | Engine fault | a 1962 Act of those types would silently do nothing |
| 1 + 3 | Yearly class mobility in `cells.cs` (labourer to worker, graduates to middle class, distress sales, displaced workers), fed by labour, education and the prod kernel's displaced workers | Engine fault | canon-live since 1954-56; class mix frozen at the 1961 cut |
| 2 | Write the urban overlay back into the cohort array and cell persons (internal rural to town moves only; Gulf migration stays deferred to before 1970) | Engine fault | canon-live from 1952; published urban share disagrees with the cohort |
| 10 | Sliding-scale windfall export duty and the Commodity Stabilisation Fund rule | Engine fault (mechanism), its rates are levers | canon-live in the 1950s; v3 has flat rates and an idle fund stock |
| 14 | Export credit (concessional refinance) and export promotion stock | Engine fault; rates and budgets are levers | standing schemes silently end in 1962 |
| GROWTH-CHECK | Cover-rule licence trigger as a smooth band, not a hard threshold | Engine fault | small drains move GDP 0.9% for months; makes tests fragile |

## Policy decisions for the user (no build)

| Audit row | Decision | Lever |
|---|---|---|
| 5, 32 | Turn the state-capacity gate on (Act effects scaled by capacity and leakage) | `statecap.gate.on` (needs approval, per COVERAGE) |
| ownership | Sale price rule for the estates (multiple of sale-month profit vs smoothed profit); date and buyer | `own.sale`, `own.price_mult` (decided at a halt) |
| F1 | Branch-growth premise; gold calibration | `bank.branch_growth`, `bank.port.gold_calib` |

## Needs Gemini design (Neon, then Hydrogen for data) — new cores, not regressions

| Audit row | Core | Notes |
|---|---|---|
| 7 | Justice: crime, police, courts, prisons, firings | goal "law"; links to protest events and police posts |
| 8 | Environment: forest cover, encroachment, Kuttanad salinity, sand, hazard multipliers | goal "environment" |
| 6 | Abkari: volumes, prohibition by division, illicit liquor, tappers | prohibition becomes a dated lever |
| 4, 17 | Public payroll by cadre, sanctioned posts, community quotas | caste reservation |
| 18, 19 | Hartal and protest consequences, firm risk hurdle, entry | links justice and investment |
| 9 | Fisheries: stocks, fleets, monsoon ban, trawler clashes | |
| 26 | World price response to Kerala's export volumes | step 7 |

The Neon prompt for these is in `gemini/PROMPT-D-NEW-CORES.md`.

## Later or skip (low value now, or already in a plan)

Rows 11 (stock market, 1980s), 12 (company lifecycle; ownership layer covers the money), 13 and 30 (bank failures, panic:
banking F2-F6), 16 (research stock), 22, 23 (health and education detail), 24 (land price link: with banking F-stage),
25 (household wealth stocks: F-stage), 27 (generic quotas), 28 (budget release profile), 31 (O&M on new assets),
33 (named actors), 34 (festivals), 35 (sport league), 36 (High Range colonies: with environment).

## Built (worker, 2026-11-23; paused at the usage limit after item 4)
Done, bit-identical off: hazard deaths 5f7f3686 (V3-245), Act switch/build effects 24a68564 (V3-246), class mobility 8205a7f4
(V3-247), urban write-back 353b97a7 (V3-248). Left: export slide duty and fund (research notes in the worker's report: fund 67.27
lakh at the cutover in the `fund` instrument; old rule 36-month moving base, rate 0.5, release after 3 months below base, 30%
reserve), export credit and promotion, smooth cover rule.
Issues: policy decisions `hazard.deaths.scale` (small at record rates; named floods via `hazard.pulse`) and `leg.build.guard`
(0: an open build is logged only); engine faults: distress-sale trigger never fires in v3; cell income follows cutover shares
after class moves (capped by the 5% move limit); `urban.mu` gives only ~1,600 net moves a year (V3-214 calibration, to tune).
Items 5-7 (resumed after the reset): sliding duty and fund fdff9769 + 9e8130a2 (V3-249; Neon review applied: deflated base,
releases to growers via transfers, `m["export_duty_eff"]`), export credit and promotion ea5f7288 (V3-250), smooth cover band
bf69786d (V3-251; rice-spiral test re-pinned to its contrast, a stale pin). Fixes 9f735e0e. Full suite: 258 passed, then 1 open
failure: `test_reserve_floor_holds_plain` (engine fault in the V3-85 import backstop under the smooth band; next worker item 0).
Effects 1962-71 (nominal): duty -0.02% GDP; support +0.03%; smooth band -2.3% 1971 GDP (end-point sensitive; licence cuts lift
GDP in this model). Policy decisions: `export.slide.reserve_share` (30% to the fund, 70% revenue: guess, the old Development
Fund is absent), `export.promo.annual_lakh` (3.17 holds the 1961 stock; 30 is the nominal old scheme), `rbk.cover_band` (0.5,
guess) and `fx.cover.smooth.on`. Engine fault, small: the cutover release is double counted (~4 lakh/month) until the fund runs
dry in 1962.
