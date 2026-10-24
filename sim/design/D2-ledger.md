# D2. The monthly stock-flow ledger

**Why.** Knock-on effects are only trustworthy if nothing is created or lost between engines. A flood that destroys
a mill should show up as:
1. lost capital and output;
2. lost wages and profit;
3. lower sales tax;
4. relief spending;
5. more borrowing.

Each step should follow from one posting, not from five separate assumptions. Today, conservation is checked only
inside the annual `econ` engine (SAM-lite, `econ/accounts.py`), so the monthly engines (food, money, the
Development Fund, the commodity fund) are outside it.

## 1. Institutions and their sub-accounts
| Institution | Sub-accounts (examples) |
|---|---|
| `hh` households | income cells (t, c, q), aggregated to divisions for flows; emigrants abroad as a separate `hh_abroad` |
| `firm` private firms | by econ sector; large firms (entities) as named sub-accounts |
| `se` state enterprises | named enterprises (FACT share, KIRI ventures, the state railway, the coir corporation) |
| `coop` co-operatives | credit and producer co-operatives (added with `banking`) |
| `bank` banks | commercial banks; chit funds later |
| `rbk` Reserve Bank of Kerala | note issue, reserves by currency, the Commodity Stabilisation Fund (held at the RBK, A-M50d) |
| `gov` government | treasury; budget heads as sub-accounts; the Development Fund and its three accounts; local bodies later |
| `row` rest of the world | India, Ceylon, the Gulf, the rest (econ PARTNERS), aid donors |

## 2. Flows (kinds)
Each flow is a **post**: `world.post(kind, frm, to, amount_lakh, sub={...}, engine=key, ref=event_or_policy_id)`.
It is double entry by construction: one call debits `frm` and credits `to`.

| Group | Kinds |
|---|---|
| Goods and services | `consumption`, `gov_purchase`, `investment`, `export`, `import`, `intermediate` (the IO block, later) |
| Factor incomes | `wage`, `profit`, `rent_land` (tenant → landlord: central to land reform), `interest`, `dividend` |
| Taxes | `tax:<head>` (land revenue, customs, export duty, excise, sales, income, stamps …) |
| Transfers | `transfer:<head>` (pensions, relief, scholarships, ration subsidy), `remittance`, `aid_grant` |
| Capital and finance | `loan`, `repay`, `deposit`, `withdraw`, `currency`, `reserve`, `bond`, `equity` |

- **Posting is where money effects are written.** An engine that spends, taxes, lends or pays wages posts. It never
  writes another engine's balance.
- The government's budget heads are sub-accounts of `gov`. A budget is a monthly release profile per head
  (`fiscal`, A-LG and D5 §5).

## 3. Balance sheets
Each institution holds, by sub-account:
- currency, deposits, loans (asset or liability by side), government debt (domestic or external), reserves by
  currency (`rbk`);
- equity (as book value at first);
- real assets (capital, land at market value, gold).

Monthly rule: `stock_end = stock_start + net flow in that instrument + revaluation`.

Revaluation is posted separately, by:
- exchange-rate events (A-MO8, now fed back);
- land prices;
- the stock index.

## 4. Physical accounts
These are the same idea in natural units. Each has an owner, and each conserves.

| Account | Identity (monthly) | Owner |
|---|---|---|
| **Population** | `N' = age(N) + births − deaths − departures + returns`; internal moves sum to zero across taluks | `demography` |
| **Persons abroad** | `A' = A + departures − returns − deaths abroad + births abroad (ignored at first)` | `migration` |
| **Food** (rice, wheat, tapioca, pulses) | `stock' = stock + harvest + imports − consumption − losses − exports` | `agriculture` |
| **Power** (MWh) | `generation + imports = sales + losses + unserved` (unserved > 0 is load shedding) | `power` |
| **Water** (per reservoir) | `S' = S + inflow − turbine release − spill − evaporation` | `power` |
| **Land** (per taluk) | Σ uses = taluk area; conversions move hectares between uses; Σ tenure = agricultural area | `land` |
| **Capital** | `K' = K + investment − depreciation − damage` | `econ` |
| **Fish** | `B' = B + growth(B) − catch` | `fisheries` |

## 5. Invariants (checked every month by `world check`)
| Id | Check | Tolerance |
|---|---|---|
| I-1 | Every post has both sides; Σ over institutions of net lending = 0 | relative 1e-9 |
| I-2 | Each instrument: Σ assets = Σ liabilities (deposits, loans, currency, bonds) | 1e-9 |
| I-3 | Stocks follow flows (§3) | 1e-9 |
| I-4 | Physical accounts close (§4) | 1e-9 |
| I-5 | Totals agree across engines: population in `demography` = `politics` electorate base = `econ` per-head denominators; output in `econ_m` = the sum of crop values from `agriculture` for the crop sectors | 1e-6 |
| I-6 | Annual: the 12 months of `econ_m` add up to `econ`'s closed year (§6) | 1e-9 |
| I-7 | Registry rules: one holder per office; the dead hold nothing; entities ended are not posted to | exact |

A failed invariant halts a native run with the failing posts listed. It is a bug, not a result.

## 6. The economy: monthly block inside an annual frame
The annual `econ` engine (E1) stays: its structure (13 sectors, TFP catch-up, factor movement, fiscal and external
rules) is the tested core. It is split into three parts, and a new monthly block sits between them.

### 6.1 `econ.plan(year)` at January (A cadence)
- Capacity `Y*[o, n]` from capital, labour (from `pop.act`, no longer econ's own path), TFP.
- Trend prices.
- The expected budget (the government agent's budget from July of the previous year, D5 §5).

### 6.2 `econ_m.step(month)`: new monthly block (M cadence, `market` phase, D3)
- **Utilisation** `u[o, n, m] = seasonal[n, m] × power[o, m] × labour_days[o, n, m] × damage[o, n, m] ×
  demand[o, n, m]`:
  - `seasonal` comes from the crop calendar via `agriculture` for the crop sectors, and from a fixed profile
    otherwise;
  - `power` is 1 − the shortfall share for power-using sectors, from `power`;
  - `labour_days` falls for strikes, hartals and sickness, from events (D3);
  - `damage` comes from `disasters`;
  - `demand` applies to non-tradables only: demand over capacity.
- **Output** = `Y*/12 × u`.
- **Incomes** are posted: wages and profits by sector, rents.
- **Spending**:
  - households consume from income with a smoothing rule (`c_m = c̄ + 0.3 × (income_m − ī)`, A-EM1, weak);
  - `fiscal` posts government spending by head from the monthly release profile.
- **Prices**:
  - tradables follow border prices (`drivers`, `commodities`) with the existing pass-through (A-EC50);
  - non-tradables follow `0.3 × ln(demand / capacity)` (A-EC20, now monthly);
  - the CPI per quintile comes from the basket, replacing `money`'s `0.8 × India WPI` rule (A-K4, A-MO2) once B-5
    is built.
- **Imports** close the goods market (A-EC32) and are posted to `row`. Reserves move.

### 6.3 `econ.close(year)` at December, after the month's other engines
- It takes the realised monthly totals as given (output, prices, receipts, spending, trade, remittances).
- It builds the year's SAM and stock-flow check (the existing `accounts.py`).
- It runs factor movement and investment allocation for next year (A-EC17).
- It writes the budget outturn and the economic survey tables.

### 6.4 Parity rule
With no monthly shocks and a flat seasonal profile, `plan` + 12 × `econ_m` + `close` reproduces E1's `advance()`
year to 1e-9 (gate A-7).

### 6.5 Price basis
`econ_m` replaces `monthly/economy_m.money_month` as the price engine from 1952 only. Approved months keep their
imported prices.

## 7. Opening balance sheet (end 1951)
Built once (task A-4) from:
- E1's 1951 state (NFA by institution, debt);
- `money` (notes Rs 19.6 crore at December 1948, then the 1949–51 path);
- `commodities` (fund balance) and `development` (account balances, loans);
- `fx` (reserves by currency).

Where a stock has no source (bank deposits, household gold, firm debt), it is set from analogues (Ceylon 1950:
deposits as a share of GDP, A-LD1) and logged. Gaps go to the research list.

## 8. What changes in existing engines
| Engine | Change |
|---|---|
| `development` | posts its transfers, project spending, loans and debt service instead of writing `development.ledger` rows into `econ` |
| `commodities` | posts duty (`tax:export_duty`) and fund flows to `rbk` |
| `money` | posts note issue; becomes `rbk` balance-sheet owner |
| `econ` | plan/close split; reads the ledger at close instead of the policy ledger file |
| `params/policy_ledger.yaml` | retired for 1952 on: budget changes come from the government agent's budget (D5 §5); approved 1950–51 rows stay as history |

New assumptions: A-EM1 (consumption smoothing), A-LD1 (opening stocks without a source). Tolerances are A-EC2's.
