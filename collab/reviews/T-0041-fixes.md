# T-0041 review: fixes before merge (Claude, 2026-10-24)

The worker was cut off by the agy quota after 28 minutes (0.60 M tokens). Claude saved its uncommitted work as
commit `80b4ec8` on `agy/T-0041`. The 19 tests in `test_world_ledger.py`, `test_parity_1951.py` and
`test_world_contract_v2.py` pass. The review found the problems below. Fix each one, keep the hard constraints of
the task file (parity; never clip or rebalance), and commit after each numbered item.

1. **Postings that drop the negative direction.** Each case breaks the stock it feeds once the flow reverses.
   - `money`: note issue is posted only when the change in notes is positive. Post contractions too, as a
     `repay`-type movement (`rbk` and `hh` both decrease).
   - `commodities`: the fund post nets duty against releases and posts only when the net is positive. Post the
     gross flows separately:
     - the duty transfer into the fund (`gov` to `rbk`, sub `stabilisation_fund`, instrument `fund`, increase);
     - releases out of it (decrease).

   Add a test that pushes a month with a release larger than the duty, and a month where notes contract. Each test
   must check that the ledger balance still equals the engine's own state.
2. **Special cases in `Ledger.apply`.** The `rbk`→`gov` `stabilisation_fund` branch is hard-coded. Replace it with
   one rule driven by the post: an optional `"direction": "increase" | "decrease"` key (default: transfer if both
   sides are the same, increase if they differ). Remove the `kind in ("repay", "withdraw")` special case in favour
   of `direction`. Update the four engines' posts to say `direction` where it is not the default.
3. **I-3 is not checked.** D2 §3 says stocks follow flows. Check, per institution and month:
   - the change in its net financial assets over the month (assets − liabilities, all instruments) equals its net
     lending from current posts plus capital transfers posted with `"capital": true`, to 1e-9;
   - where an engine posts a current flow without the matching financial leg, the difference is reported, not
     hidden.

   If the four engines' posts cannot satisfy I-3 yet, because they post a current flow without its money side, do
   not invent the money side. Make I-3 a **report-only** check this phase, listing each institution's gap per month
   in `ledger.month["i3_gaps"]`. Name it in the report as `MISSING-FLOW` entries.
4. **The opening balance sheet comes from `ledger_opening.yaml`**, as the task says, not from whatever is in the
   World state on the first month.
   - Keep the yaml, with its `source` / `assumption` keys, and load it in `init` always.
   - Delete the state-reading branch in `LedgerEngine.init` that backs out the month's flows.
   - The parity replay starts from the saved 1950 World at 1951-03. If the yaml is the end-1951 sheet, the ledger
     cannot open at 1951-03 from it. In that case add a second dated sheet in the same yaml (`opening:
     {"1951-03": ..., "1952-01": ...}`), each line sourced the same way, and have `init` take the latest date ≤
     tick.
5. **Reads bypass the declared ones.** `LedgerEngine.init` reads `commodities`, `money`, `development` and
   `agriculture` state through `world.state[...]` directly. After item 4 it should read only what it declares,
   through `world.get(path, self.key)`.
   - `reads`: `agriculture.food`; plus `commodities.month` and `money.month` if the fund and note checks of the
     test need them.
   - Remove `after = ()`; nothing needs it.
6. **The A-FB4 price is a constant in `agriculture.py`.** Read it from `sim/params/econ_benchmark_1948.yaml`
   (`rice_import_cost_rs_t`, A-FB4) or the param tree, not `0.006` in code.
7. **Debt service.** `development` posts no debt service. If the amount is in its month output, post it (`gov` to
   `row`, interest as a current flow, principal as `gov_debt_ext` decrease). If not, list it as `MISSING-FLOW`.
8. **The report** `collab/reports/T-0041.md`:
   - what was built;
   - every `MISSING-FLOW`;
   - the I-3 gap summary;
   - test counts, with the full suite and parity;
   - the task status line `done`.

Commit message for the last commit: `T-0041: monthly ledger, invariants, opening balance sheet`.
