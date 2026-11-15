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
