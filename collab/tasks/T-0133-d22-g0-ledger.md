status: done
runner: inline (one Claude Code session on Sonnet; branch from `claude/brave-rubin-22qp6n`, or `main` once PR #3 is merged)
model: Sonnet
created: 2026-11-16 by Claude

# T-0133: D22 phase G0 — the ledger extension, the gates and the flow-of-funds matrices

## Goal
Lay the accounting ground for D22 (`sim/design/D22-finance-sector.md`, approved 2026-11-16) without changing any result. Add two institutions
and the new instruments to the ledger, make named sub-accounts sum to their sector (A-FS-1), add a revaluation account for holding gains,
publish the four yearly matrices of D22 section 4.4 from a new shadow engine `finance`, and add the era-gate table and the lever file the
later phases read. **Every existing number stays the same to the last digit**: approved runs replay exactly and a 1959-60 run is identical
with and without the new engine, apart from the `finance.*` channels.

## Scope (the only files you may create or change; one path per bullet)
- `sim/kerala_sim/world/ledger.py`
- `sim/kerala_sim/world/engines/finance.py` (new)
- `sim/kerala_sim/world/finance_era.py` (new)
- `sim/params/engines.yaml`
- `sim/params/world_modes.yaml`
- `sim/params/stock_owners.yaml`
- `sim/params/finance_era.yaml` (new)
- `sim/policy/params/finance.yaml` (new)
- `sim/tests/test_d22_g0.py` (new)
- `sim/ENGINES.md`
- `sim/design/D22-finance-sector.md` (status line and a "G0 as built" note only)
- `collab/reports/T-0133.md` (new)
- `collab/BOARD.md`

## Steps
1. **Read first** (chunked; `sed -n`/`head`, never whole long files): D22 sections 4 (accounts), 12 (rules table), 16 (gates), 19 (phases),
   21 (levers); D2 sections 1-5 (`sim/design/D2-ledger.md`); `sim/kerala_sim/world/ledger.py` lines 1-120 and 253-523 (opening, balance,
   apply, check); `sim/params/ledger_legs.yaml` header; `sim/kerala_sim/world/engines/accounts.py` (a close-phase engine to copy the shape of);
   one params-tree lever file, `sim/policy/params/public_finance.yaml`, for the lever format.
2. **Institutions and instruments** (`ledger.py`). Add `nbfi` and `ins` to `INSTITUTIONS`. Add the instruments `small_savings` (liability: gov),
   `chit` (nbfi, hh), `ins_reserves` (ins), `debentures` (firm, se), `public_deposits` (firm, nbfi), `refinance` (bank, coop, nbfi; asset of rbk)
   with their default liability sides in `DEFAULT_LIABILITIES`; let `deposits` also be a liability of `nbfi` and `loans` an asset or liability
   of `nbfi` and `ins` as D22 4.2 says. Nothing posts to them yet. If a saved World (`ledger.json` / `to_plain`) lacks them, it must load
   unchanged (`from_plain`).
3. **Sub-account convention and the sector sum (A-FS-1).** Document in the module docstring: a named entity is a sub-account `<id>` of its
   institution (`firm:<id>` is written as institution `firm`, sub `<id>`), the bin of a sector is `bin:<sector>:<owner_class>`, and `main` stays
   the unnamed remainder. Add `Ledger.sector_balance(institution, instrument)` = the sum over every sub of that institution and instrument, and
   `Ledger.subs(institution, instrument=None)`; confirm `balance(..., sub=None)` already sums or make it do so without changing any existing call's
   result. Test: moving a balance from `main` to a named sub changes no sector balance and passes I-1 to I-4.
4. **Revaluation account (A-FS-2).** Add `Ledger.revalue(institution, sub, instrument, new_value, label, counterpart=None)`: it sets a holding to
   a new value and records the holding gain under `revaluation[label][institution]`, **not** as a flow, so I-1 (net lending) and I-3 are
   untouched. For a financial instrument both sides move (the issuer's liability is revalued by the same amount, `counterpart` names it, so I-2
   holds); a call without a counterpart on a financial instrument raises. Add `Ledger.net_worth()` = net financial assets + non-financial assets
   (an empty dict `nonfin[institution][asset]` for now, with `set_nonfin` for later phases). Nothing calls `revalue` in G0 except the tests.
5. **The `finance` engine** (`engines/finance.py`, phase `close`, after `ledger` and `accounts`; no draw; writes `finance.month` and
   `finance.year` only; posts nothing). Each December it publishes the four matrices of D22 4.4 from the ledger's balances and the year's posts
   (keep the twelve months' post totals in its own state, as `investment.py` keeps `roll`):
   - `balance_sheet`: instrument × institution (assets +, liabilities −), each instrument row summing to zero, plus a net-worth row;
   - `transactions`: the year's current flows by kind × institution (from the posts) and the financial legs by instrument × institution; each
     column sums to the institution's net lending; each row sums to zero;
   - `revaluation`: holding gains by instrument × institution (zero in G0);
   - `flow_of_funds`: for each institution, saving, its investment posts (`investment:`), net lending, and its net acquisition of each instrument.
   Store them as plain nested dicts in Rs lakh, rounded only for display. `finance.month` carries the month's sector balances by instrument (a
   compact table) and `active`. Register it in `params/engines.yaml` (after `accounts`, `enabled: true`) and in `params/world_modes.yaml`
   (off to 1958, native from 1959). Add `save`/`load` like the other engines.
6. **Era gates** (`params/finance_era.yaml`, `world/finance_era.py`). One entry per institution, instrument, rule and technology of D22 sections
   12 and 16: `id`, `kind` (institution / instrument / rule / technology), `band` (India, Ceylon and world first dates, copied with their tag from
   the research files named in D22 section 17; write `null` where the file says NOT FOUND), `earliest` (default: the earlier of India and Ceylon),
   `requires` (catalogue `when` syntax; may be empty), `canon` (the adoption date if canon already has it: the RBK Act 1948-01, the Securities and
   Forward Contracts Act 1955-08, the exchanges 1955-10 and 1956-01, the debt relief Acts, the Foreign Investment Act 1958, KSFC 1956-05, KIDC
   1957-08, the Plantation Finance Corporation 1954-08, the Coir Export Board 1946). The module gives `gate_open(item_id, label, ctx=None)`,
   `lead_years(item_id, label)` and `opened_early(label)` (items open before `earliest`, for the run review). Use the catalogue's `when` evaluator
   (`world/catalogue.py`) rather than writing a new one.
7. **Levers** (`policy/params/finance.yaml`): the format of `public_finance.yaml`; in G0 only `finance.era.max_lead_years` (default 5) and
   `finance.on` (default 1, the switch that later phases read). Later phases add their own levers when they build them (D22 section 21 is the list).
8. **`stock_owners.yaml`**: add a comment that the new instruments have no owner engine until G3 and G4 assign them; no owner rows.
9. **ENGINES.md**: A-FS-1 (sub-accounts sum to the sector; the bin), A-FS-2 (holding gains outside flows; both sides of a financial instrument),
   A-FS-3 (the four matrices; their sums), A-FS-4 (era gates; `earliest` rule; `max_lead_years`). One row each in the style of the A-PF rows.
10. **Tests** (`tests/test_d22_g0.py`): new institutions and instruments exist and default sides are right; an old saved ledger loads; sector sum
    = Σ subs; moving a balance between subs changes no sector total and passes `check`; `revalue` with a counterpart keeps I-2 and leaves net lending
    unchanged and moves net worth by the gain, and without a counterpart on a financial instrument raises; every matrix row and column sums to zero
    (tolerance 1e-6 Rs lakh) on a synthetic ledger and on a World run of 1959-01 to 1959-12 loaded from the approved 1958 World
    (`sim/runs/world-1958-01_1958-12-steer-s1958`, its `world_approved/`); `gate_open` is false before `earliest`, true after, and honours `requires`.
11. **The no-change check.** Run 1959-01 to 1960-12 from the approved 1958 World twice, with `finance` enabled and with it disabled (same seed and
    steering), and compare with `world/diff.py` (or `python -m kerala_sim.world diff`): every channel other than `finance.*` must be identical.
    Put the command and the result in the report.
12. **Report** `collab/reports/T-0133.md`: what was built, files changed, commands and run ids, test output (tail), the diff result, a sample of
    the 1959 flow-of-funds table (the households, firms, government, banks and RBK columns), anything that did not close and why, doubts.
    Add a line to `collab/BOARD.md` and a "G0 as built" note under D22 section 19.

## Done when
- The full suite passes, including `tests/test_parity_1951.py` and `tests/test_canon_parity_B.py` unchanged.
- The 1959-60 pair differs only in `finance.*`.
- The 1959 matrices close (every row and column within 1e-6 Rs lakh).
- The report is written and committed with the code on the build branch.

## Checks to run (from `sim/`)
- Windows: `../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup | tail -15`; Linux or cloud: `python -m pytest tests -q -n auto --dist loadgroup | tail -15`
- `python -m pytest tests/test_d22_g0.py -q | tail -5`

## Rules
- Change nothing outside the scope list. No approved timeline, wiki, canon or state file.
- No output edits: if a matrix does not close, find the missing leg and report it; do not add a balancing line.
- Keep context small: chunked reads, `| tail` on tests, `head` on run output. Stop and write the report if the session nears its limit.
- Commit with the attribution lines the session gives; do not merge to `main`.

## Context to read first
- `sim/design/D22-finance-sector.md` sections 4, 12, 16, 19, 21
- `sim/design/D2-ledger.md` sections 1-5
- `sim/kerala_sim/world/ledger.py`, `sim/params/ledger_legs.yaml` (header), `sim/kerala_sim/world/engines/accounts.py`
- `CLAUDE.md` (levers convention), `AGENTS.md` (tests)

## Review
Merged 2026-11-16 (fast-forward of `ccr-a44f4427-bk97nl`). Checked: the ledger diff (new institutions reported only once they hold something, so saved files stay byte-identical; `revalue` keeps I-2); 14 G0 tests pass here; full suite in the cloud 24 failed / 1382 passed / 8 errors, the same set as the base branch (missing world tables). The out-of-scope `schema.yaml` and `test_params_tree.py` edits were needed and are accepted.
