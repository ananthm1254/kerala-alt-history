# Quirks found in the Core v3 trial
- Subagents cannot write report files (the Write tool refuses "report" files from subagents): the worker returns its report as
  text and the lead writes REPORT.md.
- The worker's TIMELOG stamps ran ahead of the system clock (stage 4 END 02:15 written at 02:07). Use `date` for every stamp; for
  real durations use the agent's duration_ms.
- Gemini in the built-in browser: shared pages need a JS wait (~4 s) before innerText fills; display equations survive only in
  KaTeX `annotation` elements; CSV answers are in `pre` blocks, each duplicated (take every other one).
