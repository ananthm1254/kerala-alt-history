status: built (tests pending full run)
runner: pilot-inline (Sonnet session, branch pilot/1958-one-owner from main)
created: 2026-11-15 by Claude

# T-0128: One owner per number (D15 phase 0, 1958)

## Goal
RBK reserves (ledger Rs 6,740 lakh against econ 3,116), the current account, the price level and the budget balance each get one owner; approved as decision 3 in the 1957 batch.

## Scope
To be fixed when the build starts (read the engine code first; advisor call 2 before any engine-logic change).

## Done when
The four numbers agree across ledger, econ and accounts in a test; 1956-57 backtest unchanged outside them; 1958 bands rerun.

## Checks to run
- sim tests, from sim/: ../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup

## Review
Built inline on branch pilot/1958-builds (one branch for all three; deviation from the per-task names). Advisor call 2 taken first. Reserves and price level from 1958 (A-OO-1); current account and budget balance labelled with accounts as owner, budget-balance gap NOT split (open). Tests: tests/test_one_owner.py.
