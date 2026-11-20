---
name: year-proposal
description: Write a year's proposal part 1 for the user in timeline/YYYY/_year.md — read the kickoff and preview ensembles, the real-world file and open storylines, and set out the shape of the year, what the ensembles show, each decision point with options, evidence and a recommendation, premises carried forward, engine faults found, scheduled events, and what happens after approval. Use in phase 2 of the year cycle (skill simulate), or to write a mid-year decision for the user.
argument-hint: <year>
---

# The year proposal

The user decides canon from this page, so it must be short to scan, honest about the evidence, and complete: anything
not decided here gets decided by an engine draw. Models: the proposals in `timeline/1952/_year.md` and
`timeline/1953/_year.md`. House style: `canon/style-guide.md`.

## Inputs
- The kickoff ensemble (`sim/runs/kickoff-YYYY-sYYYY`) for indicator bands.
- The preview (`sim/runs/_pYYYY_preview`, from `gate_c`) for:
  - the government agent's choices and their frequencies;
  - the budget path;
  - the senate;
  - the next general election (seat bands, the probability of a majority).
- `python -m kerala_sim.world propose YYYY` for the generated section.
- `research/real/YYYY.md`: its correlation table and open questions.
- Open storylines (`state/storylines.md`), the world-state "State at 1 January", user directions in `state/decisions.md`
  and `canon/long-range-outline.md`.
- Menus whose draws fall due this year (the negotiations engine) and scheduled news.

## Sections (letter them; the user answers by letter and option)
1. **Header:** written by and when; the approval line, filled in later.
2. **The shape of the year:** home and outside, about 8 lines.
3. **Where the evidence comes from:**
   - the run ids and seeds;
   - the steering-file draft;
   - the status of the real-world file.
4. **A. What the ensembles show (not canon).** Bands, not single seeds:
   - approval;
   - vote intention;
   - prices;
   - reserves;
   - the budget;
   - risks with their probabilities;
   - the agent's likely choices.
   Flag results that look wrong as method faults (section G), not as findings.
5. **B, C, D, …: decisions.** For each:
   - the question;
   - options (a), (b), (c), each with its evidence (an ensemble number, a real precedent, a source);
   - **Recommended:** the option and its reason in one line;
   - what the engine does with each option (pin, menu, shock, build).
   Group them by domain: plan and economy, food and money, language and the border, foreign menus, sport and culture.
6. **Premises and open points** carried from earlier years.
7. **G. Engine faults found while preparing it** (method, not canon). Say what was fixed, as logged assumptions with
   their ids, and what still needs a build.
8. **H. Scheduled events that need no decision.**
9. **I. After approval:** the steering file, the builds (task id), the fact-check, the month run.

## Rules
- Never present an ensemble's single seed as what will happen; give bands and probabilities.
- A real fact cited before the fact-check is marked as pending it.
- Every ◆ (alternate) event or policy needs a cause the reader can follow.
- Keep each decision answerable in one word ("B1 (a)"). Offer "approve as recommended" for the whole page.
- When the user answers:
  - copy the decisions into `state/decisions.md`;
  - set the steering file's `proposals`, `pins` and `decisions`, with `status: approved`;
  - add the approval line to the header.
- **Mid-year decisions** (an election, a crisis, the run's own proposals) use the same form in a short section of
  `_year.md`. Stop for the user.
