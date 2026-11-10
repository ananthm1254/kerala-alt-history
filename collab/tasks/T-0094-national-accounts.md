status: done
runner: cli
model: opencode/deepseek-v4.1-flash-free
created: 2026-11-10 by Claude

# T-0094: National accounts from the month's posts (D14 phase 0)

## Goal
The same economic number is held by two engines in several places (reserves, public debt, poverty, unemployment), and
no single module says which one is published. Build a **read-only** national-accounts module that turns one month's
ledger posts and a few published channels into one set of accounts (output, incomes, the budget, the balance of
payments, stocks, welfare), and an `accounts` engine that publishes it from January 1956. **This task changes no
engine's behaviour and no approved year.** Design: `sim/design/D14-econ-integration.md`, section 6, "Phase 0".

## Scope (the only files you may create or change; one path per bullet, or the dispatcher's scope check misreads it)
- `sim/kerala_sim/world/accounts.py`
- `sim/kerala_sim/world/engines/accounts.py`
- `sim/params/engines.yaml`
- `sim/params/world_modes.yaml`
- `sim/params/schema.yaml`
- `sim/tests/test_t0094_accounts.py`
- `collab/reports/T-0094.md`

## Facts you can rely on (Claude checked them on the committed 1955 run)
The fixture is `sim/runs/world-1955-01_1955-12-steer-s1955/months.json`: a dict `{"1955-01": record, ...}`. A record has
`posts` (a list) and `indicators` (a dict). A post has `kind`, `frm`, `to`, `amount_lakh`, `engine`, and sometimes
`sector`, `instrument`, `direction`, `sub`, `ref`, `capital`. Institutions: `hh`, `firm`, `se`, `coop`, `bank`, `rbk`,
`gov`, `row`.
1. **Current flow rule.** A post is a current flow when it has no `instrument` key and no truthy `capital` key. Every
   other post is a financial leg.
2. **Government identity.** For each month of 1955: (current posts with `to == "gov"`) − (current posts with
   `frm == "gov"`) = `indicators["ledger_gov_net_lending_lakh"]`, to 0.01.
3. **Balance-of-payments identity.** For each month from 1955-02: (all posts with `frm == "row"`) − (all posts with
   `to == "row"`) = this month's `indicators["ledger_rbk_reserves_lakh"]` − last month's, to 0.02.
4. **1955 totals** (Rs lakh, all twelve months): posts of kind `export` 7,373; kind `import` 8,308; kind
   `transfer:remittance` 1,000. Each to within 1.0.
5. The post kinds in 1955 are: `bank_credit`, `bank_failure_loss` (two posts, one financial with `instrument`, one
   with `capital`), `bank_repay`, `currency`, `default:private_credit`, `dev_deposit:*`, `export`, `fund`,
   `fund_release`, `gov_purchase:budget`, `gov_purchase:development`, `import`, `interest:bank_deposits`,
   `interest:bank_loans`, `interest:external_debt`, `interest:market_loans`, `interest:overdraft`,
   `interest:private_credit`, `interest:ways_means`, `loan`, `loan:private_credit`, `repay`, `repay:private_credit`,
   `sales:firms_agent`, `tax:direct`, `tax:export_duty`, `tax:indirect`, `transfer:fund_release`, `transfer:other`,
   `transfer:relief`, `transfer:remittance`, `wage:firms_agent`, `wage:private`, `wage:public`.

If any of facts 1–4 does not hold when you test it, **stop and report it** (`BLOCKED:`). Do not loosen a tolerance or
change the rule to make a test pass.

## Steps
1. Read first: `sim/kerala_sim/world/engines/rbk.py` (a small close-phase engine: the pattern to copy),
   `sim/kerala_sim/world/engines/ledger.py`, `sim/kerala_sim/world/contract.py` (`BaseEngine`, `Result`, `Tick`),
   `sim/params/ledger_legs.yaml` (what each post kind means), and how `rbk` is listed in `sim/params/engines.yaml`,
   `sim/params/world_modes.yaml` and `sim/params/schema.yaml`.

2. **`sim/kerala_sim/world/accounts.py`**: pure functions on plain dicts. No World object, no random numbers, no file
   reads, no imports from the engines.
   - `is_current(post) -> bool`: fact 1.
   - `month_accounts(record, channels=None, prev_reserves_lakh=None) -> dict`. `record` is a month record (`posts`,
     `indicators`). `channels` is an optional dict of published values keyed by path; use a block only when its
     channel is given: `"econ_m.sector_month"`, `"households.month"`, `"labour.month"`, `"rbk.sheet"`,
     `"ledger.balances"`. All money in Rs lakh. Return these keys:
     - `label`.
     - `output`: `{"by_sector": {sector: value_lakh}, "total": ...}` from `channels["econ_m.sector_month"]["sectors"]`;
       `None` when the channel is absent.
     - `income`: `wages_private_by_sector` (posts `wage:private`, by `sector`), `wages_private`, `wages_public`,
       `wages_other` (other `wage:` kinds), `transfers` (a dict by kind, every `transfer:` kind except remittances),
       `remittances`, `interest_received` (current `interest:` posts paid to `hh`), `direct_tax` (current `tax:` posts
       paid by `hh`), `household_receipts`, `household_payments`, `household_balance` (current posts to `hh` less
       current posts from `hh`).
     - `government`: `revenue` (a dict by kind: current posts with `to == "gov"`), `spending` (a dict by kind: current
       posts with `frm == "gov"`), `revenue_total`, `spending_total`, `net_lending` (the difference),
       `borrowing` (a dict by lender `frm`: posts of kind `loan` with `instrument == "gov_debt_dom"` or
       `"gov_debt_ext"`), `repayments` (the same for kind `repay`).
     - `external`: `exports_by_sector`, `exports`, `imports_by_payer` (by `frm`), `imports`, `trade_balance`,
       `remittances`, `interest_paid_abroad`, `grants` (kind `aid_grant`), `current_account` (trade balance +
       remittances − interest paid abroad + any other current post with `row`), `capital_account` (financial posts
       with `row`: loans in less repayments out, and grants), `overall` (all posts from `row` less all posts to `row`),
       `reserves_change` (this month's `indicators["ledger_rbk_reserves_lakh"]` − `prev_reserves_lakh`; `None` when
       either is missing), `residual` (`reserves_change − overall`; `None` when `reserves_change` is `None`).
       `current_account + capital_account` must equal `overall`.
     - `stocks`: from `channels["rbk.sheet"]` (`reserves_lakh`, `notes_lakh`, `cover_months`, `backing_pct`) and
       `channels["ledger.balances"]` (a nested dict `{institution: {sub: {instrument: amount}}}`): `debt_domestic` =
       `gov.main.gov_debt_dom`, `debt_external` = `gov.main.gov_debt_ext`, `bank_deposits` = `bank.main.deposits`,
       `bank_loans` = `bank.main.loans`. `None` for a value whose channel is absent.
     - `welfare`: `poverty_pct`, `gini` and `deprived_pct` (deprived persons over persons × 100) from
       `channels["households.month"]`; `unemployment_pct` (the rate × 100) from `channels["labour.month"]`;
       `population_m` from `indicators["demog_pop_m"]`. `None` where absent.
     - `unclassified`: `{kind: amount}` for every post whose kind your mapping does not place in a block above.
       Financial legs that belong to no block (`currency`, `bank_credit`, `bank_repay`, `dev_deposit:*`, `fund`,
       `fund_release`, private-credit loans) go to a `financial_other` dict instead, not to `unclassified`.
     - `gaps`: the fixed list `["household consumption is not posted (D14 phase 1)", "private investment is not posted
       (D14 phase 5)"]`.
     - `sources`: `{block: "the post kinds or the channel it was built from"}`.
   - `year_accounts(months) -> dict`: `months` is the list of `month_accounts` results of one year, in order. Flows
     (every number in `income`, `government`, `external`, `output`) are summed, including the nested dicts. `stocks` are
     the last month's. `welfare` is `{"mean": {...}, "december": {...}}` (the mean skips `None`). Add `months` (how
     many) and `label` (the year).
   Keep the mapping of post kinds to blocks in one table at the top of the file, so a new kind is one line.

3. **`sim/kerala_sim/world/engines/accounts.py`**: class `Accounts(BaseEngine)`, `key = "accounts"`,
   `cadence = frozenset({"M"})`, `phase = "close"`, `after = ("ledger",)`, `posts = ()`,
   `writes = ("accounts.month", "accounts.year")`.
   - `step`: read the month's posts the way `rbk.py` does (`world.month_record`), read the five channels (declare them
     in `reads`; a missing channel is simply left out, catch `KeyError`), call `month_accounts`, and
     `world.put("accounts.month", ...)`. Keep the year's month results in a list on the engine. In December call
     `year_accounts` and `world.put("accounts.year", ...)`, then clear the list. `ledger.balances` and `rbk.sheet` are
     written earlier in the same phase, so read them unlagged.
   - The month record's `indicators` are not complete while the month is running. Take the reserves from
     `rbk.sheet["reserves_lakh"]` for `reserves_change`, and keep last month's value on the engine.
   - Return `Result(indicators={...})` with: `acc_trade_balance_lakh`, `acc_current_account_lakh`,
     `acc_gov_net_lending_lakh`, `acc_hh_balance_lakh`, `acc_bop_residual_lakh` (when not `None`), each rounded to 2.
   - `save` / `load`: the year's list so far and last month's reserves, as JSON (`accounts.json`), like `rbk.py`.
   - `load_canon`: return `Result()`.
   - It must use no random draw and must not change any other engine's state.

4. **Register it.** One row in `sim/params/engines.yaml` (after `ledger`, phase `close`, with a `# T-0094` comment).
   Two rows in `sim/params/world_modes.yaml`: `off` for 1947–1955 and `native` from 1956. Two fields in
   `sim/params/schema.yaml` (`accounts.month`, `accounts.year`, owner `accounts`), copying the `rbk.sheet` row.

5. **Tests** in `sim/tests/test_t0094_accounts.py`:
   - `is_current` on hand-made posts (with `instrument`, with `capital`, with neither).
   - Facts 2, 3 and 4 on the fixture, through `month_accounts` and `year_accounts`.
   - `unclassified` is empty for every month of the fixture.
   - `current_account + capital_account == overall` for every month of the fixture (to 1e-6).
   - `year_accounts` of the twelve months: every flow equals the sum of the months (to 1e-6).
   - `month_accounts` with `channels=None` returns `None` for `output`, and `None` values in `stocks` and `welfare`,
     and does not raise.
   - The engine with a small stub World (see how `sim/tests/test_government_b.py` or the rbk tests build one): it
     writes `accounts.month` each month and `accounts.year` only in December; after `save` and `load` into a new
     engine mid-year, December's `accounts.year` equals the unbroken engine's.
   - The mode table gives `off` for `accounts` in 1955 and `native` in 1956 (use the project's `Modes` loader).

## Done when
- All the new tests pass.
- The full suite has no new failures. Two known old failures may appear:
  `test_calendar.py::test_eligibility_follows_memberships`, and `test_world_elections::test_reports_written`
  (intermittent). Any other failure, including a parity or replay test, is yours: fix it inside your scope or report it.
- The report gives: the kind-to-block table; the 1955 year accounts (exports, imports, trade balance, current account,
  capital account, change in reserves, government net lending, household balance); anything in `financial_other` you
  were unsure how to class.

## Checks to run
- From `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests/test_t0094_accounts.py -q | tail -5`
- Full suite from `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests -q -n auto --dist loadgroup | tail -15`
  (if workers run out of memory, use `-n 4`).
- Do **not** run `python -m kerala_sim.world run`, `approve`, `kickoff`, or any command that writes to `sim/runs/`.
  The fixture is read only.

## Context to read first
- `AGENTS.md` (your rules); `sim/design/D14-econ-integration.md` sections 2 and 6.

## Review
Merged 2026-11-10 (user approved) from `oc/T-0094` (f8af7a9). Claude's review: only the scope files changed; 13 new
tests pass; full suite 1011 passed with the one known calendar failure; January 1956 ran end to end in the worktree
(government net lending equal to the ledger's, current account 26.12 against a reserves rise of 26.11). Accepted
departure: `repayments` is keyed by the lender repaid (`to`). Known limit: the first native month has no previous
reserves, so January 1956 has no reserves change or residual.
