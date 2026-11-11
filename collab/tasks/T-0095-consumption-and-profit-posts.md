status: done
runner: cli
model: opencode/deepseek-v4.1-flash-free
created: 2026-11-10 by Claude

# T-0095: Consumption and profit posts (D15 phase 1, part a)

## Goal
Households receive wages in the ledger and never pay for what they consume, so their balances pile up and firms run
an overdraft (D15 finding F2). From **January 1956** the `households` engine posts the cells' consumption (households
to firms) and the profits the cells already count as income (firms to households), the ledger lets a household pay
part of a purchase in notes, and the national accounts show spending beside output. **No approved year changes: every
new behaviour is switched on by a month in `params/households.yaml`.** Design: `sim/design/D15-econ-integration.md`
section 6, "Phase 1", items 1, 2, 3 and 8. Items 4 to 7 are later tasks (T-0096, T-0097): do not start them.

## Scope (the only files you may create or change; one path per bullet)
- `sim/kerala_sim/world/ledger.py`
- `sim/params/ledger_legs.yaml`
- `sim/kerala_sim/world/engines/households.py`
- `sim/params/households.yaml`
- `sim/kerala_sim/world/accounts.py`
- `sim/tests/test_t0095_flows.py`
- `sim/tests/test_t0094_accounts.py`
- `collab/reports/T-0095.md`

## Facts you can rely on (Claude checked them in the code on 2026-11-10)
1. `households.step` (`engines/households.py`) computes, for the month: `income` (Rs lakh by cell, after direct tax),
   `cons` (consumption, Rs lakh by cell, already scaled to the plan), `sav = income - cons`, `surp` (the profits and
   mixed income the cells receive, Rs lakh by cell, after the retained share), `rent` (sums to zero over the cells)
   and, further down, `spend_g` (spending per head by good, shape (cells, goods)) with `Pf` (persons by cell).
   The goods are `cfg["goods"]`: rice, other_food, clothing, fuel_light, housing_services, other.
2. The cells' income is: posts paid to `hh` that month (wages, transfers, remittances, interest) less `tax:` posts
   paid by `hh`, plus `surp`. `surp` is **not posted** today. Consumption is **not posted** today.
3. Households already post two small payments themselves: `sales:firms_agent` (hh to firm, from the `firms_agent`
   engine) and `import` with `frm == "hh"`. In June 1955 they were Rs 1.1 and Rs 7.0 lakh against consumption of
   about Rs 2,400 lakh.
4. The ledger's pay rule (`Ledger._pay_legs`, `world/ledger.py`): a payer other than a household that pays a
   household under a rule with `cash: true` pays `cash_share` (0.6079, A-LD2) in currency and the rest in deposits.
   A household that pays always pays in deposits only. `sales:firms_agent` has `cash: true` and a household payer, so
   today it moves deposits only. **That must stay so** (it is in approved years).
5. The household engine declares `posts = ()`. `firms_agent.py` shows how an engine returns posts in its `Result`.
6. `world/accounts.py` (T-0094) classes every post by the table `KIND_BLOCK`; a kind it does not know lands in
   `unclassified`, and `tests/test_t0094_accounts.py` requires `unclassified` to be empty on the 1955 fixture.
7. Sector keys: `rice_food`, `plantations`, `coconut_coir`, `cashew`, `fisheries`, `forestry_mining`,
   `other_traditional`, `modern_mfg`, `construction_utilities`, `trade_transport_tourism`, `finance_realestate`,
   `public_admin_edu_health`.

If a fact does not hold when you read the code, **stop and report it** (`BLOCKED:`).

## Steps
1. Read first: `sim/kerala_sim/world/engines/households.py` (all of `step`), `sim/kerala_sim/world/ledger.py` lines
   80 to 215 (`_match_rule`, `_pay_legs`, `legs_for`, `delta_after`), `sim/params/ledger_legs.yaml`,
   `sim/kerala_sim/world/engines/firms_agent.py` (how posts are returned), `sim/kerala_sim/world/accounts.py`,
   `sim/tests/test_ledger_legs.py` and `sim/tests/test_households.py` (how the tests build their inputs).

2. **The ledger: a household may pay in notes** (`world/ledger.py`, `_pay_legs`). Add a rule flag `cash_payer`.
   When the rule has `cash_payer: true`, the payer is `hh`, and the payee is none of `hh`, `rbk`, `bank`, `row`,
   `gov`: `cash = amount × cash_share`, the deposit legs carry `amount − cash`, and one leg moves the notes from the
   household to the payee: `self._leg(kind, "hh", payee, cash, "currency", "transfer")`. Every other case is exactly
   as now. Do not change what `cash: true` does. `delta_after` must give the same result as `apply` for the new legs
   (it should, if it uses `legs_for`; check it and test it).

3. **Leg rules** (`params/ledger_legs.yaml`), with a `# T-0095` comment and a `why`:
   - `{kind: "consumption:", type: pay, cash_payer: true}`
   - `{kind: "profit:", type: pay, cash: true}`
   Add a short paragraph under A-LD2 naming assumption **A-FL-2 (weak)**: a household pays the same share in notes
   (`cash_share`) as it receives; there is no source for the split of payments, the stock ratio stands in.

4. **Parameters** (`params/households.yaml`), with comments:
   - `flow_posts_from: "1956-01"`: the first month the engine posts consumption and profits.
   - `goods_to_sector` (assumption **A-FL-1, weak: Claude's judgement, no source; in this phase the sector is a label
     and drives nothing**):
     ```yaml
     goods_to_sector:
       rice:             {rice_food: 0.80, trade_transport_tourism: 0.20}
       other_food:       {rice_food: 0.40, fisheries: 0.15, coconut_coir: 0.15, plantations: 0.05, trade_transport_tourism: 0.25}
       clothing:         {other_traditional: 0.50, modern_mfg: 0.30, trade_transport_tourism: 0.20}
       fuel_light:       {forestry_mining: 0.50, construction_utilities: 0.20, modern_mfg: 0.10, trade_transport_tourism: 0.20}
       housing_services: {finance_realestate: 0.80, construction_utilities: 0.20}
       other:            {trade_transport_tourism: 0.50, modern_mfg: 0.20, other_traditional: 0.20, finance_realestate: 0.10}
     ```
     Each row sums to 1 (test it).

5. **A pure function** at module level in `engines/households.py` (so it can be tested without a World):
   `flow_posts(cons_total, good_totals, drawings, already_paid, bridge) -> list[dict]`
   - `cons_total`: the cells' consumption of the month, Rs lakh. `good_totals`: `{good: amount}` (any scale; only the
     shares are used). `drawings`: Rs lakh. `already_paid`: Rs lakh households have already posted this month as
     current payments other than tax. `bridge`: `goods_to_sector`.
   - Consumption to post: `c = max(cons_total − already_paid, 0.0)`. For each good and each sector of its bridge row:
     `{"kind": "consumption:<good>", "frm": "hh", "to": "firm", "sector": <sector>, "amount_lakh": round(c × share of the good × bridge weight, 6)}`.
     Leave out posts of zero. If `good_totals` sums to zero, post nothing for consumption.
   - Drawings: when `drawings > 0`, one post `{"kind": "profit:drawings", "frm": "firm", "to": "hh", "amount_lakh": round(drawings, 6)}`.

6. **The engine** (`Households.step`). Only when `tick.label >= cfg["flow_posts_from"]` **and** the engine's mode is
   native (`native` is already computed in `step`):
   - `already_paid` = the sum of this month's posts (`world.month_record["posts"]`, the list `step` already reads)
     with `frm == "hh"`, a kind that does not start with `tax:`, no `instrument` key and no truthy `capital` key.
   - `good_totals[g]` = `(spend_g[:, i] * Pf).sum()` for each good.
   - `drawings` = `float(surp.sum())`.
   - Return the posts in the `Result` (`posts=`), and set the class attribute `posts = ("consumption:", "profit:drawings")`.
   - Add to the `households.month` dict a key `flows`: `{"consumption_posted_lakh", "already_paid_lakh",
     "drawings_lakh", "saving_lakh"}` (`saving_lakh` = `float(sav.sum())`), and the indicators
     `hh_saving_lakh` and `hh_cons_posted_lakh` (rounded to 3). Before the switch month add neither.
   - Change nothing else: `cons`, `kappa`, the deposits memo, HH-1/2/3 and every published number stay as they are.

7. **The accounts** (`world/accounts.py`):
   - `KIND_BLOCK`: add `"consumption:": ("income", "expenditure")` and `"profit:": ("income",)`.
   - `income` gains: `consumption` (a dict by kind for `consumption:` posts), `consumption_total` (every current post
     paid by `hh` that is not a `tax:` post: the new posts, `sales:firms_agent` and households' own imports),
     `drawings` (current `profit:` posts paid to `hh`).
   - A new block `expenditure`: `consumption` (= `income.consumption_total`), `consumption_by_sector` (the
     `consumption:` posts by `sector`), `government` (current `gov_purchase:` posts plus `wage:public`), `exports`,
     `imports`, `posted_demand` (consumption + government + exports − imports), `output` (the output total, `None`
     without the channel), `not_posted` (`output − posted_demand`, `None` without the channel: private investment and
     stock changes, which no engine posts yet).
   - `gaps`: leave out the consumption line in a month that has at least one `consumption:` post.
   - `SOURCES` gains `expenditure`. `year_accounts` sums the new block like the other flow blocks.
   - The engine file `engines/accounts.py` is not in scope and needs no change.

8. **Tests** in `sim/tests/test_t0095_flows.py`:
   - Ledger: with the project's leg spec loaded (see `test_ledger_legs.py`), a post `consumption:rice` of 100 from
     `hh` to `firm` moves 60.79 of currency from `hh` to `firm` and 39.21 of deposits; `hh` net financial assets fall
     by 100 and `firm`'s rise by 100; the ledger's own checks (I-2, I-3) pass for the month; `delta_after` agrees
     with `apply`. A post `profit:drawings` of 100 from `firm` to `hh` does the reverse.
   - Ledger: `sales:firms_agent` from `hh` to `firm` still moves deposits only (the approved behaviour).
   - `flow_posts`: the consumption posts sum to `cons_total − already_paid` (to 1e-4); the shares by good follow
     `good_totals`; `already_paid > cons_total` posts no consumption; zero drawings posts no profit; every post has
     `kind`, `frm`, `to`, `amount_lakh`, and consumption posts a `sector` from fact 7.
   - `goods_to_sector` rows each sum to 1 and name only known goods and sectors.
   - Accounts: on a hand-made month (wages 100 to `hh`, `profit:drawings` 20, `tax:direct` 5, `consumption:rice` 90
     with a sector, `sales:firms_agent` 2): `consumption_total` 92, `drawings` 20, `household_balance` 23,
     `unclassified` empty, the consumption gap gone; without the consumption post the gap is listed.
   - Accounts: `year_accounts` sums `expenditure`.
   - The 1955 fixture gives the same numbers as before for the blocks T-0094 built (the T-0094 tests still pass
     unchanged; edit `test_t0094_accounts.py` only if a test there must learn of the new block, and say why).
   - Engine switch: with a label before `flow_posts_from` the engine returns no posts (use the smallest harness
     `test_households.py` already has; if there is none that steps the engine, test the gate through a small helper
     you factor out, and say so in the report).

9. **One real month** (allowed, and the only run allowed). From `sim/`:
   `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m kerala_sim.world run 1956-01 1956-03 --seed 1 --tag t0095check --no-log --from world-1955-01_1955-12-steer-s1955 2>&1 | tail -5`
   It stops in January with `HALT at 1956-01 (politics): general election due in 1956`. That is expected: the month
   record is written. Read `runs/world-1956-01_1956-03-t0095check-s1955/months.json` and put in the report, for
   1956-01: the consumption posted, drawings, `already_paid`, `hh_saving_lakh`, `acc_hh_balance_lakh`, the difference
   between the last two with the post kinds that explain it, and the ledger's missing legs, negative stocks and I-2 /
   I-3 results (`indicators` starting `ledger_`). **If the difference is more than 1 percent of consumption, or the
   run raises, stop and report `BLOCKED:`.** Do not commit the run folder (`git add` only the Scope files).

## Done when
- The new tests and the T-0094 tests pass.
- The full suite has no new failures. Known old failure: `test_calendar.py::test_eligibility_follows_memberships`;
  `test_world_elections::test_reports_written` is intermittent. Any other failure, including a parity or replay
  test, is yours: fix it inside your scope or report it.
- The report has the January 1956 figures of step 9 and the two assumptions (A-FL-1, A-FL-2) as written.

## Checks to run
- From `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests/test_t0095_flows.py tests/test_t0094_accounts.py tests/test_ledger_legs.py tests/test_households.py -q | tail -5`
- Full suite from `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests -q -n auto --dist loadgroup | tail -15`
  (if workers run out of memory, use `-n 4`).
- No other `kerala_sim.world` command (`approve`, `kickoff`, a steering run).

## Context to read first
- `AGENTS.md` (your rules); `sim/design/D15-econ-integration.md` sections 2 and 6.

## Review
Merged 2026-11-10 (user approved), with T-0096. Claude's review: only the scope files changed; full suite 1029 passed with the one known calendar failure; January 1956 check run: consumption posted 4,615 lakh, drawings 1,982, households' posted balance equal to the cells' saving (147.6). Built by opencode (deepseek-v4.1-flash-free).
