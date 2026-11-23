# Ledger (`sim/kerala_sim/core_v3/ledger.py`)

**Switch:** always on (no lever). The constructor argument `cash_share` (default 0.6079) is the share of a payment between two bank-deposit holders that settles in notes.
**V3-numbers:** V3-53 (informal sector padding, see the constructor), V3-249 (`fund_move`), V3-233 (households' portfolio uses `pay` and `to_currency`). **Design source:** D2 section 5 invariants (I-1 to I-6), ported to v3.

## Purpose
The one balance sheet of core v3. It holds every position as a signed matrix (institution x instrument; assets positive, liabilities negative), so that each instrument sums to zero over institutions by construction. Every payment is settled in a medium (bank deposit, treasury deposit, foreign exchange, or notes held between private holders), and the settlement legs move reserves when money crosses media (bank system, treasury, abroad). It checks the invariants that the year cycle relies on.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `pos` | institutions x instruments, Rs lakh | signed positions (the full matrix; padded for institutions added later, V3-53) |
| `cash_share` | share | fraction of a bank-to-bank payment settled in notes (constructor argument) |
| `nl` | vector over institutions, Rs lakh | net lending of the month (the sum of current flows) |
| `nfa0` | vector, Rs lakh | net financial assets at the start of the month (valuation changes adjust it) |
| `posts` | list of (kind, from, to, amount) | the month's flows, as executed |
| `by_kind` | dict | total executed amount by kind |

Institutions (`state.INSTITUTIONS`): `hh`, `firm`, `se`, `coop`, `bank`, `gov`, `rbk`, `row`, `inf` (informal, V3-53). Instruments (`state.INSTRUMENTS`) include `deposits`, `currency`, `reserves`, `loans`, `gov_debt_dom`, `gov_debt_ext`, `chitty`, `equity`, `fund`, `small_sav` (V3-233).

## Model
- **Stock-flow-consistent (SFC) double-entry ledger.** Every payment is a post between two institutions in one instrument, so each instrument nets to zero over institutions. Invariants of D2 section 5 (I-1 to I-6, named in the facts sheet). Source: D2 section 5 (project design note).
- **Invariant I-1 (net lending sums to zero):** `sum_i NL_i = 0` over institutions, each month.
- **Invariant I-2 (instruments balance):** for each instrument `x`, `sum_i P_i,x = 0`, where `P` is the signed position (assets positive, liabilities negative).
- **Invariant I-3 (stocks follow flows):** `dNFA_i = NL_i` for each institution, where NFA is net financial assets.
- **Settlement legs (ad hoc rule):** a payment moves reserves when it crosses media (bank system, treasury, foreign exchange): `reserves_bank -> treasury -> abroad` as the payment routes.
- **Annual close (I-6):** the 12 months sum to the closed year (`tick.annual_close`).
- No lever sets a quantity here; the ledger records the flows from the other cores.

## How it works (each month; yearly steps marked)
1. **Month start (`begin_month`).** `nl` is zeroed, `nfa0` is the sum of each institution's positions, `posts` and `by_kind` are cleared.
2. **Media (`MEDIUM`).** `hh`, `firm`, `se`, `coop`, `inf` settle in deposits (`bd`); `bank` settles in `bank`; `gov` and `rbk` in treasury deposits (`td`); `row` in foreign exchange (`fx`).
3. **Pay (`pay(frm, to, a, cash)`).** A negative amount is reversed. For a bank-deposit to bank-deposit payment, `a_cash = cash_share x a` moves currency; the rest `a_dep` moves deposits (`_out` from the payer, `_in` to the payee). Reserves follow the media change: bank to non-bank moves reserves from bank to RBK; to foreign exchange, the RBK pays out reserves to `row`.
4. **Flow (`flow(kind, frm, to, a)`).** A current post: settles with `pay`, then `nl[frm] -= a` and `nl[to] += a`, and records the post.
5. **Financial operations (no change in net financial assets).**
   - `loan(lender, borrower, a)`: a new deposit for the borrower; both sides' `loans` move by `a` (repayment when `a < 0`).
   - `bond(holder, a, ext)`: government debt sold to a holder (`gov_debt_dom` or `gov_debt_ext`); payment in deposits; redemption when `a < 0`.
   - `fund_move(a)`: treasury deposits become the Commodity Stabilisation Fund claim (`fund` instrument); used by `export_slide` (V3-249).
   - `to_currency(holder, a)`: holder converts deposits to notes; banks and RBK adjust reserves.
6. **Derived quantities.** `bank_reserves`, `fx_reserves` (minus row reserves), `notes` (minus RBK currency), `bank_deposits`, `bank_loans`.
7. **Invariants (`check(label)`, every month).**
   - I-1: `sum(nl) = 0` (tolerance 1e-9, scaled).
   - I-2: each instrument column sums to zero over institutions.
   - I-3: change in net financial assets equals net lending, per institution (`d_nfa - nl`, scaled).
   - Negative positions reported (not an error) for private deposits and currency, bank and RBK reserves, foreign exchange reserves and the treasury deposit.
   - Any non-finite position raises.
   - I-4 (rice account) and I-6 (12 months add up) are in other modules (`tick.annual_close`).

## Inputs
| From | What |
|---|---|
| every core | `sim.m["posts"]` (the flows), executed in `finance.post` by `flow` |
| `finance` | `bond`, `loan`, `to_currency`, `pay` (financial side) |
| `export_slide` | `fund_move` |
| `portfolio` | `pay`, `to_currency`, `flow` (households' money, gold, small savings) |
| Levers | none read directly |

## Outputs
| To | What |
|---|---|
| `finance`, `portfolio`, `export_slide` | the balance sheet (`p(inst, instr)`), reserves and cover inputs |
| `sim.state` | `pos`, `nl`, `nfa0` carried month to month |
| report | the invariant values returned by `check` (`I-1`, `I-2`, `I-3`, `negative`) |

## Levers
None. The only parameter is the constructor argument `cash_share` (0.6079), which is a constant in the code, not a lever in `sim/policy/params/core_v3.yaml`.

## Calibration and data
- The opening balance is passed to the constructor as the matrix `pos` (built from the approved World's 1961-12 balance sheet, by `finance.calibrate` on `sim.ledger`).
- `cash_share` 0.6079 is the cutover share of notes in bank-to-bank settlement. Source not stated in the file; treat as a calibrated constant from the 1961 currency and deposit split (`cal["cur_share"]` in finance uses the same balances).
- No estimates in this module.

## Tests
Not determined from the permitted sources. The docstring states that I-1 to I-3 are tested every month (`ledger.check` is called by the year run). See `sim/tests/` for the list.

## Known faults, held items and policy decisions
- **None open in this module** as far as the permitted sources show.
- **Note (design):** the ledger cannot make a negative position an error; it reports them (`negative`). A breach of the reserve floor is handled by `finance` (V3-85), not here.
- **Note (V3-53):** a state saved before the informal sector (`inf`) is padded with empty rows and columns, so old states load.
