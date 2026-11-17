# D23 — Production layer links: households, labour, demography and regions

Status: **design approved 2026-11-17** (user: "Take as recommended": U1-U7 as recommended; `state/decisions.md`). Nothing built. Not canon.
Builds on D20 (`sim/design/D20-production-layer.md`). The education and research engine (D24, next) supplies the education stock
that link L3 reads; section 5 sets the interface D24 must meet.

## 1. Why

The production layer (D20) knows *what* is made, *with which technique*, *where* (division, taluk), *by whom* (owner type) and *by
which skills* (five tiers). Today none of that reaches the rest of the World: in shadow it reads only `econ.year`, `labour.month`,
`firms_agent.hurdle` and `development.power`, and its four planned live links (D20 section 4) are sector output, the TFP add-on,
labour by tier and investment posts. So even when live, coir defibering or cashew shelling machines would move sector output
without moving incomes in Alappuzha or Kollam, unemployment, class or migration; graduates would not limit the technical tiers;
and production's regional map would sit on 2011 populations.

What the engines have now (checked 2026-11-17):

| Engine | Regional detail | What it takes from production today |
|---|---|---|
| households (D13) | 450 cells: division 5 × settlement 3 × community 5 × class 6; LES over 6 goods | nothing. Sector flows go to divisions by **fixed** shares (`households.yaml` `sector_division`, A-HH-1, 1950s SSP) and to classes by fixed E/O matrices |
| labour | bargaining units by sector; one state-wide unemployment rate | nothing |
| demography | `demography.N`: 80 taluk slots × 3 settlement × 101 ages × 2 sexes × 5 communities; `demography.edu` grade split is a **placeholder** (A-DM2-3) | nothing |
| migration | rural → town → city inside each taluk only; pull = state-wide unemployment | nothing |
| econ regions / prod taluks | taluk weights = **2011 Census** persons × district intensity | — |
| transport | taluk travel times and price wedges | nothing |
| development | power: one state-wide shortfall | read by prod |

## 2. Principles

1. **Econ keeps the totals; production supplies the composition.** Each link passes shares (by division, tier, class, good)
   that downstream engines apply to totals they already own. So HH-1/HH-2/HH-3, the ledger and the national accounts
   still close, and nothing is counted twice. Where production's sector *level* is live (D20 link a), the total is
   already production's through econ_m.
2. **One-year lag.** Production steps in December; readers use the last published December (`~prod.*`). That breaks the
   loop demand → output → incomes → demand without solving it in one month.
3. **Each link has its own dated switch** (`prod.links.<id>.live_from`, default 9999) and its coefficients are levers in
   `policy/params/prod_levers.yaml` (generated, as now). Shadow first; approved years replay unchanged.
4. **Fallbacks.** If the input a link needs is absent (engine off, early year), the reader keeps its present rule and logs it.

## 3. The links

### L1. Jobs and incomes by division, tier and owner → households and labour

**Production publishes** `prod.dist` each December, for every econ sector `s`:
- `wage_div[s][d]`: share of the sector's wage bill in each division (workers × tier wage, from establishments);
- `surplus_div_owner[s][d][o]`: share of operating surplus by division and owner type (household, domestic group, state,
  foreign, co-operative);
- `tier_div[s][d][k]`: workers by tier;
- `displaced[s][d]`: workers losing jobs to labour-saving switches or closures in the year (kernel already counts `displaced_k`
  by sector; add the division).

**Households read it** (from `links.hh_income.live_from`):
- `sector_division[s]` for the wage flow becomes `wage_div[s]`; for profit drawings, `surplus_div_owner` summed over the
  household and domestic-group owners. The fixed table stays as the fallback and as the 1958 check (production calibrates to
  econ's 1958, so the two must agree within the research band at the start: a test).
- **Class split by tier** for the wage flow: tier → class map, a lever, default
  unskilled → labourer (rural) / worker (town, city); semi-skilled → worker; skilled → worker 0.6, middle 0.4;
  technical and managerial → middle. Replaces the E matrix row for live sectors.
- **Surplus by owner**: household-owned bins → owner and business classes of that division; domestic groups → business (and
  the finance register when D22 G1 is live, which owns group dividends); state → government revenue (already econ's);
  foreign → outflow (already the external account's); co-operatives → members by a class mix lever (default
  worker 0.5, labourer 0.3, tenant 0.2). Only the *division and class placement* is new; the totals are econ's.
- **Displacement** feeds the January class transitions: displaced workers move worker → labourer in their division and
  community (sector_community weights), and their cells count toward the distress streak. A lever sets the share
  re-absorbed within the year.

**Labour reads it** (from `links.labour_div.live_from`):
- Unemployment by division: labour force from `demography.N` (working ages, division) minus jobs placed by `wage_div` × econ
  workers (agriculture's labour demand for the farm part, as now). The state rate stays the sum, so the existing
  bargaining and money links are unchanged.
- Strike risk by sector already reaches production; the division rates go to politics (deprivation by division) and to
  migration (L1b).

**L1b. Migration pull by place** (small): the job-chance factor (A-MG-3) uses the division's unemployment instead of the
state rate. Movement stays inside the taluk (D9). Moves *between* taluks and divisions are not in D23 (section 7).

### L2. Simulated population for the taluk weights

`prod.taluk` and econ's regions (`econ/regions.build`) weight taluks by 2011 Census persons. From `links.taluk_pop.live_from`
the weight is the January `demography.N` total of the taluk's slot (`crosswalk.taluk_slots(year)`), all ages, falling back to
2011 when demography is off. Option: labour-heavy goods weighted by working-age persons instead.
**Scope question (U2):** production's taluk table only, or econ's regions too (which also feeds regional GDP figures). Both
are dated, so approved years stay as approved.

### L3. Education stock limits the skilled tiers

**Supply.** Workers available by tier and division come from the education stock (D24's `education.stock`; until D24, the
placeholder `demography.edu` with a warning in every year page draft):
- none and literate without schooling → unskilled; primary → semi-skilled; secondary → skilled; higher secondary, ITI and
  diploma → technical; degree and above → managerial and technical (split lever);
- plus on-the-job upgrading: a share of each tier's workers moves up one tier a year (lever, default from the literature,
  research needed).

**Demand.** Production's tier demand (`tier_mix` by technique × workers) by division.

**Clearing.** Tier wage `w_k = tier_wage_k × max(1, D_k / S_k)^(1/ε)` with ε a lever (default to be researched; the
1960s engineer and craftsman premia are the backtest). `kernel.unit_costs` and `full_cost_by_tech` already price labour as
`tier @ tier_wage`; they take the tier wage vector each year, so skill-heavy techniques adopt more slowly when skills are
short, and faster when D24 widens the supply.

**Surplus.** Where `S_k > D_k` the excess is **educated unemployment** by tier and division (Kerala's real 1960s–70s problem),
published to labour and to politics (grievance of the educated young), and later the pool that emigration draws on.

Research needed (no numbers invented here): 1961 and 1971 Census educated persons by level for the Kerala districts; employment
exchange live registers by education (1960s); pay differentials engineer / craftsman / labourer in the 1960s; ITI and polytechnic
outturn.

### L4. Household consumption by class → demand by good

Production's household demand today is one factor (`hh_growth: {"all": ...}`) with an income elasticity per good on
income per worker. The households engine's LES goods (rice, other food, clothing, fuel and light, housing services, other) are
the same categories as `goods.csv` `les_cat` (73 of the 125 goods; the rest are intermediate).

From `links.hh_demand.live_from`:
- `hh_growth[k]` = households' real consumption of LES good `k` over the year (cells summed, deflated by the settlement
  price) against the base year. So a shift of income to the middle class or a food crisis changes what gets made.
- Within a category, goods split by income elasticity applied **per class**: each class's real income per head drives its
  own Engel shift, weighted by its share of the category's spending. This replaces the single `income_pc`.
- **L4b. Demand by division** for non-tradables (D20 section 1 said non-tradables clear by division; the kernel has one market):
  household demand by division from the cells; non-tradable prices adjust by division. Optional; it makes regional service
  growth follow regional incomes. Larger build; can follow later.

Check: production's household demand summed over goods still equals econ's C in real terms (HH-2 already ties the cells to C).

### L5. Where new capacity goes

Today an expansion stays in the division of the unit that expands; only named works are placed by decision. From
`links.location.live_from`, **greenfield capacity** (new bins, and a share of expansions, lever `location.mobile_share`,
default 0.3) is placed by a logit over divisions (later taluks):

`a_dg = β_w log(wage_d) + β_u unemp_d + β_pow power_d + β_port port_g,d + β_t travel_d + β_c log(cluster_dg) + policy_dg`

- `wage_d`, `unemp_d` from L1 and L3; `travel_d` from the transport engine; `cluster_dg` = the division's share of the good's
  capacity (agglomeration); `port_g,d` for goods that ship by sea (port list: research, real ports and dates).
- `power_d`: development has one state shortfall. Until a grid design exists, the shortfall is shared by a division
  table (lever; the High Range hydel stations and their lines are the research).
- `policy_dg`: industrial estates, backward-area subsidies, licensing location: levers set by catalogue instruments and
  year decisions.
- Calibration: the 1958–61 factory file (505 rows by district) for the start; backtest the shift of factory employment by
  district 1961 → 1971 (Census, ASI) in real mode.

## 4. Build order and switches

| Order | Link | Size | Needs | Suggested live |
|---|---|---|---|---|
| 1 | L2 taluk population | small | demography.N, crosswalk | with the D20 live year (1961) |
| 2 | L1 incomes and jobs by place → households, labour; L1b migration pull | medium | the 1958 match test | 1961 |
| 3 | L4 demand by class (L4b later) | medium | households' cell consumption | 1961 or 1962 |
| 4 | L3 skills | medium | **D24 education stock**, research | when D24 is live |
| 5 | L5 location | large | research (ports, power by division, district factory series), transport | after a backtest, 1963+ |

Each is built in shadow with tests, then a 1959–66 non-canon check against `nc_f5` shows what moves (GDP, CPI, budget,
unemployment, class shares, divisional incomes) before the user sets a live date. Assumptions as A-LK-* (renamed from A-PL-*, which plantations T-0060 already uses) in `ENGINES.md`.

**Tests**
- L1: at the 1958 calibration, production's `wage_div` equals `sector_division` within the A-HH-1 band; HH-1/2/3 hold every month
  with the link live; division unemployment sums to the state rate.
- L2: taluk weights sum to the division; with demography off the table equals today's.
- L3: with `S_k` large the tier wages equal `tier_wage` (no change to adoption); educated unemployment ≥ 0.
- L4: real household demand over goods = econ's C (real) within tolerance; with all classes growing alike the result equals today's.
- L5: with β = 0 except clustering, placement equals today's (expansions in place).
- Replay: approved 1958 and any approved later years identical with every switch at 9999.

## 5. Interface D24 must meet (education stock)

`education.stock` each January: persons by taluk slot (or division) × age band (15–24, 25–34, 35–59, 60+) × sex × community ×
level (none, literate, primary, secondary, higher secondary, technical/ITI-diploma, degree, postgraduate/professional),
plus `education.outturn` for the year by level and field (engineering, medicine, science, arts, commerce, crafts).
D24 also owns research stations and techniques first developed in Kerala (the deferred "Kerala-first R&D" of D20 STATUS),
which would enter production through `tech_first`.

## 6. Decisions for the user

| Id | Question | Options | Recommendation |
|---|---|---|---|
| U1 | Can L1–L4 go live for **all** sectors even though production's output index goes live only for three (D20 proposal)? | (a) yes: composition from production everywhere, levels from econ where not live; (b) only for the live sectors | **(a)**: production is calibrated to 1958 in every sector, and composition (place, tier, owner) is where it adds most |
| U2 | L2 scope | (a) production's taluk table only; (b) econ's regions too | **(b)**, dated, so regional GDP and production agree |
| U3 | Tier → class map and co-operative member mix (L1) | defaults above, or yours | defaults, logged as weak |
| U4 | L3 before D24 | (a) build L3 now on the placeholder, live only with D24; (b) build after D24 | **(a)** |
| U5 | L5 scope | (a) divisions only first, taluks later; (b) taluks from the start | **(a)** |
| U6 | Migration between taluks and divisions (not in D23) | (a) a D9 update next to D24; (b) later | **(a)**: L1's division unemployment makes it the natural next step; the Gulf (E2, early 1970s) needs it |
| U7 | Order and live dates | section 4 | as in section 4 |

## 7. Not in D23

- Moves between taluks and divisions, and emigration by skill (U6).
- A power grid by division (a placeholder table stands in, L5).
- Wages by division in the bargaining units (L1 gives unemployment by division; wage rounds stay by sector).
- Production's own fish stock and the open D20 items (STATUS.md).
