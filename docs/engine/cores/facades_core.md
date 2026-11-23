# facades_core (`sim/kerala_sim/core_v3/facades_core.py`)

**Switch:** `facades.on` (default 1; 0 = nothing computed or published, the economy is unchanged).
**V3 numbers:** V3-200 (society facades: community, identity, society_v2). **Design source:** the legacy engines `world/engines/community.py`, `identity.py` and `society_v2.py`, run as libraries; the gaps are held under D37 section 9.

## Purpose
Runs three legacy society engines (community organisation, Kerala-national identity, and society_v2 caste, communal and literacy effects) as libraries, driven from the v3 state through a small World facade. Their channels reach the government agent one month late, so the agent's movement pressure and identity pressure respond to the v3 economy.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.com`, `self.idn`, `self.v2` | legacy engine objects | Community stock (`com.stock`), identity state (`idn.n`, `idn.grief`, `idn.seen`), society_v2 state (`v2.st`). Held on the facade object. |
| `self.lit0` | share | Adult literacy at the cut (from the facades cutover file). |
| `self.rel0` | per community | Each community's income per head over the mean at the cutover. |
| `self.ratio0` | per community | The legacy income ratios at the cutover (`gap_s` and `ratio_hist`). |
| `self.w` | `_World` facade | Pass-through World: `vals` (channels) and `by_key` (government, politics). |
| `sim.state.hist["facade_ch"]` | dict | This month's channels, read by `government_core` next month (the legacy `~` lag). |

## Model
- **Pass-through reporter (facade):** the three legacy engines step unchanged as libraries; this core only supplies their inputs (income, literacy, population, agent's policies, politics weights) and publishes their channels. No new equations on the outcome.
- **Expected hazards (plain runs):** campaign and protest hazards are Bernoulli draws in the legacy engines. In plain runs the draws are suppressed (`_Rng`) and the expectation is applied after the step: each campaign draw `p` lowers the organisation stock by the factor `(1 - p (1 - a))` (ad hoc rule for the expected halving), and the expected protest count is the sum of `p`.
- **Shocks draws:** shocks runs draw on `sim.rng("facades")` (Bernoulli, legacy engines).

## How it works (each month; yearly steps marked)
1. **Gate:** if `facades.on` <= 0, return.
2. **Income by community:** `inc_c, p_c = _by_com(cells)`; `rel_c = (inc_c / mean_c(inc, p)) / rel0_c`; `ratio_c = ratio0_c x rel_c`; `mean = sum_c (p_c / sum p) ratio_c`. Published as `households.month.income_head_by_community = ratio_c / mean` (`facades_core.py:119-123`).
3. **Literacy:** `literacy = sim.m["literacy"]` if the society core is on; else `lit0 x lit_scale(sim)` (`_literacy`, lines 102-106). Published as `society.literacy`.
4. **Population:** `demography.N` from the demography core when present.
5. **Agent and politics inputs:** the government agent (`government_core.gov`) and `politics_core.pw` are wrapped as `_Gov` / `_Pol` (empty stand-ins when absent).
6. **Legacy steps:** `community.step`, `identity.step`, `society_v2.step` (see code: `kerala_sim.world.engines.community.Community.step`, `...identity.Identity.step`, `...society_v2.SocietyV2.step`).
7. **Plain-run expectations** (not shocks): for each campaign draw `dr` with probability `p`, `stock_org *= 1 - p (1 - a)` where `a = community.cfg["mobilisation_after_campaign"]` (lines 135-139); `exp_protests = sum p` over identity draws (line 140); the community pressure channel is re-published from the stock.
8. **Channels:** keys `community.pressure`, `community.endorse`, `community.tension`, `community.campaigns`, `identity.pressure`, `identity.state`, `society_v2.month`, `society.literacy` into `hist["facade_ch"]` (one-month lag) and `m["society_facades"]` (lines 141-147).
9. **Yearly steps:** none in this file (the legacy engines carry their own yearly parts, not read here).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `state.cells` | persons and deposits by community (`_by_com`) |
| `m["literacy"]` | society core literacy (if on) |
| `demography.core.N` | community totals of the cohort demography |
| `government_core.gov` | agent's adopted and queued policies |
| `politics_core.pw` | politics weights (identity axis) |
| `lit0`, `rel0`, `ratio0`, `stock`, `n`, `grief`, `seen`, `v2` | cutover values from `load_facades(cut)` |
| `sim.shocks`, `sim.rng("facades")` | draw mode and stream |
| `facades.on` | switch |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `government_core` | `hist["facade_ch"]` (the agent's movement press term, `org_*` channels and identity pressure) |
| `m["society_facades"]` | `channels`, `campaigns`, `exp_campaigns`, `exp_protests`, `identity_fired` |
| `households.month` (World facade) | income per head by community, read by the legacy engines only |
| `society.literacy` (World facade) | literacy, read by the legacy engines only |
| Ledger | none |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| facades.on | 1 | switch | calibration | 1 = the three facades step and publish (the agent reads them the next month); 0 = off |

## Calibration and data
- `calibrate(sim)` loads the cutover file `load_facades(cut)` (community stock, identity counts and grievance, society_v2 state, literacy at the cut) and builds the World facade.
- `rel0`, `ratio0`: taken from the first month's cells and the legacy society_v2 ratios at the cut (`gap_s`, `ratio_hist`).
- No GUESS values in this file; the parameters are the legacy engines' own.

## Tests
`sim/tests/test_core_v3_facades.py` (4 tests): `test_off_publishes_nothing_and_changes_nothing` (off path: no output, economy unchanged); `test_cutover_month_is_neutral` (the first month is neutral); `test_plain_takes_expectations_and_shocks_are_keyed` (plain run uses expectations, shocks use keyed draws); `test_channel_reaches_the_government_agent` (channel reaches the agent the next month).

## Known faults, held items and policy decisions
- **Engine fault (held):** payroll's filled posts by community are not built; there is no cadre register in v3, so society_v2's posts block stays at its cutover shares (docstring).
- **Engine fault (held):** protest events are not handed to politics news; the expected protest count is published in `m["society_facades"]` only (docstring; see `news_v3`).
- **Engine fault (held):** education and land gaps are held (D37 section 9), the same as the legacy run.
- No doc mismatch found in this file against its docstring.
