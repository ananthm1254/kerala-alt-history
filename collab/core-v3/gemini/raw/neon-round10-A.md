To turn a reserve-draining 1961 Kerala baseline into a 1966–73 East-Asian-style growth trajectory inside a monthly stock-flow-consistent (SFC) ledger, every growth mechanism must operate through **FX-constrained capacity, relative prices, and retained earnings** rather than exogenous productivity trends.

### Conventions & Monthly Execution Order (Slots 1–12)

Let $t$ index months ($\Delta t = 1/12$ yr), superscript $0$ denote the 1961 baseline, $\lambda(t)$ denote a dated policy lever, and $\omega$ index an ensemble draw (all stochastic parameters and external price paths are drawn once per ensemble member, never mid-run). Partition the 13 sectors into supply-led primary sectors $i \in \mathcal{S}$ (plantations, coconut/coir, cashew, fisheries, rice) and demand-led modern sectors $i \in \mathcal{D}$ (light manufacturing, processed commodities/rubber/coir/marine goods, heavy/machinery, services). Every nominal flow clears through the six-sector SFC transaction-flow matrix (Firms, 450 Household Cells, Commercial Banks, Central Bank, Government/Plan, Rest of World) following [Godley & Lavoie (2007)](https://iris.unicas.it/retrieve/de2a6153-a541-86a2-e053-1705fe0a3017/SFC_survey_nikiforos_zezza.pdf).

```svg
<svg viewBox="0 0 680 296" xmlns="http://www.w3.org/2000/svg">
  <style>
    :root {
      --lumi-ink: light-dark(#000000, #e0e0e0);
      --lumi-muted: light-dark(#5f6368, #9aa0a6);
      --lumi-dim: light-dark(#f2f0f0, #242528);
      --lumi-container: light-dark(#e8e6e6, #2d2f33);
      --lumi-outline: light-dark(#727676, #9a9b9c);
      --lumi-accent-bg: light-dark(#dcf1ff, #192967);
      --lumi-primary: light-dark(#3186ff, #9dd2ff);
      --lumi-sans: 'Google Sans Flex', var(--font-family, 'Google Sans', sans-serif);
      --lumi-mono: 'Google Sans Code', ui-monospace, monospace;
    }
    text { font-weight: 400; stroke: none; }
    .t-l1 { font-family: var(--lumi-sans); font-size: 15px; fill: var(--lumi-ink); }
    .t-l2 { font-family: var(--lumi-mono); font-size: 13px; font-style: italic; fill: var(--lumi-ink); }
    .t-l4 { font-family: var(--lumi-sans); font-size: 13px; fill: var(--lumi-muted); }
    .node-step { fill: var(--lumi-dim); stroke: none; }
    .node-focal { fill: var(--lumi-accent-bg); stroke: var(--lumi-primary); stroke-width: 1.25; }
    .node-store { fill: var(--lumi-container); stroke: var(--lumi-outline); stroke-width: 1; }
    .edge-seg { fill: none; stroke: var(--lumi-ink); stroke-width: 1.3; stroke-linecap: round; stroke-dasharray: 0 4; }
    .edge-arrow { fill: none; stroke: var(--lumi-ink); stroke-width: 1.3; stroke-linecap: round; stroke-dasharray: 0 4; marker-end: url(#lumi-caret); }
  </style>
  <defs>
    <marker id="lumi-caret" viewBox="0 0 10 10" refX="7.5" refY="5" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" orient="auto">
      <path d="M 3 1.2 L 7.5 5 L 3 8.8" fill="none" stroke="var(--lumi-ink)" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />
    </marker>
  </defs>

  <rect class="node-step" x="20" y="24" width="176" height="76" rx="38" />
  <text class="t-l1" x="108" y="52" text-anchor="middle" dominant-baseline="central">1-2: Wages &amp; FX</text>
  <text class="t-l2" x="108" y="74" text-anchor="middle" dominant-baseline="central">Lewis + RER</text>

  <line class="edge-arrow" x1="204" y1="62" x2="244" y2="62" />

  <rect class="node-step" x="252" y="24" width="176" height="76" rx="38" />
  <text class="t-l1" x="340" y="52" text-anchor="middle" dominant-baseline="central">3-4: Plan Gate</text>
  <text class="t-l4" x="340" y="74" text-anchor="middle" dominant-baseline="central">FX/skill ration</text>

  <line class="edge-arrow" x1="436" y1="62" x2="476" y2="62" />

  <rect class="node-focal" x="484" y="24" width="176" height="76" rx="38" />
  <text class="t-l1" x="572" y="52" text-anchor="middle" dominant-baseline="central">5-6: Exports</text>
  <text class="t-l4" x="572" y="74" text-anchor="middle" dominant-baseline="central">Entry + demand</text>

  <line class="edge-seg" x1="572" y1="108" x2="572" y2="130" />
  <rect x="526" y="138" width="92" height="20" rx="10" fill="var(--lumi-dim)" />
  <text class="t-l2" x="572" y="148" text-anchor="middle" dominant-baseline="central">orders</text>
  <line class="edge-arrow" x1="572" y1="166" x2="572" y2="188" />

  <rect class="node-step" x="484" y="196" width="176" height="76" rx="38" />
  <text class="t-l1" x="572" y="224" text-anchor="middle" dominant-baseline="central">7-8: Output/TFP</text>
  <text class="t-l4" x="572" y="246" text-anchor="middle" dominant-baseline="central">Verdoorn + cap.</text>

  <line class="edge-arrow" x1="476" y1="234" x2="436" y2="234" />

  <rect class="node-focal" x="252" y="196" width="176" height="76" rx="38" />
  <text class="t-l1" x="340" y="224" text-anchor="middle" dominant-baseline="central">9-10: BoP &amp; Peg</text>
  <text class="t-l4" x="340" y="246" text-anchor="middle" dominant-baseline="central">Reserve trigger</text>

  <line class="edge-arrow" x1="244" y1="234" x2="204" y2="234" />

  <rect class="node-store" x="20" y="196" width="176" height="76" rx="38" />
  <text class="t-l1" x="108" y="224" text-anchor="middle" dominant-baseline="central">11-12: Ledger</text>
  <text class="t-l4" x="108" y="246" text-anchor="middle" dominant-baseline="central">SFC stocks</text>

  <line class="edge-seg" x1="108" y1="188" x2="108" y2="166" />
  <rect x="66" y="138" width="84" height="20" rx="10" fill="var(--lumi-dim)" />
  <text class="t-l2" x="108" y="148" text-anchor="middle" dominant-baseline="central">t to t+1</text>
  <line class="edge-arrow" x1="108" y1="130" x2="108" y2="108" />
</svg>
```

---

### 1. Export-Led Industrialisation *(Slots 5–6)*

#### Extensive Margin: Opening New Export Lines *(Slot 5)*

Model each non-traditional export line $j \in \{\text{light mfg}, \text{rubber goods}, \text{coir products}, \text{processed marine}, \text{processed cashew}\}$ with a continuous active exporter mass $N_{j,t} \in [0, 1]$ representing the share of domestic productive capacity connected to foreign buyers, following sunk-cost hysteresis in [Roberts & Tybout (1997)](https://ideas.repec.org/a/aea/aecrev/v87y1997i4p545-64.html):

$$N_{j,t} = N_{j,t-1} + \eta_j (1 - N_{j,t-1}) \, \Phi\!\left(\frac{\Pi^x_{j,t-1} - F^{\text{eff}}_{j,t}}{\sigma_F}\right) - \delta^N_j N_{j,t-1} \, \mathbf{1}\!\left[\Pi^x_{j,t-1} < 0\right]$$

where expected monthly export net margin is $\Pi^x_{j,t-1} = \left(E_t P^*_{j,t}(1 + s^x_j(t)) - c_{j,t-1}\right)\bar{q}_j$, and effective sunk entry cost is reduced by dated policy levers (EPZs, export marketing boards, foreign-firm joint ventures):

$$F^{\text{eff}}_{j,t} = F^0_j \exp\!\left(-\theta_{\text{epz}}\text{EPZ}_j(t) - \theta_{\text{fdi}} \frac{K^{\text{FDI}}_{j,t-1}}{K_{j,t-1}}\right)$$

Entry expenditure $\Delta N_{j,t} F^{\text{eff}}_{j,t}$ is debited from firm retained earnings/bank credit and credited to business services and foreign marketing imports in the SFC ledger.

#### Intensive Margin: Export Volume & Share Growth *(Slot 6)*

Real exports of sector $i$ adjust toward desired foreign demand with a real exchange rate (RER) undervaluation term ([Rodrik 2008](https://www.brookings.edu/wp-content/uploads/2008/09/2008b_bpea_rodrik.pdf)), quality/learning index $Q_{i,t}$, and capacity ceiling:

$$\ln X^d_{i,t} = \ln X^0_i + \ln\!\left(\frac{N_{i,t}}{N^0_i}\right) + \varepsilon_i \ln\!\left(\frac{Y^*_t}{Y^{*,0}}\right) + \psi_i \ln\!\left(\frac{q^{\text{eff}}_{i,t}}{q^0_i}\right) + \chi_i \ln\!\left(\frac{Q_{i,t}}{Q^0_i}\right)$$

$$X_{i,t} = \min\!\left[\, X_{i,t-1}\exp\!\left(\lambda^x_i (\ln X^d_{i,t} - \ln X_{i,t-1})\right), \; \bar{\theta}^x_i \, Y^{\text{cap}}_{i,t-1} \, \rho^{\text{int}}_{i,t} \,\right]$$

where $q^{\text{eff}}_{i,t} = \frac{E_t P^*_{i,t}(1 + s^x_i(t))}{P_{i,t}}$ is the effective export RER (capturing Korea-style duty drawbacks, export credit subsidies, and wastage allowances documented in [Westphal 1990](https://pubs.aeaweb.org/doi/10.1257/jep.4.3.41)), and $\rho^{\text{int}}_{i,t} \in [0,1]$ is the Tier-3 imported-intermediate fulfilment ratio from Slot 9.

* **Parameter ranges:**
* World income elasticity $\varepsilon_i$: $0.5\text{–}0.9$ for primary commodities (tea, rubber, raw coir); $1.5\text{–}2.5$ for light manufactures and processed marine/rubber goods ([Senhadji & Montenegro 1999](https://www.imf.org/external/pubs/ft/staffp/1999/09-99/pdf/senhadji.pdf); [IMF WP 15/161](https://www.imf.org/external/pubs/ft/wp/2015/wp15161.pdf)).
* Long-run RER price elasticity $\psi_i$: $0.3\text{–}0.6$ for primary commodities; $1.0\text{–}1.8$ for manufactures (short-run monthly adjustment $\lambda^x_i \in [0.05, 0.15]$, yielding ~0.5 short-run annual elasticity per [IMF WP 15/161](https://www.imf.org/external/pubs/ft/wp/2015/wp15161.pdf)).
* Sunk-cost entry hazard $\eta_j \in [0.015, 0.04]/\text{mo}$; exit hazard $\delta^N_j \in [0.005, 0.015]/\text{mo}$.


* **Speed & limits:** Starting from a tiny manufactured export base (like Korea's ~3% of GNP in 1953–61 rising to ~8% in 1962–66 and ~38% by 1977–81 per [NBER c6926](https://www.nber.org/system/files/chapters/c6926/c6926.pdf)), real manufactured exports can sustain **25–35%/yr** for 7–10 years, capped endogenously by (i) $N_{j,t} \to 1$ logistic saturation, (ii) imported-intermediate availability $\rho^{\text{int}}_{i,t}$, and (iii) port/power capacity in $Y^{\text{cap}}_{i,t-1}$.
* **Stability condition:** $0 < \lambda^x_i < 0.25$ and $0 < \eta_j < 0.10$ per month so export orders cannot overshoot monthly physical capacity and trigger oscillatory inventory/FX cycles.

---

### 2. Catch-Up Productivity *(Slots 1, 7 & 8)*

#### Frontier Convergence with Absorptive Capacity *(Slot 8)*

Generalising [Benhabib & Spiegel (2005)](https://ideas.repec.org/h/eee/grochp/1-13.html) (logistic diffusion) and [Borensztein, De Gregorio & Lee (1998)](https://ideas.repec.org/a/eee/inecon/v45y1998i1p115-135.html) (FDI $\times$ human capital complementarity):

$$\frac{\Delta A_{i,t}}{A_{i,t-1}} = \frac{1}{12}\left[ g^{\text{inn}}_i + \left(\alpha_H H^{\text{eff}}_{i,t-1} + \alpha_{\text{fdi}} H^{\text{eff}}_{i,t-1} \frac{I^{\text{FDI}}_{i,t-1}}{Y_{i,t-1}}\right) \left(1 - \frac{A_{i,t-1}}{A^*_{i,t-1}}\right) \frac{A_{i,t-1}}{A^*_{i,t-1}} \right] + \beta_{V,i} \max\!\left(0, \frac{\Delta Y_{i,t}}{Y_{i,t-1}}\right)$$

where $H^{\text{eff}}_{i,t}$ maps the cohort literacy and vocational-skill stock relative to 1961 ($H_t/H^0$) with a threshold $\bar{H}$ below which FDI spillovers vanish ([Borensztein et al. 1998](https://www.nber.org/system/files/working_papers/w5057/w5057.pdf)). Kerala's high 1961 literacy places it *above* $\bar{H}$ for light-industry imitation, meaning literacy is a latent multiplier that activates once imported machinery and FDI arrive.

#### Learning-by-Doing (Kaldor–Verdoorn Law) *(Slot 8)*

The final term $\beta_{V,i} \max(0, \Delta Y_{i,t}/Y_{i,t-1})$ applies **only to modern manufacturing** ($i \in \mathcal{D}_{\text{mfg}}$) and feeds into export quality $Q_{i,t} = (A_{i,t}/A^0_i)^{\gamma_Q}$.

* **Parameter ranges:** Verdoorn coefficient $\beta_{V,i} \in [0.25, 0.50]$ in manufacturing ([Castiglione 2011](https://www.scienpress.com/Upload/AMAE/Vol%201_3_8.pdf); [Magacho & McCombie 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC9845832/)), $0$ in supply-led primary sectors; frontier growth $g^*_i \approx 1.5\text{–}2.0\%/\text{yr}$; catch-up speed $\alpha_H \in [0.015, 0.04]/\text{yr}$; FDI interaction $\alpha_{\text{fdi}} \in [0.15, 0.40]$.

#### Lewis Surplus-Labour Mechanism & Profit Reinvestment *(Slot 1 & Slot 11)*

Following [Lewis (1954) / Ranis & Fei (1961)](https://direct.mit.edu/asep/article-pdf/10/3/1/1682815/asep_a_00108.pdf), while aggregate unemployment $u_{t-1}$ remains above the Lewis turning point $u^{\text{LTP}}$ (starting at Kerala's 8–13%), modern-sector real wages stay anchored at a fixed institutional premium $\mu_L \in [0.25, 0.35]$ over the rural subsistence/agricultural wage $w^{\text{agr}}_{t-1}$:

$$\frac{\Delta w^{\text{mod}}_t}{w^{\text{mod}}_{t-1}} = \phi_\pi \pi^e_t + \underbrace{\sigma(u_{t-1}; u^{\text{LTP}})}_{\text{regime switch}} \left[\gamma_w \left(\frac{u^{\text{LTP}}}{u_{t-1}} - 1\right)_+ + \gamma_a \frac{\Delta A^{\text{mfg}}_{t-1}}{A^{\text{mfg}}_{t-2}}\right]$$

where $\sigma(u) = \left[1 + \exp\!\left(\kappa_L(u - u^{\text{LTP}})\right)\right]^{-1}$, with $u^{\text{LTP}} \in [0.04, 0.055]$ and $\kappa_L \in [60, 100]$.

* **Profit reinvestment link:** While $u_t > u^{\text{LTP}}$, productivity gains $\Delta A_{i,t}$ outpace real wage growth, lifting the corporate profit share $\pi_{i,t}$. Retained earnings $RE_{i,t} = (1 - \tau_c)(1 - d_i)\Pi_{i,t}$ flow directly into firms' internal finance stock in Slot 11, funding Slot 4 investment without inflating bank credit.
* **Stability conditions:** (1) $\beta_{V,i} < 0.6$ (strictly $< 1$ prevents an infinite output-productivity singularity); (2) $A_{i,t} \le A^*_{i,t}$ enforced by the logistic term; (3) wage indexation $\phi_\pi \le 0.8$ below $u^{\text{LTP}}$ to avoid a wage-price spiral.

---

### 3. Investment *(Slots 3, 4 & 11)*

#### Private Investment *(Slot 4)*

Using a standard SFC Kaleckian accumulation function ([Godley & Lavoie 2007](https://iris.unicas.it/retrieve/de2a6153-a541-86a2-e053-1705fe0a3017/SFC_survey_nikiforos_zezza.pdf)) augmented with public-infrastructure crowding-in ([Blejer & Khan 1984](https://www.elibrary.imf.org/downloadpdf/journals/024/1984/002/article-A004-en.pdf); [Greene & Villanueva 1991](https://www.elibrary.imf.org/view/journals/024/1991/004/article-A002-en.xml)):

$$\frac{I^{\text{priv},d}_{i,t}}{K_{i,t-1}} = \gamma_{0,i} + \gamma_\pi r^{\text{prof}}_{i,t-1} + \gamma_u (u^{\text{cap}}_{i,t-1} - u^n_i) - \gamma_r (r^{\text{real}}_{t-1} - r^0) + \gamma_g g^e_{i,t} + \phi_{\text{inf}} \frac{I^{\text{pub,inf}}_{t-1}}{K_{t-1}} - \phi_{\text{oth}} \frac{I^{\text{pub,oth}}_{t-1}}{K_{t-1}}$$

Realised private investment passes through the **finance and FX capital-goods gate**:

$$I^{\text{priv}}_{i,t} = \min\!\left[\, I^{\text{priv},d}_{i,t}, \; \frac{RE_{i,t-1} + \Delta L^{\text{avail}}_{i,t} + \text{FDI}_{i,t}}{P^I_t}, \; \frac{M^{\text{mach,alloc}}_{i,t}}{m^{\text{cap}}_i} \,\right]$$

where $m^{\text{cap}}_i$ is the imported-machinery content of capital formation (~0.35–0.55 in 1960s Kerala manufacturing).

#### Savings Constraint & Foreign Capital *(Slots 4 & 11)*

In the SFC ledger, the macroeconomic savings identity holds ex post every month:

$$I^{\text{priv}}_t + I^{\text{pub}}_t \equiv S^{\text{hh}}_t + RE_t + S^{\text{gov}}_t + \underbrace{\left(\text{FDI}_t + \text{Aid}_t + \Delta D^*_t - \Delta R_t\right)}_{\text{Net Foreign Savings (CAD)}}$$

Because commercial banks create credit up to a Central Bank reserve/credit-ceiling ratio $\bar{\lambda}_L(t)$, the true binding constraint in 1960s Kerala is **foreign savings (FX for Tier-4 machinery)** rather than purely domestic ex-ante savings—until utilisation hits $u^{\text{cap}} \to 0.92$, when domestic savings must rise (via Lewis profit shares and household financial deepening) to prevent inflation.

* **Parameter ranges (annualised, divide by 12 for monthly rates):** $\gamma_\pi \in [0.15, 0.35]$, $\gamma_u \in [0.05, 0.15]$, $\gamma_r \in [0.10, 0.30]$, $\gamma_g \in [0.20, 0.40]$; infrastructure crowding-in $\phi_{\text{inf}} \in [0.25, 0.55]$; non-infrastructure public crowding-out $\phi_{\text{oth}} \in [0.05, 0.25]$ ([Blejer & Khan 1984](https://www.elibrary.imf.org/downloadpdf/journals/024/1984/002/article-A004-en.pdf)).
* **Realistic miracle-path investment shares:** Rising from **13–15% of GDP** (1961 baseline) to **24–30% of GDP** by 1973, at a maximum sustainable ramp of **+1.2 to +2.0 percentage points of GDP per year** ([Young 1995](https://ideas.repec.org/a/oup/qjecon/v110y1995i3p641-680..html); [Collins & Bosworth 1996](https://www.brookings.edu/wp-content/uploads/1997/06/1996b_bpea_collins_bosworth_rodrik.pdf)). Faster ramps outrun skilled labour and Tier-4 FX, spiking incremental capital-output ratios (ICOR).
* **Stability condition (Keynesian/Harrodian):** Aggregate savings propensity out of profits must exceed investment sensitivity to utilisation ($\gamma_u < s_\pi (1 - \omega_{\text{wage}})$), and monthly net capital growth must satisfy $I_t / K_{t-1} \le 0.025/\text{mo}$.

---

### 4. The External Constraint *(Slots 1, 9 & 10)*

#### Balance of Payments Under a Peg *(Slot 9)*

With the currency pegged at $E_t = \bar{E}_t$ (domestic currency per USD, pegged via INR parity unless devalued), Central Bank FX reserves $R_t$ (in USD) clear the external ledger:

$$\Delta R_t = \sum_i P^*_{i,t} X_{i,t} - \sum_{k=1}^{5} P^{*M}_{k,t} M_{k,t} + \text{Rem}_t + \text{Aid}_t + \text{FDI}_t + \Delta D^*_t + \Delta \text{IMF}_t - i^*_t D^*_{t-1} - \text{Repat}_t$$

#### Priority Import Rationing *(Slot 9)*

Define available monthly FX budget $B^{\text{FX}}_t = \max\!\left(0, \, \text{Inflows}^{\text{FX}}_t + \max(0, R_{t-1} - \underline{R}_t)\right)$, where $\underline{R}_t$ is the Central Bank's reserve floor. Allocate $B^{\text{FX}}_t$ lexicographically across the 5 priority tiers $k \in \{1\text{ (food)}, 2\text{ (drugs)}, 3\text{ (intermediates)}, 4\text{ (machinery)}, 5\text{ (consumer goods)}\}$:

$$M^{\text{usd}}_{k,t} = \min\!\left(M^{\text{usd},d}_{k,t}, \; \max\!\left(0, \, B^{\text{FX}}_t - \sum_{m < k} M^{\text{usd}}_{m,t}\right)\right), \qquad \rho_{k,t} = \frac{M^{\text{usd}}_{k,t}}{M^{\text{usd},d}_{k,t}}$$

* **Feedback into real sectors:** $\rho_{3,t}$ directly scales modern manufacturing output (Slot 7); $\rho_{4,t}$ rations Plan and private machinery (Slots 3–4); $\rho_{5,t} < 1$ diverts unspent household demand into forced savings or domestic non-tradable inflation.

#### Devaluation Pass-Through, Exports & Inflation (The June 1966 Indian Case) *(Slot 1 & Slot 6)*

In June 1966, India devalued the rupee from **Rs 4.76 to Rs 7.50 per USD** (+57.6% nominal INR/USD; [RBI](https://www.rbi.org.in/scripts/BS_SpeechesView.aspx?Id=757)). As [Bhagwati & Srinivasan (1975)](https://www.nber.org/system/files/chapters/c3859/c3859.pdf) and [Mukherji (2000)](https://www.uni-heidelberg.de/md/sai/pol/team/rm_ripe_2013-libre.pdf) showed, the episode failed to trigger an immediate export boom for two reasons you must model explicitly:

1. **Effective vs. nominal devaluation:** India simultaneously abolished prior export subsidies and imposed export duties on traditional commodities, making the *effective* devaluation much larger for imports than for exports ([RBI](https://www.rbi.org.in/scripts/BS_SpeechesView.aspx?Id=757)). In your model, keep $s^x_i(t)$ explicit inside $q^{\text{eff}}_{i,t}$ so removing subsidies offsets $\Delta E_t$.
2. **Pass-through vs. harvest shocks:** Domestic price inflation follows imported-input cost push plus supply-led food-grain tightness (in 1966–67, drought—not devaluation alone—drove food inflation per [Bhagwati & Srinivasan](https://www.nber.org/system/files/chapters/c3859/c3859.pdf)):

$$\pi_{i,t} = \alpha^m_i \theta_{\text{pt}} \frac{\Delta E_t}{E_{t-1}} + \alpha^w_i \frac{\Delta w_{i,t}}{w_{i,t-1}} + \kappa^{\text{food}}_i \max\!\left(0, \frac{D^{\text{rice}}_t - Y^{\text{rice}}_t}{Y^{\text{rice}}_t}\right) + \kappa^u_i (u^{\text{cap}}_{i,t-1} - u^n_i)_+$$

with exchange-rate pass-through $\theta_{\text{pt}} \in [0.45, 0.70]$ over 6–12 months and import cost share $\alpha^m_i \in [0.10, 0.35]$.

#### Thirlwall's Law *(Diagnostic / Structural Ceiling)*

Under [Thirlwall (1979) and Thirlwall & Hussain (1982)](https://econpapers.repec.org/RePEc:psl:pslqrr:2011:41), the long-run balance-of-payments-constrained growth rate is:

$$g_B = \frac{\theta_X (\varepsilon z + \text{ToT effect}) + (1 - \theta_X)(f - p_d)}{\pi_M}$$

where $\theta_X$ is the share of imports financed by exports, $\varepsilon$ is the weighted export income elasticity, $z$ is world growth (~4.5%/yr in 1966–73), $f$ is nominal capital-inflow growth, and $\pi_M \approx 1.2\text{–}1.5$ is the domestic import income elasticity.

* **1961 baseline:** With 1.5% nominal export growth and a 30% fall in rubber/tea prices, $g_B \approx 1.0\text{–}1.5\%/\text{yr}$ — below population growth (~2.3%/yr), guaranteeing reserve depletion by 1966.
* **Export-led relaxation:** Shifting 30–40% of exports into light manufactures raises aggregate $\varepsilon$ from $\sim 0.7$ to $\sim 2.0\text{–}2.5$, lifting $g_B$ to **7–10%/yr** even as aid tapers off.

#### Unattended-Run Rule When Reserves Drop Below ~2 Months of Imports *(Slot 10)*

Standard IMF reserve adequacy for a peg is **3 months of imports** ([IMF](https://www.elibrary.imf.org/downloadpdf/display/book/9781589066755/ch005.pdf)). Define reserve cover $m^R_t = R_t / \overline{M}^{\text{usd}}_{t-3:t}$ (3-month moving average of total imports). Use a deterministic 4-stage state machine with hysteresis (no chattering):

1. **Warning ($2.0 \le m^R_t < 3.0$):** Raise Tier-5 consumer-goods tariff/surcharge by $+15\text{pp}$; cap non-export commercial credit growth at $0.8\%/\text{mo}$.
2. **Rationing ($1.5 \le m^R_t < 2.0$):** Activate strict lexicographic rationing ($\underline{R}_t = 1.5 \overline{M}^{\text{usd}}$): cut Tier 5 to $\le 20\%$ of demand, hold Tier-4 non-export Plan machinery at the project gate, and **ring-fence Tier 3 for exporters** (export-import link).
3. **Stabilisation Credit ($1.0 \le m^R_t < 1.5$):** Trigger an IMF Stand-By tranche ($\Delta \text{IMF}_t = 1.5 \overline{M}^{\text{usd}}$ over 3 months, repayable over 36–60 months) paired with dated conditionality levers: freeze non-infrastructure fiscal spending growth at $0\%$ and cap domestic bank credit expansion for 12 months.
4. **Peg Realignment ($m^R_t < 1.0$ for 3 consecutive months, with 12-month cooldown):** Execute a discrete step-devaluation $\Delta E / E = \text{clamp}(0.20 + 0.5\cdot \text{RER gap}, \, 0.15, \, 0.35)$ while **preserving** manufactured export incentives $s^x_j(t)$ so the Marshall–Lerner condition ($\psi_X + \psi_M > 1$) holds after a 4–6 month J-curve lag.

---

### 5. The Plan's Role *(Slots 3, 4 & 11)*

#### Sector Mix & Size *(Slot 3)*

To accelerate growth instead of replicating India's Second/Third Plan Mahalanobis bottleneck ([ISID WP151](https://isid.org.in/wp-content/uploads/2022/09/WP151.pdf)), total Plan capital outlays should be **6–9% of GDP**, reallocated via dated sector-weight levers $\omega^{\text{plan}}_c(t)$:

* **Infrastructure (ports, hydro/thermal power, roads, EPZ estates): 45–55%** — highest crowding-in ($\phi_{\text{inf}}$) and lowers exporter logistics costs.
* **Export-linked light/agro-processing credit & industrial estates: 20–25%** — lowers $F^{\text{eff}}_{j,t}$ and accelerates rubber/coir/marine value-addition.
* **Technical/vocational human capital: 15–20%** — converts Kerala's general literacy into industrial/engineering skills that clear the project gate's skill constraint.
* **Heavy industry / capital goods: $\le$ 10–15%** — kept low during 1966–73 to avoid long gestation and Tier-4 FX drain.

#### Gestation Lags & Project Gate *(Slots 3 & 11)*

Model public capital-in-progress $K^{\text{wip}}_{c,t}$ as a $k$-stage Erlang pipeline (mean gestation $\tau_c$ months) gated by FX ($\rho_{4,t}$), skilled labour availability ($\rho^{\text{skill}}_t$), and fiscal/credit finance ($\rho^{\text{fin}}_t$):

$$\text{gate}_{c,t} = \min(\rho_{4,t}, \; \rho^{\text{skill}}_t, \; \rho^{\text{fin}}_t) \in [0, 1]$$

$$K^{\text{wip}}_{c,t} = K^{\text{wip}}_{c,t-1} + I^{\text{pub}}_{c,t} - \text{Comp}_{c,t}, \qquad \text{Comp}_{c,t} = \frac{\text{gate}_{c,t}}{\tau_c} K^{\text{wip}}_{c,t-1}$$

Completed projects enter productive capacity $K_{c,t} = (1 - \delta_c) K_{c,t-1} + \text{Comp}_{c,t}$ (Slot 11).

* **Gestation parameters ($\tau_c$):** Light-industry/EPZ sheds: **12–18 months**; vocational institutes & feeder roads: **18–24 months**; power & port expansion: **24–36 months**; heavy industry/large dams: **48–72 months**.
* **Stability condition:** Ensure $I^{\text{pub}}_t$ cannot exceed fiscal tax capacity plus sustainable borrowing; if $\text{gate}_{c,t} < 0.5$ for $>6$ months, halt *new* project starts so ongoing $K^{\text{wip}}$ completes rather than starving all projects equally.

---

### 6. Calibration (1966–73 Ensemble Targets)

Benchmarked against East Asian growth accounting in [Young (1995)](https://ideas.repec.org/a/oup/qjecon/v110y1995i3p641-680..html) (1966–90: Korea 8.5% GDP / 1.7% TFP; Taiwan 8.5% GDP / 2.1% TFP; Singapore 8.7% GDP / 0.2% TFP), Korea's 1962–76 export surge ([NBER c6926](https://www.nber.org/system/files/chapters/c6926/c6926.pdf)), and Kerala's historical 1960s structure (primary sector 56% of SDP in 1960–61 per [CSES](https://csesindia.org/wp-content/uploads/2020/08/KERALA-THE-LAND-OF-DEVELOPMENT-PARADOXES-1.pdf)):

| Regime (1966–73) | Historical Analogue | Real GDP Growth | Investment / GDP | Real Export Growth | TFP Growth |
| --- | --- | --- | --- | --- | --- |
| **Low** | Kerala / India / Ceylon | 2.8–3.8%/yr | 14–17% | 2–5%/yr | 0.2–0.6%/yr |
| **Mid** | Taiwan / Early Malaysia | 6.5–7.8%/yr | 22–26% | 15–20%/yr | 1.3–1.8%/yr |
| **High** | South Korea / Singapore | 8.5–10.0%/yr | 26–30% | 25–34%/yr | 1.7–2.3%/yr |

* **What Kerala's real 1960s (~3% growth) implies for the Low case:** With ~2.3%/yr population growth, ~3% SDP growth yields < 1% per-capita growth despite high literacy. In the model, this calibrates the Low case cleanly: **literacy alone ($H_t$) has near-zero direct growth impact** when $I^{\text{FDI}} \approx 0$, Tier-4 machinery is FX-rationed, and the Plan favours low-return/long-gestation outlays.
* **The three levers carrying most of the India-to-Korea gap:**
1. **Effective export RER & unified export incentives ($q^{\text{eff}}_{i,t}$, $s^x_j(t)$):** Eliminates the anti-export bias, triggers extensive-margin entry $N_{j,t}$, and lifts Thirlwall's $g_B$ from ~2% to ~9%.
2. **Plan sector mix & exporter Tier-3 FX ring-fencing ($\omega^{\text{plan}}_{\text{inf}}$, $\rho^{\text{int}}_t$):** Redirects scarce FX and public capital from 60-month heavy industry into 18–30 month power/ports/EPZs and duty-free export intermediates.
3. **Lewis-regime profit retention + FDI technology channel ($\phi_\pi$, $u^{\text{LTP}}$, $\alpha_{\text{fdi}}$):** Keeps unit labour costs flat while unemployment falls from 11% toward 5%, converting high literacy into rapid capital accumulation and manufacturing Verdoorn learning.



---

### 7. Failure Modes & What Not to Hard-Wire

* **Dutch disease from remittances:** Under a fixed peg, rising remittance inflows $\text{Rem}_t$ into the 450 household cells boost demand for non-tradables (housing, construction, retail services), raising $P_{NT}/P_T$ and appreciating the RER even with $\Delta E_t = 0$ ([Acosta, Lartey & Mandelman 2009](https://econpapers.repec.org/RePEc:eee:inecon:v:79:y:2009:i:1:p:102-116); [Lartey, Mandelman & Acosta 2012](https://ideas.repec.org/a/bla/reviec/v20y2012i2p377-395.html)). This compresses $\Pi^x_{j,t}$ and halts extensive-margin export entry unless sterilised or channelled into tradable investment.
* **Premature wage-push / Lewis turning point:** Once $u_t$ crosses $u^{\text{LTP}}$ (4–5%)—or if political/union wage floors raise $\mu_L$ prematurely while $u_t$ is still 10%—unit labour costs outrun $A_{i,t}$, squeezing retained earnings $RE_{i,t}$ and stalling private accumulation.
* **Over-borrowing:** If foreign loans $\Delta D^*_t$ fund long-gestation heavy industry or consumption instead of FX-earning exports, the debt-service ratio $(i^* D^*_{t-1} + \text{amort}_t) / X^{\text{usd}}_t$ breaches 20–25%, locking the unattended-run rule into permanent Tier-4 rationing.
* **Exchange-rate overshoot:** A single devaluation $> 35\text{–}40\%$ combined with high food-grain shortages and wage indexation ($\phi_\pi \to 1$) wipes out the real depreciation within 12–18 months while contracting import-dependent manufacturing via $\alpha^m_i$.
* **What NOT to hard-wire:** Never hard-wire exogenous TFP step-ups, fixed export growth targets, a dated Lewis turning point, a permanently undervalued RER, or automatic Plan capacity completions. Every miracle—and every failure mode—should emerge strictly from the ledger stocks, FX/skill gates, and dated policy levers.