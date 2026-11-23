# Core v3: how the engine fits together

Core v3 is a compact monthly stock-flow engine for the economy, society and politics of the Kingdom of Kerala. It lives in
`sim/kerala_sim/core_v3/` on branch `exp/core-v3`. From 1962 the year cycle runs on it (user, 2026-11-23). The years 1952-61 ran on the
older World engine (`sim/kerala_sim/world/`). v3 starts from the World's approved December 1961 state, and from 1963 it continues from its
own approved state. Design brief: `collab/core-v3/BRIEF.md` (section 12 is the build order, section 14 the rules for a new core).

## 1. The state (`state.py`)
Everything the engine carries from month to month is one `V3State` (struct of numpy arrays). Money is in Rs lakh a month unless stated.

| Part | Shape | What |
|---|---|---|
| `pop.n` | (80 taluk slots, 3 settlements, 21 age bands, 2 sexes, 5 communities) | persons; `div_of_slot` maps a slot to its division |
| `cells` | (5 divisions, 3 settlements, 5 communities, 6 classes) = 450 household cells | persons, income (net of direct tax), gross, tax, consumption, money (`deposits`), expected income, labour force, employed, unemployed |
| `sec` | 13 sectors | output, capacity, utilisation, price index (1.0 at 1961-12), wage bill, surplus, employment, exports, inventory |
| `ledger_pos` | institutions x instruments | the balance sheet: assets positive, liabilities negative |
| `sc`, `cal`, `hist`, `marks` | dicts | named stocks and last-month flows; calibration constants set at the cutover; ring buffers and lags; the World's values at the cutover |

Sectors: rice_food, plantations, coconut_coir, cashew, fisheries, forestry_mining (supply-led, 0-5); other_traditional, modern_mfg,
construction_utilities, trade_transport_tourism, finance_realestate (demand-led, 6-10); public_admin_edu_health (11, the public payroll);
it_business (12). Goods: rice, other_food, clothing, fuel_light, housing_services, other. Divisions: Travancore, Cochin, Malabar, Canara,
the Islands. Communities: savarna, avarna, dalit, christian, muslim. Classes: owner, tenant, labourer, worker, middle, business.
Institutions: hh, firm, se (state enterprises), coop, bank, rbk (the central bank), gov, row (rest of world), inf (chitty funds and
moneylenders). Instruments: currency, deposits, loans, gov_debt_dom, gov_debt_ext, reserves, equity, fund, chitty, inf_loans, small_sav.

## 2. The month (`tick.py`)
`Sim.step()` advances the label one month and calls every core's step in a fixed order. Each core reads what earlier cores wrote this
month (in `sim.m`, the month's scratch dict) and the lagged values of later cores (in `state.hist` and `state.sc`).

Order (from `Sim.__init__`; switches decide whether a core acts, never whether it is called):
1. `legislature.apply_due` (bills whose commencement falls this month; only when the legislature is on)
2. World and environment: `world_boundary`, `world_prices`, `environment`, `diffusion`, `crop`, `india`
3. Money and rates: `rer.pre`, `finance.pre` (rates, interest; FDI and ownership hooks), `portfolio.pre`
4. People: `education.step`, `health.rates`, `demography.step`, `education.after`, `health.after`
5. The budget's plan: `fiscal.plan` (calls the payroll), `crop.pay_grants`, `education.money`, `health.money`, `hazards`, `environment.pay`,
   `justice.pay`, `export_slide`, `export_support`, `world_prices.quota`, `abkari`, `fisheries`, `project_gate`, `labour`
6. Prices and supply: `pricing` (PricingCore in market_trade), `fiscal.ration_costs`, `works`, `infra`, `production`, `rer.post`
7. Demand and settlement: `households`, `demand` (DemandCore in market_trade: consumption, investment, imports, exports, the rice
   market), `fiscal.settle`, `finance.post` (executes every ledger post, financing, credit, notes, reserves, the cover rule), `informal`
8. Slow and political cores: `groups`, `prod_core` (growth kernel), `politics`, `legislature.step`, `government`, `land`, `society`
9. Reporters and after-steps: `statecap`, `culture`, `facades`, `hartals.after`, `justice`, `urban`, `sport`, then `fdi.after`,
   `export_slide.after`, `export_support.after`, `world_prices.after`, `infra.after`, `education.record`, `health.record`

After the cores, `step()` runs the month's checks and records the month:
- `ledger.check`: every instrument's rows sum to zero (stock-flow consistency), no negative stocks;
- HH-3: the cells' money equals the ledger's household money (a constant memo gap from the cutover);
- I-4: the rice account closes (output + stabilising imports - use = change in stocks);
- BoP: the change in reserves equals the sum of the flows abroad;
- I-6 (each December): a year's output plus stabilising rice imports equal sales plus the change in inventories.
A failed identity raises `InvariantError`, which stops the run (a breaking fault, see `docs/year-cycle/troubleshooting.md`).

`Sim.record()` returns the month's indicator dict: gdp, cpi, poverty, unemployment, cover (reserve cover in months of imports),
reserves, loans, deposits, revenue, C, I, X, M, population, capacity, approval, unrest, the checks and more.

Building a sim: `from kerala_sim.core_v3.tick import build; sim = build(seed=1962, cut="1961-12")`. The flags `politics`, `legislature`,
`government`, `land` and `society` add the political cores (the year adapter turns them all on); `shocks=True` turns on the random draws.

## 3. Draws and ensembles
Every random draw comes from a keyed stream: `sim.rng(channel)` gives one generator per (seed, year, channel:month)
(`kerala_sim.world.rng.stream`). So adding a new channel never moves another core's draws, and a month can be rerun alone. An ensemble
is the same start with N seeds (the year adapter's kickoff uses seeds 7000+i, 20 by default). Plain runs (`shocks=False`) have no draws.

## 4. Levers (`levers.py`, `sim/policy/params/core_v3.yaml`)
Every number a session, proposal or event might move is a lever: 1,219 of them (321 policy, 898 calibration) at 2026-11-23.
Each has `value`, `unit`, `tier` (policy or calibration), `note` and optional dated `changes` (`{from: 'YYYY-MM', value}`).
- `sim.L(name)` gives the value in force this month; `Levers.at(name, label)` for any month.
- `sim.levers.set(name, value, from_label)` is a steering change from a month on. It keeps later dated changes; to hold a value, strip them
  as well.
- Policy levers are what the year cycle and the user set; calibration levers are fitted to data and change only in a build, with a V3-n entry.
- Every core has an on-switch lever (`<core>.on`, default 1). With it at 0 the run is bit-identical to the run before the core existed
  (the off path).
`core_v3.yaml` has CRLF line endings: edit it with the Edit tool or a binary-safe script, never `sed -i`.

## 5. The cutover (`cuts.py`, `export.py`)
- `cut="1961-12"` (the default) starts from the World engine's approved December 1961. `export.py` maps World state onto `V3State`: the
  population and households are raked (IPF) to the World's margins, the sectors and the ledger are taken from the World's accounts, and
  `state.marks` keeps the World's values for the cutover checks. The exported state is cached in `sim/core_v3_out/state_1961-12.pkl`
  (gitignored).
- `cut="v3:YYYY-12"` starts from v3's own approved December pickle, `sim/runs/v3-approved/YYYY-12/sim.pkl` (the whole `Sim`). This is
  the start of every year from 1963.
- Neutral cutover rule: a new core must leave the first months unchanged when its policies are at their 1961 levels.
  RERUN-1961 (`collab/core-v3/RERUN-1961.md` section 9) shows the cut is level-neutral; the 1961 gap with the World engine comes from the
  April-August rice squeeze, not the cut.

## 6. The rules every core keeps (BRIEF section 14)
1. An on-switch lever, default 1, with the off path kept and tested (user, 2026-11-22).
2. Off path bit-identical: GDP, CPI, cover and reserves compared with `==` over 60 months, plain and with shocks at seed 7, against a
   throwaway `git worktree add --detach` of the commit before.
3. A neutral cutover.
4. Dated levers with notes and a tier.
5. A V3-n entry in `collab/core-v3/ASSUMPTIONS.md` for each assumption.
6. One test file per item (`sim/tests/test_core_v3_<item>.py`), and from G7 a lever-response test for every growth lever.

## 7. Where things are recorded
| File | What |
|---|---|
| `collab/core-v3/BRIEF.md` | the design brief and rules |
| `collab/core-v3/ASSUMPTIONS.md` | V3-1 onward: every assumption, with the lever and the data |
| `collab/core-v3/REPORT.md` | build reports |
| `collab/core-v3/QUIRKS.md` | known oddities of the code and tools |
| `collab/core-v3/COVERAGE.md` | each World engine key and its v3 owner |
| `sim/ENGINES.md` (Core v3 section) | the registry of cores |
| `docs/engine/cores/` | one page per core; `_facts/` has the generated facts sheets (`python tools/doc_facts.py`) |
| `docs/engine/faults.md` | open engine faults and policy decisions |
