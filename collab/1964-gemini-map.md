# 1964: Gemini's open answer mapped to the engines

Source: `gemini-narrative/1964-open-resp.md` (2026-12-07), answering `collab/core-v3/gemini/packs/1964-open.md`. Method:
`.claude/skills/simulate/gemini-narrative.md`. Gemini's items are inputs, not canon: each becomes a proposal decision or a steer line once
the user approves the 1964 proposal. Real events are Gemini's and taken as given (user, 2026-12-07); its
unsure dates (E8 the Singapore riots, E13 the Food Zone's end) go back to it in the June pack.

## Acts and decisions
| # | Gemini item | Check | Route | Status |
|---|---|---|---|---|
| G1 | **Financial deepening package**: Provident Fund lending to industry 0.35, bank statutory slice 0.08, bank output fix at 0.30, surplus-reserve absorption above 4.5 months; saving response and inflation brake off | Matches Claude's 7A recommendations; all levers exist (`credit.dfi.pf_share`, `credit.dfi.slr_slice`, `bank.fisim_on` with `bank.fisim_cost_share` 0.30, `fx.absorb_on`) | `set_param` from 1964-01 | proposed (decision A1) |
| G2 | **Clusters and the firms' capital**: three zones; `modern_mfg_pool` set to 0. KELTRON Rs 120 lakh/yr state equity. Canara Pharma Rs 30 lakh equity + Rs 50 lakh loan; Malabar-Canara Chemicals 35 + 55; Trichur Surgical 25 + 45. Estates Rs 150 lakh/yr for three years. 5-year tax holidays; preferential purchases by Health and P&T | Levers and steer items exist (A17-A23). The four firms come to about Rs 360 lakh a year, as the 1963 halt set (Rs 30 lakh a month). The estates are an extra Rs 450 lakh over three years, and need a Plan head. The 1963 steer's `cl-capital` line (Rs 30 lakh a month into the pool from 1964-01) must be cancelled | `set_param cluster.on`; `spawn_company`/`fund_company`/`set_location`; `recipe_variant`; `cluster_estate`; `cluster_designate`; `cluster_tax_holiday`; `cluster_anchor`; `cancel_scheduled` for `cl-capital` | proposed (A2) |
| G3 | **Women's entry to paid work** from 1964-07. No small-firm payout cut; no wage-indexation curb | `labour.women_on` exists (D-247). In the 1963 growth runs it added 0.3-0.4 points of growth and eased the late-decade wage spiral | `set_param labour.women_on 1` from 1964-07 | proposed (A3, Gemini's (a)) |
| G4 | **Poverty anchor**: the CDS/Mahendra Dev level | Already decided by the user (A11 (a)) and built as the fitted line; no `pov.anchor_preset` lever is needed | none (paper: a series note on the 1964 page) | approved earlier |
| G5 | **The Delimitation Commission and the Municipal Corporations Bill 1964**: the Commission to report by June 1965; corporations for Kozhikode and Cochin | `politics.delimit.report` 1965-06 and `localpolls.corporations` are built; `lb.on` from 1965-04; the 1966 election needs an `elections` entry | A pinned bill (the Corporations Bill, title and contents) at the spring or July session; the 1965/66 steer for the dates | proposed (A4) |
| G6 | **Coalition strain, conciliatory package**: the fee compensation confirmed; minority-management safeguard rules for conversion; Rs 50 lakh/yr to Land Tribunals from 1964-07 | `strain.acts` rows hold the Acts' grievance weights. A concession can lower a weight: a dated `set_param` on `strain.acts`, sized by Claude from the strain scale. The Rs 50 lakh goes as a budget `spend` pin | `set_param strain.acts` (reduced weight from 1964-07) + `spend` pin | proposed (A5, decide at the June halt) |
| G7 | **The Food Security Corporation**: (a) issue price held, a Rs 300 lakh/yr grant, the rice buffer from 1.5 to 2.5 months, wheat on the card if rice spikes in November; (b) issue price +3% in July and +3% in January | Levers exist: `fsc.grant_lakh`, `rice.cover_min` (1.5), `ration.wheat_sub`/`wheat_cover`, `ration.price`. The FSC's cash and debt are run by the engine; the June halt shows the actual burn | `set_param` at the June halt; the November contingency as a conditional halt | proposed (A6, decide at the June halt) |
| G8 | **Cochin Free-Trade Zone Authority Bill 1964** (winter session): Rs 150 lakh in 1965-66 within the Plan; the FTZ opens 1966-01 with a 60-month holiday | `fdi.ftz` is already dated 1966-01 (1963 June halt). `fdi.hol.months` exists | A pinned bill (title and contents) in the winter session; `set_param fdi.hol.months 60` from 1966-01 | proposed (A7) |
| G9 | **Minimum Wages Committee reference**: no statutory rise in 1964; report June 1965 | Matches the decision taken in the builds (Committee option). Cashew rise cancelled | `cancel_scheduled` for the cashew rise; news line; no lever change | proposed (A8) |
| G10 | **Devikulam inquiry report**: (a) publish with modest Tamil administrative safeguards; (b) defer | Open storyline since 1959; check `state/storylines.md` for its last entry | `news` dated event; TMK grievance via `politics.news.outside` | proposed (A9) |

## Events
| # | Gemini item | Check | Route | Status |
|---|---|---|---|---|
| E1 | 1964-01: Provident Fund 15%; cluster firms launched | PF 15% from 1964-01 is already in the steer (`pf-15-1964`) | engine; news | in steer |
| E2 | 1964-01: Hazratbal riots in East Pakistan and Calcutta; a joint KSC-League peace statement | Real event: check in research | `news` | taken |
| E3 | 1964-03/04: the FSC's cash runs out; bank borrowing begins | The engine decides this (`fsc.borrow_source` 0); not a scripted event | engine | engine's |
| E4 | UNCTAD I; Kerala joins the G77 (15 Jun) | Real (dates to check); Kerala's membership is new canon | `news` + memberships registry on approval | taken |
| E5 | 1964-04: India's CPI splits; the CPK stays united | Canon: the CPK is united and pro-China (check storylines) | `news` | taken |
| E6 | 27 May: Nehru dies; 9 Jun: Shastri. Pattom at the funeral; rice and Mahé talks | Real; the World-event channel exists | `news`; talks on paper | taken |
| E7 | Jun-Aug: Church, NSS and landholder delegations press the backbench | Gemini asks that `strain_core` run unforced | engine (no shock) | engine's |
| E8 | Jul-Sep: Konfrontasi; the Singapore riots | Gemini is unsure of the dates | `news` | taken |
| E9 | Sep: RBI raises SLR and Bank Rate; RBK holds | The RBK's rates are set by the user | `news` | taken |
| E10 | Oct: Cairo NAM; Tokyo Olympics | **Canon: the Kerala Olympic Committee was recognised in 1953 and Kerala won a bronze at Melbourne 1956**, so a Tokyo team follows. The Games are drawn at approval, as in 1956 | `news`; sport draw | answer Q5 |
| E11 | Oct: Khrushchev ousted; China's test; Kerala protests | Real; a political shock on the pro-China CPK, sized by Claude | `news` + small politics shock | taken |
| E12 | Oct-Nov: the Sirima-Shastri Pact; envoy to Colombo | Real; opens the repatriates storyline (1965 builds A7) | `news` | taken |
| E13 | Nov: India ends the Southern Food Zone | Real (the date is unsure); `india.q_bar` route | shock on India's rice quota | taken |
| E14 | Dec: Pope Paul VI in Bombay; Kerala delegations | Real | `news` (Catholic sentiment, small) | taken |
| E15 | Dec: the Ceylon government falls; the Dhanushkodi cyclone | Real | `news`; small fisheries and shipping shock | taken |
| E16 | Void: the Sankar ministry's fall and the Kerala Congress's founding | Cannot happen in the Kingdom; the grievance instead feeds A33 | none | void |

## Flags
| # | Gemini answer | Route | Status |
|---|---|---|---|
| F1 | +10% minimum wages: **alter → a Minimum Wages Committee** | G9 | proposed |
| F2 | The late-1963 ration price steps: **drop** | Nothing to enact; the June halt owns ration prices | proposed |
| F3 | Section 7A defaults: adopt as recommended; decline the fast road's payout cut and indexation curb; add women's entry | G1-G3 | proposed |

## Gemini's questions (answered at the kickoff or a halt)
| # | Question | Answer route |
|---|---|---|
| Q1 | 1964-70 household spending and poverty: (i) package (a) with G1 and clusters; (ii) + women's entry from 1964-07; (iii) the Provident Fund at 12% instead of 15%, or state dividends passed to households | Look-ahead variants (`tools/plan_lookahead_10y.py`) at the kickoff, in the proposal |
| Q2 | FSC cash: the month it hits zero, its debt by December with and without the Rs 300 lakh grant, and whether the November Food Zone cut triggers a food halt | Kickoff ensemble on the draft steer; the June halt card |
| Q3 | Strain's sensitivity to the conciliatory package; whether there is a concession lever | `strain.acts` weights (yes, a lever); a kickoff variant |
| Q4 | Division and taluk output and jobs for the cluster zones at the June halt and close | The halt and close packs already carry `by_division`; add the cluster taluks to `tools/gemini_pack.py` |
| Q5 | Is there an established Kerala Olympic team? | Yes (above, E10) |

## Kickoff results (2026-12-07)
- **Kickoff ensemble** (`runs/v3-kickoff-1964-s1964`, 20 seeds, draft steer): little spread. Real GDP in 1964 is +6.3-6.8% on 1963.
- **Engine fault found and fixed (V3-456, D-295):** the Provident Fund's 15% fell on all wages, 8% of GDP. It now covers organised wages
  only, half paid by employers, from 1964-01. 1964 contributions are Rs 2,016 lakh (Rs 6,923 lakh before).
- **Q2 (the FSC):** in the single-seed 1964 run on the draft steer (before the fix) its cash runs out in **November 1964**, not in spring.
  Debt is Rs 51 lakh by December, without the Rs 300 lakh grant. No food halt fires in 1964.
- **Q3 (strain):** no strain halt in 1964. The risk rises to about 0.54 by 1965-01; concessions act through the `strain.acts` weights.
- **Q1 (household spending, 1964-70, package (a) with the 1964 options), after the fix:**

  | Variant | Real GDP/head 1970 | Real spending/head 1970 | Poverty 1964 → 1970 | Growth a year | Unemployment 1970 |
  |---|---|---|---|---|---|
  | (i) the package | +22.1% | +18.1% | 52.1% → 41.4% | 5.5% | 7.7% |
  | (ii) + women's work | +22.4% | +18.4% | 52.1% → 41.1% | 5.6% | 7.9% |
  | (iii) + women, PF 12% | +22.2% | +18.6% | 52.1% → 41.0% | 5.5% | 8.0% |

  Before the fix: (ii) +29.9% GDP/head, +13.3% spending, poverty 53.5% → 44.8%, growth 6.6% a year. With the fix the Provident Fund's
  rate barely matters (12% against 15%).
