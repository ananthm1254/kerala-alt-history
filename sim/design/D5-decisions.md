# D5. The decision layer

**Why this is the core of "just steering".** Today the World has no decision-makers, so Claude writes, every year:
- the policy-ledger rows;
- the K7 weights;
- the hazard facts;
- the bill agenda;
- the size of each effect.

This layer replaces all of that with agents choosing from data. The user approves forks (decision Q1, 2026-10-24).
Claude writes catalogue entries only when a genuinely new kind of policy appears.

## 1. The policy catalogue (`sim/policy/catalogue/<domain>.yaml`)
### 1.1 What an entry looks like
```yaml
- id: land.ceiling_redistribution
  title: "Land Reforms (Ceiling) Bill"
  domain: land                      # land | labour | tax | spending | education | health | industry | money | trade |
                                    # foreign | defence | language | community | constitution | media | science | ...
  kind: act                         # act | money_measure | executive | institution | treaty_initiative | programme
  origin: transplant                # transplant (real Kerala) | mirror (real India) | analogue (other states) | user | canon
  real: {kerala: "1963 Agrarian Relations Act; 1969 amendment", india: null, analogues: ["Bengal 1955", "Sri Lanka 1972"]}
  available:
    from: 1952-01
    requires: [land.tenure_fixity]          # in force
    excludes: [land.ceiling_none_pledge]    # cannot coexist
    when: "land.tenant_share > 0.25"        # optional condition on channels or params
  instrument:                               # rules-as-code: params it sets when in force (§2)
    - {param: land.ceiling.family_ha, value: 6.07}
    - {param: land.surplus.vesting, value: true}
    - {param: land.evasion.rate, value: 0.55, source: "Kerala 1970s surplus declared vs estimated (research needed)"}
  cost: {setup_lakh: 25, annual_lakh: 40, staff: 600, lead_months: {draft: 6, implement: 36}}
  shift: {econ: 0.30, social: 0.10}         # policy move on the politics AXES (= legislature Bill.shift)
  controversy: 0.8                          # 0-1, sets select-committee and walkout odds
  stances:                                  # -1..1; who gains and who loses
    class: {owner: -0.8, tenant: 0.7, labourer: 0.5}
    community: {savarna: -0.3, christian: -0.3}
    orgs: {"org:nss": -0.6, "org:church-syro-malabar": -0.5, "org:sndp": 0.3, "org:karshaka-sangham": 0.9}
  politics: land_ceiling_redistribution     # key in params/politics_policies.yaml (grievance and approval effects)
  matrix: [G01, G02]                        # interaction-matrix rows it uses
  importance: major
  evidence: ["research/... (sizes)"]
```

### 1.2 Where entries come from
| Source | How it arrives | Who writes it |
|---|---|---|
| **Seed set** | the approved 1947–51 decisions (as history, `canon`), plus a sweep of real Kerala and Indian legislation and programmes to 1975 | agy research task (C-0), Claude reviews |
| **Mirror** items | when India adopts a policy in the real calendar (bank nationalisation 1969, the Green Revolution, five-year plans), the matching entry's `available.from` opens | the calendar series `india_policies.csv`; Claude checks |
| **Transplants** | real Kerala events with internal causes (the Education Bill 1957, the 1969 land amendment) | a catalogue entry with `origin: transplant` |
| **User proposals** | the roadmap or a year's proposal | a steering directive (D6) creates or biases an entry |
| **Engine-made** | parametric families: a tax rate change, a spending head's growth, a wage floor | generated from `families` in the catalogue (`tax.sales.rate ± step`), so the budget does not need hand entries |

## 2. Rules as code: the param tree (`sim/policy/params/*.yaml`)
Every rule that a policy can change is a dated value. This is the OpenFisca idea: legislation as parameters
evaluated by the engines.

```yaml
tax.sales.rate:                    {unit: share, values: [{from: 1939-08, v: 0.02, by: "canon:A-AI5"}]}
labour.min_wage.coir:              {unit: "Rs/day, 1948 prices", values: [{from: 1948-08, v: 1.25, by: "canon:P4-1948"}]}
land.ceiling.family_ha:            {unit: ha, values: []}          # empty: no ceiling
hazard.mult.cpk_line:              {unit: mult, values: [{from: 1949-04, v: 0.9, by: "k7:cpk_switch"}]}
```

- **Reads.** Engines read `world.param("tax.sales.rate", tick)`. Every change records `by`: an act, a decision, a
  K7 outcome or a directive.
- **Migration.** The dated `facts` in `params/hazards.yaml` and the constants in `params/world_adapters.yaml` move
  here (task A-2, with parity tests).
- **The `params` engine** owns the tree. Writes happen only through `act_passed`, `policy_adopted` or `directive`
  events. The audit trail is the tree itself.

## 3. Lifecycle of a policy
```
available → considered (agenda pool) → chosen (by the government agent) → drafted (lead time)
  → bill_introduced (acts) or policy_adopted (executive, money measure) → legislature stages
  → act_passed → in force (params set, costs posted) → implemented (lead time; effects ramp)
  → amended / repealed / struck down (court_ruling) / lapsed
```
Every transition is an event (D3 §4) with the policy id, so the narrative and the wiki can follow a law from idea to
repeal.

## 4. The government agent
### 4.1 When it decides
- **Every month in `decide`**: an executive pass (crises, executive measures, foreign initiatives).
- **At the sessions' agenda months** (the calendar's legislature items): a legislative pass.
- **At the budget month** (July): the budget pass (§5).

### 4.2 The choice
For each available policy p, the cabinet's score is:

```
U(p) =  w_ideo  · Σ_parties∈coalition seat_share_j · [ d(x_j, s0) − d(x_j, s0 + shift_p) ]     ideology gain
      + w_vote  · ΔV_p                                                                           expected votes
      + w_press · Σ_m strength_m · match(p, demand_m)                                            movements, unions, orgs
      + w_crisis· urgency_p                                                                      crisis channels
      + w_for   · Σ_k relations_weight_k · stance_k(p)                                           foreign pressure
      − w_cost  · cost_p / fiscal_room                                                           fiscal room
      − w_veto  · Σ_partners max(0, −stance_partner(p) − 0.5)                                    coalition vetoes
      − w_ally  · Σ_allied orgs max(0, −stance_org(p))                                           allied community orgs
      + w_lead  · minister_trait(p.domain)                                                       the portfolio minister (K8)
      + bias_p                                                                                   steering directives (D6)
```

The terms:
- **d**: the politics engine's distance on the six AXES; `s0` is the status quo.
- **ΔV_p**: from the politics engine's vote model, the expected change in the coalition's vote share if p is in
  force. It is computed by evaluating sentiment with p's `politics` effects, cell by cell (a cheap linearisation,
  refreshed monthly).
- **urgency**: from named channels, for example:
  - food stock under 1.5 months' need → food-procurement entries;
  - reserve cover under 3 months → austerity and export entries;
  - unrest above 0.3 → concession entries matching the movements' issues.
- **The weights w** are params by party family (Congress-type, Communist, League, socialist, regional), plus a
  leader adjustment, with priors from §10's calibration. A-GV1–GV10 to register.

**How a policy is chosen from the scores.** Choice is a softmax with temperature τ (A-GV11) over the top 20 policies,
without replacement, up to the **capacity** of the slot:
- an executive pass makes at most 2 adoptions a month;
- a legislative pass sends at most k major bills a session (k = 3, Kerala 1957–70s mean, legislature RESEARCH.md)
  plus the routine bills the legislature engine already makes.

Each choice is logged as a draw with the top five alternatives and their probabilities. That is what makes forks
visible (§9).

### 4.3 From choice to the legislature
A chosen act becomes a `Bill` (legislature `bills.py`):

| Bill field | Comes from |
|---|---|
| `shift`, `controversy` | the catalogue entry |
| `urgency` | the crisis channels |
| `priority` | the score's rank |
| `sponsor`, `portfolio` | the minister from K8 |
| `earliest` | today + the draft lead time |

It enters through a `bill_introduced` event. The legislature engine runs it as now. On `act_passed`, the `params`
engine applies the instrument and `politics` applies the policy's effects.

## 5. The budget (July, the Chingam fiscal year)
The agent writes the budget. Today Claude writes the ledger rows.

**Step 1: baseline.** E1's spending rule (heads grow with nominal GDP^ε) and revenue forecast, with the policies in
force and their running costs.

**Step 2: envelope.** Allowed deficit = the fiscal rule param (`fiscal.rule.deficit_gdp`, default 1.5% of GDP;
crisis waiver if urgency is high) minus the projected deficit. Positive room is the discretionary envelope. Negative
room forces cuts or taxes.

**Step 3: allocation.** The envelope is split across heads by marginal utility:
- **Heads**: education, health, works, agriculture, industry, police, defence, administration, transfers,
  development.
- **Gain**: diminishing in the head's level relative to its need channel (enrolment gap, bed gap, road density),
  times the party family's priority weights.
- **Algorithm**: greedy in Rs 10 lakh steps.

**Step 4: tax measures.** If room is negative after cuts capped at 5% a head, tax entries from the catalogue
families are scored by U (they carry stances: who pays) and chosen until the room closes.

**Step 5: output.** A budget document (heads, receipts, deficit), monthly release profiles posted by `fiscal`, and
the money bills for the legislature. Each line has `by: budget:<year>` in the param tree.

**Canon years.** For approved years the budget is imported (D7). The agent's budget starts with the 1952 (ME 1128)
budget.

## 6. Other agents
### 6.1 Parties
`politics/parties.py` already moves positions (Laver rules), splits and founds parties. New:
- **Platforms.** At each election, every party picks up to 6 catalogue policies as its manifesto, by the same U with
  its own weights (no fiscal term for the opposition).
- **Effects of platforms.** They shift the party's perceived position and give the vote model issue terms.
- **In office.** A winning party's manifesto items get a `bias` of +1.0 in its government's U (promise keeping,
  A-GV12).

### 6.2 Unions and employers: wage bargaining (`labour` engine)
- **Bargaining units**: industry × division (coir, cashew, plantations, factories, transport, public sector,
  agricultural labour later).
- **When rounds happen**: when a contract runs out (24 months, A-LA1), or when real wages have fallen by more than
  8% since the last settlement.
- **Union demand** `w_d = w_0 × (P/P_0) × (1 + 0.5 × productivity growth) × (1 + militancy)`:
  - militancy comes from the CPK line param, union density and grievance;
  - employer offer `w_o` = the wage that keeps the sector's profit rate at its 5-year mean (from `econ_m`).
- **Strikes.** When the gap is large, a strike happens with probability `1 − exp(−k × gap / w_0)`. Duration comes
  from a war of attrition with exit hazards from the union's strike fund and the employer's losses. Settlement is a
  split weighted by bargaining power (union density, unemployment, government stance).
- **The government can step in**:
  - conciliation, adjudication or a minimum-wage notification (catalogue executive items);
  - the police (the firing hazard rises with strike length).
- **Calibration**: the K1 strike rate (A-HZ1) becomes the target the model must reproduce in 1949–51 (D7), and the
  Kerala strike statistics after 1957 are the backtest.

### 6.3 Community organisations (`community` engine)
- **Entities**: NSS, SNDP Yogam, the Syro-Malabar, Latin and Orthodox church hierarchies, the Muslim League and
  Samastha, Pulaya and other Dalit bodies, the Kerala Brahmana Sabha.
- **Each has**: membership share of its community by taluk, cohesion, a demand list (issues and catalogue ids with
  stances), an alignment with parties, and a mobilisation stock.
- **Mobilisation.** When a policy in force or on the agenda hurts an organisation's demand beyond a threshold, it
  may launch a campaign. The hazard is `h = h0 × strength × hurt × (1 + allied party in opposition)`. Campaigns are
  protest, hartal and riot events (Vimochana Samaram is the transplant template).
- **Endorsements** feed the vote model's tie term for that community.

### 6.4 Firms (`firms` engine, K3)
- **Large firms decide investment yearly**: expected return (prices, unit costs, credit rate, strike risk,
  power reliability, policy risk) against a hurdle. Invest, expand or exit.
- **Entry** is a Poisson rate by sector, driven by expected returns and credit. Joint ventures with foreign firms
  come through K7 when policy allows.
- **State enterprises** follow the government's industry policy and the Development Fund's plans.

### 6.5 Households (cell-level rates, no individual agents)
| Choice | Model | Drivers |
|---|---|---|
| Fertility | ASFR by age = f(women's schooling, child mortality, income, urban) | SRS, NFHS, Sri Lanka elasticities |
| Schooling | enrolment transition by level | income, school capacity within reach, returns (the educated queue), caste openness params |
| Migration | departures by destination | wage gap, access (visas, relations), network stock, cost, education |
| Consumption and saving | smoothing (A-EM1); portfolio split deposits / gold / chits / land | remittances, rates, bank confidence |
| Internal migration | taluk to town | urban wage premium, distance (gravity) |

### 6.6 Foreign states (`foreign` engine)
- **Relations** `r_k ∈ [−1, 1]` per state, moved monthly:
  `r_k' = r_k + 0.05 × (r*_k − r_k) + Σ events impact_k(event)`.
  - The target `r*_k` comes from structural terms: alignment of Kerala's `bloc` position with k's, trade share,
    the diaspora in k, open disputes, membership in common bodies.
  - Event impacts (a treaty +0.1, a UN vote against k −0.05, an incident −0.1 …) are params in `impacts/foreign.yaml`.
- **Leverage** `L_k` = Kerala's dependence on k (trade, aid, rice, remittances), minus k's dependence on Kerala
  (monazite, ports, votes).
- **Questions to negotiate** (K7 menus) come from four places:
  1. storylines (Mahé, the Canara border);
  2. the real calendar (conferences, real offers);
  3. Kerala's own `treaty_initiative` policies chosen by the government agent;
  4. foreign states' initiatives, a hazard per state from their interests.
- **Option weights are computed, not written.** For option o of a menu,

  `logit(o) = β0_o + β_r · r_k + β_L · L_k + β_c · concession_o + β_3 · third-party pressure_o`

  - `β0_o` comes from the base rates of real analogues: the "analogues" list in each menu template.
  - The βs are shared params (A-NG10–14).
  - Menu templates are written once per kind of question, not per year.

### 6.7 The Crown and the courts
- **The Crown** follows the reserve-power rules from the approved Constitution (1951) in the param tree. A
  `crown_crisis` hazard covers a hung House, a refused dissolution or the sovereign's illness. Outcomes are always
  critical forks.
- **Courts.** When an act with property or rights content passes, a challenge hazard runs, and its outcome draws on
  the constitution's chapters and the bench's composition (K8 judges). A struck-down law repeals params, with an
  event.

## 7. What Claude and the user still do
- **The user** approves the forks (§9), gives directives and proposals (D6), and approves batches.
- **Claude**:
  - writes catalogue entries only for new kinds of policy (the parametric families cover budgets and rates);
  - writes menu templates only for new kinds of question;
  - checks that agents behave plausibly (§10), explains forks and writes prose.

## 8. Approved canon in the decision layer
- The 1947–51 decisions become catalogue entries with `origin: canon` and their dates. They are in force from their
  approved months, so the agent sees them as the status quo.
- The approved long-range directions (`canon/long-range-outline.md` arcs A–H) are **not forced**. Each arc becomes
  a set of soft targets the year proposal reports on (D6 §5). Where an arc is drifting, the proposal names the
  logged inputs or directives that could steer it.

## 9. Forks
A decision becomes a fork for the user when **its importance is major or critical** and **any one** of these holds:
- the agent's top choice had probability under 0.6;
- the ensemble disagrees (the modal choice in fewer than 60% of seeds);
- the choice contradicts a long-range direction.

Critical items always stop the run:
- constitutional change;
- the Crown's reserve powers;
- a change of currency regime;
- war or the use of force;
- a ministry's fall.

Details are in `D6-steering.md` §4.

## 10. Calibration and tests of the agents
- **Real-mode backtest (G-BT1).** Give the agent real Kerala governments (party, seats, real conditions) for
  1957–2011, and a catalogue holding the real major acts plus decoys.
  - Score: share of the 30 major real acts chosen within ±3 years of their real date by the real ruling side.
  - Bar: 50%, against a 15% baseline for random timing.
- **Sovereign comparator (G-BT2).** Ceylon/Sri Lanka 1948–77 policy sequence: language, nationalisation, rice
  subsidy, land reform.
- **Budget check.** The 1950 and 1951 approved budgets are re-made by the agent from their 1949–50 state, without
  using them. Report the head-by-head difference. This is not a pass bar; it shows how far the rules are from what
  was approved.
- **Plausibility monitors** (D6 §5): policy churn per year, spending shares against Sri Lanka, Kerala and Tamil
  Nadu envelopes.

New assumption prefixes: `A-GV` (government agent), `A-PT` (party platforms), `A-LA` (bargaining), `A-CY`
(community organisations), `A-NG10+` (computed K7 weights), `A-PA` (param tree).
