# 1958 pilot log (skill simulate-pilot)

## Session A: phases 1-2 (started 2026-11-15)
- Model: Sonnet 5.5 with the `advisor` tool present (check passed).
- Phase 1 done inline: steer/1958.yaml (draft, autonomous), skeletons (month_plan), kickoff ensemble (30 seeds, 0 halted),
  research/real/1958.md written inline from Wikipedia API extracts, the Economic Survey App. Table 1.1 and the Central Bank of
  Ceylon 1958 report (status: researched, not fact-checked; gaps listed in its front matter).
- Open items found at the start: the one-owner-per-number build and the real-death-dates task from "Gaps (method)" in the
  State at 1 January 1958 have no task file yet; the kickoff ran without them (they are raised in the proposal, section G).
- Kickoff band finding (method flag): ensemble bands are very narrow (e.g. rice stock identical across seeds; approval 30.6-32.5;
  cpi_yoy 3.2% in all seeds in December): check in section G whether seed variation reaches those engines.
- Advisor calls: (none yet)
- Spawns: none yet.
- Deviations: none yet.

### Advisor call 1 (phase 2, before the proposal) — changed: a different decision structure
- Outcome: (1) checked Vaikom by-election: queued in the approved World (`actors.byel`), so not a fault; the Education appointment cannot be verified
  from the kickoff output, left to the run review; (2) added the carried approved items the first draft missed (Foreign Investment Act pin,
  Panchayats Act amendment month, Delimitation Commission, the budget and the general sales tax fork); (3) dropped the NSS-Church front as its own decision and
  the firings and poisoning as decisions (now risks in A); (4) Second Plan shape left to the August working session; (5) real death dates became a build, not a
  canon decision; (6) wrote the sequencing note and warning on reserves bands; (7) fixed the research file (Burma line, January line, gap, Folidol).
- Advice conflicts with evidence: none.
- Preview `_p1958_preview_e` (1961 election entry) gave the 1961 band; first preview's summary has no election.

## Session A, continued: approval recorded (2026-11-15)
- The user answered "Approve as recommended". Steer approved, decisions logged (state/decisions.md), year page approval line set, task notes T-0128..T-0130 written (commit d36aa9a3).
- Spawns: 1 fact-checker (research/real/1958.md), running in the background at this point. Its corrections are applied by hand afterwards (the agent has no write tools).
- Advisor calls so far: 1 of 4. Next: call 2 before any engine-logic build (T-0130 certainly; T-0128 probably).
- Phases 3-4 (builds, run, review) go to session B, fresh, on branch pilot/1958-<name> from main.

- User instruction (2026-11-15): do the builds inside this one session, never in a separate worker agent. T-0128..T-0130 are built inline; no Sonnet, Antigravity or opencode workers. Only spawn: the fact-checker.
- Fact-check done: corrections applied by Claude (status fact-checked). Unverified by the agent but read by Claude via pypdf: India NNP, Ceylon 1958 per-head figures. Ceylon CPI average still unread.

## Session B: phases 3-4 (started 2026-11-15, Sonnet 5.5, advisor present)
- Branch: one branch `pilot/1958-builds` for all three builds (the task notes name one branch each: deviation, logged on advisor's advice).
- Advisor call 2 (phase 3, before T-0128): changed the design: switch year `one_owner_from: 1958` (replay of 1952-57 bit for bit); reserves synced from the RBK sheet each January; price level linked at rates; current account and budget balance owner = accounts, budget-balance gap to be split first; T-0129 and T-0130 need no second call 2 unless the government budget computation changes (it did not: budget/plan pins were left for the working sessions).
- Build facts: econ's own reserves fed only import cover and the crisis hazard (not prices or interest); the price link rescales all prices by one factor in production.step.
- Open from T-0128: the budget balance gap (-2.3% vs -0.97%) is not split into definition and substance; in-year inflation is the previous December's rate (weak).
- Spawns this session: none.
- Builds committed on branch pilot/1958-builds (5fd0dc12); full tests 1365 passed. First steering run `world-1958-01_1958-12-steer-s1958` halted at 1958-06 (stop_at budget) in 11 s, no other halt before it. June stop marked accepted in steer/1958.yaml (G1 (a), engine budget). The halted folder could not be archived (mv: "Device or resource busy", likely OneDrive); still `runs/world-1958-01_1958-12-steer-s1958`, needs archiving as `_archive_world-1958-steer-s1958-r1` before the rerun.
- User instruction (2026-11-15): the steering run and its review go to a new session (session C, hand-off from this one). The August Planning Board stop (G2) needs the user: report there.

## Session C: phase 4, steering run and review (2026-11-15, Sonnet 5.5, advisor present)
- Found on arrival: r1 (June halt) and r2 (August halt) already archived and a full provisional run in place (August Planning Board stop passed with `accepted: "PROVISIONAL ..."` in steer/1958.yaml). Taken as step 1 done.
- Review: `collab/pilot/1958-run-review.md` (checks, 10 findings, triage). Method fault: pinned bills never reached when the session's drawn sittings end before the pinned month (Foreign Investment Act passed in July not March; Panchayats pending at year end). Fixed as A-LG-P3 (`Legislature._pin_reached`), test added; archive r3, rerun clean: FIA assent 18 Feb, Panchayats assent 17 Nov.
- Spawns: none. Deviations: none (no workers, Antigravity or opencode).
- Open: price hump June-Sept (India WPI driver, deterministic), defeats on bills (canon carry-on), budget-balance gap and in-year inflation (T-0128), `world check` office-dead rule skipped (reads keys offices.yaml lacks).
- Advisor call 3 (phase 4, after the hunt): changed: held the commit until the full tests end; asked for the World-registry check of A. J. John's link (done: closed 1958-01), the FIA title garble and the review.md rows (triaged F11-F13). Advisor calls so far: 3 of 4. Archives: r1, r2 were already there on arrival; r3 = the first full run (broken pins), archived before the fix-run.

## Session D: the Planning Board working session (G2) and the rerun (2026-11-15, Opus 5.5 at the user's request; an earlier Sonnet attempt was stopped)
- **The session was held inline with the user**, in collab/pilot/1958-planning-board-session.md.
  1. The Board reviewed the First Plan, at the user's request: targets against outcomes, and what was done outside the plan.
  2. The user put five proposals, and the Board assessed them with targets and rejections.
  3. Three size options were offered. The user chose **(c) Big push**, financed as **core + reserve**, the rest as recommended.
  4. The user added **coastal urban centres, one per division: Trivandrum, Cochin, Calicut, Mangalore**.
  
  The Second Plan is **Rs 19,200 lakh** (core 15,700, reserve 3,500), 1958-08..1963-07, adopted December 1958.
- **Engine fact found:** the engine had no Second Plan. The First Plan's shares simply carried on after July 1958.
- **Build T-0132 (A-J3j):** steer `plans` and `Government._steer_plan`. Test: tests/test_second_plan.py (4 tests).
- **Recorded:** steer/1958.yaml (planning-board `accepted`, `plans: second`, proposal and decision rows), state/decisions.md (G2, with F3, F4 and G1).
- **Run:** r4 = the provisional run, archived (copy, diff, delete). Rerun r5 is identical to r4 except December's Plan Frame event. Review clean (collab/pilot/1958-run-review.md).
- **Spawns:** none. **Advisor calls:** none this session (still 3 of 4; the 4th is for phase 6).
- **Deviations:**
  - the session was held inline, not in a separate session;
  - I logged F3, F4 and G1 in decisions.md now rather than at the batch.
- **Next:** phase 5, month pages (not started).

## Session E: phase 5, month pages (2026-11-15)
- All twelve pages (timeline/1958/01-12.md, status draft) written inline by the pilot session, no writer agents (user instruction). Digests regenerated from rerun r5; fixed points in collab/scratch/1958-months/BRIEF.md.
- page_lint: 0 meta, hidden, dead, front-matter or figure findings. Commit cda697d7.
- Advisor calls: none (still 3 of 4; the 4th is for phase 6). Spawns: none.
- Next: phase 6 (year-annual, the batch overview and Decisions for you in _year.md, advisor call 4).

## Session F: phase 6, annual, wiki and the batch (2026-11-15, Sonnet 5.5, advisor present)
- Annual engines and neighbours filled in `_year.md` (India 298.1 / 1,288.7 for 1958-59 and Ceylon Rs 574 from research/real/1958.md; the 1957 Ceylon figure corrected to 557 in a note). Wiki pages written inline: Second Plan, Foreign Investment Act 1958, Teachers (Service Code) Act 1958, Panchayats (Amendment) Act 1958, 1958 Vaikom by-election, Delimitation Commission (1958). Batch section with three decisions.
- Advisor call 4 (phase 6, before "Decisions for you") - changed: (1) the first wiki drafts had meta phrasing (engine, seeds, pin, session dates) and were rewritten in-world; I had skipped the skill's review step; (2) added the Delimitation Commission page and checked the Land Reforms Commission (narrated in February); (3) trimmed the decisions to three real forks (pages, growth below population growth, the Vizhinjam Rs 50 lakh) and moved the budget-balance split and wiki gaps to "open for 1959"; (4) added the 1959 deficit-against-floor note. Advisor calls for the year: 4 of 4.
- Spawns: none. Deviations: none.
- Anomaly the advisor-less steps could have missed: wiki drafts' meta phrasing (caught by call 4, not by a checklist: add a grep to the phase-6 routine).
- Not written: KIDC and Family Planning Board pages (1957 gaps), a Land Reforms Commission page.
- Next: user answers the batch; session G = phase 7 (year-approve).

## Session G: phase 7, approval (2026-11-15, Sonnet 5.5)
- User answered "Approve as recommended" to decisions 1-3. Done per skill year-approve: decisions.md, twelve pages approved, year page, `world approve` (world_approved), no by-election seating needed (Vaikom held inside the World), indicators (12 rows), registries (Education minister, football records, Ceylon relief), storylines, State at 1 January 1959. Tests 1370 passed. Commit 1ef08ad2 on pilot/1958-builds (pushed, not merged to main).
- Advisor calls: none (4 of 4 overall). Spawns: the one fact-checker only. Deviations: none.
- Slips to note for the method: Python/Edit/sed rewrites flipped line endings three times (world-state.md, _year.md, offices.yaml); `git show` in this shell strips CRs, so restore from `git cat-file blob` in Python; a hand-rolled insert broke offices.yaml indentation (caught by a YAML load).

## Comparison with 1957 (standing method), for the user
- Spawns: 1 (fact-checker) against several workers in 1957. Advisor calls: 4. Rework: reruns r1-r5 (r3 a pin fault found in review, r5 for the Second Plan, which was a user decision, not a fault).
- Anomalies: the pin fault was caught by run-review; the wiki meta phrasing was caught only by advisor call 4 (the checklist lacked a grep).
- Not measured here: usage and time per phase (run explain-usage if wanted). Page quality: month pages passed page_lint with 0 findings.
- Things that went wrong: line-ending flips, the YAML insert, the first wiki drafts. The user decides whether the pilot replaces, merges into or is dropped from skill `simulate`.
