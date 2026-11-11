status: done
runner: subagent (Sonnet)
created: 2026-11-10 by Claude

# T-0099: Post the food department's trading account (ration sales and home procurement) from 1956-01

## Goal
The treasury pays for every tonne of imported rice (`import`, gov to row: Rs 1,555 lakh in 1955) but nothing is posted
when households buy their ration (about 61,000 t a month at the issue price: about Rs 4,000 lakh a year) or when the
food department buys home-grown rice for the ration. So the ledger shows a government deficit of Rs 1,804 lakh in 1955
against a budget deficit of Rs 55 lakh (`collab/reports/T-0097.md`). From **January 1956** the `agriculture` engine
posts the two missing flows. **Nothing changes before 1956-01.**

## Scope (the only files you may change or create)
- `sim/kerala_sim/world/engines/agriculture.py`
- `sim/params/agriculture_v2.yaml`
- `sim/kerala_sim/world/ledger.py`
- `sim/params/ledger_legs.yaml`
- `sim/kerala_sim/world/accounts.py`
- `sim/tests/test_t0099_ration_posts.py`
- `collab/reports/T-0099.md`

## Read only these
- `sim/kerala_sim/world/engines/agriculture.py` lines 205–245 (the native month: `food`, the `import` post, `rline`,
  the `Result`) and line 80 (`posts = (...)`).
- `sim/kerala_sim/world/kits/ration.py` lines 1–60 (`MAUNDS_PER_TONNE`, `month_line`).
- `sim/kerala_sim/world/ledger.py`, the function `_pay_legs` only.
- `sim/params/ledger_legs.yaml`, the `rules:` list only (last 60 lines).
- `sim/kerala_sim/world/accounts.py` lines 25–60 (`KIND_BLOCK`).
- `sim/kerala_sim/world/engines/households.py`: only the function `flows_on` (the pattern for the switch) .
- `sim/tests/test_t0095_flows.py` lines 1–60 (how a test opens a `Ledger` with the leg rules).

## Facts (checked by Claude; do not re-derive)
- `rline` = `rt.month_line(...)` has `quantity_t` (the month's ration, tonnes), `issue_price` and
  `economic_cost_rs_maund` (Rs a maund). `food["imports_t"]` is the month's rice imports, tonnes.
- December 1955: quantity 61,342.6 t, issue price 20.32, economic cost 18.5533.
- `_pay_legs` has a `cash_payer` branch (T-0095): a household paying under a rule with `cash_payer: true` pays
  `cash_share` in notes, unless the payee is one of `hh`, `rbk`, `bank`, `row`, `gov`.
- The households engine counts every current non-tax post paid by `hh` this month as consumption already paid, and
  `agriculture` runs before it, so a ration sale is netted out of the consumption posts automatically.

## Steps
1. `params/agriculture_v2.yaml`, in the `ration:` section: `trading_posts_from: "1956-01"`, with a comment naming
   assumption **A-RT9 (weak, Claude 2026-11-10)**: the food department sells the ration at the issue price and buys
   whatever it rations beyond the month's imports from home growers at the kit's economic cost; stocks carried between
   months are ignored.
2. `agriculture.py`: a module-level pure function
   `ration_trading_posts(quantity_t, imports_t, issue_price, economic_cost_rs_maund) -> list[dict]`:
   - sale: `{"kind": "sales:ration", "frm": "hh", "to": "gov", "amount_lakh": quantity_t × MAUNDS_PER_TONNE × issue_price / 1e5}`;
   - procurement, for `max(0, quantity_t − imports_t)` tonnes at the economic cost:
     `{"kind": "trade:ration_procurement", "frm": "gov", "to": "firm", "sector": "rice_food", "amount_lakh": ...}`;
   - amounts rounded to 6; a post of zero is left out.
   In the native month (the block you read), when `tick.label >= trading_posts_from` and
   `world.mode_of(self.key, tick.year) == "native"`, add these posts to the `Result`'s posts, add the two kinds to the
   class's `posts` tuple, and add the indicators `ration_sales_lakh` and `ration_procurement_lakh` (rounded to 3).
3. `ledger.py` `_pay_legs`: remove `"gov"` from the `cash_payer` exclusion list (a household may pay the treasury in
   notes). Change nothing else there.
4. `ledger_legs.yaml` rules, with `# T-0099` comments:
   `{kind: "sales:ration", type: pay, cash_payer: true, why: ...}` and `{kind: "trade:", type: pay, why: ...}`.
5. `accounts.py` `KIND_BLOCK`: `"sales:ration": ("income", "government")` and `"trade:": ("government",)`. Check that
   `expenditure.government` still counts only `gov_purchase:` and `wage:public` (procurement for resale is not
   government consumption); fix it if not.
6. Tests (`tests/test_t0099_ration_posts.py`, about eight short tests): the function's two amounts for the December
   1955 figures with imports 0 and with imports 60,000 and with imports above the quantity; a `sales:ration` post of
   100 moves 60.79 of notes from `hh` to `gov` and 39.21 from `hh` deposits to the treasury, I-3 gaps zero, no missing
   legs; `trade:ration_procurement` of 100 raises `firm` deposits by 100; accounts: both kinds classified,
   `unclassified` empty, `expenditure.government` unchanged by the procurement post.
7. Checks, from `sim/`, with `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`:
   - `-m pytest tests/test_t0099_ration_posts.py tests/test_t0095_flows.py tests/test_t0096_rebase.py tests/test_t0094_accounts.py -q | tail -3`
   - once, at the end: `-m pytest tests -q -n auto --dist loadgroup | tail -3` (10-minute timeout). The only known
     failure is `test_calendar.py::test_eligibility_follows_memberships`.
   - one real month: `-m kerala_sim.world run 1956-01 1956-03 --seed 1 --tag t0099check --no-log --from world-1955-01_1955-12-steer-s1955 2>&1 | tail -3`
     (it stops in January on the unset 1956 election: expected). From the run's `months.json`, 1956-01 `indicators`,
     report: `ration_sales_lakh`, `ration_procurement_lakh`, `acc_gov_net_lending_lakh`, `hh_cons_posted_lakh`,
     `hh_saving_lakh`, `acc_hh_balance_lakh`; and from `world/world.json` `state.ledger.month`: `i3_gaps`,
     `missing_legs`, `overdrafts`. Extract with a short snippet; never print a file.
8. Report (`collab/reports/T-0099.md`, at most 50 lines): what changed, the figures of step 7, test results, doubts.
   Set this file's first line to `status: done`. Commit on the current branch: `git add` the Scope files and this
   file only (not the run folder), message `T-0099: <summary>`.

If a fact does not hold, the run raises, an I-3 gap exceeds 0.01, or `acc_hh_balance_lakh` differs from
`hh_saving_lakh` by more than 1% of consumption: stop, write `BLOCKED: <why>` in the report, commit, report back.

## Review
Merged 2026-11-10 (user: take the recommended steps). Built by a Sonnet subagent (9cee3fb). Claude's review: in scope; January 1956: ration sales 334.8 lakh, procurement 7.4, the government's posted balance from -284 to +43, households' balance still equal to the cells' saving. Claude changed one T-0095 test to follow the rule change (a household may pay the treasury in notes).
