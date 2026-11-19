# D36. Trade engine (D27 packet T1)

*Status: **proposed 2026-11-19**, phase 4 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase4-trade-society-crime.md` (P4),
`research/real-kerala-india-trade-1950s.md` (KI), `research/real-trade-1950s.md` (RT), `research/real-trade-targets-1950s.md` (TT) and
`research/world-commodity-elasticities.md` (WE), with their tags; NEEDS-DATA marks an explicit calibration parameter, never a fact.
Assumption ids are **A-TD-n** (unused in ENGINES.md; `A-TR-*` is the 1956 trade block this engine wraps). Interaction rows **TD01-TD16**.*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `econ_m` `_export_factor` (A-TR-1) + `econ/external.py` | 16 export lines (`COMMODITIES`) = sector value added × a fixed export share × (world price over the plan year's price) × (plantation tonnes over no-response tonnes) × the RBK peg; partners from fixed shares (`partners_for`, A-EC-G6b) over 4 partners (india, ceylon, gulf, rest_of_world); the Suez factor; the works' exports (T-0125) | exports are supply × a share: no foreign demand, no competitor, no price effect on volume; the partner split never moves |
| `imports` (A-TR-3, A-TR-5) | 9 non-rice goods = content × a driver (LES consumption categories, sector VA, investment); `params/trade_policy.yaml` tariffs, quotas, export duties (all empty) with a weak elasticity; the RBK peg scales quantity by `peg^(1-e)`; the RBK's licence cut on 5 consumer goods; coal and cotton from development | content shares fixed at the January 1956 plan; no home good to substitute toward; a quota simply truncates; partners "judgement (weak)" |
| `agriculture` (A-TR-2b) | rice imports (government overseas plus 45% private from India, `trade_india.yaml`), capped at 60,000 t a month | quantity owner; stays so |
| `commodities` | sliding-scale windfall duty on 3 goods into the Stabilisation Fund | one rule, three goods |
| `rbk`, `rbk_policy` (A-RB-2) | reserves from the ledger; the monthly rule: tighten, cut licences, devalue in 10-20% steps, **no revaluation** (user 2026-11-10/11) | the devalued `peg_rate` reaches exports and import volumes but **not prices**: `money` builds the CPI from `inr_per_krs` = basket par / INR anchor, never from `rbk_policy.policy.peg_rate` (money.py lines 102, 420). An RBK devaluation moves no domestic price |
| `worldmarkets`, `worldtrade`, `worldresponse` (D17, shadow) | price delta for goods where Kerala is large; hat algebra with India split into KL and the rest; country response | Kerala's shipments come from econ_m's value over a price factor; the KL row is the twin's |
| data | `data/world/world_export_year.csv` (FAOSTAT world and India exports of 9 goods incl. **cashew in shell** from 1961), `trade_year.csv` (TRADHIST bilateral totals 1948-2014), `price_month.csv` (Pink Sheet and market series incl. competitor origins: tea Colombo and Mombasa, rubber Singapore, copra Manila, shrimps), `kerala_export_shares.csv` | goods-by-partner trade is not in the record (COVERAGE.md); FAOSTAT import rows by reporter were not kept |

**Pilot 1959-1978.** Reserves and deposits pile up from 1975 (cover 18 months by 1978): the standing policy (build cover, an undervalued
peg, no revaluation) acting on exports and imports that do not answer prices. T1 does not change that policy (canon); it makes the peg,
tariffs and licences act **through prices**, so that the policy's costs (dearer imports, home inflation, licence rents) show.

**Canon in force at 1 January 1959:** the Treaty of Friendship working terms (Dec 1947): **own tariff, free trade with India**, a
re-export revenue clause [VERIFY its wording at build in `wiki/`], the semi-open border; the Kerala rupee 1:1 with the Indian rupee, own
par 21 US cents with a basket rule (A-MO6); the RBK reserve rule (user 2026-11-11); `trade.india_import_rules_1957` (no re-export of goods
India bars; approved 1957: "no re-export boom"); the windfall duty and Commodity Stabilisation Fund (1950); `trade.kerala_export_promotion_board`
and `trade.raw_rubber_statutory_price_revision` in force as paper (`acts.catch_up.*`, waiting on `B-commodity-fund`). GATT applied (draws
1949-50). No clearing agreement, no import-licensing schedule beyond the RBK's cut. Builds waiting on T1: `B-commodity-fund`,
`B-devaluation-duties`, `B-import-rules`.

## 2. Scope
In: exports by good and partner from partner demand with Kerala's share moving by relative price; imports by good and partner from home
demand with home-foreign substitution; tariffs, quotas, licences (with their scarcity premium), export duties, statutory prices, exchange
rates and clearing arrangements as levers; the border with India (free trade, re-exports, India's own barriers); port tonnage and
congestion (I1); the balance of payments; the feeds into econ_m, imports, money's price block, production, the RBK, commodities and D17.

Out: rice quantities (agriculture and D1 keep them; T1 prices and routes them); services trade beyond tourism and freight (X3 later);
capital flows and external debt (finance and the ledger; T1 only reads them into the BoP); the RBK's rule itself (canon policy).

## 3. The engine (`trade`)
Key `trade`, module `kerala_sim/world/engines/trade.py`, model `kerala_sim/trade/` (`armington.py`, `demand.py`, `imports.py`,
`policy.py` (tariffs, quotas, licence premium solve, duties), `border.py`, `ports.py`, `bop.py`), pure functions reusable by the backtest.
Phase `social`, `after = ("households", "econ_m", "agriculture", "abkari", "distribution")`, monthly; partner demand recomputed each
January. Mode off 1947-1958, shadow from 1959-01 (`params/world_modes.yaml`). Deterministic: no random draw.

### 3.1 State
- **Goods** (`params/trade/goods.csv`): the 16 export lines of `COMMODITIES` plus the import goods of `imports_by_good.yaml` (sugar,
  other_food, cloth, kerosene_fuel, fuel_inputs, raw_cashew, machinery, intermediates, other_consumer) plus rice, coal, cotton (owned
  upstream) and gold (informal channel). Columns: `class` (`commodity` or `differentiated`), econ sector, prod goods, C1 group, world price
  series and competitor series (`price_month.csv` names), FAOSTAT name, tonnes per lakh at 1958 prices, port mode (bulk, break-bulk).
  Typing (A-TD-1): **commodity** = pepper, cardamom, tea, coffee, rubber, copra, coconut oil, coconut_other, spices_other, timber, mineral
  sands (homogeneous, priced at the world price, Kerala a price-taker unless D17's large-supplier delta is live); **differentiated** =
  cashew kernels, coir and products, fish and prawns, traditional_mfg, manufactures (Armington).
- **Partners** (`params/trade/partners.csv`, A-TD-2): india, ceylon, gulf, other_asia (Burma, Malaya-Singapore, Indonesia, Hong Kong),
  japan, uk, western_europe, ussr_eastern_europe, north_america, rest_of_world; each with its TRADHIST importer codes, currency block
  (rupee, sterling, dollar, clearing) and the 4-partner aggregate econ_m and the RBK use (india, ceylon, gulf, rest_of_world).
- **Stocks:** exporters' carry-over by good (unshipped tonnes when ports bind); the licence regime (quota by good, premium); clearing
  balances by partner (0 unless an agreement); the Armington weights α[partner, good] and β[good] solved at the opening.
- **Prices:** Kerala's FOB price by good (differentiated goods adjust; commodities = world), landed price by good and partner, home
  price by good (prod.goods price relative to its base, monthly-interpolated with the CPI), export and import unit-value indices.

### 3.2 Each month
1. **Exchange rates** (`trade.fx`). Rupee per US dollar = money's basket par × `rbk_policy.peg_rate` (A-TD-3: one rate, two owners kept:
   money owns the par and the basket rule, the RBK the peg factor); the Indian rupee cross = par/anchor × peg. Published every month;
   behind `fx_prices` money's price block reads it (3.4).
2. **Partner demand** D[r, g] (volume index × opening volume; January, held for the year, spread by econ_m's monthly profile).
   - *Commodity and differentiated goods with a FAOSTAT name:* world export volume of the good (`world_export_year.csv`, from 1961; 1959-60
     backcast on the 1961-63 trend, flagged) × region share. Region shares at the opening from `params/trade/region_shares_1959.csv`:
     cashew from Coulter's 1973-76 import shares (USA 45.3, USSR 26.4 of 97.0 kt, [S] P4 T1.3), the rest from India's direction of trade
     1960-61 (UK 26.9%, USA 16.0, Japan 5.5, USSR 4.5, ... [P] P4 T1.2) as a proxy (A-TD-4, C, **NEEDS-DATA**: FAOSTAT imports by reporter);
     shares then move with each region's total imports from `trade_year.csv` relative to the world's, deflated (A-TD-5, exponent λ C).
   - *Goods without a FAOSTAT line* (coir products, fish, traditional_mfg, manufactures): the region's real total imports from
     `trade_year.csv` × an income elasticity (lever, C) (A-TD-6).
   - *India:* India's real GDP from the drivers (D18's India without Kerala when that link is live) × an income elasticity by good (C);
     for rubber, India's absorption (A-TD-7: India was short of rubber; KI shows 99.8% of Kerala's sea-borne rubber went to other Indian ports).
   A builder `tools/build_trade_demand.py` writes `data/world/trade_demand.csv` (good, region, year, volume index, source, flag) from the
   tables in hand; a missing cell is a named gap filled by the rule above, never a zero.
3. **Export supply.** Commodities: exportable tonnes = output (plantations tonnes, agriculture's coconut and copra, prod's goods for
   timber and minerals) − home use (C1 demand at home prices + prod's intermediate use) + carry-over. Differentiated: capacity = prod's
   output of the good × its export share at the opening, scaled monthly by econ_m's sector utilisation. **Cashew** (A-TD-8): kernel
   capacity = (Kerala's raw nuts + raw-nut imports) × out-turn (C, NEEDS-DATA); raw-nut imports are capped by world in-shell exports
   (`cashew in shell` in `world_export_year.csv`) × Kerala's access share (solved at the opening), so the African export bans of the 1970s
   (world raw-nut exports 207.8 kt in 1974, 3.9 kt in 1979 [S] P4 T1.3) reach Kollam as a supply shock.
4. **Armington exports** (A-TD-9). For partner r and good g, Kerala's share of D[r, g] is
   `s = α (p̃_K / p_c)^(1−σ_g) / (α (p̃_K / p_c)^(1−σ_g) + 1 − α)`, where p̃_K = Kerala's FOB price in dollars × (1 + export duty) ×
   (1 + freight and port wedge) × (1 + partner tariff, lever, default 0: kernels entered the US, EEC and Japan duty-free [S] P4 T1.3) and
   p_c the competitor price (series in goods.csv; the world price where none). σ_g from the Armington meta-analysis, median 3.8, range
   2.5-5.1 [S] P4 T1.6; lever by good. Demanded exports X_d = Σ_r D × s. Differentiated goods: Kerala's FOB price moves toward the price
   that clears X_d against capacity, at most `price_step` (0.03) a month (A-TD-10); prod sees the demand pull through `prod_export`.
   Commodities: exports = exportable supply at the world price (plus D17's delta when live), split over partners by the logit of the same
   form with Kerala's landed cost by partner (freight, clearing, preferences), so the partner mix moves even when the volume does not.
5. **Imports** (A-TD-11). Home absorption A_g by good: C1 groups (`households.c1` spending, households_v2 live) or the LES categories
   (`consumption:*` posts, as imports.py), prod's intermediate purchases (`prod.goods` demand, annual), investment (the register's
   imported machinery, as imports.py from phase 5), development's coal and cotton. Import share
   `m_g = β (p_L / p_H)^(−σ_m) / (β (p_L / p_H)^(−σ_m) + 1 − β)`, p_L = landed price = world price × rate × (1 + tariff) × (1 + freight) ×
   (1 + licence premium), p_H = the home price; σ_m by good (lever; starts at trade_policy.yaml's elasticities + 1, C). β solved so the
   opening equals imports.py's goods exactly. Partners: the goods' partner shares of `imports_by_good.yaml` spread over the 10 partners by
   the region's export share (C), moved by preferences and clearing.
6. **Licences** (A-TD-12). A quota Q_g (value at world prices a month; `inf` = open). When m_g × A_g > Q_g, the premium π_g solves
   m_g(π_g) A_g = Q_g (bisection); the premium is in p_L, so home goods gain and the CPI sees it (3.4). The rent goes to importing firms
   (no post), or to the treasury in the share `licences.auction_share` (post `tax:licence_fee`). The RBK's `licence_cut` becomes a quota
   = (1 − cut) × the last 12 months' imports of the 5 consumer goods; its "ease" branch (cover over 15 months) raises every quota by
   `licences.ease_step` a quarter, so easing really admits imports (A-TD-13).
7. **Border with India** (`border.py`, A-TD-14, **B-import-rules**). No tariff either way (treaty); a border cost (`border.cost`,
   default world_trade.yaml's 0.02). Re-exports to India of goods imported from abroad = `reexport.k` × max(0, India's wedge − Kerala's
   wedge − border cost) × the good's Indian demand × (1 − enforcement); India's wedge by good and decade is a lever (NEEDS-DATA before
   1990; the 1990-91 top tariff 355% and the later path [P] P4 T1.7 seed the real-mode backtest). `trade.india_import_rules_1957` (canon,
   in force) sets enforcement to 1 for the goods India bars, which reproduces canon's "no re-export boom"; the treaty's revenue clause is a
   lever `reexport.revenue_share` (0 until verified).
8. **Duties and statutory prices** (`policy.py`, A-TD-15, **B-commodity-fund**, **B-devaluation-duties**). By good: an ad valorem or
   specific export duty, a sliding-scale windfall schedule (the commodities kit `kits/commodity`, called per good: the three canon goods
   keep their rule and their engine), and a statutory grower price: when the world price falls below it the Fund pays the gap
   (`fund_release` posts, the commodities engine's kinds), when above, a levy into the Fund. A devaluation (RBK or act) may carry
   `duties.devaluation_capture.<good>` (share of the rupee windfall taken as an export duty from the devaluation month).
9. **Ports** (`ports.py`, A-TD-16). Tonnes by good × port (origin division to port shares, `params/trade/ports.csv`, data: Cochin,
   Alleppey, Quilon, Calicut, Tellicherry, Mangalore, Beypore). Published as `trade.port_traffic` for I1 (D33's ports read their use from
   T1). With `port_cost` live, I1's congestion (use / capacity) adds a freight wedge `ports.wedge_k × max(0, congestion − 0.8)` to the FOB
   and landed prices, and tonnes above capacity carry to next month.
10. **Informal channel** (A-TD-17). K2 posts informal remittances with `channel: informal` (D35 3.2); with `informal` live T1 posts the
    matching gold and goods bought abroad (`import`, good gold, partner gulf, frm households, `channel: informal`) = informal remittances ×
    `informal.gold_share` (C) + the rest as unrecorded consumer imports, so the hawala channel leaves reserves unchanged, as it did.
11. **Balance of payments** (`bop.py`). From the month's posts (as `rbk` reads them): exports, imports (formal, informal), services,
    remittances, interest, aid, loans and repayments by partner block; current account; the change in reserves checked against
    `rbk.sheet` (one test: they agree to the lakh); terms of trade (export over import unit values); cover. Published `trade.bop`.

### 3.3 Clearing arrangements (phase T4; levers at 0)
A rupee-clearing agreement with a partner (`clearing.<partner>.share` of trade settled in the clearing account, `swing_lakh`) posts
`clearing_export` / `clearing_import` (new kinds; leg rule: pay into `rbk reserves` sub `clearing`, which `rbk.sheet`'s cover does not
count). Beyond the swing, the logit tilts the partner's imports up or exports down. This is the instrument behind the real Soviet-bloc
cashew and pepper trade (21-22% of India's exports in 1970-80 [P] P4 T1.2); whether the Kingdom signs one is canon (TD-U7).

### 3.4 What it feeds (each behind `trade.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `exports` | econ_m | `_export_factor` returns T1's factor by commodity (T1's value over the line's structural value, lag 1, the A-LK-0 pattern) and `partners_for` T1's 4-partner aggregate; the export posts stay econ_m's (TD01) |
| `imports` | imports, ledger | T1 posts `import` (10 partners), `tax:tariff`, `tax:export_duty` (fixed duties), `tax:licence_fee`; the imports engine posts nothing from that month (one check); rice stays agriculture's (TD02) |
| `fx_prices` | money (price block) | `now_point` uses `trade.fx` (par × peg) instead of par alone, and landed prices with tariffs and licence premia replace the border prices of the traded sectors' imported share (TD03). This is the change that makes the peg act on prices |
| `econ_supply` | econ_m inputs registry | a supply multiplier on the cashew and coconut_coir sectors when raw nuts or exportable supply bind (`params/econ_monthly.yaml` input `trade_supply`, form identity) (TD04) |
| `prod_export` | prod | `export_growth` by good = T1's demanded export volume index; `p_border` for traded goods from T1's landed and FOB prices (TD05) |
| `c1_prices` | households_v2 | landed prices with tariffs and premia into the import share of each group's price (TD06) |
| `duties` | commodities, ledger | per-good duties, statutory prices, devaluation capture (TD07) |
| `border` | T1 itself, foreign | re-exports and the revenue clause; `foreign`'s India relation reads the re-export volume (TD08) |
| `port_cost` | T1, infra | congestion wedge and carry-over (TD09); `trade.port_traffic` is published always (I1 reads it unswitched as its use) |
| `informal` | ledger | the gold and informal imports (TD10) |
| `revenue` | government budget | July `add_to_revenue` row on "customs, excise and stamps" for the change in the gap between T1's customs (tariffs, export duties, licence fees) and the customs share of the head (the abkari pattern, A-AB-10) (TD11) |
| `rbk_licences` | rbk_policy | the cut and ease act on T1's quotas (3.2 step 6) (TD12) |
| `world` | worldmarkets, worldtrade | Kerala's shipments in tonnes by good (instead of value over a price factor) and its partner mix for the KL row (TD13) |
| `channels` | government `when` | `export_growth_12m`, `terms_of_trade`, `licence_premium_max`, `import_share_consumer`, `reexport_lakh`, `port_congestion_max`, `current_account_pct_gdp` (TD14) |
| `politics` | politics | the licence premium on consumer goods into the `prices` hurt of the poor cells (as food is), and export slumps into `bust_distress` by sector (TD15) |
| `clearing` | ledger, rbk | 3.3 (TD16) |

## 4. Decisions, laws and levers
`params/trade.yaml` (every leaf a lever `trade.<path>` via `tools/gen_levers.py trade`; read through `levers.overlay` each month), data
tables `params/trade/goods.csv`, `partners.csv`, `region_shares_1959.csv`, `ports.csv`, `opening_1959.csv`, and `params/trade/world_shocks.yaml`
(dated real-world shocks used in real mode and as the default world: raw-nut export bans, partner tariff changes). Layout:

```
shadow_from: "1959-01"
links: {exports, imports, fx_prices, econ_supply, prod_export, c1_prices, duties, border, port_cost, informal, revenue, rbk_licences,
        world, channels, politics, clearing: {live_from: 9999}}
armington: {sigma: {<good>: 3.8}, sigma_import: {<good>: ...}, price_step: 0.03, solve_opening: 1}
demand: {income_elasticity: {<good>: {world, india}}, region_lambda: 0.5, backcast: trend_1961_63, deflator: us_cpi}
cashew: {outturn: NEEDS-DATA-C, access_share: solve, home_nut_from: agriculture}
tariff: {<good>: {mfn: solve_opening, <partner>: pref}}         # ad valorem on non-India imports; India 0 by treaty
partner_tariff: {<partner>: {<good>: 0.0}}                      # what Kerala's exports face abroad
quota: {<good>: inf}
licences: {auction_share: 0.0, ease_step: 0.10, consumer_goods: [sugar, other_food, cloth, kerosene_fuel, other_consumer]}
duties: {export: {<good>: 0.0}, specific: {<good>: 0.0}, statutory_price: {<good>: 0}, devaluation_capture: {<good>: 0.0}}
border: {cost: 0.02, india_wedge: {<good>: {1959: C, 1970: C, 1980: C, 1990: 3.55}}, enforcement: {barred: 1.0, other: 0.0},
         reexport: {k: C, revenue_share: 0.0}}
ports: {wedge_k: 0.5, carry: 1}
informal: {gold_share: 0.6}
clearing: {<partner>: {share: 0.0, swing_lakh: 0}}
revenue: {customs_share_of_head: 0.45}
```
The old `params/trade_policy.yaml` (A-TR-5) stays for replays; its keys move under `tariff`, `quota`, `duties.export` with the same
meaning. Acts move all of these by `set_param`: a tariff act, an import-control order (quotas), a devaluation with duties
(`money.devaluation_1966`: `B-devaluation-duties` done at T2), a statutory rubber price (`trade.raw_rubber_statutory_price_revision`:
`B-commodity-fund` done at T2; its `acts.catch_up` lever then carries it out), India's import rules (`B-import-rules` done at T2). New
`policy/readers.yaml` line `overlay.trade`; new catalogue options (not canon): an import-control order, a tariff schedule revision, a
clearing agreement with a partner, an export duty schedule.

**Ledger.** Kinds: `import`, `export`, `tax:tariff`, `tax:export_duty`, `fund`, `fund_release` exist with rules. New: `tax:licence_fee`
(the existing `tax:` prefix rule, pay; one KIND_BLOCK line), `clearing_export` and `clearing_import` (new rules in
`params/ledger_legs.yaml`: pay, row ↔ rbk reserves sub `clearing`; the builder adds the sub option to the pay rule if it lacks one, with a
test that I-2 and I-3 hold). The informal gold is `import` with `frm: hh` (the existing rule; one test that reserves net to zero against
K2's informal remittance).

## 5. Opening (1 January 1959)
- **Exports:** T1's value by commodity and partner equals econ_m's structural 1959-01 lines exactly: α[r, g] solved for differentiated
  goods given the opening demand and prices (A-TD-9); commodity exports equal the plantations' exportable tonnes at the world price.
- **Imports:** β[g] solved so T1's 1959-01 goods equal imports.py's; partner shares spread as 3.2 step 5.
- **Tariffs:** canon gives only the head total (Rs 1,581 lakh for customs, excise and stamps in 1947; its 1958 level in the approved
  budget). The customs share of the head is a calibration lever (C 0.45; A-TX3 gives abkari 0.30; the rest stamps and other excise); the
  average ad valorem tariff on non-India imports is **solved** so T1's 1958 customs equal that share (A-TD-18). The tariff is already in
  the opening prices and in β, so switching `imports` on changes nothing at the opening. Real check, not a target: Travancore's 1948-49
  receipts were Rs 18.87 lakh import duty and Rs 52.42 lakh export duty [S] RT 3, under Indian customs union terms the Kingdom never had.
- **Licences:** every quota open (canon cover 7-8 months, no cut in force).
- **Ports:** tonnes from the opening goods; Cochin's share solved so Cochin carries about 2.0 Mt a year at 1959-60 (it crossed 2 million
  t that year [S] cochin_port_traffic.csv), the rest to minor ports.

## 6. Calibration and backtest
- **1955-56 structure (in sample, already used by A-TR-3):** foreign exports Rs 53-56 crore, coastal exports by sea Rs 26.7 crore, imports
  by sea Rs 59.4 crore [S] KI; rubber, coconut oil, copra and arecanut to India only, cashew and tea abroad. T1's opening partner mix must
  reproduce the coastal/foreign split by good within the table's rounding (test).
- **Real-mode replay (non-canon), 1960-2000.** India's exports of the goods Kerala dominated, as proxies (Kerala's shares NEEDS-DATA):
  cashew kernels 43.6, 60.6, 32.3, 55.5, 83.8 kt (1960-61 to 2000-01) and 56.1 → 23.8 → 36.5 kt (1973, 1978, 1980) [P][S] P4 T1.1, T1.3,
  with the raw-nut series as the only shock: **does the supply rule reproduce the 1977-80 trough?** Destination: USA and USSR 70-80% of
  kernel imports 1973-80 [S]. Pepper: India's world share about one half (1962) to a quarter (1997) with Indian costs 39% above the
  world's [S] P4 T1.4: does the Armington share with that cost gap give the decline, for σ in 2.5-5.1? Coir 52,211 t (1970-71) to
  27,926 t (1990-91) [S]. Fish 19.9 → 502.6 kt. Report log errors by good and decade; σ and the income elasticities are the only fitted
  parameters, fitted on 1960-80 and checked on 1980-2000. The Spices value for 1980-81 (Rs 11 crore) is a printing error (P4 caution 5)
  and is not used.
- **Elasticities:** σ median 3.8 (2.5-5.1) [S]; world η and ε stay D17's (WE table), not refitted here.
- **Tariff path (real mode):** India's top tariff 355% (1990-91) to 40% (1997-98) [P] P4 T1.7 into the border wedge; the re-export
  rule must give no re-export in canon mode with `india_import_rules_1957` in force (test).
- **Ports:** Cochin 2.0 Mt (1959-60) and 13.1 Mt (2000-01) [P] in real mode.
- **The peg (diagnostic, not a fit):** the pilot 1959-78 rerun with `fx_prices`, `imports` and `exports` live: report cover, the CPI gap
  against India, the licence premia and real income, against the links-off run. Nothing is tuned toward a cover level.
- **All-links check:** each link alone from 1959-01 against trade off, 1959-66, as D23/D24/D26.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| T0 | `params/trade.yaml`, the tables, levers, readers line, engines.yaml row (`trade`, phase social), world_modes rows (off to 1958, shadow 1959-); `tools/build_trade_demand.py`; the opening solve; `trade.fx`, `trade.bop`, `trade.port_traffic` published; interaction rows TD01-TD16 | replay of 1958 exact; opening exports and imports equal econ_m's and imports.py's to 1e-6; BoP reserve change equals rbk.sheet's |
| T1a | exports: partner demand, Armington, commodities, cashew raw nuts; links `exports`, `econ_supply`, `prod_export`, `world`, `channels` | a 10% rise in Kerala's FOB price cuts a differentiated line by about σ−1 times its share effect; the 1974-79 raw-nut path lowers kernel exports; links off ⇒ econ_m unchanged |
| T1b | imports: substitution, tariffs, quotas, licence premium, auction; links `imports`, `fx_prices`, `c1_prices`, `rbk_licences`, `politics` | a binding quota yields a positive premium and lower imports; a 10% devaluation raises the CPI through the import share; imports engine silent when live; ledger balances |
| T2 | border and re-exports (`B-import-rules` done), duties, statutory prices, devaluation capture (`B-commodity-fund`, `B-devaluation-duties` done); links `border`, `duties`, `revenue` | canon mode: no re-exports; the rubber statutory price pays from the Fund when the world price is below it; revenue row zero at the opening |
| T3 | ports with I1, informal channel; links `port_cost`, `informal` | the informal channel leaves reserves unchanged; tonnes above capacity carry over |
| T4 | clearing (3.3); the real-mode backtest (6); all-links check 1959-66; the pilot 1959-78 rerun on the reserve pile-up; report with proposed live dates | |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| TD-U1 | Partners | (a) 10 regions, aggregated to the 4 for econ_m and the RBK; (b) keep 4 | **(a)**: the UK's fall and the Soviet bloc's rise (P4 T1.2) are the main destination stories |
| TD-U2 | Goods | (a) commodities price-takers (D17 delta for large ones), the rest Armington; (b) Armington for all | **(a)**: pepper and tea are one world market each (WE: prices move together) |
| TD-U3 | One exchange rate | (a) money's price block reads par × the RBK peg (`fx_prices`); (b) leave the CPI on the par alone | **(a)**: today an RBK devaluation moves exports and import volumes but no price, an inconsistency, not a policy |
| TD-U4 | Licences | (a) quotas with a scarcity premium in prices, rent to importers unless auctioned; the RBK's ease branch raises quotas; (b) truncation as now | **(a)**: the user's "licences act through prices" |
| TD-U5 | The canon customs head | (a) a logged customs share of the head (C 0.45), the tariff solved to it; (b) wait for research | **(a)**, as D21's split of the administration head: a calibration inside canon's total, not new canon |
| TD-U6 | The India border | (a) free trade per treaty, re-exports by the wedge, India's 1957 rules enforced (canon); India's wedge a lever, NEEDS-DATA; (b) no re-export block | **(a)** |
| TD-U7 | Clearing agreements (rupee trade with the Soviet bloc) | (a) built as levers at 0; signing one is a canon decision; (b) assume one from the 1960s | **(a)** |
| TD-U8 | Informal remittances | (a) matched by gold and unrecorded imports (reserve-neutral); (b) through the RBK | **(a)** |
| TD-U9 | Partner demand data | (a) the rule in 3.2 now, and a researcher task for FAOSTAT imports by reporter and Comtrade by good; (b) wait | **(a)**, every proxy flagged in `trade_demand.csv` |
| TD-U10 | The reserve pile-up | (a) T1 leaves the RBK rule (no revaluation, undervalued peg) as canon and reports its price costs; a proposal after T4 if the user wants to revisit; (b) add a revaluation branch | **(a)**: the policy is the user's |
| TD-U11 | Live dates | proposed after T4 | **yes** |

## 9. As built
First cut, 2026-11-19 (builder Claude, every recommended decision taken). Engine `world/engines/trade.py` (phase social, after econ_m,
imports, rbk_policy, abroad; off to 1958, shadow from 1959-01), parameters `params/trade.yaml` (levers `trade.*`), tests
`tests/test_trade.py`. Built: the fx block (the RBK peg as the rupee-dollar index), export demand by econ_m line from FAOSTAT world export
volumes (1959-60 held at 1961), the Armington share for the differentiated lines (sigma 3.8), import quotas with the licence premium solved
by bisection (every quota 0 = open, so nothing binds until a session sets one), the balance of payments with K2's remittances. Link
`channels` only. **Not built yet:** the partner split and `trade_demand.csv`, the cashew raw-nut rule, links `exports`, `imports`,
`econ_supply`, `prod_export`, `c1_prices`, `duties`, `port_cost`, `informal`, `revenue`, `rbk_licences`, `world`, `politics`,
`clearing`; the T4 backtests.

**2026-11-19, after the handover (user: fix the devaluation bug and the 1959 halt first):**
- **`fx_prices` built (A-TD-3b).** Money's price block multiplies India's WPI in Kerala rupees and the rupee price of the dollar by the
  RBK's effective peg while the link is live, so a devaluation now reaches home prices. Money reads `~rbk_policy.policy` itself (it runs
  before trade). The link stays 9999 until the user dates it.
- **`border` first cut built; build `B-import-rules` done (A-TD-14).** `trade.reexports` gives re-exports to India by good;
  `trade.india_import_rules_1957` now carries `set_param trade.border.rules_in_force = 1`, so barred goods are not re-exported from its
  commencement. India's wedge is 0 by default (NEEDS-DATA), so the series is 0; the foreign engine's reader is not built. The 1959 run
  from the approved 1958 World no longer halts in June (`tests/test_d22_g0.py`).
- Tests `tests/test_trade_fx_border.py`. Assumptions
A-TD-* in `sim/ENGINES.md`.
