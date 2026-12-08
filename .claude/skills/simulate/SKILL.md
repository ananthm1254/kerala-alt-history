---
name: simulate
description: Simulate the next year of Independent Kerala's history on the World engine with the user in the loop — kickoff ensembles and real-world research, the year proposal, a steering run that halts at the June budget and Plan (with the budget session), the election campaign and every major draw (the user acts for or above the body; Claude brings a halt card with data-led bills and proposals), the run review, annual figures and the year's chronology, wiki pages, the batch, the approval with Act papers, and the list of builds for the separate build session. Use for "/simulate 1960", "run the next year", "continue the simulation", or to resume a year part-way. Orchestrates year-research, year-proposal, run-review, year-annual, year-approve and bill-paper; the builds go to skill year-builds.
argument-hint: <year, e.g. 1960> (or a month to resume, e.g. 1960-07)
---

# Simulating a year (from 1960; the 1959 halt method)

Written from the 1959 pilot (user, 2026-11-20/21; record in `collab/pilot/1959-halt-format.md`, `1959-halts.md`, `1959-run-review.md`).
The 1952-58 version is archived in `collab/archive/skills-pre-1960/`. A guide, not a cage (CLAUDE.md, "How to work"): improve it, and
update this file and its constituent skills when you do. `sim/MONTHLY.md` keeps the calendar layers and month-file rules.

## Firm points
- **Canon is the user's.** Engines and Claude propose; the user decides at the proposal, at each halt and at the batch. Record every
  answer in `state/decisions.md` and in the steering file. Never change approved canon silently.
- **No builds during the year.** The year session only fixes a **breaking** engine fault (a crash, or a run that cannot go on: fix, logged
  assumption, test, rerun). Every other fault or change, however clear (a wrong effect, an implausible draw, a mis-targeted term), goes to
  the builds file and the year keeps the run as it is (user, 2026-11-21, after the endorsement and covert-exposure fixes of 1960). Anything
  new the year needs (a lever, an engine, a halt the steer cannot express) goes to `collab/BUILDS-BEFORE-<YYYY+1>.md` for the build
  session (skill **year-builds**), which runs between the approval and the next kickoff.
- **The year starts only when its builds file is done** (or the user waives an item).
- **Don't fudge.** A wrong result is changed by an explicit, logged assumption or shock, never by editing an output.
- **Resumable.** `python tools/year_status.py YYYY` says where the year stands. Keep the world-state status line current. Commit at
  the end of each phase and after each halt, staging exact files only (the main checkout holds the user's own edits).
- **Agents** (CLAUDE.md caps): `researcher` (real world), `writer` (pages from a brief), Haiku `scout` (mechanical) and
  `bill-drafter` (Act papers). Halts, the proposal, the review and the briefs are Claude's own work in the main session.
- **Tests are light** (user, 2026-12-07: "a hobby project"). A breaking fix gets one quick test of its effect plus the tests of the file
  it touches (`-n 6` at most, never `-n auto`; `cargo test` only on the crate touched). A phase that touches no code needs none. Never
  start tests beside a heavy run.
- **No automatic Kingdom decisions** (user, 2026-12-07: "RBK lever change and significant decisions shouldn't be automatic but should go
  by the user"). The lever table carries real-record dates for some of the Kingdom's own choices: India's RBI rates and ceilings, the real
  ration prices and cuts, the family-planning outlay, the bund and the reservoirs. In 1964 they cut the RBK's decided 5.5% and stepped up
  family planning unasked, and the year was rerun twice. At the proposal and at every halt, run `python tools/audit_year_levers.py YYYY`
  (`--run RUN` mid-year; it also covers next January): each OPEN row becomes a decision with a recommendation, and the steer either confirms it or holds it with a
  `set_param` at the same date. External levers (India, aid, foreign investors, the crop record) stay automatic.

## Commands (from `sim/`, prefix `PYTHONPATH=.`, Python `../.venv/Scripts/python`)
| Step | Command |
|---|---|
| Skeletons | `python ../tools/month_plan.py --year YYYY`; months `python ../tools/month_plan.py YYYY-MM` |
| Kickoff ensemble (bands) | `-m kerala_sim.world kickoff YYYY --mc 30` → `runs/kickoff-YYYY-sYYYY` |
| Preview (choices, budget, senate, election) | `-m kerala_sim.world.gate_c ensemble runs/_pYYYY_preview 30 10 --steer steer/YYYY.yaml --end YYYY+1-12` |
| Generated proposal section | `-m kerala_sim.world propose YYYY [--write]` |
| The steering run | `-m kerala_sim.world run YYYY` → `runs/world-YYYY-01_YYYY-12-steer-sYYYY` |
| Resume after a halt | `-m kerala_sim.world resume YYYY` (archives the halted run as `_archive_world-YYYY-steer-sYYYY-rN`) |
| Order paper at a session halt | `python ../tools/order_paper.py RUN` |
| Checks / diff | `-m kerala_sim.world check RUN` (writes `review.md`); `diff A B` |
| Month digests | `python ../tools/month_digest.py RUN` (run id, not a path) → `collab/scratch/YYYY-months/` |
| Annual table | `PYTHONIOENCODING=utf-8 python ../tools/year_annual.py YYYY` |
| Page lint | `python ../tools/page_lint.py YYYY` |
| Approve | `-m kerala_sim.world approve YYYY` |
| Where am I | `python ../tools/year_status.py YYYY` |
| Levers and links in force | `python ../tools/lever_index.py --run RUN --month YYYY-MM [--grep RX \| --links \| --changed YYYY]` |

**From 1962 the year runs on Core v3 (with the Rust engine, `econ_rs.mode` 2), not the World** (user, 2026-11-23, 2026-12-05). Same steps,
other command lines (from `sim/`, `PYTHONPATH=".;../rust/kerala_econ/target/pymodule"`; `year.py` also adds that path itself):

| Step | Command (v3) |
|---|---|
| Kickoff ensemble / proposal ensemble and plain run to June | `-m kerala_sim.core_v3.year kickoff YYYY --seeds 20` / `propose YYYY` → `runs/v3-kickoff-YYYY-sYYYY`, `runs/v3-propose-YYYY-sYYYY` |
| The steering run | `-m kerala_sim.core_v3.year run YYYY [--stop-at YYYY-MM]` → `runs/v3-YYYY-01_YYYY-12-steer-sYYYY`; stops at each halt (budget month, campaign, major draw) and writes `halts/YYYY-MM.md` (the halt card; replaces `order_paper.py`) |
| Resume after a halt | `-m kerala_sim.core_v3.year resume RUN [--stop-at YYYY-MM]` (RUN: id or path; the halt's answers go in `steer/YYYY.yaml` first; the last `--stop-at` is kept, so pass `--stop-at YYYY-12` to finish; check each answer took) |
| A planned stop that is not a session (e.g. a war) | `--stop-at YYYY-MM` on `run` or `resume` (v3 does not read `autonomy.stop_at`) |
| Checks | `-m kerala_sim.core_v3.year check RUN` (writes `check.md`; no `review.md`) |
| Look-ahead | `-m kerala_sim.core_v3.year lookahead YYYY --to YYYY-MM` → `runs/v3-lookahead-YYYY-to-MM` |
| Approve | `-m kerala_sim.core_v3.year approve RUN` → `runs/v3-approved/YYYY-12/` (the next year's start; indicators appended there) |
| Month digests, annual table, status | `tools/month_digest.py v3-...`, `tools/year_annual.py YYYY` (columns with no v3 owner show as a dash), `tools/year_status.py YYYY` all read the v3 run dir |

**From 1964 Gemini writes the narrative** (storylines, events, possible Acts; user 2026-12-07): read [gemini-narrative.md](gemini-narrative.md)
before the kickoff. The packs come from `tools/gemini_pack.py open|halt|close`; Gemini's answers come back in `gemini-narrative/` and are
mapped to steer items in `collab/YYYY-gemini-map.md`. The engine's government agent only flags measures (`gov.flag_only`, builds A27).

**Mode 2 (the Rust engine) mechanics, routes for halt answers, card recipes and known weak spots: [v3-rust-notes.md](v3-rust-notes.md).
Read it before the kickoff, at every halt card and before the run review.**

## The cycle
**Phase 0: Builds done.** `collab/BUILDS-BEFORE-YYYY.md` is worked (skill year-builds), the previous year is approved
(`world_approved` exists), and no open `A-` item in `sim/ENGINES.md` blocks the year.

**Phase 1: Kickoff**
1. Draft `sim/steer/YYYY.yaml` from last year's: `start_from` the previous `world_approved`, `status: draft`,
   **`autonomy: {autonomous: true}`**, and no parliament block or `stop_at` (otherwise every seed halts).
2. `python tools/audit_year_levers.py YYYY` first; then skeletons, kickoff ensemble, preview to the next general election.
3. Real world: up to 1963, skill **year-research** → `research/real/YYYY.md`. **From 1964 Gemini supplies the real-world events** in its
   open and halt answers (user, 2026-12-07); a `researcher` runs only to collect data the engines or pages need (a series, a price, a
   comparator).
4. **From 1964:** `python tools/gemini_pack.py open YYYY`; give the user the pack's path and the attachments; wait for Gemini's answer
   (`gemini-narrative/YYYY-open-resp.md`) and map it (`collab/YYYY-gemini-map.md`, [gemini-narrative.md](gemini-narrative.md)).

**Phase 2: Proposal** → skill **year-proposal**. Commit. **Stop for the user.**

**Phase 3: After the proposal**
1. Record the decisions (`state/decisions.md`; the steering file `status: approved`; menus in `sim/params/negotiations/YYYY.yaml`).
2. Make the steer non-autonomous and add the halts (below): the `parliament` block with the user's role and
   **`halt_sessions: [budget]`** (user, 2026-11-22: no halt at the spring and winter sessions), and `stop_at` for June and any other
   planned stop.
   No separate fact-check of `research/real/YYYY.md` (user, 2026-11-21: "basically a wasteful redo"); the researcher's sources and tags
   stand, and a doubtful fact a decision rests on is checked by Claude on the spot.

**Phase 4: The run with halts** (section below). Run, halt, card, answer, resume, until December. Commit after each halt.
From 1964 each halt also gets a pack (`tools/gemini_pack.py halt YYYY --month YYYY-MM`) for the user's Gemini chat; Gemini's answer is
mapped before the card's final options. Take Gemini's fenced `steer-delta` YAML block directly into `sim/steer/YYYY.yaml` (after the user's
answer; check each lever exists and each item against canon). Then skill **run-review**, then the close pack
(`tools/gemini_pack.py close YYYY`), which settles canon and polish only: the `YYYY+1` open pack is made after the builds.

**Phase 5: The year page** → skill **year-annual**, then "## Chronology" in `_year.md`: the year's notable events by date (one line
each, event markers and wikilinks), from the month digests, with the run review's wordings and the halts' outcomes. No month pages
(user, 2026-11-21: month pages retired from 1960; skill `month-pages` archived in `collab/archive/skills-retired/`). The pre-1960 month
pages stay as they are.

**Phase 6: Wiki and the batch**
1. Wiki pages for every new Act with effects, institution, election, plan, treaty or party (one `writer` with a page list, or inline).
   Review them for meta phrasing and hidden items.
2. In `_year.md`, "## The YYYY batch (draft, for the user)": what changed since the proposal, the halts' outcomes, the year in
   brief by domain, open points, and numbered "Decisions for you", each with a recommendation (include which Act papers to write).
3. World-state status line. Commit and push. **Stop for the user.**

**Phase 7: Approval** → skill **year-approve** (the year page and chronology, `world approve`, indicators, registries, storylines, State at 1 January,
decisions, Act papers via skill **bill-paper**, commit, push). The builds file for next year is then final: tell the user what is in it.
The build session (skill **year-builds**) comes next.

## The halts (the heart of the year)
The user acts on behalf of, or above, the body in question. Halts are held **inline in this session**, one card at a time.

**Scheduled**
| Halt | Steer | The user acts as | On the card |
|---|---|---|---|
| The budget session's opening (July), answered with the June card | `parliament.sessions."YYYY-budget"`; `parliament.halt_sessions: [budget]` | the role in `parliament.role` (minister, Leader of the House or Speaker; 1959: Leader of the House) | the order paper (`tools/order_paper.py`), bills with effects, contested votes, marks |
| June: the budget and the Planning Board | `autonomy.stop_at` `{month: "YYYY-06", name: budget}` | the Cabinet and the Board | the draft budget, the Annual Plan tranche (D21: pace, borrowing and credit shares), budget-head pins, taxes, the July session's order paper |
| A marked bill stage | `parliament.sessions.<s>.marks` | the House | the stage and its vote (Finance and Appropriation Bills too, from 1960: A7) |
| Election campaign, about three months before polling | the general election: `stop_at`; local elections (from 1960): automatic halt 3 months before the poll, answered by steer `campaign` (A3) | the party leadership | standings, issues, alliances, candidates as shocks; for local polls the expected councils by division, effort (within +-0.5) and stand-downs |

A session whose paper has only routine bills may be accepted without a full card: say so in one line and resume.

**No spring or winter session halts** (user, 2026-11-22): those sessions run on with the government's own programme. A bill the user
wants in one is settled at the June card, the year proposal or another halt, and written into that session's block (`order`, `defer`,
`marks`); a `marks` entry still halts at its stage, and special sessions still halt.

**Unscheduled** (a non-autonomous run halts on them): a government fall, a party split or founding, a covert exposure, a foreign credit or
quota offer, the external-debt ceiling, an election result, an Act whose behaviour is not built. Also read `proposals.json` at every halt:
some major draws do not halt.

**The halt card** (kept in a year halts file, e.g. `collab/pilot/1959-halts.md`; then put to the user):
1. **Since the last halt:** the months in brief; approval, vote intention, prices, poverty (12-month mean), unemployment, reserve cover,
   rice stocks; anything outside the kickoff band.
2. **The agenda** from the engines: the order paper (bill, stage, expected support, controversy, minister), the draft budget, the Plan
   tranche, with the proposal's binding decisions.
3. **New proposals** (user, 1959): bills or measures Claude brings, grounded in the data since the last halt, each with its real engine
   effect and its route (below). The user adds their own. An autogenerated bill may be given effects here; the rest stay paper.
4. **Bill contents** for every impactful bill (with effects, pinned or contested): scope, rates, exemptions, who pays, who administers,
   penalties, cost, commencement, as a real House would settle them. The user settles them; they become canon text (and later the Act
   paper). The engine carries the bill through its stages and votes; it does not decide what the bill says.
5. **Suggestions:** numbered, options with figures, a recommendation each; the constraints that bite (the reserve floor, the
   Constitution, money the Fund lacks). End with one line "Recommended: 1 (a), 2 (a) …" so the user can answer "all as recommended".
6. **Not possible without a build:** listed, and added to the builds file if the user wants them.

**Before proposing a bill, check the law in force:** the acts register, the timeline (grep the subject across `timeline/`) and the
lever's dated changes. Check too that a question was not already decided (1959: a Foreign Contributions Bill duplicated the 1957 Act and
was dropped, forcing a rerun; a proposal reopened the user's delimitation decision).

**Levers and links:** [levers-and-links.md](levers-and-links.md) is the reference (where each lever lives, the routes, the
catalogue families, the levers halts use most, the links in force and why some are off). On every card give each lever's value in force
(`python tools/lever_index.py --run RUN --month YYYY-MM --grep …`) and the proposed one.

**How an answer reaches the engines (no build)**
| Measure | Route |
|---|---|
| An executive or money measure in the catalogue | steer `force` directive in the halt month (its D28 effects) |
| A lever change once a bill has passed | steer `set_param` with `from` at or after the halt month (a steer cannot predate the halt or an existing dated change) |
| A budget head | steer `budget` pin `{id, head, from, set\|add\|growth}`; only heads in `catalogue.spending_heads()` |
| A signed foreign credit | steer `soviet` (or the offer's own key) with `decision: signed`, plus a steer `credits` entry (amount, draw years, rate, term): from 1960 the credit is drawn in each July Plan at its own rate (A9) |
| An opinion event, a debate, an inquiry | a `shocks` politics event: `grievance` on an ISSUE (land, wages, prices, jobs, caste, language, religion, corruption, crown, india); `salience` takes only AXES (econ, social, identity, crown, india, bloc) |
| Declining a drawn split, founding, quota or offer | steer `declined` `{id, kind, label, party}` (B1) |
| Keeping the government agent off a measure | steer directive `forbid` (or `bias` to tilt it) (B2) |
| Giving a bill (new or routine) its contents' effects | a `pinned_bill` shock with `effects` or `catalogue` (`existing: <bill key>` for one already before the House): they act from assent (B3, B4) |
| A ration price cut or rise | the catalogue step or `set_param food.ration.issue_price`: from 1960 it moves the price charged (A2); quote it from `agriculture.ration` |
| A session's order, deferrals, withdrawals, select committees, marks | `parliament.sessions.<s>` keys |
| A new ministry after an election: the Prime Minister and ministers | the engine's default from 1961 (the lead party's leader, the appointment rule; A-PO-F1); to name them, steer `cabinet` `{id, from, portfolio, name}` (a portfolio starting "Prime Minister" sets the PM); the honeymoon approval `set_param politics.formation.honeymoon_approval` |
| A recapitalisation of the industry account; rice imports | `set_param fiscal.recap.forced_lakh` (A5); `food.imports.floor_months`, `cap_mult` (A8) |
| Anything else (an institution, a programme) | the builds file; the canon text says what was decided and when it takes effect |

After the answer: write it into the steer (`accepted` on the session or stop, with the date and the user's words), `state/decisions.md`
and the halts file; then `world resume YYYY`. Check on resume that the outcome took (the budget head, the bill's stage, the lever).

**Look-ahead** (B6): to show the user a later draft (the July budget on a June card, the next session's order paper):
`python -m kerala_sim.world lookahead YYYY --to YYYY-MM --out <scratch>.json` (with `--run` for another halted run). It carries the halted
run in memory, autonomously, and writes nothing into the runs folder; the result is one possible future, not canon.

**A fix during the year** means a rerun from January on the same seed (resume refuses after a code or parameter change). Earlier halts'
answers are in the steer as `accepted`, so the rerun passes them; check that each earlier outcome held, and take any that moved back to
the user. The draws may reshuffle (1959: dropping one bill brought three defeats and a split draw). An archived halted run may have no
pause, so a rerun from January is the fallback.

## Mechanics that cost time (check these first)
- **One heavy run at a time** (user, 2026-11-21: "It is hanging the system"). The kickoff and the preview each start a process pool:
  run them one after the other, never together, and never beside a pilot or probe run. Two together ran the machine out of memory and
  killed the 1960 kickoff (`pandas ParserError: out of memory`).
- **Resume refuses** when the code, the parameters or a kickoff key (`start_from`, `seeds`, `reseed`, `clear_halt`, `redraw_menus`,
  `engine_state`) changed since the halt: archive the run (a move) and run the year again.
- **"Cannot rewrite history":** to bring a dated link or lever earlier, edit the dated change in `sim/policy/params/*.yaml` itself (with
  `by:` naming the user's words); a steer `set_param` cannot predate it.
- **Budgets book to the next ledger year:** the July budget's rows go to ledger year YYYY+1 (the ME year runs July to June). From the July 1960 budget
  the speech's revenue includes the year's new tax measures (A7, `fiscal.budget.measures_in_revenue`); for earlier budgets give the deficit
  before and after them.
- **Ration price changes** were overridden by the January repricing (A-RT9b) until 1959; from 1960 (A2) a step is an offset to the
  repricing. Check that a cut moved the price in `agriculture.ration`, not only the lever.
- **Event shocks** take `grievance` or `approval`, never `salience` on an issue (the resume crashes).
- **Routine bills are paper** unless their catalogue entry has effects; say so on the card. From 1960 the order paper labels them
  "paper" with the levers each Act could move (B4); give one effects by pinning it (`existing` + `effects`).
- **Which figure wins (from 1962; user, 2026-12-05):** when engines report the same thing differently, the **Rust engine's figure takes
  priority**, unless another engine handles that thing more robustly than Rust does (name the reason in the run review, e.g. a v3 core that
  models it by season or division where Rust has no such detail). Say which source a page figure comes from when two disagree.
  (1952-61, World engine: pages used the labour engine for unemployment and the cells' 12-month mean for poverty.)
- **Seed variation does not reach the economy** (C3): read politics from the bands and the economy from one run.
- **The Acts count is `leg_acts`** (sum the months); `gov_acts_passed` is always 0.
- **Annual-rate indicators** (e.g. `works_output_lakh`) publish the yearly rate each month: take the last value, never the sum.
- **Mixed line endings** in many repo files: Edit and Python text rewrites can flip a whole file. Check `git diff --stat` against
  `--ignore-cr-at-eol` and restore the endings (memory "Mixed CRLF line endings").
- **`year_annual.py` output** needs `PYTHONIOENCODING=utf-8` when redirected.
- **Steering runs are never overwritten:** archive before a rerun, or `world run` refuses.
- **New calendar entries** need a `from:` year, or they break the 1947-51 replay test.
- **Seat-level votes are not saved** (until A3): replay into a scratch `KSIM_RUNS` with `PoliticalWorld._apply_election` wrapped.
- **The look-ahead keeps only two indicators** (`cpi_yoy`, `rice_stock_months`) plus the channels `government.budget`, `government.plan`,
  `government.recap`, `agriculture.ration`, `agriculture.food`, `econ.budget`, `gov`, `order_paper` and `events`. It cannot show a lever's
  effect on poverty, approval or cover: read those from the run after resuming. The June month's `government.budget` is still last year's
  budget (`year` = YYYY-1); the new draft is in the July month.
- **A pinned bill's `title` has no year** ("Kerala Land Reforms Bill"): the engine appends ", YYYY" itself, and "Bill, 1961" gave
  "Bill,, 1961" in 1961. The agent's catalogue bills take the catalogue title ("Agricultural income tax: slabs ... Act 1961"): name them
  properly on the pages.
- **Pinned bills that run past December** (pass_by next year) post their effects only while the shock is in the current steer: copy the
  shock into the next year's steer (1961: `land-reforms-1961`).
- **The agent's catalogue bills** on the order paper (`cat-...`) apply their catalogue instrument at assent. A later commencement is canon
  text only; it changes no budget figure, because a measure's own year is not collected before the next July budget (C7).
- **A `grievance` shock cannot be aimed at a party:** it raises the issue against the Government. For an exposure or scandal of the
  opposition, rely on the engine's own effect and keep the answer as text.
- **The ration's budget head** ("Ration subsidy (new)") is not in `catalogue.spending_heads()`, so it cannot be pinned (1962 builds C22).
- **The taxation engine:** the budget link is live from 1960-07, so revenue already comes from the engine. The households link (live from
  1961-07) only spreads direct tax across classes; prices and politics have no reader (C5). Revenue grows only with build A5.
- **Large markdown appends:** a bash heredoc with apostrophes failed once; use Edit (anchor on the file's last line) or Python with
  `open(p, newline='')` keeping the file's line ending.

**Quick reads for a halt card** (run dir `sim/runs/world-YYYY-01_YYYY-12-steer-sYYYY`; Python from the repo root, `.venv/Scripts/python`):
- `indicators.csv`, first column `period`: `govt_approval_pct`, `intention_ksc`, `intention_cpk`, `cpi_yoy`, `hh_poverty_pct_12m`,
  `labour_unemployment_pct`, `rbk_cover_months`, `rice_stock_months`.
- `months.json`: `{label: {events, draws, indicators, proposals, ...}}`. Filter the events on `importance` in (high, medium, major); the
  month's `proposals` hold the draws that wait for the user (byelection, covert_exposed, parliament_halt with the order paper in `brief`).
- `proposals.json`: every draw of the run. `pause.pkl`: `{label, fingerprint, world}`, with `world.lag` holding the last outputs (e.g.
  `world.lag['tax.year']`: yields and incidence by class).
- Resume output: "HALT at YYYY-MM (engine): ..." or "Run completed" (December reached, no halt).
- Steer checks: `steer.validate(steer.load(YYYY))` (load takes the year, not a path).
- Levers in force: from the repo root, `PYTHONPATH=sim .venv/Scripts/python tools/lever_index.py --run RUN --month YYYY-MM --grep "^land\.ceiling"`.
- The land reform levers: `land.ceiling.*`, `land.fair_rent.in_force.<division>`, `land.tenant.purchase_multiple_of_fair_rent`,
  `land.vesting.landlord_rights_to_state`, `land.hutment.purchase_share_of_market_value`, `land.boards.active`. The catalogue's real Acts
  (`land.agrarian_relations_act_1960`, `land_reforms_act_1963`, `..._amendment_1969`) give sourced values. Evasion of a ceiling grows with
  the months between the bill and its force (A-LD-25).

- **v3 year runs (1964):**
  - `resume` without `--stop-at` runs past a planned stop that is not an engine halt (the November Food Zone stop): give
    `--stop-at YYYY-MM` every time.
  - **A rerun from January** (after a steer change that reaches back): move the run to `runs/_archive_<run>-rN-<why>`, then `run YYYY`
    and `resume` through each halt again. The halts fire again, but their answers are in the steer, so each resume passes them. Check that
    every outcome held (by-elections, the reshuffle, the Acts).
  - **Reading a month's state:** `snapshots/YYYY-MM/sim.pkl` holds the pickled Sim (a tuple: take `[0]`); read levers with
    `sim.levers.at(name, "YYYY-MM")`, not `sim.cut` (the 1961-12 cutover). Strain: `sim.m["strain"]`; food agitation:
    `sim.state.hist["food_agit"]`; the House: `sim.legislature.leg.house.members` (Member objects; `vars(m)`: name, party, community,
    division, seat, minister).
  - **A reshuffle** goes in the steer's `cabinet` list `{id, from, portfolio, name, replace, note}`. When Gemini leaves the name open,
    Claude picks a sitting backbencher from the House roster who fits the brief and says so. In the engine a minister only stops rebelling
    (builds 1965 B2).
  - **Two poverty series:** `poverty_headline` (A11, the annual NSS-anchored measure, from 1964) and the cells' old series
    (`year_annual.py`, `poverty_headcount`). Packs and pages quote the headline; give the old series beside it while 1963 has no headline.
  - **Rates:** Rust's internal Bank Rate runs one point above the decided rate. Packs and pages give the decided rate.
  - **Seasonal urban share:** the urban core swings about 0.7 points across the year (lowest in June). Compare December with December.
  - Run folders are git-ignored until approval; commit the steer, the packs, the review and the pages.

## Things that went wrong before
- 1950-58: annual engine output never reached the year page; a dead member named as a bill mover; a real party head killed by the life
  table; a data gap that made the high ranges Malayalam-speaking; an India comparison on the wrong series; an indicator whose name did
  not match its content (`econ_growth_per_head` is total growth).
- 1962 (first year on v3 with Rust): the steer was read from another checkout and the June answers silently did not apply (V3-328, rerun);
  the run's events listed no Acts (V3-327); the adapter's June card showed a budget of 0 (Rust owns the Treasury); the kickoff ensemble's
  output was biased low by unweighted dry-season rain (A8); a look-ahead showed money alone cannot make the growth the user wants (A10, A12).
- 1964 (first year with Gemini writing the narrative):
  - The Provident Fund's 15% fell on all wages (8% of GDP), found at the kickoff (V3-456).
  - India's RBI dates cut the Kingdom's Bank Rate in September, and the real family-planning step cut the birth rate 3 points in January.
    Both were automatic decisions, and the year was rerun twice (`tools/audit_year_levers.py` now lists them).
  - The pack showed the old poverty series under a "December" label, and Rust's Bank Rate base. Gemini's questions caught both, so read
    its questions as a review.
- 1959: a proposal reopened a decision the user had taken; a halt proposal duplicated an Act in force; writers put void "Indian state of
  Kerala" lines and meta "open points" into page bodies; a project "stalled" one month and "finished" the next (C5); the engine seated one
  person in both Senate halves (C6).
