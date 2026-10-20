# Legislature engine (`kerala_sim/legislature/`)

The roadmap's `legislation` engine, built in detail. It runs the Assembly of 160 and the State Council of 37 month by
month, sitting by sitting:
- sessions and sittings;
- the government's agenda as bills through every stage;
- divisions, with whips, rebels by name, abstentions, absences and walkouts;
- the budget: demands for grants, cut motions, the guillotine, and the Appropriation and Finance Bills;
- questions, adjournment and calling-attention motions, privilege, private members' business and no-confidence
  motions;
- ordinances between sessions;
- the State Council's delay and the Maharaja's assent.

A **constitution-making module** opens and runs the replacement of the Kerala Constitution Act 1932 by a written
constitution.

**Research first:** [`RESEARCH.md`](RESEARCH.md) is the basis for every stage, parameter and benchmark. Its sources are
the Kerala Assembly's records 1932–2026, India's Constituent Assembly and early Parliament, Ceylon, Burma, Pakistan,
Sri Lanka 1970 and Ireland 1937. The real tables are in `data/manual/legislature_*.csv`.

**Parameters:** `params/legislature.yaml`, every value with an A-LG id and its basis. **Backtest:**
`backtests/bt_legislature.py` → `backtests/REPORT_legislature.md`. **Tests:** `tests/test_legislature.py`.

**It proposes; the user approves.** These draws are **proposals**, never applied:
- a government defeated on a bill or a confidence vote;
- the Maharaja returning a bill;
- every constitution decision (the call, the form, each contested question, adoption).

The run continues on the recommended branch, marked "pending approval".

## Use

```python
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.legislature import Legislature, ConstitutionProcess

pw = PoliticalWorld.load(RUNS / "pol-1946-backfill-s1946", STATE / "politicians.csv")
leg = Legislature.from_politics(pw, run_id="leg-1948-s1948", cabinet=[{"name": ..., "portfolio": ...}],
                                lines={"communist_party": "agitation"}, rng=rng)
leg.add_agenda([{"title": "Minimum Wages Bill, 1948", "sponsor": "Panampilly Govinda Menon", "priority": 2,
                 "urgency": 0.5, "controversy": 0.5, "clauses": 32, "tags": ["wages"], "shift": {"econ": 0.12},
                 "earliest": "1948-02", "canon_session": "1948-11"}])
leg.set_fiscal(1948, {"label": "ME 1124", "unit": "lakh", "revenue": 2167, "expenditure": 2020})
out = leg.step((1948, 2), rng, shocks)          # {"indicators", "events", "proposals", "state"}
leg.run_session(1948, 7, rng=rng)               # a whole session, month by month to prorogation
leg.save(path); Legislature.load(path)          # JSON state (also out["state"] each month)
ConstitutionProcess(leg).propose_call((1947, 11), rng, pw)   # proposals: call, form, contested questions
```

**The MONTHLY.md §6 contract** is the module-level `step(state, when, rng, shocks)`:
- `state` is `{"legislature": Legislature.to_dict(), "politics_signals": {...}?}`;
- the optional `politics_signals` dict (approval, unrest, grievance) refreshes the house each month.

`House.refresh(pw, P)` reloads members after an election or a by-election.

**Events** follow the contract: `{date: "3 July", iso, section: law|politics|draws, marker: "(S: run-id)", text,
run_id, importance, links, probability?, outcome?}`. Text uses dense `[[wikilinks]]`:
- people are resolved through the wiki's titles and aliases (`[[Pattom Thanu Pillai|Pattom A. Thanu Pillai]]`);
- Acts use the wiki's style, `[[Malabar and Canara Tenancy Act 1948]]`.

Every hazard is listed under `draws` with its probability and outcome: no-confidence notices, special sittings,
ordinances in place of bills, the guillotine, and disorder per session.

**Demo:** `../.venv/Scripts/python -m kerala_sim.legislature.demo_1947_48` (run from `sim/`). It runs August 1947 –
December 1948 with the approved agenda and writes these to `runs/scratch/legislature/<run_id>/` (git-ignored):
`events.md`, `events.json`, `proposals.json`, `acts.csv`, `divisions.csv`, `sittings.json`, `indicators.csv`,
`state_YYYY-MM.json` and `summary.md`.

### Bill records
`Bill` fields:
- `title`, `kind`: government | private | money | appropriation | finance | constitutional | resolution |
  private_resolution;
- `tags`: issue tags, mapped to axis weights;
- `shift`: the policy move on the axes econ, social, identity, crown, india and bloc;
- `priority` (1–3), `urgency` and `controversy` (0–1), `clauses`, `sponsor`;
- `earliest`: `YYYY-MM`;
- `canon_session`: the session by which canon has it passed. The government then guillotines if it must, and the
  Act notes any lateness;
- `notes`.

Stages:
agenda → introduced → (select committee → reported) → consideration (second reading) → clause by clause → third
reading → State Council → assent → Act.

An Act is numbered in order of assent and takes the year of assent (`Act 2 of 1948`).

### Shocks (`engine: legislature`, `approved: true`)
- `bill` / `agenda`: add bills;
- `line`: a party's line (parliamentary | agitation | insurrection | loyal);
- `council_mode`: mixed | nominated | elected | abolished;
- `params`;
- `speaker`, `cabinet`;
- `dissolve`: pending bills lapse;
- `constitution`: `decision` is call | form | question | adopt, with a `value`.

## The models in brief
- **Calendar:**
  - sessions open in the canon windows: Feb–Mar, Jul–Aug (budget) and Nov–Dec;
  - sittings are a gamma-Poisson draw around each kind's mean, raised by the pending agenda;
  - sittings fall on weekdays from early in the first month;
  - the Maharaja's address opens the first session of each year and the first after independence;
  - special sittings are a hazard keyed to urgent bills and lapsing ordinances.
- **Floor time:**
  - each sitting has 5 hours, the first of them question hour;
  - adjournment notices, calling attention, no-confidence debates, the address and the budget take their share;
  - government bills get the rest, in canon-session, priority and urgency order;
  - every tenth sitting is a private members' afternoon.
- **Divisions:** each party's line is spatial: the distance to the status quo against the distance to status quo plus
  shift, weighted by the bill's issues.
  - Governing parties whip aye on government business.
  - Opposition parties add a small reflex against government business, three times larger on supply.
  - Each member's position mixes the party's with the member's seat-and-community position.
  - A rebel's chance rises steeply when the member's own utility contradicts the line. Rebels are named from the
    registry.
  - Walkouts follow the party's line multiplier: the CPK's 1948 "mass agitation" line is ×2.2.
  - A party whose ideal lies beyond the bill (the CPK on tenancy) moves "extension" amendments and walks out calling
    the bill "too little, too late".
- **Money:**
  - presentation, then 3 days of general discussion;
  - 30 demands over 12 days, with cut motions (token, economy and policy, each withdrawn, negatived or divided);
  - the guillotine on the last day;
  - the Appropriation and Finance Bills, with Kerala numbering: Appropriation, then (No. 2), (No. 3);
  - supplementary demands in the other sessions;
  - a vote on account if the budget would pass after 1 Chingam (assumed 17 August).
- **Ordinances:**
  - a routine stream between sessions, plus urgent unpassed bills;
  - each comes with a replacement bill at priority 1;
  - an ordinance lapses six weeks after reassembly unless its bill has passed both houses.
- **State Council:**
  - elected members follow their parties;
  - Crown nominees are appointed on the government's advice (as in Ceylon's Senate) and vote with it, except on the
    Crown's own powers;
  - rejection delays a bill 6 months; money bills get recommendations only.
- **No-confidence:**
  - the hazard rises as the majority narrows, approval falls or unrest grows;
  - leave needs 10% of the house to rise (a small opposition can fail, as in Kerala in 1968 and 1974);
  - a carried motion is a proposal.
- **Constitution:**
  - **the call:** mover weights × the parties' crown positions × seats. Each mover's motion is voted 400 times, and
    the recommendation is conditional on the call succeeding (canon D7);
  - **the form:** a softmax over the four real forms, from party utilities weighted 0.65 government, 0.20
    opposition and 0.15 Crown. An elected body is run through the politics engine's election machinery on a copy of
    the world;
  - **contested questions:** eight, decided by Condorcet voting among whipped party blocs with position noise;
  - **duration:** lognormal, by form and by how many questions are hard;
  - **sittings and amendments:** calibrated on India;
  - **adoption:** a two-thirds threshold; a plebiscite and the commencement date are proposed.

## Assumption register (A-LG)
The values are in `params/legislature.yaml`; the short list is in `sim/ENGINES.md` once registered. Groups:

| Group | Covers |
|---|---|
| C1–C6 | calendar |
| B1–B9 | bills |
| V1–V7 | divisions |
| Q1 | questions |
| N1–N10 | motions |
| M1–M8 | money |
| O1–O3 | ordinances |
| K1–K4 | Crown and Council |
| X1–X11 | constitution |
| D1–D2 | the demo's agenda judgements and preview budget |

## Calibration (see `REPORT_legislature.md`)
The tests compare 40 synthetic years with the real series. All 10 tests pass:

| Test | Measure | Real | Engine |
|---|---|---|---|
| B1 | sittings a year | 50–72 | 68 |
| B2 | Acts a year | 35 | 33 |
| B2b | money Acts a year | 3–9 | 3.7 |
| B3 | ordinances a year | 6.9 | 6.4 |
| B4 | no-confidence motions a year | 0.30 (1 carried in 16) | 0.35 narrow house, 0.07 dominant (0 carried) |
| B5 | adjournment motions debated a year | ~0.3 | 0.15 |
| B6 | share voting in confidence divisions | 0.96 | 0.95 |
| B7 | bills per sitting | 0.31–0.70 | 0.48 |
| B8 | sessions a year | 2.1–3.3 | 3.1 |
| B9 | constitution durations and stall risk | within the real cases | within |

These are **in-sample** checks: the rates were set with the same real series in view. No hold-out series exists yet.

Two rows are not tests:
- **B10** is the calibration identity for the amendment rate (India).
- **C1** (dissent about 1% of government members per division) has no real series.

## Limits and open points
- **No real 1950s series** for questions, walkouts, disorder or ordinary divisions. Those rates are judgement. Only
  confidence votes are tabled.
- **The Speaker is not named in canon.** The engine excludes one government back-bencher from divisions, as the
  Speaker, without naming them in the text. This is a canon detail for the user.
- **Canon options that stay the user's:** the State Council's mode (default mixed, 22 elected and 15 nominated,
  delaying power only) and the Crown's reserve powers. The chance of returning a bill is 3% for bills that cut the
  Crown's powers, and none otherwise.
- **1 Chingam is taken as 17 August.** The start of the Malayalam-era year is unconfirmed (offices.yaml note).
- **Policy positions are judgements** (`shift`). The demo's are listed in `demo_1947_48.py` (A-LG-D1).
- **The demo holds the politics signals constant** at the January 1947 back-fill. A monthly driver should pass the
  politics engine's monthly signals.

## Suggestions for the politics package (not made: this package only reads it)
1. **Per-member positions.** `PoliticalWorld` could expose a member's position (seat × community mean of `X`). Today
   `house.py` recomputes it from `X` and `W`.
2. **Party lines.** A party "line" field (parliamentary, agitation, …) on `Party` would let the CPK draw (P3) live in
   the politics state. Today `lines` is passed in.
3. **Acts feeding opinion.** Passed Acts should feed opinion: a driver can map Acts to politics `policy` shocks
   (`params/politics_policies.yaml`, e.g. the Tenancy Act). A `policy` record per Act key would close the loop.
4. **Cheaper elections.** `run_election(apply=False)` works on a `copy()`. A lighter path that skips the registry
   would make constituent-assembly election draws cheaper.
