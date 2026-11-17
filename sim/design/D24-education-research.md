# D24 — Education and research engine

Status: **design approved 2026-11-17** (user: "Take the recommended": E-U1 to E-U11; `state/decisions.md`). Section 4 revised the same day after the user's note on research. Not canon. Assumptions will be logged as A-ED-* (education)
and A-RS-* (research) in `sim/ENGINES.md`.
Feeds D23 link L3 (skills) through the interface in D23 section 5. Next after D24: the D9 update for migration between taluks and
divisions (D23 U6).

## 1. What exists now (checked 2026-11-17)

| Where | What it does | Weakness |
|---|---|---|
| `society` engine | adult literacy by division × stratum × sex, each January, from school places bought by the education budget (A-S2..S8, built for 1757–1947) | literacy only; no grades, no enrolment, no colleges; weak fit (ENGINES.md) |
| `demography.edu` | splits the literate into five grades by fixed ratios | **placeholder** (A-DM2-3: the 1961 Census education file had no rows) |
| econ | its own literacy path (A-EC42), schooling in TFP (A-EC16, θ_h 0.10), the educated queue (A-EC33, Harris-Todaro, 1961 live register 141k) | a separate literacy measure from society's; queue not tied to any graduate count |
| payroll (D21, live 1959) | teacher posts (government and aided) sanctioned from the school-age population | posts follow children, not enrolment or policy |
| capacity | teacher stock follows payroll's filled posts | — |
| development | education projects' running costs | spending only |
| prod (D20) | five skill tiers; techniques carry an `origin` (world / local) and a first year | nothing supplies skills; "Kerala-first R&D" deferred |
| canon | University of Kerala (1857), colleges (Maharaja's, Sanskrit, women's, medical schools); 1958: Kerala Teachers (Service Code) Act; aided-school management and grant-in-aid kept; adult literacy 63.8% (Dec 1958) | no engine owns institutions after 1947 |

So the World has no schools, pupils, graduates or scientists. Literacy is a single rate, and three engines (society, econ and
demography) each hold a version of it.

## 2. Scope

**Education:** primary (classes 1–4/5), upper primary, high school to SSLC, pre-degree/higher secondary, technical (ITI,
polytechnic), colleges (arts and science), professional (engineering, medicine, agriculture, law, teacher training),
postgraduate; adult literacy campaigns; management (government, aided, unaided), fees, grants, teachers, places, admissions and
community quotas; students and teachers in politics.

**Research:** research stations and institutes (agricultural, fisheries, industrial, medical, later space and IT), scientists,
budgets, what they produce (adapted and Kerala-first techniques), extension, and brain drain.

**Not in D24:** what is taught (curricula as prose only), language policy as a separate engine (it stays a decision with
levers here), sport in schools (sport engine).

## 3. The education engine

### 3.1 State

- **Attainment stock** `edu.A[slot, settlement, age, sex, community, level]`: the share of each demography cell at each of eight
  levels: none, literate (no schooling or campaign), primary, upper primary, secondary (SSLC), higher secondary / pre-degree,
  technical (ITI, diploma), degree, postgraduate/professional (nine values with the split of technical). Shares, applied to
  `demography.N`; they age with the cohort each January. Movers carry the shares of their origin cell (migration). Deaths are
  equal across levels at first (A-ED, weak; the education gradient in mortality is a later refinement).
- **Enrolment** `edu.E[slot, settlement, sex, community, stage, class]` for the academic year, by management type.
- **Places** by stage, division and management: teachers (payroll's filled posts by cadre) × the pupils-per-teacher norm, and
  school and college seats from the institution register.
- **Institution register** (D22 style): every college, university, polytechnic, ITI, training college and research institute is
  a named row (name, place, management, founder group, year, seats by faculty, staff). Schools stay as counts by division ×
  management × stage (thousands of them; named only when an event needs one).

### 3.2 Each academic year (June; results in March–May)

1. **Entry at age 5–6**: entry rate by cell = f(places per child in the division, household income class, the community's
   aspiration (society), the mother's attainment, the distance proxy (transport travel time, settlement)).
2. **Progression**: promotion, repetition and dropout rates by stage and cell. Dropout rises with poverty (households'
   deprivation), child labour demand (agriculture's labour demand, cashew, coir and fishing seasons) and falls with the
   expected return (L3 tier wages over the unskilled wage) and with free meals and fee concessions (levers).
3. **Rationing**: where applications exceed places (a stage, division and management), places go by merit and the reservation
   rule in force (levers; real Kerala's community quotas are the research). Unplaced pupils drop out or move to unaided places
   if their class can pay.
4. **Examinations**: SSLC and degree pass rates by cell (lever plus teacher-quality and pupil-teacher terms); passes add to the
   attainment stock; failures repeat or leave.
5. **Outturn** by level and field each year → `education.outturn`.
6. **Adult literacy**: a share of adults move none → literate when a campaign is funded (catalogue instrument; real Kerala's
   1989–91 total literacy campaign is the later anchor).

### 3.3 Who supplies places

- **Teachers**: payroll owns posts. From the live date payroll's sanction driver for teacher cadres becomes **enrolment ×
  the norm** (pupils per teacher by stage, lever) instead of the school-age population, capped as now (max_post_growth). The
  teacher-training outturn caps how fast posts can be filled.
- **New schools and colleges**: three ways in.
  (a) **Management applications by rule**: when unmet applications in a division and stage exceed a threshold, the community
  managements (church bodies, the caste and community societies, Muslim educational bodies, the state) apply, weighted by the
  community's unmet demand, wealth (households) and organisation; the government's sanction rule (lever) grants or refuses.
  New colleges become named rows.
  (b) **Government decisions** in year proposals: universities, medical and engineering colleges, institutes.
  (c) **Catalogue instruments**: schemes (school-building programmes, free meals, fee abolition, scholarships).
- **Cost and finance**: unit cost by stage and management; government schools from the "schools and the university" head;
  aided schools by grant-in-aid (teachers' pay plus a maintenance grant, levers); unaided by fees. The engine publishes the
  non-wage cost; D21 keeps the wage bill.

### 3.4 Opening stock (1 January 1959)

- Must reproduce **approved canon**: adult literacy 63.8% and the society engine's 1958 rows by division × stratum × sex.
- Built by cohort back-casting: each cohort's schooling from the approved literacy path when it was 5–14 (the society runs
  1888–1958 are saved), split into levels by **real Kerala level ratios** (1961 Census educated persons by level, research),
  scaled to canon's literacy (A-ED, logged: the kingdom is more literate than real Kerala in 1961, so the ratios are a shape,
  not a level).
- Enrolment and places: the approved 1958 budget, payroll's teachers (about 72,000 posts) and the canon institution list.

### 3.5 What it feeds

| Reader | What | Replaces |
|---|---|---|
| D23 L3 (prod) | `education.stock` by tier and division; `education.outturn` | demography's placeholder |
| labour | educated unemployment from L3 (by tier, division) | econ's educated queue A-EC33 |
| econ | average years of schooling in TFP (θ_h) | econ's literacy A-EC42 |
| society | literacy by division × stratum × sex (from the stock); caste aspiration reads enrolment gaps | society's literacy block (kept for 1757–1958 replays) |
| demography | **mothers' education → fertility and child mortality** (elasticities, calibrated on 1961–91 district data); `demography.edu` from the stock | A-DM2-3 |
| households | school spending (fees, books) in the LES "other" good; class mobility: degree holders into the middle class | A-HH-9's fixed middle-class rule |
| politics | students (enrolment, pass rates, fee rises), educated unemployed, teachers' unions (payroll), managements as a lobby | — |
| payroll | teacher post driver = enrolment × norm | school-age driver |
| migration (D9 update) | graduates and the educated unemployed move and emigrate more readily | — |

## 4. The research engine

Revised 2026-11-17 after the user's note: research raises productivity **incrementally and realistically**; it is done by
**companies as well as the government**; and it needs **research workers and institutes**.

### 4.1 Who does research
- **Performers**, each a row in the institution register with field, owner, place, budget and staff:
  - government institutes and research stations (agricultural, fisheries, industrial, medical; later physics, space,
    electronics);
  - universities and colleges (research share of faculty time, lever);
  - commodity boards and co-operatives (rubber, coir, cashew, coconut; levies fund them);
  - **company laboratories**: a firm or group (D22 register, D20 named works) opens an R&D unit when its R&D spending passes a
    threshold; below it the spending is in-house development with no named lab;
  - foreign-aided and foreign-owned labs (aid programmes, foreign affiliates).
- **Fields** are the D20 good families (rice, coconut and coir, rubber, pepper and spices, cashew, tea, tapioca, fisheries,
  ceramics, chemicals and fertiliser, engineering, textiles, medicine, power, later electronics and IT), so every result lands on
  named goods.

### 4.2 Research workers
- A **research labour market**: scientists and engineers (degree and postgraduate stock), technicians (diploma and ITI) and
  support staff. Each performer's spending buys staff and equipment in a fixed mix by field (lever); staff is the binding input.
- Supply: the education stock and outturn by field (section 3), less those in production's technical and managerial tiers
  (D23 L3: the same people), less brain drain to India and abroad (the pay gap and openness, lever).
- Price: research pay = the technical/managerial tier wage × a premium that rises when posts outrun the supply. When staff
  is short, a budget buys less research (real research = spending ÷ research cost index), so money alone cannot buy results.
- Named directors and notable scientists come from the people register when an event needs them.

### 4.3 How firms decide to spend
Each year, per firm group and named works (D22 G2 accounts), and per sector for the small-unit bins:
`R&D / sales = base_s × size term × competition term × appropriability term × (1 + tax credit) × finance term`
- **size**: larger firms spend a larger share up to a ceiling (fixed costs of a lab);
- **competition**: exposure to imports and export markets (tariff, export share) raises it; a protected monopoly spends less;
- **appropriability**: patent and licensing regime (lever), and how easily rivals copy (field);
- **policy**: R&D tax credit, grants and matching funds (levers, catalogue instruments);
- **finance**: cash flow and the cost of capital (D22 company accounts), so a slump cuts R&D.
The base by sector is calibrated so that in the base years Kerala's company R&D sits in the band of real Indian company R&D
for that period (research; India's R&D was mostly government in the 1950s–70s). Government research is a budget head
(development and the research heads), set by the budget and by decisions.

### 4.4 What research produces (incremental)
1. **Knowledge stock by field**: `K_f(t) = (1 - δ) K_f(t-1) + R_f(t)`, with `R_f` the real research of every performer in the field
   (government, universities, boards, firms) and δ the obsolescence rate (lever; the literature's 15% a year is the default to check).
2. **Productivity**: each year the efficiency `z` of establishments making goods in field `f` (D20's per-unit efficiency, which
   already carries learning by doing, A-PD-11) rises by
   `Δln z = ε_f × Δln K_f`, with ε_f the output elasticity of research capital (lever by field; literature range for
   developing-country and agricultural research, research to set). Small, steady, cumulative: tenths of a point a year,
   not jumps.
   - **Own and spillover**: a firm's own research gives the full ε to its own establishments; a share (lever) spills to every
     establishment in the field; public research is all spillover, delivered by extension (step 5).
   - **Absorptive capacity**: own research also raises how fast the firm takes up foreign techniques (D20 adoption).
3. **Adaptation**: for a technique not yet available in Kerala, `K_f` above a threshold brings its first year forward (a
   hazard; D20 `tech_first` moved by research, not by hand).
4. **Kerala-first variants (rare)**: a small yearly hazard rising with `K_f` of a local variant of a technique in its field, a
   new catalogue row with `origin: local` and a gain drawn from a capped range taken from real local techniques (research).
   Only goods the kingdom makes or grows.
5. **Extension and diffusion**: public research reaches small units and farms through extension staff (payroll's development
   staff) and farmers' literacy (education stock); it raises the spillover share and the D20 diffusion speed (A-PD-35).
6. **Agriculture** gets the same: yields in the agriculture engine rise with the knowledge stock of the crop's field
   (an explicit term, D20 joins the tonnes).

### 4.5 No double counting
Econ's catch-up TFP (A-EC16) and production's drift (A-PD-33) already produce growth with no research in the model. From the live
date the existing productivity growth is **split, not added to**: at the base, the knowledge stocks grow at their calibrated
1959 research levels, and the catch-up or drift term is reduced by exactly what research gives at those levels (a logged
decomposition, A-RS). So the baseline path is unchanged; only research above or below its base level moves growth. The
frontier catch-up keeps the part that comes from abroad.

### 4.6 Outputs
`research.year`: performers, spending by performer type and field, research workers by type, pay, the knowledge stocks,
productivity added by field, adaptations and variants, brain drain. R&D share of GDP and the government/company split are
indicators compared with India and Ceylon. Named labs and results become (S) events for the month pages.

### 4.7 Opening (1959)
The canon institution list plus the real research stations and boards that existed in the territory by 1958, kept where
realistic for a sovereign Kerala (D22's rule for real entities), each checked in research before it enters. Company R&D opens
small, from the calibrated base, with named labs only where research shows a real one existed.

## 5. Decisions, laws and levers
Catalogue instruments and year-proposal decisions, each with levers in `policy/params/education.yaml` and `research.yaml`:
free primary education, fee levels by stage, free meals, scholarships by community, grant-in-aid terms, the reservation rule in
admissions, the medium of instruction (Malayalam / English by stage), the sanction rule for new schools and colleges, taking over
aided schools, university creation and division, pre-degree in colleges or schools, the pupils-per-teacher norm, adult literacy
campaigns, research budgets by field, the brain-drain controls. Canon already fixes two: the 1958 Teachers (Service Code) Act and
aided management with grant-in-aid kept.

## 6. Calibration and backtest

Real mode (as D20 and econ): drive the engine with real Kerala 1961–91 spending and teacher posts, compare:
- literacy by district and sex (Census 1961, 71, 81, 91);
- enrolment by stage, dropout, SSLC pass rates (Kerala Economic Review, Statistics for Planning);
- colleges, seats and outturn (engineering, medical);
- educated unemployment (employment exchange live registers);
- female education and fertility / infant mortality by district (the Kerala transition).
Research to gather before E1 (none invented here): 1961 Census educated persons by level by district; 1958–61 schools, pupils,
teachers by stage and management; colleges and research stations in the territory by 1958; reservation rules in admissions;
pass rates; live registers by education; district fertility and IMR by female literacy.

## 7. Build phases

| Phase | What | Test | Live |
|---|---|---|---|
| E0 | register and attainment stock; opening 1959 stock matched to canon | literacy 63.8% and society's rows reproduced; stock ages with demography exactly | shadow 1959 |
| E1 | schools: entry, progression, rationing, exams, places from payroll | enrolment and pass rates in the 1961 band (real mode); sums tie to demography | shadow |
| E2 | colleges, technical, professional; applications rule; outturn | outturn by field in band 1961–71 | shadow |
| E3 | links: L3 stock, labour, econ, society, payroll driver | replay identical with switches at 9999 | **1961 with D23 L3** |
| E4 | demography links (fertility, child mortality), households, politics | district transition backtest | 1962 |
| E5 | research engine: performers (government, universities, boards, companies), research workers and pay, knowledge stocks, incremental productivity, adaptation, variants, extension; the TFP split (4.5) | baseline path unchanged at base research; R&D share and government/company split in the India band; agricultural research returns in the literature band (real mode) | 1962 |
| E6 | later-era fields (electronics, space, IT) and company labs by era gate | — | by era |

A 1959–66 non-canon check against `nc_f5` before each live date shows what moves.

## 8. Decisions for the user

| Id | Question | Options | Recommendation |
|---|---|---|---|
| E-U1 | Granularity of the stock | (a) taluk slot × settlement × age × sex × community × 9 levels (on demography's array); (b) division only | **(a)**: cheap, and it lets places, distance and community gaps act |
| E-U2 | One literacy | from the live date, education owns literacy; society, econ and demography read it (their own rules kept for replays) | **yes** |
| E-U3 | New schools and colleges | (a) management applications by rule + government decisions for universities and major institutions; (b) all by decision | **(a)**: that is how Kerala's colleges actually came (church, NSS, SNDP, MES) |
| E-U4 | Opening stock | real 1961 level ratios as the shape, scaled to canon's 63.8% literacy | **yes**, logged |
| E-U5 | Mothers' education → fertility and child mortality | (a) yes, from E4; (b) no | **(a)**: it is the centre of Kerala's real demographic story |
| E-U6 | Research output | incremental productivity from knowledge stocks (own, spillover, extension) + adaptation + rare capped Kerala-first variants (section 4.4) | **yes** (user, 2026-11-17: incremental, realistic) |
| E-U10 | Who does research | government, universities, commodity boards, companies and foreign labs from 1959; company R&D by the rule in 4.3 | **yes** (user, 2026-11-17) |
| E-U11 | No double counting | split existing TFP and drift into research and catch-up at the base (4.5), so only research above or below its base moves growth | **yes** |
| E-U7 | Live dates | shadow from 1959; schools and links 1961 (with D23 L3); demography links and research 1962 | **yes** |
| E-U8 | Research before the build | (a) one researcher pass for the opening and backtest data (section 6) before E0; (b) check during the build, as for D22 | **(a)**: the opening stock and the backtest both depend on it |
| E-U9 | Order with D23 | build D23 L2, L1, L4 first, then D24 E0–E3 (so L3 has its supply), then the D9 migration update | **yes** |
