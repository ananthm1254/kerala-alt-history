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
- `ration_issue_price_step`: `food.ration.issue_price`, Rs 1 a maund; raise or cut (overridden by the January repricing until A2).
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
| | `tax.agri_income.schedule` (x the 1957-58 Travancore-Cochin schedule; uniform until the taxation engine, A1) | **0.1** (July 1959, Act 2) | Act |
| Food | `food.ration.issue_price` (Rs a maund) | lever 18.32; the price actually charged is reset each January (A-RT9b) until A2 | session halt |
| | `food.ration.share` (share of rice through the ration) | 0.6 (universal cards, 1957) | |
| Labour | `labour.min_wage.coir`, `.cashew`, `.plantations` (index, end-1951 = 1) | about 1.21 each | wage floor step |
| Covert law | `covert.law.foreign_contributions`, `covert.law.disclosure` (flags) | 1, 1 (the 1957 Acts) | |

Not steerable yet (builds file): the industry recapitalisation (A5), rice imports (A8), a signed credit's own money (A9), the
taxation engine's bands and exemptions (A1).

## Links in force at 1 January 1960
**Live from 1959-01** (the D42 dated set, brought forward by the user for the 1959 pilot): K2 remittance and politics; X2 Kuttanad,
flood, landslide; X1 fisheries output; K7 staffing, sanitation, research; K8 world price, capacity payroll; K1 land: household rent,
tenure in agriculture, land prices, budget, tribunals, organisation; D24 education: fertility, graduates, payroll, literacy,
demography; research links; I1 infrastructure: irrigation, Plan heads, water and health, power, import capacity, budget; D23 taluk
population, labour by division, migration, household demand, skills, location; production index and labour tiers; T1 prices; C2 abkari
revenue and workforce; every `channels` link.

**Off (9999), each for a reason** (D42 section 8): C1 consumption v2 (`households_v2`, saving too high); K3 finance links F1-F9 (bank
lending 35% lower); K1 `hh_class` and `politics`; K7 `poverty`; D23 `hh_income`; D1 `ration_qty`; production `retire_trend_add` and
`investment_posts`; and the links with no reader yet.

Turning one on is a proposal decision: say what it changes (the D42 backtests: `sim/backtests/links-1959-78/REPORT.md`,
`pilot-1959-shadow/REPORT.md`), and date it by editing the lever's dated change between years.
