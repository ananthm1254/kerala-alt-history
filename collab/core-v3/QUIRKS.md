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
- Only the OneDrive venv (C:/Users/anant/kerala-alt-history/.venv/Scripts/python.exe) has yaml, scipy and pytest; the kerala-video venv lacks pytest. Run from the worktree's sim/ with PYTHONPATH=. (core_v3_out/sens.py needs it) and check kerala_sim.__file__ points into kerala-oc.
- A throwaway bit-identity worktree needs its own sim/core_v3_out/*.pkl copied in and its own cwd (sim/); a background subshell with cd keeps the next command in the old directory.
- A YAML note with inner double quotes breaks the whole lever file (every test fails with a parse error): no quotes inside notes appended by json.dumps.
- The Hydrogen towns file counts Cochin as a Corporation row (277,723) PLUS its constituent units: drop the Corporation row or Cochin is counted twice. The world state's taluk populations are 9 to 29 percent above the 1961 file by division, so mixing state populations with file urban counts distorts ranks (Kozhikode overtakes Kochi): scale file counts by one kingdom-wide factor.
- A softmax with a stay-put option saturates: when the destination sum is much larger than 1 the stay cost has no effect (sign errors hide as a flat result); fit it where the leave share is well below 1.
- Run the full test suite in parallel: `pytest -q -n 12 tests -k core_v3` (pytest-xdist, OneDrive venv; about 90 s against many minutes serially; user 2026-11-23).
- A v3 lever with a static `value` and no dated change is not mirrored to Rust by the bridge's `set` rule unless it differs from the Rust default (V3-384, from 2026-12-06; before that, never). When a build adds a Rust lever with a v3 twin, check `revenue_lines` or the Rust output shows its effect in a real run, not only in a Rust unit test.
- Local bodies v1 (`lb.on` without `lb.v2_on`, `local.rs` FUNCS) names a good `construction_utilities` that is not in the catalogue; `cfg.good_id` drops it silently, so v1's roads, water and markets money buys only bricks, timber, power and retail. v2 reads the functions from `local_bodies.toml` with `civil_infra_works` (V3-477). Check good ids in any hard-coded list against `goods.toml`.
- In standalone Rust tests the central purchase vector is empty when `local::step` runs (the Plan envelope is added later in the tick), so the local carve-out shows 0 there; in mode 2 the bridge's purchases fill it.
