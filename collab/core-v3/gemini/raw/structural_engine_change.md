## Architecture Overview: Root Causes & Build Order

The 1963–72 look-ahead runs expose five coupled defects in the current `kerala_econ` (mode 2) and `econ_rs_bridge.py` setup:

* **Demand-only Plan spending:** Public outlays buy works without expanding sectoral physical capital or infrastructure stocks, while TFP drift is pinned at 0.7–1.2%/yr and manufacturing stays trapped at 6–8% of GDP.
* **Size dilution:** Scaling `plan.next.size` from 1.0 to 4.0 raises Plan spending only from 5.1% to 10.5% of GDP (roughly $3.3\% + 1.8\% \times \text{size}$) because the bridge scales only the discretionary Plan slice rather than the full capital envelope.
* **The A17 balance-of-payments spiral:** Uniform import licensing (`fx.capital_licence_cap`) cuts raw cashew and export intermediates alongside consumer goods once cover drops below ~1.6 months, wiping out 90% of exports in a single month and 70% of GDP within a year.
* **Unfinanced capital injections:** The placeholder probe (`factories` + `tfp`) reaches only 3.1%/yr growth while pushing the consumer price index 70% above base because SOE capex injections are monetised by the Treasury rather than funded through taxes, savings, or project credit.
* **1970s-locked structural levers:** Existing Rust levers (`tfp.*`, `invest.scale`, `construction.plan_capital_share`) have no bridge routing, while `mfg.path.*` and the FDI pool are calibrated to post-1970 Asian offshoring rather than 1963–75 Kerala industries.



### Master Build Order by Effect & Bridge-vs-Rust Split

| Priority | Work Package | Bridge Alone (`econ_rs_bridge.py`) | Rust Engine (`kerala_econ`) | Expected 10-Yr Growth Impact |
| --- | --- | --- | --- | --- |
| **1 (Critical)** | **BoP Priority Waterfall & Crisis Route** (Sec. 4) | Expose `fx.regime`, `fx.crawl_cover_k`, `fx.auto_devalue_step`; wire halt-card IMF/consortium levers | Replace uniform licensing in `econ-world` with 4-tier priority queue + ring-fenced export-input retention; add IMF/consortium credit instruments | Eliminates 1968 collapse; unlocks Plan sizes $\ge 2\times$ without starving exporters |
| **2 (Critical)** | **Plan Project Ledger & Financing Closure** (Sec. 1) | Replace diluted `plan.next.size` with `plan.target_gdp_share` / `plan.envelope_crore_5yr`; route `construction.plan_capital_share`, `soe.auto_infra_on` | Add `econ-plan` project register (WIP gestation lags, overruns, commissioning to $K_s$ and infra stocks) + 5-channel SFC financing split in `econ-fiscal`/`econ-finance` | **+1.2 to +2.5 pp/yr** when financed without full monetisation |
| **3 (High)** | **1960s Industrial Recipes & Export/IS Links** (Sec. 3) | Route `invest.scale`, `mfg.avail.*`, `credit.dfi.lakh_pa`, `bank.directed_weight.*`; date-lock 1970s paths | Add 12 Kerala 1963–75 recipes in `recipes.toml`; add capacity-driven export supply & Armington import-substitution channels; connect to 2026-12-05 labour-absorption hooks | **+0.8 to +1.8 pp/yr**; lifts manufacturing share from 6.8% to 12–20% |
| **4 (High)** | **Policy-Linked Bounded TFP** (Sec. 2) | Route existing `tfp.on`, `tfp.base_scale`, `tfp.edu_scale`, `tfp.fdi_scale`, `tfp.lbd_scale`; feed `education_core` & `land_core` indices monthly | Add tech-import/licensing, DFI-screening, concave infra, and land-tenure terms into `econ-tfp` with logistic frontier cap | **+0.8 to +2.0 pp/yr** (capped at $\le 3.5\%$/yr TFP so GDP stays $\le 8\text{–}10\%$/yr) |
| **5 (Medium)** | **Calibration & 5-Yr Lever-Response Tests** (Sec. 6) | Update `tools/plan_lookahead_10y.py` with 3 Third Plan presets and comparator assertions | Add Cargo integration suite checking each lever's 5-year sign/band and A17 non-collapse invariant | Prevents silent dead channels (G7) and runaway drift

 |

---

## 1. Plan Projects That Build Capacity (`econ-plan`)

### 1.1 Stating the Plan Envelope (Fixing Size Dilution)

Replace the diluted multiplier `plan.next.size` with an explicit macro envelope stated either as a share of trailing 12-month GDP or as a fixed real 5-year outlay in 1962 rupees (Rs crore):


$$B^{\text{plan}}_t = \begin{cases} \frac{1}{12}\,\text{plan.target\_gdp\_share}_t \cdot Y^{\text{12m}}_{t-1} & \text{if }\text{plan.mode} = \text{gdp\_share} \\ \frac{1}{60}\,\text{plan.envelope\_crore\_5yr} \cdot 100 \cdot \left(\frac{P^{\text{cap}}_{t-1}}{P^{\text{cap}}_{1962}}\right) \cdot \psi^{\text{phasing}}_m & \text{if }\text{plan.mode} = \text{rupees} \end{cases}$$


where $B^{\text{plan}}_t$ is in Rs lakh/month (Rs 1 crore = 100 lakh; 1962 GDP = Rs 759 crore = Rs 75,900 lakh/yr), $P^{\text{cap}}$ is the capital-goods/construction price deflator, and $\psi^{\text{phasing}}_m$ ramps outlays across the 60 months of the Third Plan (e.g., 15%, 18%, 21%, 23%, 23% across Years 1–5, matching historical Indian Five-Year Plan disbursement profiles). At the 1962 cutover, the Second Plan's 5.1% of GDP corresponds to roughly Rs 39 crore/yr (Rs 195 crore real over five years); "about twice the Second Plan's real size" means **9.5–10.5% of GDP** (roughly **Rs 380–420 crore** in 1962 rupees over 1963–68).

### 1.2 Project Ledger Equations (Gestation, Overruns & Commissioning)

Port the stock-flow logic of Core v3's `project_gate` directly into a Rust module (`econ-plan`) operating across $P = 9$ project classes: `power_hydro`, `power_thermal`, `irrigation`, `roads_transport`, `ports`, `fertiliser_chem`, `public_factories`, `schools`, and `hospitals`.

1. **Allocation & Admission Gate:** Monthly budget $B^{\text{plan}}_t$ splits by `plan.alloc[p]` ($\sum_p a_p = 1$). Each active project cohort $c$ of class $p$ holds nominal committed cost $C^{\text{nom}}_c$, real planned cost $C^{\text{real}}_c$, progress $q_c \in [0,1]$, real capital accumulated $\text{WIP}_c$, and an overrun multiplier $\omega_p \ge 1.0$. New cohorts enter only if Treasury financing is secured and Tier-3 FX headroom $\rho^{\text{fx}}_{\text{plan}} > \rho_{\min}$.
2. **Execution Speed & Cost Overruns:** Following the Leontief bottleneck structure, monthly physical progress is:



$$v_{p,t} = \min\!\big(\rho^{\text{fx}}_{p,t},\; \rho^{\text{skill}}_{p,t},\; \rho^{\text{mat}}_{p,t},\; \rho^{\text{fin}}_{t}\big) \in [0.15, 1.0], \qquad \Delta q_c = \frac{v_{p,t}}{\tau_p \cdot \omega_{p,t}}$$



where $\tau_p$ is nominal gestation (months) and the realised overrun factor responds endogenously to execution delays and administrative quality (`state_cap`):

$$\omega_{p,t} = \omega^{\text{base}}_p \cdot \left(1 + \gamma_{\text{delay}}\,(1 - v_{p,t})\right) \cdot \left(\frac{\text{state\_cap}_0}{\text{state\_cap}_t}\right)^{0.4}$$



Delayed projects still incur local overhead $\alpha_{\text{oh}} = 0.25$ of scheduled local spend (creating authentic Indian Plan cost escalation when projects stall).


3. **Physical Demand During Construction:** Each month's real Plan expenditure $E_{p,t}$ splits into domestic construction/works (`civil_infra_works`, `bldg_industrial`, `bldg_commercial_civic`), domestic capital goods, and imported machinery $m^{\text{fx}}_p \cdot E_{p,t}$ (which enters Tier 3 of the import queue).
4. **Commissioning into Capacity & Infrastructure Stocks:** When $q_c$ reaches $1.0$, the cohort's *effective* real capital $K^{\text{add}}_c = C^{\text{real}}_c \cdot \text{plan.quality}_p$ (not inflated by the overrun $\omega_p$!) commissions into its target physical stock:
* **Productive sectors (`fertiliser_chem`, `public_factories`, `power_*`):**

$$K_{s,t+1} = \left(1 - \frac{\delta_s}{12}\right) K_{s,t} + K^{\text{add}}_c, \qquad \Delta \text{cap}^{\text{month}}_s = \frac{K^{\text{add}}_c}{12\,\nu_s}$$



For `power_hydro` and `power_thermal`, commissioning also adds physical MW directly (`MW_add = K_add / cost_per_mw`), raising firm power supply (1961 cutover: 190 MW installed, 116.5 MW firm).


* **Physical infrastructure (`irrigation`, `roads_transport`, `ports`):** Adds directly to irrigated hectares (1961 seed: 377k ha), surfaced road-km (1961 seed: 30,000 km), and port throughput capacity (1961 seed: Cochin 1,600 kt). These relax hard supply bottlenecks (`pow_mult`, `f_port`, `irr_rel`) and feed the concave infrastructure TFP term in Section 2.


* **Social capital (`schools`, `hospitals`):** Adds classroom/polytechnic capacity (pushed back via bridge to Core v3 `education_core` enrolment & vocational graduation rates, lifting `S2`/`S4` skill supply after lag) and hospital beds (fed to Core v3 `health_core`, lifting `health_work_cap` in `econ-labour`).





### 1.3 1950s–60s Indian & Asian Project Parameters

| Project Class ($p$) | Sectoral ICOR ($\nu_p$) | Gestation ($\tau_p$, yrs) | Overrun ($\omega^{\text{base}}_p$) | FX Share ($m^{\text{fx}}_p$) | Dep. ($\delta_p$, /yr) | Commissioning Channel & Empirical Basis |
| --- | --- | --- | --- | --- | --- | --- |
| `power_hydro` | 6.2 | 5.0 (60 mo) | 1.35 | 0.40 | 0.025 | MW firm/installed (Sabarigiri/Idukki); [SOURCED: India 2nd/3rd Plan CWPC; CSO IOTT] |
| `power_thermal` | 4.0 | 2.0 (24 mo) | 1.15 | 0.45 | 0.040 | Fast-gestation diesel/oil/coal MW (Korea/Taiwan bridge); [ESTIMATE: World Bank Korea/Taiwan Power] |
| `irrigation` | 3.6 | 3.0 (36 mo) | 1.25 | 0.05 | 0.030 | Irrigated acres/ha + Kuttanad bunds -> rice yield & double-cropping; [SOURCED: India 3rd Plan Planning Commission] |
| `roads_transport` | 4.8 | 2.5 (30 mo) | 1.20 | 0.08 | 0.040 | Surfaced road-km & taluk travel times ($\tau_{ij}$); [SOURCED: Kerala PWD / CPWD] |
| `ports` | 5.4 | 3.0 (36 mo) | 1.25 | 0.35 | 0.030 | Cochin/minor port kt capacity -> relaxes `f_port` export cap; [ESTIMATE: Cochin Port Trust / Penang] |
| `fertiliser_chem` | 4.8 | 3.0 (36 mo) | 1.30 | 0.42 | 0.050 | FACT expansion, TiO2, basic chemicals capacity; [SOURCED: India ASI / FACT 3rd Plan] |
| `public_factories` | 3.4 | 2.0 (24 mo) | 1.20 | 0.32 | 0.060 | Light eng., rubber, textiles, cement, aluminium SOEs/joint sector; [SOURCED: India ASI vs. Korea light-mfg] |
| `schools` | — | 1.5 (18 mo) | 1.10 | 0.03 | 0.025 | Secondary/ITI/polytechnic seats -> `education_core` & `S2`/`S4` flow; [GUESS: Kerala Ed. Dept.] |
| `hospitals` | — | 2.0 (24 mo) | 1.12 | 0.10 | 0.030 | Beds & PHCs -> `health_core` morbidity & `health_work_cap`; [GUESS: Kerala Health Dept.] |

(Note: Aggregate realised ICOR is never hard-coded—it emerges from `plan.alloc` plus private investment composition, yielding ~4.6–5.4 under an Indian heavy-SOE mix and ~2.9–3.6 under a Malaysia/Korea light-industry & fast-power mix.)

### 1.4 Plan Financing Closure: Prices, Crowding Out & Reserves

Every rupee spent by `econ-plan` must close in `econ-fiscal` and `econ-finance` through five ordered financing channels (eliminating the unfinanced Treasury monetisation that pushed CPI +70% in the placeholder probe):

$$B^{\text{plan}}_t = \underbrace{F^{\text{tax}}_t}_{\text{1. Tax surplus}} + \underbrace{F^{\text{pf}}_t + F^{\text{bond}}_t}_{\text{2. Non-bank borrowing}} + \underbrace{F^{\text{bank}}_t}_{\text{3. Bank credit/SLR}} + \underbrace{F^{\text{ext}}_t}_{\text{4. External credit/aid}} + \underbrace{F^{\text{mon}}_t}_{\text{5. RBK monetisation}}$$

* **1. Tax revenue ($F^{\text{tax}}_t$):** Raised via `tax.pit_scale`, `tax.sales.rate`, `tax.corp_rate`, agricultural/land tax, or excise (including abkari if active). Drains household/firm disposable income 1-for-1, cutting consumption imports and keeping demand-pull inflation near zero.
* **2. Non-bank domestic borrowing ($F^{\text{pf}}_t + F^{\text{bond}}_t$):** Compulsory Provident Fund contributions (modeled on Malaysia's EPF / Singapore's CPF: 10–20% combined formal payroll rate invested in long-term Plan bonds) plus postal small savings. Non-inflationary because it directly shifts household purchasing power into public investment with minimal money creation.


* **3. Commercial bank bond absorption ($F^{\text{bank}}_t$):** Banks buy Treasury securities up to `bank.slr` plus voluntary excess liquidity. Moderate inflationary effect; **crowds out private term investment** dollar-for-dollar once bank credit-deposit limits bind.
* **4. External project credit & aid ($F^{\text{ext}}_t$):** US/World Bank/Consortium loans disburse directly as FX (`issue(Rbk, Row, Fx)` + `issue(Gov, Rbk, Dep)`). Covers the Plan's imported machinery slice $m^{\text{fx}}_p E_{p,t}$ with **zero net reserve drain** during construction; adds future interest and amortisation to the external debt service line (`ext_debt.*`).
* **5. Deficit monetisation ($F^{\text{mon}}_t$, residual):** RBK buys Treasury bills directly, expanding high-powered money ($H$) and commercial bank reserves. **Transmission:** Raises aggregate nominal demand without withdrawing private purchasing power -> heats utilisation above $u_{\text{ref}}$ -> raises CPI and domestic unit costs -> erodes real exchange rate competitiveness -> pulls in food and consumer imports -> **drains FX reserves**. Setting a hard ceiling `plan.monetise_cap_gdp` (default 0.02 of GDP) forces the project gate to slow admissions (`rho_fin < 1`) rather than silently hyper-inflating.

### 1.5 Section 1 Levers, Data & Split

| Lever Name | Unit | Default | Range | Earliest Yr | Bridge vs. Rust | Source / Guess |
| --- | --- | --- | --- | --- | --- | --- |
| `plan.mode` | enum | `gdp_share` | `gdp_share`, `rupees` | 1963 | Both | Design |
| `plan.target_gdp_share` | share of GDP | 0.051 | 0.03 – 0.14 | 1963 | Both | 1962 2nd Plan base

 |
| `plan.envelope_crore_5yr` | Rs cr (1962) | 195.0 | 150 – 550 | 1963 | Both | 5.1% $\times$ Rs 759 cr $\times$ 5 |
| `plan.alloc.<class>` | 9-vector share | 2nd Plan mix | $\sum = 1.0$ | 1963 | Both | Kerala 2nd/3rd Plan |
| `plan.quality` | index | 0.85 | 0.50 – 1.10 | 1963 | Rust (`econ-plan`) | [GUESS: leakage/execution] |
| `plan.overrun_scale` | multiplier | 1.0 | 0.70 – 1.60 | 1963 | Rust (`econ-plan`) | [SOURCED: India 3rd Plan] |
| `plan.monetise_cap_gdp` | share of GDP | 0.020 | 0.005 – 0.050 | 1963 | Rust (`econ-fiscal`) | [GUESS: prudent RBK cap] |
| `finance.pf_rate` | payroll share | 0.10 | 0.00 – 0.25 | 1963 | Rust (`econ-finance`) | EPF/CPF 10–25%

 |
| `construction.plan_capital_share` | share | 0.65 | 0.35 – 0.85 | 1963 | **Bridge only** (exists in Rust) | Existing lever

 |
| `soe.auto_infra_on` | 0/1 | 0 | 0 – 1 | 1963 | **Bridge only** (exists in Rust) | Existing lever

 |

**Data required:** 1961–62 cutover infrastructure stocks (MW, irrigated ha, road-km, port kt), 2nd Plan ongoing works carry-over (`works_<cut>.pkl`), and 1962-12 Treasury/RBK/commercial-bank balance sheets.

---

## 2. Productivity Linked to Policy (`econ-tfp`)

Reuse the five existing Rust levers (`tfp.on`, `tfp.base_scale`, `tfp.edu_scale`, `tfp.fdi_scale`, `tfp.lbd_scale`) and extend `econ-tfp`'s monthly TFP growth equation for each facility/sector $s$ with four explicit policy-linked channels and a frontier convergence ceiling.

### 2.1 Monthly TFP Growth & Level Equations

Separate **flow TFP growth** (knowledge/efficiency accumulation, $A_{s,t}$) from **level multipliers** (infrastructure and land tenure, $M^{\text{infra}}_{s,t}, M^{\text{land}}_{s,t}$):

$$g^{\text{raw}}_{s,t} = \underbrace{\text{tfp.base\_scale}\cdot g^{\text{base}}_s}_{\text{exogenous drift}} + \underbrace{\text{tfp.edu\_scale}\cdot g^{\text{edu}}_{s,t}}_{\text{1. Schooling}} + \underbrace{\text{tfp.fdi\_scale}\cdot g^{\text{tech}}_{s,t}}_{\text{2. Tech import/FDI}} + \underbrace{\text{tfp.lbd\_scale}\cdot g^{\text{lbd}}_{s,t}}_{\text{3. Export LBD}} + \underbrace{\text{tfp.dfi\_scale}\cdot g^{\text{dfi}}_{s,t}}_{\text{4. DFI discipline}}$$

$$g^{\text{bounded}}_{s,t} = \left(1 - \frac{A_{s,t}}{A^{\text{front}}_{s,t}}\right) \cdot g^{\max}_s \cdot \tanh\!\left(\frac{g^{\text{raw}}_{s,t}}{g^{\max}_s}\right), \qquad A_{s,t+1} = A_{s,t}\left(1 + \frac{g^{\text{bounded}}_{s,t}}{12}\right)$$

$$\text{TFP}^{\text{eff}}_{s,t} = A_{s,t} \cdot M^{\text{infra}}_{s,t} \cdot M^{\text{land}}_{s,t} \cdot M^{\text{urban}}_{z(f),t}$$

### 2.2 The Six Policy Channels & Empirical Elasticities

1. **Schooling & Education Core Output (`tfp.edu_scale`):**
Core v3 `education_core` passes monthly working-age human capital $H_t = \exp(0.08 \cdot \bar{S}_t)$ (where $\bar{S}_t$ is average years of schooling of the 15–59 cohort, Mincerian return ~8%/yr; Barro & Lee / Psacharopoulos 1994) plus secondary/technical share $h^{\text{tech}}_t = (L_{S2}+L_{S4})/\text{LF}$. Using a Nelson–Phelps catch-up specification:



$$g^{\text{edu}}_{s,t} = \beta^{\text{edu}}_s \cdot \Delta \ln H_t + \phi^{\text{np}}_s \cdot h^{\text{tech}}_t \cdot \left(1 - \frac{A_{s,t}}{A^{\text{front}}_{s,t}}\right)$$



*Elasticities:* $\beta^{\text{edu}}_s = 0.25$ (modern mfg), $0.18$ (services/trade), $0.10$ (agriculture); $\phi^{\text{np}}_s = 0.025$/yr (modern mfg), $0.015$/yr (utilities/services), $0.005$/yr (agri) [SOURCED: Benhabib & Spiegel 1994; Bosworth & Collins 2003]. *Key realism:* School building in 1963–68 takes 4–8 years to raise $\bar{S}_t$, whereas adult literacy (`education.campaign`) and 6–18 month ITI/vocational expansion (`labour.train_scale`) lift $h^{\text{tech}}_t$ within 2 years.
2. **Technology Import, Licensing & FDI (`tfp.fdi_scale` + `tfp.tech_imp_scale`):**
In the 1960s, Korea, Taiwan, and Japan acquired far more technology via **imported capital machinery and foreign technical licensing** than via equity FDI. Split the channel in two:

$$g^{\text{tech}}_{s,t} = \beta^{\text{mach}}_s \cdot \frac{M^{\text{cap}}_{s,t}}{K_{s,t}} \cdot h^{\text{tech}}_t + \beta^{\text{lic}}_s \cdot \text{tech.licence\_open}_t \cdot h^{\text{tech}}_t + \beta^{\text{fdi}}_s \cdot \text{LINK}^{\text{back}}_{s,t} \cdot \ln\!\left(\frac{A^{\text{front}}_{s,t}}{A_{s,t}}\right)$$



*Elasticities:* $\beta^{\text{mach}} = 0.06$ (meaning a 10% imported-machinery renewal rate with $h^{\text{tech}}=0.35$ adds ~0.21%/yr TFP; [SOURCED: Coe, Helpman & Hoffmaister 1997; Lee 1995]), $\beta^{\text{lic}} = 0.012$/yr when foreign licensing/royalty remittances are permitted (`tech.licence_open = 1`), and $\beta^{\text{fdi}} = 0.018$/yr weighted strictly by backward domestic supplier linkages $\text{LINK}^{\text{back}}$ (so pure import-export enclaves generate zero domestic spillover).


3. **Learning by Doing in Export Lines (`tfp.lbd_scale`):**
Kaldor–Verdoorn & Arrow learning gated on **manufactured and processed exports** (excluding unprocessed raw commodities so pepper/rubber windfalls do not inflate industrial TFP):

$$g^{\text{lbd}}_{s,t} = \beta^{\text{lbd}}_s \cdot \max(0,\, g^{\text{exp,mfg}}_{s,t}) \cdot \left(\frac{X^{\text{mfg}}_{s,t}}{Q_{s,t}}\right)^{0.5}$$



*Elasticities:* $\beta^{\text{lbd}} = 0.12$ for `modern_mfg` and `cashew`/`coir` mechanised lines, $0.0$ for raw primary sectors [SOURCED: Lucas 1993; Young 1995; Verdoorn meta-range 0.10–0.20 for developing mfg]. At 15%/yr manufactured export growth and a 30% export share, this yields +0.98%/yr industrial TFP.
4. **Development Bank Screening & Directed Credit (`tfp.dfi_scale`):**
Links `credit.dfi.lakh_pa` and `bank.directed_weight.modern_mfg` to productivity **only when paired with performance/export discipline** (`dfi.export_test_on = 1`, Korea KDB/export-target model); without discipline, directed credit suffers political capture and raises ICOR instead:

$$g^{\text{dfi}}_{s,t} = \beta^{\text{dfi}}_s \cdot \frac{\text{DFI}_{s,t}}{K_{s,t}} \cdot \big(2\,\text{dfi.export\_test\_on} - 0.5\big)$$



*Elasticity:* $\beta^{\text{dfi}} = 0.05$ [GUESS: calibrated so DFI lending at 2% of GDP with export discipline adds +0.3 to +0.5%/yr to manufacturing TFP and trims effective ICOR by ~0.3; undirected patronage credit subtracts -0.15%/yr].
5. **Infrastructure — Power, Roads & Ports (`tfp.infra_scale`):**
Level multiplier using the asymmetric downside fix from prior engine diagnostics (preventing double-counting with hard power/port rationing cliffs):



$$M^{\text{infra}}_{s,t} = \exp\!\left(\text{tfp.infra\_scale} \sum_{a \in \{\text{pow,road,port}\}} \varepsilon_{s,a}\, \phi_a\!\left(\ln \frac{S_{a,t}}{S_{a,0}}\right)\right), \quad \phi_a(z) = \begin{cases} \min(z,\, 1.2) & z \ge 0 \\ \kappa^{\text{dn}}_a z & z < 0 \end{cases}$$



*Elasticities ($\varepsilon_{s,a}$):* Aggregate elasticity to core public infrastructure ~0.10–0.14 [SOURCED: Calderón, Moral-Benito & Servén 2015; Canning & Bennathan 2000], split as power 0.06, roads 0.04, port 0.03 in modern manufacturing; roads 0.05, irrigation 0.08 in agriculture; $\kappa^{\text{dn}} = [0.35, 0.70, 0.40]$.


6. **Land Reform's Farm Effect (`tfp.land_scale`):**
Core v3 `land_core` feeds secure owner-cultivator share $\theta^{\text{ten}}_t$ (1961 baseline: 0.60) and transition disruption index $D^{\text{ref}}_t \in [0,1]$ (non-zero for 24 months after a major tenancy/ceiling Act):



$$M^{\text{land}}_{s,t} = \left(\frac{\theta^{\text{ten}}_t}{\theta^{\text{ten}}_0}\right)^{\varepsilon^{\text{land}}_s} \cdot \left(1 - \lambda^{\text{dis}}_s D^{\text{ref}}_t\right)$$



*Elasticities:* $\varepsilon^{\text{land}} = 0.14$ on `rice_food` and smallholder coconut/spices (raising long-run yield +7–10% as security moves from 0.60 to 0.95; [SOURCED: Banerjee, Gertler & Ghatak 2002; Jeon & Kim 2000 on Korea/Taiwan land reform]), $\varepsilon^{\text{land}} = 0.0$ on corporate plantations; short-run disruption $\lambda^{\text{dis}} = 0.06$ (reflecting investment hesitation and boundary litigation during Kerala's 1963–70 land Acts [GUESS]).

### 2.3 Keeping Growth Bounded & Plausible (8–10% Catch-Up Ceiling)

* **Frontier anchor:** $A^{\text{front}}_{s,t}$ grows at 1.75%/yr (US/OECD post-war frontier); 1962 Kerala starts at $A_{s,0}/A^{\text{front}}_{s,0} = 0.30$ for manufacturing and $0.40$ for agriculture/services.


* **Sectoral TFP caps ($g^{\max}_s$):** Smooth $\tanh$ cap at **4.5%/yr** in `modern_mfg`, **2.5%/yr** in agriculture/utilities, and **2.0%/yr** in services—yielding an economy-wide weighted TFP ceiling of **3.0–3.3%/yr**. Combined with maximum sustainable net capital growth (5–6%/yr at 24–28% investment/GDP) and ~2.2%/yr labour growth, real GDP growth is structurally bounded at **8.0–9.5%/yr** during a peak East-Asian catch-up decade (matching Korea 1965–75 at 9.2% and Taiwan at 9.8%).



### 2.4 Section 2 Levers, Data & Split

| Lever Name | Unit | Default | Range | Earliest Yr | Bridge vs. Rust | Source / Guess |
| --- | --- | --- | --- | --- | --- | --- |
| `tfp.on` | 0/1 | 1 | 0 – 1 | 1962 | **Bridge only** (exists) | Existing

 |
| `tfp.base_scale` | mult | 1.0 | 0.0 – 1.5 | 1962 | **Bridge only** (exists) | Existing

 |
| `tfp.edu_scale` | mult | 1.0 | 0.0 – 2.0 | 1962 | **Bridge + feed** (`education_core`) | Existing + bridge hook

 |
| `tfp.fdi_scale` | mult | 1.0 | 0.0 – 2.0 | 1962 | **Bridge only** (exists) | Existing

 |
| `tfp.lbd_scale` | mult | 1.0 | 0.0 – 2.0 | 1963 | **Bridge only** (exists) | Existing

 |
| `tfp.tech_imp_scale` | mult | 1.0 | 0.0 – 2.0 | 1963 | Rust (`econ-tfp`) + bridge | [SOURCED: Coe-Helpman] |
| `tech.licence_open` | 0–1 share | 0.25 | 0.0 – 1.0 | 1963 | Rust + bridge | [GUESS: foreign tech fees] |
| `tfp.dfi_scale` | mult | 1.0 | 0.0 – 2.0 | 1963 | Rust (`econ-tfp`) + bridge | [GUESS] |
| `dfi.export_test_on` | 0/1 | 0 | 0 – 1 | 1963 | Rust (`econ-finance`) + bridge | Korea KDB discipline |
| `tfp.infra_scale` | mult | 1.0 | 0.0 – 1.5 | 1962 | Rust (`econ-tfp`) + bridge | [SOURCED: Calderón et al.] |
| `tfp.land_scale` | mult | 1.0 | 0.0 – 1.5 | 1963 | Rust + bridge (`land_core`) | [SOURCED: Banerjee et al.] |

**Data required:** Monthly `education_core` cohort schooling ($\bar{S}_t$, `S2`/`S4` shares) and `land_core` secure-tenancy share passed through `MonthlyInput`; 1961 frontier ratio $A_0/A^{\text{front}}_0$.

---

## 3. Structural Transformation in the 1960s

### 3.1 Kerala 1963–75 Industrial Recipe Catalog (`recipes.toml`)

All twelve lines below are historically plausible for an independent Kerala between 1963 and 1975 (anchored in actual Travancore/Cochin/Malabar firms and raw materials). Recipes with `earliest_year <= 1963` start available (with existing 1962 base capacity where historical plants already operated); 1964–70 lines open via Third Plan commissioning, DFI credit, or private entry.

| Recipe ID | Historical Anchor | Earliest Yr | ICOR ($\nu$) | Build ($\tau$, mo) | FX Capex Share | Input Import ($m_0$) | Export Potential (`cet_share0`) | Primary Skill Mix |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fact_fertiliser` | FACT Udyogamandal / Cochin Div. | 1963 | 4.8 | 36 | 0.42 | 0.30 (rock phos./naphtha) | 0.05 (IS: saves fert. FX) | S2, S4 |
| `rubber_tyres_goods` | Travancore Rubber / Premier Tyres | 1963 | 2.5 | 12 | 0.25 | 0.15 (uses local rubber) | 0.25 (India/region) | S1, S2 |
| `coir_power_matting` | Alappuzha mechanised coir looms | 1963 | 2.0 | 9 | 0.18 | 0.03 (local husk) | 0.75 (high export) | S1, S2 |
| `cashew_steam_cnsl` | Kollam steam-drum + CNSL resin | 1963 | 2.0 | 9 | 0.12 | 0.55 (raw East African nuts) | 0.85 (top FX earner) | S1, S2 |
| `alupuram_aluminium` | INDAL Alupuram + ALIND cables | 1963 | 5.2 | 30 | 0.45 | 0.25 (alumina; power-heavy) | 0.20 (IS + exports) | S2, S4 |
| `travancore_tio2` | Travancore Titanium (Chavara ilmenite) | 1963 | 4.6 | 24 | 0.40 | 0.15 (local mineral sand) | 0.45 (high-value export) | S2, S4 |
| `basic_chemicals` | Travancore-Cochin Chemicals (caustic) | 1963 | 4.5 | 24 | 0.35 | 0.20 | 0.10 (IS for rayon/soap) | S2, S4 |
| `light_eng_electrical` | HMT Kalamassery / TELK Angamaly | 1964 | 3.4 | 18 | 0.38 | 0.28 | 0.25 (regional/IS) | S2, S4 |
| `textiles_export_apparel` | Cannanore mills + export knitwear/garments | 1963 | 2.2 | 9 | 0.22 | 0.35 (raw cotton/yarn) | 0.55 (Korea/HK 1960s engine) | S1, S2 |
| `food_spices_prawns` | Frozen prawns (Indo-Norwegian) + spice oils | 1963 | 2.6 | 12 | 0.25 | 0.08 (cold-chain gear) | 0.70 (fastest 1960s FX earner) | S0, S1, S2 |
| `ship_repair_coastal` | Cochin slipways / coastal barges & dry-dock | 1965 | 4.8 | 30 | 0.35 | 0.35 (steel plates) | 0.30 (Indian Ocean repair FX) | S2, S4 |
| `power_hydro_thermal` | KSEB Sabarigiri/Idikki + Cochin thermal | 1963 | 6.2 / 4.0 | 60 / 24 | 0.40 / 0.45 | 0.02 / 0.45 (oil) | 0.00 (enabler) | S2, S4 |

(Sources: Kerala/India ASI, CSO IOTT, and engine catalog dates; `light_eng_electrical` [HMT/TELK] dated 1964 and `ship_repair_coastal` dated 1965 to respect historical founding dates while keeping 1962 cutover imports intact.)

### 3.2 Breaking the Demand-Led Export Ceiling

In the placeholder probe, exports shrank from 22% to 11–18% of GDP because new factory capacity did not automatically open new export markets. Implement **Capacity-Driven Export Supply** and **Armington Import Substitution** inside `econ-world` / `econ-firms`:

* **Extensive-margin export supply:** For exportable 1960s recipes ($r$ with `cet_share0 > 0.2`), incremental capacity above 1962 cutover ($K_{r,t} - K_{r,0}$) generates export supply proportional to real exchange rate competitiveness $\rho^{\text{comp}}_{r,t} = \frac{E_t P^{\text{world}}_{r,t}(1 + s^{\text{exp}}_r)}{p_{r,t}}$ raised to elasticity $\varepsilon^{\text{exp}}_r \in [1.5, 2.5]$, gated by Cochin port headroom $f_{\text{port},t}$. If domestic inflation outpaces the peg, $\rho^{\text{comp}} < 1$ and exports stall; if the peg stays competitive and power/ports hold, manufactured exports scale at 12–20%/yr from a small 1962 base.


* **Import substitution:** Expanding `fact_fertiliser`, `alupuram_aluminium`, `basic_chemicals`, `walayar_cement`, and `light_eng_electrical` raises domestic availability relative to GDP, lowering the Armington import share for `fertilisers_chem`, `basic_metals`, and `capital_machinery` (bounded so import content never drops below technical minimums).



### 3.3 Connecting Structural Transformation to the 2026-12-05 Labour-Absorption Engine

Do not duplicate the 2026-12-05 labour-absorption design; wire Third Plan structural change directly into its existing hooks:

1. **Pulling S0/S1 workers out of the informal/farm margin:** Under the 2026-12-05 model, surplus S0/S1 workers sit in the residual informal/own-account pool ($L_{\text{inf}}$) with depressed earnings per head rather than piling solely into open unemployment. Expanding `textiles_export_apparel`, `food_spices_prawns`, `rubber_tyres_goods`, and Plan civil works (`irrigation`, `roads_transport`) hires directly from S0/S1, shrinking $L_{\text{inf}}$ and generating a **Lewis reallocation boost** to GDP per worker without prematurely triggering a wage explosion.


2. **Absorbing the S2/S3 educated queue:** High-literacy Kerala's unique 1960s bottleneck is educated unemployment ($u_{\text{ed}}$). `light_eng_electrical`, `fact_fertiliser`, `travancore_tio2`, `ship_repair_coastal`, banking/DFI expansion, and `schools`/`hospitals` Plan cadres draw heavily on S2/S3/S4. Exposing `labour.train_scale` in the bridge lets the Third Plan's vocational pillar convert unemployed general matriculates/graduates (`S2`/`S3`) into industrial technicians (`S4`) at up to 5%/mo of shortages, preventing `project_gate` skill bottlenecks from freezing Plan construction.


3. **Wage-elasticity & union discipline feedback:** Because the 2026-12-05 engine uses CES wage-elastic hiring ($\sigma^w = 0.45$ in coir/cashew, $0.35$ in modern mfg) and non-100%-labour-saving TFP ($\gamma^{\text{tfp}} = 0.65$), pushing `coir_power_matting` or `textiles_export_apparel` while unions force wages ahead of productivity visibly triggers substitution/exit, whereas a wage-productivity pact allows rapid job creation.



### 3.4 Era-Gating 1970s–2000s Paths & Scaling the FDI Pool

To prevent anachronistic 1970s industries from firing in 1963–67:

* **Split `mfg.path.malaysia`:** Separate 1960s resource processing (`rubber_tyres_goods`, `food_spices_prawns`, `oleochem_resource` -> `earliest_year = 1966`) from the Bayan Lepas E&E / medical-gloves wave (`medical_latex_gloves`, `consumer_electronics`, `semi_osat` -> **`earliest_year = 1972`**, requiring `fdi.ftz == 1`, `power_mw >= 450`, `port_kt >= 2400`).
* **Gate `mfg.path.korea_hci`:** **`earliest_year = 1973`** (`petrochem_refining`, large `shipbuilding_marine`, `electric_arc_steel`, `automotive_parts`), requiring `power_mw >= 600` and `manufacturing_share >= 0.12`.
* **Gate `mfg.path.taiwan_tech`:** **`earliest_year = 1978`** (`precision_machinery`, `pharma_biotech`) and **`earliest_year = 1988`** (`wafer_fab_ict`), requiring `S4_share >= 0.04` and prior OSAT/electronics base.


* **Time-varying regional FDI pool:** Replace the flat FDI pool with a historical Asian offshoring ramp in `world.toml`: **Rs 150 lakh/mo (1963–66)** -> **Rs 450 lakh/mo (1967–71, Kaohsiung/Masan phase)** -> **Rs 1,200 lakh/mo (1972–76, Penang/Singapore wave)**, growing 8%/yr thereafter. In 1963–66, even an open Kerala wins modest joint-venture FDI (0.3–0.6% of GDP), rising to 2.0–3.5% of GDP once the global wave arrives in the early 1970s.



### 3.5 Section 3 Levers, Data & Split

| Lever Name | Unit | Default | Range | Earliest Yr | Bridge vs. Rust | Source / Guess |
| --- | --- | --- | --- | --- | --- | --- |
| `invest.scale` | mult | 1.0 | 0.5 – 2.0 | 1963 | **Bridge only** (exists) | Existing

 |
| `labour.train_scale` | mult | 1.0 | 0.5 – 3.0 | 1963 | **Bridge only** (exists) | Existing

 |
| `mfg.avail.<1960s_recipe>` | 0/1 | per table | 0 – 1 | 1963–65 | Rust (`recipes.toml`) + bridge | Historical Kerala plants

 |
| `mfg.export_cap_elast` | elasticity | 1.8 | 0.5 – 3.0 | 1963 | Rust (`econ-world`) | [ESTIMATE: 1960s trade lit.] |
| `trade.export_subsidy.<sec>` | share | 0.0 | 0.0 – 0.20 | 1963 | Rust (`econ-world`) + bridge | Korea/Taiwan drawbacks

 |
| `mfg.path.malaysia_1970s` | 0/1 | 0 | 0 – 1 | **1972** | Rust gate + bridge | Bayan Lepas 1972

 |
| `mfg.path.korea_hci` | 0/1 | 0 | 0 – 1 | **1973** | Rust gate + bridge | Korea HCI 1973

 |
| `mfg.path.taiwan_tech` | 0/1 | 0 | 0 – 1 | **1978** | Rust gate + bridge | Taiwan Hsinchu era

 |
| `fdi.ftz` | 0/1 | 0 | 0 – 1 | 1966 | **Bridge** (exists; add build lag) | Kandla 1965 / Kaohsiung 1966

 |
| `fdi.ftz.union_curb` | 0–1 | 0.0 | 0.0 – 1.0 | 1966 | Rust (`econ-firms`) + bridge | Political lever

 |

**Data required:** 1962 plant base capacities for the 12 recipes (calibrated so 1962 total manufacturing = 6.8% of GDP), `world.toml` regional FDI pool schedule, and `labour_core` militancy feed into `econ-firms`.

---

## 4. Balance-of-Payments Realism (Fixing the A17 Death Spiral)

### 4.1 Four-Tier Import Priority Waterfall & Exporter Guarantee

Replace the flat licensing cut (`fx.capital_licence_cap` applied across all imports) in `econ-world` with a strict sequential FX allocation waterfall whenever reserve cover $C_t = R_t / M^{\text{3m}}_t$ drops below the licensing threshold `fx.licence_trigger_months` (default **3.0 months**, matching the Planning Board floor).

Let $FX^{\text{avail}}_t$ be the monthly FX budget released for imports:


$$FX^{\text{avail}}_t = X^{\text{tot}}_t + \text{Remit}_t + \text{Aid}^{\text{disb}}_t + \text{FDI}_t - \text{DebtServ}_t + \lambda_R \max\!\big(0,\, R_t - R^{\text{hard}}\big)$$


where $R^{\text{hard}} = 1.0 \times M^{\text{3m}}_t$ is an emergency reserve floor and $\lambda_R = 0.25$/mo prevents instant reserve exhaustion. Allocate $FX^{\text{avail}}_t$ strictly in order:

1. **Tier 1 — Essential Food & Emergency Fuel (`fx_priority = 1`):** `paddy_rice`, `wheat_grains`, emergency kerosene/diesel (`refined_fuels` up to 80% baseline). Minimum ration floor = **0.95** (never cut below subsistence unless total FX hits zero).
2. **Tier 2 — Export-Linked Inputs (`fx_priority = 2`, Hard Non-Starvation Guarantee):** `raw_cashew_nuts`, bonded textile yarns, export packaging, alumina/chemicals earmarked for export recipes, and FTZ intermediates.
* **Ring-Fenced Export Retention Mechanism:** Every exporter automatically retains a legally protected FX replenishment voucher equal to its verified input BOM share $m^{\text{exp}}_r$ of trailing export receipts (up to `fx.export_input_retention = 0.65` of gross export value).
* **Hard Invariant (Assertion in Rust):** Because every active export recipe has positive net FX value added ($m^{\text{exp}}_r < 0.85 < 1.0$), subtracting Tier-2 vouchers directly from gross export receipts *before* general rationing guarantees mathematically that **licensing factor $\ell_{\text{tier2}} \equiv 1.00$ at all reserve levels**. Raw cashew imports and prawn/coir/garment export inputs can never be cut by a Plan reserve crunch.


3. **Tier 3 — Plan Capital Goods & Domestic Industrial Intermediates (`fx_priority = 3`):** `capital_machinery`, non-export `basic_steel`, `fertilisers_chem`, construction FX. Throttled smoothly via $\ell_{\text{tier3}} = \text{clip}\!\big((C_t - 1.5)/1.5,\, 0.35,\, 1.0\big)$ unless funded by tied external project credit ($F^{\text{ext}}_t$, which bypasses Tier-3 rationing 1-for-1). Throttling slows *new* `econ-plan` project starts (`rho_fx`) rather than shutting down existing factories.
4. **Tier 4 — Consumer Goods, Durables & Gold (`fx_priority = 4`):** `liquor_beverages`, non-essential consumer goods, gold (`fx.gold_licence_cap`). Absorbs the first and deepest cut: $\ell_{\text{tier4}}$ drops smoothly from 1.0 (at 3.0 months cover) to **0.10** (at 1.8 months cover).

### 4.2 Crisis Route as Policy Levers (Devaluation, IMF Stand-By, Aid Consortium)

When cover breaches `fx.crisis_trigger_months` (default **2.0 months**), Core v3 raises a halt card (or executes an automated policy rule in headless 10-year runs) offering three historically authentic 1960s levers—matching India 1966, Korea 1964, and Ceylon 1967:

1. **Exchange-Rate Reset / Crawling Peg (`fx.devalue_step` / `fx.regime`):**
* Discrete devaluation step (15–35%, e.g., following September 1962's 15% cut or India's June 1966 36.5% reset) or switch to `fx.regime = crawl` adjusting monthly by $\Delta \ln E_t = \pi^{\text{dom}}_t - \pi^{\text{world}}_t + k_{\text{cov}}\max(0, C^{\text{targ}} - C_t)$.
* **Realistic pass-through & J-curve:** Import prices jump immediately by $\Delta E$, feeding CPI via the import share (~0.25–0.35 pass-through over 3 months); export volumes respond with a 4–6 month lag (`J-curve`), so devaluation alone hurts cover slightly in Months 1–3 before lifting it in Months 6–18.


2. **IMF Stand-By Arrangement (`bop.imf_standby.on`):**
* **FX Injection:** Disburses `bop.imf_months` (default **2.0 months** of imports, ~Rs 32 crore at 1963 trade volume) over 4 quarterly tranches; 4.5% interest, 3-year grace, 3-year repayment.
* **Enforced Conditions (automatically applied to fiscal/monetary levers for 24 months):**
* Treasury deficit cut by **1.5% of GDP** (via cap on `plan.monetise_cap_gdp = 0.01` and/or `tax.sales.rate` +1.5 pp);
* `rbk.bank_rate` raised by **+200 bps**;
* Minimum **15% nominal devaluation** if REER is overvalued by $>10\%$.




3. **Aid-Consortium Programme Credit (`bop.consortium.on` — US / World Bank / UK / Japan):**
* **FX Injection:** Concessional balance-of-payments and non-project industrial-import credit of **1.5–3.0% of GDP/yr** (`bop.consortium_gdp_share`) for 3–5 years (2.5% interest, 10-year grace, 25-year maturity).
* **Enforced Conditions:**
* **Import liberalisation:** Must lift Tier-3/Tier-4 licensing floors (`fx.liberalise_step = 0.30`) and replace quantitative quotas with transparent tariffs (`import.tariff_default` capped at 35%);
* **Export parity:** Eliminates export duties on processed manufactures and holds REER within $\pm 10\%$ of 1962 post-devaluation competitiveness.





### 4.3 Section 4 Levers, Data & Split

| Lever Name | Unit | Default | Range | Earliest Yr | Bridge vs. Rust | Source / Guess |
| --- | --- | --- | --- | --- | --- | --- |
| `fx.priority_waterfall_on` | 0/1 | 1 | 0 – 1 | 1962 | Rust (`econ-world`) | Fixes A17

 |
| `fx.export_input_retention` | share | 0.65 | 0.30 – 0.85 | 1962 | Rust (`econ-world`) + bridge | Korea/Taiwan bonded model

 |
| `fx.licence_trigger_months` | months | 3.0 | 1.5 – 4.5 | 1962 | Rust + bridge | Planning Board 3-mo floor |
| `fx.regime` | enum | `peg` | `peg`, `crawl` | 1962 | **Bridge only** (exists) | Existing

 |
| `fx.crawl_cover_k` | rate/mo | 0.015 | 0.0 – 0.05 | 1963 | **Bridge only** (exists) | Existing

 |
| `fx.auto_devalue_step` | share | 0.15 | 0.05 – 0.35 | 1963 | **Bridge only** (exists) | Existing

 |
| `bop.imf_standby.on` | 0/1 | 0 | 0 – 1 | 1963 | Rust (`econ-world`/`fiscal`) + bridge | Historical IMF tranches |
| `bop.consortium.on` | 0/1 | 0 | 0 – 1 | 1963 | Rust (`econ-world`/`fiscal`) + bridge | Aid-India/Korea Consortium |
| `bop.consortium_gdp_share` | share | 0.020 | 0.005 – 0.040 | 1963 | Rust + bridge | World Bank/US talks |

**Data required:** `fx_priority` tag (1–4) added to every good in `goods.toml`; recipe `export_input_eligible` flag in `recipes.toml`; 1962 opening external debt schedule.

---

## 5. Three Coherent Third Plan Policy Packages (1963–68 Plan, Evaluated 1963–72)

All three packages start from the approved December 1962 canon (GDP Rs 759 crore, reserve cover 4.3 months, tax 6.8% of GDP, deficit -3.5% of GDP, unemployment 8.7%, Second Plan ending 31 July 1963) and retain the seven Planning Board pillars while varying scale, financing, trade openness, and industrial allocation.

### Package (a): Malaysia-Like Export-Led Mixed Economy

*Open agro-industrial base, conservative macro-finance, fast infrastructure, private + joint-venture light industry, preparing to catch the 1972 electronics wave.*

* **Strategy:** Moderate Third Plan expansion (**8.0% of GDP**, ~1.6× Second Plan, ~Rs 310 crore in 1962 prices) concentrated in power (split 55% hydro / 45% fast thermal), Cochin port & roads, irrigation/HYV rice, rubber replanting, and vocational schools—leaving factories largely to private firms, joint ventures, and DFI term lending. Financed prudently by lifting tax/GDP from 6.8% to **9.5%**, launching a 12% compulsory Provident Fund (1.5% of GDP), and securing moderate World Bank/US project aid (1.5–2.0% of GDP), keeping RBK monetisation under **1.2% of GDP**. Competitive crawling peg, zero duties on manufactured exports, open technology licensing, and a Cochin FTZ built from 1966.
* **Expected 1963–72 Outcome Band:**
* Real GDP growth: **5.0–6.5%/yr** (real GDP per head +28–45% by 1972)
* Manufacturing share: **6.8% -> 12–15%**; Export share: **22% -> 24–28%**
* Reserve cover: **3.2–4.5 months** (stays above 3.0-month floor); CPI inflation: **4–6%/yr**
* Public debt: **38–46% of GDP**; External debt: **12–17% of GDP**; Unemployment: **8.7% -> 6.5–8.0%**


* **Key Risks:** Exposed to 1965–70 world rubber and tea price declines; domestic left/union opposition to FTZ rules or estate moderation; slower heavy-industry deepening if private domestic capital hesitates.

### Package (b): Korea-Like State-Led Industrial Push with Directed Credit

*Big Push (~2.1× Second Plan), aggressive domestic savings mobilisation, export-tested directed DFI credit, competitive exchange rate, and massive external project credit.*

* **Strategy:** Large Third Plan (**10.5% of GDP**, ~2.1× Second Plan, ~Rs 410 crore real) front-loading fast thermal + hydro power, Cochin port expansion, serviced industrial estates, technical/ITI training, and joint-sector industrial anchors (textiles/apparel, light engineering, rubber tyres, chemicals, titanium dioxide, ship repair). Financed aggressively: tax/GDP hiked to **11.5%**, Korea-1965-style positive real bank deposit rates + 16% Provident Fund (2.2% of GDP), heavy US/World Bank/consortium credit (**2.8–3.5% of GDP**), and DFI + export-bill rediscounting (`credit.dfi.lakh_pa = 1,500`, `dfi.export_test_on = 1`). Active crawling peg (plus 1966 parity devaluation) and 15% export duty drawbacks keep factories exporting at high utilisation.
* **Expected 1963–72 Outcome Band:**
* Real GDP growth: **6.5–8.2%/yr** (real GDP per head +45–68% by 1972)
* Manufacturing share: **6.8% -> 16–20%**; Export share: **22% -> 28–35%**
* Reserve cover: **2.5–3.8 months** (tight in 1965–67); CPI inflation: **7–11%/yr**
* Public debt: **48–58% of GDP**; External debt: **22–30% of GDP**; Unemployment: **8.7% -> 5.0–6.5%**


* **Key Risks:** Narrow FX margin (a 1-year US/WB aid pause or poor monsoon in 1965–66 forces an IMF stand-by); high political strain in a Westminster parliament—tax hikes + high real interest rates + wage restraint provoke strikes and coalition instability unless backed by a formal **Tripartite Wage-Productivity Pact**.

### Package (c): Indian-Style Public-Sector Heavy Plan

*Double-sized Mahalanobis Plan anchored in capital-intensive SOEs, import substitution, tariff protection, and a defended currency peg.*

* **Strategy:** Large Third Plan (**10.0% of GDP**, ~2.0× Second Plan, ~Rs 390 crore real) tilted toward long-gestation hydro dams (60 mo), heavy SOE plants (FACT, aluminium, basic steel, heavy chemicals), and public administration. Financed by modest tax rise (6.8% -> 8.5%), high bank SLR (35%) crowding out private credit, moderate aid (1.5% of GDP), and heavy Treasury monetisation (**3.0–3.5% of GDP**). Fixed rupee peg (`fx.regime = peg`), high tariffs (45%), no export discipline on DFI, and strict foreign licensing curbs.
* **Expected 1963–72 Outcome Band:**
* Real GDP growth: **3.0–4.2%/yr** (real GDP per head +9–18% by 1972)
* Manufacturing share: **6.8% -> 10–12%** (capital-heavy, low job creation); Export share: **22% -> 13–17%**
* Reserve cover: **1.8–2.8 months** (likely triggers a 1966–67 IMF stand-by + forced devaluation); CPI inflation: **7–10%/yr**
* Public debt: **55–68% of GDP**; External debt: **16–22% of GDP**; Unemployment: **8.7% -> 10.5–12.5%**


* **Key Risks:** High realised ICOR (4.8–5.5) and 3–5 year build lags generate inflation years before output appears; recurring BoP crises; rising educated unemployment erodes parliamentary approval.

### Concrete Lever Settings by Package (Effective 1963-08 Unless Noted)

| Lever | (a) Malaysia-Like Mixed | (b) Korea-Like State Push | (c) Indian-Style Heavy Plan |
| --- | --- | --- | --- |
| `plan.target_gdp_share` | `0.080` | `0.105` | `0.100` |
| `plan.alloc` (power_h / power_t / irr / road+port / fert+fact / edu+hlth) | `0.14 / 0.12 / 0.14 / 0.24 / 0.14 / 0.22` | `0.12 / 0.16 / 0.10 / 0.22 / 0.24 / 0.16` | `0.22 / 0.04 / 0.14 / 0.14 / 0.34 / 0.12` |
| `plan.monetise_cap_gdp` | `0.012` | `0.020` | `0.035` |
| `tax.sales.rate` / `tax.pit_scale` | `+1.5 pp` / `1.20` | `+3.0 pp` / `1.40` | `+1.0 pp` / `1.15` |
| `finance.pf_rate` | `0.12` (1964: `0.15`) | `0.16` (1966: `0.20`) | `0.08` |
| `rbk.bank_rate` / `bank.slr` | `0.055` / `0.25` | `0.075` (pos. real) / `0.22` | `0.045` / `0.35` |
| `credit.dfi.lakh_pa` / `dfi.export_test_on` | `600` / `1` | `1500` / `1` | `400` / `0` |
| `bank.directed_weight.modern_mfg` | `0.25` | `0.45` | `0.15` (SOE-heavy) |
| `aid.scale` / `bop.consortium_gdp_share` | `1.8` / `0.015` | `2.8` / `0.030` | `1.5` / `0.010` |
| `fx.regime` / `fx.crawl_cover_k` | `crawl` / `0.015` | `crawl` / `0.025` | `peg` / `0.000` |
| `import.tariff_default` / `trade.export_subsidy.mfg` | `0.20` / `0.08` | `0.25` / `0.15` | `0.45` / `0.00` |
| `tech.licence_open` / `labour.train_scale` | `0.85` / `1.8` | `1.00` / `2.5` | `0.20` / `1.0` |
| `fdi.ftz` / `fdi.tax_holiday` | `1` (1966) / `60 mo` | `1` (1966) / `60 mo` | `0` / `0 mo` |
| `mfg.avail.*` (1963–65 Kerala lines) | Light/agro/rubber/apparel/prawns/eng | All 12 lines + export push | FACT/aluminium/chem/cement/steel |
| `mfg.path.malaysia_1970s` / `korea_hci` | `1` in **1972** / `0` | `1` in **1972** / `1` in **1973** | `0` / `0` |

### Which Package Can Make Kerala One of the World's Fastest-Growing Economies?

**Package (b) (Korea-like state-led industrial push)** is the only package that can plausibly put Kerala into the top tier of global 1963–75 growth (**6.5–8.2%/yr**, matching Korea/Taiwan and outpacing Malaysia), while **Package (a) (Malaysia-like)** is the highest-probability *politically sustainable* path (**5.0–6.5%/yr**) inside a constitutional monarchy with a Westminster parliament.

For Kerala to execute **Package (b)** without collapsing into an Indian-style debt and inflation trap, **four non-negotiable conditions must hold simultaneously**:

1. **External Credit Continuity (2.8–3.5% of GDP/yr):** The US/World Bank talks opened in late 1962 must convert into multi-year concessional project + programme credit to finance the 1964–67 machinery import hump before manufactured exports mature.
2. **Real Domestic Savings Mobilisation (Tax $\ge 11\%$ of GDP + PF + Positive Real Deposit Rates):** Pushing a 2× Plan on 6.8% tax revenue guarantees monetised inflation and currency overvaluation; domestic savings must fund at least 70% of the Plan.
3. **Export Discipline & Competitive FX:** Directed credit (`dfi.export_test_on = 1`) must reward verified export revenue (not political constituencies), and the RBK must defend real export profitability via a crawling peg rather than defending a nominal rupee parity.
4. **Labour Peace in Tradable & Infrastructure Sectors:** Independent Kerala cannot replicate Park Chung-hee's authoritarian suppression of unions. Achieving Korea-like factory utilisation and attracting 1972+ FDI requires a **parliamentary Tripartite Pact** (trading free education, health, Provident Fund security, and land reform for binding arbitration, no wildcat strikes in ports/power/export estates, and productivity-linked wage growth). Without that pact, high union militancy (`labour_core` / `hartals_core`) stalls private investment and drags Package (b) down toward 3.5–4.5% growth with much higher debt.



*Strategic sequence:* Launching **Package (a)** in the Third Plan (1963–68) while building power, Cochin port, tax capacity, and labour consensus—then adding **Package (b)'s** directed export-credit and HCI/E&E deepening for the Fourth Plan (1968–73)—minimises crisis risk while still beating Malaysia over 1963–80.

---

## 6. Tests & Calibration

### 6.1 Historical Comparator Bands (1963–1975)

Engine runs are checked against empirical ranges from historical Asian comparators (sources: Maddison Project, World Bank WDI historical series, Penn World Table, RBI/CSO, IMF IFS; all bands approximate for 1963–75):

| Comparator | Real GDP Growth (%/yr) | Gross Fixed Inv. (% of GDP) | Mfg. Share of GDP (1963 -> 1975) | Export Share of GDP (%) | Reserve Cover (months) | Closest Kerala Package |
| --- | --- | --- | --- | --- | --- | --- |
| **India** | 3.1 – 4.0% | 14 – 17% | 13% -> 15% | 4 – 6% | 1.5 – 3.5 mo (1966 crunch) | Package (c) |
| **Ceylon / Sri Lanka** | 3.2 – 4.3% | 13 – 16% | 11% -> 14% | 22% -> 16% (ToT decline) | 1.2 – 2.5 mo | Unreformed baseline |
| **Malaya / Malaysia** | 6.0 – 7.2% | 16 – 23% | 9% -> 17% | 42 – 46% | 5.0 – 8.0 mo | Package (a) |
| **South Korea** | 8.5 – 9.8% | 15% -> 26% | 14% -> 26% | 5% -> 28% | 2.0 – 4.0 mo (heavy debt) | Package (b) |
| **Taiwan** | 9.0 – 10.2% | 16% -> 28% | 20% -> 34% | 18% -> 42% | 3.5 – 6.5 mo | Package (b) + high savings |
| **Kerala 1962 Base** | *2.3% (current bug)* | *~10–12%* | *6.8%* | *22%* | *4.3 mo* | Baseline cutover

 |

*(Note: Because Kerala starts in 1962 with a lower manufacturing base [6.8%] and higher initial export share [22% primary] than Korea, a successful Package (b) run should land around **6.5–8.2%/yr** growth and **16–20%** manufacturing by 1972 rather than Taiwan's 34%.)*

### 6.2 Five-Year Lever-Response Test Suite (1963–1968, Fixing G7)

Run each test headless for 60 months from `runs/v3-approved/1962-12/sim.pkl` with shocks off and normal rain, varying **one** lever against the neutral Second-Plan baseline (re-anchored to ~2.8–3.2%/yr once Sections 1–4 are live). Every test must pass both direction and 5-year magnitude bounds:

| Test ID & Lever Perturbation | 5-Yr Real GDP Growth ($\Delta$ pp/yr) | 1968 Mfg. Share ($\Delta$ pp) | 1968 CPI vs. Base | 1968 Reserve Cover | Red-Flag Failure Condition |
| --- | --- | --- | --- | --- | --- |
| **T1: BoP Stress (A17 Guard)** `plan.target_gdp_share = 0.10`, `aid.scale = 1.0` (no extra aid) | `-0.8 to +0.4` | `-0.5 to +1.0` | `+12% to +30%` | `1.5 – 2.4 mo` | **FAIL** if monthly exports fall $>15\%$ in any single month or cashew output drops $>20\%$ |
| **T2: Financed Plan Expansion** `plan.target_gdp_share = 0.09`, tax +2pp, `aid.scale = 2.0`, `finance.pf_rate = 0.14` | `+0.9 to +1.8` | `+1.5 to +3.0` | `+2% to +10%` | `2.8 – 4.2 mo` | **FAIL** if growth $\le 0$ (dead capacity channel) or CPI rises $>25\%$ |
| **T3: Monetised Plan (Inflation Check)** `plan.target_gdp_share = 0.09`, no tax/PF/aid, `plan.monetise_cap_gdp = 0.04` | `+0.1 to +0.7` | `+0.2 to +1.2` | `+20% to +45%` | `1.6 – 2.5 mo` | **FAIL** if CPI matches T2 (missing monetary transmission) or economy collapses |
| **T4: Directed Credit + Export Discipline** `credit.dfi.lakh_pa = 1000`, `dfi.export_test_on = 1`, `mfg.avail.* = 1` | `+0.6 to +1.3` | `+2.0 to +4.0` | `-2% to +5%` | `+0.4 to +1.2 mo` | **FAIL** if $\Delta$ growth $< +0.3$ pp/yr (dead credit/export channel) |
| **T5: Undirected DFI Patronage** `credit.dfi.lakh_pa = 1000`, `dfi.export_test_on = 0` | `-0.1 to +0.4` | `+0.5 to +1.5` | `+4% to +12%` | `-0.5 to +0.1 mo` | **FAIL** if it beats T4 (discipline lever ineffective) |
| **T6: Tech Licensing & Vocational Push** `tech.licence_open = 1.0`, `labour.train_scale = 2.5`, `tfp.edu_scale = 1.2` | `+0.4 to +0.9` | `+0.8 to +2.0` | `-4% to +1%` | `+0.2 to +0.8 mo` | **FAIL** if TFP exceeds 3.5%/yr or growth $< +0.25$ pp/yr |
| **T7: Crawling Peg + Export Drawback** `fx.regime = crawl`, `trade.export_subsidy.mfg = 0.12` | `+0.5 to +1.1` | `+1.5 to +3.0` | `+4% to +12%` | `+0.6 to +1.5 mo` | **FAIL** if exports shrink as % of GDP or J-curve lags $>12$ mo |
| **T8: IMF Stand-By + Consortium Crisis** Triggered from T1 at 1966 cover $< 2.0$ mo | `-0.6 to +0.2` (Yr 1–2), then `+0.8` | `+0.5 to +1.5` | `+8% to +18%` | Recovers to `> 3.0 mo` in 18 mo | **FAIL** if cover stays $< 2.0$ mo or deficit fails to tighten |
| **T9: Era-Gate Enforcement** Set `mfg.path.korea_hci = 1`, `mfg.path.malaysia_1970s = 1` in 1963 | `0.0` (exact) | `0.0` (exact) | `0.0%` | `0.0 mo` | **FAIL** if any 1972+ recipe opens before its `earliest_year` |
| **T10: Full Package (b) Plausibility Cap** All Package (b) levers active, 1963–72 (10 yrs) | `6.5 – 8.2%/yr` abs. | `16 – 20%` abs. | `7 – 11%/yr` | `2.5 – 3.8 mo` | **FAIL** if real growth $> 10.0\%$/yr (unbounded TFP) or $u < 3.5\%$ in 1972 |

Implementation should proceed strictly down the Master Build Order (Priority 1 -> 5): fixing the BoP waterfall and exposing existing bridge levers first removes the 1968 crash immediately, after which adding `econ-plan`, the 12 Kerala 1960s recipes, and bounded `econ-tfp` lets the engine earn Malaysia- or Korea-tier growth strictly through capital formation, financed savings, export competitiveness, and labour reallocation.