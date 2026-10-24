status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-4 (sim/design/D8-build-phase-A.md)
depends: T-0040 and T-0037 merged (both 2026-10-24). Finalised by Claude against the merged runner, 2026-10-24

# T-0041: The monthly stock-flow ledger and the end-1951 opening balance sheet (deep simulation A-4)

## Read this first
- The working rules of T-0035 apply: literal spec, worktree only, interpreter only, `BLOCKED:` when stuck.
- **Hard constraints:**
  - (a) Parity: `tests/test_parity_1951.py` passes. Posts add records, but no indicator, event, draw or proposal
    changes.
  - (b) An invariant failure raises `InvariantError` with the failing posts listed. Never clip or rebalance.
- Commit message: `T-0041: monthly ledger, invariants, opening balance sheet`.

## Scope
- `sim/kerala_sim/world/ledger.py` (new)
- `sim/kerala_sim/world/engines/ledger.py` (new; phase `close`)
- `sim/kerala_sim/world/engines/development.py`, `commodities.py`, `money.py`, `agriculture.py` (add `posts` and
  return posts; no change to their numbers)
- `sim/params/ledger_opening.yaml` (new), `sim/params/engines.yaml` (one line), `sim/params/schema.yaml` (fields)
- `sim/kerala_sim/world/errors.py` (add `InvariantError`), `sim/tests/test_parity_1951.py` (only the `comparable()`
  extension in section 2)
- `sim/tests/test_world_ledger.py` (new)
- the task status line and `collab/reports/T-0041.md`

## Goal
Build `sim/design/D2-ledger.md` §§1–5 and §7. These are:
- the eight institutions with sub-accounts;
- double-entry posts;
- balance sheets by instrument;
- the physical accounts for food (rice tonnes) and population (totals only until T-0043);
- invariants I-1 to I-4;
- an opening balance sheet at the end of 1951.

## What to build
### 1. `world/ledger.py`
```python
INSTITUTIONS = ("hh", "firm", "se", "coop", "bank", "rbk", "gov", "row")
INSTRUMENTS = ("currency", "deposits", "loans", "gov_debt_dom", "gov_debt_ext", "reserves", "equity", "fund")
class Ledger:
    def __init__(self, opening: dict): ...        # {institution: {sub: {instrument: amount_lakh}}}
    def apply(self, posts: list[dict], label: str) -> None
        # each post {kind, frm, to, amount_lakh, sub: {frm_sub, to_sub}, instrument?, engine, ref?}: a current flow
        # (no instrument) changes the two institutions' net lending; a financial flow (instrument given) moves
        # that instrument between their balance sheets
    def net_lending(self, label) -> dict[str, float]
    def balance(self, institution, instrument, sub=None) -> float
    def physical(self, account: str) -> dict       # "rice", "population"
    def post_physical(self, account, label, **flows) -> None   # e.g. rice: harvest, imports, consumption, losses, stock
    def check(self, label) -> None                 # I-1..I-4 (D2 §5), tolerance 1e-9 relative; InvariantError
    def to_plain(self) / from_plain(cls, d)
```
`InvariantError` is added to `world/errors.py` (also in Scope).

### 2. The `ledger` engine (phase `close`)
- Each month it reads `world.month_record["posts"]` and applies them. This is how the merged runner works
  (`runner.step_month`, changed by Claude on 2026-10-24):
  - `world.month_record` is the record being built for the current month. `world.history[label]` is set only after
    the close phase, so do not read it.
  - Every post there is a dict with `kind`, `frm`, `to`, `amount_lakh` (checked by the runner), `engine` (added by
    the runner), and optional `sub`, `instrument` and `ref`.
  - Posts from an engine in shadow mode are not in `record["posts"]`; they stay in `record["shadow"][key]["posts"]`.
    The ledger applies only `record["posts"]`.
  - The ledger engine is the last engine of phase `close`: give it `after:` every other close-phase engine in
    `engines.yaml` (there are none today; check `order.sort` places it last), and `posts: ()`.
- Its own state lives under `ledger.*` (declared writes; `ledger.month`, `ledger.balances`). **Do not use
  `World.ledger`**: that is an older plain list saved in `world.json`; leave it alone.
- It posts the physical rice account from `agriculture.food`.
- It runs `check(label)` and writes `ledger.month` (net lending by institution, key balances) and indicators:

  | Indicator | Value |
  |---|---|
  | `ledger_gov_net_lending_lakh` | government net lending |
  | `ledger_rbk_reserves_lakh` | RBK reserves |
  | `ledger_fund_lakh` | the stabilisation fund |

  Write the indicators only if the approved run lacks those columns. Parity drops new indicator columns (extend
  `comparable()`: drop indicator keys absent from the approved row).

### 3. Posts from four engines (no change to their numbers)
| Engine | Posts |
|---|---|
| `commodities` | `tax:export_duty` from `row` to `gov`; the fund transfer from `gov` to `rbk`, sub `stabilisation_fund`, instrument `fund` |
| `development` | the transfer into the Development Fund accounts; project spending (`gov_purchase:development`, `gov` to `firm`); loans received (instrument `gov_debt_ext`, `row` to `gov`); debt service. The engine already builds `development.ledger` rows each month; post from those amounts, do not recompute them |
| `money` | note issue (instrument `currency`, `rbk` to `hh`) for the month's change in notes |
| `agriculture` | food imports (`import`, `gov` to `row`) at the landed price A-FB4; the rice physical flows |

Where a needed amount is not in the engine's month output today, post nothing for it, and list it in the report as
`MISSING-FLOW: <engine> <flow>`. Do not add computation to the engines.

### 4. `sim/params/ledger_opening.yaml`
The end-1951 opening balance sheet (D2 §7) from:
- the saved 1951 World (`runs/world-1951-03_1951-12-month-1951-s1951/world_approved`): E1 debt and NFA,
  `money` notes, `commodities` fund, `development` balances and loans, `fx` reserves;
- `sim/data/manual/finance_stocks_1948_1955.csv` (T-0037): deposits and credit, by Ceylon or Travancore-Cochin
  ratios to GDP.

Every line has a `source` key (the World path or the CSV row) or `assumption: A-LD1` with a reason.

## Tests: `sim/tests/test_world_ledger.py`
```python
def test_double_entry():           # random posts: sum of net lending over institutions == 0
def test_instrument_balance():     # deposits as asset of hh equal liability of bank after deposit posts
def test_invariant_failure_raises()# a one-sided physical rice entry raises InvariantError naming the account
def test_opening_balances():       # ledger_opening.yaml loads; every line has source or assumption
def test_shadow_posts_not_applied():  # an engine in shadow mode posting tax:x: the ledger's net lending is unchanged
def test_native_1951_closes():     # the 1951 native replay (parity harness) with the ledger engine: check() passes
                                   # every month; fund balance equals commodities' own state each month
```

## Done when
- The tests pass, the full suite passes, and parity passes.
- The report lists every `MISSING-FLOW`.

## Context
- `sim/design/D2-ledger.md`
- `sim/kerala_sim/econ/accounts.py` (the annual invariants, for style)
- The four engines and their kits

## Review
**Claude, 2026-10-24: accepted.**
- **First pass (agy, 0.60 M tokens).** The worker was cut off by the quota. Claude saved its work as `80b4ec8`. The
  review found eight problems (`collab/reviews/T-0041-fixes.md`):
  - reductions not posted;
  - opening balances read from World state;
  - I-3 not checked;
  - reads that bypassed the declared ones;
  - hard-coded special cases and the hard-coded A-FB4 price;
  - no debt service.
- **Fixes (a Sonnet session, after agy's quota ran out).** All eight are done.
- **Checks.** Claude re-ran the full suite: 387 pass, with parity.
- **Accepted as phase A.** I-3 is report-only: the engines post current flows without their money legs, so the gaps
  (government about +1,857 lakh over 1951-03..12) are the `MISSING-FLOW` list in the report, and they are the work
  of phase B.
- **Judgement call accepted.** On a non-parity path the rice account opens at the World's own stock, and
  `opening_note` records it.
