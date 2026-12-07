Industrial agglomeration is implemented as an optional module (`econ-cluster`, gated by `cluster.on: bool`) that sits between `econ-spatial`, `econ-firms`, and `econ-prod`. When `cluster.on == false`, all hooks are no-ops and the engine falls back to existing placement and productivity paths.

---

## 1. Core Rust State & Execution Order

Store cluster state alongside `SpatialState` so it reads `recipe_taluk_share[r][z]` (rows summing to 1.0), the all-pairs shortest-path travel matrix `tau[z][j]`, taluk wages, division labour pools, electrification, and port nodes directly.

```rust
pub const N_TALUKS: usize = 104;

pub struct ClusterConfig {
    pub on: bool,                         // false => bit-identical to baseline
    pub ubiquitous_goods: HashSet<GoodId>,// excluded from I-O relatedness
    pub params: ClusterParams,            // all named defaults (Section 8)
}

/// Precomputed at startup from recipes.toml + goods.toml + sol_consumption.toml
pub struct RelatednessTables {
    pub rel: Vec<Vec<f64>>,               // R[r][q] in [0, 1], R[r][r] = 1.0
    pub upstream: Vec<Vec<f64>>,          // V_up[r][q]: direct input cost share of q's output in r
    pub cluster_eligible: Vec<bool>,      // true for industrial/mfg recipes; false for farms/services
    pub mat_input_share: Vec<f64>,        // non-ubiquitous material share a_mat[r]
    pub port_sensitivity: Vec<f64>,       // x_port[r] in [0, 1.5]
    pub pioneer_k: Vec<f64>,              // reference single-plant capacity K_ref[r]
}

/// Mutable monthly state
pub struct ClusterState {
    pub mature_mass: Vec<[f64; N_TALUKS]>,      // M_mat[r][z]: lagged Marshallian mass
    pub base_mass: Vec<[f64; N_TALUKS]>,        // M_base[r][z]: cutover baseline for zero-jump init
    pub capability: Vec<[f64; N_TALUKS]>,       // E[r][z]: accumulated related plant-years (starter)
    pub loc_tfp_recipe: Vec<f64>,               // A_loc[r]: statewide capacity-weighted multiplier
    pub estates: Vec<EstateInstance>,           // active/under-construction industrial estates
    pub designations: Vec<ClusterDesignation>,  // Plan-halt cluster zones
    pub tax_holidays: Vec<SiteTaxHoliday>,      // site-specific Pioneer holidays
    pub supp_progs: Vec<SupplierProgramme>,     // toolroom/testing/vendor programmes
    pub anchor_bonus: HashMap<(RecipeId, TalukId), f64>, // decaying SOE anchor pull
}

```

**Monthly step order (inside the main tick):**

1. **Estate & programme construction step:** advance estate WIP cohorts; post CapEx/O&M to `G_purch`; update available shed capacity $L^{\text{estate}}_{z,t}$ and estate power/water readiness.
2. **Spatial mass & maturation step:** compute $K_{r,z,t} = K_{r,t}\, s_{r,z,t}$, current related mass $M_{r,z,t}$, upstream supplier mass $S^{\text{sup}}_{r,z,t}$, industrial land pressure $u^{\text{land}}_{z,t}$, congestion $C^{\text{ind}}_{z,t}$, lagged $M^{\text{mat}}_{r,z,t}$, and starter capability stock $E_{r,z,t}$.
3. **Productivity step (before `econ-prod`):** compute $\ln A^{\text{loc}}_{r,z,t}$ and aggregate $A^{\text{loc}}_{r,t}$ into recipe unit cost / TFP.
4. **Plant placement step (inside `econ-firms`):** when a new plant or expansion order is approved (without a hard-coded `SpawnCompany` taluk), evaluate the conditional logit $P_{r,z,t}$, assign `taluk_id` (or fractional split for pooled capacity) on the WIP cohort, apply starter/estate discounts to effective ICOR and `build_months`, and update `recipe_taluk_share[r]` by exact capacity weighting on commissioning:



$$s'_{r,z} = \frac{K_{r,\text{old}}\,s_{r,z} + \Delta K_r\, p_{r,z}}{K_{r,\text{old}} + \Delta K_r}$$



where $p_{r,z} = \mathbb{I}[z = z^*]$ for a discrete plant or $p_{r,z} = P_{r,z,t}$ for pooled non-company expansion.

---

## 2. Automatic Recipe-to-Recipe Relatedness Matrix

Build $R_{r,q}$ once at startup from `recipes.toml`, `goods.toml`, and `sol_consumption.toml` with zero hand-entered pairs, following the three Marshallian channels operationalised by Ellison, Glaeser & Kerr (2010): input-output linkages, labour pooling, and shared customer/technology bases.

**Step 1 — Ubiquitous good filter.** Exclude general utilities and overheads from I-O similarity (`cluster.ubiquitous_goods` = `electricity_ind`, `electricity_dom`, `industrial_water`, `freight_logistics`, `port_handling`, `refined_fuels`, `svc_banking_insur`, `svc_housing_rent`, `svc_trade_retail`, `telecom_bandwidth`) so unrelated factories do not appear linked merely by buying power and trucking. Let $\mathcal{G}_{\text{spec}}$ be all remaining goods. For each recipe $r$, form its non-ubiquitous input cost-share vector $\mathbf{a}_r$ (combining `leontief_inputs` and base-price expected shares of `ces_groups`).

**Step 2 — Four bounded $[0,1]$ linkage matrices:**

1. **Direct vertical linkage (supplier $\leftrightarrow$ buyer):**

$$V^{\text{up}}_{r,q} = \min\!\left(1.0,\; \sum_{g \in \mathcal{G}_{\text{spec}}} a_{g,r}\,\mathbb{I}[q \text{ outputs } g \text{ as main or by-product}]\right)$$


$$R^{\text{io}}_{r,q} = \max\!\left(V^{\text{up}}_{r,q},\; V^{\text{up}}_{q,r}\right)$$



Using $\max$ follows Ellison, Glaeser & Kerr (2010); keeping the directional matrix $V^{\text{up}}_{r,q}$ separately lets the location logit measure upstream vendor access over road/rail travel hours.
2. **Shared-input similarity (common feedstocks/parts):** cosine similarity of non-ubiquitous input vectors:

$$R^{\text{in}}_{r,q} = \frac{\sum_{g \in \mathcal{G}_{\text{spec}}} a_{g,r}\, a_{g,q}}{\|\mathbf{a}_r\|_2\,\|\mathbf{a}_q\|_2 + \epsilon}$$



This automatically links `rubber_tyre_plant` and `medical_latex_gloves` (raw rubber + chemicals) or `pharma_formulation` and `petrochem_plastics` (chemical feedstocks).


3. **Shared-buyer similarity (common downstream markets):** for each recipe $r$ outputting good $g = \text{out}(r)$, construct a downstream buyer profile vector $\mathbf{b}_r$ whose entries are: (i) $a_{g,k}$ for every consuming recipe $k \in \{1,\dots,R\}$, plus (ii) the good's base weight in each household need category (`sol_consumption.toml`) and its export indicator `exportable`. Then:



$$R^{\text{buy}}_{r,q} = \frac{\mathbf{b}_r \cdot \mathbf{b}_q}{\|\mathbf{b}_r\|_2\,\|\mathbf{b}_q\|_2 + \epsilon}$$



This automatically clusters Thrissur-style medical lines (`medical_latex_gloves`, syringes, surgical instruments, `pharma_formulation`) because they share `private_hospitals` (`svc_health_private`) and medical-export buyers even when raw materials differ (latex vs plastic vs steel).


4. **Shared-skill similarity (labour pooling):** truncated Pearson correlation across the 12 occupational divisions (`D0..D11`) in `labour_mix`:



$$R^{\text{lab}}_{r,q} = \max\!\left(0.0,\; \text{corr}(\boldsymbol{\ell}_r,\, \boldsymbol{\ell}_q)\right)$$



Using demeaned correlation rather than raw cosine prevents recipes that merely share generic `D1` (elementary) or `D11` (managers) from registering spurious relatedness, while scoring pairs heavy in `D10` (engineers) and `D4` (precision craft) above $0.80$.

**Step 3 — Composite matrix with noise floor and off-diagonal cap:**


$$R_{r,r} = 1.0, \qquad R^{\text{raw}}_{r,q} = w_{\text{io}} R^{\text{io}}_{r,q} + w_{\text{lab}} R^{\text{lab}}_{r,q} + w_{\text{in}} R^{\text{in}}_{r,q} + w_{\text{buy}} R^{\text{buy}}_{r,q}$$

$$R_{r,q} = \begin{cases} 0 & \text{if } R^{\text{raw}}_{r,q} < r_{\text{floor}} \\ \min(r_{\text{off\_cap}},\; R^{\text{raw}}_{r,q}) & \text{otherwise} \end{cases} \quad (r \neq q)$$


Defaults: $w_{\text{io}} = 0.35$, $w_{\text{lab}} = 0.35$, $w_{\text{in}} = 0.15$, $w_{\text{buy}} = 0.15$ (weighting direct I-O and labour pooling highest, per Ellison, Glaeser & Kerr 2010), $r_{\text{floor}} = 0.10$ `[ESTIMATE]`, $r_{\text{off\_cap}} = 0.85$ `[ESTIMATE]`. Store as sparse CSR/adjacency lists per recipe for fast monthly loops over 104 taluks.

---

## 3. Where a New Plant Goes: Conditional Logit Location Choice

For every `cluster_eligible` recipe $r$, compute two distance-decayed spatial stocks at taluk $z$ using the all-pairs shortest-path travel-time matrix $\tau_{z,j}$ (hours):

* **Related-plant Marshallian mass (local labour & knowledge radius):**

$$M_{r,z,t} = \sum_{j=1}^{Z} e^{-\lambda_{\text{loc}}\,\tau_{z,j}} \sum_{q=1}^{R} R_{r,q}\,\big(1 + \alpha^{\text{anc}}_{q,j,t}\big)\, K_{q,j,t}$$



With $\lambda_{\text{loc}} = 1.4\text{ hr}^{-1}$ (half-life $0.50\text{ hr}$; weight drops to $0.25$ at 1 hour and $0.06$ at 2 hours), matching empirical rapid spatial attenuation of localisation spillovers.
* **Upstream supplier accessibility (material trucking radius):**

$$S^{\text{sup}}_{r,z,t} = \sum_{j=1}^{Z} e^{-\lambda_{\text{sup}}\,\tau_{z,j}} \sum_{q=1}^{R} V^{\text{up}}_{r,q}\,\big(1 + \alpha^{\text{anc}}_{q,j,t}\big)\, K_{q,j,t}$$



With $\lambda_{\text{sup}} = 0.60\text{ hr}^{-1}$ `[ESTIMATE]` (half-life $1.15\text{ hr}$, reflecting intra-day lorry/rail supply corridors).

### Site Utility $U_{r,z,t}$ and Choice Probability $P_{r,z,t}$

$$U_{r,z,t} = \underbrace{\beta_{\text{pop}} \ln(\text{pop\_share}_z + \epsilon_p)}_{\text{spatial dartboard prior}} + \underbrace{\beta_{\text{loc}} \ln\!\left(1 + \frac{M_{r,z,t}}{K^{\text{ref}}_r}\right)}_{\text{related-plant pull}} + \underbrace{\beta_{\text{sup}}\, a^{\text{mat}}_r \ln\!\left(1 + \frac{S^{\text{sup}}_{r,z,t}}{K^{\text{ref}}_r}\right)}_{\text{upstream suppliers}} + \underbrace{\beta_{\text{skill}} \ln\!\left(\text{SkillPool}_{r,\text{div}(z),t}\right)}_{\text{division skilled labour}}$$

$$- \underbrace{\beta_w\, \ell^{\text{cost}}_r \ln\!\left(\frac{w_{z,t}}{\bar{w}_t}\right)}_{\text{taluk wage}} + \underbrace{\beta_{\text{pwr}}\, \phi^{\text{pwr}}_r \ln\!\left(\text{Elec}^{\text{eff}}_{z,t}\right)}_{\text{power availability}} + \underbrace{\beta_{\text{port}}\, x^{\text{port}}_r \ln\!\left(\text{PortAcc}_{z,t}\right)}_{\text{port access}}$$

$$- \underbrace{\beta_{\text{land}} \ln\!\left(\frac{p^{\text{ind}}_{z,t}}{\bar{p}^{\text{ind}}_t}\right) - \beta_{\text{cong}} \ln C^{\text{ind}}_{z,t}}_{\text{anti-collapse dispersion}} + \underbrace{\beta_{\text{start}}\,\sigma_{r,z,t}}_{\text{starter effect}} + \underbrace{\text{PolBonus}_{r,z,t}}_{\text{policy levers}}$$

$$P_{r,z,t} = \frac{\exp\!\big(\mu_{\text{loc}}(U_{r,z,t} - U^{\max}_{r,t})\big)}{\sum_{j=1}^Z \exp\!\big(\mu_{\text{loc}}(U_{r,j,t} - U^{\max}_{r,t})\big)}$$

**Component definitions:**

* **Spatial prior ($\beta_{\text{pop}} = 1.0$):** when all spatial disparities, clusters, and policies are neutral, $P_{r,z} = \text{pop\_share}_z$ identically, giving a clean baseline.
* **Division skilled labour:** $\text{SkillPool}_{r,d,t} = \max\!\big(0.1,\; \sum_{k \in \text{Skilled}} \tilde{\ell}_{k,r}\, (L_{d,k,t} / \bar{L}_{k,t})\big)$, where $\text{Skilled} = \{D4, D5, D8, D10\}$ (`craft/mech`, `operators`, `health/ed`, `engineers/IT`) and $\tilde{\ell}_{k,r}$ is normalized over skilled divisions (defaults to $1.0$ if recipe has zero skilled share).


* **Power availability:** $\text{Elec}^{\text{eff}}_{z,t} = \text{clip}\big(\max(\text{elec}_{z,t},\; \text{estate\_elec}_{z,t}),\; 0.05,\; 1.0\big)$, weighted by $\phi^{\text{pwr}}_r = 0.4 + 4.0\, a_{\text{elec},r}$ so power-intensive chemicals/electronics penalize unelectrified taluks heavily unless an industrial estate supplies a dedicated HT substation.
* **Port access:** $\text{PortAcc}_{z,t} = \max\!\big(0.05,\; \sum_{p \in \text{Ports}} w^{\text{eff}}_{p,t}\, e^{-\lambda_{\text{port}}\tau_{z,p}}\big)$, weighted by $x^{\text{port}}_r = \text{clip}(a_{\text{port},r}\cdot 10 + 0.6\,\text{cet\_share0}_r + 0.4\,\text{fx\_capex\_share}_r,\; 0,\; 1.5)$. Use $\lambda_{\text{port}} = 0.45\text{ hr}^{-1}$ `[ESTIMATE]` (half-life $1.5\text{ hr}$).
* **Discrete vs pooled placement:** For a company opening a discrete facility, draw $z^* \sim \text{Categorical}(P_{r,\cdot,t})$ with the engine's deterministic seeded RNG and record `taluk_id = Some(z*)` on the WIP cohort. For pooled non-company capacity growth, apply $P_{r,\cdot,t}$ directly to the capacity-weighted update of `recipe_taluk_share[r]`.

### Why Industry Cannot Collapse into One Taluk

Three explicit negative feedbacks bound cluster share in every taluk:

1. **Concave localisation pull ($\beta_{\text{loc}} = 0.75 < 1$):** marginal pull per added plant decays as $1/(K^{\text{ref}}_r + M_{r,z,t})$.
2. **Industrial land rent ($p^{\text{ind}}_{z,t}$):** track total manufacturing capacity in taluk $z$, $K^{\text{ind}}_{z,t} = \sum_{r \in \text{elig}} K_{r,z,t}$, against taluk industrial land capacity $L^{\text{ind\_cap}}_{z,t} = L^{\text{base}}_z + L^{\text{estate}}_{z,t}$ (where $L^{\text{base}}_z = \text{land\_scale}\cdot(\text{pop\_share}_z)^{0.7}\cdot(1 + 0.5\,\mathbb{I}[\text{urban\_pole}_z])$):

$$u^{\text{land}}_{z,t} = \frac{K^{\text{ind}}_{z,t}}{\max(L^{\text{ind\_cap}}_{z,t},\, \epsilon)}, \qquad p^{\text{ind}}_{z,t} = p^{\text{urb}}_{z,t}\cdot\left(1 + \zeta_{\text{ind}}\,(u^{\text{land}}_{z,t})^{\gamma_{\text{land}}}\right)$$



with $\zeta_{\text{ind}} = 0.80$, $\gamma_{\text{land}} = 2.0$, $\beta_{\text{land}} = 0.65$ `[ESTIMATE]` ($p^{\text{urb}}_{z,t} = 1.0$ if `urban.land.on == 0`).
3. **Industrial congestion kink ($C^{\text{ind}}_{z,t}$):** mirrors the engine's `urban` power-kink congestion:



$$C^{\text{ind}}_{z,t} = 1 + \kappa^{\text{ind}}_1 \left(\frac{K^{\text{ind}}_{z,t}}{K^{\text{cong\_cap}}_{z,t}}\right)^{\kappa^{\text{ind}}_2}$$



with $\kappa^{\text{ind}}_1 = 0.15$, $\kappa^{\text{ind}}_2 = 2.0$, $\beta_{\text{cong}} = 1.20$ `[ESTIMATE]`.

As $K^{\text{ind}}_{z,t}$ grows large in a single taluk, positive agglomeration scales at most as $(\beta_{\text{loc}} + \beta_{\text{sup}})\ln K \approx 1.20\ln K$, while dispersion penalties scale as $(\beta_{\text{land}}\gamma_{\text{land}} + \beta_{\text{cong}}\kappa^{\text{ind}}_2)\ln K \approx 3.70\ln K$ plus local wage pressure $-\beta_w \ell^{\text{cost}}_r \ln w_z$. Once core taluk land fills, new plants spill smoothly into adjacent taluks ($\tau_{z,j} \le 0.75\text{ hr}$) that still capture $e^{-1.4\tau} \approx 35\text{–}65\%$ of Marshallian mass without core congestion—reproducing real industrial corridors (e.g., Kalamassery $\to$ Aluva $\to$ Angamaly).

---

## 4. Cluster Productivity (Marshallian Localisation Effect)

### Empirical Anchor and Avoiding Double-Counting

Meta-analyses and structural estimates place manufacturing localisation elasticities (output or TFP with respect to own/related-industry density) at **0.02–0.08** (Henderson 1986: 0.02–0.11; Rosenthal & Strange 2004: 0.03–0.08; Melo, Graham & Noland 2009: mean 0.058 across urban/industry studies, lower for manufacturing than services; Combes & Gobillon 2015: 0.02–0.05 after sorting controls).

Because `urban` already models general **urbanisation** productivity from total non-farm employment and city density (`eps_s ln(E_i/Ebar) + eta_s ln(D_i/Dbar)`), `econ-cluster` must count **only related-recipe localisation** above cutover baseline, and keep the combined elasticity strictly within the empirical band.

### Maturation Lag & Functional Form

Marshallian labour pools, tacit shop-floor know-how, and reliable sub-vendors do not appear the month a factory roof goes up. Maintain a lagged mature cluster stock $M^{\text{mat}}_{r,z,t}$ initialized at $M^{\text{base}}_{r,z} = M_{r,z,0}$:


$$M^{\text{mat}}_{r,z,t} = (1 - \lambda^{\text{eff}}_{\text{mat},z,t})\, M^{\text{mat}}_{r,z,t-1} + \lambda^{\text{eff}}_{\text{mat},z,t}\, M_{r,z,t}$$


where $\lambda_{\text{mat}} = 0.025\text{ mo}^{-1}$ `[ESTIMATE]` (half-life $\approx 28\text{ months}$; reaches 80% of full spillover in ~5.3 years).

Localisation log-TFP at `(recipe r, taluk z)`:


$$\ln A^{\text{loc}}_{r,z,t} = \text{clip}\!\left(\varepsilon^{\text{loc}}_r\,(1 + \phi_{\text{supp}}\,\text{SuppProg}_{z,t})\,\ln\!\left(\frac{1 + M^{\text{mat}}_{r,z,t} / K^{\text{ref}}_r}{1 + M^{\text{base}}_{r,z} / K^{\text{ref}}_r}\right),\; -\text{loc\_floor},\; \text{loc\_cap}\right) - \gamma^{\text{cong}}_{\text{prod}}\ln C^{\text{ind}}_{z,t}$$

**Elasticity schedule $\varepsilon^{\text{loc}}_r$ by recipe technology class** (derived from `recipes.toml` skill/complexity class, no hand-coding per recipe):

| Recipe Class | Default $\varepsilon^{\text{loc}}_r$ | Basis |
| --- | --- | --- |
| Precision machinery, electronics, OSAT, surgical instruments, pharma | `0.065` | High tacit knowledge & specialized supplier sensitivity; upper half of 0.02–0.08 band |
| Light manufacturing (gloves, tyres, garments, transformers, fabricated metals) | `0.045` | Midpoint of manufacturing localisation studies (Henderson 1986; Combes & Gobillon 2015) |
| Heavy process / resource bulk (basic chemicals, fertilisers, cement, steel, aluminium) | `0.025` | Scale-driven internal economies dominate external spillovers; lower end of band |

* **Cap & floor:** `cluster.loc_cap = 0.22` (max $+24.6\%$ TFP from localisation alone, preventing runaway productivity) and `cluster.loc_floor = 0.05` `[ESTIMATE]`.
* **Zero-jump guarantee:** At cutover ($t = 0$), $M^{\text{mat}}_{r,z,0} = M^{\text{base}}_{r,z}$, so $\ln A^{\text{loc}}_{r,z,0} = 0$ and $A^{\text{loc}}_{r,0} = 1.000$.
* **Statewide recipe aggregation:**

$$A^{\text{loc}}_{r,t} = \sum_{z=1}^Z s_{r,z,t}\, \exp\!\left(\ln A^{\text{loc}}_{r,z,t}\right)$$



Multiply recipe $r$'s effective TFP in `econ-prod` by $A^{\text{loc}}_{r,t}$ (so higher $A^{\text{loc}}_{r,t}$ directly lowers conversion/labour unit cost `UC_r` and lifts export return against the hurdle).
* **Optional supplier-freight saving:** To avoid double-counting against $\varepsilon^{\text{loc}}_r$, keep material-input savings modest: scale recipe $r$'s `freight_logistics` input coefficient by $1 - \theta_{\text{frt}} \sum_z s_{r,z,t}\frac{S^{\text{sup}}_{r,z,t}}{S^{\text{sup}}_{r,z,t} + K^{\text{ref}}_r}$ with $\theta_{\text{frt}} = 0.20$ `[GUESS]` (at typical 4% freight cost share, this saves at most 0.8% of total unit cost).

---

## 5. Policy Levers Set at a Plan Halt

Every policy lever is inactive by default (`empty` lists in `ClusterState`) and activated by dated Plan-halt commands. All five levers combine cleanly into $\text{PolBonus}_{r,z,t}$ in the location logit and into firm hurdle/productivity hooks:

$$\text{PolBonus}_{r,z,t} = \beta_{\text{est}}\,\text{EstateAvail}_{z,t} + \beta_{\text{dfi}}\,\frac{\Delta h^{\text{dfi}}_{r,z,t}}{0.01} + \beta_{\tau}\,\Delta \tau^{\text{eff}}_{r,z,t}$$

| Policy Lever | 1960s Cost & Timing | Entry into Location Logit & Hurdle | Entry into Productivity / Capacity |
| --- | --- | --- | --- |
| **1. Industrial Estate** (`AddEstate { taluk, tier }`) | **Small** (25 sheds): Rs 35 lakh, 18 mo; **Medium** (60 sheds): Rs 75 lakh, 24 mo; **Major** (120 sheds, e.g., Kalamassery/Mangalore): Rs 140 lakh, 30 mo; O&M 3%/yr `[ESTIMATE]` | Adds $L^{\text{estate}}_{z,t}$ to taluk industrial land capacity; raises $\text{Elec}^{\text{eff}}_{z,t} \ge 0.92$; adds $+\beta_{\text{est}}\,\text{EstateAvail}_{z,t}$ ($\beta_{\text{est}} = 0.85$ `[ESTIMATE]`), where $\text{EstateAvail} = \text{clip}(1 - \text{occ}_{z,t}, 0, 1)^{0.5}$ so bonus fades to $0$ when sheds fill | Built sheds cut `build_months` by `estate_build_cut = 0.25` `[ESTIMATE]` and halve grid outage rationing inside estate capacity share |
| **2. Cluster Designation** (`DesignateCluster { taluks, recipe_group, dfi_cut_bps }`) | Fiscal cost = interest-rate subsidy paid by Treasury to DFI on disbursed cluster loans (mirrors `credit.export_rate`)

 | Lowers investment hurdle by $\Delta h^{\text{dfi}}_{r,z} = 0.025$ (250 bps) `[ESTIMATE]` and lifts DFI leverage cap $+0.15$, gated by available DFI budget (`dfi_avail_ratio`); adds $+\beta_{\text{dfi}}(\Delta h^{\text{dfi}}/0.01)$ with $\beta_{\text{dfi}} = 0.25$ (`+0.625` logit pts) | **No free TFP boost** (prevents patronage windfalls); productivity rises strictly via endogenous cluster mass $M^{\text{mat}}_{r,z,t}$

 |
| **3. Site Tax Holiday** (`SetSiteTaxHoliday { taluks, recipe_group, months }`) | Foregone corporate tax on incremental capacity built in `(taluk, group)` while active | Computes PV effective tax cut $\Delta\tau^{\text{eff}} = \tau^{\text{stat}}\theta_{\text{elig}}\frac{1-(1+\rho_m)^{-h}}{1-(1+\rho_m)^{-120}}$ ($\rho_m = 0.01$, matching `fdi_core`); adds $+\beta_{\tau}\Delta\tau^{\text{eff}}$ ($\beta_{\tau} = 2.0$) and boosts after-tax ROIC by $\Delta\tau^{\text{eff}}\,\pi^{\text{pre}}_r$

 | Indirect via faster firm entry and higher retained earnings for reinvestment |
| **4. State Anchor Company** (`SpawnCompany { taluk, recipe, anchor_mandate }`) | Equity/CapEx outlay from Plan budget (e.g., Rs 100–350 lakh for KELTRON or pharma SOE) | Placed deterministically at `taluk` ($K_{q,z^*}$ enters $M_{r,z,t}$ and $S^{\text{sup}}_{r,z,t}$ immediately); if `anchor_mandate = true`, sets $\alpha^{\text{anc}}_{q,z^*,0} = 0.50$ `[ESTIMATE]` decaying at $0.015\text{ mo}^{-1}$ (capturing assured ancillary sub-contracting) | Seeds $M^{\text{mat}}_{r,z,t}$ and starter capability stock $E_{r,z,t}$ directly |
| **5. Supplier-Development Programme** (`AddSupplierProg { taluk, group }`) | Toolroom + testing lab: Rs 20 lakh CapEx (12 mo) + Rs 4 lakh/yr recurring `[ESTIMATE]` | No direct logit shift (avoids double-counting with estate/designation); raises site attractiveness over time through higher local TFP and supplier base | Speeds maturation $\lambda^{\text{eff}}_{\text{mat}} = \lambda_{\text{mat}}(1 + 0.60\,\text{SuppProg})$ (half-life $28 \to 17$ mo); boosts localisation elasticity by $+25\%$ ($\phi_{\text{supp}} = 0.25$ `[ESTIMATE]`); feeds `SUPP_PROG_t` in `fdi_core`/`mfg_core` to raise local sourcing $\lambda^*_r$

 |

*Cost calibration note:* Kerala's 1962–63 Annual Plan allocated Rs 150 lakh for all state roads/bridges, Rs 111 lakh for Neendakara lighterage port, and Rs 770 lakh for power schemes, while India's Second/Third Plan small-industry estates (such as Pappanamcode, Ettumanoor, and Ollur in Kerala) cost Rs 25–45 lakh each. Setting `Small = 35`, `Medium = 75`, and `Major = 140` lakh Rs ensures three major 1964 clusters (Kalamassery, Thrissur, Mangalore) represent a meaningful, non-trivial ~Rs 3.5–4.2 crore Third Plan commitment rather than free magic.

---

## 6. Starter Effect: 1964 Anchor $\to$ 1970s Path

An early anchor (such as a 1964 radio and passive-components plant in Kalamassery) builds durable taluk-level industrial capability—trained technicians, PCB/coil sub-vendors, QA habits, and factory managers—that makes related 1970s recipes (`keltron_consumer_elec`, `penang_osat_pkg`) cheaper, faster, and more productive to launch in that taluk.

### Capability Stock Equation

Track cumulative related plant-years $E_{r,z,t}$ per `(recipe, taluk)`:


$$E_{r,z,t} = (1 - \delta_{\text{cap}})\, E_{r,z,t-1} + \frac{1}{12} \sum_{j=1}^Z e^{-\lambda_{\text{loc}}\,\tau_{z,j}} \sum_{q=1}^R R_{r,q}\,\frac{Q^{\text{real}}_{q,j,t}}{K^{\text{ref}}_q}$$


where $\delta_{\text{cap}} = 0.005\text{ mo}^{-1}$ `[ESTIMATE]` (~6%/yr organisational forgetting if production ceases). Map $E_{r,z,t}$ into a saturating readiness index $\sigma_{r,z,t} \in [0, 1)$:


$$\sigma_{r,z,t} = \frac{E_{r,z,t}}{E_{r,z,t} + E_{\text{half}}}, \qquad E_{\text{half}} = 12.0\text{ plant-years [ESTIMATE]}$$

### How $\sigma_{r,z,t}$ Acts When a New Line Enters Taluk $z$

1. **Lower effective CapEx / ICOR:** $\nu^{\text{eff}}_{r,z} = \nu_r\,\big(1 - \theta_{\text{icor}}\,\sigma_{r,z,t}\big)$, with $\theta_{\text{icor}} = 0.18$ `[ESTIMATE]` (reflects shared test equipment, local tooling/jigs, and avoided greenfield training overhead).
2. **Shorter gestation (`build_months`):** combined multiplicatively with industrial estate sheds and floored at $55\%$ of base build time:

$$\tau^{\text{eff}}_{r,z} = \max\!\Big(\lceil 0.55\,\tau_r \rceil,\; \text{round}\big(\tau_r\,(1 - \theta_{\text{build}}\,\sigma_{r,z,t})\,(1 - \theta_{\text{est\_bld}}\,\mathbb{I}[\text{estate\_shed}_{z,t}])\big)\Big)$$



with $\theta_{\text{build}} = 0.25$ `[ESTIMATE]` and $\theta_{\text{est\_bld}} = 0.25$ `[ESTIMATE]`.
3. **Wright's Law learning head start:** when a newly unlocked recipe $r$ commissions its first plant in taluk $z$ (cumulative output $Q^{\text{cum}}_r < Q_{0,r}$), credit its recipe learning curve (`lbd.line_on`) with a one-time initial experience seed:

$$\Delta Q^{\text{seed}}_r = \theta_{\text{seed}}\,\sigma_{r,z,t}\, Q_{0,r}, \qquad \theta_{\text{seed}} = 1.5\text{ [ESTIMATE]}$$



For `keltron_consumer_elec` / `penang_osat_pkg` (progress ratio $PR = 0.84$, exponent $b = 0.252$), $\sigma = 0.45$ adds $0.675\,Q_{0,r}$, lifting initial yield/productivity by $\approx (1.675)^{0.252} - 1 = +13.9\%$ on launch (capped at `starter_tfp_seed_cap = 0.12`).


4. **Location pull:** $+\beta_{\text{start}}\,\sigma_{r,z,t}$ (`beta_start = 0.70` `[ESTIMATE]`) enters $U_{r,z,t}$, steering 1970s entrants toward seeded taluks even if the original 1964 radio line is small relative to 1970s export electronics.

**Worked example (Kalamassery 1964 $\to$ 1972):** A 1964 KELTRON radio/components anchor plus 2 private component plants (~2.5 pioneer-plant equivalents running 1964–71) with relatedness $R = 0.65$ to `consumer_electronics` and $R = 0.48$ to `penang_osat_pkg` accumulates $E \approx 9.7$ plant-years ($\sigma \approx 0.45$) for consumer electronics and $E \approx 7.1$ ($\sigma \approx 0.37$) for OSAT. By 1972 in Kalamassery, a new consumer electronics plant has **8% lower ICOR**, **~33% shorter build time** (12 mo $\to$ 8 mo with estate sheds), **+11% initial launch productivity**, and a strong logit lead over unseeded taluks.

---

## 7. Era Accuracy: 1960s Kerala & South India Constraints

Realism checks to enforce in `taluks.toml` and `overlay.toml` so 1964 clusters behave like 1960s South India rather than 1985 Penang or Shenzhen:

* **Power grid bottleneck (1961–66):** Kerala began 1961 on an all-hydro grid (~162–190 MW) vulnerable to dry-season cuts until Sabarigiri (300 MW) commissioned in 1966. Travancore–Cochin (Kalamassery, Thrissur) had far stronger HT transmission than Malabar/Mangalore. In the engine, keep Malabar/Mangalore baseline `electrification` lower until grid investment arrives; a Mangalore chemical/pharma cluster **must** pair with either a dedicated HT substation (included in a Major estate) or thermal bridge capacity, or power rationing will cap utilisation before 1967.
* **Mangalore Port vs Cochin Port (critical 1964 constraint):** Cochin was a deepwater all-weather port (~1.6–2.0 Mt/yr in early 1960s), whereas **Mangalore was only a seasonal lighterage port closed during the June–September southwest monsoon**—the New Mangalore Harbour Project began in 1962 and only opened in **May 1974**. Set `port_all_weather_weight[mangalore] = 0.20` (and `0.0` in Jun–Sep if seasonal) from 1961–74, stepping up to `0.75` once the port project completes. Consequence: 1964 Mangalore pharmaceuticals/chemicals plausibly serve domestic Kerala and rail-linked Indian markets, while export-intensive 1960s–70s lines remain pulled toward Cochin/Kalamassery until 1974.
* **Road speeds & railway break-of-gauge:** Narrow coastal highways limited freight speeds to ~20–25 km/h, shrinking daily supplier commuting to $\le 30\text{–}40$ km (~1–1.5 hours, matching $\lambda_{\text{loc}} = 1.4\text{ hr}^{-1}$). Crucially, Ernakulam–Shoranur–Thrissur–Mangalore already had continuous **broad-gauge rail** in 1964 (while Ernakulam–Quilon–Trivandrum was metre-gauge until 1976), giving Kalamassery, Thrissur, and Mangalore a historically authentic rail-corridor advantage over southern taluks.


* **Skill asymmetry:** High literacy (60%+) and abundant secondary matriculates (`S2`/`S3`) made women-intensive electronics assembly, latex dipping, and medical packing genuinely feasible in 1960s Kerala. The binding constraint was `S4` (tool-and-die makers, chemical process operators, instrumentation engineers). Without concurrent ITI/polytechnic expansion (`labour.train_scale`) or an anchor firm's training school (as HMT Kalamassery operated from 1964), `SkillPool` and `w_z` will tighten rapidly inside Ernakulam/Thrissur divisions.


* **Unionisation & realistic pace:** Unlike authoritarian Gumi/Changwon (Korea) or union-curbed Bayan Lepas (Penang, 1972), the Eloor–Aluva–Kalamassery industrial belt had active unions from day one. Because `econ-cluster` feeds taluk wage and `hartals` risk into the logit and investment hurdle, a 1964 Kerala cluster should realistically take **2–3 years** to populate estate sheds, **5–7 years** to form a visible local supplier ring, and **8–12 years** to approach full Marshallian productivity (rather than exploding in 24 months).



---

## 8. Named Parameter Reference

| Parameter Name | Default | Unit | Basis / Tag |
| --- | --- | --- | --- |
| `cluster.on` | `false` | bool | Off by default; guarantees zero-drift baseline |
| `cluster.w_io` | `0.35` | weight | Direct I-O linkage weight; primary driver in Ellison, Glaeser & Kerr (2010) |
| `cluster.w_lab` | `0.35` | weight | Labour pooling weight; co-primary driver in EGK (2010) |
| `cluster.w_in` | `0.15` | weight | Shared non-ubiquitous inputs `[ESTIMATE]` |
| `cluster.w_buy` | `0.15` | weight | Shared downstream buyers (links medical appliances) `[ESTIMATE]` |
| `cluster.rel_floor` | `0.10` | score | Sparsity cutoff for weak/accidental pairs `[ESTIMATE]` |
| `cluster.rel_off_cap` | `0.85` | score | Off-diagonal relatedness cap ($<1.0$ own-recipe) `[ESTIMATE]` |
| `cluster.lambda_loc` | `1.40` | $\text{hr}^{-1}$ | Localisation decay (half-life 0.50 hr); rapid decay per Rosenthal & Strange |
| `cluster.lambda_sup` | `0.60` | $\text{hr}^{-1}$ | Upstream supplier trucking decay (half-life 1.15 hr) `[ESTIMATE]` |
| `cluster.lambda_port` | `0.45` | $\text{hr}^{-1}$ | Port access decay (half-life 1.54 hr) `[ESTIMATE]` |
| `cluster.mu_loc` | `1.00` | scale | Conditional logit temperature `[ESTIMATE]` |
| `cluster.beta_pop` | `1.00` | elast. | Exact spatial dartboard prior (degenerates to `pop_share`) |
| `cluster.beta_loc` | `0.75` | elast. | Related-plant pull ($<1$ for concavity); Carlton (1983) / Head et al. (1995) range 0.43–0.90 |
| `cluster.beta_sup` | `0.45` | elast. | Upstream supplier pull (multiplied by $a^{\text{mat}}_r$) `[ESTIMATE]` |
| `cluster.beta_skill` | `0.50` | elast. | Division skilled-labour pool elasticity `[ESTIMATE]` |
| `cluster.beta_w` | `2.50` | elast. | Taluk wage penalty (times $\ell^{\text{cost}}_r \approx 0.25 \Rightarrow -0.625$); matches `urban.alpha_w = 0.5`

 |
| `cluster.beta_pwr` | `0.90` | elast. | Power availability weight `[ESTIMATE]` |
| `cluster.beta_port` | `0.85` | elast. | Port access weight (times $x^{\text{port}}_r$) `[ESTIMATE]` |
| `cluster.beta_land` | `0.65` | elast. | Industrial land-price dispersion elasticity `[ESTIMATE]` |
| `cluster.zeta_ind` | `0.80` | slope | Industrial land scarcity multiplier `[ESTIMATE]` |
| `cluster.gamma_land` | `2.00` | exp. | Convex land-price exponent (anti-collapse) `[ESTIMATE]` |
| `cluster.beta_cong` | `1.20` | elast. | Industrial congestion dispersion elasticity `[ESTIMATE]` |
| `cluster.cong_k1` | `0.15` | slope | Congestion power-kink scale (mirrors `urban.kappa1`) `[ESTIMATE]` |
| `cluster.cong_k2` | `2.00` | exp. | Congestion power-kink exponent (mirrors `urban.kappa2 = 1.75`) `[ESTIMATE]`

 |
| `cluster.eps_loc_hi` | `0.065` | elast. | High-tech/precision localisation elasticity; upper end of 0.02–0.08 band |
| `cluster.eps_loc_mid` | `0.045` | elast. | Light manufacturing localisation elasticity; Melo et al. / Combes & Gobillon band |
| `cluster.eps_loc_lo` | `0.025` | elast. | Heavy process localisation elasticity; lower end of 0.02–0.08 band |
| `cluster.loc_cap` | `0.22` | log-TFP | Hard cap on localisation log-TFP ($\le +24.6\%$) `[ESTIMATE]` |
| `cluster.loc_floor` | `0.05` | log-TFP | Lower bound if a cluster hollows out below cutover `[GUESS]` |
| `cluster.cong_prod_g` | `0.08` | elast. | Direct productivity drag of industrial congestion `[ESTIMATE]` |
| `cluster.lambda_mat` | `0.025` | $\text{mo}^{-1}$ | Cluster maturation rate (half-life 28 mo) `[ESTIMATE]` |
| `cluster.freight_save_max` | `0.20` | share | Max saving on `freight_logistics` input from co-located suppliers `[GUESS]` |
| `cluster.estate_cost_lakh` | `[35, 75, 140]` | Rs lakh | Small / Medium / Major estate CapEx (1960s Kerala Plan scale) `[ESTIMATE]` |
| `cluster.estate_build_mo` | `[18, 24, 30]` | months | Small / Medium / Major estate build time `[ESTIMATE]` |
| `cluster.beta_est` | `0.85` | logit | Ready industrial-estate shed pull (tapers with occupancy) `[ESTIMATE]` |
| `cluster.estate_build_cut` | `0.25` | share | Factory `build_months` reduction in ready estate sheds `[ESTIMATE]` |
| `cluster.dfi_rate_cut` | `0.025` | /yr | Hurdle reduction from cluster DFI designation (250 bps) `[ESTIMATE]` |
| `cluster.beta_dfi` | `0.25` | /100bps | Logit pull per 100 bps DFI hurdle cut `[ESTIMATE]` |
| `cluster.beta_tax` | `2.00` | semi-el. | Site tax-holiday semi-elasticity (developing-country band 1.0–2.5)

 |
| `cluster.anchor_alpha` | `0.50` | mult. | Extra related-mass weight for mandated state anchor (decays $0.015/\text{mo}$) `[ESTIMATE]` |
| `cluster.supp_mat_boost` | `0.60` | mult. | Maturation speed boost from supplier-development programme `[ESTIMATE]` |
| `cluster.supp_eps_boost` | `0.25` | mult. | Localisation elasticity boost from supplier programme `[ESTIMATE]` |
| `cluster.cap_decay` | `0.005` | $\text{mo}^{-1}$ | Organisational forgetting of starter capability (~6%/yr) `[ESTIMATE]` |
| `cluster.e_half` | `12.0` | plant-yr | Half-saturation scale for starter readiness $\sigma_{r,z,t}$ `[ESTIMATE]` |
| `cluster.theta_icor` | `0.18` | share | Max starter ICOR / CapEx discount `[ESTIMATE]` |
| `cluster.theta_build` | `0.25` | share | Max starter `build_months` discount `[ESTIMATE]` |
| `cluster.theta_seed` | `1.50` | mult. | Initial Wright's Law experience seed multiple `[ESTIMATE]` |
| `cluster.beta_start` | `0.70` | logit | Starter capability pull in location logit `[ESTIMATE]` |

---

## 9. Verification Tests (`cargo test`)

Implement seven automated checks covering neutrality, relatedness sanity, cluster pull, anti-collapse, productivity bounds, starter path-dependence, and accounting invariants:

| Test Name | Setup | Pass Assertion |
| --- | --- | --- |
| `test_cluster_off_bit_identical` | Run 120-month baseline twice: before wiring vs `cluster.on = false` | Every entry of `recipe_taluk_share`, recipe TFP, `build_months`, GDP, and fiscal ledger is bit-identical (`==`) |
| `test_relatedness_matrix_sanity` | Build `RelatednessTables` from full `recipes.toml` | Symmetric $R_{r,q} = R_{q,r}$; $R_{r,r} = 1.0$; $R_{r,q} \le 0.85$ for $r \neq q$; `electricity_ind` excluded; `R[pharma, basic_chem] >= 0.30`; `R[consumer_elec, penang_osat] >= 0.35`; `R[latex_gloves, pharma] > 0.10` (shared healthcare buyer); `R[cashew_manual, transformers] == 0.0` |
| `test_designated_estate_draws_cluster` | In 1964, open Major estate + designation + KELTRON anchor in Kalamassery; run 120 months with electronics & electricals expanding | Kalamassery + adjacent taluks ($\tau \le 1.0\text{ hr}$) capture **55%–80%** of net new related capacity by month 120 (vs **<12%** when levers are off) |
| `test_no_single_taluk_collapse` | Run 240-month high-growth scenario across all manufacturing recipes with all 3 clusters active | No single taluk holds **>30%** of statewide manufacturing capacity; no single taluk holds **>75%** of any multi-plant recipe; core taluk $p^{\text{ind}}_z$ and $C^{\text{ind}}_z$ strictly exceed state median |
| `test_localisation_productivity_band_and_lag` | Double $M_{r,z}$ in a single taluk for a mid-tech recipe ($\varepsilon^{\text{loc}} = 0.045$) | Month-1 TFP jump is **<5%** of steady-state gain (lag works); steady-state gain for a doubling lies strictly inside **+2.0% to +8.0%** (specifically ~+3.2%); never exceeds $\exp(0.22) - 1 = +24.6\%$ even at $100\times$ mass |
| `test_starter_effect_1964_to_1972` | Compare 1972 unlock of `keltron_consumer_elec` and `penang_osat_pkg` with vs without a 1964 radio/components anchor in Kalamassery | With 1964 anchor: Kalamassery effective ICOR is **5%–15% lower**, `build_months` is **10%–35% shorter**, initial launch productivity is **+5% to +12% higher**, and Kalamassery's share of new 1972–77 electronics rises by **>+25 pp** |
| `test_simplex_zero_k_and_fiscal_conservation` | Fuzz 60 months with zero-capacity recipes, estate builds, tax holidays, and supplier programmes | For every $(r, t)$: $\left |

Together, these equations and tests wire directly into `SpatialState.recipe_taluk_share`, `econ-firms` WIP cohorts, and `econ-prod` recipe TFP while keeping the default 1961–62 baseline completely untouched until a Plan halt switches `cluster.on = true` and lays down the 1964 estates.