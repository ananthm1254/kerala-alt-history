# Phase C batch: one builder for all the coding (T-0066, T-0068 to T-0074)

Written by Claude on 2026-10-31. The user said:
- "Do the full Phase C in one shot";
- "Try to combine coding task into one long agent instead of splitting with a final testing and intermediate limited
  testing";
- "To start any research give me the prompts to paste into Gemini".

So one Sonnet builder does every coding task of phase C in order, on one stacked branch. Claude reviews the stack at
the end and runs gate C (T-0075) itself. Research waits on the user (`research/gemini/PROMPTS-phaseC.md`), so the
builder builds the mechanisms now and leaves data that needs research as logged, weak priors marked `NEEDS-DATA:`.

## 1. How the builder works
- **One branch, stacked.** Each task starts where the last one ended. Commit after each numbered item, with the
  message starting `T-00NN:`.
- **Progress file.** Keep `collab/scratch/phaseC-progress.md` current: the task you're on, what's done, the next step.
  If your context is summarised, resume from it.
- **Tests:**
  - **During a task (limited):** the task's new tests, plus `tests/test_canon_parity_B.py` and
    `tests/test_parity_1951.py`.
  - **At the end of each task:** add `tests/test_world_steer.py` and the tests of every engine you touched.
  - **Once, after T-0074:** the full suite (`pytest -q -n auto --dist loadfile`). Fix what fails.
  - Pipe pytest through `| tail -15`.
- **Reports.** Write `collab/reports/T-00NN.md` per task:
  - what was built;
  - the assumptions registered;
  - the `NEEDS-DATA:` list;
  - the limited test result;
  - anything for the reviewer.
- **Firm rules.**
  - Never invent a real-world fact. A number with no source is a logged assumption, `weak`, in ENGINES.md.
  - Approved canon (1947-08..1951-12) must not move: P′ and parity 1951 pass after every task.
  - A blocked item gets a `BLOCKED:` line in the report, and you move to the next item.
- **Rules of D12 §2:**
  - The agents decide only from 1952-01. New engines are `off` before 1952 in `world_modes.yaml` and `native` from
    1952-01.
  - Every weight is a logged parameter. Code never names a catalogue id outside tests.
  - Every choice is a draw logged with its top five alternatives.

## 2. Order and content
Read `sim/design/D5-decisions.md` in full first. D6 §3–§4 cover the proposal and forks, D4 the matrix rows, and D10
G-10 and G-12.

### T-0066 (C-0a): the catalogue
As in `collab/tasks/T-0066-policy-catalogue.md`.

### T-0068 (C-0c): the mirror calendar and the seed transplants
- `sim/data/india_policies.csv` and its loader. A mirror entry's `available.from` opens on the real India date in the
  calendar.
  - Rows go in only from research already in the repo: `research/real-1955-1975-kerala-india.md`,
    `research/real-kerala-misc-1950-2025.md`, `research/real-1949-1955-korea-boom.md`, `research/real/*.md`.
  - Each row carries its source path.
- `sim/policy/catalogue/transplants_1952_1975.yaml` and `mirrors_1952_1975.yaml`. Fill them only with items those
  files document: for example the land reform stages, the food and ration measures, the devaluations, the industrial
  undertakings.
  - Each entry has `evidence`.
  - Shift, controversy and stances are weak assumptions (A-CT).
  - Everything else goes to the `NEEDS-DATA: R-C-CAT` list in the report.
- G-BT1 decoys: a small set of plausible non-real entries, flagged `decoy: true`. They are visible only to the
  backtest.

### T-0069 (C-1): the government agent, budget and bills
- A new `government` engine and a kit `world/kits/agent.py`.
  - The utility U(p) of D5 §4.2, with every term reading existing channels: politics AXES and the vote model, labour
    and politics unrest, the food stock, reserve cover, `ledger.gov`, relations once T-0072 exists.
  - Weights by party family in `params/government.yaml` (A-GV1..).
  - A softmax with temperature over the top 20, and the capacity per slot of D5 §4.2.
- **Passes** (D5 §4.1):
  - executive, every month;
  - legislative, in the agenda months of the legislature calendar;
  - budget, in the July budget month (D5 §5, steps 1–5, greedy in Rs 10 lakh steps). It writes the budget heads that
    the policy ledger and `fiscal` read, from the ME 1128 (1952–53) budget on.
- **Bill flow:**
  - A chosen act becomes a `Bill` through a `bill_introduced` event (D5 §4.3; matrix G01).
  - On `act_passed`, a params handler sets the instrument with `by: act:<id>` (G02), and politics applies the
    policy's effects (F02, the `politics` key).
  - Executive and money measures go straight to `policy_adopted`.
- **Ministry change** (G04): a new ministry resets the coalition and weights. Platforms follow D5 §6.1, with the
  promise bias A-GV12.
- **Gate B carries** (D12 §4):
  - B2: the budget can recapitalise the Development Fund's industry account.
  - L-1: treasury financing becomes a budget choice (treasury bills, RBK advances, loans) with ledger legs. The
    1949–51 gap stays as it is: canon is not touched.
  - F-1: relief becomes an executive measure whose urgency is the disaster damage.
- **Fork detection** (D5 §9, D6 §4):
  - Each major or critical choice gets a fork flag: top probability under 0.6, or contradicting a long-range
    direction.
  - Critical kinds always stop the run.
  - `propose.py` lists the forks in the year proposal.
  - The ensemble test (modal choice in fewer than 60% of seeds) is a function the gate calls.
- **Backtests:**
  - `sim/backtests/g_bt1.py`: the harness, run on a fixture of real acts. Only acts dated in repo research are
    allowed; the full list is `NEEDS-DATA: R-C-BT`.
  - `g_bt2.py`: the Ceylon sequence, from `research/real-ceylon-srilanka-1948-2009.md` where it is dated.
  - The 1950–51 budget check of D5 §10, which is a report, not a bar.

### T-0070 (C-2): community organisations
- A `community` engine (D5 §6.3): the listed organisations, with membership by taluk, cohesion, demands as stances on
  catalogue entries, a mobilisation stock, and campaigns as events.
- Pressure into U (G05). Endorsements into the vote model's tie term (S02). Tension into the riot hazards (S03).
- Sizes come from repo data where they exist (society engine, politics groups). Otherwise they are weak priors with
  `NEEDS-DATA: R-C-ORG`.

### T-0071 (C-3): firms
- A `firms` engine (D5 §6.4, K3):
  - large firms by sector decide investment yearly, against a hurdle built from the risk channels: strikes, power,
    the credit rate, policy risk, and riots (O02);
  - entry is Poisson;
  - state enterprises follow the agent's industry choices.
- Post the firms' spending that the ledger misses (carry L-1b, the −Rs 571 lakh MISSING-FLOW) with legs in
  `ledger_legs.yaml`.
- `NEEDS-DATA: R-C-FIRM` for the hurdle priors.

### T-0072 (C-4): foreign relations
- A `foreign` engine (D5 §6.6): relations with a structural target and event impacts (`params/impacts/foreign.yaml`),
  and leverage.
- **Computed K7 weights.** A logit over features, with βs A-NG10–14.
- **Menu templates.** One file per kind of question in `params/negotiations/templates/`. From 1952 they replace the
  yearly menu files; 1947–51 keep their files, for canon.
- Treaties set trade params (N04).
- `NEEDS-DATA: R-C-FOR` for the analogue base rates.

### T-0073 (C-5): state capacity
- A `capacity_state` engine (D10 G-10):
  - civil-service stock by department, recruitment, pay, vacancies, corruption;
  - a capacity index by domain that scales every policy's implementation lag and effect ramp. The catalogue's
    `lead_months` and the instrument ramp read it.
- `NEEDS-DATA: R-C-CAP`.

### T-0074 (C-6): identity
- An `identity` engine (D10 G-12): Kerala-national against the regional loyalties (Travancore, Cochin, Malabar,
  Canara), by division.
- It is fed by:
  - siting competition (U13: the agent's siting choices; the losers' grievance);
  - language and border disputes;
  - the politics identity axis.
- It feeds separatist and border-agitation hazards and the agent's U.
- `NEEDS-DATA: R-C-CAP` part 2.

## 3. At the end
1. Run the full suite once and fix failures.
2. Run a smoke run: native 1952-01..1956-12, seed 1952, from the approved end-1951 World. Report:
   - choices per year;
   - the budget each July;
   - bills introduced and passed;
   - forks flagged;
   - any halt.
3. Update `sim/ENGINES.md` (every new assumption), `params/engines.yaml`, `world_modes.yaml`, and the matrix status
   column in `sim/design/interaction_matrix.csv` for the rows built.
4. Reply to Claude with:
   - the branch and its last commit;
   - the full-suite line;
   - the smoke run's summary;
   - the `NEEDS-DATA` and `BLOCKED` lists;
   - the points to review.
