# Levers and links: the reference for proposals and halt cards

Every number a session, proposal, halt or Act might move is a **lever**: a dated parameter in `sim/policy/params/*.yaml` (about 2,250).
A **link** is a lever named `*.links.<name>.live_from` (or `*.live_from`): an engine passes data to another from that year (shadow
before, 9999 = never). Rules: `sim/policy/README.md`. Who reads each lever: `sim/policy/readers.yaml` (a lever no engine reads does
nothing; D28). Design of the links: `sim/design/D42-cross-engine-links-audit.md` section 8 (dates and the reasons for those left off).

## Finding a lever and its value
`python tools/lever_index.py` (read-only):
- `--run RUN --month YYYY-MM` reads the run's own param tree (`world_approved/params/tree.json`): **the values in force in canon**,
  including every steer directive, forced catalogue measure and Act. Without `--run` it reads only the base files, which miss them.
- `--grep REGEX`, `--file STEM`, `--links` (each link and whether it is live at `--month`), `--changed YYYY` (levers moved that year).
- Example for a June halt: `python tools/lever_index.py --run <halted run> --month 1960-06 --grep "^(fiscal\.plan|tax\.|food\.ration)"`.

Put the current value and the proposed one on the card for every lever a suggestion moves.

## How a lever moves
| Route | When | Note |
|---|---|---|
| Steer `set_param` `{id, set_param, value, from, reason}` | a halt answer or an Act that has passed | `from` at or after the halt month; never before the lever's last dated change ("Cannot rewrite history") |
| Steer `force` `{id, force: <catalogue id>, month}` | an executive or money measure in the catalogue | applies the entry's D28 effects (e.g. a family step) |
| A dated change in `sim/policy/params/*.yaml` itself | moving a link's live date earlier, or a standing premise | `by:` names the user's words and date; only between years (it changes the code's inputs, so resume refuses) |
| Steer `budget` pin | a spending head in the July budget | heads in `catalogue.spending_heads()` |
| The engine's own government agent | everything not pinned | its choices come from the catalogue (`sim/policy/catalogue/`) |

**Catalogue families** (`_families.yaml`; generated ids `family.<family>.<param slug>.<variant>`, usable with `force`):
- `tax_rate_step`: `tax.sales.rate` (one point), `tax.plantation.rs_per_acre` (Re 1), `tax.agri_income.schedule` and
  `tax.excise.schedule` (a tenth); raise or cut; 18-month cooldown, no reversal within 4 years.
- `ration_issue_price_step`: `food.ration.issue_price`, Rs 1 a maund; raise or cut. From 1960 a step acts as an offset to the January
  repricing (A2: price charged = January cost-recovery price + (lever - `food.ration.offset_anchor` 20.32)).
- `spending_head_growth`: up 5%, up 10%, cut 10% on a head.
- `wage_floor_step`: `labour.min_wage.*`, +10%; 24-month cooldown.
- `disaster_relief`: after a flood, Rs 20 lakh a year.

## The levers halts use most (values in canon at 1 January 1960)
| Area | Lever | Value 1960-01 | Moved by |
|---|---|---|---|
| Annual Plan (D21) | `fiscal.plan.pace` (x the phased amount each July) | 1.0 | June halt |
| | `fiscal.plan.borrow_share` (market borrowing, share of revenue) | **0.35** (1959 halt 4) | June halt |
| | `fiscal.plan.credit_share` (foreign Plan credit, share of the phased core) | **0.23** (the Soviet credit) | June halt |
| | `fiscal.plan.revenue_share`, `credit_rate`, `credit_term_years` | 0.3, 0.03, 20 | June halt |
| | `fiscal.plan.tilt.<sector>` (education, health, housing_other, industry, agriculture, irrigation, power, transport) | 1.0 each | June halt |
| Taxes | `tax.sales.rate` | **0.03** (April 1959) | budget, Act |
| | `tax.excise.schedule` | **1.1** (May 1959) | budget |
| | `tax.plantation.rs_per_acre` | **1.0** (May 1959) | budget |
| | `tax.agri_income.schedule` (x the 1957-58 Travancore-Cochin schedule; the revenue row) | **0.1** (July 1959, Act 2) | Act |
| Tax schedules (A1, D43; engine `tax`, **shadow** until `tax.links.budget.live_from` is dated) | `tax.pit.*` (exemption Rs 3,000, slabs, top rate), `tax.cit.rate`, `tax.ait.*` (`exempt_acres`, `uplift_slabs` 1 and `uplift_acres` 15 = Act 2's next-higher slab, `company_rate`), `tax.sales.luxury_rate`, `food_grain_rate`, `dealer_threshold_rs`, `tax.land.rs_per_acre`, `exempt_acres`, `tax.plantation.min_acres`, `free_acres` | `python tools/lever_index.py --file taxation --month 1960-01` | budget, tax bill |
| Budget | `fiscal.budget.measures_in_revenue` (the speech's revenue includes the year's tax measures) | 0; **1 from 1960-07** (A7) | |
| | `fiscal.recap.forced_lakh` (a budget's own recapitalisation of the industry account, whatever its level); `below_lakh`, `amount_lakh` (the rule) | 0; 50, 100 (A5) | June halt |
| Annual Plan heads | `fiscal.plan.food_head_in_works` (the food department's handling head shares the works money) | 1; **0 from 1960-07** (A6, Claude's choice for review) | June halt |
| Food | `food.ration.issue_price` (Rs a maund) | lever 18.32: from 1960 the price charged is the January repricing **minus Rs 2** (A2); quote the price from `agriculture.ration`, not the lever | June budget halt |
| | `food.ration.offset_anchor` | 20.32 from 1960-01 (A2; 0 = the bare repricing) | |
| | `food.ration.reprice_months` (12 January, 3 quarterly, 1 monthly), `food.ration.subsidy_mode` (0 offset, 1 Rs a maund, 2 share of cost), `food.ration.subsidy_rs`, `food.ration.subsidy_share` | 12, 0, 0, 0 (A-RT9d, 1961 builds C17: the dynamic subsidy) | any halt; e.g. monthly at Rs 2 a maund: reprice 1, mode 1, subsidy_rs 2 |
| | `fiscal.ration.budget_basis` (the July budget's ration line: 0 = 12 x one month, 1 = the last twelve months) | **1 from 1961-01** (A-RT8b) | June halt |
| | `food.imports.floor_months` (the stock imports defend), `food.imports.cap_mult` (x the monthly import cap) | 1.5, 1.0 (A8) | any halt (a buffer stock: 2.5-3) |
| | `food.ration.share` (share of rice through the ration) | 0.6 (universal cards, 1957) | |
| Labour | `labour.min_wage.coir`, `.cashew`, `.plantations` (index, end-1951 = 1) | about 1.21 each | wage floor step |
| Covert law | `covert.law.foreign_contributions`, `covert.law.disclosure` (flags) | 1, 1 (the 1957 Acts) | |
| Local government (A4, D44; Act 12 of 1959) | `localgov.wards.*` (2,200 people a ward, 8-15), `localgov.reserve.sc_st` (1), `reserve.women_seats` (1), `women.general_p` (0.02), `election.towns_year` (**9999**: municipal polls undated, the user's), `poll_day` 15, `count.rounds` 3, `campaign.lead_months` 3, `campaign.effort_cap` 0.5, `grant.land_revenue_share` (0.1 from 1961-04: paid monthly as `government.local_grant`, a July budget head and an April-June supplementary; 1961 builds A1, A-LBD-23b) | values from 1960-01 | Act, campaign halt |
| Parliament | `parliament.money_bill_fix` (marks reach money bills; a lost money-bill division is retaken once, then a defeat) | 1 from 1960-01 (A7) | |
| Politics | `adapter.politics.ration_effective` (J1 reads the price paid) | 1 from 1960-01 (C7) | |

## Steer forms added by the 1960 builds
| Form | What it does |
|---|---|
| `credits: [{id, donor, signed, amount_lakh, draw_from, draw_years, rate, term_years, project}]` | a signed foreign credit drawn in each July Annual Plan, at its own rate (A9) |
| `declined: [{id, kind, label, party}]` | a drawn party founding or split, Western quota or Soviet offer is recorded as declined, not applied, no halt (B1) |
| `directives` `forbid` / `bias` | the government agent drops (forbid, id or prefix ending '.', until `until`) or tilts (bias, logit) catalogue entries (B2) |
| `shocks` `pinned_bill` with `effects` or `catalogue` | the Act's D28 effects act from assent (B3); `existing: <bill key>` pins a bill already before the House, the route to give a **routine** bill effects (B4: the order paper names the levers each routine Act could move; otherwise it is paper) |
| `campaign: {"1960-local": {accepted, effort: {party: logit}, stand_down: [{party, division}]}}` | the answer at the local campaign stop (A3); the count runs in rounds, seat tables in the run (`count_YYYY.json`, `seats_YYYY.json`) |
| `parliament.sessions.<s>.marks` on a Finance or Appropriation Bill | halts at its clauses or third stage (A7) |

## Levers and forms added by the 1961 builds (each from 1961-01; off before, so 1952-60 replay exactly)
| Area | Lever or form | Value | What it does |
|---|---|---|---|
| Election | `politics.formation.new_ministry` | 1 | A-PO-F1: a change of government brings a new Prime Minister (the lead party's leader, or its senior member) and a cabinet from the governing parties (the actors' rule fills portfolios) |
| | `politics.formation.honeymoon_approval`, `honeymoon_blend` | 0.55, 1.0 | A-PO-F2: the new government's starting approval (the stock is the government's, not a party's) |
| | steer `cabinet: [{id, from, portfolio, name}]` (or a `params/cabinet.yaml` appointment with `replace: true`, between years) | | the election halt's route to name a Prime Minister or minister over the rule, in its month (`portfolio: "Prime Minister, ..."` sets the PM) |
| Campaign | `politics.campaign.endorse_leanings` | 1 | A-PC-E1: the NSS 0.75 toward the Government; the SNDP 0.25, toward the CPK; the Church and the Samastha never the CPK (per-body values in `params/politics_campaign.yaml`) |
| Covert | `politics.covert.scandal_core_pid` | 0.4 | A-J2k: an exposure spares the funded party's own identifiers (PID at or above the value); 0 = the uniform penalty |
| Local bodies | `localgov.grant.land_revenue_share` | 0.1 from 1961-04 | the grant now moves money (above) |
| Taxes | `tax.links.price_first_month` | 1 | A-TXE-13: a lever moving in the taxation link's first live month is priced |
| Parliament | `ordinance_life_from` (params/legislature.yaml) | 1961-01 | A-LG-O5: an ordinance never takes a settled bill's title; replaced only by a later Act, recorded |

**Timing of tax measures (A-TXE-13):** a measure in month m of year y is a full-year row for year y+1. Rows posted January-July y show in
the July y speech's measures; rows posted August-December y enter the January y+1 plan's revenue (the July y+1 speech's base). The
months left in year y are not collected (a later build).

Look-ahead for a card (B6): `python -m kerala_sim.world lookahead YYYY --to YYYY-MM --out <scratch>.json` (the halted run in memory,
autonomous; writes nothing). `world propose` shows the budget, Plan, financing bands and the links in force (B7).

## Core v3 growth levers (from 1962; V3-268 to V3-281; `python tools/lever_index.py --file core_v3 --grep ...`)
The 1962 cycle runs on Core v3 (`sim/policy/params/core_v3.yaml`, levers under `levers:`; the index marks them `v3`). Set them as dated
changes at or after the halt month, as every steer does: a value overwritten from the start would be absorbed by the December 1961
calibrations. Scenario effects below are 1971 real output against the baseline, from the growth table of 2026-11-24 (guides, not promises).
| Decision | Lever (default) | What it does | Effect seen |
|---|---|---|---|
| Plan size | `plan.target_gdp` (0 = the old base), `plan.scale` (1) | the Plan as a share of output, or a multiple of the old base | 5% of output: +9.6%, CPI 2.14x by 1971 against 1.76x; FX cover falls to 1.3 months |
| Plan quality | `plan.quality` (1), `plan.overrun` (1) | capital delivered per rupee; build time and cost overrun | x2 Plan at quality 0.6, overrun 1.5: -0.5%, higher CPI |
| Tax rule | `budget.auto_tax_on` (1) | the July tax step closing the deficit gap; 0 = the user sets taxes | |
| Aid | `aid.scale`, `aid.grant_share` (0.70), `aid.extra.rate`/`grace`/`maturity` (0.75%, 120, 480 months) | aid above the 1961 level: grant share and IDA-type credit | aid x2 lifts output and cover through 1970 on a 5% Plan |
| Development bank | `credit.dfi.lakh_pa` (0), `credit.dfi.crowd_in` (1.35) | project loans outside the banks, with promoters' equity | 500 lakh a year: +0.4% |
| Directed credit | `bank.directed` (13 weights, 1), `cap.dest_gamma_dir` (0.6) | rations term credit and steers where investment goes | |
| Bank rules | `bank.slr` (0.20), `bank.crr`, `bank.cdr_max` (0.72), `rbk.export_rediscount` | the 1960s RBI limit (liquidity or the credit-deposit norm) | rarely binds: Kerala's banks lent 37% of deposits |
| Export zone | `fdi.ftz` (0), `fdi.ftz.qadm` (0.6), `fdi.ftz.ucurb` (0), `fdi.eq` (0.75), `fdi.hol.months` (0), `fdi.ftz.dom_crowd` (0.35) | zone, its administration, union curb inside it, equity cap, tax holiday, local co-investment | Kandla-style about 0; full reform (0.9, 0.75, 0.10, 60 months): +1.5% |
| Licences | `rbk.lic_pattern` (9 groups; machinery 1.0) | import licence cuts by group; protect machinery with a low value | |
| Devaluation and IMF | `dev.auto` (rule on), `dev.cover`, `dev.months`, `dev.step_*`, `dev.max_total`; `dev.credit_months`, `dev.imf_rate`/`grace`/`maturity` (4%, 12, 48) | the engine's own devaluation rule when cover stays low, and the IMF stabilisation credit drawn with each step | baseline: a second, rule-made devaluation to 1.58 by 1969; its IMF repurchases are 2.25% of output in 1971, the main cause of the 1968-71 cover squeeze. Put the rule's step on the halt card |
| Maintenance | `infra.maint` (8 assets, 1) | under-maintenance wears infrastructure and condition | half maintenance: -3.3% |
| Skilled labour | `gate.enrol_resp` (1.0), `gate.ed_draw` (0.05) | training and recruiting answer a Plan's skill shortage | |
| Provident Fund | `pf.on` (0) and `pf.*` (T-0150, building) | payroll saving lent to the Plan without the bank | |
| Open sectors | `cap.open_dl.on` and `cap.exp_share`, `cap.msub_*` (T-0149, building) | spare capacity exported or replacing imports | |
Switches that keep the old engine (calibration, normally left on): `cap.v2.on`, `credit.term.on`, `plan.v2.on`, `infra.prod.on`,
`labour.pool.on`, `gate.skill_resp.on`, `fiscal.aid_in_gap.on`, `aid.extra.on`, `credit.rbi1960.on`, `credit.dfi.crowd.on`.

## Links in force at 1 January 1960
**Live from 1959-01** (the D42 dated set, brought forward by the user for the 1959 pilot): K2 remittance and politics; X2 Kuttanad,
flood, landslide; X1 fisheries output; K7 staffing, sanitation, research; K8 world price, capacity payroll; K1 land: household rent,
tenure in agriculture, land prices, budget, tribunals, organisation; D24 education: fertility, graduates, payroll, literacy,
demography; research links; I1 infrastructure: irrigation, Plan heads, water and health, power, import capacity, budget; D23 taluk
population, labour by division, migration, household demand, skills, location; production index and labour tiers; T1 prices; C2 abkari
revenue and workforce; every `channels` link.

**Off (9999), each for a reason** (D42 section 8): C1 consumption v2 (`households_v2`, saving too high); K3 finance links F1-F9 (bank
lending 35% lower); K1 `hh_class` and `politics`; K7 `poverty`; D23 `hh_income`; D1 `ration_qty`; production `retire_trend_add` and
`investment_posts`; the taxation engine's `tax.links.budget`, `households`, `prices`, `politics` (A1, 1960 builds: shadow until the
user dates them; the prices and politics outputs have no reader yet); and the links with no reader yet.

**At 1 January 1961** (`python tools/lever_index.py --links --month 1961-01 --run world-1960-01_1960-12-steer-s1960`): as above, plus
`tax.links.budget` **live from 1960-07** (1960 D3 a; the base files still show 9999: always read with `--run`). Still off: `households_v2`,
F1-F9, `land.links.hh_class` and `politics`, `health_links.links.poverty`, `links.hh_income`, `links.k8.foreign_dependence`,
`distribution.links.ration_qty`, `education.links.child_mortality`, `infra.links.network` and `air`, `trade.links.border`, `prod.live_from`,
`tax.links.households`, `prices`, `politics`, the sport `games`, `actors_life`, `budget` and every `proposals` link. Blocked by a defect, so
dating them does nothing useful yet: F1-F9 (lending, C1 saving; builds M3, M6), `tax.links.prices` and `politics` (no reader, C5).
Engines: every real engine is enabled; 20 run in shadow and reach the World only through their links; `transport`, `people`,
`agriculture_v2` and `money_v2` are retired by design (`params/world_modes.yaml`). The overlay levers of nine phase-5 engines (infra,
distribution, abroad, society_v2, justice, fisheries, environment, sport_talent, health_links) were missing from `readers.yaml` until the
1961 builds, so an Act's effect on them did not count; they count now.

Turning one on is a proposal decision: say what it changes (the D42 backtests: `sim/backtests/links-1959-78/REPORT.md`,
`pilot-1959-shadow/REPORT.md`), and date it by editing the lever's dated change between years.

**Core v3 from 1962 (V3-320 to V3-325, the 1962 build).** Levers in `sim/policy/params/core_v3.yaml`, each on from 1962-01 (off before, so 1961 replays unchanged):
`politics.byelection.on|months|art50_months`, `politics.rolls.on`, `leg.vacancy.on` (deaths, by-elections, vacant portfolios, January rolls);
`leg.senate.renew.on` (the Senate half renewal, no senator in two seats); `leg.const.two_thirds|two_thirds_share`, `leg.consensus.max_controversy`
(Constitution amendments need 107 of 160); `politics.reserved.lapse.on|until` (reserved seats' lapse, YYYYMM, 197109 after Act 7 of 1961; a renewal
Act sets `until`); `land.feed.on|hh_class|politics|k_land|k_landlord` (land results into household classes and politics, the A9 links `land.links.hh_class`
and `land.links.politics` on the v3 cores; the World's own `land.links.*` do not apply to v3).

## Mode 2 levers most used at halts (from 1962; values in `sim/policy/params/core_v3.yaml`)
| Lever | What | Default / in force |
|---|---|---|
| `year.econ_rs_mode` | the economic owner the year cycle sets from 1962-01 | 2 (Rust) |
| `fx.border_mult` | the Kerala rupee's price of foreign currency against the peg; 1.15 = a 15% devaluation | 1.15 from 1962-09 (user, 1962 halt 1) |
| `fx.follow_inr` | follow India's exchange-rate moves (June 1966) | 1 |
| `fsc.on`, `fsc.borrow_source`, `fsc.opening_capital_lakh`, `fsc.debt_ceiling_lakh`, `fsc.grant_lakh`, `fsc.debt_takeover_lakh` | the Food Security Corporation | on from 1962-04; banks; 443; 1,200; 0; 0 |
| `food.ration.subsidy_sunset_months`, `food.ration.subsidy_renewed_to` | a below-cost price lasts a quarter unless renewed | 3 |
| `plan.scale` | the Annual Plan tranche against the 1961 level | 1.0 |
| `plan.next.on/start/size/elast/alloc` | the Third Plan (from 1963-08; placeholders until the June 1963 halt) | 1, 1963-08, 1.0, 1.0, Second Plan mix |
| `labour.emp_elasticity` | jobs' response to output | 0.5 from 1962-01 |
| `econ_rs.tfp_drift_pa.agri/mfg/services` | baseline productivity trends | 0.007 / 0.012 / 0.008 |
| `politics.byelection.months`, `leg.const.two_thirds_share`, `politics.reserved.until` | by-election lag, the amendment threshold, reserved seats' lapse | 6; two thirds of 160; 197109 |

## Levers added by the 1963 builds (Rust, mode 2; `collab/BUILDS-BEFORE-1963.md`)
| Lever | What | Default / in force |
|---|---|---|
| `ration.wheat_sub`, `_cover`; `ration.kero_sub`, `_cover` | wheat and kerosene on the ration card: the price cut and the share of buyers on the card (D-253); paid by the Food Security Corporation | 0, 0.6; 0, 0.5 (a halt choice) |
| `fsc.spv_on`, `fsc.handling` | the Corporation as a special-purpose company with depots and a balance sheet (D-254); handling cost on rice issued | on from 1963-01; 0.06 |
| `credit.max_growth` | the banks' credit-growth ceiling a year (below 0 = 0.18); financial deepening raises it | -1 |
| `credit.cap_all` | every lending route keeps to that ceiling (D-255, a fault fix) | on from 1963-01 |
| `tax.resid_on`, `tax.resid_rate`, `tax.resid_corp_cut` | stamps, vehicles, land revenue and other duties as a levy on household spending (D-256, a fault fix); `tax.resid_rate` is the Budget's rate for those heads, `tax.corp_rate` the company tax | on from 1963-01; 0.0129; 0.5 |
| `firms.pool_payout`, `firms.pool_keep_dep` | the small-firm pools' payout share (forced saving, the fast road), and their keeping depreciation | -1 (as boot), 0 |
| `labour.women_on`, `labour.index_scale`, `tfp.trade_scale` | women joining a tight labour market, wage indexation's strength, trade-scale productivity (fast-road package) | 0, 1, 0 |
| `trade.margin_b2b_on`, `bank.fisim_on`, `svc.b2b_on`, `hh.engel_hosp` | the services builds (D-250 to D-252): margins by source, bank output from loans and deposits, business service purchases, the hospitality tilt | off (bank output: 1964 builds A10) |
| `export.book_kerala`, `construction.bridge_loan`, `credit.chitty_on` | Kerala's own export lines, project finance, the chitty channel | policy choices (D-238, D-240, D-243) |

Routes, the levers' weak spots and the card recipes are in [v3-rust-notes.md](v3-rust-notes.md).
