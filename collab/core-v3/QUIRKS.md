# Quirks found in the Core v3 trial
- Subagents cannot write report files (the Write tool refuses "report" files from subagents): the worker returns its report as
  text and the lead writes REPORT.md.
- The worker's TIMELOG stamps ran ahead of the system clock (stage 4 END 02:15 written at 02:07). Use `date` for every stamp; for
  real durations use the agent's duration_ms.
- Gemini in the built-in browser: shared pages need a JS wait (~4 s) before innerText fills; display equations survive only in
  KaTeX `annotation` elements; CSV answers are in `pre` blocks, each duplicated (take every other one).
- 2026-11-22 night: the user was on Remote Control and could not approve computer use (the Gemini desktop app) or sign in to Gemini
  in the browser pane. Overnight the rebuild uses the fallback (Sonnet `researcher` for data, the lead for design). Gemini
  (Hydrogen for data, Neon for design, both at medium) resumes when the user is at the machine and signs in.
