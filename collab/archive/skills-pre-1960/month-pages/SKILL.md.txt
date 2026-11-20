---
name: month-pages
description: Turn a reviewed steering run into the twelve draft month pages timeline/YYYY/01–12 — digests, a writers' brief with the fixed points (Act titles, names, figures, canon decisions), writer subagents, and a review for meta phrasing, hidden items, the dead, missing events, figures against the run, and front matter. Use in phase 5 of the year cycle (skill simulate) or to redraft a month after a rerun.
argument-hint: <year>
---

# Month pages from a run

The run is the authority for simulated items; the fact-checked `research/real/YYYY.md` is the authority for real ones.
The writer adds prose, not facts. Models: `timeline/1952/07.md` and `11.md`, and the 1953 months; brief model
`collab/scratch/1953-months/BRIEF.md`.

## Steps
1. **Skeletons:** `python tools/month_plan.py YYYY-MM` for each month, if missing.
2. **Digests:** `python tools/month_digest.py RUN` → `collab/scratch/YYYY-months/YYYY-MM.md`. These cover events,
   government decisions, draws, proposals and key indicators, with hidden items left out. Add any lists the writers
   need, such as the Senate roster.
3. **The brief** (`collab/scratch/YYYY-months/BRIEF.md`). Sources, and only these:
   - the digests;
   - approved canon (`_year.md` and the steering file);
   - the real-world file;
   - the discrete event runs.

   Fixed points are Claude's decisions, written down so writers don't invent:
   - **Act short titles** for catalogue labels (e.g. "Panchayat code …" → [[Kerala Panchayats Act 1953]]) and the year's
     Act count;
   - **names:** people come only from the run, the registry, approved canon and the research file;
   - **numbers** that must match (the budget line, plan outlays, election results);
   - the **user's decisions**, as facts of the world, not as "the user decided";
   - what the real-world items' fates are (void, news only, kept);
   - hidden items never appear;
   - unsure details are left out and listed as open points.
4. **Writers:** `writer` subagents, each with a block of months (about 4 months each, or 12 for a quiet year).
   - Brief them to stop and report at about 150k tokens.
   - Reply format: the months written and the open points, in under 30 lines.
   - Every simulated item is cited `(S: RUN, Mon)`. Use `(R)` only for `[S]` lines in the real-world file.
5. **Review** (Claude):
   - **Run `python tools/page_lint.py YYYY` first** (T-0107): it does the mechanical greps below (meta phrases, hidden terms,
     the dead, front matter, `(S: run, Mon)` figures, wikilinks) and only reports; read its findings, then do the judgement items.
   - **Meta phrasing** in the body: "the run", "the digest", "the engine", "the government agent", "the user". These
     belong only under Draws and decisions.
   - **Hidden items**: grep for covert, CIA, KGB, Soviet funds and similar.
   - **The dead**: no registry `died` name after the death; Assembly members dead before the year must not appear.
   - **Missing events**: each death has its by-election in the right month, each proposal and draw appears in its
     month, and nothing is announced as "set for August" and then never happens.
   - **Timing**: a decision month is not an introduction month (check the bill history).
   - **Figures**: numbers checked against the digest and indicators (approval, prices, subsidies, the Fund, Acts,
     banks).
   - **Front matter**: parse every page's YAML. Set `status: draft`, `sim_runs`, `real_sources`, `decisions` and
     `storylines`.
   - **Links**: titles agree with the wiki pages and the brief's Act titles.

   Fix inline; re-brief a writer only for a whole month.
6. **Commit** ("YYYY month pages drafted (01–12, status draft) from RUN …").

## Notes
- The approval wording comes later (skill year-approve): pages say "a proposal for the user" until then.
- The batch overview and "Decisions for you" in `_year.md` are Claude's own, written after the review (skill simulate,
  phase 6).
