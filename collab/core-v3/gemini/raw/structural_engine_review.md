The overnight W1–W5 build solved the hardest engine defect—eliminating the 1968 collapse (and rightly tracing it to fuel rationing halting Cochin port) while making financed vs. monetised Plans diverge sharply (T2 at 3.5% vs. T3 at 0.3%). Four coupled gaps now hold `pkg_a` and `pkg_b` down at 4.0–4.2% while piling reserves to 19–25 months and erasing public/external debt: (1) missing capacity-driven export supply (D-220), (2) a residual import rule that collapses imports from 29% to 14–17% of GDP, (3) an unused Plan capital-goods FX share plus Provident Fund savings booked as a memo rather than debt, and (4) missing economy-wide education/land productivity feeds.

---

## 1. Verdict on Each Departure (1–3)

| Departure | Verdict | Specific Action & Reasoning |
| --- | --- | --- |
| **1. Class table ignores ICOR, FX share, dep.** | **Split: Keep ICOR/dep; BUILD FX share** | Keeping ICOR and depreciation in the target recipes avoids duplicate parameters—*provided* `public_factories` and `power_hydro` map to distinct light- vs. heavy-ICOR recipes so `pkg_c` actually carries a higher ICOR than `pkg_a`/`pkg_b`. **Must build** a dedicated Plan capital-goods import line using class `fx_share` (Tier 3): a hydro dam's *operating* recipe imports ~2% fuel, but 40% of its *construction* bill is imported turbines, penstock steel, and switchgear. |
| **2a. Capacity-driven export supply (D-220)** | **BUILD AS DESIGNED** | Highest-impact omission. Without it, new factories hit domestic demand saturation, forcing `pkg_b` into higher unemployment (10.3%) and shrinking exports (15% of GDP) despite 21.7% investment.

 |
| **2b. Land-tenure & education TFP feeds** | **BUILD AS DESIGNED** | Without them, policy TFP touches only the 7% manufacturing base; agriculture (~45%) and services (~40%) stay pinned to exogenous drift. |
| **2c. School seats into `education_core**` | **CHANGE (keep lightweight)** | Do not refactor `education_core` away from teacher capacity. Have commissioned `schools` add classroom-backed teacher-post headroom (`edu.plan_posts_add`) via the bridge so Plan school spending raises cohorts without a core rewrite. |
| **2d. Provident Fund as memo (not liability)** | **BUILD AS DESIGNED (Critical fix)** | Booking PF only as a memo treats 1.5–2.5% of GDP/yr in worker retirement deductions as free fiscal revenue. That single shortcut explains why `pkg_a`/`pkg_b` show `+1.4% to +2.1%` Treasury surpluses and `7–9%` public debt. Book PF as a `Gov -> Hh` non-market domestic debt liability paying 4.0–5.0% interest (Malaysia EPF / Singapore CPF model).

 |
| **2e. Era gates physical conditions** | **BUILD LATER (pre-1972)** | Date-only gates suffice for 1963–71 runs. Add `power_mw`, `port_kt`, and `S4_share` checks before 1972–80 runs so an economy that skipped infrastructure cannot unlock Bayan Lepas E&E or Korea HCI on 1 January 1972. |
| **3a. Consortium cover cap (6 mo)** | **CHANGE -> 4.5 mo** | Too generous; no 1960s consortium disbursed BoP programme credit at 5–6 months cover (details in Sec. 6). |
| **3b. Prepay ext debt > 6 mo at 10%/mo** | **CHANGE -> Split by debt type** | Wiping out 3% concessional 25-year project loans by 1968–69 is historically and financially wrong (details in Sec. 5 & 6). |
| **3c. Crawl lower edge follows licence trigger** | **KEEP** | Clean fix—cured the T7 stall (1.5% -> 2.8%).

 |
| **3d. Crawl PPP weight = 1.0 in (a)/(b)** | **CHANGE -> 0.75–0.85** | At 1.0 + 0.25 pass-through, domestic cost shocks loop into depreciation and back into CPI, pushing `pkg_b` CPI to 883.

 |
| **3e. 0.25 devaluation pass-through** | **KEEP** | Hits the empirical India 1966 / Ceylon 1967 midpoint (+9% CPI/yr on a 30% devaluation).

 |
| **3f. India export tariff in Rust trade** | **KEEP** | Closes a genuine trade-bridge gap. |

**Will adding Plan class `fx_share` (Tier 3) alone bring cover into our bands?**
**No—it closes only ~25–30% of the reserve surplus.** On a 10% of GDP Plan, a 30–35% average capital-goods FX share adds ~3.2% of GDP in gross imports (~2.0–2.5% of GDP net of what recipes already import). Yet total imports fell by **12–15% of GDP** (from 29% to 14–17%). Cover would drop from 19–25 months to roughly **10–14 months**, still far above 2.5–4.5 months, until the residual import rule (Sec. 2) is replaced.

---

## 2. The Import Side: Replacing Residual Imports

### Why Residual Imports Break a 1960s Coastal Economy

Computing imports as a residual of home supply (`max(0, D - S_dom)` minus tariff-elastic Armington) assumes domestic output is a close substitute for imports. For a 23-million coastal kingdom with a **29% import/GDP ratio** in 1962, that fails structurally: Kerala cannot substitute domestic goods for crude oil/kerosene, coking coal, heavy hydro turbines, raw East African cashews, long-staple cotton, rock phosphate, or alloy steel regardless of a 20–45% tariff. Under a residual rule, growing domestic GDP by 4%/yr behind 20–45% tariffs mechanically collapses imports to 14–17% of GDP, turning a structural remittance-financed trade deficit into a permanent current-account surplus.

### Four-Class Structural Import-Demand Rule (`econ-world`)

Compute desired real imports $M^{\text{des}}_{g,t}$ by functional class *before* Tier 1–4 FX licensing, anchoring each class to its 1962 cutover import share so 1962 replays unchanged:

1. **Food & Staples (`paddy_rice`, `wheat_grains`, `sugar`, `other_food`):** Deficit-fill with inelastic price response:

$$M^{\text{food}}_{g,t} = \max\!\big(\mu^{\min}_g D_{g,t},\; D_{g,t} - S^{\text{dom}}_{g,t}\big) \cdot \left(\frac{P^M_{g,t}}{P^D_{g,t}}\right)^{-\sigma^{\text{food}}_g}, \qquad \sigma^{\text{food}}_g \in [0.25, 0.45]$$



Rice imports shrink *only* if irrigation/HYV physically raises domestic paddy output faster than population + income growth ($\eta_Y \approx 0.65$).
2. **Industrial Intermediates & Fuels (`refined_fuels`, `raw_cashew_nuts`, `fertilisers_chem`, `basic_metals`, `raw_cotton_yarn`, `industrial_chemicals`):** Driven by **real sectoral output** via technical BOM import intensity $a^{\text{imp}}_{r,g}$, with low tariff elasticity:

$$M^{\text{int}}_{g,t} = \left(\sum_r a^{\text{imp}}_{r,g}\, Q_{r,t}\right) \cdot \phi^{\text{IS}}_{g,t} \cdot \left(\frac{P^M_{g,t}}{P^D_{g,t}}\right)^{-\sigma^{\text{int}}_g}, \qquad \sigma^{\text{int}}_g \in [0.15, 0.40]$$



As manufacturing scales up, intermediate imports grow **faster than GDP** ($\eta_Y \approx 1.15\text{–}1.35$). Domestic import substitution ($\phi^{\text{IS}}_{g,t}$) declines *only* when specific upstream recipes commission (e.g., FACT fertiliser, Alupuram aluminium), bounded by a hard technical floor $\phi^{\text{IS}}_{\min,g} \in [0.35, 0.70]$ (FACT still imports rock phosphate/naphtha; steel/engineering still imports special alloys).
3. **Capital Goods & Machinery (`capital_machinery`, `electrical_gear`, `transport_equipment`):** Tied directly to **real gross fixed investment** (Plan classes via `fx_share_p` + private investment via sector equipment import share $m^{\text{cap}}_s$: 0.32–0.45 for modern mfg/power/ports, 0.04 for housing/farming):

$$M^{\text{cap}}_t = \left(\sum_p m^{\text{fx}}_p I^{\text{plan}}_{p,t} + \sum_s m^{\text{cap}}_s I^{\text{priv}}_{s,t}\right) \cdot \phi^{\text{IS}}_{\text{mach},t} \cdot \left(\frac{P^M_{\text{cap},t}}{P^D_{\text{cap},t}}\right)^{-\sigma^{\text{cap}}}, \qquad \sigma^{\text{cap}} = 0.35$$



Investment elasticity is **1.0**; raising `I/Y` from 15.6% (`size1`) to 22–25% (`pkg_b`) raises machinery imports directly by +2.5–3.5% of GDP. Tariffs raise capex rupee costs rather than eliminating machinery imports ($\phi^{\text{IS}}_{\text{mach}} \ge 0.55$).
4. **Consumer Goods & Textiles (`cloth`, `other_consumer`, `durables`, `gold`):** Standard Armington with luxury income elasticity—the **only** category where 20–45% tariffs heavily compress volume:

$$M^{\text{cons}}_{g,t} = \mu_{g,0}\, C^{\text{real}}_t \cdot \left(\frac{Y^{\text{pc}}_t}{Y^{\text{pc}}_0}\right)^{\eta^{\text{cons}}_g - 1} \cdot \left(\frac{P^M_{g,t}}{P^D_{g,t}}\right)^{-\sigma^{\text{cons}}_g}, \qquad \eta^{\text{cons}}_g \in [1.1, 1.4], \;\; \sigma^{\text{cons}}_g \in [1.0, 1.6]$$



### 1960s Empirical Import Benchmarks (Guides)

Sources: Houthakker & Magee (1969), Khan (1974), IMF IFS, and World Bank 1960s country reports (approximate 1960–72 ranges):

| Economy | Import Share of GDP | Income Elasticity ($\eta_Y$) | Aggregate Price Elasticity ($\sigma_P$) | Capital Goods + Intermediates Share of Imports | Relevance to Kerala (29% M/GDP in 1962) |
| --- | --- | --- | --- | --- | --- |
| **India** | 5 – 7% | 1.1 – 1.4 | -0.40 to -0.70 | 65 – 75% | Large closed continental market; shows low price elasticity of capex/intermediates |
| **Ceylon** | 22 – 30% (18% rationed) | 0.9 – 1.1 | -0.50 to -0.80 | 35 – 45% (food 40–45%) | Closest 1962 structure (island/coastal, rice deficit, plantation exports) |
| **Malaya / Malaysia** | 38 – 45% | 1.0 – 1.2 | -0.60 to -1.00 | 55 – 65% | Open rival; growth kept M/GDP high rather than collapsing it |
| **South Korea** | 14% -> 26% (1963–72) | 1.3 – 1.6 | -0.50 to -0.85 | 70 – 80% | Industrial takeoff **raised** M/GDP via machinery + bonded export inputs |

Under this rule, `pkg_a`/`pkg_b` hold Kerala's import share at **23–28% of GDP** (shifting composition from rice/cloth toward machinery, fuels, and export inputs), while `pkg_c`'s 45% tariffs compress consumer imports to **19–22%** without erasing capital-goods FX demand.

---

## 3. Capacity-Driven Export Supply (D-220)

Wire a compact **Profit-Gated Export-Order Book** directly into `econ-world` and `econ-prod` for all export-oriented industrial and agro-processing recipes (everything in `malaysia_1960s`, newly commissioned Third Plan export factories, and FTZ lines; strictly zero for cutover capacity so 1962 replays identically):

### Equations

1. **Exportable Capacity Base:** For each export-oriented recipe $r$ producing good $g$, define incremental exportable capacity above 1962 cutover:

$$K^{\text{exp}}_{r,t} = \chi^{\text{exp}}_r \cdot \max\!\big(0,\; K_{r,t} - K_{r,0}\big) + K^{\text{fdi}}_{r,t}$$



where $\chi^{\text{exp}}_r \in [0.25, 0.85]$ is the recipe's export orientation (0.85 for prawn freezing/cashew drums/apparel, 0.70 for powered coir, 0.45 for TiO2, 0.25 for rubber tyres and light engineering).
2. **Profit-Gated Monthly Export Orders:**

$$X^{\text{ord}}_{r,t} = K^{\text{exp}}_{r,t} \cdot u^{\text{exp}}_0 \cdot \psi^{\text{mkt}}_{r,t} \cdot \text{clip}\!\left(\left(\frac{P^{\text{exp,net}}_{g,t}}{\max\!\big(\text{UC}_{r,t}(1 + \mu^{\min}_r),\, 10^{-4}\big)}\right)^{\varepsilon^{\text{comp}}_r},\; 0.0,\; u^{\max}_r\right) \cdot \left(\frac{D^w_{g,t}}{D^w_{g,0}}\right)^{\eta^w_g} \cdot \min\!\big(\rho^{\text{port}}_t,\, \ell^{\text{tier2}}_t\big)$$


* **Net export parity price:** $P^{\text{exp,net}}_{g,t} = E_t P^w_{g,t}(1 - \tau^{\text{exp}}_g + s^{\text{exp}}_g) - c^{\text{freight}}_g$ (incorporating export duties, duty drawbacks/subsidies $s^{\text{exp}}_g$, and Cochin port cost).
* **Profitability brake:** Comparing $P^{\text{exp,net}}_{g,t}$ against actual domestic unit cost $\text{UC}_{r,t}(1 + \mu^{\min}_r)$ automatically throttles orders if inflation/wages outpace the exchange rate, while booming exports whenever a competitive crawl or higher TFP improves margins.


* **Market-entry ramp:** $\psi^{\text{mkt}}_{r,t} = 1 - \exp(-t_{\text{active}} / \tau^{\text{mkt}}_r)$ ($\tau^{\text{mkt}} = 12$ months, cut to 6 months when `dfi.export_test_on == 1` or `fdi.ftz == 1`) prevents instant 1-month export jumps when a plant commissions.
* **Production clearing:** Set demand-led planned output to $Q^{\text{plan}}_r = \min(Q^{\max}_r,\; Q^{\text{dom\_plan}}_r + X^{\text{ord}}_{r,t})$. Commissioned export plants now run at 80–95% utilisation whenever competitive and pull workers out of unemployment without waiting for domestic demand.





### World Demand & Elasticity Parameters for Kerala's Goods (1963–75)

| Export Group | 1962 Kerala World Share | World Demand Growth ($g^w$, /yr) | World Income Elast. ($\eta^w$) | World Price Elast. ($\varepsilon^d$) | Kerala Supply/Comp. Elast. ($\varepsilon^{\text{comp}}$) | Mechanism / Source |
| --- | --- | --- | --- | --- | --- | --- |
| **Cashew kernels** | 65–75% (price-maker) | 4.5% | 1.0 | 0.65

 | 0.85 | Inverse world demand; Tier-2 raw-nut retention

 |
| **Coir yarn & matting** | 55–65% (price-maker) | 1.5% (-1.0% synth)

 | 0.5 | 1.05

 | 1.20 | Powered matting shifts into elastic floor-covering niche |
| **Tea** | ~5% (price-taker) | 2.2% | 0.5 | 0.40 | 0.60 | Estate-constrained; sluggish OECD demand |
| **Natural rubber** | <1% (price-taker) | 3.5% | 0.9 | 1.50 | 0.80 | Higher value when diverted into `rubber_tyres_goods` |
| **Marine / frozen prawns** | <2% (price-taker) | **9.5%** | **1.8** | 1.60 | **2.00** | US/Japan 1960s frozen-shrimp boom; top agro-export driver |
| **Spices (pepper/cardamom)** | 25–35% (partial maker) | 3.0% | 0.7 | 0.45

 | 0.90 | Inverse demand for pepper; spice oils add elastic value |
| **Light manufactures** *(apparel, tyres, TiO2, light eng., canned food)* | <0.1% (pure taker) | **11.0%** | **2.0** | >3.0 | **2.20** | Extensive margin (Korea/Taiwan/HK 1960s engine) |

---

## 4. Why the Packages Land at 3.8–4.2% Instead of 5–8%

Checking your reading against the 6, 6A, and 6B diagnostics:

1. **Missing D-220 export vent + contractionary crawl (~40% of the gap):** In 6B, `pkg_b` had the highest investment (21.7%) and manufacturing share (11.4%), yet **grew slower than `pkg_a` (4.0% vs. 4.2%) with 10.3% unemployment and CPI 883**. Without D-220, new factories had only the domestic market, which was simultaneously compressed by `pkg_b`'s heavy taxes (+3 pp sales, 1.40 PIT), 16–20% PF payroll deduction, and 0.25 pass-through inflation from a `PPP = 1.0` crawl. With inelastic export volumes, depreciation was *contractionary*.


2. **Closed-economy residual imports flatlining `pkg_c` upward (~25% of the gap):** Because residual imports collapsed from 29% to 15% of GDP under `pkg_c`'s 45% tariffs, `pkg_c` got a large domestic Keynesian boost with zero FX penalty (8.6 months cover, 0% external debt)—eliminating the BoP and inflation crunch that historically held Indian-style heavy Plans to 3–4%.


3. **Unwired economy-wide TFP feeds & passive DFI (~20% of the gap):** Your reading on the 7% manufacturing base is right for T4–T6 (+0.0x pp): applying `tfp.lbd` and `tfp.tech_imp` to 7% of GDP cannot move aggregate growth by 1 pp until manufacturing expands to 15–20% *and* until `tfp.edu_scale` + `tfp.land_scale` (unbuilt) operate on the other 90% of GDP (farming and services). In addition, `credit.dfi.lakh_pa` currently substitutes for internal funds rather than crowding in new private factory starts (`credit.dfi.crowd_in = 1.35`). **The bounded TFP caps (`gmax`) are *not* the bottleneck**—none of the runs came close to hitting them.


4. **Incomplete 1960s light-export recipe set & uniform realised ICOR (~15% of the gap):** `malaysia_1960s` only unlocked 5 agro/tyre lines, omitting the low-ICOR, high-employment 1960s export workhorses (`textiles_export_apparel` ICOR 2.2, `light_eng_electrical` ICOR 3.4, `travancore_tio2`). Meanwhile, all three packages delivered ~20–22% investment for ~4% growth—an implied aggregate ICOR of ~5.2 across the board because `pkg_a`/`pkg_b` could not tilt investment into fast-turnover, high-utilisation export factories.

### The Three Changes That Separate (a), (b), and (c) Without Tuning

1. **Build D-220 (Export-Order Book) + add `textiles_export_apparel`, `light_eng_electrical`, and `travancore_tio2` to 1963–64 unlockables:** Lets `pkg_a` and `pkg_b` run new factories at high utilisation on global demand, turning the crawl expansionary and lifting manufacturing to 13–19% and exports to 24–33%.
2. **Replace residual imports with the 4-class import rule + wire Plan class `fx_share` (Tier 3) + book PF as a ledger liability:** Restores a 22–28% import share, puts realistic FX and debt discipline back on `pkg_c` (dropping its cover from 8.6 to 2–3 mo and growth to 3.1–3.8%), and brings public/external debt in all three packages into plausible ranges.
3. **Wire `education_core`/`land_core` into `econ-tfp` + add DFI private investment crowding-in (`credit.dfi.crowd_in`) + lower `fx.crawl_ppp_weight` to 0.75–0.85:** Makes T4–T6 move aggregate growth meaningfully (+0.4–1.0 pp in 5 years) and breaks the `pkg_b` CPI-depreciation feedback loop.

---

## 5. Reserve Policy Above 6 Months: Engine Rules vs. Halt Levers

Historically, 1960s Asian monetary authorities did **not** burn surpluses prepaying cheap 25-year 2.5–3.0% World Bank/IDA loans at 6 months cover. Bank Negara Malaysia held **6–9 months** of cover as a commodity-price buffer while keeping tariffs low and sterilising via EPF/Treasury bills; Taiwan (CBC) stopped drawing US aid (1965), dismantled quantitative import licensing, sterilised inflows, cut intermediate tariffs, and avoided aggressive revaluation to protect exporters.

### Automatic Engine Rules (RBK / Treasury Operational Plumbing)

1. **Stop non-project BoP drawings early:** Taper `bop.consortium` smoothly from 100% (at cover $\le 3.0$ mo) to **0% at `bop.consortium_cover_cap = 4.5` months**; halt IMF stand-by drawings above **3.5 months**. Tied project loans continue strictly against project disbursements.
2. **Full import-licence liberalisation:** Already automatic above `fx.licence_trigger_months = 3.0` months (`ell = 1.0`).
3. **FX sterilisation (`rbk.sterilise_share`):** Above **5.5 months** cover, RBK automatically sterilises `0.65` of monthly reserve accumulation by selling Treasury/RBK bills to commercial banks (preventing surplus FX from inflating broad money and CPI).
4. **Tiered external debt prepayment:**
* **IMF stand-by & short-term/commercial external debt:** Auto-prepay at `0.05/mo` of excess reserves above **6.0 months** cover (`rbk.prepay_short_cover = 6.0`).
* **Long-term concessional project debt (2–3% World Bank/US-AID):** **Do not auto-prepay below 9.5 months cover** (`rbk.prepay_concessional_cover = 9.5`), and cap at `0.02/mo` (respecting 5-year grace periods).



### Halt / Policy Levers (Cabinet / Parliament Decisions — Never Silent Auto-Rules)

* **Surplus Advisory Halt (`rbk.cover_surplus_halt = 7.5` months for 6 consecutive months):** Raises a Cabinet/Budget review card presenting three authentic 1960s choices:
1. **Tariff cut** (`import.tariff_default` stepped down -5 to -10 pp, or zeroing duties on industrial intermediates/machinery) — lowers domestic CPI and boosts export competitiveness.
2. **Plan / Private Capex Acceleration** (lift `plan.target_gdp_share` +1–2% of GDP or expand DFI machinery import credit) — converts idle FX into real productive capacity.
3. **Currency Revaluation / Upper Crawl Band** (`fx.peg_rate` -5% or enable `fx.crawl_hi_cover = 8.0` with gentle max appreciation `-0.15%/mo`) — explicitly framed as an inflation-vs.-exporter trade-off.



---

## 6. Checks on Parameters & D-217 to D-224

* **0.25 devaluation pass-through (A5, V3-362): REASONABLE — KEEP.** Producing +9% CPI in 12 months for a 30% devaluation sits right on the empirical India 1966 / Ceylon 1967 midpoint. Verify two details: (a) keep **rationed rice** (`ration.issue_price`) exempt from automatic pass-through so the fiscal food subsidy absorbs the landed-cost jump until Parliament changes the issue price, and (b) distribute pass-through across 3–6 months (`lambda_pt = 0.25–0.30/mo`) rather than a 1-month spike.


* **6-month prepayment ceiling (`rbk.prepay_share = 0.10/mo`, D-222): CHANGE.** Prepaying 10% of excess reserves every month wiped out Kerala's entire concessional external debt by 1968–69 (`Ext debt = 0%` in all three packages). That is both historically implausible and financially backward (retiring 3% IDA loans while borrowing domestically at 4.25–7.5%). Replace with the tiered rule in Section 5.


* **6-month consortium cap (`bop.consortium_cover_cap = 6.0`, D-222): TIGHTEN TO 4.5 MONTHS.** Consortia bridge BoP shortfalls; disbursing programme credit at 5.5 months cover artificially inflated reserves before prepayment kicked in.
* **Contradictions & Red Flags in D-217 to D-224:**
1. **PF booked as memo (major contradiction):** Violates stock-flow consistency and erased 15–25% of GDP of domestic public debt while generating fake `+2.1%` Treasury surpluses. Must become a ledger liability (`Gov -> Hh`).


2. **Unused Plan `fx_share` (major contradiction):** Understates Plan imports by 2.0–3.0% of GDP and hides `pkg_c`'s heavy-industry FX cost.
3. **`fx.crawl_ppp_weight = 1.0` in (a)/(b) (over-shoot):** Combined with 0.25 pass-through and no D-220, it pushed `pkg_b` CPI to 883 and stalled growth. Lower to `0.75–0.85`.


4. **Uninvestigated population jump in 6B (urgent bug check):** In 6B, `size1` annual growth *fell* from 2.9% (6A) to 2.4% (6B), yet 1972 real GDP *per head* jumped from 110 to **116** (`+5.5%` higher per head despite slower growth!). That implies a massive price-driven shift in population (~8–10% fewer people in 10 years just from a lower CPI of 569 vs. 607). Audit the CPI -> `demography_core` mortality/migration link before locking 1963 canon.


5. **1960s path scope:** Adding `textiles_export_apparel`, `light_eng_electrical`, and `travancore_tio2` to `malaysia_1960s` / `korea_1960s` recipes is needed so `pkg_b` has an industrial export engine beyond agro-processing and tyres.



---

## 7. Levers, Bridge-vs-Rust Split, Build Order & Expected 6B Table Shift

### Build Order by Effect & Implementation Split

| Order | Build Item | Bridge Only (`econ_rs_bridge.py`) | Rust Engine (`kerala_econ`) | Primary Mechanism Unlocked |
| --- | --- | --- | --- | --- |
| **1** | **D-220 Capacity-Driven Export Supply + 3 Missing 1960s Recipes** | Route new export-order levers & unlock `textiles_export_apparel`, `light_eng_electrical`, `travancore_tio2` in presets | Add profit-gated `X_ord` + market ramp in `econ-world`/`econ-prod`; add 3 recipes to `recipes.toml` | Separates `pkg_a` (+1.2 pp) & `pkg_b` (+2.2 pp) from `pkg_c`; lifts exports to 24–33% & mfg to 13–19% |
| **2** | **4-Class Structural Import Rule + Plan `fx_share` (Tier 3)** | Expose `import.struct_on`, `plan.fx_import_on`, cap-goods/intermediate floors | Replace residual import logic in `econ-world`; post `sum(fx_share * E_plan)` to Tier-3 imports | Keeps M/GDP at 22–28%; cures 19–25 mo reserve pile; restores BoP constraint on `pkg_c` |
| **3** | **Provident Fund Ledger Liability + Tiered Reserve Rules** | Wire `bop.consortium_cover_cap = 4.5`, tiered prepay levers, `rbk.cover_surplus_halt`, `fx.crawl_ppp_weight = 0.80` | Post PF deductions as `Gov -> Hh` non-market debt (4.5% coupon) in `econ-fiscal`/`ledger`; split short vs. concessional prepay | Restores realistic public debt (32–60%) & external debt (11–26%); ends fake Treasury surpluses |
| **4** | **Education & Land TFP Feeds + DFI Crowding-In** | Pass `education_core` ($\bar{S}_t, h^{\text{tech}}_t$), `land_core` ($\theta^{\text{ten}}_t$), and `schools` teacher-post relief monthly | Wire feeds into `econ-tfp`; add `credit.dfi.crowd_in` to private investment in `econ-firms` | Makes T4–T6 move 5-yr GDP by +0.4 to +1.0 pp across full economy (not just 7% mfg) |
| **5** | **6B Population-Price Bug Audit + Era-Gate Physical Checks** | Audit CPI -> `demography_core` feed; add `power_mw`/`port_kt`/`S4` checks on 1972+ gates | None (bridge/v3 side) unless Rust exports a mis-scaled CPI deflator | Fixes anomalous 6B per-capita jump (`110 -> 116`) before canon start |

### New & Modified Lever Specifications

| Lever Name | Unit | Default | Range | Earliest Yr | Bridge vs. Rust |
| --- | --- | --- | --- | --- | --- |
| `trade.export_order.on` | 0/1 | 1 (from 1963-01) | 0 – 1 | 1963 | Rust (`econ-world`/`prod`) + bridge |
| `trade.export_order.comp_elast` | elasticity | 2.0 (by group) | 0.5 – 3.0 | 1963 | Rust + bridge |
| `trade.export_order.mkt_tau_mo` | months | 12.0 | 3.0 – 24.0 | 1963 | Rust + bridge |
| `trade.export_subsidy.<sec>` | share | 0.0 (a: 0.08, b: 0.15) | 0.0 – 0.20 | 1963 | Rust + bridge |
| `import.struct_on` | 0/1 | 1 (from 1963-01) | 0 – 1 | 1963 | Rust (`econ-world`) + bridge |
| `import.int_sigma` / `import.cap_sigma` | elasticity | 0.30 / 0.35 | 0.10 – 0.70 | 1963 | Rust + bridge |
| `import.is_floor_mach` | share floor | 0.55 | 0.35 – 0.85 | 1963 | Rust + bridge |
| `plan.fx_import_on` | 0/1 | 1 (from 1963-01) | 0 – 1 | 1963 | Rust (`econ-plan`/`world`) + bridge |
| `finance.pf_is_debt` | 0/1 | 1 (from 1963-01) | 0 – 1 | 1963 | Rust (`econ-fiscal`/`ledger`) + bridge |
| `finance.pf_interest_rate` | /yr | 0.045 | 0.03 – 0.07 | 1963 | Rust + bridge |
| `bop.consortium_cover_cap` | months | **4.5** (was 6.0) | 3.0 – 6.0 | 1963 | **Bridge only** (exists in Rust) |
| `rbk.prepay_short_cover` / `rbk.prepay_short_share` | mo / share | 6.0 / 0.05 | 4.5–8.0 / 0–0.10 | 1963 | Rust (`econ-world`) + bridge |
| `rbk.prepay_concessional_cover` / `share` | mo / share | 9.5 / 0.02 | 7.0–12.0 / 0–0.05 | 1963 | Rust + bridge |
| `rbk.sterilise_share` | share | 0.65 (above 5.5 mo) | 0.0 – 0.90 | 1963 | **Bridge only** (exists in Rust) |
| `rbk.cover_surplus_halt` | months | 7.5 (6-mo avg) | 6.0 – 10.0 | 1963 | **Bridge / Core v3 halt** |
| `fx.crawl_ppp_weight` | weight | **0.80** in (a)/(b) | 0.40 – 1.00 | 1963 | **Bridge only** (exists in Rust) |
| `credit.dfi.crowd_in` | multiplier | 1.35 | 1.0 – 1.8 | 1963 | Rust (`econ-firms`) + bridge |
| `tfp.edu_feed_on` / `tfp.land_feed_on` | 0/1 | 1 (from 1963-01) | 0 – 1 | 1963 | Rust (`econ-tfp`) + bridge feeds |

### Expected Effect on the Section 6B Results Table (1963–72, Un-Tuned)

| Metric (1963–72) | (a) Malaysia-like *(6B -> Post-Fix)* | (b) Korea-like *(6B -> Post-Fix)* | (c) Indian-style *(6B -> Post-Fix)* | Design Guide Band *(a / b / c)* |
| --- | --- | --- | --- | --- |
| **Real growth / yr** | 4.2% -> **5.2 – 6.2%** | 4.0% -> **6.4 – 7.8%** | 3.8% -> **3.1 – 3.9%** | 5.0–6.5 / 6.5–8.2 / 3.0–4.2 |
| **Manufacturing share 1972** | 8.8% -> **12.0 – 14.5%** | 11.4% -> **15.5 – 19.0%** | 9.5% -> **9.5 – 11.5%** | 12–15 / 16–20 / 10–12 |
| **Exports, % of GDP 1972** | 18% -> **23 – 27%** | 15% -> **26 – 33%** | 15% -> **13 – 16%** | 24–28 / 28–35 / 13–17 |
| **Reserve cover 1968 / 1972 (mo)** | 12.2 / 19.1 -> **3.8 – 5.5** | 14.1 / 24.5 -> **2.8 – 4.2** | 8.5 / 8.6 -> **2.0 – 3.2** | 3.2–4.5 / 2.5–3.8 / 1.8–2.8 |
| **Consumer index 1972 (1962: 416)** | 741 -> **620 – 700** | 883 -> **700 – 810** | 552 -> **590 – 680** | Mod. / Higher / Deficit-led |
| **Unemployment 1972** | 7.3% -> **6.5 – 7.8%** | 10.3% -> **5.2 – 6.8%** | 10.2% -> **10.5 – 12.0%** | 6.5–8.0 / 5.0–6.5 / 10.5–12.5 |
| **Public / External debt 1972 (% GDP)** | 9 / 0 -> **32–42 / 11–16** | 7 / 0 -> **42–54 / 19–27** | 14 / 0 -> **50–62 / 14–20** | 38–46/12–17 ; 48–58/22–30 ; 55–68/16–22 |
| **Investment, % of GDP** | 20.3% -> **21.0 – 23.0%** | 21.7% -> **23.5 – 26.0%** | 19.9% -> **18.5 – 20.5%** | — |

Implementing Priorities 1–3 first immediately resolves all four macro distortions—putting `pkg_b` cleanly ahead of `pkg_a` and `pkg_c` strictly through earned export capacity, realistic capital-goods import demand, and stock-flow-consistent Provident Fund accounting, while leaving the baseline `size1` (2.4–2.7% growth, ~2.6–3.2 months cover) intact.