status: done
runner: subagent (Sonnet)
created: 2026-11-10 by Claude

# T-0101: The Development Fund's bank-side legs, and the deposit accounts squared at 1956-01

## Goal
The ledger's deposit sub-accounts have drifted apart (`collab/reports/T-0100.md`): by December 1955 the public holds
Rs 1,779 lakh more deposits than the banks' `main` liability shows, the banks' `development_fund` liability is
Rs 1,279 lakh above the government's fund accounts, and the Reserve Bank's treasury account is Rs 500 lakh above the
treasury's own. The cause is three of the Development Fund's postings, which move the holders' side only. From
**January 1956** add the missing issuer-side legs, and square the three stock gaps once, inside the existing
re-basing. **Nothing changes before 1956-01.**

## Scope (the only files you may change or create)
- `sim/kerala_sim/world/engines/development.py`
- `sim/kerala_sim/world/ledger.py`
- `sim/kerala_sim/world/engines/ledger.py`
- `sim/tests/test_t0101_fund_legs.py`
- `collab/reports/T-0101.md`

## Read only these
- `sim/kerala_sim/world/engines/development.py` lines 95–175 (the function that builds the account posts, and
  `_leg`) and wherever that function is called from `step` (find it with one grep; read only that call site).
- `sim/kerala_sim/world/ledger.py`: the functions `rebase_targets`, `rebase_hh_money`, `rebase_posts` (near the top)
  and the "Financial flow" part of `Ledger.apply` (how `transfer`, `increase`, `decrease` move `frm` and `to`).
- `sim/kerala_sim/world/engines/ledger.py`: only the T-0096 block in `step` that calls `rebase_posts`.
- `sim/tests/test_t0096_rebase.py` lines 1–50 (how a test opens a `Ledger`).

## Facts (checked; do not re-derive)
- In `apply`, a financial post moves the instrument at `frm`/`frm_sub` and `to`/`to_sub`: `transfer` = −amount at
  `frm`, +amount at `to`; `increase` = + at both; `decrease` = − at both. Sides do not matter for these moves.
- Today's postings (kinds, all `deposits`):
  - `dev_deposit:spend`: `transfer` from `gov`/<fund account> to `firm`/`main`. Missing: the banks' liability moving
    from `bank`/<fund_sub> to `bank`/`main`.
  - `dev_deposit:private_lend`: `transfer` from `gov`/<private account> to `firm`/`main`. Missing: the same.
  - `dev_deposit:private_receipts`: `transfer` from `firm`/`main` to `gov`/<private account>. Missing: the reverse.
  - `dev_deposit:recap`: `transfer` from `gov`/`treasury` to `gov`/`industry_jv`. Missing: `rbk`/`gov_treasury` down,
    `bank`/<fund_sub> up, and the settlement in reserves (`bank`/`at_rbk` and `rbk`/`bank_balances` both up).
- The leg rule `{kind: "dev_deposit:", type: leg}` already covers any new `dev_deposit:*` kind (no rule needed).
- The re-basing month is `load_leg_spec()["rebase"]["month"]` (`"1956-01"`).
- Pairs that must be equal once squared: `hh/main + firm/main + se/main` deposits = `bank/main` deposits;
  `gov/treasury` = `rbk/gov_treasury`; the government's deposits in every sub-account other than `treasury` =
  `bank/<fund_sub>` (the sub is `development_fund`).
- December 1955 gaps (holders less issuer): +1,778.8, −500.0, −1,278.8. They sum to zero.

## Steps
1. `development.py`: when the month is at or after the re-basing month and the engine is native
   (`world.mode_of(self.key, tick.year) == "native"`; pass a boolean into the posts function), add:
   - with each `spend` and `private_lend`: `_leg("dev_deposit:<kind>_bank", bank, bank, amount, "deposits", "transfer", fund_sub, "main")`;
   - with `private_receipts`: the same with `"main"` and `fund_sub` swapped;
   - with `recap`: `_leg("dev_deposit:recap_issuer", "rbk", bank, recap, "deposits", "transfer", "gov_treasury", fund_sub)` and
     `_leg("dev_deposit:recap_reserves", bank, "rbk", recap, "reserves", "increase", "at_rbk", "bank_balances")`.
   Use the names the function already uses for the bank and the fund sub-account. Before the month, nothing changes.
2. `world/ledger.py`: a pure function `deposit_gaps(ledger) -> dict` returning the three gaps above (holders less
   issuer; read every balance with `ledger.balance(inst, "deposits", sub=...)`; for the government's fund accounts
   sum `ledger._balances["gov"]` sub-accounts other than `treasury` that hold `deposits`), and
   `square_deposit_posts(ledger) -> list[dict]`, kind `rebase:deposit_accounts`, amounts rounded to 6, zero posts
   left out, negative amounts posted with `frm`/`to` (and their subs) swapped:
   - `deposits` `transfer` from `bank`/`development_fund` to `bank`/`main`: minus the fund gap;
   - `deposits` `transfer` from `rbk`/`gov_treasury` to `bank`/`main`: minus the treasury gap;
   - `reserves` `increase` on `bank`/`at_rbk` and `rbk`/`bank_balances`: minus the treasury gap (a negative amount is
     a `decrease`).
   Posts carry `"sub": {"frm_sub": ..., "to_sub": ...}`.
3. `engines/ledger.py`: in the T-0096 block, after `rebase_posts`, append `square_deposit_posts(self.ledger)` to the
   same list, and add `deposit_gaps` before and after to the `rebase` note. Add `"rebase:deposit_accounts"` to the
   class's `posts` tuple.
4. Tests (`tests/test_t0101_fund_legs.py`, about seven short tests): on a `Ledger` opened with balances that have the
   December 1955 gaps, `square_deposit_posts` brings all three gaps to zero, leaves every institution's net financial
   assets unchanged (`net_financial_assets()` before and after, to 1e-6), and a second call returns no posts; the
   swapped-sign case; the development posts function with the flag on returns the new legs and with it off returns
   exactly what it returns today; applying a flagged `spend`, `private_lend`, `private_receipts` and `recap` to a
   squared ledger leaves all three gaps at zero.
5. Checks, from `sim/`, with `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`:
   - `-m pytest tests/test_t0101_fund_legs.py tests/test_t0096_rebase.py tests/test_world_ledger.py -q | tail -3`
   - once, at the end: `-m pytest tests -q -n auto --dist loadgroup | tail -3` (10-minute timeout; the only known
     failure is `test_calendar.py::test_eligibility_follows_memberships`).
   - one real month: `-m kerala_sim.world run 1956-01 1956-03 --seed 1 --tag t0101check --no-log --from world-1955-01_1955-12-steer-s1955 2>&1 | tail -3`
     (it stops in January on the unset 1956 election: expected). Report from the run's `world/world.json`
     `state.ledger.month`: the `rebase` note's gaps before and after, `i3_gaps`, `missing_legs`, `negative_stocks`;
     and recompute the three gaps from `state.ledger.balances` at the close (they must be zero to 0.01).
6. Report (`collab/reports/T-0101.md`, at most 50 lines); set this file's first line to `status: done`; commit on
   the current branch (`git add` the Scope files and this file only), message `T-0101: <summary>`.

If a fact does not hold, the run raises, an I-3 gap exceeds 0.01, or a gap is not zero at the close of January:
stop, write `BLOCKED: <why>` in the report, commit, report back.

## Review
Merged 2026-11-10 (user: take the recommended steps). Built by a Sonnet subagent (c98a90b). Claude's review: in scope; January 1956: the three gaps (+1,778.8, -500.0, -1,278.8) are zero at the close, I-3 gaps zero; full suite on the merged branch 1053 passed with the one known calendar failure. Only January was run.
