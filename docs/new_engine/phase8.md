Milestone 7.5 cleared every core parity and safety benchmark—all five 1962–63 shadow parity bands (`GDP -2.2%`, `CPI -0.5%`, `imports -2.3%`, `cover +31%`, `poverty +2.5 pts`), `+0.3%` year-1 CPI drift, the rigid-peg `fx_licence_squeeze` halt at month 132, working export factories (`garments 71%`, `gloves 65%`), and all 13 Python `mode = 0 / 2` tests.

The two remaining misses in `phase7_5_REPORT.md` are clean policy/mechanism gaps rather than broken accounting:

* **Gate B already passes through year 12 (`+2.15 pp/yr` over months 1–144)**, then collapses after month 150 because industrial power distribution stays flat at ~200, port capacity lags at 700 vs. 1,000 demand, and unblocked reserve accumulation appreciates the rupee to `0.739`, squeezing garment export margins.


* **Gate A stalls at `1.14x` (`0.9%/yr`)** because rupee appreciation (`0.841`) cools exports and bank capital (`CAR`) rations small-firm pools to 35–55% of requested term credit even when the credit-growth ceiling is raised to `0.40`.



**Milestone 8** closes both of those macro gaps through real policy instruments (never artificial multipliers) while adding the three realism upgrades you asked for: **city/taluk consumer-service clustering & corporate HQs**, **import-first future consumer goods (`UnlockGood`)**, and **`min_sol` + S-curve consumer adoption**.

---

## 1. Milestone 8 Engineering Specification

All new rules default **off** (leaving the 64 existing Rust tests and 13 Python tests bit-identical) and switch on in `config/kerala_full/overlay.toml` and Milestone 8 tests. Bump the snapshot tag cleanly to `KE11`.

### 8.1 Dynamic Taluk Service Clustering, Facility Placement & Corporate HQs (`econ-spatial`, `econ-firms`, `econ-construction`)

Currently, `[[location]]` shares in `taluks.toml` are static and `AddFacilityProject.taluk_id` is unused (`D-102`), so building an industrial belt, government complex, or corporate HQ in Kochi or Trivandrum raises division-level wages but does not pull retail, hospitality, banking, clinics, or housing construction into that specific city.

1. **Live Mutable Spatial Capacity (`SpatialState.recipe_taluk_share`):**
* Promote `recipe_location` from a static compiled matrix to a mutable state matrix `recipe_taluk_share[r][z]` (rows summing to `1.0`), initialised from `taluks.toml`.
* **Wire `AddFacilityProject.taluk_id` & `SpawnCompany` facility `taluk`:** When a targeted facility project matures (adding $\Delta K_r$ at taluk $z^*$), update `recipe_taluk_share[r]` by exact capacity weighting:

$$s'_{r,z} = \frac{K_{r,\text{old}} \cdot s_{r,z} + \Delta K_r \cdot \mathbb{I}[z = z^*]}{K_{r,\text{old}} + \Delta K_r}$$




2. **Salaried-Cluster Pull for Consumer-Facing Services (`spatial.service_clustering_on`):**
* Tag consumer-facing local services in `recipes.toml` / `overlay.toml` with `cluster_to_income = true` (`svc_trade_retail`, `svc_hospitality_tour`, `svc_health_private`, `svc_edu_private`, `svc_banking_insur`, `svc_personal_repair`, `svc_housing_rent`).
* Each month, compute each taluk $z$'s **local salaried & purchasing-power index** $Y^{\text{loc}}_z$:

$$Y^{\text{loc}}_z = \sum_{r} W_{r,t} \cdot s_{r,z} + W^{\text{pub}}_t \cdot s^{\text{pub}}_z + R^{\text{rem}}_t \cdot s^{\text{rem}}_z$$



where $W_{r,t}$ is each recipe's live monthly wage bill (factories, corporate HQs, services), $s^{\text{pub}}_z$ is the taluk share of public payroll (concentrated in the capital and district headquarters via `taluks.toml` `public_payroll_share`), and $s^{\text{rem}}_z$ is taluk remittance share.
* Local consumer-service location shares drift smoothly toward purchasing-power density weighted by market accessibility (so high-salary hubs and neighbouring commuter taluks grow retail, restaurants, clinics, and banking clusters organically):

$$s^{*}_{r,z} = \frac{(Y^{\text{loc}}_z)^{\gamma_y} \cdot (\text{pop\_share}_z)^{1 - \gamma_y}}{\sum_j (Y^{\text{loc}}_j)^{\gamma_y} \cdot (\text{pop\_share}_j)^{1 - \gamma_y}}, \qquad s_{r,z,t} = (1 - \lambda_{\text{clust}}) s_{r,z,t-1} + \lambda_{\text{clust}} s^{*}_{r,z}$$



*(Defaults in `overlay.toml`: `spatial.cluster_income_weight = 0.70`, `spatial.cluster_adj_monthly = 0.025`.)*
* **Housing & Rent Feedback:** Route a share (`spatial.housing_income_tilt = 0.60`) of residential construction starts toward taluks with rising $Y^{\text{loc}}_z$ and local rent pressure, so booming salary hubs experience real local housing rent spikes until new construction catches up.


3. **Corporate Headquarters / Admin Office Recipe (`hq_corporate_office`):**
* Add an optional recipe `hq_corporate_office` (producing `svc_prof_eng_rd` / corporate services; inputs: `svc_housing_rent`, `telecom_bandwidth`, `electricity_dom`; labour mix: `managers_finance_prof 0.35`, `clerical_admin_support 0.35`, `engineers_scientists_it 0.20`, `general_graduates_assoc 0.10`; `cluster_to_income = false` so HQs stay anchored where placed).
* Any company spawned or expanded via `SpawnCompany` or `AddFacilityProject` with a `taluk_id` can place an HQ in Kochi, Trivandrum, Kozhikode, or Mangalore—injecting high-salary white-collar payroll directly into $Y^{\text{loc}}_z$ and pulling retail, hospitality, banking, and urban rents around it.



---

### 8.2 Import-First Future Consumer Goods & Gradual `min_sol` / S-Curve Adoption (`econ-households`, `econ-config`, `econ-engine`)

Currently, future consumer goods only enter household Need baskets when a *domestic* factory recipe is unlocked (`D-102`), and their Need weight flips from `0` to `1` in one tick for every household regardless of income.

1. **Import-First Consumer Good Unlock (`UnlockGood` Directive + `good.avail.*` Lever):**
* Add directive `UnlockGood { good_id: String, target_availability: f64, ramp_months: u16 }` to `MonthlyInput.directives` (and optional dated lever family `good.avail.<good_id>` in `policy_levers.toml`).
* Track per-good availability state in `EconState`: `good_avail_curr: Vec<f64>`, `good_avail_target: Vec<f64>`, `good_avail_step: Vec<f64>` (persisted in `KE11` snapshots).
* Calling `UnlockGood` restores the good's baseline Need-category CES weight immediately (without requiring a domestic factory recipe to be unlocked!) and ramps `good_avail_curr[g]` smoothly from its current value to `target_availability` over `ramp_months` (default `24`) via an S-curve (smoothstep $3x^2 - 2x^3$ over progress $x \in [0, 1]$). Households then satisfy demand via Armington imports (`econ-world`) until domestic production unlocks later.
* Update `UnlockRecipe` / `UnlockPath` to optionally trigger the same `ramp_months` ramp (`households.unlock_ramp_months`, default `0` for existing tests, `24` in `kerala_full`) instead of an abrupt single-month jump.


2. **Per-Cell `min_sol` Income-Gated Adoption (`households.sol_adoption_on`):**
* Add optional fields `min_sol` (default `0.0`) and `sol_steepness` (default `2.5`) on each Need item in `sol_consumption.toml` (e.g., `electricity_dom: min_sol = 1.1`, `consumer_electronics: min_sol = 2.5`, `vehicles_auto_parts: min_sol = 4.5`, `svc_it_software_bpo: min_sol = 3.5`).
* For each cell $i$ with lagged smoothed $\overline{\text{SoL}}_{i,t-1}$, compute cell-specific item availability inside Need category $n$:

$$a^{\text{eff}}_{i,g,t} = a^{\text{macro}}_{g,t} \cdot \begin{cases} 1.0 & \text{if } \text{min\_sol}_g \le 0 \\ \dfrac{1}{1 + \exp\!\big(-k_g\,(\overline{\text{SoL}}_{i,t-1} - \text{min\_sol}_g)\big)} & \text{if } \text{min\_sol}_g > 0 \end{cases}$$


* **Emergent result:** When colour TVs, motorcycles, or modern appliances unlock in the 1970s–1990s, affluent/middle-class urban cells adopt them first (generating realistic consumer-import and domestic-durables demand), while poorer rural cells adopt gradually only as their real `SoL` crosses `min_sol`.



---

### 8.3 Policy Instruments Unblocking Gate A & Gate B (No Artificial Hacks)

These three standard developing-economy policy levers directly address the exact bottlenecks identified in `phase7_5_REPORT.md` Section 1 & Section 5:

1. **Competitive Exchange-Rate Floor (`fx.min_rate`):**
* Add policy lever `fx.min_rate` (default `0.0` = unrestricted appreciation; set `0.98` in Gate A/B East-Asia managed-FX policy).
* In `econ-world` under `fx.regime == 1` (crawl), clamp $E^{\text{usd}}_t \ge \text{fx.min\_rate}$—mirroring Taiwan, South Korea, and Malaysia's real central-bank practice of preventing FDI/export surpluses from appreciating their currency by 26% (as happened in 7.5's `0.739` rupee) while sterilising the resulting reserve inflows via `rbk.sterilise_share`.




2. **Dynamic Bank Equity Retention & DFI Term-Credit Refinance (`econ-finance`):**
* **Automatic CAR-Triggered Profit Retention:** Add `finance.car_retain_thresh` (`0.0` default off; `0.15` in `kerala_full`). Whenever a bank's `CAR < car_retain_thresh`, suspend its `bank_payout` dividend so 100% of bank profit compounds into bank equity—preventing healthy commercial banks from starving small-firm pools of term credit during multi-decade growth.
* **DFI / Development-Bank Refinance Window (`credit.dfi_lakh_pa`):** Add policy lever `credit.dfi_lakh_pa` (annual Rs lakh, default `0.0` on starter fixture) representing an RBK/Treasury Industrial Development Bank (KFC/KSIDC/IDBI-style) long-term refinance facility. Monthly refinance `credit.dfi_lakh_pa / 12` adds directly to banks' **term-loan lending room** (exempt from the commercial deposit/CAR cap and allocated to underwriting-approved SME pools and utility SOEs, backed 1:1 on the 7$\times$9 ledger by `issue(Bank, Rbk, Res, refi)` / `issue(Rbk, Bank, TermLoan/Refi)` or Treasury-funded bond backing so every instrument row still sums strictly to `0.0`).


3. **Responsive SOE Infrastructure Investment (`soe.auto_infra_on`):**
* Add policy lever `soe.auto_infra_on` (default `0` = manual Plan projects only; `1` = SOE utility operators respond automatically to bottlenecks) plus `soe.auto_infra_util_thresh = 0.88`, `soe.auto_infra_fill_thresh = 0.95`, and `soe.auto_infra_cap_gdp = 0.025` (annual cap as share of nominal GDP).
* Each quarter, for tagged infrastructure recipes (`hydro_generation`, `thermal_power`, `grid_industrial`, `grid_domestic`, `cochin_port_ops` / `port_handling`), if 6-month mean utilisation exceeds `0.88` **or** 6-month mean market fill falls below `0.95`, the owning SOE automatically queues a scaled `CivilInfra` project via `econ-construction` (counting WIP already under construction so it never over-builds!), funded from SOE retained earnings + DFI/Treasury Plan grant up to `soe.auto_infra_cap_gdp`. This eliminates Gate B's month-150 flat-grid and port-congestion cliff cleanly.





---

### 8.4 Production Readiness for Live 1962+ Year Runs (`mode = 2`)

* **New Telemetry in `MonthlyOutput` & `econ-py`:**
* `taluk_income_share: Vec<f64>` and `taluk_service_share: Vec<f64>` (76 taluks — exposes city service clustering to `urban_core` and year reports).
* `good_adoption_mean: Vec<f64>` (population-weighted effective adoption rate per good across the 450 cells).
* `dfi_credit_disbursed: f64` and `auto_infra_starts: f64`.


* **Live 1962 Trial Comparison Script (`tools/run_mode2_trial_1962.py`):**
* Runs the full 12-month **1962** simulation from `state_1961-12.pkl` (using the approved 1962 steer if present, else neutral 1962) under both `econ_rs.mode = 0` (legacy Core v3) and `econ_rs.mode = 2` (live Rust black box), and outputs `rust/kerala_econ/MODE2_TRIAL_1962.md` comparing monthly GDP, CPI, cover, unemployment, poverty, fiscal balance, class approval, halt flags, and runtime.



---

## 2. Acceptance Criteria for Milestone 8

All 64 existing Rust tests and 13 Python tests must remain green, plus **8 new Milestone 8 acceptance tests** (including un-ignoring and passing Gates A and B):

1. **`test_taluk_service_clustering_and_hq_placement`:** Place a large corporate HQ (`hq_corporate_office`) + factory project via `AddFacilityProject { taluk_id: Some("kochi_kanayannur") }` with `spatial.service_clustering_on = true`. Run 36 months and assert Kochi's `taluk_income_share` and `taluk_service_share` (retail/hospitality/housing services) rise significantly relative to an unchanged baseline taluk, and Kochi local rent responds before construction catches up.
2. **`test_unlock_good_import_first_and_min_sol_adoption`:** Call `UnlockGood { good_id: "consumer_electronics", target_availability: 1.0, ramp_months: 24 }` with **no** domestic electronics recipe unlocked. Assert:
* Month 0–1 demand ramps smoothly (no abrupt price spike) and is met via Armington imports.
* Affluent business/middle cells (`SoL > 3.5`) spend a strictly higher share on `consumer_electronics` than labourer cells (`SoL < 1.5`) via the `min_sol` logistic gate.
* Snapshot/restore mid-ramp preserves the exact adoption curve bit-identically.


3. **`test_competitive_fx_floor_and_auto_infra`:** Verify `fx.min_rate = 0.98` prevents appreciation below `0.98` during an FDI surge while sterilising excess reserves (`ledger <= 1e-9`), and `soe.auto_infra_on = 1` automatically queues grid/port projects when utilisation exceeds `0.88` (without over-building once WIP covers the gap).
4. **`test_dfi_refinance_and_car_retention`:** Verify that setting `credit.dfi_lakh_pa > 0` and `finance.car_retain_thresh = 0.15` relieves SME pool term-credit rationing while maintaining exact 7$\times$9 SFC ledger conservation (`<= 1e-9`).
5. **`test_gate_a_180_months` (Un-Ignored & Passing):** Neutral 1961 policy (`0.6%` exogenous TFP drift) with realistic credit/FX policy (`fx.min_rate = 0.98`, `car_retain_thresh = 0.15`, modest DFI SME refinance, realistic 1960s educated-entrant drift). Assert over 180 months: real GDP **`1.45–1.85x`** (`~2.5–4.2%/yr`), unemployment in **`[5%, 16%]`**, max CPI YoY `<= 12%`, `ledger <= 1e-9`, `HH-3 <= 1e-9`.
6. **`test_gate_b_180_months` (Un-Ignored & Passing):** Gate A + East-Asia package (FTZ + tax holiday + `UnlockPath("malaysia")` + FDI + `soe.auto_infra_on = 1` + `fx.min_rate = 0.98`). Assert over full **180 months**:
* Averages **`>= +2.0 pp/yr`** faster real GDP growth than Gate A (no month-150 collapse!).
* Garments and medical gloves stay active (`>= 60%` utilisation in year 15 as well as year 8).
* Unemployment `>= 3%`, max CPI YoY `<= 15%`, `ledger <= 1e-9`, `HH-3 <= 1e-9`.


7. **Shadow Parity & Safety Intact:** Re-run `tools/econ_rs_parity_report.py` confirming all 5 shadow parity bands remain green (`GDP ±8%`, `CPI ±3%`, `imports ±15%`, `cover ±40%`, `poverty ±5 pts`) and `econ_rs.mode = 0` remains bit-identical.


8. **Live 1962 Trial (`tools/run_mode2_trial_1962.py`):** Clean 12-month `mode = 2` vs `mode = 0` comparison saved to `rust/kerala_econ/MODE2_TRIAL_1962.md` with zero errors and matching halt/snapshot integrity.
