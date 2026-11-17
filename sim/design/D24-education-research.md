# D24 — Education and research engine

Status: **proposed 2026-11-17, for review with the user. Nothing built.** Not canon. Assumptions will be logged as A-ED-* (education)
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

### 4.1 Institutions and people
- Research institutes are rows in the same institution register: field (rice, coconut, rubber, pepper, cashew, tapioca, fisheries,
  coir, ceramics, chemicals, medicine, later physics, space, electronics, IT), owner (state, university, board, foreign-aided,
  firm), budget, scientists, year.
- **Scientists** stock from postgraduate outturn, less brain drain (to India and abroad, by the pay gap and openness, lever).
  Directors and notable scientists are named through the people register when an event needs them.

### 4.2 What research produces
Grounded in what research in a small developing country mostly did: **adapt** what exists abroad, and occasionally make
something local first.
- **Adaptation**: for each production technique not yet available in Kerala (D20 catalogue), an institute in its field cuts the
  wait: the technique's Kerala first year arrives earlier by an amount rising with the institute's scientists × years of funding
  (a hazard; lever). This is the D20 `tech_first` lever moved by research instead of by hand.
- **Kerala-first variants**: a small yearly hazard per funded institute of a local variant of a technique in its field (a new
  row in the catalogue with `origin: local`), with a productivity gain drawn from a capped range taken from the catalogue's own
  local techniques (Panniyur-1 pepper, HYV rice adaptations: research). Only crops and goods the kingdom grows or makes.
- **Extension**: the diffusion speed of a technique (D20 A-PD-35) rises with extension staff (payroll's development staff) and
  farmers' literacy (education stock).
- **Firm research**: off by era gate (D22 style) until the economy has firms that do it; then a share of large firms' profits
  (lever).
- Outputs: `research.year` (institutes, scientists, spending, adaptations and variants made, techniques brought forward),
  named results as (S) events for the month pages.

### 4.3 Opening (1959)
The canon institution list plus the real research stations that existed in the territory by 1958, kept where realistic for a
sovereign Kerala (D22's rule for real entities), each checked in research before it enters.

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
| E5 | research engine: institutes, scientists, adaptation, variants, extension | real lags of the catalogue reproduced in real mode | 1962 |
| E6 | firm research and later-era institutes by era gate | — | by era |

A 1959–66 non-canon check against `nc_f5` before each live date shows what moves.

## 8. Decisions for the user

| Id | Question | Options | Recommendation |
|---|---|---|---|
| E-U1 | Granularity of the stock | (a) taluk slot × settlement × age × sex × community × 9 levels (on demography's array); (b) division only | **(a)**: cheap, and it lets places, distance and community gaps act |
| E-U2 | One literacy | from the live date, education owns literacy; society, econ and demography read it (their own rules kept for replays) | **yes** |
| E-U3 | New schools and colleges | (a) management applications by rule + government decisions for universities and major institutions; (b) all by decision | **(a)**: that is how Kerala's colleges actually came (church, NSS, SNDP, MES) |
| E-U4 | Opening stock | real 1961 level ratios as the shape, scaled to canon's 63.8% literacy | **yes**, logged |
| E-U5 | Mothers' education → fertility and child mortality | (a) yes, from E4; (b) no | **(a)**: it is the centre of Kerala's real demographic story |
| E-U6 | Research output | (a) adaptation (earlier first years) + rare capped Kerala-first variants in fields the kingdom works in; (b) adaptation only | **(a)** |
| E-U7 | Live dates | shadow from 1959; schools and links 1961 (with D23 L3); demography links and research 1962 | **yes** |
| E-U8 | Research before the build | (a) one researcher pass for the opening and backtest data (section 6) before E0; (b) check during the build, as for D22 | **(a)**: the opening stock and the backtest both depend on it |
| E-U9 | Order with D23 | build D23 L2, L1, L4 first, then D24 E0–E3 (so L3 has its supply), then the D9 migration update | **yes** |
