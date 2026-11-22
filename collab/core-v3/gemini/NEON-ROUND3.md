# Neon answer, round 3: four new engines (2026-11-22)

Source: Gemini Neon (medium), https://share.gemini.google/oyBY7zNguoPH. Both prompts of PROMPTS-ROUND3.md were answered in one chat.
Condensed by Claude; the structure, equations and parameters are copied as given. Claude's notes are at the end of each engine.
The real-world calibration anchors are Neon's and have not been checked; they are marked "Neon".

## Engine 1: Labour relations
**State.**
- Sectors s: plantations, coir, cashew, factory, construction, headload, agriculture, public.
- Union blocs u: Left (CITU and AITUC), Congress (INTUC), other (UTUC, BMS, STU).
- Variables:
  - density U_s,u, and rivalry H_s = 1 − Σ(U_s,u/U_s)²;
  - S_s, the share of workers on strike or locked out, and the dispute duration D_s;
  - G_s, the intensity of gheraos and of nokkukooli (headload loading charges);
  - M, a slow militancy reputation;
  - the base wage and DA by sector.

**Monthly equations.**
- **Density:** U_s,u moves towards a target set by literacy, the bloc's party being in government, and the strength of labour law, at speed α_U.
- **Strike onset:** p_strike = σ(β0 + β1·real-wage gap + β2·inflation + β3·U·H + β4·opposition share + β5·election − β6·police posture).
  The opposition share is Σ_u (U_s,u/U_s)·(1 − Gov_u).
- **Lockout onset:** p_lockout = σ(γ0 + γ1·profit squeeze + γ2·G + −γ3·the IR Act lever).
- **Dispute.** It starts on a seeded draw, with S = min(0.35, U·φ_s). It settles with probability 1 − exp(−λ0·(1 + λ1·mediation)·D^λ2).
  - While a dispute runs, output falls by S·ψ_s·Y_pot and the wage bill by S·(1 − strike pay)·WB_pot. Firm cost and household income fall by the same rupee amount.
- **Militant tactics:** G = (1−δ_G)·G + η1·S·(1 − police) + η2·[headload]·U·(1 − the Headload Act lever).
  - Nokkukooli adds a loading surcharge, τ̄_nk·G_headload, to handling costs in factory, construction and trade. It is a service fee from firms to headload households.
- **Settlement:** W_base ×(1 + μ1·U·gap + μ2·the pro-labour government lever).
- **DA:** DA += κ_s·max(0, CPI_t−3 − CPI_t−4)·the DA-rule lever.
- **Reputation:** M = (1−δ_M)·M + δ_M·clip(Σ L·S/(L·S̄) + ω_G·Ḡ).
- **Investment drag and capital flight:** I_s = I_base·exp(−φ_M·M); flight = χ_s·max(0, M − M_thresh)·K_s. Flight is either machinery exported or profits held outside Kerala.

| Param | Value | Anchor (Neon) |
|---|---|---|
| Initial density | plantations 0.65, coir and cashew 0.55, factory 0.50, public 0.75, headload 0.60, agriculture 0.35 | 35-45% unionised by the late 1960s |
| S̄ | 0.04 | 1.0-3.2 million mandays lost a year in 1970-75, peaking in 1973-74 |
| λ0, λ2 | 0.25-0.45, 0.6 | Strikes of 1.5-3 months; protracted ones 4-6 |
| δ_M | 0.014 a month (half-life about 4 years) | Investor caution lasted into the 1980s |
| φ_M | 0.6-1.1 | Cashew, coir and beedi moved to Tamil Nadu and Karnataka; χ_cashew ≈ 0.004 a month |
| κ_s | public 0.90, factory and plantation 0.70, informal 0.25 | IRC DA formulas, 3-month lag |
| τ̄_nk | 0.015-0.035 of freight value | Headload Workers Act 1978 (enforced 1981) |

**Stability.** Σ ω_s·κ_s·pass-through < 1. All indices are clipped to [0, 1], and K ≥ K_min.

**Guard rails.**
- Against a permanent general strike: S ≤ 0.35 outside emergency events, and an exhaustion term (household savings run down) raises the chance of settlement.
- Against total deindustrialisation: a floor on capital, and high unemployment damps strikes.

*Claude's notes:*
- Strikes are seeded draws, so they must use their own keyed RNG stream; the macro numbers stay deterministic for a given seed.
- Union blocs map to the parties in the politics kernel, and Gov_u comes from the ministry in office.
- Wage-setting must merge with the step-4 wage equation (EMA indexation): use the sector DA from this engine in place of the single β, and do not add both.

## Engine 2: State capacity and implementation
**State.**
- Administrative capacity A ∈ [0.1, 1] and corruption K ∈ [0, 1].
- For each Act or programme p:
  - the month enacted, and the lag τ_p before enforcement starts;
  - coverage C_p and leakage L_p ≤ 0.8;
  - resistance and evasion R_p;
  - a litigation freeze F_p ∈ {0, 1};
  - the unspent Plan budget.

**Monthly equations.**
- **Capacity:** A += α1·training + α2·max(0, public pay ratio − 1) + α3·Δliteracy + α4·IT − δ_A·(patronage + transfer churn + θ_PR·instability)·A.
- **Corruption:** K = (1−δ_K)·K + δ_K·σ(ρ0 + ρ1·rents − ρ2·audit − ρ3·press − ρ4·party competition − ρ5·A).
  Rents are the wedges from licensing, price control and rationing.
- **Litigation freeze:** p_lit = ν_p·R_p·(1 − constitutional shield, e.g. the Ninth Schedule). A frozen Act is released at hazard p_rel. A freeze lasts at most 60 months unless renewed, or until an amendment lever resets it.
- **Resistance:** during the lag or a freeze, R_p grows by γ_R·the stakes (benami transfers) and is reduced by γ_mob·the beneficiaries' organisation.
- **Coverage, once active:**
  - It follows a logistic curve, C += r_p·A·C·(1 − C/C_max), seeded at 0.02.
  - The ceiling is C_max = A·(1 − ψ_R·R).
- **Leakage:** L = clip(L_min + φ_K·K·(1 − 0.5A) − φ_org·Org, 0, 0.8).
  - Beneficiaries get (1−L)·G and rentier or official households get L·G. It is a transfer, not lost money.
  - For capital spending, only (1−L) adds to public capital.
- **Plan absorption:** spending = min(unspent, budget/12 · q_t (Q4 bunching 0.8-1.5) · (0.5 + 0.6A) · (1 − F)). Unspent money stays in the treasury.
- **Levers gated by coverage:** effective lever = old + C·(new − old).

| Case | Value | Anchor (Neon) |
|---|---|---|
| Land reform lag | 72 months | Act Dec 1963, in force Apr 1964; vesting 1 Jan 1970 |
| Land reform C_max | tenancy abolition about 0.85; ceiling surplus about 0.25 (R about 0.70) | About 2.5M tenant and kudikidappu claims; about 1.7 lakh acres of surplus land taken |
| PDS leakage | 0.12-0.22 | Kerala well below the all-India 35-40% |
| Plan absorption | 72-86% of the annual outlay | March bunching of 1.45 |
| A0, K0 | 0.55, 0.30 | |
| θ_PR | 0.015 a month | President's Rule 1959, 1964-67, 1970, 1979 |

**Stability.** A ≥ 0.1; L ≤ 0.8; r_p·A < 1, so the logistic step cannot overshoot.

**Guard rails.**
- The 60-month cap on freezes.
- Press circulation and change of government in office cap the corruption loop (controls → corruption → lower capacity → more controls).

*Claude's notes:*
- This fits D28 Acts: the gate goes between `apply_due` and the lever overlay, and every Act gets a lag, a curve, leakage and resistance.
- The litigation freeze and resistance draws need a keyed RNG.
- Canon-facing: approved canon Acts already have dated effects. In canon mode the engine must reproduce approved outcomes or report the conflict, and must never change canon silently. Run it in canon mode only as a reporter until the user approves.

## Engine 3: Diffusion of new methods
**State.**
- Adoption a_m,r ∈ [0, 1] by method m and region r. Methods: HYV rice, fertiliser, pumps and tractors, rubber clones, mechanised boats, electronics, computers, software. Regions: Travancore, Cochin, Malabar.
- Q_fx,m, the share of the imported inputs that get an FX licence.
- A lagged TFP multiplier for each sector.

**Monthly equations.**
- **Profitability:** π = (P_out·Δy − P_in·(1 − subsidy) − r_cred·capex)/(P_out·y_trad). r_cred is the blend of formal and informal rates.
- **Ceiling:** Ā = Ā_phys·(θ0 + (1−θ0)·tenancy security)·min(1, Q_fx/q_min). Tenancy security is linked to land reform coverage.
- **If π ≥ π_min (adoption):**
  - p_ext = (α0 + α1·extension + α2·research)·Lit^γL·Cred^γC·σ(κ·(π − π_min));
  - Δa = min(0.25, p_ext + q_m·a)·max(0, Ā − a).
- **Otherwise (dis-adoption):**
  - Δa = −min(0.05, δ_dis·(π_min − π))·a.
  - Tree crops have δ_dis ≈ 0; π uses a 6-month average of prices.
- **TFP:** TFP_s = Π(1 + γ_m·ā_m,t−L_m).
- **Accounting:** adoption capex is financed by bank, informal or own funds. Subsidies and extension are government spending. Imported inputs go through the FX gate.

| Method | Ā_phys | Lag | γ | Anchor (Neon) |
|---|---|---|---|---|
| HYV rice | 0.50-0.55 | 6 months | +0.45 | HYV share about 18% (1970-71), 32% (1975-76), 42% (1980-81) |
| Fertiliser | 0.80 | 4 months | +0.25 | NPK about 12 kg/ha (1961) to 35-40 (late 1970s) |
| Pumps / tractors | 0.65 / 0.35 | 3 months | +0.15 | Resisted by Kuttanad unions |
| Rubber clones | 0.90 | 84 months | +1.30 | High-yielding share about 20% (1960) to over 70% (late 1970s); 350 to more than 800 kg/ha |
| Mechanised boats | 0.65 | 12 months | +0.90 | Indo-Norwegian Project; about 100 boats (early 1960s) to 2,500-3,000 (late 1970s); with an overfishing factor |
| Electronics / IT | 0.75 | 18 months | +0.60 | KELTRON 1973; computers after 1985 |

**Stability.** p_ext + q ≤ 0.25 a month. A fish-stock factor (1 − θ_fish·ā_boats) caps catch growth.

**Guard rails.**
- Research stations or pilot schemes give a non-zero push, so adoption can start from zero.
- Price averaging and the 0.05 cap stop a one-month price dip from undoing years of adoption.

*Claude's notes:*
- This replaces nothing in legacy. agriculture_v2 has yields but no adoption. Electronics and software must start at zero, and the KELTRON-like body is canon-facing, so it should come in as a project or Act, not a default.

## Engine 4: Culture industries
**State.**
- Cinema halls H, studios ST, films a month F (Poisson), and the Malayalam share of the box office S_dom.
- Newspaper circulation, book titles a month, libraries and reading rooms, theatre and arts troupes.
- An event log of notable works.

**Monthly equations.**
- **Cinema spending:** C_cin = θ·Y_d·(1 + η_u·Urb)·(1 − entertainment tax)^ε + θ_dia·diaspora.
- **Malayalam share:** S_dom = σ(β0 + β1·Lit + β2·film subsidy + β3·awards − β4·censorship − β5·other-language competition).
- **Films:** λ_film = max(0.2, φ·(S_dom·C_cin + subsidy)/cost per film·min(1.5, H/H_ref)). Halls and studios follow profitability, and the public studio (KSFDC-like) is a lever.
- **Press:** circulation moves towards k·literate population·y^ε·(1 + 0.15·election)·Q_fx,newsprint, with a floor of 0.35 from domestic mills.
- **Libraries:** they grow with grants and with new literates.
- **Books:** B = ψ·LIB^0.4·(circulation/1e5)^0.5·(1 − 0.3·censorship).
- **Troupes:** they move towards κ·LIB^0.5·(1 + 0.25·party competition) − γ·H.
- **Event generator** (landmark film, literary movement, censorship row, studio collapse):
  - Hazards are weighted by the engine's state and capped at 0.15 a month, about 1-3 notable entries a year.
  - The RNG is seeded by (run_id, t, type) and kept apart from the macro RNG.
  - Each event is logged as {run_id, date, type, name, metrics}.
- **Accounting:** tickets, papers and books are household NT consumption. Entertainment tax goes to the treasury. Subsidies, studio capex and library grants come from the treasury. Diaspora sales are service exports; newsprint and film stock are imports.

| Indicator | 1960 | 1970 | 1980 | Anchor (Neon) |
|---|---|---|---|---|
| Malayalam films a year | about 6-10 | about 40-45 | about 95-120 | 6 (1960), 43 (1970), 123 (1978), about 99 (1980); State Film Awards 1969; KSFDC 1975 |
| Cinema halls | about 250 | about 600 | about 1,100 | |
| Daily circulation | about 350k | about 750k | 1.5M+ | Manorama and Mathrubhumi from about 80-100k each to over 500k each |
| Libraries | about 2,600 | about 3,600 | about 4,200 | Grandhasala Sangham |
| Entertainment tax | 0.20 | 0.25 | 0.25-0.35 | |

**Stability.** Culture spending ≤ 6% of disposable income; event hazards ≤ 0.15.

**Guard rails.**
- A floor on domestic newsprint.
- A separate events RNG, so the narrative never moves a macro number.

*Claude's notes:*
- The generated names of works are proposed canon. They must be listed for the user's approval like any other alternate canon, and never written straight into the wiki.
- The real 1960s works and people of Malayalam cinema and literature exist in this world too. The generator should draw from the real record (R and ◇ events) before inventing anything.
