# Round-3 engines: labour relations, state capacity, diffusion, culture (design note)

Step 4 of BRIEF section 12. The design source is gemini/NEON-ROUND3.md (Neon's equations and anchors are unchecked; they are logged as
Neon estimates). This note says how each engine sits in v3, what it reuses and what it does not do yet. Assumptions V3-68 onwards.

## 0. Rules common to all four

- **Off by default.** Each core has an on lever (`labour.on`, `statecap.on`, `diffusion.on`, `culture.on`) at 0, like land and society.
  With the lever at 0 the run is the old path exactly (a test for each). Switching any of them on is the user's call.
- **Neutral at the cutover.** Every state starts at its no-change value, so month 1 with the core on equals month 1 with it off.
- **Deterministic and ensemble modes.** In a plain run every hazard enters as its expected value (as land_core does). With
  `shocks=True` the draws come from the core's own keyed stream (`sim.rng("labour")` and so on), never from the macro stream.
- **Slots in the month:** diffusion before `crop.step`; statecap after `legislature.apply_due` (it reads the Act register); labour before
  production (it reads last month's CPI, unemployment and output); culture last. Each reads only lagged values of later cores.
- **Taluk rule (BRIEF 11):** nothing is stored by division. Regional splits are reporting lookups.

## 1. Labour relations (`labour_core.py`)

**Reuse.** The legacy bargaining kit (`world/kits/bargain.py`: demand, offer, Nash weight, round failure, strike length, settlement) and the
approved World's eight bargaining units at 1961-12 (wage index W, last and next round, militancy), cached as `labour_1961-12.pkl`. The
legacy engine already holds the 1952-61 history, so the cutover is consistent with the approved run.

**Neon's additions on top:**
- Union blocs by sector (Left, Congress, other) with density moving to a target (literacy, the bloc's party in office, the IR-law lever);
  rivalry H = 1 − Σ shares². The blocs map to the kingdom's parties (a lever): Left to the Communist Party of Kerala and the Kerala
  Socialist Party, Congress to the Kerala State Congress, other to the Muslim League and the rest. Gov_u comes from `m["gov"]` when
  politics is on, else from the approved ministry at 1961-12 in the politics cache (Kerala State Congress and Muslim League).
- **Disputes.** A monthly onset hazard (Neon's logistic: real-wage gap, inflation, density × rivalry, opposition share, election months,
  police posture) plus the legacy round failure at each due round. A dispute's share S = min(0.35, U·φ_s); it settles with hazard
  1 − exp(−λ0(1 + λ1·mediation)·D^λ2). Lockouts from a profit squeeze. Expected values in a plain run.
- **Output and wages.** The month's struck share cuts the sector's output and its wage bill (less strike pay) inside production, before
  output and surplus are formed, so the ledger closes by construction (I-6, HH-3).
- **Wages.** Each unit's W moves by the legacy settlement at rounds and by the sector DA between them (κ_s on the CPI rise, 3-month lag).
  The sector wage factor is W_s/W_s0 against the general index growth since the cutover. It **replaces** the general index for the unionised
  share of the sector's wage bill (the share of workers in the unit), so it does not stack on `wi`. Public pay stays with `pub.pay_index`
  (fiscal); the public unit is reported, not applied, to avoid a second public DA.
- **Gheraos, nokkukooli and reputation.** G by sector and the slow militancy reputation M (half-life about 4 years). M drags the investment
  of the demand-led sectors (exp(−φ_M(M − M0))) and, above a threshold, moves cashew and coir capacity out (relocation to Tamil Nadu and
  Karnataka) as a capacity loss.
- **Held this round (published, not posted):** the nokkukooli surcharge as a firm-to-household fee, strike pay and capital flight as a
  money flow. Each needs a ledger post or a BoP row; they are logged.
- **Follow-on:** NEON-FINAL Q5 (farm wages in the wage-price loop) belongs in the agricultural wage (`agri_wage_step`); not in this build.

**Sector map.** plantations → plantations; coir → coconut_coir (coir and toddy units); cashew → cashew; factory → modern_mfg (textiles);
construction → construction_utilities; headload → trade_transport_tourism (transport and ports units); agriculture → rice_food (the
agricultural wage, legacy A04); public → public_admin_edu_health.

## 2. State capacity and implementation (`statecap_core.py`)

Named statecap because `capacity` already means sector capacity and the legacy capacity engine.

- **State:** administrative capacity A (0.55 at 1961), corruption K (0.30), and for each Act on the legislature register a record: lag,
  coverage C (logistic, seed 0.02, ceiling A(1 − ψ_R R)), resistance R, a litigation freeze (hazard ν·R·(1 − shield), at most 60 months),
  leakage L.
- **Inputs:** literacy (society core, else held), public pay against private wages, government instability (President's Rule months from
  the politics core), rents from licensing, price control and the ration wedge, the press (culture core's circulation when on).
- **Reporter only (BRIEF 10).** It publishes A, K, each Act's coverage, resistance, freeze and leakage, the effective-lever value it would
  imply (old + C·(new − old)) and Plan absorption. It sets no lever and moves no money. A later switch `statecap.gate` (held at 0) would
  apply the gated lever values; that needs the user's approval because approved canon Acts have dated effects.
- **Overlaps logged:** Plan absorption against `project_gate` (which already delays and withholds); ration leakage is a transfer between
  cells (published, not moved).

## 3. Diffusion of new methods (`diffusion_core.py`)

- **Methods and regions:** HYV rice, fertiliser, pumps, tractors, rubber clones, mechanised boats, electronics. Regions are reporting groups
  of taluk-slot cells (Travancore, Cochin, Malabar, plus Canara). The adoption state is held per method and taluk slot (80 slots): a0 is seeded
  through the 1961 slot-to-division lookup, each slot weighs region_weight x its share of its division's 1961 population, and the regional
  figures are reports through the dated lookup.
- **Monthly equations as Neon:** profitability from output and input prices (6-month averages) and the credit rate; a ceiling from the
  physical maximum, tenancy security (land core when on, else held) and the FX licence share; adoption by extension and research push plus
  imitation (capped at 0.25 a month); dis-adoption capped at 0.05 (zero for tree crops).
- **Against a baseline, not added.** The real crop series (`rice.crop_real`) already carries real HYV and fertiliser adoption, the legacy
  plantations curve carries clone replanting, and prod_core's catch-up carries trend TFP. So the TFP multiplier is
  Π(1 + γ_m·(ā_m − ā_m,base)), lagged L_m, where ā_base is the real path (Neon's anchors, dated levers `diffusion.base.*`). At default
  levers it is exactly 1; only a deviation of the kingdom's policy (extension, subsidy, credit, FX, tenancy) moves it. The legacy research
  engine uses the same split (zero at base research).
- **Where it lands:** rice and plantations through crop_core's volumes (`m["crop_volume"]`, since capacity of sectors 0-2 is held by the
  crop layer); mechanised boats on fisheries output with the fish-stock factor (1 − θ_fish·ā_boats); electronics on it_business and
  modern_mfg, with a ceiling of zero until a project or Act brings an electronics body in (canon-facing: no default).

## 4. Culture industries (`culture_core.py`)

- **Indicators only.** Cinema halls and spending, films a month, the Malayalam share, newspaper circulation, libraries, book titles,
  troupes, by Neon's equations, from disposable income, literacy, urbanisation and the levers (entertainment tax, film subsidy, censorship,
  newsprint licence share). It does not re-split household demand and posts nothing, so macro output is identical with it on or off (tested).
- **Events.** The generator logs {date, type, metrics} on its own stream (capped hazard 0.15 a month). **No names are generated**: names of
  works and people would be real-world facts (the real 1960s cinema and literature exist in this world) or proposed canon. The name field is
  left empty for the year cycle to fill from the real record or from approved canon.
- **Data.** Neon's anchors (films, halls, circulation, libraries for 1960, 1970, 1980) set the calibration. A Hydrogen prompt for the real
  1955-70 record would firm them up; optional.

## 5. Order of build and tests

Labour, then statecap, then diffusion, then culture. Each gets: levers in core_v3.yaml, a V3 assumption with the measured result, a test
file (`test_core_v3_<name>.py`: off is the old path, cutover neutrality, the mechanism's sign, the invariants), then the xdist suite.

## 6. Built (2026-11-22)

- **Commits on `exp/core-v3`:** b9957c05 (this note and labour_core), 4cfe1767 (statecap_core), f70e99b4 (V3-69 logged), c66e6100 (diffusion_core),
  8d458c47 (culture_core), and the review fixes after them (labour's striking flag gated on `labour.on`; diffusion rekeyed on taluk slots).
- **Assumptions:** V3-68 (labour), V3-69 (statecap), V3-70 (diffusion), V3-71 (culture), V3-72 (the review fixes and the bit-identity check).
- **Switches:** `labour.on`, `diffusion.on`, `statecap.on`, `culture.on`: built at 0, switched on by default by the user on 2026-11-22 (V3-77). `statecap.gate`
  is held (canon-facing).
- **Default path:** 60 default months are bit-identical (`==` on GDP, CPI and cover) to cf43f2fd, the commit before round 3.
- **Held:** nokkukooli and strike pay as money, capital flight as money, the statecap gate, diffusion capex and subsidy posts, culture names.
