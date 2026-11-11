status: done
runner: cli
model: opencode/deepseek-v4.1-flash-free
created: 2026-11-10 by Claude

# T-0096: Re-base the money stock at January 1956; the cells' money memo (D15 phase 1, part b)

## Goal
Until 1956 household spending was never posted, so the ledger shows households holding Rs 729 crore of notes and
Rs 514 crore of deposits while firms and the treasury are overdrawn by the same amounts; the notes actually in issue
are Rs 47 crore. T-0095 (already on this branch) posts consumption and profits from January 1956. This task makes
**one declared correction in January 1956** that moves the artefact out of the books, and stops the households engine
from rescaling its savings memo to the old artefact. **No approved year changes: everything is switched on by the
month `1956-01` in a parameter.** Design: `sim/design/D15-econ-integration.md` section 6, "Phase 1", items 4 and 5.
Items 6 and 7 (banks, public debt) are T-0097: do not start them.

## Scope (the only files you may create or change; one path per bullet)
- `sim/kerala_sim/world/ledger.py`
- `sim/kerala_sim/world/engines/ledger.py`
- `sim/params/ledger_legs.yaml`
- `sim/kerala_sim/world/engines/households.py`
- `sim/params/households.yaml`
- `sim/kerala_sim/world/accounts.py`
- `sim/tests/test_t0096_rebase.py`
- `collab/reports/T-0096.md`

## Facts you can rely on (Claude checked them on 2026-11-10, on the T-0095 check run of January 1956)
1. The ledger's balances at the close of January 1956 (Rs lakh; `Ledger.balance(institution, instrument, sub)`):
   - currency: `rbk/main` 4,722 (the notes in issue, a liability); held by `hh/main` 72,874, `firm/main` −63,469,
     `gov/main` −4,683. The three holders sum to the notes in issue.
   - deposits: `hh/main` 51,444, `firm/main` −42,993 (sum 8,452); `bank/main` deposits 6,652.
2. A financial post `{"kind": k, "frm": a, "to": b, "amount_lakh": x, "instrument": "currency", "direction": "transfer"}`
   moves `x` of the instrument from `a`'s `main` account to `b`'s (`Ledger.apply`). It changes no issuer's balance.
3. A post with no `instrument` and `"capital": True` is a capital transfer: it moves net worth and is what keeps
   check I-3 at zero when balances move without a current flow. The `money` engine does this for
   `bank_failure_loss` (`engines/money.py`, about line 300): one financial post and one capital post.
4. `LedgerEngine.step` (`engines/ledger.py`) reads the month's posts from `world.month_record["posts"]` and calls
   `self.ledger.apply(posts, label=tick.label)` once. It declares `posts = ()`.
5. `Households.step` runs in the `social` phase, **before** the ledger closes the month. It keeps `self.dep`
   (a memo of deposits by cell, Rs lakh) and each month rescales it to the ledger's household deposits
   (`_ledger_deposits`, the block that sets `hh3_drift` and `hh3`). `dep_head` (the memo per head) feeds
   `les.les_split`, which lets a cell below the subsistence floor draw on its savings.
6. `tests/test_t0095_flows.py` and `tests/test_ledger_legs.py` show how tests build a `Ledger` with the project's leg
   rules.

If a fact does not hold when you read the code, **stop and report it** (`BLOCKED:`).

## Steps
1. Read first: `sim/kerala_sim/world/ledger.py` (`apply`, `i3_gaps`, `check`, `balance`), `sim/kerala_sim/world/engines/ledger.py`,
   `sim/kerala_sim/world/engines/households.py` (`step` from "prices, the floor, the LES" to the end, `save`, `load`),
   `sim/params/ledger_legs.yaml`, and the T-0095 report `collab/reports/T-0095.md`.

2. **Parameters** (`params/ledger_legs.yaml`), a new top-level section with a comment block:
   ```yaml
   # T-0096 (D15 phase 1 item 4). A-FL-3 (weak: Claude's judgement, no source found yet; T-0098 looks for one).
   rebase:
     month: "1956-01"
     assumption: A-FL-3
     hh_deposit_share: 0.50      # households' share of the deposits households and firms hold together
     firm_notes_share: 0.15      # firms' share of the notes in issue (tills and wage cash); households hold the rest
     weak: true
   ```

3. **A pure function** in `world/ledger.py`:
   `rebase_posts(ledger, cfg) -> list[dict]`, reading balances only through `ledger.balance(...)` with `sub="main"`.
   With `N` = `rbk` currency (the notes in issue), `Dsum` = `hh` deposits + `firm` deposits:
   - targets: `firm` currency = `firm_notes_share × N`; `gov` currency = 0; `hh` currency = `N` − the firms' target;
     `hh` deposits = `hh_deposit_share × Dsum`; `firm` deposits = `Dsum` − that.
   - posts, all of kind `rebase:money_stock`, amounts rounded to 6 and a post left out when its amount is below 1e-9:
     - currency, `hh` to `firm`, `direction: "transfer"`: the firms' target less the firms' balance;
     - currency, `hh` to `gov`, `direction: "transfer"`: minus the government's balance;
     - deposits, `hh` to `firm`, `direction: "transfer"`: the firms' target less the firms' balance;
     - a capital post (`"capital": True`, no instrument) `hh` to `firm` for the sum of the two firm transfers, and
       one `hh` to `gov` for the government transfer.
   - If a transfer would be negative (the artefact is not there), post it the other way round (swap `frm` and `to`)
     with the positive amount, and its capital post likewise.

4. **The ledger engine** (`engines/ledger.py`): in `step`, when `tick.label == rebase month`, the engine's mode is
   native (`world.mode_of(self.key, tick.year) == "native"`) and the section exists: build the posts **before**
   `apply`, apply them together with the month's posts (`apply(list(posts) + rebase, ...)`), and return them in the
   `Result` (`posts=rebase`) so the month record carries them. Set `posts = ("rebase:money_stock",)`. Add to
   `ledger.month` a key `rebase`: `None` in other months; in the month, the balances of the five accounts before and
   after and the amounts moved. Add the leg rule `{kind: "rebase:", type: own, why: ...}` so the posts are not listed
   as missing legs.

5. **The accounts** (`world/accounts.py`): `KIND_BLOCK` gains `"rebase:": ("financial_other",)`. Check that the
   capital post (no instrument, `capital: True`) is not counted as a current flow anywhere and lands in
   `financial_other`, not `unclassified`; fix the placing if it does not.

6. **The households engine** (`engines/households.py`), with a new parameter in `params/households.yaml`:
   `memo_from: "1956-01"` (comment: from this month the memo is the households' money, notes and deposits together,
   and is not rescaled). Use a helper `memo_on(cfg, label, native)` like T-0095's `flows_on`.
   - **In the month `memo_from` itself**, before `dep_head` is computed: scale `self.dep` so that it sums to the
     households' money **after** the re-basing: `(1 − firm_notes_share) × N + hh_deposit_share × Dsum`, with `N` and
     `Dsum` read from the ledger as in step 3 (read the `rebase` section through `load_leg_spec()`; factor the target
     into a small function in `world/ledger.py`, `rebase_hh_money(ledger, cfg)`, used by both engines' tests). The
     shape across cells is unchanged.
   - **From `memo_from` on**, the memo is not rescaled: `self.dep = np.maximum(self.dep + sav, 0.0)`. Publish in
     `checks`: `hh3_drift_before_rescale` = `self.dep.sum()` at the start of the step less the ledger's household
     notes plus deposits (`hh/main`) at that moment (the last close); `HH-3` = 0.0 and it is no longer a reason to
     raise (keep HH-1 and HH-2 as they are). Add the indicator `hh_money_drift_lakh` (that drift, rounded to 3) and
     `hh_money_lakh` (the memo's sum after the month, rounded to 1).
   - Before `memo_from`, and in a month that is not native, everything is exactly as now.

7. **Tests** in `sim/tests/test_t0096_rebase.py`:
   - `rebase_posts` on a `Ledger` opened with fact 1's balances (plus the `rbk` and `bank` sides so I-2 holds; see
     how `test_t0095_flows.py` opens one): after `apply`, `firm` currency is 0.15 × 4,722, `gov` currency 0, `hh`
     currency 0.85 × 4,722, `hh` deposits half of 8,452 and `firm` deposits the other half; the `rbk` and `bank`
     balances are unchanged; `i3_gaps` is zero for every institution (to 1e-6); no missing legs.
   - Applying `rebase_posts` a second time gives no posts (the targets are already met).
   - A ledger with no artefact but different holdings moves the right way (the swapped-direction case).
   - `rebase_hh_money` equals the households' notes plus deposits after the posts are applied.
   - Accounts: a month with the re-basing posts has an empty `unclassified`, and its `government.net_lending`,
     `income.household_balance` and `external.overall` are the same with and without them.
   - Households: `memo_on` is false before `1956-01` and in a non-native month; a unit test of the memo update with
     and without the switch (factor the three lines into a small function if that is what makes it testable, and say
     so in the report).
   - The T-0094 and T-0095 tests still pass unchanged.

8. **One real month** (allowed, and the only run allowed). From `sim/`:
   `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m kerala_sim.world run 1956-01 1956-03 --seed 1 --tag t0096check --no-log --from world-1955-01_1955-12-steer-s1955 2>&1 | tail -5`
   It stops in January with a politics halt about the 1956 general election: expected, the month is recorded. From
   `runs/world-1956-01_1956-03-t0096check-s1955/` put in the report, for 1956-01: the `ledger.month["rebase"]` block;
   the balances after the month of `hh`, `firm` and `gov` currency and `hh`, `firm` deposits (`world/world.json`,
   `state.ledger.balances`); `i3_gaps`, `negative_stocks`, `missing_legs`; and these indicators beside their values
   in the T-0095 check run (`collab/reports/T-0095.md` or its run folder if present): `hh_unmet_lakh`,
   `hh_deprived_pct`, `hh_poverty_pct`, `hh_gini`, `hh_kappa`, `hh_saving_lakh`, `hh_money_lakh`.
   **If the run raises, an I-3 gap is above 0.01, or `hh_deprived_pct` differs from the T-0095 run by more than 0.01,
   stop and report `BLOCKED:`** (the deprived share must not depend on savings; unmet need is expected to rise).
   Do not commit the run folder (`git add` only the Scope files, the task file and the report).

## Done when
- The new tests and the T-0094, T-0095, ledger and households tests pass.
- The full suite has no new failures. Known old failure: `test_calendar.py::test_eligibility_follows_memberships`;
  `test_world_elections::test_reports_written` is intermittent. Any other failure is yours: fix it inside your scope
  or report it.
- The report has the figures of step 8 and assumption A-FL-3 as written.

## Checks to run
- From `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests/test_t0096_rebase.py tests/test_t0095_flows.py tests/test_t0094_accounts.py tests/test_ledger_legs.py tests/test_households.py tests/test_world_ledger.py -q | tail -5`
- Full suite from `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests -q -n auto --dist loadgroup | tail -15`
  (if workers run out of memory, use `-n 4`).
- No other `kerala_sim.world` command.

## Context to read first
- `AGENTS.md` (your rules); `sim/design/D15-econ-integration.md` sections 2 and 6.

## Review
Merged 2026-11-10 (user approved). opencode stopped on its free usage limit with nothing built; a Sonnet subagent built it from this file. Claude's review: only the scope files changed; full suite 1038 passed with the one known calendar failure; January 1956: households' money from 124,171 to 8,240 lakh, firms no longer overdrawn, I-3 gaps zero, published household figures unchanged. Known: unmet need does not move in the first month (the draw does not bind yet); the treasury's notes run negative again (-83 in the month) because it pays wages partly in notes and receives none.
