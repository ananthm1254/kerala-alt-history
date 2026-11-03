---
name: year-research
description: Research what really happened in a year (world, India, Ceylon, the neighbours, and real Kerala — Travancore-Cochin, Malabar, South Canara) into research/real/YYYY.md with sources, the correlation table that decides each real event's fate in the alternate Kingdom of Kerala, and the fact-check handoff. Use at a year's kickoff (skill simulate, phase 1) or when a real fact for a year is missing or doubtful.
argument-hint: <year>
---

# Real-world research for a year

The real world is the baseline the alternate history bends. A wrong real fact poisons every page that cites it, so
this step is slow on purpose. Guides: `research/real/LOOKUP.md` (sources by domain and era), `research/real/_template.md`,
and the approved examples `research/real/1952.md` and `1953.md`.

## Who does it
- A **`researcher`** subagent (Sonnet) writes the file; give it the brief below. Don't hand Gemini prompts to the user.
- Gemini research docs, when the user supplies them, go through a Haiku `scout` that condenses them into
  `research/gemini/`. Claude reads the condensed file.
- The **`fact-checker`** subagent checks the file after the proposal is approved (skill simulate, phase 3). It opens
  pages and does not trust search snippets. Its corrections are written into the file, which then gets
  `status: fact-checked`.

## The file
1. Front matter: `status: skeleton → researched → fact-checked`, with a dated note of what was checked and how.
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
- No real fact goes into a month page before the fact-check, except under "pending fact-check" in the proposal.
