# Troubleshooting and quirks (Core v3 and the year cycle)

The full list of code oddities is `collab/core-v3/QUIRKS.md`; this page has the ones that cost time.

## Files
- **CRLF and mixed line endings.** `sim/policy/params/core_v3.yaml` is CRLF; `collab/core-v3/ASSUMPTIONS.md` has mixed endings. `sed -i`
  and Python text-mode rewrites flip the whole file (one edit showed 366 lines changed). Use the Edit tool or a binary-mode byte replace,
  and check `git diff --stat` after.
- **Stage exact files.** The main checkout holds the user's uncommitted edits: never `git add` a directory there. Leave the untracked
  `sim/gemini-code-1795373887167.yaml` and `sim/levers.txt` alone.
- **Pickles.** The approved state is the pickled `Sim` (`sim/runs/v3-approved/YYYY-12/sim.pkl`, about 11 MB a year). It is not in git
  and is the only copy. A change to a class's attributes can break loading an old pickle: test `build(cut="v3:YYYY-12")` after a build.
- **The cutover cache.** `sim/core_v3_out/` (gitignored) holds `state_1961-12.pkl`. A fresh worktree has no such folder: `mkdir -p` it and
  copy the pickles in, or the first build re-exports from the World.

## Tests and the off path
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe`, run from the worktree's `sim/` with `PYTHONPATH=.`.
- Full v3 suite: `pytest -q -n 12 tests -k core_v3 -p no:cacheprovider`. Build workers run only their item's tests; the full suite runs
  once at the end of a build session.
- **Bit-identity check** for a new core's off path: make a throwaway worktree of the commit before
  (`git worktree add --detach ../bitcmp <sha>`), `mkdir -p sim/core_v3_out` and copy the cutover pickles in, then compare GDP, CPI,
  cover and reserves with `==` over 60 months, plain and with shocks at seed 7. Remove it with `git worktree prune` and `rm -rf` run from
  the parent folder (not from inside it: Windows refuses to delete the shell's working folder).
- Level checks pass while a channel is dead: also test that each growth lever moves output (G7).

## Runs
- **`InvariantError`** (a ledger row that does not sum to zero, a negative stock, the rice account or the BoP not closing) stops the run.
  It is a breaking fault: fix it, then rerun from January on the same seed.
- **A steer item "not supported"**: the name is not a v3 lever, or the item kind has no v3 reader (`steer_v3.py`). Put the answer as
  a `set_param` on a v3 lever, or list it for the builds file.
- **`resume` after a code or lever-file change**: rerun from January instead; the earlier halts' answers are in the steer.
- **The steer is read from the main checkout** (`steer_v3.STEER_DIR`), not the worktree.

## Gemini (design and data)
- Claude uses Gemini itself in the built-in browser pane: Neon (design) and Hydrogen (deep research, data), each in its own chat, on the
  medium model. Check Gemini's usage page before each send (stop above about 80%).
- Paste with a synthetic paste event on `rich-textarea .ql-editor`, then click the button labelled "Send message".
- Extract long answers through the local receiver `collab/core-v3/gemini/share_receiver.py` (a page script sets
  `location.href` to `http://127.0.0.1:8765/?n=<file>#...`) into `collab/core-v3/gemini/raw/`. A Haiku scout condenses the data
  (Hydrogen) answers; Claude reads the design (Neon) answers in full.
- Never enter a password: the user signs in.

## Usage limits
- Check the 5-hour and weekly limits between steps (`get_usage`). Above 95% of the 5-hour window: commit, set a one-shot wake-up after
  the reset, pause.
- Spawn caps are in CLAUDE.md (10 Sonnet or Opus, 20 Haiku a session). Haiku scouts should get prepared facts (`_facts/` sheets) and
  small pieces of work. With whole files to read, a scout reaches its 150k limit after one or two pages.
