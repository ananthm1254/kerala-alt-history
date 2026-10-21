# Engine Registry

Python package `sim/kerala_sim` (Python 3.14, venv at `.venv`, deps in `requirements.txt`).
Full backtest output: `sim/backtests/REPORT.md`. Frozen parameters: `sim/params/*.yaml`.

## How to run (from `sim/`)
```
../.venv/Scripts/python backtests/run_all.py        # all backtests -> REPORT.md, refreezes params
../.venv/Scripts/python -m pytest tests -q          # unit tests
PYTHONPATH=. ../.venv/Scripts/python -m kerala_sim.calibrate   # 1757 starting state (init-1757-s1757)
```
Canon runs use `kerala_sim.runlog.Run` (run id, seed, inputs, outputs in `sim/runs/<id>/`, row in
`sim/runs/LOG.md`). Narrative enters only as shocks (`sim/shocks/*.yaml`, see `kerala_sim/shocks.py`):
`real.yaml` holds real-world shocks; alternate and policy shocks need user approval.

## Registry

| Engine | Covers | Main data sources | Backtest result | Last changed |
|---|---|---|---|---|
| `engines/demography.py` v1 | Population by division × community (Hindu/Christian/Muslim), births, deaths, conversion, migration shocks; public-health index (PHI) sets mortality-transition timing | Travancore censuses 1816–1941, Cochin 1875–1941, Malabar & South Canara 1871–1941, Imperial Gazetteer 1901 taluks & religion, Maddison India pop (1921 divide) | Fit RMSE 3.1% (≤1921). Holdout 1931/41: Travancore −2.8/+3.3%, Cochin +3.2/+10.7%, Malabar +3.9/+11.4%, S. Canara 1941 +23.6% → **FAIL at ±5%** for 20–40-yr horizons in British districts. Religion shares within ~1 pt; Malabar Muslim 1951 out-of-sample 32.6% vs 33.5% | 2026-10-07 |
| `engines/climate.py` v1.2 (epochs carried across periods, 2026-10-17) | SW monsoon anomaly Kerala & Canara; flood/drought flags; real 1901–2015, epoch block-bootstrap otherwise, famine years from drought pool | IMD subdivision rainfall 1901–2015, all-India area-weighted rainfall, famine timeline | Leave-one-epoch-out: 3/4 epochs inside 95% envelope; 1924 flood flagged → **PASS**. Finding: single-year bootstrap rejected (KS p=0.03, 0.007) — multidecadal epochs and post-1959 drying | 2026-10-07 |
| `engines/economy.py` v1 | Fiscal revenue (rho × capacity × pop × CPI); rice output/price and food-crisis mortality (assumption-based); pepper prices | Nagam Aiya, *Travancore State Manual* (1906) revenue 1807–1903; Allen–Studer S. India CPI & rice; VOC Amsterdam pepper 1650–1790 | Fiscal: real revenue/head stable at Rs 2.1 (1810 prices) 1807–1903; holdout 1903 −10.8% → **PASS (±15%)**. 1931 +50% → model invalid after ~1910 (needs v2). Agriculture/food: **untested** (no pre-1950 Kerala yield data yet) | 2026-10-07 |
| `engines/military.py` v1.3 (regular_european, 2026-10-17) | Battle/siege outcome probability, casualties; modifiers for monsoon, supply, surprise | 17 real engagements 1746–1803 (Wikipedia infoboxes) | LOO Brier 0.229 vs 0.246 (headcount) / 0.25 (coin) → **PASS, weak**. Key fitted fact: European-officered regulars ≈ 4.8× other drilled regulars. Misses Nedumkotta 1789 (predicted Tipu 74%) | 2026-10-07 |
| `engines/society.py` v1 (2026-10-17) | Literacy by division × stratum (savarna/avarna/bonded/Christian/Muslim) × sex; reform grievance and revolt hazard; caste disabilities, aspiration and agitation hazard; caste salience; Malayalam civic identity | Census literacy (Travancore 1875–1921, Ezhava 1875/91, Namboothiri 1901); caste shares 1875/81; revolt frequency in Travancore 1758–1809 and reforming states (Egypt, Ottoman, Meiji, Madagascar) | Literacy: **weak fit** (8 targets, T at its 25-yr bound); 1901 M 22.4/21.0, F 3.2/3.1; 1921 M 33.4/38.0, F 11.7/17.3 (low); Ezhava 1891 6.1/12.1 (low). Reform and caste blocks: **loose calibration only** (no event series) | 2026-10-17 |
| `engines/unrest.py` v1 (2026-10-17) | Mappila outbreaks in Malabar: Poisson at the real British-era rate × a tenure multiplier; sizes bootstrapped from real outbreaks | `data/manual/mappila_outbreaks.csv` (29 rows 1836–1919, from search summaries; incomplete); Logan's count of 22 for 1836–53 | No backtest (rates are measurements, not fits). Era rates/yr: 1.10 (1836–56, Logan's count), 0.33 (1857–96 pooled, from 1858), 0.083 (1897–1920) — later eras probably too low | 2026-10-17 |
| `engines/macro.py` v1 (2026-10-19) | Kerala GDP per head relative to India 1888–1947: schooling (θ 0.08, 5 years per literate), capital (India invests 6%), land (−0.24 × relative population growth), export terms of trade (real 1927–39 India export prices), programme TFP (0.35 pt/yr at full intensity), power | Maddison 2023 India/Ceylon/UK; India literacy (census, prior knowledge); Rao 1931–32 national income; Glasgow thesis export/import price table | `backtests/bt_macro.py`: real literacy and population paths give R 0.85–0.96 by 1931–47 (real Kerala ≈ 0.84 of India in 1960–61, prior knowledge) → **PASS, weak** | 2026-10-19 |
| `engines/firms.py` v1 (2026-10-19) | Modern capital by sector × owner (European, Kerala, state, mission, other Indian, co-operative); Kerala groups (Yule process, community weights); deposits; bank panics; state stakes reinvest pro rata | `params/firms.yaml` (assumptions); real trends: rubber from 1902, cashew from 1924, the Depression | **No backtest** (no pre-1947 Kerala company census found). Outputs are assumption-driven | 2026-10-19 |
| `engines/elections.py` v1 (2026-10-19) | Franchise → electorate by community and sex; constituencies as Dirichlet taluk mixes; bloc voting (cohesion 0.75) and party voting (period-script share matrix), lognormal seat noise (0.25; Communists 0.5) | 1905 Travancore franchise (S); 1932 Assembly structure (S) | **No backtest** (no Travancore seat-by-community series found) | 2026-10-19 |
| `politics/` v2 package (2026-10-20) | Public sentiment by seat × community × class × language (6 ideology axes, salience, approval, party ID, 10 grievance stocks); movements (support, radicalism, co-optation, repression); parties (Laver rules; splits and foundings as proposals); constituency elections on real taluks with real names (logit vote, turnout, FPTP desertion, correlated Monte Carlo errors); FPTP / PR / German MMP (2013, 2020, 2023 rules); government formation and fall hazard; politicians registry; versioned geography and redelimitation; CLI control surface. Guide: `kerala_sim/politics/README.md` | Census 2011 sub-district tables (taluk base); Wikipedia constituency articles (names → taluks); Kerala assembly results 1957–2026 (data-analytics candidate file); official Bundestag results 2013–2025; canon 1946 vote matrix (A-EL10) | `backtests/REPORT_politics.md`: B6 Bundestag seats exact 4/4 → **PASS**; B5 → **PASS**; B4 60-yr dynamics → **PASS**; B1 seat winners 75% vs uniform swing 79% → **FAIL** (bar 80%); B3 incumbent-swing direction 75%, LOO MAE 3.9 pts → **FAIL** (bar 3); B2 community splits → **WEAK** (direction only, D-PO-2). The 1946 back-fill reproduces the canon totals exactly | 2026-10-20 |
| `monthly/` W0 kit (2026-10-20) | K1 hazard (monthly draws of yearly rates with logged multipliers), K7 negotiation menus, K2 tournament (Elo → Poisson goals, leagues); monthly climate (real IMD vs 1901–46 normals, flood/drought flags); agriculture (three rice crops from their growing months' rain, forward-looking state imports, ration and open-market premium); money (CPI under the 1:1 peg, Reserve Bank note issue); festival dates computed from a low-precision ephemeris | IMD Kerala monthly rainfall; Economic Adviser wholesale index anchors 1947–48; Kerala crop calendar (prior knowledge) | Festivals: Onam 11/13, Pooram 4/5 exact against known dates. Rice and prices: **no backtest** (no 1947–48 Kerala series in hand); weak assumptions A-AG, A-MO | 2026-10-20 |
| `legislature/` v1 (2026-10-20, built by a background agent at the user's request) | Sessions and sittings; bills through every stage (select committees, amendments, guillotine, State Council, assent); divisions with whips, rebels, walkouts; question hour, adjournment and calling-attention motions, privilege, resolutions, no-confidence; the budget (demands, cut motions, Appropriation and Finance Acts); ordinances; a constitution-making module (the call, the body's form, committees, contested questions, adoption) producing proposals. Guide: `kerala_sim/legislature/README.md`, research `RESEARCH.md` | Kerala Niyamasabha 1957–2021 (sittings, Acts, ordinances, no-confidence motions); Travancore and Cochin 1948–49; India's Constituent Assembly; Burma, Pakistan, Ceylon, Sri Lanka 1970 (`data/manual/legislature_*.csv`) | `backtests/REPORT_legislature.md`: 10/10 **PASS, in-sample** (sittings 68 vs 50–72; Acts 33 vs 35; money Acts 3.7 vs 3–9; ordinances 6.4 vs 6.9; no-confidence 0.35 a year narrow house; sessions 3.1; constitution durations by form). Rates were set with the same series in view | 2026-10-20 |
| fiscal v2 (in `periods/y1888_1947.py`, 2026-10-19) | Land revenue fixed in money after the settlement; customs/excise/stamps ∝ nominal output^1.15 (5-yr price base); income tax 1921, sales tax 1939; state-enterprise returns; debt and reserve rules | Travancore revenue 1903 Rs 102 lakh, 1931 ~Rs 250 lakh, 1949 ~Rs 950 lakh (per head Rs 3.5, 4.9, ~13) | Kerala per head Rs 3.8 (1903), Rs 5.8 (1931), Rs 12 (1947): within the real band, weak | 2026-10-19 |
| `calibrate.py` | 1757 starting conditions | all of the above | Travancore 1.03M (0.73–1.23), Cochin 0.25M, Malabar 1.02M, Canara(S) 0.26M; revenue ~Rs 23 lakh | 2026-10-07 |

## Planned (build when the story reaches them)
**From 1947 the full plan is `sim/ENGINES-ROADMAP.md`:** 36 engines with cadence, data anchors, backtests and
need-by dates, plus shared kits (hazard, tournament, founding, diffusion, cohort, project, negotiation, people).
The monthly procedure and the engine contract are in `sim/MONTHLY.md`. The calendar of what is due each month is
`sim/calendar/`, read by `kerala_sim/calendar.py`. The rows below are the pre-1947 plan.

| Engine | Needed by | Notes |
|---|---|---|
| Agrarian unrest (butterfly P-3) | ~1800 (Malabar settlement) | rent burden × price × harvest → outbreak hazard; calibrate on real Mappila outbreaks 1836–1921 under British tenure, then run under Kerala tenure |
| PHI from spending | ~1800 | map health/education spend per head to PHI; calibrate on real Travancore vs Madras spending |
| Migration | ~1830 (plantations), 1900+ (Ceylon/Malaya/Bombay) | fixes the British-district holdout failure |
| Trade & pepper 1790–1947 | 1790 | data gap D-2: 19th-century pepper/coffee/coir price series |
| Fiscal v3 | 1947 | sovereign currency, central bank, customs autonomy |
| Migration engine | 1947 | emigration is a logged rate (A-AE10), not a model; the Gulf era needs one |

## Assumption register
| Id | Assumption | Where |
|---|---|---|
| A-D1 | CBR 40‰ constant until fertility decline (post-1950) | demography |
| A-D2 | No net migration between divisions unless a shock says so | demography |
| A-D3 | Religion differentials constant, fitted on Travancore 1881–1921 | demography |
| A-D4 | 1816–1857 counts are undercounts (implied coverage ~55–65%); lower bounds only | demography, calibrate |
| A-D5 | Cochin 1881 composition = 1901 shares; South Canara = 1951 shares | demography backtest |
| A-D6 | Christian differential starts with the 1813 Charter Act | demography |
| A-F1 | Real revenue per head constant (Rs 2.1, 1810 prices) unless a reform shock changes it | economy |
| A-F2 | Annexed divisions start at 50% administrative capacity, half-life 8 years | economy |
| A-E1–3 | Rice output elasticities, price response, food-crisis mortality (untested) | economy |
| A-M1–4 | Monsoon attacker ×0.6, poor supply ×0.75, surprise ×1.3, casualty ranges | military |
| A-F4 | Total revenue scaled by min(1, rice output index) in bad harvest years (ad hoc) | y1758_1767 |
| A-P1 | Zamorin 1763 force: 9,000–16,000 irregular; Travancore field force 4,000–6,000 drilled + 9,000–16,000 irregular | y1758_1767 |
| A-P2 | Hyder 1766: 4,000–10,000 drilled + 8,000–25,000 irregular (low end = the one reported figure, 12,000); European-led 50% | y1758_1767 |
| A-P3 | Cochin pledge 50% of revenue 1758–63; standing garrison 2,000 drilled + 3,000 irregular; Rs 1.26 lakh/yr | y1758_1767 |
| A-P4 | P(Travancore drilled core counts as European-led) = 0.5 in 1763 and 1766 (both canon draws: not European-led). From 1768 held False (carried forward; user to review) | y1758_1767, y1768_1777 |
| A-P5 | Defenders' dead split Travancore:Cochin 80:20 (1763), 50:50 (1766); Zamorin's dead come off Malabar | y1758_1767 |
| A-P6 | 0.5% of Malabar population dead or fled in the 1766 conquest (unsourced) | y1758_1767 |
| A-P7 | Cochin war-damage capacity 0.7/0.8/0.9 in 1758–60 | y1758_1767 |
| A-P8 | Tribute to Hyder Rs 2 lakh a year, 1766–67, paid only if the line falls (weak source) | y1758_1767 |
| A-F3 | Campaign and garrison cost Rs 3.0 per drilled and Rs 1.5 per irregular man-month (unsourced) | y1757, y1758_1767, y1768_1777 |
| A-F3b | From 1768, costs are indexed to the Allen–Studer CPI like revenue (before 1768 they were nominal) | y1768_1777 |
| A-F5 | Pepper income is inside ρ (fitted on total revenue including monopolies); price deviations from average are not modelled | economy |
| A-M5 | 3% campaign attrition between stages | military |
| A-M6 | (v1.2) Loser casualties ≤ 0.5 × winner headcount; used from 1768 | military |
| A-Q1 | Tribute: paid 1768–69, withheld 1770–75 (Hyder at war with the Marathas, then reconquering Malabar); 1776 demand for arrears | y1768_1777 |
| A-Q2 | Sardar Khan 1776: 9,000–11,000 (real ~10,000), 30–60% drilled; Mysore European-led 50%; monsoon modifier 0.6–1.0 | y1768_1777 |
| A-Q3 | Thrissur outpost 800–1,800 drilled + 2,000–4,000 irregular; line 4,500–7,000 + 10,000–20,000; Travancore not European-led (A-P4 carried) | y1768_1777 |
| A-Q4 | Malabar refugees 1773–74: 10,000–30,000 (40/60 split by year), 70% to Travancore, 30% to Cochin; A-Q4b mix 95% Hindu, 3% Muslim, 2% Christian | y1768_1777 |
| A-Q5 | Nedumkotta rebuild and Thrissur works Rs 30,000–60,000 a year 1768–75 (drawn once, seed 1775) | y1768_1777 |
| A-R1 | 1778–87 war stance policies: ally / ally-retake / neutral (canon: ally) | y1778_1787 |
| A-R2 | Contingent with Fullarton: 1,000–2,000 drilled and 1,000–2,000 irregular, 5 months 1783 and 1 month 1784, losses 2–6% | y1778_1787 |
| A-R3 | 1782 retake option: Travancore 3,000–5,000 drilled and 6,000–12,000 irregular against Chettuva (300–1,000 and 1,000–3,000, fortified) and the Cranganore lands (500–1,500 and 2,000–5,000); P(Mysore garrison European-led) 0.2 | y1778_1787 |
| A-R4 | Malabar war losses 1780–82: 0.3–1.0% of the population | y1778_1787 |
| A-R5 | Canara 1783 war losses 0.2–0.5%; 1784 deportation removes 70–90% of modelled Canara Christians at the start of the year; a third die on the march | y1778_1787 |
| A-R6 | Escapees 500–3,000 by sea: 50% Malabar (Tellicherry), 30% Cochin, 20% Travancore | y1778_1787 |
| A-R7 | Northern mobilisation 1780–84: 1,000–2,000 drilled and 2,000–4,000 irregular above the garrison | y1778_1787 |
| A-F6 | From 1778, revenue and costs follow a 5-year trailing mean CPI (`cpi_window=5`) | economy, y1778_1787 |
| A-S1 | Hindu strata shares by division (Travancore 31.5/52/16.5 savarna/avarna/bonded; Cochin 30/52/18; Malabar 27/58/15; Canara 35/45/20) from the 1875/81 censuses (Canara rough) | society, periodkit |
| A-S2–S3 | Literacy turnover T and traditional schooling rates, fitted (params/society.yaml); T bounded at ≥25 yr; savarna women's traditional literacy ≥0.5% | society |
| A-S4–S5 | Take-up of state (w) and mission (m) school places by stratum | society |
| A-S7–S8 | A vernacular school place costs Rs 4 a year (1810 prices); school-age share 14% | society |
| A-S9 | Grievance decay 0.30, h0 0.005, k 1.2, acute term 0.4 × this year's new blow (revised 2026-10-17 after first runs: a slow-build-only model could not give the real 1799 march or 1804 mutiny; see decisions.md) | society |
| A-S11 | Legitimacy multiplier: revered long reign 0.7; young king under factions 1.3; regency backed by the Resident 1.0 | period scripts |
| A-S12–S14b | Caste aspiration weights (literacy 1.5, converts 2.0, econ 1.0), c0 0.35, gamma 1.5, tension threshold 0.12 | society |
| A-S15 | Identity growth r 0.08 × print reach | society |
| A-S16 | Disability weights (slavery .20, slave trade .05, dress .10, roads .12, temples .13, schools .12, offices .10, caste taxes .08, forced labour .10) | society |
| A-S17 | The real schooling path used for calibration (state/mission places, girls' access, caste openness by year) | bt_society |
| A-S18 | Lower-caste economic mobility index (avarna 0.1 from 1788, 0.12 from 1808) | period scripts |
| A-T1–T13 | 1788–97: Tipu's assaults, Company battalions out of the fight, devastation, refugees/conversions, field force, subsidy, Malabar settlement and programme options, Pazhassi, Huzur school, Periyar, Sakthan Thampuran (details in timeline/1788.md–1797.md and the script) | y1788_1797 |
| A-U1–U11 | 1798–1807: political lines, grievance schedule, young-king legitimacy, event forces, Pazhassi war model, Fourth Mysore War contingent, Canara capacity, captives' return, subsidy 20–30% of revenue, ordinary costs 70–78%, LMS presence | y1798_1807 |
| A-V1–V14 | 1808–17: Velu Thampi revolt probability, joiners, forces and who defends, reform grievances with standing hurt, rescript options, missions, PHI slope from vaccination, Company always prevails, reform costs, fates, war revenue loss, killed share, disturbance rule, Nair battalion saving (details in timeline/1808.md and the script) | y1808_1817 |
| A-W1–W10 | 1818–27: cholera (weighted to the ports), rescript budget, girls' access, missions, print reach, slaves' protection regulation, Malabar resurvey and roads, extra opposition grievances, Pazhassi mortality, Channar anchors (details in timeline/1818.md and the script) | y1818_1827 |
| A-AD1–AD9 | 1888–97: the Udyoga programme, settlement and excise, blows, plague service, legitimacy, elites agitate rather than rise from 1900 (details in timeline/1888.md) | y1888_1947 |
| A-AE1–AE11 | 1898–1907: railways, Japan mission, factory sale, blows, plague, Kannada gazette, emigration (weak), harvest deaths ×0.3 from 1902 (details in timeline/1898.md) | y1888_1947 |
| A-AF1–AF9 | 1908–17: press regulation, Congress founding hazard, monazite and its 1915 obstruction draw, co-operatives, dispensaries, labour grievance and strike hazard, war markets, power houses (details in timeline/1908.md) | y1888_1947 |
| A-AG1–AG8 | 1918–27: 1920 franchise, Khilafat rising probability, Cochin harbour, temple entry blows, income tax, party foundings, Pallivasal I, Regency legitimacy (details in timeline/1918.md) | y1888_1947 |
| A-AH1–AH8 | 1928–37: salt, KIRI and its ventures, blows, intensity, 1932 franchise, Pallivasal II, coir board and state transport, legitimacy (details in timeline/1928.md) | y1888_1947 |
| A-AI1–AI9 | 1938–47: dyarchy (narrative), war contribution, blows, food-crisis mortality, sales tax, coir nationalisation and price, war markets, the PM draw (details in timeline/1938.md) | y1888_1947 |
| A-MA1–MA8, A-FI1–FI7, A-FV1–FV8, A-EL1–EL10 | New engines' assumptions (see each engine's docstring and timeline/1888.md) | macro, firms, y1888_1947, elections |
| A-AC1–AC10, A-AC3b, A-Y9b | 1878–87: temple roads, caste taxes, railway south (loan; pessimistic gain), municipal elections, Periyar rent, education, missions, print, mobility, vaccination (PHI capped at 1.0); deficits beyond the reserve must be financed (details in timeline/1878.md) | y1878_1887, periodkit |
| A-AB1–AB11, A-AB4b–d, A-AB5b–c | 1868–77: public service, oozhiyam, council, famine relief (shares, held prices, remission), cession, railway gain revised, schools, missions, print, mobility, officials' obstruction (details in timeline/1868.md) | y1868_1877, periodkit |
| A-AA1–AA10, A-AA3b, A-AA5b | 1858–67: dress and roads, land (Pattom, tenancy), Madhava Rao step and salary cost, Kerala railway, schools and taluk English schools, missions, print, mobility, vaccination; unrest era pooling 1857–96 (details in timeline/1858.md) | y1858_1867, engines/unrest |
| A-Z1–Z10, A-Z1b, A-Z3b, A-Y10 | 1848–57: emancipation (and compensation), university, Mappila policy (and the Fazl cost), schools, missions, print, mobility, English-school bookkeeping, 1857 contingent; reserve-pays-first bug fix (details in timeline/1848.md) | y1848_1857 |
| A-Y1–Y9, A-Z9 | 1838–47: Vaikundar, free birth, schools, Mappila tenure multiplier and bootstrap rules (A-Y4b–d), missions, print, mobility, the Resident, reserve cap on 5-year mean revenue; fading standing hurt from 1838 (details in timeline/1838.md) | y1838_1847, periodkit |
| A-X1–X11 | 1828–37: programme options, dress settlement, Canara relief, Amara Sullia, Mappila hazard, missions, print, hospital PHI, slave-children schools, reserve rule, option switches (details in timeline/1828.md and the script). A-W9b: age-specific mortality for Pazhassi | y1828_1837 |
| A-PO-E1–E9 | Politics electorate: adult share 0.52; savarna/avarna split by division (society A-S1); tenancy among cultivators in 1947 (Travancore 0.35, Cochin 0.45, Malabar 0.70, Canara 0.55); labourer, middle-class and business shares; community × class affinity seed for IPF; urban share relative to 2011 by year; Dirichlet seat-mix concentration 60 | politics/params.py |
| A-PO-G1 | Within-division geography is 2011's (Census sub-districts), rescaled to simulated division totals each year; hill-country mixes before the 1920s–70s migrations are approximate | politics/geography.py |
| A-PO-G2–G4 | Sub-district → division map; Malayalam vs other-language taluks; Shenkottai SC share filled from neighbouring districts | data/build_politics_data.py |
| A-PO-G5 | Assembly term read from `state/registries/offices.yaml` (5 years, still proposed there) | politics/params.py |
| A-PO-G1h, G6, G7 | Government fall hazard (h0 0.03, margin 2.0, range 1.5, approval 2.0, unrest 3.0, minority +1); by-election rate; legitimacy multiplier 1 + 0.4 (approval − 0.5) − 0.5 unrest, clipped 0.7–1.3 | politics/params.py, world.py |
| A-PO-I1–I6 | Ideology priors by community, class offsets, literacy effect, within-cell spread, baseline salience, minority-language identity offset | politics/params.py, world.py |
| A-PO-V1–V9 | Vote betas (distance 3.0, party ID 1.2, ties 1.0, incumbency 1.6, leader 0.5, organisation 0.35, movements 1.2, candidate community 0.25, language 1.2); **fitted 2011–26**: σ_seat 0.238, σ_div 0.075, σ_nat 0.122, ρ_seat 0.222; σ_comm 0.10 (assumed); turnout logistic; FPTP desertion θ 0.45 below 12%; MMP list signal 0.12 (only with a declared partner; engine splitting ≥5% vs Germany's ≥9–11% lower bound); independents' utility; sitting-member bonus 0.15; fitted party valence | politics/params.py, election.py |
| A-PO-S1–S12 | Approval persistence 0.75; economic-voting weights; **cost of ruling 0.0189/yr (fitted 1991–2026)**; grievance decay 0.25; party-ID tally 0.25 and dealignment; opinion-dynamics rates (HK ε 0.45); cohort replacement; noise; grievance push; media reach by year; social-media polarisation | politics/params.py |
| A-PO-M1–M6 | Movement emergence hazard, Bass p/q, decay, co-optation, radicalism-target weights, opinion pull, unrest threshold, issue templates | politics/params.py, movements.py |
| A-PO-P1–P5 | Initial 1946 party positions (from canon descriptions), yearly move cap 0.06, anchor weight 0.5, split and founding hazards, 1946 organisation by division | politics/backfill.py, params.py |
| A-PO-C1–C3 | Politicians: Gompertz death, retirement after 65, women's share of candidates by year; real people (no birth year) are left to canon | politics/candidates.py |
| A-PO-B1–B8 | 1946 back-fill: KSC leaders' home seats (T. M. Varghese's not researched); votes raked per party to the canon totals; narrowest seats flipped when no draw matches (each flip logged in the run); division vote spread fitted (abs α_div ≤ 0.5); League seats confined to Malabar; intercepts refitted after the 1946 party-ID update; grievances start at the defaults' steady state; Aggregator parties start at their rule's equilibrium | politics/backfill.py |
| A-PO-PL | Policy effects (`params/politics_policies.yaml`) | politics |
| A-K1 | 1948 kickoff: modernisation intensity held at its realised 1947 value (0.704) until planning is decided | periods/y1947_1948.py |
| A-K2 | Export terms of trade neutral (1.0) in 1948 until the trade engine (W1) | periods/y1947_1948.py |
| A-K3 | India's 1948 wholesale index: real anchors (Jan 1947 290.5, Nov 302, Dec 314.2, Jul 1948 390.1); linear between; eases to 376 by Dec 1948 (assumption); 1948/1947 annual ratio 1.21 → `india_wpi_1914_1947.csv` 1948 = 356 (quality I) | data/manual, y1947_1948.py |
| A-K4 | Kerala consumer prices move 0.8 × India's wholesale index (rationing and own procurement) | y1947_1948.py (money engine replaces it) |
| A-K5 | 1948 food shock for politics = 0.35 (Mundakan share of the rice year) × the Oct–Dec 1947 rain shortfall against 1901–46 (real IMD: 49% of normal) = 0.18 | y1947_1948.py (agriculture engine replaces it) |
| A-K6 | Government approval +5 points in the year of sovereignty (weak) | y1947_1948.py |
| A-K7 | Organised share of modern workers 0.35 in 1947–48 | y1947_1948.py |
| A-K8 | New sovereign costs Rs 20 lakh a year (four missions, dues, Reserve Bank start-up); weak, no Ceylon figure in hand | y1947_1948.py |
| A-K9 | Defence options at 0.5 / 1 / 2% of GDP; Rs 3,900 a regular a year (India about Rs 157 crore in 1948–49 for about 0.4 M men, weak); a reservist costs 0.1 of a regular | y1947_1948.py |
| A-K10 | The Communist Party of Kerala's 1948 line drawn: parliamentary 0.35, mass agitation 0.40, insurrection 0.25 (analogues: CPI, Burma, Malaya, Indonesia took up arms; Ceylon and Japan did not) | y1947_1948.py |
| A-K11 | Memberships (K7 v0): P(success by the date if applied) = base rate among comparable new states 1945–49 × logged modifiers (`MEMBERSHIPS` in the script) | y1947_1948.py |
| A-LG-C1–C6 | Legislature calendar: mean sittings spring 18, budget 30, winter 18, special 3 (gamma-Poisson, shape 12; +25% per unit of major-bill excess); 5-hour sittings, first hour questions; special-sitting hazard 0.02 a month + 0.08 per urgent bill; weekdays, 6% skipped; the Maharaja's address opens each year's first session (3 days on thanks) | legislature/ |
| A-LG-B1–B9 | Bills: routine Acts per session Poisson 8/4/8; supplementary appropriation p 0.8; floor time per stage; select-committee logit in controversy, length, urgency; amendments negative binomial (adoption: ministers 0.92, committee 0.80, government side 0.10, opposition 0.03; 1% dilution each, cap 30%); withdrawal below 50% expected support; private members' days every 10th sitting; guillotine p 0.5 (+0.4 with obstruction; certain when canon fixes the session) | legislature/ |
| A-LG-V1–V7 | Votes: spatial party lines (abstain band 0.02; opposition reflex 0.03, ×3 on supply); attendance 0.80/0.95; divisions demanded 0.75 major, 0.25 ordinary, 0.08 amendments; rebel p = 0.20 × logistic((d − 0.12)/0.03), 40% cross the floor; member = 0.65 party + 0.35 seat-and-community mean; issue-to-axis weights; status quo at the electorate's mean | legislature/ |
| A-LG-Q1, N1–N10 | Questions (40 notices a sitting in 1947 rising to 377 in 2021; 35% starred; 9 oral a sitting); adjournment notices 0.3 × (1 + 4 unrest + 2 top grievance) × line, admitted 0.005; calling attention 0.6 a sitting; walkouts 0.12 after a refusal, 0.25 × controversy (×2.2 under the agitation line); no-confidence hazard 0.138 e^(−4 margin)(1 + 4 approval shortfall)(1 + 3 unrest), leave needs 10% of the house; disorder 0.012 (1 + 3 controversy) × line; privilege 0.25 a session; private resolutions adopted 0.08; 3–12 amendments to the address | legislature/ |
| A-LG-M1–M8 | Budget: 3 days of general discussion; 30 demands; 12 days on demands, 2 a day, the rest guillotined; cut motions 0.25 per opposition member per demand (60/20/20 token/economy/policy, 30% withdrawn, 40% pressed: probably high); supplementary demands Poisson 6; Finance Bill 2 days; vote on account if the budget would pass after 1 Chingam (17 August) | legislature/ |
| A-LG-O1–O3, K1–K4 | Ordinances 1 a month between sessions, urgent bills 0.5 × urgency a month, lapse 6 weeks after reassembly; assent never refused for ordinary bills, 3% return of bills cutting the Crown's powers (a proposal), 3–21 days (≤ 5 for money); State Council mixed (22 elected by local bodies, 15 Crown nominees on advice; 6-month delay; money bills 14 days) — **open for the user**; Council takes a bill 2–6 sittings after passage, amends contested bills p 0.3 × controversy, half accepted | legislature/ |
| A-LG-X1–X11 | Constitution module: mover weights; form utilities (government 0.65, opposition 0.20, Crown 0.15; softmax 0.8); an elected body through the politics election machinery; 9 committees; duration lognormal median 18 months (σ 0.6) × form × (1 + 0.12 per hard question); sittings 4.6 or 2.4 a month; amendments 6.45 tabled per member per 100 articles, 32.4% moved (fitted to India), 15% adopted; stall 0.04 a year × (1 + hard questions); Condorcet voting among whipped blocs; two-thirds adoption; commencement 1–4 months | legislature/ |
| A-LG-D1 | Canon run agenda (`periods/y1947_1948_leg.py`): the demo's policy shifts and attributes (judgements); Defence Force and Atomic Minerals due spring 1948, minimum wages by the budget session; the CPK parliamentary to Feb 1948, agitation from Mar 1948; monthly approval and unrest from the month run | periods/y1947_1948_leg.py |
| A-MG1 | Returns in 1948 (lognormal draws): Malaya median 3,000 (90th 10,000), Burma 1,500 (5,000), Ceylon 2,000 (8,000); weak | y1947_1948_canon.py |
| A-CM4 | Emigration of Malabar Muslims to Pakistan Aug 1947–1948: lognormal median 2,000 (90th 8,000); weak | y1947_1948_canon.py |
| A-K12 | Politics inflation input for Aug–Dec 1947 = the 1947 annual rate (11.3%), since the monthly wholesale anchors start in January 1947 | y1947_1948_canon.py |
| A-MA8b | (D14, approved) Reported rupee incomes rescaled ×1.585 = official India 1948–49 Rs 255 a head (Lok Sabha, 2 Mar 1953) / model Rs 160.9; real quantities unchanged | y1947_1948_canon.py |
| A-CL1 | Monthly flood flag: a June–August month above 1.5× the 1901–46 normal; drought flag below 0.6× in June–September | monthly/economy_m.py |
| A-AG1–AG8 | Rice: 1.20 Mt in a normal year, need 270 g a head a day (1.60 Mt); crop shares Virippu 0.40 / Mundakan 0.45 / Puncha 0.15 set by their growing months' rain; response 0.45 dry, +0.05 wet to +30%, −0.3 flood beyond +45% (Puncha half); stocks 0.25 Mt in Aug 1947; ration share 0.45; the food department imports ahead to keep the 4-month projected stock above 1.5 months' need, cap 60,000 t a month; open-market premium 1.2 × stock gap + 0.15 × import share, halved by rationing; all weak | monthly/economy_m.py |
| A-MO1–MO5 | Kerala CPI starts at 0.95 × India's wholesale index (Aug 1947); moves 0.8 × its change + 0.35 × the change in the rice premium; bank rate 3% (as the RBI's); currency with the public Rs 30 a head (Rs 49 crore); Kerala notes replace Indian notes over 30 months from 1 Jan 1948, fully backed | monthly/economy_m.py |
| A-HZ1–HZ12 | Monthly K1 hazards (yearly base rates): major strike 1.2, general strike 0.05, police firing 0.15, land clash 0.3, jenmi protest 0.2, Tamil agitation 0.4, Kannada agitation 0.15, epidemic 0.5, flood or landslide 0.4, cyclone 0.05, bank run 0.1, sovereign's illness 0.02; multipliers logged each month (CPK line, price squeeze, Tenancy Act stage, language rights, food stress, flood months, the Reserve Bank) | y1947_1948_canon.py |
| A-HZo | Outcome sub-models of fired hazards (sector, size, days, result; place, dead, injured; disease, deaths ≥ 100) | y1947_1948_canon.py |
| A-CM1–CM3 | Communal hazards (direction 6): minor clash 0.6 a year, deadly riot 0.06, × the partition echo (Aug–Oct 1947 ×3, Nov 1947–Jan 1948 ×2, 1948 ×1.3, Hyderabad Sep–Oct 1948 ×2.5–2) × the League's line; politics events: religion grievance +0.15 for Malabar Muslims and savarnas (Aug–Oct 1947), +0.10 (Gandhi's murder), +0.20 and India +0.10 for Muslims (Hyderabad) | y1947_1948_canon.py |
| A-K7v1 | K7 v1 negotiation menus (treaty month and India's answer, railway price, UN timing, monazite partner, Mahé, the League's line, the RSS question, cabinet tension, the constitutional call): weights in the script, logged in the run's k7.json | y1947_1948_canon.py |
| A-SP1–SP3 | Football: Poisson goals from Elo (μ 1.35, home +60); inter-division Elo Malabar 1560, Travancore 1550, Cochin 1530, Canara 1450; league clubs 1450–1540 (◆ works and town clubs); two points for a win | monthly/kits.py, y1947_1948_canon.py |
| A-CA1 | Festival dates computed (low-precision ephemeris, Lahiri ayanamsa): Onam 11/13 and Pooram 4/5 exact against known dates, else one day late | monthly/festivals.py |
| A-DF1 | Kerala Defence Force: about 2,000 men (Nair Brigade) in Aug 1947, built linearly from April 1948 to option B (6,200 regulars, 6,200 reservists, Rs 293 lakh a year) by December 1949 | y1947_1948_canon.py |
| A-PP1 | Life-table death hazard for a man of 42 in 1948 Kerala: 0.9% a year (weak) | y1947_1948_canon.py |
| A-FB1–FB4 | Budget ME 1124: heads ×1.03 on prices; railway book value Rs 5 crore (weak); Alwaye plant Rs 50 lakh state share; imported rice Rs 600 a tonne landed, 5% handling loss | y1947_1948_canon.py |
| A-DM1 | Monthly population interpolated linearly between 15 Aug 1947 and 1 Jan 1949 | y1947_1948_canon.py |
| A-EC1 | Economic engine state: numpy float64, D draws first, money Rs crore, persons thousand; 13 sectors, 5 regions (islands behind a flag), 15 household cells a region (5 quintiles x 3 communities), 6 institutions | econ/state.py |
| A-EC2 | Economic accounts invariants raise an error at relative tolerance 1e-9: SAM row sums = column sums; nfa_t = nfa_{t-1} + saving - investment + valuation and net financial assets sum to zero; regions sum to the national total | econ/accounts.py |
| A-EC3 | Economic engine input digest (`data/processed/econ_inputs.csv`, < 2 MB, the only processed data file in git): annual core, so monthly source series are stored as annual means (needs 6+ months); values rounded to 7 significant figures; text of source truncated to 100 characters | data/build_econ_inputs.py, econ/inputs.py |
| A-EC4 | Economic downscaling to taluks and districts (derived, not simulated): taluk share of a region's sector output ∝ taluk 2011 Census persons x the district's GDVA per head relative to Kerala in the sector's category (Economic Review 2023, 2022-23 prices; agri less fishing, fishing, mining, manufacturing, construction+utilities, tertiary); districts without data (Udupi, Dakshina Kannada, Tirunelveli, Kanniyakumari) intensity 1; the 2022-23 mix is used for every year; weak | econ/regions.py |
| A-EC5 | Islands region is a proposed unit, not canon: off by default (zero weight, no output allowed); when switched on, population share 0.19% (Lakshadweep scale) and one pseudo-taluk; weak | econ/regions.py |
| A-EC6 | Economic engine legacy months: Aug 1947 - Dec 1948 come from `monthly/economy_m.py` unchanged (A-AG*, A-MO*), replayed with the approved run's population path (A-DM1); `econ/legacy.py` adds no assumption and its test must reproduce `month-1947-1948-s1948` (CPI, rice, imports, notes) float for float | econ/legacy.py |
| A-EC7 | 1948 benchmark sector structure = real Kerala 1950-51 state income (DES, constant 1960-61 prices), applied to the canon total Rs 464.2 crore; no sovereign divergence applied to the 1948 structure (B) | econ/benchmark.py, params/econ_benchmark_1948.yaml |
| A-EC8 | 1948 benchmark: banking, real estate and utilities carved out of the old-series heads at their 1960-61 NSDP ratios (B) | econ/benchmark.py |
| A-EC9 | 1948 benchmark crop split: 1961 Kerala output at 1960 Pink Sheet prices (rice, coconut as oil at 5,500 nuts/t copra and 63% oil, rubber, tea, coffee); unpriced crops at their group's priced value per hectare; weakest benchmark number (C) | econ/benchmark.py |
| A-EC10 | 1948 benchmark: household (small) industry split 35% coir, 65% other traditional; no 1950s value split in hand (C) | params/econ_benchmark_1948.yaml |
| A-EC11 | 1948 benchmark workforce: worker share 33.31% and worker distribution from Census 1961 (B); factory and estate workers by sector follow the canon firms run's 548,000 modern workers | econ/benchmark.py |
| A-EC12 | 1948 benchmark accounts not fixed by canon: government wage share 0.60, sales tax half of the income-and-sales head, retained profit 3% of private value added, current account 0 with exports closing it (gross trade pending E1-3), state enterprises consolidated with firms (pending E1-5); household saving is derived (C) | params/econ_benchmark_1948.yaml |
| A-EC13 | 1948 benchmark regions: sector GVA by division = canon mid-1948 population x the 2022-23 district intensity of A-EC4 (C: a modern pattern for 1948) | econ/benchmark.py |
| D-4 (data gap) | Allen–Studer rice prices for the 1780s look thin or interpolated (1782 = 1785) | economy |
| C-1 | 1757 Malabar back-projection ignores 1766–92 war/flight losses; true 1757 figure likely in upper band | calibrate |

## Data gaps
| Id | Gap | Effect |
|---|---|---|
| D-1 | Cochin 1911/1921 order to verify against census report | small |
| D-2 | Pepper and other export prices 1790–1947 | trade/fiscal after 1790 |
| D-3 | Literacy series by division 1875–1951 | needed for literacy engine and 1947 target |
| D-4 | Travancore revenue 1910–1947 by head (Administration Reports on archive.org, see SOURCES) | fiscal v2 calibrated only on three totals |
| D-6 | Indian prices 1921–47: most yearly values are prior knowledge (`data/manual/india_wpi_1914_1947.csv`) | every rupee figure after 1920 |
| D-7 | Kerala company and factory statistics before 1947 | firms engine untested |
| D-8 | Malayali emigration by year | demography 1900–47 |
| D-PO-1 | Taluk-level 1951 census tables (religion, livelihood) not extracted (Gazetteer OCR garbled); 2011 sub-district mixes used instead (A-PO-G1) | politics geography |
| D-PO-2 | Community × front cross-tabs (CSDS-Lokniti post-polls): only the 2021 topline report is in hand | politics B2 |
| D-PO-3 | Real Kerala yearly growth, inflation and unemployment 1980–2026 for the fundamentals backtest | politics B3 |
| D-PO-4 | The 1982 results file labels most Congress (I) candidates IND; 1957–2006 seats are not mapped to taluks | politics B1, B3 |
| D-5 | 1918 influenza mortality by district (to check the fitted 8.4%/3.1%) | demography |
| D-EC-1 | Census 2011 workers by sector for each taluk are not in hand; downscaling uses district GDVA per head 2022-23 instead (A-EC4) | econ regions |
