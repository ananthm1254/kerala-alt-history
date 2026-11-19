# D35. International migration engine (D27 packet K2; with D25-U4, the retirement of the legacy `population` engine)

*Status: **proposed 2026-11-19**, phase 3 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase3-infra-distribution-migration.md` (P3) and the
files it cites, with their tags; NEEDS-DATA marks an explicit calibration parameter, never a fact. Assumption ids are **A-K2-n**.*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `econ/migration.py` (legacy, `params/econ_firms_migration.yaml`) | stocks for Ceylon and Malaya-Burma (90,000 and 100,000 in 1948), remittance per emigrant (Rs 320 and 380 a year), access steps (Ceylon 0.3 from 1949, Malaya 0.3 from 1957); `gulf_flow` returns zeros; population is never reduced | no Gulf, no India, no returns, no people |
| `econ/pipeline.py` | at the December close, `ov["remit_gdp"] = mig.remittances / Y` | a ratio, not a flow |
| `econ/monthly.py` | posts `transfer:remittance` row → households = remit_gdp × nominal Y / 12 | |
| `households` | spreads `transfer:remittance*` posts over cells by fixed weights (`remit_class`, `remit_community`, `remit_division`, A-HH-6); C1 saves `remit_save` 0.1 of it | the weights never move |
| `demography` | N[80 taluk slots, 3 settlements, 101 ages, 2 sexes, 5 communities], 4 divisions; native from 1957 (A-DM2-12); **no emigration** (A-DM-G1: the user said "leave as is"; revisit at the 1961 census) | |
| `population` (legacy) | writes `population.total`, `population.groups`, `population.vitals`; total and vitals come from demography since 1957 | still read: society (groups), politics (vitals), agriculture (total) |
| `worldresponse` | expects `emigrant_flow_by_destination` from worlddelta's people channel | nobody publishes it |
| `data/world` | `country_year` (WDI, PWT, WPP rows for the GCC states; the container may lack WPP), `price_month` (Brent and Dubai crude from 1960), `people_flows` (UN DESA, from 1990); `event.csv` has no Kuwait invasion | |
| `params/foreign.yaml` | countries | no Gulf states, no Malaya |
| catalogue `B-border-permit` | open build: India work permits and the semi-open border as numbers | waiting on this packet |

**Pilot 1959-1978 (fault 6).** The remittance share of GDP drifts to 1%: the legacy stocks in Ceylon and Malaya shrink under their access
steps and no Gulf flow exists. Real Kerala's remittances were 10.5% of NSDP in 1980 and 16.5% in 1990 [W, P3]. Fault 7 (deposits outgrow
loans) is noted in 3.4, not fixed here.

**Canon in force at 1 January 1959:** the semi-open India border (a non-passport travel permit allows visits but no work; work needs a
passport and an Indian work permit; workers in place on 15 August 1947 grandfathered; reciprocity for Indians in Kerala); citizenship
by registration after seven years' residence; talks with Ceylon on Kerala nationals after its 1949 citizenship act; the Kerala Raksha
Samithi (storyline `sl-malayali-nativism`). Arc D's open decision points: **7** (Gulf diplomacy and passports, 1973-75), **12** (Ceylon's
estate-Tamil repatriates), **13** (temporary work permits for Indian workers). This note decides none of them; it builds the levers they
will move.

## 2. Scope
In: the stock of Kerala nationals abroad by destination, origin, community, sex, age and skill; departures, returns, deaths abroad and
forced returns; remittances (formal and informal) and return capital; the households that have emigrants; immigration into Kerala
(Indian work permits, Ceylon repatriates, others) as quotas; the links to demography (people leave and return), households, the land
market, politics and the world model. With D25-U4: `population` retired behind a dated switch, its last unique output moved to an adapter.

Out: rural-urban migration inside Kerala (the `migration` engine stays); the banking system's use of NRI deposits (K3); gold and hawala
settlement in the external accounts (T1); diaspora politics abroad.

## 3. The engine (`abroad`)
Key `abroad` (the existing `migration` key is internal; D1-schema keys `abroad.N`), module `kerala_sim/world/engines/abroad.py`, model
`kerala_sim/abroad/` (`flows.py`, `gulf.py`, `remit.py`), pure functions reusable offline by the backtest. Phase `physical`,
`after = ("demography",)`, monthly flows, a January recomputation of the destination demand. Mode off 1947-1958, shadow from 1959-01.

### 3.1 State
`abroad.N[dest 8 × origin division 4 × community 5 × sex 2 × age band 6 × skill 3]`:
- destinations `india, ceylon, malaya_singapore, burma, gulf, uk, north_america, other`;
- divisions as demography's 4 (travancore, cochin, malabar, canara; the islands' few emigrants count with malabar, A-K2-1);
- communities as demography's 5; age bands 15-24, 25-29, 30-34, 35-44, 45-59, 60+; skill `low` (below middle school), `mid`, `high`
  (graduate and professional).
Also: the years-abroad distribution (a cohort vector by destination, for returns), households with at least one emigrant by households
cell, the cumulative return capital, the NRI deposit indicator (3.4), and the immigrant stocks in Kerala by origin (india, ceylon, other)
and permit status.

### 3.2 Each month
1. **Demand by destination** (recomputed each January, held for the year).
   - *Old destinations* (ceylon, malaya_singapore, burma): a falling demand set by their access steps (the legacy levers, kept),
     replacement only, A-K2-2.
   - *India*: demand = Kerala's share of India's urban labour demand growth (WDI urban employment proxies; NEEDS-DATA) × **the permit
     restrictiveness** `access.india` (KR-U3), a canon-facing lever. Grandfathered workers of 1947 stay and age out.
   - *Gulf*: foreign-labour demand of the six GCC states = their net immigration from WPP (or, where WPP is missing in the container,
     non-oil GDP from WDI/PWT × a labour intensity) driven by the oil price with a lag of 1-2 years (A-K2-3). A data builder
     `tools/build_gulf_demand.py` writes `data/world/gulf_labour_demand.csv` (year, country, foreign-worker net demand, source flag).
     Kerala's share of the South Asian supply is a logit of the relative wage (Gulf wage over the Kerala wage of the skill, both in
     rupees at the Reserve Bank of Kerala's rate), the network (Kerala's stock in the Gulf over all South Asian stock there), access
     (passports and the Gulf states' visa regime toward Kerala, `access.gulf`, KR-U4) and air seats (from I1's `air` link, else 1), A-K2-4.
   - *UK, North America, other*: small constant-share flows of `high` skill, scaled by the destinations' immigration regimes as dated
     levers (UK 1962 and 1968 acts, US 1965 act as real-world shocks in `params/abroad_shocks.yaml`, [VERIFY] dates at build), A-K2-5.
2. **Departures** = demand allotted to origin cells by propensity weights (division × community × sex × age × skill, a prior from the
   NFHS 1992-93 profile: Muslims over two-fifths of emigrants, Christians a fifth, Hindus about a third; 7% female; 55% below middle
   school; Malappuram 22% of emigrants in 1998 [P3]), × the cell's population in demography's N (A-K2-6). The cell must have people: the
   departure is capped at a share of its working-age population (A-K2-7).
3. **Returns** = a hazard by years abroad; mean stay 6.2 years in the Gulf (the NFHS mean duration, read as a stay; A-K2-8, C; it is a
   duration of those present, so the stay is a calibration parameter fitted in the backtest), longer for UK and North America; plus forced
   returns from `params/abroad_shocks.yaml` (e.g. Kuwait August 1990: about 176,000 Indians evacuated, about half from Kerala [W, P3];
   the shock's date and share are a logged exogenous event, since `event.csv` lacks it, A-K2-9). Deaths abroad at demography's rates.
4. **Remittances** = Σ stock × wage of the destination and skill × the remit share (C) × the exchange rate; `formal_share` reaches Kerala
   banks, the rest comes informally (hawala, gold) and is counted in households' income but not in the formal external account until T1
   (KR-U5). Return capital = returners × saved months × wage share, paid once on return.
5. **Households.** Households with an emigrant, by cell, from the stock by cell; their remittances are spread by that, not by fixed weights.
6. **Immigration.** Indian temporary workers admitted = `immigration.india_permits_per_year` / 12 (default 0, decision point 13); Ceylon
   repatriates = `immigration.ceylon_repatriates_per_year` / 12 (default 0, decision point 12); after seven years an immigrant may
   register as a citizen (canon) at `registration_rate` (C). Immigrants enter demography through the same link as returners.

### 3.3 What it feeds (each behind `abroad.links.<name>.live_from`, 9999 until the user sets a year)
The switches cover D25's K2 row (MG01-MG03, E04, N03 and the worldresponse channel); the builder records the row-to-switch mapping in
the interaction matrix.

| Switch | Into | What |
|---|---|---|
| `remittance` | econ (`monthly.py`, `pipeline.py`) | the monthly `transfer:remittance` post = K2's remittances in nominal rupees (instead of remit_gdp × Y / 12); `ov["remit_gdp"]` becomes K2's annual sum over Y for anything that still reads the ratio |
| `hh_cells` | households, households_v2 | remittances spread by K2's households-with-emigrants by cell (replaces A-HH-6's fixed weights) |
| `return_capital` | econ ledger | `transfer:return_capital` row → households on return |
| `land_saving` | land (D26, K1) and D22 | the share of remittance saving that goes to land and houses (C) into the land market's saving term (K1's `k_saving` names K2 as its source) |
| `demography` | demography | departures leave N (taluk slot by the origin division's slots pro rata, settlement, age, sex, community); returners and immigrants enter it; this ends A-DM-G1 ("no emigration") |
| `population_adapter` | society, politics, agriculture | `population.groups` from demography's N (the adapter in demography, written to the same key); `population` engine off from the same date (KR-U6) |
| `labour` | econ_m / labour market | the labour force by skill net of the stock abroad (if the demography link is off, as a separate subtraction; never both) |
| `politics` | government, politics | channels: `emigrants_k`, `gulf_share`, `returnee_k`, `households_with_emigrant_pct`, `immigrants_india_k` (the last into the Kerala Raksha Samithi storyline's salience) |
| `worldresponse` | worldresponse | `emigrant_flow_by_destination` in the shape worldresponse expects |

### 3.4 NRI deposits and the banks (fault 7)
K2 publishes `abroad.nri_deposits` = the accumulated formal remittances that households keep as foreign-currency and non-resident deposits
(the deposited share, C; real NRI deposits were Rs 225 crore of 1,080 in 1980 and 2,100 of 6,480 in 1990 [P3]) as an **indicator only**.
The pilot already shows deposits outgrowing loans (credit-deposit ratio 18%, then 7%) and bank capital negative from 1970/75. NRI money
will make that worse if it enters the banks with no lending channel: real Kerala's credit-deposit ratio fell from 65.2% (1970) to 43.8%
(2000) [P3] partly for that reason. The fix belongs to K3 (banking): KR-U10 recommends no K2 post into bank balance sheets until K3 gives
banks an outlet (lending, inter-state placement, a central-bank sterilisation rule).

### 3.5 Ledger
| Kind | From → to | Rule in `params/ledger_legs.yaml` | KIND_BLOCK |
|---|---|---|---|
| `transfer:remittance` | row → households | existing (`transfer:`, pay, cash) | existing |
| `transfer:return_capital` | row → households | existing prefix | one line (income) |
| `services:migration` | households → row | existing (`services:`, pay): the foreign part of recruitment fees and air fares (share C) | one line |
| `transfer:remittance_out` | households → row | existing prefix: Indian permit workers' remittances home (0 while quotas are 0) | one line |
The informal share is a separate `transfer:remittance` post with `channel: informal` in its meta, so T1 can later route it.

## 4. Decisions, laws and levers
`params/abroad.yaml` (every leaf a lever `abroad.<path>` via `tools/gen_levers.py abroad`, read through `levers.overlay` each month),
`params/abroad_shocks.yaml` (dated shocks, data), `params/abroad/propensity_prior.csv` and `opening_1959.csv`. Layout:

```
shadow_from: "1959-01"
links: {remittance, hh_cells, return_capital, land_saving, demography, population_adapter, labour, politics, worldresponse:
        {live_from: 9999}}
access: {india: 0.5, ceylon: 0.3, malaya_singapore: 0.3, burma: 0.0, gulf: 1.0, uk, north_america, other}
gulf: {demand_source: wpp, oil_lag_years: 1, share_logit: {wage, network, access, air}, scale: NEEDS-DATA-solve}
returns: {stay_years: {gulf: 6.2, india, uk, north_america, old}, forced: from_shocks}
remit: {share: {gulf, india, west, old}, formal_share, deposit_share, land_share, wage_ref: {<dest>: {low, mid, high}}}
caps: {max_departure_share_month}
immigration: {india_permits_per_year: 0, ceylon_repatriates_per_year: 0, registration_rate, permit_years: 2}
passport: {issue_capacity_per_month, cost_rs}
```

Laws and acts move these by `set_param`: a passport act (decision point 7) moves `access.gulf` and `passport.*`; a Gulf labour agreement
moves `access.gulf`; an India work-permit treaty moves `access.india` and `immigration.india_permits_per_year` (decision point 13 and the
reciprocity clause); a Ceylon agreement moves `immigration.ceylon_repatriates_per_year` (decision point 12). The catalogue build
**`B-border-permit` is done** when phase K2-3 passes (its effects become `set_param` rows on `access.india` and the immigration quotas).
New `policy/readers.yaml` lines: `overlay.abroad`. New countries in `params/foreign.yaml`: the six GCC states and Malaysia/Singapore, for
diplomacy only (no trade until T1).

## 5. Opening (1 January 1959)
- **Old destinations:** the legacy engine's end-1958 stocks for Ceylon and Malaya-Burma (read from the approved World), so the
  remittance flow on the first day equals the legacy one (A-K2-10: continuity). Real checks: Malayalees in Malaya 72,971 in 1957 (44,889
  in 1947) [P3].
- **India:** the grandfathered stock of 1947 workers: NEEDS-DATA (the 1951 Indian census's Travancore-Cochin- and Malabar-born in other
  states), a calibration parameter flagged for the researcher.
- **Gulf, UK, North America:** small NEEDS-DATA stocks (a few thousand, flagged), not fitted.
- **Composition:** each stock spread over cells by the prior (3.2 step 2).
- **Remittances:** remit shares solved so the opening monthly remittance equals the legacy `remit_gdp × Y / 12` of 1958-12 (A-K2-11).

## 6. Calibration and backtest
**Which 1980 figure (asked in the brief).** The stock of about 300,000 Keralites in the Gulf in 1980-81 that
`research/real-gulf-migration-1970-2025.md` gives has no traceable source. The sourced figures are 79,000 (Kannan and Hari, Gulf, 1980), about
100,000 (Zachariah and Rajan, 1981) and 186,000 (Kerala DES, 1980) [P3]. **Recommendation: calibrate to the band 79,000-186,000 for 1980,
with the hard anchors 5.3 lakh in 1990 (Zachariah-Rajan; Kannan-Hari all destinations 5.30, Gulf 5.09) and the KMS series from 1998**,
and correct the research file (KR-U2). The band is wide; the 1990 and KMS anchors carry the fit.

**Standalone kit backtest 1972-2010 (real mode, before any World run).** Inputs: the real GCC demand series, India's passport regime
(`access.gulf` 1.0), the real oil price, real Kerala wages (NEEDS-DATA beyond the econ base), Kuwait 1990. Targets and holdout:
- fitted on 1972-1990: India's labour outflow 1976-97 [S] (4,200 in 1976 to 236,200 in 1980, peak 276,000 in 1981, a trough of 113,649 in
  1986, 416,784 in 1992) for the timing and Kerala's share; the 1980 band; Kannan-Hari Gulf stock 2.42 lakh (1985), 5.09 (1990);
- checked out of sample 1991-2010: Kannan-Hari 9.63 (1995), 14.11 (2000), 17.52 (2005), 19.73 (2009); KMS emigrants 1.36 M (1998), 1.84 M
  (2003), 2.19 M (2008); UN DESA Indian-born in the GCC 1.96 M (1990), 2.74 M (2000) for Kerala's share; NFHS 1992-93 destinations (Saudi
  37.8%, UAE 25.9%, Oman 11.8%, other Gulf 13.0%) and 21% of households with an emigrant;
- remittances: KMS Rs 13,652 crore (1998), 18,465 (2003), 43,288 (2008), i.e. about Rs 1 lakh an emigrant in 1998; and the NSDP shares
  10.5% (1980), 14.2% (1985), 16.5% (1990), 21.4% (1998) [W]. Nangia's Rs 25,000 an emigrant (1998) conflicts with the KMS total; **calibrate
  to the KMS total** and log the conflict (A-K2-12).
Fitted parameters: Gulf `scale`, the logit weights, `stay_years`, remit shares. Report log errors by year, in and out of sample.

**Demography.** With the link on, 1959-1971 net migration against Zachariah's -0.20% a year (1951-61) and -0.16% (1961-71) [S, A-DM-G1],
reported, not fitted (the alternate border differs).

**All-links check:** each link alone 1959-66 against K2 off, as D23/D24/D26; and the 1959-78 pilot rerun with K2, I1 and D1 live against
fault 6.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| K2-0 | `params/abroad.yaml`, shocks, tables, levers, readers line, engines.yaml row, world_modes rows; opening from the legacy stocks; the legacy engine kept running for comparison | replay of 1958 exact; opening remittance equals legacy |
| K2-1 | stocks, departures and returns for the old destinations, India, UK, North America; remittances; links `remittance`, `hh_cells`, `return_capital`, `worldresponse`; ledger lines | with `remittance` on, households' income in 1959 equals today's ±0; the ledger balances |
| K2-2 | `tools/build_gulf_demand.py`; the Gulf share model; Kuwait shock; the standalone backtest 1972-2010 written to `sim/backtests/k2-gulf-1972-2010/` | fit in sample, report out of sample |
| K2-3 | `demography` and `population_adapter` links (population retired behind the switch), `labour`, `land_saving`, `politics`, immigration quotas; `B-border-permit` done | with both links on, Σ N + abroad stock is conserved month by month; society's groups equal population's at the switch date ±0.5%; labour is never subtracted twice |
| K2-4 | all-links check; pilot rerun 1959-78 with I1, D1, K2; report with proposed live dates | |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| KR-U1 | Scope | (a) 8 destinations, the full cell grid, immigration as quotas; (b) Gulf only | **(a)** |
| KR-U2 | The 1980 Gulf stock | (a) the band 79,000-186,000 with anchors 1990 and KMS; (b) the unsourced ~300,000 | **(a)**, and correct `research/real-gulf-migration-1970-2025.md` (a research fix, not canon) |
| KR-U3 | How open India is to Kerala workers (**canon-facing**) | `access.india` (a) 0.5 of the real flows (work permits needed, the 1947 stock grandfathered); (b) 1.0; (c) 0.2 | **(a)** as the default, flagged: the user owns the border's strictness |
| KR-U4 | Gulf access before decision point 7 | (a) 1.0, the real Indian level, until an act moves it; (b) 0 until Kerala's passports are recognised | **(a)**, flagged: decision point 7 can lower it |
| KR-U5 | Informal remittances and gold | (a) counted in household income, reported, settled in T1; (b) ignored | **(a)** |
| KR-U6 | Retiring `population` (D25-U4) | (a) behind the `population_adapter` switch, the same date as `demography`; (b) keep it | **(a)** |
| KR-U7 | Emigration in demography (ends A-DM-G1) | (a) propose live from 1961-01, the census the user named; (b) later | **(a)**, a proposal: population growth will fall |
| KR-U8 | Immigration (decision points 12, 13) | (a) quotas 0 until the user decides; (b) a default inflow | **(a)** |
| KR-U9 | Composition weights | (a) the NFHS 1992-93 profile as the prior, fitted in the backtest; (b) uniform | **(a)** |
| KR-U10 | NRI deposits | (a) an indicator now, into banks with K3; (b) into deposits now | **(a)**: (b) deepens the pilot's bank-capital fault |
| KR-U11 | Remittance per emigrant | (a) the KMS total (about Rs 1 lakh in 1998); (b) Nangia's Rs 25,000 | **(a)** |
| KR-U12 | Live dates | proposed after K2-4 | **yes** |

## 9. As built

Built 2026-11-19 (D27 phase 3) as a **first cut**, taking KR-U1 (destinations; the cell grid deferred), U2 (a), U3 (a, `access.india` 0.5),
U4 (a, `access.gulf` 1.0), U5 (a, the informal share counted), U8 (a, quotas 0, not yet built), U10 (a, NRI deposits an indicator), U11 (a);
U6 and U7 (retiring `population`, emigration in demography) wait for the K2-3 step; live dates (U12) stay proposals. Engine
`kerala_sim/world/engines/abroad.py`, kit `kits/abroad.py`, parameters `params/abroad.yaml` (levers `abroad.*`, 54), shocks
`params/abroad_shocks.yaml`, backtest `tools/k2_gulf_backtest.py` (output `backtests/k2-gulf-1972-2010/run.json`), channels `abroad.month`,
`abroad.year`. Off to 1958, shadow from 1959-01. Tests `tests/test_abroad.py`. Assumptions A-K2-2..12 in ENGINES.md.
`research/real-gulf-migration-1970-2025.md` carries the KR-U2 correction note.

**Gulf model as built (A-K2-3, A-K2-4).** The GCC's employment (PWT `emp` for the six states, 1970-2019, scaled back to 1959 by their
population) x a foreign share 0.75 = foreign jobs; openings = their growth + replacement (stay 6 years); Kerala's share = k0 x access x
(1 + network x Kerala's stock / foreign jobs). Fitted on 1980, 1985, 1990 (survey stocks read as at the start of the year): k0 0.01,
network 80, stay 10 years, both at the grid's edge. **Backtest (real mode, Kuwait 1990 as a forced return of 88,000):** log errors in
sample 1980 +0.14 (against the band's middle, 130,000), 1985 +0.10, 1990 -0.21; out of sample 1995 -0.67, 2000 -0.74, 2005 -0.58,
2009 -0.30. **The model misses the 1990s boom**: Kerala's stock doubled in 1990-95 while GCC employment grew 13%; the cause is a
change of composition (South Asians replacing Arab and other workers after 1990), which GCC employment cannot show. A composition term
(the South Asian share of foreign workers, from UN DESA stocks) is the next step; it is not tuned in now.

**Not built** (later steps): the cell grid (community, sex, age band, skill), the links `hh_cells`, `return_capital`, `land_saving`,
`demography`, `population_adapter` (D25-U4; `population` still runs), `labour`, `worldresponse`; immigration quotas and registration;
passports; the air-seat factor (I1 publishes seats, K2 does not read them yet); the ledger lines. Links built: `remittance` (econ_m's
`transfer:remittance` post) and `politics` (channels). `B-border-permit` is not yet done.

**Opening and shadow report, 1959-60 (non-canon):** the legacy end-1958 stocks (Ceylon 110,000, Malaya-Singapore 196,000) plus India
60,000 and small Western and Gulf stocks (NEEDS-DATA); the non-Gulf remittance per emigrant is scaled so the opening equals the legacy
flow: Rs 96 lakh a month against the legacy post of Rs 102 lakh for 1959 (the legacy figure grows with income during 1959). Emigrants
376,000 falling to 367,000 by end-1960 as the old destinations shrink; Gulf 2,000 to 4,900; households with an emigrant 7.9% to 7.4%.
