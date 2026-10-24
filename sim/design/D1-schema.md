# D1. The World schema

The World today is a dict of engine-owned blobs (`world.state[key]`), each engine with its own groupings:
- `politics`: 5 communities × 6 classes by seat;
- `econ`: 3 communities × 5 quintiles × 5 regions;
- legacy demography: 3 religions × 4 divisions;
- `society`: 5 strata × 4 divisions.

The deep simulation needs one shared description of the country that every engine reads and writes. Without it,
knock-on effects cannot pass between engines. This document fixes that description.

## 1. Space: the taluk grid
- **T = 76 taluks**, the Census 2011 sub-districts in `taluks_base.csv` (`taluk_id`, name, district, division).
- **Higher levels are aggregations**: division (Travancore, Cochin, Malabar, Canara), district, the nation. The
  division map comes from `politics/geography.at(year)`; territorial changes (Mahé, a Canara settlement, the Islands
  unit) are rows in `geography/changes.yaml`.
- **Reserve slots.** The array has T_max = 80 slots, the last four inactive, so a new unit (Mahé; the Islands if
  approved) never reshapes the arrays. Active slots for a month: `geo.active[t]`.
- **Constituencies** stay a mapping, not a grid: the seat × taluk weights already built in `politics/` (Dirichlet
  mixes, A-PO-E9).
- **Urban/rural** is an attribute share per taluk (`geo.urban[t]`), moved by the demography engine (migration to
  towns). Municipalities are entities (§3) holding a taluk and a population share.

## 2. People: cells
### 2.1 The core cohort array
`pop.N[t, u, a, s, c]`: persons resident in Kerala.

| Axis | Size | Values |
|---|---|---|
| t | 80 | taluk slot |
| u | 3 | rural, town, city (D9, approved 2026-10-24); a taluk × u pair is a **place** |
| a | 101 | single years 0–99, 100+ |
| s | 2 | female, male |
| c | 5 | savarna, avarna, dalit, christian, muslim |

- **Size**: 80 × 3 × 101 × 2 × 5 = 242,400 floats (2 MB). Monthly ageing moves 1/12 of each age to the next. `city`
  is non-zero only in taluks holding one of the profiled cities (D9 §4.4a).
- **Further dims added with D10** (in `params/schema.yaml`): `z` natural zone (coast, midland, highland; taluk
  shares `geo.zone_share[t, z]`), `f` formality of work (inside `pop.act` as `pop.formal[t, u, g, s, c, f]` for
  workers), `i` origin of people who came into Kerala (`immig.N[i, t, g, s, c]`, the inbound counterpart of
  `abroad.N`).
- **Community axis = the politics and society strata.**
  - The legacy name `bonded` is renamed `dalit` in the schema; the crosswalk keeps both. It covers the former slave
    castes and the Scheduled Castes. Scheduled Tribes go here too until a separate `adivasi` split is needed.
  - Sub-communities (Ezhava inside avarna, Syrian vs Latin Christian, Nair inside savarna) are **share tables**,
    not axes: `pop.sub_share[t, c, j]`. This keeps the array small while the census and politics can still name
    them.
- **Language** is a taluk × community share (`pop.lang_other[t, c]`, Kannada/Tulu/Konkani/Tamil), from the 2011
  taluk table and moved only by migration.

### 2.2 Attributes as conditional shares
These are held at 5-year age groups g (21 groups) to stay small.

| Field | Dims | Categories |
|---|---|---|
| `pop.edu[t, g, s, c, e]` | e = 6 | none, literate without schooling, primary, secondary, higher secondary or technical, degree or above |
| `pop.act[t, g, s, c, k]` (ages 15+) | k = 9 | owner-cultivator, tenant, agricultural labourer, industrial worker, middle (white-collar), business, unemployed, student, not in the labour force |
| `pop.marital[t, g, s, c, m]` (ages 10+) | m = 3 | never married, married, widowed or separated (feeds fertility) |

- Shares sum to 1 over the last axis.
- **Joint use is approximate.** An engine that needs education × activity together uses an IPF crosswalk
  (`world/crosswalk.py`) seeded from the census 1961 table, logged as A-SC1.
- **Literacy** is derived: 1 − share(none).

### 2.3 Households and income
- **Income cells**: `hh.income[t, c, q]` with quintile q = 5 (80 × 5 × 5): mean income and consumption per head.
  `hh.sigma[t, c]` gives the within-cell log spread.
- **The 15-cell econ split stays as an aggregation**: region × (Hindu = savarna + avarna + dalit, Christian,
  Muslim) × quintile. Econ's region axis is the division axis, plus the Islands.
- **Household balance sheets** (deposits, gold, land, debt) are per income cell, as the ledger's
  `households` sub-accounts (`D2-ledger.md`).

### 2.4 People abroad
- `abroad.N[d, g, s, c, o]`: destination d (India, Ceylon, Malaya-Singapore, Burma, Gulf states (one, split later),
  UK, North America, other), age group, sex, community, and origin division o.
- These people are not in `pop.N`. Departures and returns move persons between the two arrays, so the population
  balance stays closed.

### 2.5 Notable people
- These are individual entities (K8, §3), not cells. A notable person is also counted in `pop.N`; the K8 entry is
  extra detail.

## 3. Entities
- **Storage.** One table per kind, as Python dataclass records in `world.entities[kind][id]`, saved as JSON lines
  in the run folder.
- **Ids** are stable and human-readable (`firm:fact`, `org:sndp`, `person:pattom-thanu-pillai`) and used as wiki
  link keys.
- **Common fields**:
  - `id, kind, name, created, ended, taluk, attrs{}, links{}`;
  - `source`: real | transplant | engine;
  - `canon`: approved | proposed | draft.

| Kind | Examples | Owner engine | Notes |
|---|---|---|---|
| `person` | ministers, MLAs, union leaders, athletes, writers | `people` (K8) | real people keep their real birth dates (P-2); careers are allocated by other engines through `people.assign(role, criteria)` |
| `party` | KSC, CPK, League | `politics` | already objects in `politics/parties.py`; the entity is the shared view |
| `org` | NSS, SNDP, the dioceses, Pulaya Mahasabha, unions, chambers of commerce, papers, clubs | `community`, `labour`, `media`, `sport` | membership by cell, strength, alignment, demands |
| `firm` | FACT, KIRI ventures, coir and cashew firms above about 100 workers | `firms` | small firms stay as sector cells |
| `institution` | colleges, hospitals, research institutes, courts | `education`, `health`, `science`, `justice` | capacity (seats, beds, staff), taluk, cost |
| `asset` | power stations, reservoirs, dams, ports, rail lines, roads (by class and taluk), dry dock | `infrastructure`, `power` | capacity, condition, vintage, damage state |
| `project` | anything being built (the Development Fund kit's projects) | `development` (K6) | becomes an asset on completion |
| `state` | India, Ceylon, Pakistan, UK, US, USSR, China, France, Gulf states | `foreign` | relations index and memory (D5 §8) |
| `place` | municipalities, ports, pilgrimage sites | `territory` | taluk link, urban share |
| `policy` | catalogue items in force | `government` | the instance of a catalogue entry (D5) |

## 4. Stocks (non-money)
| Field | Dims | Unit | Owner |
|---|---|---|---|
| `land.area[t, u]` | u = 9 | hectares | `land` |
| `land.holdings[t, z, r]` | z = 6 size classes, r = 4 tenures | hectares | `land` |
| `capital.K[o, n]` | o = 5 (the four divisions + Islands, econ REGIONS5), n = 13 econ sectors | Rs crore at 1948-49 prices | `econ` |
| `capital.taluk_share[t, n]` | taluk share of its division's sector capital | share | `econ` (downscaling for damage) |
| `food.stock[f]` | f = rice, wheat, tapioca, pulses | tonnes | `agriculture` |
| `water.storage[r]` | reservoir entities | million m³ | `power` |
| `livestock[t, l]` | cattle, buffalo, goats, poultry | head | `agriculture` |
| `fish.biomass[z]` | inshore and offshore zones | tonnes | `fisheries` |
| `forest.cover[t]` | | hectares | `environment` |
| `crop.vintage[t, p, v]` | p = rubber, tea, coffee, cardamom, coconut; v = planting year (bounded) | hectares | `plantations` |

Land uses (u = 9): paddy, garden and coconut, rubber, tea, coffee and cardamom estates, other crops, forest, urban,
water and wetland, other.

Tenures (r = 4): owner-cultivated, tenant-cultivated (with fixity), tenant (at will), held by a landlord or temple
(jenmam, devaswom).

## 5. Units and conventions
- **Canonical units in channels:**
  - persons (float), hectares, tonnes;
  - Rs lakh for anything fiscal or ledger-level, Rs crore inside `econ` arrays (as now; the `units` module
    converts);
  - prices as indices with a named base, rates per year unless the name ends in `_m` (monthly).
- **Every field is registered** in `sim/params/schema.yaml` with `dims`, `unit`, `owner`, `lag` (default 1 month
  for cross-phase reads), `description`, and `canon_anchor` (whether approved years constrain it, D7). This is
  econ's `FIELDS` registry, lifted to the World.
- **Dtype**: float64 arrays, as `econ` (A-EC1). Counts are floats, so monthly flows of a few persons stay smooth;
  the census rounds.
- **Time**:
  - monthly ticks;
  - events carry a day;
  - the fiscal year runs from Chingam (mid-August), so the budget month is July;
  - the school year runs from June;
  - crop seasons are Virippu, Mundakan, Puncha.

## 6. Storage and speed
- **Arrays** live in `world.state` like any other value, under their owner's key (`pop.N` belongs to the
  `demography` engine). `World.save` writes arrays to `<engine>/arrays.npz` and the rest to `world.json`.
  `World.load` restores both.
- **Lagged copies** of arrays use `np.copy`, not `deepcopy`. Arrays are small (all of the schema is under 50 MB),
  so a monthly copy costs milliseconds.
- **Monthly snapshots** (`state_YYYY-MM/`) are written at each month's end, for rollback (D6 §6): about 5 MB
  compressed.
- **Performance budget**:
  - ≤ 0.5 s for a native month with all engines on one core;
  - a year in about 6 s;
  - 75 years in about 8 minutes;
  - a 30-seed kickoff of a year in about 1 minute on 8 processes.

  Ensembles are separate processes, one seed each (the World keeps D = 1; `econ`'s draw axis stays for its own
  backtests).

## 7. Crosswalks (`world/crosswalk.py`)
| From the schema | To | Rule |
|---|---|---|
| c (5) | econ COMMUNITIES (3) | Hindu = savarna + avarna + dalit |
| c (5) | politics COMMUNITIES | identity; `dalit` ↔ `bonded` |
| t (80) | division (4–5) | `geography.at(year)` |
| t | seat | `politics/electorate` weights |
| a (101) | g (21) | 5-year groups |
| k (9) | politics CLASSES (6) | the 6 classes; the unemployed, students and those outside the labour force are spread over the six in proportion to the cell's class shares (A-SC2) |
| n (13) | labour sectors | identity (econ sectors) |

## 8. What this replaces
| Today | In the schema |
|---|---|
| `population.total`, `population.groups` (legacy annual) | `pop.N` (demography v2), conditioned to canon in 1947–51 (D7) |
| `society.literacy` by division × stratum | derived from `pop.edu` |
| `econ` population path (A-EC43), literacy path (A-EC42) | read from `pop.N` and `pop.edu` |
| `politics` electorate built from its own division strata | built monthly from `pop.N` (adults, by seat weights) and `pop.act` |

Assumptions introduced: A-SC1 (IPF joint education × activity), A-SC2 (class of the unemployed and students for
voting), A-SC3 (Scheduled Tribes held in `dalit` until split).
