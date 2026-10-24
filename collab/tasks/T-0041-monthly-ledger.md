status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-4 (sim/design/D8-build-phase-A.md)
depends: T-0040 and T-0037 merged. **Claude finalises the signatures below against the merged T-0040 code before
dispatch** (the `posts` record format is T-0040's)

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
- Each month it collects `record["posts"]` (T-0040 puts them there; read them through the hook T-0040 provides, or
  through `world.history[tick.label]["posts"]` if that is the merged design) and applies them.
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
| `development` | the transfer into the Development Fund accounts; project spending (`gov_purchase:development`, `gov` to `firm`); loans received (instrument `gov_debt_ext`, `row` to `gov`); debt service |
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
<!-- Claude fills this in -->
