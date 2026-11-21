---
name: bill-paper
description: Write the text of a real-looking Bill or Act of the Kingdom of Kerala (a Haiku `bill-drafter` writes it from Claude's brief), only for Acts with tangible effects whose contents the user settled at a halt; never for title-only routine Acts. Use when a halt settles a bill's contents, when such a bill is introduced or passed, or when the user asks for the text of a Bill or Act.
argument-hint: <bill or act, e.g. "Agricultural Income Tax (Amendment) Act 1959"> [bill|act]
---

# Bill and Act papers

The user wants the Kingdom's impactful legislation to exist as documents: the Bill as introduced, and the Act as assented. They should read
like real 1950s statutes, with nothing of the machinery behind them (user, 2026-11-20).

## Which bills get a paper
Only a bill or Act with tangible effects, whose contents were settled at a halt or in a proposal. That means one of:
- a catalogue entry with D28 effects;
- a pinned bill with effects;
- a routine bill given effects at a halt.

Routine Acts that stay title-only get no paper. A defeated or withdrawn bill keeps its Bill paper, marked as lapsed in the page's front matter.

## The brief (Claude writes it; the drafter sees only this)
Gather from canon, never from the engine's internals:
1. **Identity.**
   - The title: "The Kerala ... Act, 1959"; the Bill's title is "... Bill, 1959".
   - The Bill number (the Assembly's, if the pages give one) or the Act number ("Act 2 of 1959").
   - The dates: introduced, passed by each House, assent, commencement.
   - The minister in charge and the portfolio.
2. **Contents**, as the user settled them, in plain words:
   - scope and definitions;
   - rates and sums;
   - who pays or benefits, and exemptions;
   - the authority that administers it, and appeals;
   - penalties;
   - rule-making powers;
   - repeals or amendments of earlier Acts (by name and number from the timeline);
   - commencement.
3. **Money.** Its cost or yield for the Financial Memorandum (in rupees, in the year's terms, from the halt card or the budget). Whether it
   is a money bill (Constitution Art. 67: taxes, the Consolidated Fund, borrowing, audit; the Speaker certifies it).
4. **Form.**
   - **Bill:** the Bill number and the long title. Then the Statement of Objects and Reasons, signed by the minister. Then the Financial
     Memorandum and a Memorandum regarding delegated legislation. Then the clauses. A money bill also carries the Speaker's certificate.
   - **Act:** the Act number, the long title and the date of assent. Then the enacting formula (below), the sections and any Schedule.
     "Assented to by the Maharaja on ..." appears under the title.
   - **The enacting formula** (approved by the user 2026-11-21): "BE it enacted by the Maharaja and Parliament of Kerala in the
     <ordinal> year of the Constitution as follows:—". The year of the Constitution runs from 25 July (adopted 25 July 1951): 25 July 1959
     to 24 July 1960 is the ninth, so an Act assented before 25 July takes the previous ordinal (Act 2 of 1959, 2 March: "eighth").
   - **Rates the halt settled only as a step** (no figure): write the step in legal form (e.g. "at the rate specified for the next
     higher slab"), never an invented figure.
   - The Constitution says Acts are enacted in Malayalam and English, the Malayalam prevailing (Article 143, by analogy for Acts). The paper is
     the authorised English text; say so in a one-line note under the title.
   - Money: "Rs", lakh and crore as the pages use them. Dates in English, with the Malayalam Era only where the timeline gives it.
5. **Path:** `wiki/acts/texts/<slug>-bill.md` or `<slug>-act.md`, with front matter (title, type: act-text, date, status: alternate, related:
   the Act's wiki page). The drafter writes the body; Claude adds or checks the front matter.

## Steps
1. Write the brief (it is the drafter's whole input, under 600 words). Spawn `bill-drafter` (Haiku; counts against the Haiku cap).
2. **Review** what it wrote:
   - meta words (engine, model, simulation, parameter, lever, run, seed, steer, user, Claude): none;
   - every figure, date, name and number matches the brief;
   - the Act number and dates match the timeline;
   - the style is legislative, with no narrative.

   Fix small things yourself. Send it back once for a large miss.
3. Link it from the Act's wiki page (a "Text" line) and from the chronology line in `_year.md` that records the assent (month pages for years before 1960).
4. Commit with the year's pages.

## Notes
- A paper is canon text: write it only after the user has settled the contents, and treat a later change as an amendment, not an edit.
- The engine's effect is only as fine as its lever (e.g. a uniform tax step). The paper states the law as settled, and the year's notes
  record any gap, never the paper itself (until the taxation engine, Q9 in `collab/pilot/1959-builds-queue.md`).
