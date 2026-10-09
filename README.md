# Independent Kerala — Starter Kit for Claude Code

A project folder for simulating the alternate history of an independent Kerala, from 1757 to the
present, with quantitative simulations and a Wikipedia-style wiki as the output.

Claude Code builds all the simulation code itself and decides what to simulate, and how, as it goes.
These files give it goals, firm rules and ideas, not a fixed procedure.

## What's inside

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Goals, firm rules, and the instruction to use its own judgement. Read automatically every session. |
| `canon/premise.md` | The divergence, constitutional path, and open decisions for you |
| `canon/butterfly-rules.md` | How real events and people play out in this world (to be filled in) |
| `canon/style-guide.md` | Suggested formats for timeline entries and wiki pages |
| `timeline/_baseline-draft.md` | Your 1757–1947 draft, unchanged |
| `research/baseline-corrections.md` | Errors and butterfly issues found in the draft so far |
| `state/` | Current-state summary and open storylines (Claude Code's memory between sessions) |
| `sim/SPEC.md` | Simulation principles, a data-source list, and a menu of engine ideas |
| `sim/ENGINES.md`, `sim/runs/LOG.md`, `sim/data/SOURCES.md` | Registries Claude Code fills in |
| `.claude/commands/` | Slash commands: `/bootstrap`, `/simulate`, `/sim`, `/factcheck`, `/article`, `/audit`, `/branch-check`, `/build-wiki` |
| `.claude/agents/` | Independent reviewers: `fact-checker`, `continuity-auditor`, `sim-validator` |

## Setup (about 10 minutes)

1. **Install the tools**
   - Claude Code: see https://docs.claude.com/en/docs/claude-code (needs a Claude Pro/Max plan or API key)
   - Python 3.11+ and Git
   - Optional: Obsidian (https://obsidian.md) to browse the wiki while it grows

2. **Unzip** this folder somewhere convenient, e.g. `Documents/kerala-alt-history`.

3. **Open it in Claude Code**
   ```
   cd kerala-alt-history
   claude
   ```

4. **Run the setup**
   ```
   /bootstrap
   ```
   Claude Code will show you a plan, then fact-check the draft, propose butterfly decisions, research
   real data, build and test its simulation engines, and set the starting state. It stops whenever
   a decision is yours. This takes several sessions, which is normal.

5. **Start simulating**
   ```
   /simulate 1947-08
   ```
   or begin earlier (e.g. `/simulate 1757`) if you want to rebuild the pre-independence period in depth.

### Python environment
Windows: `py -m venv .venv` then `.venv\Scripts\pip install -r requirements.txt`.
Linux/macOS: `python3 -m venv .venv` then `.venv/bin/pip install -r requirements.txt`.
Check with `python -m pytest sim/tests` and `python tools/build_wiki.py` (wiki goes to `site/`).
In Claude Code cloud sessions, `.claude/hooks/session-start.sh` does this automatically.

## Day-to-day use

- `/simulate <period>` — the main loop. Claude researches, proposes events across all domains, runs
  or builds whatever simulations it judges necessary, and waits for your approval.
- `/sim <period> <thing>` — simulate one specific thing: "1974 Santosh Trophy", "1961 monsoon",
  "1980 general election", "Kerala at the 1996 Olympics".
- `/branch-check <event or person>` — decide how a real event or person plays out here.
- `/article <topic>` — write a full Wikipedia-style article.
- `/factcheck <file>` and `/audit` — quality control by separate reviewer agents.
- `/build-wiki` — turn the files into a browsable, hyperlinked website.

You can also just talk to it normally: "Kerala should have a coalition crisis in 1959. Make it
plausible", or "Simulate the whole 1950s football scene."

## Tips

- **Approve in batches.** Let Claude Code propose a year at a time in quiet periods and a month at a
  time in eventful ones.
- **Start a fresh session** (`/clear`) every period or two. The state files carry the memory, so
  long sessions aren't needed and fresh ones stay sharper.
- **Use plan mode** (Shift+Tab) when you want Claude Code to think through a big change before touching files.
- **Git is your undo button.** Each approved period is a commit, so you can branch to try an
  alternative ("What if the 1959 government fell?") and keep or discard it.
- **Edit freely.** Every file is plain markdown. Change the rules, and Claude Code will follow the new ones.
