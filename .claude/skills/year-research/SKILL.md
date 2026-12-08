---
name: year-research
description: Research what really happened in a year (world, India, Ceylon, the neighbours, and real Kerala — Travancore-Cochin, Malabar, South Canara) into research/real/YYYY.md with sources, the correlation table that decides each real event's fate in the alternate Kingdom of Kerala, and the fact-check handoff. Use at a year's kickoff (skill simulate, phase 1) or when a real fact for a year is missing or doubtful.
argument-hint: <year>
---

# Real-world research for a year

**From 1964 this skill is used only for data collection** (user, 2026-12-07: "Real world events can be done by gemini there is no need
to run any separate one, run one only if needed for data collection"). Gemini's open and halt answers carry the year's real events,
and the Gemini map takes them as given. Run a `researcher` only for a series, price or comparator the engines or pages need. Gemini's
dates marked unsure are put back to Gemini in the next pack.
**Claude's own part is the numeric comparator rows only:** India's NNP per head, Maddison PPP GDP per head, IMD rainfall, UN WPP vital rates
(and the same series for the other comparators). Do not repeat Gemini's research of events and diplomacy. The month-by-month and correlation
sections below apply to years up to 1963.

The real world is the baseline the alternate history bends. A wrong real fact poisons every page that cites it, so
this step is slow on purpose. Guides: `research/real/LOOKUP.md` (sources by domain and era), `research/real/_template.md`,
and the approved examples `research/real/1952.md`, `1953.md` and `1959.md`. Unchanged by the 1959 halt method, except that a real
event a halt may need (a neighbour's crisis, a commodity price, a death abroad that calls for condolence) is flagged in the open questions
with its month, so the halt card can use it.

## Who does it
- A **`researcher`** subagent (Sonnet) writes the file; give it the brief below. Don't hand Gemini prompts to the user.
- Gemini research docs, when the user supplies them, go through a Haiku `scout` that condenses them into
  `research/gemini/`. Claude reads the condensed file.
- **No separate fact-check pass** (user, 2026-11-21: it was a wasteful redo of the research). The researcher opens pages for
  anything a decision may rest on and tags the rest honestly; Claude checks a doubtful fact on the spot when a decision needs it.

## The file
1. Front matter: `status: skeleton → researched`, with a dated note of what was checked and how.
2. Month by month: world, India, Ceylon and Pakistan, Burma and Siam (rice), the Commonwealth, the Cold War, sport and
   culture. For **real Kerala**: Travancore-Cochin politics, Malabar district and South Canara under Madras, prices,
   harvests, strikes, films, deaths of notable people.
3. Each line carries a tag and a source URL:
   - `[S]`: stated by the source;
   - `[?]`: weak or unconfirmed;
   - `[W]`: guidance only.

   Dates are given as precisely as the source allows; where sources differ, say so.
4. **Annual comparators** for the year page's "Progress against neighbours" table: India's and Ceylon's income per
   head, literacy, death rate and infant mortality.
   - Take every year from **one named series**, citing the table (e.g. Economic Survey 1999–2000, App. Table 1.1,
     base 1980–81).
   - Note the fiscal year (India's runs April–March).
5. **Correlation table:** for every real event that touches Kerala, its fate in this world. Each event is one of:
   - kept (R);
   - altered (◇), with how;
   - void: it cannot happen in a sovereign Kingdom (examples: the Travancore-Cochin ministry falls, Rajaji's ministry
     for Malabar);
   - becomes news only: India is a neighbour.

   Name the approved premise or decision behind each fate.

   **`Depends on` column (D17 W5, from the 1957 table on).** The table gains a last column, `Depends on`, for the
   events of tier 1 countries (India by state, Ceylon, Pakistan and Bangladesh, the Gulf, Britain to about 1970) and
   any event that touches a channel of D17 section 4.4 (India's balance of payments and reserves, a commodity price
   Kerala moves, a labour market Kerala sends to). Leave it blank for everything else: blank means the event replays
   as recorded (A-WD8), and most rows should be blank. Fill it only where Kerala has a **named** way to change the
   event. Use the grammar of `sim/kerala_sim/world/fate.py`, terms joined by ` & `:
   - `level(india.reserves_cover_weeks < N)`: a world variable, record plus delta, against a threshold you can source;
   - `margin(india.election.lead_seats, M, seats)`: an election or vote and its **real** margin (seats beyond the
     majority line, or points of a runoff), with the figure and its source;
   - `person(Name; Office)`: a Kerala-born person (listed in `twin_persons.csv`) holds the office;
   - `event(ID)`: another row of `sim/data/world/event.csv` happened as recorded.

   Rules: never write a number you cannot source; where the threshold or the margin is not in hand write
   `gap:short_name` (for example `margin(india.election.lead_seats, gap:coalition_count_1998, seats)`) and list it
   under open questions. Each filled row gets a source and a one-line why in `sim/data/world/event_depends.csv`
   (the place to edit; then run `python -I sim/data/build_world_event.py`), and `fate.validate` must return no
   errors (`pytest sim/tests/test_d17_w5_fate.py`). A new variable needs an entry in `fate.VARS` with its unit, the
   chain of causes from Kerala, and the source of its record. The fate engine only reports would-be forks
   (`worldfate.month`, shadow); a fork becomes a proposal for the user (D17 4.5), never an edit.
6. **Open questions** for the proposal: real events whose fate needs the user (they become proposal items).

## Brief for the researcher (adapt)
- **Scope:** the year, the sections above, the previous year's file as the model.
- **Rules:**
  - real facts only, each with a source;
  - mark anything unconfirmed `[?]`; never fill a gap from memory;
  - no alternate-history content.
- **Budget:** stop and report at about 120k tokens. Read in chunks, not whole PDFs.
- **Output:** `research/real/YYYY.md` with `status: researched`. Reply in under 30 lines: what is weak, and what needs
  a decision.

## After
- Claude reads the file and flags any fact that would change a decision.
- The proposal (skill year-proposal) cites it by section.
- Facts tagged `[?]` are written as uncertain on pages, or checked first if a page leans on them.
