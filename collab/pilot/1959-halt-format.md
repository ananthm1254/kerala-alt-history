# 1959 pilot: the year run with halts (user, 2026-11-20)

**Folded into the skills 2026-11-21** (D1): `simulate`, its constituent skills and the new `year-builds`. This file is the record.

A trial of a new shape for the year cycle (skill `simulate`). Same phases as before; what changes is the run itself.

## Rules
- **No builds during the year session.** Only fixes to code that is wrong (a bug, with a test and a logged assumption).
  Anything new the run needs goes to the **builds queue** (`collab/pilot/1959-builds-queue.md`) for a separate build session.
- **A fix means a rerun from January** on the same seed (`world resume` refuses after a code change). Earlier halts' answers
  are in the steer as `accepted`, so the rerun passes them; check each earlier outcome still matches, and bring any that moved back to the user.
- **Halts are held inline in this session**, not in separate working sessions (a change from the skill's 2026-11-14 method).
  The user acts on behalf of, or above, the body in question. Claude brings a halt card with numbered suggestions and a
  recommendation for each; the user picks, changes or adds.
- **The older 1959 work is set aside** (user: "re-run it, ignore the older run"): branch `adv/1959-spending`, its proposal
  and run, kickoff `kickoff-1959-s1959` and the halted run `world-1959-01_1959-12-steer-s1959` (all made before the engine
  programme and D42) are archived, not deleted. **Taken from it (user, 2026-11-20: "take the stuff which might be needed"):**
  the fact-checked `research/real/1959.md`, the budget-head pins and the Board's industry projects (T-0145), and the steer
  `soviet` entry as a record. Left: the old proposal and its decisions, the steer, the run, the growth review (made on the
  older engines), and the Plan release T-0144 (the D21 Annual Plan does it here).

## Settings chosen (2026-11-20)
| Item | Choice |
|---|---|
| Links | the D42 dated set live from **1959-01** (steer `set_param`), not 1960; C1 consumption stays shadow (1959 is its calibration window); land K1 as its own proposal |
| Parliament role | **Leader of the House**, standing for the year (a session may override) |
| Planning Board | folded into the **June** halt (the Plan was adopted December 1958; review 1961) |
| Autonomy | not autonomous: major draws halt |

## The halts of 1959
Scheduled (three sittings with the user):
1. **Spring session opening** (February): order paper, bills, marks on stages you want to see.
2. **June**: the Planning Board's annual tranche (project starts, reserve releases), the Cabinet's budget (heads, taxes,
   ration subsidy, borrowing), and the July-August budget session's order paper, answered together.
3. **Winter session opening** (November).

Election campaign: **none in 1959**. The first is the local elections of November 1960 (campaign from about August 1960);
the general election is 1961.

Unscheduled (each a halt card when drawn): government fall, party split, covert exposure, a foreign credit or quota offer,
the external-debt ceiling, a bill stage you marked, and an act whose behaviour is not built (choices: defer commencement, or
commence on paper and queue the build).

## The halt card (what Claude brings)
1. Since the last halt: the months in brief, key indicators against the band.
2. The agenda: the draft from the engines (order paper, draft budget, Plan tranche), with the binding decisions of the proposal.
3. Suggestions: numbered, options with figures, a recommendation each; constraints that bite (reserve rule, Constitution, money the Fund lacks).
4. Not possible without a build: listed, and added to the builds queue if you want them.
After the answers: write them into the steer (`accepted`, `parliament.sessions`, `stop_at`, pins), `state/decisions.md`, resume.

## Links: how they were brought forward
A steer `set_param` cannot set a lever earlier than its existing dated change (the params engine: "Cannot rewrite history"). So the
56 D42 section 8 changes in `sim/policy/params/*.yaml` were moved to `from: "1959-01", value: 1959`, each marked `by: user 2026-11-20
(1959 pilot ...; D42 section 8 had 1960|1961)`. If the pilot is dropped, revert that commit.

## After the year (user, 2026-11-20)
If 1959 goes well: retire skill `simulate` and its constituent skills (year-research, year-proposal, run-review, month-pages,
year-annual, year-approve) and replace them with skills written from this method and what was learned running it; add a new
**build skill** for the post-year build session (works the builds queue).

## Lessons for the skills rebuild (running list)
User, 2026-11-20: the proposal stage and any other stage may change to suit the new engines and links.
- **Proposal inputs:** `world propose` shows no budget, Annual Plan or financing mix. The preview's `digest_seeds.json` has them
  (`deficits`, `financing_mix`, `rbk`). The rebuilt proposal tool should print them, with the D21 Annual Plan's tranche and the link set in force.
- **Decisions can wait for halts:** with halts at the session openings and June, a proposal question can say "decide at the halt"
  (1959: D1 budget, E delimitation, B3 the House programme). The proposal gets shorter, and the halts carry the decisions that need the run's
  own months first.
- **Lever dates:** to move a dated link or lever earlier, edit the dated change in `policy/params`. A steer `set_param` cannot predate it.
- **Draft steers stay autonomous** for the kickoff and preview. The parliament block and `stop_at` go in only at approval.
- **Narrow bands:** the economy is the same in every seed (G1). A proposal reads politics from the bands and the economy from one run.
- **Routine bills are paper** (halt 1): a session halt whose order paper holds only routine bills gives the user nothing that changes the
  World. The rebuilt skill should say which bills carry effects (catalogue, pinned) and which are routine, and the halt may be worth
  holding only when a bill with effects, a pinned bill or a contested vote is on the paper (builds queue Q6).
- **Halt proposals** (user, halt 1): each halt card has a "new proposals" part. Claude brings bills or measures grounded in the data since
  the last halt, each with its real engine effect and how it gets there (force, or a set_param written at the next halt once the bill has
  passed); the user adds their own. Autogenerated bills can be given effects; the rest stay paper.
- **Bill contents are settled at the halt** (user, halt 2): for each impactful bill (one with effects, a pinned bill, or a contested one) the
  session halt sets out its substance as a real House would: scope, rates, exemptions, penalties, who administers it, cost. The user settles
  the contents, which become canon text and size the effect. The engine carries the bill through its stages and votes; it does not decide
  what the bill says. Routine paper bills keep their titles only.
- **Check the law in force before proposing a bill** (halt 2): N2 proposed a Foreign Contributions Bill although canon passed the Foreign
  Contributions (Regulation) Act in June 1957 (Act 13). A halt proposal is checked against the acts register, the timeline and the lever's
  dated changes first.
- **An archived halted run may have no pause** (`_archive_world-1959-steer-s1959-r3` has none), so a rerun from January is the fallback.
