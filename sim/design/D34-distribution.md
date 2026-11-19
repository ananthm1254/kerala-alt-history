# D34. Distribution and retail engine (D27 packet D1)

*Status: **proposed 2026-11-19**, phase 3 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase3-infra-distribution-migration.md` (P3) with its
tags; NEEDS-DATA marks an explicit calibration parameter, never a fact. Assumption ids are **A-DB-n** (`A-DS-*` is already used by the
disasters engine).*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `agriculture` / `agriculture_v2` + `kits/crops.food_balance` | one rice stock for the country; need 0.0985 t a head a year; imports fill the gap down to a floor of 1.5 months, **capped at 60,000 t a month** (× `effects.import_cap_mult`, A-AG6); posts `trade:` and `sales:ration` | no places, no private trade, no seasonal carry; the cap is a constant |
| `kits/ration.py` `month_line(need_t, ration_share, rationing, issue_price, ...)` | the ration channel: a share of need at the issue price | the share is a lever, not an outcome; no shops, cards or uptake |
| levers `food.ration.share` (0.45 at end-1951), `food.ration.issue_price`; catalogue `food.universal_ration_cards` (canon: in force from January 1957; share 0.6) | | |
| `households` | the rice price = CPI index × (1 + rice_open_share × Δpremium), one price for the country; remittances and wages by cell | no price by division; no margins |
| `households_v2` (C1, 25 consumption groups) | budget shares by group at one price vector | the same price everywhere |
| `transport` (now superseded by I1's `infra.network`, D33) | 11 nodes, hours, freight Rs per ton-mile (rail 0.025, lorry 0.12, cart 0.30, boat 0.04, `params/transport.yaml`) and rice price wedges by node, each January | read by nobody |
| econ (`econ_m`, SAM) | a trade and transport sector with value added | its margin is not tied to any flow |
| catalogue `B-ration-channel` | open build: "the ration channel as an explicit system" | waiting on this packet |

**Pilot 1959-1978 (fault 5).** The rice stock holds 2.5-3.2 months to 1972, then runs down: 2.0 months, then 0.6. Need grows with
population (about 2.0 Mt a year by the early 1970s at 0.0985 t a head) while the import cap stays at 60,000 t a month (0.72 Mt a year);
once production plus 0.72 Mt falls short of need, the floor cannot be held. This is a **diagnosis to confirm at D0**, not a finding yet:
the rundown may also come from production (fault 2, the land and yield path), from the issue price (demand at a subsidised price) or from
the floor rule. Nothing in D1 tunes the stock path; D1 makes the cap, the channel and the demand explicit, so that the cause shows.

**Real history** (for the backtest, never canon): informal rationing from 1964 on the centre's 12 oz assurance, statutory rationing in
1965 [P3]; about 12,000 ration shops by 1973; Supplyco 1974; 320 g an adult a day in 1983; 52 kg a person a year through the PDS in 1989;
in 1991 95% of households held cards and drew 69.6 kg a consumer a year against an entitlement of 13.8 kg an adult a month; c. 1996
14,234 fair price shops, about 400 households each, none over 2 km away; 1997 24 lakh t through the PDS against a requirement of 48 lakh t
[P3, all tags there]. The catalogue's real template: informal rationing from 1 November 1964, 160 g, about 11,000 shops, 3.5 million card
families. Canon: universal ration cards since January 1957.

## 2. Scope
In: the movement of goods between places (the 11 network nodes, aggregated to divisions; taluks later); margins (transport, wholesale,
retail) by good and place; prices by division relative to the national CPI; storage (private and public) and the seasonal rice price;
the public distribution system as an explicit channel: cards, fair price shops, entitlement, uptake, issue price, leakage, the
government's depot stocks by node; the link from the ration channel back to agriculture's food balance and its import rule.

Out: the national CPI level (econ keeps it; D1 gives only relative prices around it, decision DB-U5); foreign trade volumes (T1); the
port and road capacities themselves (I1, D33); cooperatives and consumer stores beyond the PDS (Maveli and Triveni stores are a later
catalogue entry, DB-U6); credit to traders (K3).

## 3. The engine (`distribution`)
Key `distribution`, module `kerala_sim/world/engines/distribution.py`, model `kerala_sim/distribution/` (`flows.py`, `pds.py`), pure helpers in
the kit `kerala_sim/world/kits/spatial.py` (gravity, mode split, price solve; reusable by K2 and the migration engine). Phase `social`,
`after = ("households", "households_v2", "agriculture", "infra")`, monthly. Mode off 1947-1958, shadow from 1959-01.

### 3.1 State
- **Places:** the 11 nodes of `data/manual/network_1951.csv` (Trivandrum, Quilon, Alleppey, Kottayam, Ernakulam, Trichur, Palghat, Shoranur,
  Calicut, Cannanore, Mangalore) plus Kavaratti for the islands (by sea from Calicut and Ernakulam, A-DB-1); each node carries the
  population share of its catchment of taluks (from demography's 80 slots by the nearest node in network hours, recomputed each
  January) and its division.
- **Goods:** C1's 25 consumption groups (household demand) plus the bulk goods that move between places for production: rice, wheat,
  coconut and copra, rubber, cashew, tea, coffee, pepper, fish, cement, fertiliser, coal, petroleum products (`params/distribution/goods.csv`:
  weight per rupee, perishability, storable, the C1 group or the econ sector it belongs to, the producing sector in prod).
- **Stocks:** private stock by node for each storable good; government depot stock of rice and wheat by node (a split of agriculture's
  national stock, which agriculture still owns, A-DB-2).
- **Prices:** relative price `p[node, good]` (national mean 1.0 by consumption weight) and the margin stack (freight, wholesale, retail).
- **PDS:** cards by division × settlement (as households' grid), fair price shops by node, entitlement (kg an adult a month by grain),
  issue price, offtake, leakage share, the subsidy.

### 3.2 Each month
1. **Supply and demand by node.** Supply: production by division from prod and agriculture (agriculture's district crops, prod's sector
   output by division via the location shares) plus imports landed at ports (Ernakulam, Calicut, Alleppey, Quilon, Mangalore by
   `infra.ports` capacity, or at Ernakulam alone while I1 is off). Demand: C1's spending by group in each division × settlement cell,
   divided by the cell's price; industrial demand for bulk inputs from prod's input-output purchases by division.
2. **Flows.** A doubly constrained gravity model per good between surplus and deficit nodes, with cost = freight by the cheapest mode
   (`kits/network.freight` over `infra.network`, or `transport`'s 1951 network while I1 is off) + a time cost for perishables (A-DB-3);
   the mode split is a logit over the modes' costs (A-DB-4, scale C). Exports leave by the cheapest port.
3. **Prices.** Spatial arbitrage: the price at a deficit node = the source price + the freight + a wholesale margin; the retail price =
   wholesale × (1 + retail margin by good and settlement: city < town < rural, A-DB-5); prices are renormalised so the consumption-weighted
   national mean of each good equals 1.0, i.e. the CPI level stays econ's (decision DB-U5).
4. **Storage and seasons.** Private stock of storable goods carries from harvest to lean months while the expected price rise exceeds the
   carrying cost (interest + storage loss + rent, A-DB-6): the standard competitive storage rule, solved monthly against the expected
   path of supply (the next harvest from agriculture's crop calendar). The seasonal rice price is its outcome, not an input. Government
   depots issue to PDS and do not speculate.
5. **The PDS.** Offtake by cell = min(entitlement × adults × card share, demand at the issue price), × an **uptake** share that rises with
   the gap between the open-market and issue prices and falls with distance to a shop and with income (a logit, A-DB-7, scale C);
   leakage `leak_share` of allotment never reaches the card (C, A-DB-8). The shop network grows with cards: shops = households with cards /
   `hh_per_shop` (C, the real c. 1996 figure was about 400 [P3]), up to the build rate the budget pays for. Allotment to each node =
   offtake demand, rationed pro rata when the government stock is below the floor (A-DB-9).
6. **The government's grain account.** The subsidy = (economic cost − issue price) × offtake; the margin paid to shops = `shop_commission`
   × offtake. Both are already inside agriculture's `sales:ration` and the budget's food subsidy head while D1 is shadow; with
   `links.ration_qty` live the quantity in `sales:ration` is D1's offtake (one number changes, no new kind).

### 3.3 What it feeds (each behind `distribution.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `ration_qty` | agriculture (`kits/ration.month_line`) | the ration channel's quantity = D1's offtake instead of `need × food.ration.share` (row DB01) |
| `food_need` | agriculture's import rule | the import order = government floor stock + the next six months' PDS allotment − stock − procurement, against the cap (A-DB-10); without it, agriculture's population need |
| `import_cap` | agriculture | relays `infra.ports` grain capacity when I1's `import_cap` link is live; otherwise publishes the fixed 60,000 t with a flag, so the binding cap shows as an indicator (`import_cap_binding`) in every run |
| `hh_prices` | households | the rice price by division × settlement = the national price × D1's relative retail price (the CPI index's level unchanged) |
| `c1_prices` | households_v2 | relative prices by group and cell into C1's demand system (A-HC-* elasticities as built) |
| `prod_margins` | prod | the trade sector's gross output = Σ margins × flows (instead of its share of final demand); the transport sector's = Σ freight |
| `location` | prod (D23 L5) | the delivered input cost by division into the location logit (replaces the `travel` term's zero) |
| `channels` | government `when` | `rice_price_gap_pct` (open market over issue), `ration_offtake_share`, `price_dispersion`, `lean_season_rise_pct`, `import_cap_binding` |

## 4. Decisions, laws and levers
`params/distribution.yaml` (every leaf a lever `distribution.<path>` via `tools/gen_levers.py distribution`; read through `levers.overlay`
each month), data tables `params/distribution/goods.csv`, `nodes.csv`, `opening_1959.csv`. Layout:

```
shadow_from: "1959-01"
links: {ration_qty, food_need, import_cap, hh_prices, c1_prices, prod_margins, location, channels: {live_from: 9999}}
flows: {gravity_beta, mode_logit_scale, perish_time_cost, islands_sea_link: 1}
margins: {wholesale: {<good>: ...}, retail: {city, town, rural}, solve_to_trade_va: 1}
storage: {interest_rate_ref, loss_rate: {rice: 0.005, ...}, rent_per_t_month}
pds: {entitlement_kg_adult_month: {rice, wheat}, issue_price: {rice, wheat}, card_share: {city, town, rural}, hh_per_shop,
      shop_build_per_month, leak_share, shop_commission, uptake: {scale, gap_weight, distance_weight, income_weight},
      floor_ration_rule: pro_rata, entitlement_solve: 1}
food_policy: {floor_months: 1.5, lookahead_months: 6, depot_split: by_population}
```

The levers that already exist keep their meaning and their owners: `food.ration.share` (used while `ration_qty` is off),
`food.ration.issue_price` (D1 reads it for `pds.issue_price.rice` when no D1 override is set, one value, A-DB-11). A catalogue act such as a
statutory rationing order moves `pds.entitlement_kg_adult_month`, `pds.card_share` or `pds.hh_per_shop` with `set_param`. New
`policy/readers.yaml` line: `overlay.distribution`. The catalogue build **`B-ration-channel` is done** when phase D2 passes (its effects:
`programme` rows on the shop network and the entitlement).

**Ledger.** No new kind is needed while D1 only reallocates goods (private trade is inside econ's trade sector and its margins). Two posts
are new when `ration_qty` is live:
- `gov_purchase:pds_shops`: shop commissions paid by the government to fair price shop owners (row gov → firms), under the existing
  `gov_purchase:` prefix (leg rule `pay`); one line in `world/accounts.py` KIND_BLOCK;
- `gov_purchase:storage`: depot rent and handling, same rule.
Both are part of the food subsidy the budget already holds: with the link live, the budget's food head is set to their sum by a December
`set_head` row ("Food subsidy and distribution (D1)") so nothing is paid twice (one test).

## 5. Opening (1 January 1959)
- **Prices:** relative prices solved from the 1959 flows so that the national mean is 1.0; the rice price wedges by node from
  transport's 1951 run used only as a check (they come from the same network).
- **Margins:** solved so that Σ margins × flows equals the trade sector's 1958 value added in the approved SAM (A-DB-12: continuity).
- **Storage:** private rice stock at January = the post-harvest carry implied by the storage rule given agriculture's 1958 crop calendar;
  government stock = agriculture's 1958-12 stock, split by node by population.
- **PDS (canon: universal cards since January 1957):** card share 0.95 in every cell (a calibration parameter; canon says universal,
  A-DB-13); the entitlement is **solved** so that the opening offtake equals `need × 0.6`, i.e. the quantity the World draws today under the
  universal-cards instrument (A-DB-14), so switching `ration_qty` on in 1959 changes nothing at the opening; shops = 1959 card households /
  `hh_per_shop` 400 (C). Uptake scale is solved jointly with the entitlement at the opening gap between open-market and issue prices.
- **Islands:** a sea link to Calicut and Ernakulam with a freight rate of the boat mode × 3 (A-DB-1, C; NEEDS-DATA).

## 6. Calibration and backtest
- **D0 diagnosis (before any calibration).** Replay the pilot 1959-1978 and decompose the stock rundown each year into need growth,
  production, the cap and the issue price: `import_cap_binding` months, the import shortfall against the floor, and the stock path with
  the cap lifted (a diagnostic run only, never a canon change). The note's expectation is that the cap binds from about 1972; the report
  states what the run shows.
- **PDS (real mode).** A non-canon replay with the real rationing dates (informal 1964, statutory 1965) and the real entitlements:
  the offtake against 52 kg a person a year in 1989 and 69.6 kg a consumer in 1991, the share of rice requirement through the PDS against
  1997's 24 of 48 lakh t (one half), shops against about 12,000 (1973) and 14,234 (c. 1996). Report the errors; `uptake` and `leak_share` are
  the only fitted parameters, fitted on 1989-91, checked on 1997.
- **Seasonal price.** The lean-season rice rise is an output; real monthly rice prices by district are NEEDS-DATA (the Agricultural Prices
  in India series; flagged for the researcher), so the first check is the sign and order of magnitude.
- **Price dispersion.** No real series is assumed; the first check is that prices are lowest at the surplus nodes (Palghat, Alleppey
  in rice) and the port in imported goods.
- **All-links check:** each link alone from 1959-01 against D1 off, 1959-66, as D23/D24/D26.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| D0 | `params/distribution.yaml`, tables, levers, readers line, engines.yaml row, world_modes rows; the pilot diagnosis (6); `import_cap_binding` published | replay of 1958 exact; diagnostic report written in REPORT.md of the pilot folder |
| D1a | `kits/spatial.py`; nodes, goods, flows, prices, margins; links `hh_prices`, `c1_prices`, `prod_margins`, `location` | opening margins sum to the trade VA; mean relative price 1.0; off ⇒ households unchanged |
| D1b | storage and the seasonal price | a bumper harvest lowers the lean-season rise; storage never negative |
| D2 | the PDS: cards, shops, entitlement, uptake, leakage, depots; links `ration_qty`, `food_need`, `import_cap`; ledger posts; `B-ration-channel` done | the 1959 offtake equals `need × 0.6`; the ledger balances; the food head is not paid twice |
| D3 | all-links check 1959-66; the 1959-78 pilot rerun with D1 (and I1, K2) live, against fault 5; report with proposed live dates | |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| DB-U1 | Geography | (a) the 11 network nodes plus the islands, aggregated to divisions; (b) 80 taluks now | **(a)**: the network has 11 nodes; taluks when I1's network grows |
| DB-U2 | Goods | (a) C1's 25 groups plus about 13 bulk goods; (b) rice only | **(a)** |
| DB-U3 | The ration quantity | (a) an outcome of entitlement, cards, shops and uptake; (b) keep the share lever | **(a)**: `B-ration-channel`; the share lever stays for runs with the link off |
| DB-U4 | The 1959 entitlement | (a) solved so the opening offtake equals today's 0.6 × need (canon's universal cards); (b) the real 1965 statutory ration as a template | **(a)**: continuity with approved years; the real template stays a catalogue option |
| DB-U5 | Price levels | (a) D1 gives relative prices only, the CPI level stays econ's; (b) D1 sets the CPI | **(a)**: one owner for the price level |
| DB-U6 | Consumer stores (Maveli, Triveni) and cooperatives | (a) out, a later catalogue entry; (b) in now | **(a)** |
| DB-U7 | The 60,000 t cap | (a) keep it until I1's `import_cap` is live, publish when it binds; (b) lift it now | **(a)**: a fixed rule is changed only by an explicit, logged link, never to fix the pilot's stock path |
| DB-U8 | Live dates | proposed after D3 | **yes** |

## 9. As built

Built 2026-11-19 (D27 phase 3) as a **first cut**: decisions DB-U1 (a, the 11 nodes), U3 (a), U4 (a), U5 (a), U6 (a), U7 (a); live dates
DB-U8 stay proposals. Engine `kerala_sim/world/engines/distribution.py`, parameters `params/distribution.yaml` (levers `distribution.*`, 21),
channels `distribution.month`, `distribution.pds`. Off to 1958, shadow from 1959-01. Tests `tests/test_distribution.py`. Assumptions
A-DB-1..14 in ENGINES.md (the built subset).

**D0 diagnosis (pilot 1959-1978, off run, from `backtests/pilot-1959-1978/off.json`).** Rice imports reach the 60,000 t cap in 5 months of
1959, 7 of 1963-65, 9-11 of 1969-71 and every month from 1972 (720,000 t a year). The stock holds 2.5-3.2 months while the cap binds part of
the year and runs down from 1973 (2.6, 2.0, 1.3, 0.7, 0.6 months) once it binds all year: **the cap is the cause**, as the note expected;
the issue price and production are not needed to explain it. The premium rises from 0.02 to 0.36 in 1976-78. I1's `import_cap` link is the
logged way to move the cap (Cochin's berth extension raises it to 81,000 t in the I1 shadow run).

**Built:** places (the 11 nodes, rice price by division from the freight wedge of `infra.network`, else the 1951 network); the storage
rule reduced to the national stock (A-DB-6: the price rises at the carrying cost from the last surplus month, plus a scarcity term below
agriculture's floor); the ration system (cards 0.95, shops at 400 households, entitlement solved so the opening offtake = 0.6 x need,
uptake logit on the price gap, income and reach, leakage 10%); `import_cap_binding` in every run; links `ration_qty` (agriculture's
ration quantity) and `channels`.

**Not built** (later steps): goods other than rice and the gravity flows, margins and their continuity with the trade sector (A-DB-12),
private and depot stocks by node, the islands' sea link, links `food_need`, `hh_prices`, `c1_prices`, `prod_margins`, `location` and
the two ledger posts. D1's own `import_cap` link is not needed: agriculture reads I1's cap directly behind `infra.links.import_cap`.
`B-ration-channel` is **not** marked done until the shop network and entitlement are catalogue `programme` rows.

**Shadow report, 1959-60:** offtake share 0.60 (opening) moving 0.57-0.62 with the price gap; about 9,800 shops rising to 10,200
(households / 400; real Kerala had about 12,000 by 1973); lean-season rise about 4.5-4.8%; rice price dispersion across divisions 1.5%
(freight is a small part of the rice price on the 1951 network).
