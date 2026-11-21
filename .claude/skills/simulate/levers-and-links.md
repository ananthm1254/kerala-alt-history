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
| Food | `food.ration.issue_price` (Rs a maund) | lever 18.32: from 1960 the price charged is the January repricing **minus Rs 2** (A2); quote the price from `agriculture.ration`, not the lever | session halt |
| | `food.ration.offset_anchor` | 20.32 from 1960-01 (A2; 0 = the bare repricing) | |
| | `food.imports.floor_months` (the stock imports defend), `food.imports.cap_mult` (x the monthly import cap) | 1.5, 1.0 (A8) | any halt (a buffer stock: 2.5-3) |
| | `food.ration.share` (share of rice through the ration) | 0.6 (universal cards, 1957) | |
| Labour | `labour.min_wage.coir`, `.cashew`, `.plantations` (index, end-1951 = 1) | about 1.21 each | wage floor step |
| Covert law | `covert.law.foreign_contributions`, `covert.law.disclosure` (flags) | 1, 1 (the 1957 Acts) | |
| Local government (A4, D44; Act 12 of 1959) | `localgov.wards.*` (2,200 people a ward, 8-15), `localgov.reserve.sc_st` (1), `reserve.women_seats` (1), `women.general_p` (0.02), `election.towns_year` (**9999**: municipal polls undated, the user's), `poll_day` 15, `count.rounds` 3, `campaign.lead_months` 3, `campaign.effort_cap` 0.5, `grant.land_revenue_share` (0.1 from 1961-04; paid from a 1961 build) | values from 1960-01 | Act, campaign halt |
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

Look-ahead for a card (B6): `python -m kerala_sim.world lookahead YYYY --to YYYY-MM --out <scratch>.json` (the halted run in memory,
autonomous; writes nothing). `world propose` shows the budget, Plan, financing bands and the links in force (B7).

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

Turning one on is a proposal decision: say what it changes (the D42 backtests: `sim/backtests/links-1959-78/REPORT.md`,
`pilot-1959-shadow/REPORT.md`), and date it by editing the lever's dated change between years.
