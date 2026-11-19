# D42: Cross-engine links and one-owner audit (2026-11-20)

The audit changes no code, parameters or tests. Every fix proposed here is dated from 1959 or later, so the 1947-1958 replay stays
exactly as it is. The 1959 run is not approved, so 1959 is a safe date to start from.

## 1. Method
- **Engines and what they read.** I started from `collab/scratch/engine_inventory.json`, which lists each of the 72 engines' declared
  `reads` and `writes` and 81 `unread` channels. I then checked the code by grep and short reads.
- **What the inventory misses.** It does not see three kinds of read, and I counted them separately:
  - reads added at run time, such as `econ_m`'s `self.reads + ("agriculture.value_base",)`;
  - helper reads through `getattr(world, "lag")`;
  - reach-arounds through `world.state.get(...)` or `world.by_key[...]`.

  A grep for `world.state.get`, `world.state[` and `getattr(world, "lag")` finds about 55 matches in 20 files. That count includes the
  lag helpers, which the dead-link check below finds clean, and it does not catch every `by_key` read. The true `world.state` and
  `by_key` reach-arounds are a subset of those matches, mostly in `finance` (21) and `actors`.
- **Dead-link check.** I ran a script that lists every literal `"~x.y"` path in `world/engines/*.py` and `world/*.py`, and every
  `lag.get("x.y")`, and compares them with the union of the declared `~` reads. **Result: clean.** All four hits were false positives
  from multi-line `reads` tuples. So the failure mode where an undeclared lag path makes a link silently dead does not occur anywhere
  else today, at least among literal paths.
- **Sizes.** Sizes come from saved Worlds, read without re-running anything:
  - `sim/runs/world-1958-01_1958-12-steer-s1958/world/world.json` (December 1958);
  - `sim/runs/world-1959-01_1959-12-steer-s1959` (the 1959-01 indicators).
- **What counts as a link.** Links already designed (`live_from: 9999` switches, handover section 3, D27 section 8) are cited, not
  re-proposed. A new link is listed only if the code has no causal path for a mechanism that is material.
- **Ownership.** `econ.year` is a mixed record:
  - its GDP and sector output tie to the posted months (`accounts.year` output 62,932 lakh against `gdp_crore` 629.32 in 1958, a
    pass);
  - its unemployment, poverty, reserves and CPI are econ's own model, and they differ from the owners' figures (section 4).

  So the offenders are the consumers of those fields, not econ.

## 2. Part A: missing causal links (new only; designed links are cross-referenced in rows X1-X6)

| id | from → to (code place) | mechanism | lag | rec. | prio | effort | test |
|---|---|---|---|---|---|---|---|
| L01 | `trade.fx` (peg) → `abroad` remittance per emigrant (abroad.py:137, which today scales by `econ.year` cpi) | Remittances are foreign earnings converted at the rupee rate. A devaluation raises their rupee value. Kerala's own CPI does not drive them. Today a Kerala inflation raises remittances and a devaluation does nothing. | `~trade.fx`, lagged one month. trade.py:125 already reads `abroad.month` in the same month, so a same-month read here would close a cycle. | build, together with `abroad.links.remittance` | 2 | S | one-link pilot with a devaluation steer: rupee remittance × (new peg / old peg); no effect while the link is at 9999 |
| L02 | host-earnings index → `abroad` (same line) | Gulf, Ceylon and Malaya wage growth. **Uncertain:** I did not confirm that `drivers.month` carries such a series. | `~drivers.month` | later (needs a series) | 3 | M | backtest the remittance level 1972-2000 against RBI and CDS figures |
| L03 | `plantations.labour_demand` → `labour` farm-tightness (labour.py:289-297 uses rice person-days only) | Estate plucking and tapping demand tightens field-labour wages in the High Range and Wayanad taluks. The channel is published and read by nobody. | `~` monthly, rolling mean as for rice | later | 3 | S | the hill taluks' agri wage index rises in a rubber boom; the state index changes by less than 1% in 1959 |
| L04 | `households.month` poverty by division → `education` stage odds (`pmult`, education.py:133) | Poor households take children out of school, in addition to the places limit (A-ED-11) that already binds supply. Needs an elasticity. | `~` June only | later (education is shadow) | 3 | S | enrolment odds × (pov/pov0)^-e; no effect when e = 0 |
| L05 | `investment.year` (realised by sector) → `prod` `inv_growth` (prod.py:40-45, which uses `econ.year investment_share`) | Production's capacity growth should follow the investment the World made. **Uncertain:** `econ.year investment_share` may already be built from `investment.trailing` (econ.py:692). Check before building. | `~` annual | later | 3 | S | compare `econ.year investment_share × GDP` with `investment.year` total for 1958; build only if they differ by more than 5% |
| L06 | `worldresponse.year` `kerala_workers_kept_home` and `remittance_change_by_origin` → `abroad`'s India-destination stock | India's (the twin's) restrictions on Kerala labour. **Uncertain:** `abroad` may not split India out as a destination. It can loop through worlddelta → worldresponse → abroad → econ → worlddelta, so the read must be lagged a year. | `~` annual | later | 4 | M | run with the worldresponse multiplier at 0 vs 1 |
| L07 | `migration.month` urban share → `money` urban and rural CPI, and politics' urban shares (U08, U09) | Already marked NEEDS-DATA in migration.py:6. | `~` monthly | later | 4 | M | n/a |
| X1 | `trade.links.fx_prices` (designed) | Money's CPI ignores the peg. This is a real bug (handover 3.2). | | build | 1 | M | devaluation pilot |
| X2 | `abroad.links.remittance` (designed) | Replaces `remit_gdp × planned Yn` (see O05). | | build | 2 | S | pilot from 1960 |
| X3 | `abroad` → `demography` emigration outflow (designed, ends A-DM-G1, handover 3.5) | Demography has inflows only (`~flows.year`), so emigrants are never removed. | | build after X2 | 2 | M-L | population 1961 and 1971 against the census |
| X4 | `distribution.links.ration_qty` (designed) | First suspect for the food share reaching 70% by 1978 (handover 3.1). | | pilot first | 2 | S | `PILOT_ONLY` |
| X5 | `infra.links.import_cap` (designed) | Rice stocks run down from 1973. | | later | 3 | S | stock-months path 1973-80 |
| X6 | education A-ED-16 and A-ED-18 (designed) | See O07. | | pilot | 2 | S | |

## 3. Rejected candidates
- **`hazards.strike_mult` → development: link already exists.** hazards.py:71 already feeds labour's `striking` flag into it. A second
  path from labour would count strikes twice.
- **`plantations.farm_income` → households: duplicate.** Households' income already comes from `econ_m`'s plantations sector, which
  follows `plantations.index`. The farm-income figure is the same money broken down by taluk.
- **`agriculture.stock_t`: duplicate.** It repeats `agriculture.food`, which money, health, households and distribution already read.
- **`households.deprivation` → health: designed.** HL01 is already a switch.
- **`demography.act` → labour participation: cannot be built.** It classes everyone aged 15+ as occupied (econ.py:574), so it cannot
  give a participation rate.
- **`festivals.month` → `econ_m` seasonality: no material effect.** `econ_m` already has monthly profiles, and the effect stays within
  the year.
- **Records, not links.**
  - Registers: `acts.register`, `education.register`, `builds.institutions`.
  - Political records: `legislature.stats`, `government.choices`, `government.forks`, `politics.intention`, `politics.proposals_seen`.
  - Sport: `sport.*`, `sport_talent.month`.
  - Run bookkeeping: `ledger.month`, `econ.check`, `phase3.shadow`, `phase4.shadow`, `canon.*`, `people.alive`.
- **`transport.*`: retired.** The engine is off from 1959; infra republishes the network.
- **`accounts.year`: not actually unread.** Finance reads it at finance.py:428 and :519 by reach-around, so the inventory marks it
  unread wrongly.

## 4. Part B: one-owner violations
"Live" means it affects the run today. "Latent" means the reader is shadow, or its link is at 9999.

| id | quantity | owner | offender (file:line) | what it does instead | size | fix | date | live? |
|---|---|---|---|---|---|---|---|---|
| O01 | population by division × community | `demography` (core N) | society.py:105, which reads `population.groups` | The legacy `population._project` (population.py:144-183, run every January at :202) still projects the groups, with its own climate draw (`climate.series(..., default_rng(y))`, :152) and its own shocks. The total was delegated in 1957, but the split was not. | Legacy 1959-01 total 21.885 M against demography's 21.495 M (+1.8%). Society uses `next` (22.536 M, +4.8%). The division and community mix differs too (not measured). | Society reads demography.N summed to division × group. `_project` goes replay-only after 1958, but still runs for 1949-51 conditioning (demography.py:729). | 1959 | live |
| O02 | GDP in the budget envelope | `econ.year` (= posted months) | government.py:1044, where A-GV15 sets `gdp = revenue / 0.07` | Revenue was 5.56% of GDP in 1958, not 7%. | 1958: 49,957 against 62,932 lakh (-21%), so the deficit room (1.5% × GDP) is about 195 lakh a year short | Use `~econ.year gdp_crore` as the same engine already does at :924; keep the proxy as the fallback. Log as a change to A-GV15. | 1959 | live |
| O03 | CPI (level and growth) | `money.month cpi_kerala` | abroad.py:137; fisheries.py:206; environment.py:166; infra.py:138, :184, :239; distribution.py:125 | They use `econ.year cpi`: econ's own annual, base-1 index. It is the closed year's mean, so it runs about 6-18 months behind. Growth differs from money's: 1958 3.8% against 3.3% (Dec/Dec). | about 0.5 points a year, plus up to a year of extra lag | Helper `cpi_rel(world)` reading `~money.month`. Do **not** change prod.py:60-66, where econ's value added is deflated by econ's own CPI, a consistent pair. | before each engine's links go live (1959+) | latent |
| O04 | unemployment | labour (= `~phase4.month` since 1957) | justice.py:135, which reads `econ.year unemployment_pct` | econ's own labour force is 3.5% larger. | Dec 1958: 7.67% against 5.09% (+2.6 points) | Read `~labour.month unemployment_rate`. labour.py:394 is a pre-phase-4 fallback only, so leave it. | 1959 | latent (justice shadow) |
| O05 | remittances and emigrants | `abroad` (K2) once live; today `econ/migration.py` | econ/monthly.py:253-256, where the remittance post is `remit_gdp × plan Yn / 12` | Remittances then move with Kerala's planned GDP, not with emigrant stocks. econ/migration.py also keeps its own emigrant stock next to K2's, so emigrants have two owners as well. | 1958: accounts 1,188 lakh against econ 1,177; the K2 path is not yet compared | X2 (designed), with L01 | 1960 after the pilot | live (legacy) |
| O06 | bank deposits (stock) | the ledger (hh + firm deposits) | money.py:394 (deposit interest), :346 and :351 (panic and run size), :359 | All use the engine's own deposit base D. Credit supply already uses the ledger figure (:373; the comment admits "4,500 against 8,200"). | Dec 1958: D_eff 6,337 against ledger 9,915 lakh (36% low). The money involved is small: about 3,578 lakh × 2% deposit rate ≈ 72 lakh a year of interest, about 0.1% of household income. Runs are also scaled on a base 36% too small. | Use `dep_led` for interest, panic and runs. `money.credit` should publish the ledger figure. | 1959 | live |
| O07 | literacy | education stock (D24) once live; today three figures | econ.py:626 (own level + demography change); society.py (own path, rows); education.stock (shadow) | Three literacy figures. Consumers read society (finance.py:547, justice, sport_talent, government) and econ. | Level gap 0.456 against 0.534 in 1952 (econ.py:579) | Go live with A-ED-16 and A-ED-18 after the pilot (X6). Econ and society keep their anchors (already coded). | 1960+ | latent |
| O08 | external reserves | `rbk.sheet` | econ's external state during the year; the ledger getter `econ_reserves` (ledger.py:46) | Reset to the sheet each January from 1958 (T-0128), then drifts. | Dec 1958: econ 7,213 against sheet 6,934 lakh (+4%) | Also reset at each plan re-make; check who still calls `econ_reserves` and retire it. | 1959 | live (small) |
| O09 | budget revenue and spending | the ledger's posted taxes (`accounts.year government`) | `econ.budget` (econ engine) as read by government, capacity and payroll | The budget is a plan; the realised figures are posted. **Uncertain:** I have not verified how budget heads map to post kinds. | Taxes 1958: posted 3,437 against budget revenue 3,497 (-1.7%); spending not compared (heads ≠ kinds) | Build a heads ↔ kinds map in accounts and report the realised minus budget gap each year; no change to the plan path | 1959 | report only |
| O10 | (structural) declared reads | the reads contract | households.py:655 (`money.credit` via `world.state`, undeclared); econ.py:549 (money's `cpi_history`), :592 (demography core); finance.py (21 reach-arounds, native from 1959); actors.py (5); prod.py:229 (`households.demand_year` same-month, not in prod.reads :89) | These escape tests/test_link_reads.py and the order graph. Today they work only because of phase order. | n/a | Extend the test to `world.state.get("x")` and `world.get("x.y")` literals that are not declared, or declare them | 1959 (no number changes) | live |

**Checked and found consistent** (no row):
- GDP and sector output: `econ.year` against `accounts.year` (exact).
- Employment: econ 6,952 thousand against phase4 6,910 thousand (-0.6%).
- Population total: delegated to demography since 1957.
- Rice: harvest value via `agriculture.value_base` and `econ_m` `_share`; the rice import post is agriculture's alone (A-EM-X1 fixed).
- Wages: labour's indexes feed phase4's `wage_factor`, which feeds `econ_m`.
- Mortality: demography applies health's and agriculture's `mort_mult`, and development's cut reaches it through health.
- Politics: inflation from money and unemployment from labour.
- Imports: since 1956 the `imports` engine posts the non-rice imports. `econ_m`'s plan figure is only a check value
  (`import_other_plan_lakh`, read at imports.py:123). This is taken from the engine's docstring; I did not trace the silencing line.
  Exports are posted by `econ_m` alone; trade is shadow.
- Annual welfare figures in `tools/year_annual.py` come from the months, with econ's figures shown only as a side note.

## 5. Recommended build order
1. **O02**, the GDP proxy in the budget envelope (S, live, dated 1959). The room is linear in GDP (`kits/agent.py:225`), so it is
   0.015 × 12,975 ≈ 195 lakh a year.
2. **O01**, society on demography's groups; the legacy population projection goes replay-only (M, live).
3. **O06**, deposit interest, panic and runs on the ledger's deposits (S, live; the money is small, but bank runs are mis-scaled).
4. **X1**, `trade.links.fx_prices`, the real devaluation bug (M).
5. **O03**, one `cpi_rel` helper on money's CPI for abroad, fisheries, environment, infra and distribution (S; before their links go
   live).
6. **X2 with L01**, K2 remittances replace `remit_gdp`, valued at the peg (S + S).
7. **X3**, emigrants leave demography; ends A-DM-G1 (M-L).
8. **O10**, a reads linter for reach-arounds and same-month `world.get` (S; it changes no numbers).
9. **O04**, justice reads labour's unemployment (S; before justice's links go live).
10. **X4**, the ration quantity pilot (designed).
11. **X6 / O07**, literacy to one owner through A-ED-16 and A-ED-18 (pilot).
12. **O08**, econ's reserves reset at every re-plan; retire the `econ_reserves` getter (S).
13. **X5**, infra's rice import cap (designed).
14. **L03**, plantation labour demand into farm tightness (S, later).
15. **L05**, after checking it: realised investment into prod (S, later).

**These need an engine overhaul, not a link:**
- Development stalls once the canon plans run out: autonomous origination is needed for all heads, not only power.
- Politics does not react: approval is about 5% by 1978 in every run.
- Bank capital turns negative in the 1970s, which interacts with O06.
- The legacy `population` engine needs retiring to stage 3 (O01).
- Econ's own labour, poverty and external blocks should become replay-only fields, so that no consumer can read them. That removes the
  class behind O03, O04 and O08.

## 6. Lead's review (2026-11-20, before the build)
- **O02 is not built:** the user decided on 2026-11-16 to keep the budget pass's GDP proxy (revenue / 0.07, A-GV15) as a documented
  convention (`collab/reports/T-0133-T-0134.md`, commit f74bd38d on `adv/1959-spending`). Canon decision; it stands.
- **Already done this session:** X1 (`fx_prices`, commit bcfad06d), X2's wiring (the remittance link's undeclared read, f6a3f92f),
  A-EM-X1 (the override double count, 405d1def).
- **Build list, in order (all dated 1959 or later, approved years exact):** O06, O03 with L01 (money's CPI and the peg into abroad's
  remittance), O04, O01, O08, O10 (reads check), then X3 (emigrants out of demography). Later as the audit says: L02-L07, X5, O09.
- Live dates: links that pilot clean are dated 1960 (user, 2026-11-20: "if needed to have live data movement between engines then do
  that"); the rest stay 9999 with the reason.
- **Built 2026-11-20:** O06, O03 with L01, O04, O01, O08 and O10 are done; X3 is deferred. Commits and figures are in section 7.

## 7. Build log (builder Claude, 2026-11-20)
Each item is dated from 1959 by a parameter; the 1958 replay is unchanged to the last digit after each. Assumption rows in sim/ENGINES.md, section D42.
- **O06 done** (A-D42-O06, commit af7921d9): deposits on the ledger's figure for failures, runs, panic, interest and `money.credit`.
- **O03 and L01 done** (A-D42-O03, A-D42-L01, commit 4fa241d0): `world/prices_link.py` gives money's CPI on econ's scale (monthly, and the closed year's mean for annual GDP); abroad's remittance also scales by the peg. Shadow outputs move in 1959, the canon run does not.
- **O04 done** (A-D42-O04, commit a50adc31): justice reads `~labour.month unemployment_rate`.
- **O01 done** (A-D42-O01, commit 09a1c2ff): society's rows on demography's division x community persons; `population._project` kept (still read by demography's set-up and 1949-51 conditioning). Also: tests/test_world_demography_v2.py::test_no_canon_reads_shadow excludes society, justice and society_v2 (all read demography only from 1959), which ends that known failure.
- **O08 done** (A-D42-O08, commit 5e55f17b): econ closes the year on the sheet's reserves; the re-plan after a load already used January's sheet figure; `econ_reserves` kept as the owner-conflict report's getter (its only caller).
- **O10 done** (A-D42-O10, commit 4c43c1c0): reach-around linter in tests/test_link_reads.py with an allow-list; twelve missing reads declared (the O10 commit message says eleven); no number changes.
- **O03 follow-up:** money's annual mean in December's record is the year just ending (econ.year describes it from January), so the January readers of infra and distribution no longer deflate a year's GDP by the year before's prices. The 1960 pilot (links off) runs clean; 1959 is unchanged.
- **X3 not built** in this pass (emigrants leaving demography, behind `abroad.links.demography` at 9999): left for the next build, as the brief allowed when the budget ran short.
- **Full suite** after O10: 1722 passed, 2 failed, both known before (test_params_tree::test_load_all, test_world_big::test_handover_mid_span_refused). The third known failure, test_world_demography_v2::test_no_canon_reads_shadow, now passes (O01).

## 8. Live dates (lead, 2026-11-20; user: "if needed to have live data movement between engines then do that", "take the recommended")
Dated as `changes` on the levers in `sim/policy/params/*.yaml` (`by: "claude (D42 section 8 ...)"`): the params files keep 9999, so
deleting a change undoes a date. 1947-1959 are untouched. `tools/gen_prod_levers.py` now keeps dated changes when it regenerates.

**Live from 1960 (56 levers with abkari):** K2 `remittance`, `politics`; X2 `kuttanad`, `flood`, `landslide`; X1 `econ_output`; K7 `staffing`,
`sanitation`, `research`; K8 `world_price`, `capacity_payroll`; K1 `hh_rent`, `agri_tenure`, `finance_price`, `budget`, `tribunals`,
`organisation`; D24 `fertility`, `graduates_middle`, `payroll_driver`, `society_literacy`, `demography_edu`; research `agri_yield`,
`econ_tfp`, `prod_z`, `prod_adapt`, `variants`; I1 `irrigation`, `plan_heads`, `health_water`, `power`, `import_cap`, `budget`; D23
`taluk_pop`, `labour_div`, `migration_pull`, `hh_demand`, `skills`, `location`; production `index_to_econ_m`, `labour_tiers`; T1
`fx_prices`; every `channels` link; K9 `championship`. **From 1961:** C2 `revenue`, `workforce` (the world-state proposal).

**Left at 9999, with the reason:**
| Link | Why not |
|---|---|
| C1 `households_v2.live_from` | household saving five times the links-off level from 1960 (`pilot-1959-shadow` REPORT): check C1's saving first |
| K3 `finance_links.F1`-`F9` | bank lending 35% lower by 1961; world-state: K3 waits on the F1 and F9 findings |
| K1 `hh_class`, `politics` | acts passed jump (2 to 13 in December 1961): look at which acts before reading it as behaviour |
| K7 `poverty` | the mortality factor swings to 0.976 each June (households' seasonal deprivation): one-link pilot first (handover) |
| D23 `hh_income` | deprivation max +44% from 1960 |
| D1 `ration_qty` | first suspect for the food share reaching 70% by 1978 (handover 3.1) |
| production `retire_trend_add`, `investment_posts` | (b) retires a negative addition (A-PD-L2); (d) not built (A-PD-L4) |
| no reader | `education.child_mortality`, `environment.proposals`, `fisheries.proposals`, `infra.air`, `infra.network`, `k8.foreign_dependence`, `trade.border`, `sport_talent.games` / `actors_life` / `proposals` / `budget` |

Tests that assumed no lever has a dated change now allow only these (`test_acts_contract`, `test_d24_e0`, `test_prod_levers`).
`tools/pilot_run.py`: `off` now runs the dated set; `nolinks` forces every switch to 9999; `all` switches everything on.
