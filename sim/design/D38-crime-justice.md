# D38. Crime, police and justice (D25 packet J1, D27 row J1)

*Status: **proposed 2026-11-19**, phase 4 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase4-trade-society-crime.md` (P4, section J1,
with its tags) and `data/kerala_crime_ipc.csv`, `kerala_police_strength.csv`, `kerala_court_pendency.csv`, `kerala_political_violence.csv`,
`india_prison_population.csv`; NEEDS-DATA marks an explicit calibration parameter, never a fact. Assumption ids are **A-CJ-n** (unused).
Interaction rows **CJ01-CJ14**. The canon cited is the Constitution of Kerala (`wiki/acts/constitution-of-kerala-text-*.md`).*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `hazards` | `firing` (police firing with deaths, base 0.15 a year; CPK line ×2.5 off the parliamentary line; ×2 in a strike month; P3 restraint 0.6), `land_clash`, `jenmi_riot`, `communal_minor`, `communal_deadly`; one uniform per hazard from the World's generator | a firing is a coin with no crowd, no police and no consequence; nothing records crime |
| `kits/first_plan.police_weights` | the Liberation Day response (dispersal, lathi charge, firing) by restraint and the movement's radicalism (A-LD5, A-RG15); used once, in `politics/highrange.py` | the only force model; not general |
| `politics` movements | `unrest` = Σ active movements' national support × radicalism; `repression` cuts support (0.5 × repression a year), raises radicalism (`mov_rrep`) and costs approval (−0.3 × repression × support); repression and concession come **only** from steering shocks (`repress`, `concede`) | **pilot fault 6**: approval falls to about 4% and unrest rises with no response by police, courts or government; nothing publishes the movements for other engines |
| `community` | campaigns (protest 2,000 attendees, hartal 1 day, riot 40 arrests and 1 casualty) on the bus | nobody polices them |
| `labour` | strikes on the bus with size, days and militancy; `labour.offsets` carries clashes | no police at strikes |
| `payroll` | `police` cadre (posts0 18,000, C, "about one per 900 people", Rs 52 basic, grows with population); the 1959 split of "general administration and police" (police 0.10, justice and jails 0.055 of the head; administration posts 0.10 to justice) | police numbers drive nothing; judges and jail staff are hidden in `administration` |
| `land` (K1) | tribunal capacity from revenue posts, pending cases, the tribunal cost head | read here, not duplicated |
| `abkari` (D32) | illicit volume by division, hooch draws on its own generator, an enforcement lever | excise crime is not counted |
| `firms_agent` | hurdle = base + Σ risk premiums (credit, policy, riot from `community.tension`) | no crime or contract-enforcement risk |
| catalogue | `defence.police_counter_intelligence_branch` (canon 1956); nothing on police, courts or prisons | |

**Canon in force at 1 January 1959.** The courts are the Supreme Court of Kerala (a Chief Justice and not more than six judges; final
appeal, Art. 145), the High Court (Art. 149) and subordinate courts (Art. 155); judicial review (Art. 146); habeas corpus (Art. 110); no
detention without trial except under a law made during a proclamation of emergency (Art. 111, 191), and the right to life except under a
court's sentence and the review of detention are never suspended (Art. 192); the police are a civil force that enforces the law without
regard to party, caste or community (Art. 182(3)); a police counter-intelligence branch (1956). The approved years record no police
firing and no crime statistics [the builder checks `state/world-state.md` and the 1952-58 runs' `hazards.outcomes` for `firing` before
the opening; any found is history the opening respects].

## 2. Scope
In: recorded and unrecorded crime by taluk and type; police strength, stations, investigation and clearance; police force at strikes,
campaigns and movements' actions, firings and custodial deaths; inter-party political killings; criminal and civil courts, pendency and
delay; prisons; excise offences as counted crime; the consequences in politics (approval, grievance, movement repression), in firms'
hurdle and in the government's decision channels; the crime and justice tables for the wiki.

Out: communal tension itself (K4, D37); the excise regime (abkari); land tribunals' own model (K1); the military and internal security
forces beyond the armed police (the defence engines); law-making (P2).

## 3. The engine (`justice`)
Key `justice`, module `kerala_sim/world/engines/justice.py`, model `kerala_sim/justice/` (`crime.py`, `police.py`, `force.py`,
`political_violence.py`, `courts.py`, `prisons.py`), pure functions. Phase `social`, `after = ("households", "labour", "community",
"society_v2", "abkari", "land", "payroll")`; reads politics lagged (`~politics.approval`, `~politics.movements`). Monthly. Off 1947-1958,
shadow from 1959-01. **All draws** (crime counts, police responses, movement actions, killings) use the engine's own generator seeded by
the month and a salt (the abkari pattern), never the World's, so turning J1 on cannot move any other engine's draws.

### 3.1 State
| Stock | Shape | Meaning |
|---|---|---|
| true offences λ | taluk (76, demography's slots) × type (7) | expected offences a month |
| recorded C | taluk × type | registered cases (Poisson draws on λ × reporting) |
| police | division × {civil, armed}; stations by taluk | from payroll's filled `police` posts; stations ∝ population and area (A-CJ-6) |
| investigation queue | division | cases under investigation; cleared share → charge-sheets |
| court pending | division × {criminal, civil} × level (subordinate, High Court); Supreme Court | cases pending; delay = pending / disposals |
| prisoners | division × {convicts, undertrials} | against capacity |
| violence memory H | division | the Hawkes intensity of political killings (decays, τ lever) |
| abuse record | division × community × class | decaying sum of firing and custodial deaths, the grievance source |

Types (A-CJ-1): murder; hurt and other violent; property (theft, burglary); robbery and dacoity; riots; crimes against women; cheating
and other IPC. Excise and other local-and-special-law cases are a separate count from abkari's illicit volume (not in the IPC rate, as
NCRB counts them).

### 3.2 Each month
1. **True crime (A-CJ-2).** `λ_{t,k} = base_k × pop_t × exp(Σ_x β_{k,x} (x_t − x_{t,0})) × D_d^{−ε_k}`, x over: young men's share (15-29,
   demography), urban share (settlement classes), poverty and the Gini (households, by division and community, weighted to the taluk by its
   community mix), unemployment (`~econ.year`, labour), alcohol (abkari's licensed plus illicit litres per adult by division), land disputes
   (land's pending cases and evictions per household), communal tension (K4's T; riots and violent only), literacy (education). D is
   deterrence: clearance share × conviction share × (1 / (1 + delay years))^δ. All β and ε are **C with ranges, NEEDS-DATA** (a researcher
   brief, R-J1-E: published elasticities of property crime to unemployment and of violent crime to inequality and police numbers); the
   opening level is solved (section 5), so only changes carry the β.
2. **Reporting and registration (A-CJ-3).** `C ~ Poisson(λ × r_k)`, r_k = r0_k × access (stations per lakh and per 100 sq km against
   the opening)^a × literacy^b × trust^c × registration (a lever, the police practice of registering every complaint). Trust falls with
   the abuse record and with recent firings. Recorded crime is what the wiki, politics and the backtests see; the true rate is published
   beside it (the NCRB caveat that registration practice raises Kerala's recorded rate, P4 J1.1, is this term).
3. **Police (A-CJ-4).** Civil strength = payroll's filled police posts × (1 − armed share), armed share a lever (0.18 at the opening:
   Kerala 2005, 7,878 armed of 43,094 [P], applied as C). Investigation capacity = civil police × `cases_per_officer_year` (C, opening
   solved); clearance = min(1, capacity / inflow)^θ × skill (a lever: training, a crime branch); unclear cases age and lapse.
4. **Public order and force (A-CJ-5).** For each bus event of the month (`strike`, `protest`, `hartal`, `riot`, hazards' `land_clash`,
   `jenmi_riot`, `communal_*` outcomes) and each **movement action** (J1 draws actions for each active movement at rate `a_act` × its
   national support × radicalism, by the division of its support, from `politics.movements`), the police response is drawn among
   dispersal, lathi charge, firing with weights generalised from `police_weights`: firing ∝ base × restraint (P3, the same 0.6) ×
   (0.5 + radicalism/ref) × crowd size^s × (armed share / opening)^g × orders (a lever, `force.orders`, the government's standing
   instruction, 1.0 at the opening). Firing deaths ~ a capped negative binomial on crowd size (C; Liberation Day drew 2-9 uniform, A-LD3). Custodial deaths = the lock-up and prison
   population × `custodial_rate` (a lever; oversight and inquiry acts lower it). Each response sets the movement's `repression` (dispersal
   0.0, lathi 0.3, firing 0.6: the Liberation Day values in `params/first_plan_builds.yaml`, A-LD2; base weights 0.55 / 0.30 / 0.15, A-LD5) and the abuse record of the cells it hit.
5. **Political violence (A-CJ-7).** Inter-party killings by division as a Hawkes process: `μ_d = μ0 × cadre_d × rivalry_d`, cadre = the
   two strongest parties' organisational strength in the division (politics' party organisation), rivalry = the product of their vote
   shares; each killing raises H_d by α (the revenge cycle), H decays with τ months. Deaths are events naming the parties (from the drawn
   sides) and the division only; named victims are proposals (the user's).
6. **Courts (A-CJ-8).** Criminal filings = charge-sheets; civil filings = population × income per head^e × (1 + land appeals share ×
   land's tribunal decisions) (C). Disposals = judges × `disposals_per_judge_year` (C) by level; appeals = a share of disposals moving up;
   the Supreme Court's bench is capped at 7 by Art. 145. Delay = pending / annual disposals. Conviction share falls with delay
   (witnesses lost, C). Judges come from payroll (3.3).
7. **Prisons (A-CJ-9).** Undertrials = charge-sheeted in custody × remand share × delay; convicts = convictions × mean sentence by type;
   capacity from the opening and `build` acts (jails, a catalogue programme); occupancy over 1 raises the custodial rate. Under a
   proclamation of emergency (a politics fact), preventive detainees (Art. 191) enter as a third group, set by the government's act;
   none can be held otherwise (Art. 111).
8. **Publish.** `justice.month` (recorded and true by type and division, rates per lakh, police, clearance, force events, deaths,
   killings, pending, delay, prisoners), `justice.order` (the inputs politics and firms read), `justice.year` (December, the wiki tables:
   IPC by head and division, rates, police strength and stations, firings and custodial deaths, political killings by party, court pendency,
   prisons).

### 3.3 What it feeds (each behind `justice.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `politics_publish` | politics (write only) | politics writes `politics.movements` (id, support by division and community, radicalism, repression, active) each month; a new write that changes no number, live with J0 (CJ01) |
| `repression` | politics movements | `justice.order.repression[movement]` → `m.repression = max(m.repression, value)` (the existing `repress` mechanism, now from police action, not only shocks) (CJ02) |
| `abuse_grievance` | politics (`_hh_pre`) | `inp["abuse_hurt"]` (D, C, K) from the abuse record adds to the hurt of the cells hit, raising the support of their movements (CJ03) |
| `order_approval` | politics approval | `inp["order_term"] = −k_crime × (violent recorded rate / its 12-month-ago value − 1) − k_fire × firing and custodial deaths (12 months, per million)`, zero at the opening by construction (CJ04) |
| `firing` | hazards | fact `j1_firing`: a new multiplier row `{name: "J1 force model", rule: 0.0, only_if: j1_firing}` on `firing`; the uniform is still drawn, so the stream is unchanged; firings come from step 4 (CJ05) |
| `communal_record` | hazards → J1 | communal hazard outcomes become riot cases and deaths in J1's counts (always on in shadow; no feedback) (CJ06) |
| `firms_order` | firms_agent | a new risk `order` = violent recorded rate and court delay against the opening (0 at the opening), with hurdle weight `hurdle.order` (0.0 until the link is live) (CJ07) |
| `payroll_cadres` | payroll | new cadres `judiciary` (judges and court staff) and `prisons`, carved from `administration` at 1959-01 so the wage bill is unchanged (posts0 split by the 0.055 justice-and-jails share, C); `police` driver becomes `per_unit of population, ratio: police_per_1000` (CJ08) |
| `channels` | government `when` | `crime_rate`, `violent_crime_rate`, `police_per_1000`, `clearance`, `court_delay_years`, `firing_deaths_12m`, `custodial_deaths_12m`, `political_killings_12m`, `prison_occupancy` (CJ09) |
| `proposals` | the year's proposal | kinds `inquiry_demanded` (after a firing with deaths or a custodial death), `movement_response` (a movement whose actions met force twice in 6 months or whose unrest share passes a threshold: concede, negotiate, repress, the user picks), `emergency_considered` (killings and unrest over thresholds), `org_killing_named` (CJ10) |
| `k4` | society_v2 | J1's communal riot cases into K4's memory R (SV12, CJ11) |
| `land` | land | none written; J1 reads tribunal decisions (CJ12) |
| `abkari` | — | J1 reads illicit volume and hooch deaths into excise counts (CJ13) |
| `labour` | labour | a firing at a strike raises the unit's militancy by `strike_fire_militancy` (C) (CJ14) |

## 4. Decisions, laws and levers
`params/justice.yaml` (every leaf a lever `justice.<path>`, `tools/gen_levers.py justice`, `levers.overlay` each month, a
`policy/readers.yaml` line `overlay.justice`); tables `params/justice/opening_1959.csv` (taluk stations, the type mix),
`params/justice/types.yaml`. Layout:

```
shadow_from: "1959-01"
links: {politics_publish, repression, abuse_grievance, order_approval, firing, communal_record, firms_order, payroll_cadres, channels,
        proposals, k4, labour: {live_from: 9999}}
crime: {base: solve_opening, beta: {<type>: {young_men, urban, poverty, gini, unemployment, alcohol, land, tension, literacy}},
        eps: {<type>: ...}, delta: 0.5}
reporting: {r0: {<type>}, a_access: 0.3, b_literacy: 0.5, c_trust: 0.5, registration: 1.0}
police: {police_per_1000: solve_opening, armed_share: 0.18, cases_per_officer_year: solve_opening, theta: 0.7, skill: 1.0,
         stations_per_lakh: solve_opening}
force: {orders: 1.0, restraint_from_hazards: 1, size_exp: 0.3, armed_exp: 0.5, a_act: NEEDS-DATA-C, deaths: {mean, cap},
        repression: {dispersal: 0.0, lathi_charge: 0.3, firing: 0.6}, base_weights: {dispersal: 0.55, lathi_charge: 0.30, firing: 0.15}, custodial_rate: NEEDS-DATA-C}
political_violence: {mu0: NEEDS-DATA-C, alpha: 0.4, tau_months: 6}
courts: {judges: {subordinate, high_court, supreme_court: 7}, disposals_per_judge_year: {<level>}, appeal_share, civil_income_exp: 0.5,
         land_appeal_share, delay_conviction: 0.1}
prisons: {capacity: solve_opening, remand_share, sentence_months: {<type>}, overcrowd_custodial: 1.0}
politics: {k_crime: 0.0, k_fire: 0.0, k_abuse: 0.0}
firms: {hurdle_order: 0.0}
movement_response: {force_events: 2, window_months: 6, unrest_share: 0.25}
```
Acts (catalogue options to add, not canon): a Police Act (`set_param` police_per_1000, registration, skill, armed_share; Kerala's real
Police Act 1960 as a template [W]); a police commission or inquiry (custodial_rate, orders); a judicial service act (judges, disposals);
women's police stations (reporting r0 for crimes against women; the real first in India at Kozhikode in 1973 [W] as a template); a
prisons act and jail building programme (`build`); a public order act (orders); an emergency proclamation (politics' fact; detention
allowed). Steering can `set_param` any of them.

**Ledger.** No new kinds: police, judges and jail staff are payroll's wages (CJ08 changes only which cadre a post is in); jail and
court buildings are `build` effects on existing capital heads; compensation to victims of a firing, if a session decides it, is a
`gov_purchase:` transfer the act names. `ledger_legs.yaml` is unchanged.

## 5. Opening (1 January 1959)
- **Recorded IPC rate (A-CJ-10).** India 142.9 per lakh in 1961 [S] P4 J1.1 × a Kerala-to-India ratio of **1.16** (Kerala about 230.5
  in 1990 [W] against India's 1991 total over its population, about 198; applied backwards as C, NEEDS-DATA: Kerala's 1953-1990 totals).
  The ratio rose later (2009: 341.5 against 181.4 [P]); the model has to produce that rise from registration, access and its drivers,
  not from the opening.
- **Type mix (A-CJ-11).** The all-India 1991 mix [P] (murder 2.3%, theft 21.6%, burglary 7.9%, riots 6.3%, robbery 1.6%, dacoity 0.6%)
  as C for 1959, since Kerala's 2005 mix (other IPC 83.5%) reflects later registration; NEEDS-DATA for Kerala's 1950s heads.
- **Police.** Payroll's filled police posts at 1959-01 (posts0 18,000 is itself C, NEEDS-DATA, `research/real-payroll-1950-1966.md`);
  `police_per_1000` solved from them. `cases_per_officer_year` solved so clearance at the opening is the base (C 0.7).
- **Courts and prisons.** Pending and capacity solved so delay is `delay0` (C 1.5 years) and occupancy 1.0; judges from the carved
  cadre. All NEEDS-DATA.
- **Continuity.** The `order_term` is zero at 1959-01; repression and abuse records start at zero (or from any approved firing found).
  With every link off, approved years and 1959 reproduce exactly; with every link on, nothing changes in January 1959 except the draws of
  J1's own generator.

## 6. Calibration and backtest
- **Recorded rate (real mode, non-canon):** Kerala 230.5 per lakh about 1990 [W], about 321 in 2005 (104,350 cases [P] over a population
  of about 32.5 million, approximate), 341.5 in 2009 [P], 455.8 in 2012 [W]; heads in 2005 (murder 388, riots 6,535, theft 5,454,
  burglary 4,110 [P]). Reported, error stated; registration is the only fitted parameter (to 2005, checked on 1990 and 2009).
- **Police:** 1.3 per 1,000 in 2005 [P]; armed share 0.18. **Contradiction to flag:** P4 gives 3.9 IPC cases per civil policeman in
  2005, but 104,350 / 35,216 = 2.96; the builder uses the computed figure and notes it (the 3.9 may include local-and-special-law cases).
- **Political killings:** Kannur about 216 deaths 1969-2016 (police data via RTI, press [W]); statewide 172 in 2000-2017, Kannur 36% of
  the state's in 15 years from 2000 [W]; another tally 200 for 1972-2017 (source conflict, P4). μ0 and α fitted to the Kannur count, the
  state count the check; the clustering (share of killings within six months of another in the same division) reported.
- **Courts:** Kerala High Court pending 157,430 (31 January 2016) [P]; India 20.39 judges per million (2019, sanctioned) [P]; India's
  High Courts 607,918 pending at end 1977 [P]. Kerala 1950-2000: NEEDS-DATA (Lok Sabha 6 December 1991 answer, Law Commission 120th
  report). Shape check only.
- **Prisons:** India 196,221 (1993) to 272,079 (2000) [W], about 22 per lakh as a cross-country check; Kerala NEEDS-DATA.
- **Firings and custodial deaths:** no series (NEEDS-DATA). The Rajan case (arrested about 1 March 1976 in the Emergency, died in custody;
  Karunakaran resigned 25 April 1977 [W/P]) is the real-mode shape check: an emergency plus detention raises custodial deaths, and an
  inquiry or habeas ruling follows. Never fitted to dates.
- **Pilot rerun (fault 6):** 1959-1978 with J1 and K4 on and off; report approval, unrest, movements' support and radicalism, firings,
  killings and the proposals raised. J1 is judged on whether responses happen and are visible, **not** on any approval path.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| J0 | `params/justice.yaml`, tables, levers, readers line, engines.yaml and world_modes rows; politics writes `politics.movements`; the opening solves; crime and reporting; `justice.month`, `justice.year`; rows CJ01-CJ14 | 1958 replay exact (World rng draw count unchanged); opening recorded rate equals the C target; true ≥ recorded |
| J1a | police, investigation, clearance, deterrence; payroll cadres carved (`payroll_cadres`) | carving leaves the 1959 wage bill equal to 1e-6; doubling police raises clearance and lowers λ by ε |
| J1b | the force model on bus events and movement actions; custodial deaths; links `repression`, `abuse_grievance`, `firing`; hazards' fact row | hazards' draw count unchanged with `firing` live; a firing raises the movement's repression and the hit cells' hurt next month |
| J2 | political violence; `proposals`; `channels` | no draws on the World generator; a killing raises H and the next month's rate |
| J3 | courts and prisons; deterrence by delay; `firms_order`; `order_approval` (k = 0 reproduces today) | pending stays finite at constant judges with disposals ≥ filings; occupancy rises when judges are cut |
| J4 | real-mode backtests (rates, police, killings); the 1959-78 pilot rerun with K4; report with proposed live dates and the k values the user might set | |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| CJ-U1 | Engine | (a) a new `justice` engine; hazards keeps its draws, `firing` silenced by fact; (b) extend hazards | **(a)** |
| CJ-U2 | Recorded and true crime | (a) both, recorded drawn from true by reporting and registration; (b) recorded only | **(a)**: Kerala's high recorded rate is partly registration (NCRB caveat), and that is a policy lever |
| CJ-U3 | Police force and movements | (a) J1's responses set movement repression (the existing mechanism), behind `repression`; (b) repression stays steering-only | **(a)**: the pilot's missing response; repression cuts support and raises radicalism and costs approval, so it is not a fix |
| CJ-U4 | Crime and force in approval | (a) an `order_term` built with k = 0, the user sets k when live; (b) a law-and-order issue in politics | **(a)**: a new issue changes politics' arrays and replays; the term can only lower approval, so it never silently helps the government |
| CJ-U5 | Firings | (a) from J1's force model when `firing` is live (hazards' firing silenced); (b) keep the hazard | **(a)** |
| CJ-U6 | Responses to unrest | (a) proposals (`movement_response`, `inquiry_demanded`, `emergency_considered`) that the user decides, plus government channels for catalogue rules; (b) automatic concession or repression by the government | **(a)**: concessions, inquiries and emergencies are canon |
| CJ-U7 | Judges and jail staff | (a) carve `judiciary` and `prisons` cadres from `administration` at 1959-01, wage bill unchanged; (b) leave them hidden | **(a)** |
| CJ-U8 | Political killings | (a) a Hawkes process by division, parties named, victims proposals only; (b) no model | **(a)** |
| CJ-U9 | Elasticities | (a) C ranges now, a researcher brief R-J1-E for published values before live dates; (b) wait for research | **(a)** |
| CJ-U10 | Live dates | proposed after J4 | **yes** |

## 9. As built
First cut, 2026-11-19 (builder Claude, every recommended decision taken). Engine `world/engines/justice.py` (phase social; off to 1958,
shadow from 1959-01), parameters `params/justice.yaml` (levers `justice.*`), tests `tests/test_justice.py`. By division (the taluk grid is
not built). Every draw is on the engine's own hashed generator (tested: the World's generator is untouched). Built: true crime by type with
the opening solved to 165.8 recorded per lakh (drivers open at their first published value, so only changes carry beta); reporting with
access, literacy, trust and registration; police from payroll's filled posts (posts0 18,000 until payroll first publishes), clearance and
deterrence; force on the bus's strikes, hartals, protests and riots (the engine `handles` them; dispersal, lathi charge, firing; capped
negative-binomial deaths); custodial deaths and the abuse record; inter-party killings as a Hawkes process by division (branching ratio
0.4); courts (disposals solved = filings at the opening, delay 1.5 years) and prisons (occupancy 1.0 at the opening). Smoke 1959-1963: the
recorded rate holds 152-167, clearance about 0.70, delay rises 1.5 to 1.8 years because judges are fixed while population grows (the lever
`justice.courts.judges` is the answer a session would use). **Not built yet:** the taluk grid, `politics.movements` and movement actions,
links `repression`, `abuse_grievance`, `order_approval`, `firing`, `firms_order`, `payroll_cadres` (judges and jail staff are still inside
administration), `proposals`, `k4`, `labour`; preventive detention; the J4 real-mode backtests. Assumptions A-CJ-* in `sim/ENGINES.md`.
