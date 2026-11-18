# D29: Parliament with the user in the House (P2 of D27)

Status: **designed and built 2026-11-18**. Decisions P2-U1 to U7 (section 9) were taken as recommended, on the user's instruction ("complete the P2
design and implementation"). Not canon: this is method only.

## 1. What exists already
D27 listed P2 as a new engine that "replaces the monthly legislature adapter's bill flow". A read of the code shows most of that engine
is already built in `kerala_sim/legislature/engine.py` (1,500 lines, T-0040 onwards):

- **Sessions.** Three windows a year: February–March, the July–August budget session, and November–December. Each has a sittings
  count drawn from a gamma-Poisson distribution, dated on weekdays with holidays skipped. Special sittings are a hazard between
  sessions, and the session ends with prorogation.
- **Each sitting.** Question hour, adjournment notices (admitted or refused by the Speaker, with walkouts), calling attention,
  disorder and suspensions, privilege, the address and the motion of thanks, money days (the budget, demands, cut motions and the
  guillotine), private members' afternoons, and no-confidence motions.
- **Bills.** Stages are agenda, introduced (with leave), select committee, reported, considered, clauses (with amendments), third reading,
  the Council or Senate, and assent. The divisions are party lines with rebels and attendance, and a tie goes to the Speaker's casting
  vote against the motion. A bill can be withdrawn when support is short, guillotined or defeated.
- **Ordinances** between sessions, their replacement bills and their lapse.
- **The government agent's bills** (`bill_introduced`), pinned bills (T-0089), and from P1 the act effects posted on assent.

What is missing is the user inside the House. Nobody controls the order paper. No halt falls inside a month. No office-holder takes
decisions: the Speaker's admissions, the government's withdrawals and select-committee referrals, and the guillotine are all drawn.

**P2 is therefore a layer on the existing engine, the floor (P2-U1), not a rewrite.** Replacing a tested engine that replays seven approved
years would put that canon at risk for no gain.

## 2. The user's role
For each session the user takes one of three roles (D27 Q-U3), and directs the named canon office-holder in it:

| Role | Directs | Can do |
|---|---|---|
| `minister` (with `portfolio`) | the minister holding that portfolio | for the bills of that portfolio: order, defer, withdraw, send to a select committee or keep out of one, concede amendments, mark stages |
| `leader_of_house` | the Leader of the House (the Prime Minister unless `office_holder` names another member) | all of the minister's powers over every government bill; add sittings to the session; move the guillotine on a bill |
| `speaker` | the Speaker | admit or refuse adjournment motions (a rate, or all or none); suspend members after disorder, or only warn them; the casting vote; accept or refuse the government's guillotine motions; mark stages to watch |

The events name the office-holder ("on the motion of the Leader of the House, Pattom Thanu Pillai, ..."). The user decides, and
canon's person does it. When a session has no role, the House runs exactly as before.

## 3. Halts (D27 Q-U4)
Halts happen inside a month. They work like the election halt (A-PO-E4): the halted run is archived and the year carries on with the decision
in the steering file. `world resume YYYY` (A-RS-1) restores the World pickled before the halted month and steps it again, which equals a rerun
on the same seed: every draw before the halt point is the same, so the run reaches the same point and then follows the decision.

1. **Session halt (default).** The run halts at the opening of a session in which the user has a role, unless that session's block is
   `accepted`. The House sits no further that month. The halt's proposal carries the **order paper**: each bill before the House with its stage, sponsor,
   portfolio, expected support, controversy, the hours its next stage needs, and whether it is canon-timed, pinned or carries an open build. It also
   lists the session's sittings and reserved days, and whether a no-confidence notice is drawn. The tool `tools/order_paper.py RUN` prints it.
2. **Marked stages (default).** The block's `marks` name `{bill, stage}`. The run halts when that stage is reached, before its division,
   unless `decisions["<bill>:<stage>"]` is given. The brief shows each party's line and the expected tally.
3. **Each sitting (on request).** With `halt: sittings`, the run halts before every sitting of the session that has no entry in `sittings`.
4. **Autonomous runs never halt here.** The directives already in the file still apply.

## 4. The steering block
```yaml
parliament:
  role: {as: leader_of_house, from: "1959-02"}          # standing role; a session may override it
  sessions:
    "1959-spring":                                       # session id: YYYY-spring | YYYY-budget | YYYY-winter | YYYY-special-M
      role: {as: minister, portfolio: Revenue}           # optional override (office_holder: optional)
      accepted: true                                     # the session halt is answered
      halt: session                                      # session (default) | sittings
      order: [cat-land.agrarian_relations_act_1960]      # these bills first, in this order
      defer: [cat-x]                                     # not taken this session
      withdraw: [cat-y]                                  # withdrawn at the opening
      select_committee: {cat-z: true, cat-w: false}      # true: refer at introduction; false: never
      sittings_add: 4                                    # leader only: more sittings in the window
      guillotine: [cat-land.agrarian_relations_act_1960] # leader only: allocation of time on these bills
      marks: [{bill: cat-land.agrarian_relations_act_1960, stage: third}]
      decisions: {"cat-land.agrarian_relations_act_1960:third": proceed}  # proceed | withdraw | defer | concede
      speaker: {adjournment_admit: 0.1, suspend: false, casting: against}  # speaker only
      sittings: {"3": {order: [...]}, "4": {}}           # with halt: sittings, one entry per sitting reached
```
The stages are `introduce`, `consider` (the motion to take into consideration), `clauses` and `third`. Bill keys are the Legislature's own:
`cat-<catalogue id>` for the government agent's bills, `pinned-<id>` for pinned bills, and the routine bills' keys from the order paper.

## 5. Effects on the engine
Each directive overrides one decision of the engine. Its draw is still made first, so the streams stay aligned:

- **order and defer** reorder and filter `_bill_queue`. Canon-timed and pinned bills still come first, because canon outranks the
  order paper.
- **withdraw** applies at the opening, with an event naming the office-holder. A pinned bill cannot be withdrawn: the pin is canon.
- **select_committee** overrides the drawn referral at introduction. The draw is kept, the outcome replaced, and the replacement logged as a draw `p: 1.0, steer`.
- **sittings_add** adds weekdays after the last planned sitting, inside the window's last month (A-PA-2).
- **guillotine** moves the allocation of time on that bill at the next government sitting. Its division is taken as usual, and the motion
  can be lost.
- **concede** accepts opposition amendments. The bill's controversy falls by `concede_controversy` (0.15) and its dilution rises by
  `concede_dilution` (0.10, capped at the engine's 0.3) (A-PA-3). The lines are recomputed and the division follows. The act's effects
  are not weakened: dilution reaches the effects only when the K1 land engine reads it, so for now it is recorded on the act.
- **withdraw or defer at a mark** apply at once: the bill leaves the session.
- **The speaker's `adjournment_admit`** replaces the admission probability. `suspend: false` turns a suspension into a warning.
  `casting: for` gives a tie to the motion. This departs from Speaker Denison's rule, so the event says so (A-PA-4).

The floor's own figures are levers in `policy/params/parliament.yaml` (`parliament.concede_controversy`, `parliament.concede_dilution`).

## 6. Where the code goes
- `kerala_sim/legislature/floor.py`: class `Floor`. It holds the session block, the role and its permissions, the halt checks, the order
  paper brief and the mark brief. It is not saved with the Legislature's state, because it is rebuilt from the steering file each month.
- `kerala_sim/legislature/engine.py`: hooks at six points:
  - the session opening;
  - the sitting loop (a halt stops the month's remaining sittings);
  - `_bill_queue`;
  - `_complete_stage` (marks);
  - `_introduce` (the select committee);
  - `_adjournment_notices`, `_disorder` and the division ties.
  Every hook is a no-op when `self.floor` is None.
- `kerala_sim/world/engines/legislature.py`: builds the Floor from `world.steer["parliament"]` and the autonomy flag. It turns the
  Floor's halt into `world.halt` with a `parliament_halt` proposal carrying the brief, and puts `legislature.order_paper` each month.
- `kerala_sim/world/steer.py`: validates the `parliament` key.
- `tools/order_paper.py`: prints a run's order paper and any mark brief.

## 7. Tests
`tests/test_parliament_floor.py` covers:
- no block replays exactly;
- a session halt happens at the opening, and an accepted session runs on;
- order puts a bill first;
- defer and withdraw take effect;
- the select committee is forced on and off;
- a mark halts before its division, and proceed, withdraw and concede each take effect;
- a minister cannot touch another portfolio's bill;
- the leader's guillotine and sittings work;
- the speaker's admission and casting vote work;
- autonomous runs do not halt;
- sitting halts work;
- the steering validator works.

## 8. Assumptions
- **A-PA-1.** A halt inside a month is resolved by a rerun on the same seed. The draws before the halt point are the same, so the decision
  applies where it was taken (the A-PO-E4 method).
- **A-PA-2.** Added sittings take the weekdays after the last planned sitting, in the window's last month only. If there are no free days, fewer sittings are added, and the
  brief says how many.
- **A-PA-3.** A concession costs controversy 0.15 and adds dilution 0.10 (judgement; both are levers). The act's effects are unchanged until an
  engine reads the dilution.
- **A-PA-4.** By default the Speaker's casting vote follows Denison's rule (against the motion). The user may cast it otherwise, and the event
  records the departure.
- **A-PA-5.** Canon outranks the order paper: canon-timed and pinned bills keep their place, and a pinned bill cannot be withdrawn or deferred.

## 9. Decisions (taken as recommended, 2026-11-18)
| Id | Question | Taken |
|---|---|---|
| P2-U1 | Rewrite the legislature or extend it | **extend it**: the floor is a layer on the tested engine; the approved years replay unchanged |
| P2-U2 | Granularity of the halt | session plus marked stages by default; each sitting on request (D27 Q-U4) |
| P2-U3 | The minister's reach | the bills of their own portfolio only |
| P2-U4 | Concessions and the act's effects | recorded as dilution now; they weaken effects only when an engine reads dilution (K1 for land) |
| P2-U5 | The Speaker's casting vote | Denison's rule by default; the user may depart, recorded |
| P2-U6 | Canon against the order paper | canon wins (A-PA-5) |
| P2-U7 | Autonomous runs | no halts; directives in the file still apply |

## 10. As built
See section 6 and the commit adding this note.
