# D21: Public finance — the payroll and the Plan's capital budget

Status: **design, proposed 2026-11-16** (user asked for it after the 1956-66 non-canon review). Nothing here is canon.
**F1 built (2026-11-16, shadow):** payroll engine (A-PF-1..4, `params/payroll.yaml`, 24 `payroll.*` levers). Non-canon 1956-66 (`nc_pay2`):
employees 160,000 → 213,000, teachers 72,000 → 98,500 (school-age children), wage bill Rs 10.8 → 14.4 crore. Pay is 59% of the schools head,
41-42% of health and public works, but only 16% of general administration and police (Rs 5 crore of Rs 31 crore in 1966): that head is far
larger than its staff explain, to resolve in F4. Engineering staff double with the road stock (the road issue below).
**F3 built (2026-11-16, first part):** the Annual Plan (A-PF-P1..P4: `government._annual_plan`, ledger kind `set_capital`,
plan.yaml `annual_plan`, the register's netting). The schemes pool and the split by head of development are built too (A-PF-P7, P8; unit costs C, NEEDS-DATA). F3 is complete.
**F2 built (2026-11-16, shadow):** pay awards and pay commissions (A-PF-5, A-PF-6; `params/payroll.yaml` `pay`; 9 levers `payroll.award.*`,
`payroll.revision.*`). The employees' and teachers' bargaining unit is the labour engine's existing unit `public`; from 1959-01 its settlements
are paid as DA, and DA pressure brings a pay commission whose report merges the DA into the basic with a fitment. Events: the DA rise, the
commission appointed, the report implemented or shelved. The scales in force when the payroll opens (1956) count as the last setting; canon has no revision in 1956-58 and
none is dated (user, 2026-11-16). Its cost reaches the heads only when F4 makes the payroll live.
**F4 built (2026-11-16):** the live switch (A-PF-7..9; `params/payroll.yaml` `live`; levers `fiscal.payroll.live`, `fiscal.payroll.nonwage_floor`).
From the January plan of 1959 each staffed head is the payroll's wage bill plus a non-wage part grown as the head grew, and the budget sets
government consumption (no longer scaled to a fixed share of GDP). Capacity teachers follow filled teacher posts; revenue public works only
maintain roads (new miles from the Plan's schemes), which ends the 1959-66 road doubling and the engineering staff that followed it.
`capital.ratio_of_gdp` is retired in practice: the Annual Plan replaces its line every year from 1959 (A-PF-P1). The general administration
and police head is **not** changed: it is canon's own size (Rs 1,279 lakh of Rs 2,133 lakh in the approved 1948 budget, Rs 1,871 lakh in 1957),
so its pay is a small share. **Split (user, 2026-11-16), A-PF-10:** from the 1959 budget the head is published with eight sub-heads at canon's
totals (police; secretariat and districts; tax collection and forests; justice and jails; development departments; the palace, civil list and Devaswom;
pensions; other). It is canon's old "ordinary costs" line (every civil department but schools, health and works), which is why pay explains so little of
it. Shares are C derived from A tables (the real demands for grants of 1956-58 in Gazette of India appropriation acts; research/real-admin-heads-1950-1966.md): police 0.10, secretariat 0.10, tax and forests 0.12, justice 0.055, development departments 0.38, palace and Devaswom 0.04, pensions 0.07, other 0.135. The real eight groups are 36-41% of real revenue grants, canon's head about 60%: canon's head is larger than its real counterpart; levers `fiscal.subhead.<sub>.nonwage_mult`.
Non-canon 1956-66 with F2 and F4 live (`nc_f4`, against `nc_pay2`): DA rounds in 1961-01 (4.6%), 1963-01 (2.7%), 1964-07 (8.8%) and
1965-10 (7.4%) bring DA to 25.6% of basic by 1966 against a CPI rise of 34% since 1958 (about three quarters neutralised); the DA pressure
appoints a pay commission in October 1965 (real Kerala: the Unnithan Pay Commission, February 1965), reporting in 1967. Wage bill Rs 12.6 crore
(1958) → Rs 19.0 crore (1966), against Rs 14.4 crore with no DA. Road stock 8,880 → 9,029 miles (the Plan's schemes only), against 19,721;
employees 206,000 (engineering no longer doubles). Capacity teachers follow posts: 27,880 → 36,111. GDP and CPI are unchanged to the
decimal shown. The 1956 wage bill is Rs 12.1 crore, not 10.8: the earlier runs lacked the flat DA of Rs 7 because a World loaded from 1955
did not carry the new levers (fixed: a loaded World now gains params declared after it was saved).
Non-canon 1956-66 with F5 and the split (`nc_f5`; last pay revision 1956): pensioners 50,000 → 56,000, pension bill Rs 1.7 crore (1956) →
Rs 2.6 crore (1966) with DA relief; the development departments cadre follows the Plan's committed tail, so employees reach 208,366 in 1964
(real 235,000; band 200-270k, now in band; teachers 1957 73,700, in band). A commission appointed in January 1964 reports in July 1965 (DA merged:
16.9% → 7.4%); wage bill Rs 12.7 crore (1956) → Rs 21.4 crore (1966). In 1966 the head is Rs 3,136 lakh: police 555, secretariat and districts
680, tax collection and forests 371, justice and jails 154, development departments 439, palace and Devaswom 249, pensions 252 (the model's
pension bill: 256), other 435. GDP unchanged.
Non-canon 1956-66 with schemes (`nc_sch`), built 1960-66: 11,080 classrooms, 3,385 beds (stock 7,157 → 11,065), 212 dispensaries
(246 → 463), 84,000 irrigated acres, 153 road miles. Found on the way: the road stock doubles 1959-66 (9,659 → 19,721) without the
Plan, from the public works head (A-FC-*, pre-existing): to review in F4.
Non-canon 1956-66 (`nc_plan5` against `nc_lp`): the Board drafts a Second Plan of Rs 15,726 lakh (canon core: 15,700) and a Third of
Rs 18,873 lakh. Public investment rises from Rs 2-3 crore to Rs 9-11 crore a year (about 1.2% of GDP). Resources bind every year:
the Second Plan is 61% fulfilled (real Kerala 92%) and Plan spending is about 2% of GDP (real band 4-8%). Construction is unchanged
(the production layer reads econ's investment share, not the register: D20 section 9 decision).
With the user's option (b) (A-PF-P6, run `nc_planb`): Second Plan 88% fulfilled; public investment Rs 14-18 crore a year (1.7-2.4% of GDP,
inside the band); Plan spending about 2.7% of GDP; external Plan credits outstanding Rs 53 crore by 1966. The Plan years also raise the
RBK's ad hoc bills (printed money) from Rs 33 crore (no Plan) to about Rs 94 crore by 1966, leaking about Rs 72 crore through imports:
deficit financing is a live storyline and an input to D22.
Calibration figures come from `research/real-budgets-1950-1966.md` (section 6 is filled when it lands).

## 1. Why

The 1956-66 non-canon run (`world-1956-01_1966-12-nc_lp-s1955`) showed:

| finding | number | cause |
|---|---|---|
| public investment is tiny | Rs 2-3 crore a year, about 0.3% of GDP | `econ_fiscal.yaml capital.ratio_of_gdp: 0.003` (C placeholder); the Plan's size is not spent |
| the Plan has no money | canon Second Plan Rs 19,200 lakh 1958-63 (about Rs 38 crore a year) | only its sector *shares* act (`kits/plan.py`, pull on budget heads) |
| teachers barely grow | 27,706 → 29,141 in 1957-66 (+5%) while population +22% | `kits/capacity.py` treats teachers as a stock built by real spending with depreciation, not posts on a payroll |
| construction shrinks | output index 0.79 by 1966 | total investment fell about a third 1960-63; prod reads econ's investment share, not the register |
| government wage bill unknown | — | budget heads are lump sums; no employees, pay scales, DA or pay revisions |

## 2. What exists (keep it)

- **Revenue**: tax heads levied on sector value added (A-EC23), buoyancy, effort (`econ_fiscal.yaml`).
- **Budget**: the government agent's July budget pass: 8 spending heads, envelope from revenue and the deficit rule, policy
  catalogue, the Plan's pull on heads (A-J3*).
- **Development Fund**: projects (`params/projects.yaml`, development engine) with capital, running costs into the budget,
  external loans, debt-service check (builds engine).
- **Capacity**: teachers, beds, dispensaries, road miles from head spending (A-FC-*); power from development.
- **Investment register** (D16 phase 5, live from 1957): every investor's capex, posted to the accounts.
- **Labour engine**: bargaining units, strikes, wages; the DA on plantations is indexed to the CPI (canon, June 1956).

## 3. Design A — the payroll

A **cadre table** replaces the lump sum for the wage part of each head.

- Cadres (one row each): general administration, police, revenue and land, teachers (government schools), teachers (aided
  schools, if the State pays them), health staff, engineering (PWD, irrigation, electricity), the Kerala Defence Force, other.
- Each cadre has **posts** (sanctioned), **filled** (lag to recruit), a **grade mix** (last grade, clerical, technical,
  teacher, gazetted) and a **basic pay by grade**. Wage bill = Σ filled × basic × (1 + DA) + allowances.
- **DA**: neutralises a share of CPI rise since the last pay revision (the share is a policy number).
- **Pay revisions**: a government decision (a pay commission event) every few years or under pressure. The pressure is
  government employees as a **bargaining unit** in the labour engine (the NGO and teachers' unions), with salience in politics.
- **Posts**: sanctioned in the budget pass. Each cadre has a driver: pupils per teacher (from the school-age population and
  enrolment), beds per nurse/doctor (from the beds stock), population per policeman. The government chooses the ratio (policy),
  and the envelope caps it.
- **Outputs**: `payroll.year` (posts, filled, wage bill by cadre, DA, pay index), public employment to the labour and econ
  engines (public_admin/education/health workers), the wage bill as the wage part of each head, pensions later (F5).
- **Capacity**: teachers and health staff become **filled posts**, not a depreciating stock. Buildings (classrooms, beds,
  dispensaries, roads) stay stocks built by capital spending (design B).

## 4. Design B — the Plan as a capital budget

- The Plan has a **size** as well as shares. Canon Second Plan: Rs 19,200 lakh (core 15,700, reserve 3,500), 1958-63.
- **Annual Plan** (each July budget): this year's outlay = the Plan's remaining size phased over its remaining years, cut to
  **resources**: revenue surplus + market borrowing (within the debt rule) + external loans + Development Fund. The gap is the
  **shortfall**; fulfilment uses it (A-J3f/g already exist for shares).
- **Spending by head of development**: agriculture and irrigation, power, industry (the Development Fund's projects), roads and
  transport, education, health, housing and urban, other. Each head funds:
  - **named projects** (projects.yaml: Kayamkulam, Neriamangalam, Vizhinjam...), as now; and
  - a **schemes pool** with unit costs that builds stocks: classrooms, beds, dispensaries, road miles, irrigated acres, minor works.
- Plan capital goes to the **investment register** as public capex, so construction and capital-goods demand follow
  (econ through the register; the production layer once its register link is on).
- Plan **revenue items** (new teachers, health staff, extension workers) become posts in design A after the scheme completes
  (the committed-expenditure tail that real Indian states carried into the next Plan).
- `capital.ratio_of_gdp` retires. Its role passes to the Annual Plan outside named projects.

## 5. Links

| from | to | what |
|---|---|---|
| payroll | labour | government employees as a bargaining unit; public wage settlements |
| payroll | econ / accounts | wage bill = government consumption (wages); public employment |
| payroll | politics | pay revision and DA as issues; the employees' unions |
| Plan | investment register | public capex by asset sector → construction, machinery, imports |
| Plan | capacity, development | schemes build stocks; projects as now |
| register | prod | construction demand (needs the user's decision on the prod–register link, D20 section 9) |
| budget | both | the envelope and the debt rule bind both; the Plan's pull on heads stays |

## 6. Calibration (from the research)

Source: `research/real-budgets-1950-1966.md` / `.csv` (Kerala budget speeches 1957-58 to 1969-70, grade A; Ceylon Central
Bank reports FY1954/55-1964/65). Kerala NSDP at current prices from the econ digest (DES Kerala): Rs 432 crore 1960,
Rs 711 crore 1965.

| measure (real Kerala) | value | share of NSDP | band for the kingdom |
|---|---|---|---|
| revenue expenditure 1960-61 (RE) | Rs 47.6 crore | 11.0% | 9-15% |
| capital outlay 1960-61 / 1962-63 (RE) | Rs 8.7 / 13.9 crore | 2.0% / about 2.6% | 1.5-4% (non-Plan and Plan capital together) |
| Plan outlay 1960-61 / 1963-64 / 1964-65 | Rs 22.1 / 36.8 / 44.4 crore | 5.1% / about 6.3% / about 6.5% | 4-8% |
| Second Plan 1956-61: target / spent | Rs 87 / 80.2 crore | 92% fulfilled | fulfilment 75-100% |
| Third Plan 1961-66 target by head | agriculture 43.0, irrigation and power 59.2, industries 17.2, transport 10.9, social services 37.9, other 1.8 (Rs crore of 170) | — | Plan head split starts near this unless the kingdom's own Plan says otherwise |
| revenue balance | small deficits to 1962-63 (Rs 0.3-6.4 crore), small surpluses 1965-68 | under 1% | — |
| DA | increases 1958, 1962, 1964, 1967-68 (central rates 1967-68: Rs 6 crore a year extra); cumulative DA by 1968-69 about Rs 10 crore on Rs 137 crore revenue spending | — | DA rises in steps under pressure, about 7% of revenue spending by the late 1960s |
| pay of the low-paid, 1958-59 | Rs 2.25 crore a year (village officers, primary teachers, nurses...) | — | a pay revision costs a few % of revenue spending |

**The kingdom.** The canon Second Plan (Rs 19,200 lakh over 1958-63, about Rs 38 crore a year) is about 5% of the
kingdom's GDP (Rs 738 crore, 1960, run nc_lp). That matches real Kerala's ratio, so the canon Plan is in proportion. The
engine's public capital (about 0.3% of GDP) is the outlier. Real Kerala's receipts include central transfers, and the
kingdom has none (`sovereign.central_transfers: false`), so the kingdom must raise the same share from its own taxes,
customs and borrowing. Resources will bind the Plan harder, which is the right tension.

**Not found (calibrated by judgement, grade C, within the user's creative licence):** the wage bill share of revenue
spending, employees by cadre, teachers, and pay by grade. F1 sets them from the 1956 capacity stocks (teachers, beds) and
stated ratios, logged as A-PF-* (C), and flags them for a later research pass (Kerala Statistical Abstract and the 1961
Census on government employees).

## 7. Decisions for the user (canon)

**User, 2026-11-16: "We can take some creative liberties from the real scenarios."** The real Travancore-Cochin, Kerala and
Ceylon records set the plausible ranges (bands, orders of magnitude, the kind of events). The kingdom's own choices need not
copy them. Working choices adopted on that basis (provisional; the user can overrule): 1 yes, 2 discretionary with pay
commissions, 4 later. Item 3 stays a decision point for a year proposal. Item 5 is decided with the D20 live switch.
Calibration bars in section 6 are therefore bands, not point targets.


1. **Does the Second Plan's Rs 19,200 lakh become real spending**, phased and cut to resources from the July 1959 budget?
   Recommended: yes. Canon has adopted it, and the engine spending only its shares is a method gap, not a choice.
2. **Government employees' DA**: indexed (like plantation DA since 1956) or discretionary, with pay commissions every 5-7 years?
   Recommended: discretionary, with the union pressing through the labour engine.
3. **Aided-school teachers paid directly by the State?** (Real Kerala's Education Act of 1958-59 brought this in.) It adds
   tens of thousands of posts to the payroll and is a big political storyline. Recommended: propose it as a decision point
   in the next year's proposal, not decided here.
4. **Pensions**: model now or later? Recommended: later (F5). They matter from the 1970s.
5. **Production layer ↔ investment register link** (pending from D20 section 9): needed for construction to follow public works.

## 8. Build phases

| phase | what | test |
|---|---|---|
| F1 | cadre table, wage bill, posts sanctioned in the budget pass; shadow (the heads keep their totals) | the wage bill share within the real band at the base year |
| F2 | DA, pay revisions, government employees as a bargaining unit | DA path against CPI; a revision event fires under pressure |
| F3 | the Plan's size: Annual Plan, resources, shortfall; schemes pool with unit costs; to the investment register | Plan actual / Plan size against real Kerala's Second Plan fulfilment |
| F4 | live switch: heads = wage bill + non-wage; capacity teachers = filled posts; `ratio_of_gdp` retired | real-mode backtest 1957-66 (section 6); a 1959-66 non-canon run |
| F5 | pensions, the committed tail of Plan schemes | built 2026-11-16 (A-PF-11, 12); backtests/bt_payroll.py |

Each phase logs its assumptions (A-PF-*) in `ENGINES.md`. No canon year is rerun without the user's say.

## 9. Levers (user, 2026-11-16: "expose as many levers or params as possible")

Every number a session, a proposal or an event may want to move is a **dated parameter** in `policy/params/public_finance.yaml`
(read through the params engine each month). To steer one, add to a year's steering file:

```yaml
directives:
  - {id: plan-pause-1962, set_param: fiscal.plan.pace, value: 0.6, from: "1962-07"}
```

A catalogue entry can set the same paths through its `instrument` list, and an engine event can too. Changes are appended (history is
never rewritten). Current levers:

| lever | default | what it moves |
|---|---|---|
| `fiscal.plan.on` | 1 | the Annual Plan at all (0 = the old placeholder line) |
| `fiscal.plan.pace` | 1.0 | the year's phased Plan amount (push or pause) |
| `fiscal.plan.borrow_share` | 0.25 | market borrowing counted as Plan resources (share of revenue) |
| `fiscal.plan.revenue_share` | 0.30 | Plan revenue spending (staff, schemes) against capital |
| `fiscal.plan.credit_share`, `credit_rate`, `credit_term_years` | 0.20, 0.03, 20 | foreign Plan credits (0 = no aid) and their terms |
| `fiscal.plan.successor_share_of_gdp` | 0.05 | size of a Board-drafted successor Plan |
| `fiscal.plan.tilt.<head>` | 1.0 | weight of education, health, housing_other, industry, agriculture, irrigation, power, transport |
| `fiscal.schemes.cost_mult` | 1.0 | every scheme's unit cost (waste, leakage, cheaper designs) |
| `fiscal.schemes.lag_mult` | 1.0 | every scheme's building time |
| `payroll.pay_index` | 1.0 | every basic pay (a pay revision or commission award) |
| `payroll.da_rs_month`, `payroll.da_pct` | 7, 0 | flat and percentage dearness allowance |
| `payroll.recruit_months`, `payroll.max_post_growth` | 9, 0.08 | how fast vacancies fill and posts may grow |
| `payroll.freeze` | 0 | a recruitment freeze |
| `payroll.aided.paid_by_state`, `payroll.aided.grant_share` | 0, 0.80 | direct payment of aided-school teachers; the grant's share of their pay |
| `payroll.<cadre>.coverage`, `payroll.<cadre>.pay_mult` | 1.0 | per cadre (teachers_govt, teachers_aided, police, administration, hospital_staff, dispensary_staff, engineering, defence_force): posts against the driver, and a cadre-only pay change |

The Plan itself (size, shares, period) stays the user's through the steering file's `plans` list (A-J3j).
