# Independent Kerala in Codex

Act as the project lead for direct user requests. The user guides the alternate history and decides canon. Read the project goals, firm rules and relevant domain sections in `CLAUDE.md` as shared guidance. The separate `AGENTS.md` governs Antigravity workers. For an assigned board task read `collab/PROTOCOL.md`, the task and worker rules first. Respect task scope, branch and report requirements. A board review alone does not claim a task.

## Start here

- Confirm the branch and inspect existing changes with `git status -sb`. Protect local and untracked work. If the Windows sandbox flags ownership, use a per-command exception only for a verified checkout, e.g. `git -c "safe.directory=$((Get-Location).Path.Replace('\','/'))" status -sb`.
- Orient with `docs/engine/REPO_MAP.md`. For v3 read the relevant parts of `collab/core-v3/BRIEF.md`, `ASSUMPTIONS.md`, `REPORT.md` and `QUIRKS.md` in that directory. See `rust/kerala_econ/README.md` for Rust.
- Query large files selectively. Never load all of core_v3.yaml, world-state.md, months.json, indicators.csv or run logs. Use tools/v3_levers.py, tools/audit_year_levers.py and tools/run_review_prep.py where available. Avoid reading run pickles and Rust target artifacts.
- In PowerShell set `$py = 'C:\Users\anant\kerala-alt-history\.venv\Scripts\python.exe'` on this machine. Prefer a checkout-local .venv if provisioned. Use `& $py -X utf8 tools/year_status.py YYYY` at the repo root and run kerala_sim modules from sim/. Use UTF-8 for project text. For video and atlas use the separate KV_HOME environment described in CLAUDE.md.

## Using the workflows

Codex skills retain the original names. For example, `$simulate 1965` runs a year and `$sim` handles a single event. Read the referenced procedure in this checkout, resolving sibling files beside the original guide. Treat slash names as skills and $ARGUMENTS as the user's input. Claude means the lead here. Apply named specialist checklists from `.claude/agents/<role>.md` inline by default. Claude models, hooks, permission settings and /clear are client-specific. Use available Codex tools and save concise handoffs at phase boundaries. Do not launch external workers, send packs, publish or push on the strength of a guide alone.

## Preserve the historical record

- Source real facts. Mark research [S] verified, [W] weak, [C] conflicting or [?] unknown. Check every claim against the cited page. Use `canon/style-guide.md`, [[wikilinks]] and (R) real, (◇) altered, (◆) alternate, (S) simulated with run ID.
- Propose canon and wait for user decisions at proposals, halts and batch approval. Record decisions and steering changes. Never silently revise approved history. Archive superseded work. Keep resumable state current and scope any commits to the intended files.
- Start or resume with year_status and verify against the year's steer, builds board and saved runs. Complete or obtain waivers for outstanding builds before kickoff. From 1960 use the dated chronology in timeline/YYYY/_year.md. Mid-year fix only breaking faults and queue other changes in collab/BUILDS-BEFORE-<next year>.md.
- For 1952–61 use World. From 1962 use kerala_sim.core_v3.year with Rust owning economics in mode 2. Read `.claude/skills/simulate/v3-rust-notes.md`. From 1964 also read `.claude/skills/simulate/gemini-narrative.md`. The user relays Gemini narrative at open, halts and close. Prepare packs, check inputs and let the engines determine outcomes. Change results only through logged assumptions or shocks and reruns. Report run IDs.
- Test changed behavior first. From sim/ use `& $py -X utf8 -m pytest -q --tb=short tests/<file>.py`. From rust/kerala_econ use `cargo test -p <crate> -- --quiet`. Follow the applicable build or year guide for batch checks and worker limits. Keep tests separate from heavy runs. Test new v3 cores both enabled and disabled.
