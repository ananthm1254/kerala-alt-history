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
- Line endings are mixed across the branch: ASSUMPTIONS.md, core_v3.yaml, tick.py and most new core files are CRLF; the other collab
  notes are LF. Patch with the scratchpad's byte-safe `bpatch.py` (tries the text as given, then with CRLF), never `sed -i`; append to
  core_v3.yaml with `append_levers.py` (CRLF and a duplicate check). Check `git diff --stat` after every write for whole-file flips.
- Python on this machine takes Windows paths (`C:/...`); a `/c/...` path from Git Bash fails inside Python (the V3-69 append).
- Large YAML or Markdown blocks in a bash heredoc break on quotes: write the block with the Write tool to the scratchpad, then append it.
- A throwaway worktree for a bit-identity check has no `sim/core_v3_out/*.pkl` (not committed): copy them in before running.
- `sim.state` is a slots dataclass: `vars()` fails on it; use `dataclasses.fields` or the known attributes.
