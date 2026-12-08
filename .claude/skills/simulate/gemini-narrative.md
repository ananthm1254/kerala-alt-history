# Gemini as the narrative side (from 1964)

User, 2026-12-07: "the narrative side of the simulation, including the auto generation and storylines, will be handled by Gemini; you
will be the runner of the engines based on the storyline. On each halt or year open/close I will feed the necessary engine data into the
Gemini chat to get the narrative flow or possible Acts or inputs." 1963 was the last year on the old method; 1964 builds D2.

## Who does what
| | Gemini (the user's chat) | Claude | The user |
|---|---|---|---|
| Storylines, the year's events, their causes | writes them | maps them to engine inputs; checks them against canon, the law in force and the real record | decides canon |
| Possible Acts and decisions, with their contents | proposes them (with the quantities they move) | checks the law in force and the levers; writes the options and the recommendation; routes each | chooses |
| Numbers (growth, prices, votes, harvests, budgets) | never sets them | runs the engines; reports the figures | — |
| The engine's own draws and the government agent's flags (A27) | adopt / drop / alter, with a reason | lists them in the pack; never enacts one unasked | decides |
| Faults, builds | may suggest builds | owns the review and the builds file | approves scope |
| Pages (year page, chronology, Act papers) | — | writes them from the run and the approved narrative | approves |

The engines own every outcome. Gemini sets causes and policies; a Gemini line that fixes an outcome ("growth reaches 6%", "the bill
passes 90-70") is turned into its cause (a lever, a shock, a pinned bill) and the engine's result stands, whatever it is.

## The feeds (`tools/gemini_pack.py`; packs in `collab/core-v3/gemini/packs/`)
| When | Command | What the pack holds | What comes back |
|---|---|---|---|
| **Year open**, after the build session and before the kickoff | `python tools/gemini_pack.py open YYYY` | the dated Kingdom levers due (audit); State at 1 January; four years' trends; the main levers in force; the year before in detail (the Treasury by head, the draft budget, output by sector, money, trade, Plan, society); open storylines; the engine's flags; the builds done; the kickoff ensemble if run | the year's storyline, events, Acts and decisions, flags answered, questions |
| **Each halt** (June budget and Plan, a campaign, a major draw) | `python tools/gemini_pack.py halt YYYY --month YYYY-MM` | the halt summary (why, strain, food, Food Corporation, open bills) and card; the months so far; the flags, new ones marked; the year so far | delta only: situation, new or altered events, decisions due, new flags, questions, a `steer-delta` YAML block |
| **Year close**, after the run review | `python tools/gemini_pack.py close YYYY` | the year against the years before; the annual table; the run review; the chronology; the flags; the year in detail | polish notes and canon choices (C1, C2) on this year; anomalies for the builds file. No next-year storyline |

**Options with recommendations:** after the build session Claude writes `collab/core-v3/gemini/options-YYYY.md` (the new levers and
defaults, what each did in the look-ahead, and Claude's recommendation); the open pack includes it as section 7A (user, 2026-12-07).

**Gemini's questions are answered in the next pack** (user, 2026-12-07): every question in Gemini's "Questions for the engines" gets an
answer, with the engine's figures where available, in the next pack's options file (`options-YYYY-MM.md` for a halt, `options-YYYY.md`
for the open pack), first under "Answers to Gemini's questions". A question the data cannot answer yet is said so, with when it will be.
Halt packs include `options-YYYY-MM.md` (Claude's options and recommendation for the halt) as section 5. The close pack includes
`options-YYYY-12.md` as section 6A: the answers to the last halt's questions, and any decision the review raised (next-year
openings wait for the open pack). A planned stop that is not an engine halt (1964: the November Food Zone check) gets a halt pack too.

**Gemini's numbers are never engine numbers** (user, 2026-12-07: "wire the real wages and jobs into this instead of inventing numbers
out of the air"). A figure in Gemini's design (a share of households under a threshold, a yield) is replaced by the engine's own count,
and a build that needs one takes it from the engine's wages, jobs and incomes, calibrated on collected data.

**Gemini's questions are a review.** In 1964 they found two pack labelling faults and the automatic Bank Rate cut. Trace each question
to its cause before answering it; a fault found that way goes to the review or the builds file. Classify each one (bug, engine fault, or
policy decision with its lever).

Each pack ends with its reply format (open: storyline, events, Acts and decisions, flags, questions; halt: delta only; close: canon and
polish only). A halt answer's `steer-delta` block maps straight onto `adopt_flag`, `set_param`, `pinned_bill` and `news` steer items. Tell the user the pack's
path and which files to attach (as for `collab/core-v3/gemini/HANDOVER-1964.md`). Packs are regenerated, not edited.

**The user saves Gemini's answers in `gemini-narrative/`**: `YYYY-pre-resp.md` (before the builds), `YYYY-open-resp.md`,
`YYYY-halt-MM-resp.md`, `YYYY-close-resp.md`. Commit each answer as it comes in. Gemini's answers are inputs, not canon.

## Mapping an answer to the engines (Claude)
Write `collab/YYYY-gemini-map.md`: one row per Gemini item.

| # | Gemini item | Check | Route | Status |
|---|---|---|---|---|
| G1 | an event, an Act, a decision, a flag answer | canon (`state/decisions.md`, storylines, earlier pages), the law in force, the real record (`research/real/YYYY.md`), the levers | `set_param` / `pinned_bill` (effects) / shock (politics event) / `news` / `force` / `forbid` / `declined` / budget pin / paper only / builds file | proposed / approved / in steer / took (month) / dropped (why) |

- Routes are the ones in [SKILL.md](SKILL.md) "How an answer reaches the engines" and [levers-and-links.md](levers-and-links.md); levers by
  `tools/v3_levers.py`.
- **A real event** Gemini cites is taken as given (user, 2026-12-07: Gemini does the real-world events; no separate research run). A
  date Gemini marks unsure goes back to Gemini in the next pack. A `researcher` runs only to collect data.
- **Contradictions with canon** (a dead person, an Act already passed, a decision the user took) are sent back to the user with the
  conflict; never silently fixed in either direction.
- **What the engines cannot express** goes to `collab/BUILDS-BEFORE-<YYYY+1>.md`, and the item is taken on paper or with a later date (the
  no-builds-during-the-year rule stands).
- **Size:** Gemini's "effect wanted" gives a direction; Claude chooses the shock or lever size from the engine's own scale and says so.

## Where it changes the cycle
- **Phase 1 (kickoff):** after the builds, the open pack goes to the user; the kickoff ensemble runs on the draft steer. Gemini's open answer
  comes back before the proposal.
- **Phase 2 (proposal):** skill year-proposal builds its decisions from the Gemini map: each Gemini Act or decision becomes a lettered
  decision (Gemini's option first, labelled "Gemini"; Claude's alternative if the data argue for one; the recommendation), with the route.
  Gemini's storyline is summarised in "The shape of the year" and credited. Engine flags (A27) are decisions too.
- **Phase 4 (halts):** at each halt Claude runs `tools/audit_year_levers.py YYYY --run RUN` for the coming months (any OPEN row goes into the options
  file), writes the card, then the halt pack; the user feeds Gemini and brings back its answer; Claude maps
  it, writes the card's final options, and the user answers as before.
- **Phase 4 end (review):** skill run-review is Claude's (engine faults and figures); then the close pack. Gemini's reading of the year
  feeds the year page's prose and the next year's storylines; the run review's findings stay Claude's.
- **Phase 7 (approval):** the storylines file takes Gemini's storyline lines for the year (as approved); the next year's open pack follows
  the build session.
