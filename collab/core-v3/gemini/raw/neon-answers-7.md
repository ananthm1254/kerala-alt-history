### Architecture: Local Bodies as a Sub-Treasury inside `gov`

To preserve the **7×10 SFC ledger** (institutions × instruments) and invariants I-1 to I-3 without adding an 8th institution row, model Local Bodies (`econ_local_gov` / `LocalGovState`) as a **Personal Deposit (PD) sub-treasury** inside the `gov` row—mirroring historical Kerala practice where panchayats and municipalities banked inside the State Treasury.

* **Partitioning `gov` deposits:** At every tick $t$, consolidated government deposits in the 7×10 ledger satisfy:

$$D_{\text{gov},t} = D^{\text{central}}_t + F^{\text{slide}}_t + \sum_{d=0}^{3} \sum_{\tau \in \{\text{pan},\text{muni}\}} C^{\text{lb}}_{d,\tau,t}$$



where $d \in \{\text{Travancore}, \text{Cochin}, \text{Malabar}, \text{Canara}\}$ (with Islands optionally slot 4 at zero local-body weight) and $\tau$ separates rural **panchayats** from **municipalities** (updated at the 1961 census review and subsequent census-town upgrades).


* **Ledger posting rule:**
* **Intra-`gov` flows** (Kingdom grants, vehicle-tax compensation transfers, Treasury loans & repayments, grant attachments) only move balances between $D^{\text{central}}$ and $C^{\text{lb}}_{d,\tau}$. **Net post to the 7×10 ledger = 0.**
* **External flows** (local own taxes from `hh`/`firm`, local purchases to `firm`, local wages to `hh`, and optional sanctioned bank loans) post directly to the `gov` row under `lb:*` prefixes while updating $C^{\text{lb}}_{d,\tau}$ by the exact same amount.



```rust
pub const N_LB_DIV: usize = 4; // Travancore, Cochin, Malabar, Canara

#[derive(Clone, Debug)]
pub struct LocalBodyBucket {
    pub cash_pd: f64,          // Ring-fenced PD balance inside gov deposits (Rs lakh)
    pub debt_treasury: f64,    // Intra-gov loan stock owed to Kingdom Treasury (Rs lakh)
    pub debt_bank: f64,        // Sanctioned external bank loan stock (Rs lakh, default 0)
    pub wage_arrears: f64,     // Unpaid wage arrears if cash hits 0 (memo)
    pub staff_headcount: f64,  // Local establishment (non-central cadres)
    pub muni_pop_share: f64,   // Share of division pop in municipalities (1961 census review)
    pub own_rev_12m: [f64; 12],// Rolling own revenue for borrowing & matching caps
    pub tax_due: f64,          // Prior-month assessment collected this month (SFC lag)
}

```

---

### 1. Own Revenue Heads: Bases, Historical Codes, and Rust Wiring

Under the unified **Kingdom Panchayats Act (1958–59)** and **Municipalities Code** (harmonising the *Travancore-Cochin Panchayats Act 1950*, *Travancore/Cochin District Municipalities Acts*, *Madras Village Panchayats Act 1950*, *Madras District Municipalities Act 1920*, and real-world 1960–61 Kerala unification statutes), local own revenues comprise five heads.

Each monthly assessment follows `fiscal.rs` conventions: a calibrated base-to-yield factor $\kappa_h$ (fixed once at `1961-12` cutover) times statutory rate $\tau_h$, collection efficiency $\eta^{\text{coll}}_{d,\tau}$ (historical 1960s arrears ran 15–30% in panchayats, 10–20% in municipalities), and the live Rust economic base, assessed in month $t$ and collected in $t+1$ via `tax_due`.

| Revenue Head | 1960s Statutory Rate (T-C / Madras / Kerala Codes) | Rust Quantity / Base Read in `kerala_econ` | Incidence & 7×10 Post |
| --- | --- | --- | --- |
| **1. House / Property Tax** | **Panchayats:** 4%–10% of net Annual Rental Value (ARV) (default **6%**; T-C Act 1950 & KP Act 1960 s.68; Madras VP Act 1950 capital/ARV option).<br>

<br>**Municipalities:** 10%–25% of ARV incl. water/lighting/scavenging cesses (default **15%**; Madras DM Act 1920 & KM Act 1960). | Division-allocated nominal output of `svc_housing_rent` plus imputed rent proxy on `housing_rural_trad` & `housing_urban_pucca` (`goods.toml`), split rural/urban by `muni_pop_share[d]` and scaled by taluk `urban` rent index.

 | `hh -> gov` (`lb:house_tax`); deducted from cell disposable income $Y^d_{i,t}$ by division × settlement (urban/rural) × owner/middle/business class weights. |
| **2. Profession Tax** | Half-yearly slab schedule capped at **Rs 125 / half-year (Rs 250 / yr)** under Art. 276 / T-C & Madras municipal schedules (typical effective rate **0.5%–1.2%** on non-farm salaried/trade income above Rs 300/half-year exemption; default **0.8%** muni, **0.4%** panchayat). | Division non-farm salaried & business gross income from the 450 `cells`: `cells.gross[d, settlement, :, {worker, middle, business}]` (excluding agricultural `owner`/`tenant`/`labourer` classes, who are exempt unless trading).

 | `hh -> gov` (`lb:prof_tax`); deducted from $Y^d_{i,t}$ of those exact non-farm cells. |
| **3. Land Cess** | **Madras VP Act 1950:** 3 pies per rupee of land revenue (~1.56%) + local cess surcharge.<br>

<br>**T-C / Unified 1958–59 Act:** surcharge of **2 naye paise per 5 cents** (Re 0.40/acre, ~13% of Rs 3/acre basic land tax) or **1/16% of land capital value** (default **0.10 × basic land tax** = Re 0.30/acre equivalent). | Kingdom land-revenue assessment `a_land` (sectors 0–1 output × `tax.land.rs_per_acre / 3.0`) allocated to divisions by agricultural land/output share, multiplied by rural share `(1 - muni_pop_share[d])` (panchayats only).

 | `firm / hh -> gov` (`lb:land_cess`); collected by Kingdom revenue officers alongside `a_land` and credited to panchayat PD accounts (zero extra administrative cost). |
| **4. Entertainment Tax** | **15%–30%** on cinema/amusement admission prices (default **20%** in 1961–62, matching `culture.ent_tax = 0.20` and Kerala LAET Act 1961 s.3), plus show tax (Rs 2–5/show).

 | `culture_core` cinema box-office spending $C_{\text{cin}}$ (or, when running standalone `kerala_econ`, `svc_hospitality_tour` + `svc_media_broadcast` household final consumption), split by division urban population share.

 | `hh -> gov` (`lb:ent_tax`). **No double count:** reads the single `culture.ent_tax` rate lever (or `lb.ent_tax_rate` aliased to it); `culture_core` remains indicator-only.

 |
| **5. Vehicle-Tax Share** | **Non-motor vehicles** (carts, cycles, boats, rickshaws): local flat fees (Re 1–6/half-year).<br>

<br>**Motor Vehicle Tax Compensation (MVTC):** Kingdom collects Motor Vehicles Tax (`a_other` / transport excise) and remits a statutory compensation share (default **20%** of MVT, split ~60% municipalities / 40% panchayats by road length & population). | **Two legs:**<br>

<br>(a) Local non-motor fee on `svc_passenger_trans` + rural trade proxy (external `hh -> gov`, `lb:veh_fee`).<br>

<br>(b) MVTC share reading Kingdom `vehicles_auto_parts` + `svc_passenger_trans` indirect tax proxy (`mvtc_pool`) (intra-`gov` transfer `D_central -> C_lb`). | Leg (a): `hh -> gov`.<br>

<br>Leg (b): intra-`gov` sub-treasury transfer (zero net 7×10 post). |

**Assessment & Collection Equation (per division $d$, tier $\tau$, head $h$):**


$$A^{\text{lb}}_{d,\tau,h,t} = \kappa_{d,\tau,h} \cdot \text{rate}_{\tau,h,t} \cdot \text{Base}_{d,\tau,h,t} \cdot \eta^{\text{coll}}_{d,\tau,t}$$


where $\eta^{\text{coll}}_{d,\tau,t} = \text{clip}(\eta_{0,\tau} \cdot (A_{\text{cap},t} / A_{\text{cap},0})^{\gamma_{\text{cap}}},\; 0.40,\; 0.98)$ optionally responds to `statecap` administrative capacity $A$ (default $\gamma_{\text{cap}} = 0$ if standalone).

---

### 2. Grants from the Kingdom

Grants are **intra-`gov` transfers** (`D_central -= G_tot`, `C_lb[d, tau] += G[d, tau]`). They do not alter the 7×10 ledger directly; they change economic flows only when local bodies spend them.

#### Three Grant Streams

1. **Act 12 Land-Revenue Grant (Basic Tax Grant — Statutory):**
* **Formula:** A statutory share `lb.btg_share` (default **0.75**, matching the classic Kerala Basic Tax Grant where 75% of net land revenue went to panchayats and 25% to a Rural Pool for poorer panchayats; or total **0.80** of net `a_land`) of the Kingdom's collected land revenue `coll_land_t`.


* **Division Split:** Split into an **origin component** (`1 - lb.btg_equal_share`, default 0.70, proportional to each division's land-revenue base) and an **equalisation / rural-pool component** (`lb.btg_equal_share`, default 0.30, allocated inversely to per-capita own revenue across rural panchayats—directing extra support to Malabar/Canara rural panchayats where land-cess/house-tax bases were thinner).
* **Payout:** Credited monthly in arrears from realised `coll_land_{t-1}`.


2. **Purpose (Specific) Grants (Budget-Indexed):**
* Covers earmarked recurring responsibilities devolved under the 1958–59 Act and municipal grants: local road maintenance, primary school maintenance/grants, municipal DA/establishment grant, and rural sanitation/water.
* **Formula:** Anchored to the carved-out 1961 baseline $G^{\text{purp}}_{d,\tau,0}$, indexed exactly like Kingdom `transfers` and `G_purch`:



$$G^{\text{purp},*}_{d,\tau,t} = G^{\text{purp}}_{d,\tau,0} \cdot \text{lb.purp\_mult}_t \cdot \left(\frac{\text{CPI}_t}{\text{CPI}_0}\right)^{\text{budget.indexation}} \cdot \text{budget\_factor}_t \cdot \text{pop\_idx}_{d,\tau,t}$$



(For municipalities, `urban.muni_transfer` can be wired as an additive policy uplift on $G^{\text{purp}}_{d,\text{muni},t}$.)




3. **Matching Capital Grants (Co-Financed Local Works):**
* Kingdom matches local bodies' own capital-works outlay (out of surplus own revenue or approved loans) at match rate `lb.match_rate` (default **0.50**, i.e., 1:1 matching; higher for backward divisions if desired), capped by a Kingdom annual ceiling $G^{\text{match\_cap}}_t$ (indexed to `Plan0 * px * budget_factor * plan.scale`):



$$G^{\text{match}}_{d,\tau,t} = \min\!\left(\text{lb.match\_rate}_t \cdot \text{OwnCapex}_{d,\tau,t},\; \text{share}_{d,\tau} \cdot G^{\text{match\_cap}}_t\right)$$





#### Response to the Kingdom's Budget & Fiscal Stress

During the Kingdom's July budget and monthly cash management, grants follow a **two-tier statutory priority**:

* **Automatic budget transmission:**
* **Act 12 Land-Revenue Grant** responds *automatically* to `tax.land.rs_per_acre`, agricultural output (sectors 0–1), and `tax_mult` because it is a fixed share of realised `coll_land`. A Parliament decision to reduce `lb.btg_share` or freeze land tax cuts local revenue immediately.
* **Purpose & Matching Grants** track `budget_factor` (`budget.real_growth`) and `CPI^budget.indexation`.


* **Kingdom fiscal-squeeze throttle ($\phi^{\text{squeeze}}_t \in [0, 1]$):**
When the Kingdom runs a deficit above `budget.deficit_target_gdp` or when central Treasury deposits $D^{\text{central}}_t$ drop below `lb.central_cash_floor_months` (default 1.0 month of central outflows), the Kingdom cuts grants in strict legal order:
1. **Matching grants** cut first (up to `lb.squeeze_cut_max`, default 50% cut).
2. **Purpose grants** cut second (pro-rata if central cash remains below floor).
3. **Act 12 statutory grant & MVTC** are **protected** (paid in full unless `lb.btg_share` is explicitly changed by legislation or central cash is exhausted—if delayed, booked as an intra-`gov` payable cleared as soon as cash recovers).



---

### 3. Local Spending: Functions, Demand Wiring, and Payroll

Each division-tier bucket $(d, \tau)$ allocates its spendable envelope across **five functional heads**: **roads, water, schools, sanitation, markets**.

#### Functional Budget Shares (1961 Baseline Estimates)

| Function | Panchayat Share ($\tau=\text{pan}$) | Municipality Share ($\tau=\text{muni}$) | Wage vs. Purchase Split ($w_f / (1-w_f)$) | Goods / Recipes Mapping (`goods.toml`)

 |
| --- | --- | --- | --- | --- |
| **1. Roads** (village roads, culverts, town streets) | 0.40 | 0.25 | 0.30 / 0.70 | `construction_utilities` (rural/urban roads), `bricks_tiles_glass`, `timber_bamboo` |
| **2. Water** (wells, tanks, piped municipal supply) | 0.18 | 0.22 | 0.25 / 0.75 | `construction_utilities`, `electricity_dom` (pumping), `bricks_tiles_glass` / pipes |
| **3. Schools** (panchayat/muni school upkeep, furniture, local staff) | 0.18 | 0.12 | 0.65 / 0.35 | `plywood_paper_furn` (furniture/books), `housing_rural_trad` / maintenance |
| **4. Sanitation** (drains, conservancy, street lighting, public health) | 0.12 | 0.28 | 0.70 / 0.30 | `electricity_dom` (streetlights), `svc_personal_repair`, `processed_food_spices` / chemicals proxy |
| **5. Markets** (shandies, bus/cart stands, slaughterhouses, town halls) | 0.12 | 0.13 | 0.35 / 0.65 | `construction_utilities`, `housing_urban_pucca`, `svc_trade_retail` (local upkeep) |
| **Sum** | **1.00** | **1.00** | — | — |

* **1961 Census Review & Urban Upgrade Effect:** As `muni_pop_share[d]` increases (e.g., census towns upgraded to municipalities under the 1961 review), division $d$'s effective spending automatically shifts toward municipal sanitation, piped water, and urban markets—and its own-tax yield rises from panchayat rates (6% ARV) to municipal rates (15% ARV).

#### How Spending Enters Demand and Payroll

1. **Goods Market Demand (`G_purch_lb`):**
Local non-wage purchases $P^{\text{lb}}_{d,\tau,f,t}$ map through a fixed functional-to-good matrix $M_{f,g}$ (rows summing to 1.0) into a vector of nominal government purchases by good $\mathbf{G}^{\text{lb}}_t$:

$$G^{\text{lb}}_{g,t} = \sum_{d,\tau,f} M_{f,g} \cdot P^{\text{lb}}_{d,\tau,f,t}$$



These are added directly to the Kingdom's final government purchase vector (`G_purch_total = G_purch_central + G_purch_lb`) before market clearing, and posted as `gov -> firm` (`lb:purchase`) on the 7×10 ledger. In `econ-spatial`, $P^{\text{lb}}_{d,\tau,f,t}$ enters division $d$'s local demand directly (feeding local construction and trade clusters).


2. **Payroll & Household Income (`W_lb`):**
Local bodies employ their own establishment (panchayat executive officers/bill collectors, municipal conservancy/scavenging staff, waterworks operators, market overseers, and residual local-body school staff not absorbed by the state Education Department):
* **Wages:** Local base wages follow the Kingdom's `pay_idx` DA stair scaled by `lb.wage_ratio` (historically ~0.75 of equivalent central cadre pay).


* **No double-count with `payroll_core`:** `payroll_core` owns the six central cadres. Local wages $W^{\text{lb}}_{d,\tau,t}$ are computed separately, summed into consolidated public wages (`W_pub_total = W_pub_central + sum(W_lb)`), posted as `gov -> hh` (`lb:wage`), and credited specifically to **division $d$ × settlement $\tau$** household cells (`labourer`/`worker` for sanitation/roads; `middle` for clerical/local school staff).


* **Sector 11 (`public_admin_edu_health`) output & employment:** Total public employment index reads `(E_central + sum(E_lb)) / (E_central0 + sum(E_lb0))` so a local hiring freeze or expansion shows up cleanly in divisional employment and GDP.



---

### 4. Borrowing and the Anti-Deficit Rule

Modeled directly on the *Travancore-Cochin Local Authorities Loans Act (1951)*, *Madras Local Authorities Loans Act (1914)*, and the unified *Kerala Local Authorities Loans Act (1963)* & *1965 Rules*:

#### Who Local Bodies May Borrow From

1. **Kingdom Treasury Loans (Primary — Default ON for capital works):**
* Local bodies may borrow from the Kingdom Treasury **solely for capital/remunerative works** (markets, bus stands, piped water, town drains)—never for current wages or O&M.
* **Accounting:** Intra-`gov` transfer (`D_central -= L_new`, `C_lb += L_new`, `debt_treasury += L_new`). Interest (`lb.loan_rate`, default **5.5%/yr**, ~150 bps over 4% Bank Rate) and principal amortisation (`lb.loan_term_months`, default **180 months** = 15 years) flow back `C_lb -> D_central`. **Zero net effect on the 7×10 ledger.**




2. **Sanctioned External / Bank Loans (Secondary — Default OFF, `lb.bank_borrow_on = 0`):**
* Under Section 3 & 9 of the Loans Act, borrowing from commercial banks or public debentures requires explicit Kingdom Government sanction and guarantee.
* When enabled (e.g., for major Grade-I municipalities), loans post as `bank -> gov` under `gov_debt_dom` (or bank loans to `gov`) inside the existing 7×10 ledger and are subject to `finance.rs` bank credit ceilings.





#### Hard No-Deficit & Solvency Rules

* **Balanced Current Budget Rule:** Every month, planned current spending (wages + O&M + debt service) is strictly bounded by current resources:

$$W^{\text{lb}}_{d,\tau,t} + \text{OM}^{\text{lb}}_{d,\tau,t} + \text{DS}_{d,\tau,t} \le \text{Rev}^{\text{own}}_{d,\tau,t} + G^{\text{btg}}_{d,\tau,t} + G^{\text{mvtc}}_{d,\tau,t} + G^{\text{purp}}_{d,\tau,t} + \max(0,\; C^{\text{lb}}_{d,\tau,t-1} - C^{\min}_{d,\tau})$$



where $C^{\min}_{d,\tau} = \text{lb.cash\_floor\_months} \cdot \text{Outflow}^{\text{avg}}_{d,\tau}$ (default **1.0 month** working float).
* **Zero-Overdraft PD Cash Gate (Automatic Expenditure Throttle):**
Local bodies cannot overdraw their Treasury PD account ($C^{\text{lb}}_{d,\tau,t} \ge 0$ is a hard invariant). If available cash $C^{\text{avail}} = C^{\text{lb}}_{t-1} + \text{Inflows}_t - \text{DS}_t$ falls short of planned spending, cuts execute in strict priority order:
1. **Cut local capital works** (and associated matching-grant draw) down to 0.
2. **Cut non-wage O&M purchases** down to `lb.om_min_share` (default 0.25 of planned O&M, then 0 if still short).
3. **Freeze local hiring** (attrition reduces headcount; no new posts filled while $C^{\text{lb}} < C^{\min}$).
4. **Last resort (cash exhaustion):** Cap cash wage payout at $C^{\text{avail}}$, booking the shortfall to `wage_arrears` (cleared ahead of new capex/O&M once inflows resume).


* **Borrowing Ceiling & Attachment Remedy:**
* New borrowing is blocked if annualised debt service exceeds `lb.ds_cap_share` (default **0.15**, i.e., 15% of trailing 12-month own revenue + statutory grants) or if total debt exceeds `lb.debt_rev_cap` (default **1.5×** annual own revenue).
* **Statutory Attachment (Loans Act s.4):** If a local body misses a Treasury loan instalment, the engine automatically intercepts the overdue amount (+ 7.5% penalty interest) from its next monthly Act 12 / MVTC grant transfer before crediting `cash_pd`.



---

### 5. Cutover Neutrality (`1961-12` → `1962`)

Following the `FiscalReclassifier` cutover invariant, turning `lb.on = 1` at 1961 statutory rates must leave **every consolidated 1962 macro aggregate and 7×10 balance sheet cell unchanged**.

At `calibrate()` on the `1961-12` exported state (with baseline local own revenue $R^{\text{lb}}_0$, baseline grants $G^{\text{lb}}_0 = G^{\text{btg}}_0 + G^{\text{mvtc}}_0 + G^{\text{purp}}_0 + G^{\text{match}}_0$, baseline local wages $W^{\text{lb}}_0$, baseline local purchases $P^{\text{lb}}_0$, and initial PD float $C^{\text{lb}}_0$, satisfying $W^{\text{lb}}_0 + P^{\text{lb}}_0 = R^{\text{lb}}_0 + G^{\text{lb}}_0$):

1. **Carve Out the 1961 Grant Head from the Kingdom Budget:**
* Subtract $G^{\text{btg}}_0 + G^{\text{mvtc}}_0 + G^{\text{purp}}_0$ from Kingdom baseline `transfers` (`T0`) and/or `G_purch0`, and subtract $G^{\text{match}}_0$ from Kingdom `Plan0` (specifically the exact heads where the 1961 consolidated budget recorded local-body grants):

$$T^{\text{central}}_0 = T^{\text{legacy}}_0 - G^{\text{curr\_lb}}_0, \qquad \text{Plan}^{\text{central}}_0 = \text{Plan}^{\text{legacy}}_0 - G^{\text{match}}_0$$


* Because grants are now intra-`gov` transfers spent by local bodies as $W^{\text{lb}}$ and $P^{\text{lb}}$, **consolidated government spending does not jump**.


2. **Carve Out 1961 Local Wages & Purchases from Central Envelopes:**
* To preserve exact wage vs. purchase composition at $t=0$:

$$W^{\text{pub,central}}_0 = W^{\text{pub,legacy}}_0 - W^{\text{lb}}_0, \qquad G^{\text{purch,central}}_0 = G^{\text{purch,legacy}}_0 - P^{\text{lb}}_0$$



*(Wait: note the exact double-entry check! In the 1961 legacy budget, total external gov outflow was $W^{\text{legacy}}_0 + G^{\text{purch,legacy}}_0 + T^{\text{legacy}}_0 + \text{Plan}^{\text{legacy}}_0$. Local bodies' external spending is $W^{\text{lb}}_0 + P^{\text{lb}}_0 = G^{\text{lb}}_0 + R^{\text{lb}}_0$. Therefore, we subtract $W^{\text{lb}}_0$ from $W^{\text{pub,legacy}}_0$, subtract the grant-funded purchase component $G^{\text{lb}}_0 - W^{\text{lb}}_0$ from $T^{\text{legacy}}_0 / G^{\text{purch,legacy}}_0 / \text{Plan}^{\text{legacy}}_0$, and offset the own-revenue-funded spending $R^{\text{lb}}_0$ against the carved-out `fiscal` baseline tax/purchase heads as below!)*
* Cleanest exact identity (zero residual):
* **Revenue side:** Carve $R^{\text{lb}}_0$ out of `fiscal` baseline revenue heads at calibration ($\kappa_{\text{other}}$ reduced for house/ent/veh fees; `tax_pit` base share adjusted for profession tax; $\kappa_{\text{land}}$ adjusted for land cess) so consolidated `gov` revenue at $t=0$ is:

$$\text{Rev}^{\text{central}}_0 + R^{\text{lb}}_0 = \text{Rev}^{\text{legacy}}_0$$



and household cell disposable income $Y^d_{i,0}$ is unchanged.
* **Expenditure side:** Carve $W^{\text{lb}}_0$ out of $W^{\text{pub,legacy}}_0$ (adjusting `payroll.staff0` / `W_pub0` only by the local-body establishment share) and carve $P^{\text{lb}}_0$ out of $G^{\text{purch,legacy}}_0 + T^{\text{legacy}}_0 + \text{Plan}^{\text{legacy}}_0$ (splitting the grant head $G^{\text{lb}}_0$ first out of `transfers`/`Plan`, and the remainder out of `G_purch0`) so:

$$W^{\text{central}}_0 + W^{\text{lb}}_0 = W^{\text{legacy}}_0, \qquad G^{\text{purch,central}}_0 + P^{\text{lb}}_0 + T^{\text{central}}_0 + \text{Plan}^{\text{central}}_0 = G^{\text{purch,legacy}}_0 + T^{\text{legacy}}_0 + \text{Plan}^{\text{legacy}}_0$$


* **Good-vector & cell-vector neutrality:** At $t=0$, adjust the central `G_purch_central` goods weights so `G_purch_central_g0 + G_purch_lb_g0 == G_purch_legacy_g0` for every good $g$, and calibrate each $\kappa_{d,\tau,h}$ so $R^{\text{lb}}_{d,\tau,0} + G^{\text{lb}}_{d,\tau,0} = W^{\text{lb}}_{d,\tau,0} + P^{\text{lb}}_{d,\tau,0}$ (zero initial surplus/deficit).




3. **Carve Out Initial PD Cash Float:**
* Set $C^{\text{lb}}_{d,\tau,0} = \text{lb.cash\_floor\_months} \cdot (W^{\text{lb}}_{d,\tau,0} + P^{\text{lb}}_{d,\tau,0})$ and $D^{\text{central}}_0 = D_{\text{gov},0} - F^{\text{slide}}_0 - \sum C^{\text{lb}}_{d,\tau,0}$. Opening `gov` deposits in the 7×10 ledger are bit-identical.


4. **Kingdom Deficit Rule Alignment:**
* The Kingdom's July fiscal rule (`budget.deficit_target_gdp`) reads **consolidated** `gov` revenue and spending (or central + net grants, which equals consolidated when local bodies run balanced budgets), so `tax_mult` in July 1962 takes the exact same step as when `lb.on = 0`.





---

### 6. Levers and Verification Tests

#### Policy & Calibration Levers (`config/local_gov.toml` / `core_v3.yaml`)

| Lever Name | Unit | Default | Range | Tier | Purpose |
| --- | --- | --- | --- | --- | --- |
| `lb.on` | switch (0/1) | `1` | `0..1` | policy | Master switch; `0` reverts to consolidated `fiscal` path |
| `lb.house_tax_pan` | share of ARV | `0.06` | `0.00..0.15` | policy | Panchayat building/house tax statutory rate |
| `lb.house_tax_muni` | share of ARV | `0.15` | `0.05..0.30` | policy | Municipal property tax statutory rate (incl. cesses) |
| `lb.prof_tax_rate` | share of non-farm inc | `0.006` | `0.00..0.02` | policy | Effective profession tax rate (capped at Rs 250/yr eq.) |
| `lb.land_cess_mult` | × basic land tax | `0.10` | `0.00..0.50` | policy | Panchayat land cess surcharge on Kingdom land tax |
| `lb.ent_tax_rate` | share of ticket | `0.20` | `0.00..0.40` | policy | Entertainment tax rate (aliased to `culture.ent_tax`) |
| `lb.mvtc_share` | share of MVT pool | `0.20` | `0.00..0.50` | policy | Vehicle-tax compensation share remitted to local bodies |
| `lb.btg_share` | share of land rev | `0.75` | `0.00..1.00` | policy | Act 12 Basic Tax Grant share of Kingdom land revenue |
| `lb.btg_equal_share` | share of BTG | `0.30` | `0.00..1.00` | policy | Share of Act 12 grant routed via rural equalisation pool |
| `lb.purp_mult` | multiplier | `1.00` | `0.00..2.50` | policy | Discretionary multiplier on Kingdom purpose grants |
| `lb.match_rate` | ratio | `0.50` | `0.00..1.00` | policy | Kingdom matching ratio on local capital works |
| `lb.match_cap_share` | share of Plan | `0.04` | `0.00..0.20` | policy | Annual ceiling on Kingdom matching grants as share of `Plan` |
| `lb.squeeze_cut_max` | share | `0.50` | `0.00..1.00` | policy | Max discretionary grant cut during Kingdom cash/deficit squeeze |
| `lb.coll_eff_pan` | share | `0.75` | `0.40..0.98` | calibration | Panchayat tax collection efficiency (1 − arrears rate) |
| `lb.coll_eff_muni` | share | `0.85` | `0.50..0.98` | calibration | Municipal tax collection efficiency |
| `lb.cash_floor_months` | months of spend | `1.0` | `0.25..3.0` | calibration | Target PD cash buffer before expenditure throttle engages |
| `lb.loan_rate` | annual rate | `0.055` | `0.03..0.12` | policy | Interest rate on Kingdom Treasury loans to local bodies |
| `lb.loan_term_months` | months | `180` | `60..360` | policy | Amortisation term for Treasury capital loans |
| `lb.ds_cap_share` | share of rev | `0.15` | `0.00..0.35` | policy | Hard debt-service ceiling as share of own rev + statutory grants |
| `lb.bank_borrow_on` | switch (0/1) | `0` | `0..1` | policy | Permit Government-sanctioned bank borrowing by municipalities |
| `lb.muni_pop_share` | `[f64; 4]` share | `[0.16, 0.21, 0.13, 0.17]` | `0.00..0.95` | calibration | Dated division municipal pop shares (1961 census review anchor) |

#### Required Automated Rust Tests (`cargo test -p kerala_econ local_gov`)

1. **`test_lb_ledger_closure_7x10` (Ledger Closure & PD Sub-Treasury Identity):**
* Run 24 months (1962–63) with `lb.on = 1`, active Act 12 grants, matching grants, and a simulated Treasury capital loan in month 6.
* Assert **every month**:
* All 10 instrument columns of the 7×10 ledger sum to `0.0` within `1e-9` (I-1).
* All 7 institution rows satisfy Stock–Flow consistency `ΔNetFinAssets == NetLending` within `1e-9` (I-2).
* Sub-treasury identity holds: `(gov_deposits - (gov_central_cash + slide_fund + sum(lb.cash_pd))).abs() < 1e-9`.
* No local bucket ever has negative cash: `lb.cash_pd >= -1e-12` for all `(d, tau)`.
* An intra-`gov` grant transfer or Treasury loan changes `gov` net financial assets by exactly `0.0`.




2. **`test_lb_cutover_neutrality_1962` (Cutover Neutrality):**
* Run two 12-month simulations from `1961-12` through `1962-12` with all 1961 statutory rates unchanged: Run A (`lb.on = 0`) and Run B (`lb.on = 1`).
* Assert for `1962-01` (first month) and for full-year `1962` totals:
* `|GDP_B - GDP_A| / GDP_A < 1e-7`
* `|CPI_B - CPI_A| / CPI_A < 1e-7`
* `|GovRevTotal_B - GovRevTotal_A| < 1e-6` and `|GovSpendTotal_B - GovSpendTotal_A| < 1e-6`
* `|W_pub_total_B - W_pub_total_A| < 1e-6` and `|G_purch_total_B - G_purch_total_A| < 1e-6`
* Every cell of the 7×10 ledger at `1962-01` matches within `1e-6`.




3. **`test_lb_grant_cut_reaches_local_spending` (Fiscal Transmission & No-Deficit Throttle):**
* Run baseline (`lb.btg_share = 0.75`, `lb.purp_mult = 1.0`) vs. austerity shock at `1962-07` (`lb.btg_share = 0.25`, `lb.purp_mult = 0.50`) for 18 months.
* Assert:
* Kingdom grant outflow drops immediately in `1962-07`.
* Once `cash_pd` hits `cash_floor`, the no-deficit throttle fires: local capital works drop first, followed by O&M purchases in roads/water/markets (`G_purch_lb_shock < G_purch_lb_base` strictly in every division).
* Divisional demand in `construction_utilities` and local-body payroll/household income in rural panchayat-heavy divisions (Malabar, Travancore) fall relative to baseline.
* `lb.cash_pd >= 0.0` holds throughout the shock and the 7×10 ledger remains closed to `1e-9`.




4. **`test_lb_loan_attachment_and_census_upgrade` (Statutory Safeguards & Canon Hooks):**
* Force a local revenue drop while a Treasury loan is active: assert overdue debt service is automatically deducted from the next month's Act 12 grant (Section 4 attachment) and new borrowing is blocked while `DS / rev > lb.ds_cap_share`.
* Bump `lb.muni_pop_share[2]` (Malabar census-town upgrade) by `+0.05`: assert own house-tax yield rises and division spending shifts monotonically from roads toward sanitation and water without breaking ledger closure.