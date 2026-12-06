# D46: Export-led investment (1963 builds, after A19)

Status: **draft for the user's review** (2026-12-06). Written by Claude in the main session. It follows from the 6C look-ahead
(`collab/core-v3/THIRD-PLAN-LOOKAHEAD-1963-72.md`) and Neon's review (`collab/core-v3/gemini/raw/structural_engine_review.md`, section 3).

## 1. The fault

The A19 export book (`econ-world::book_orders`, D-225) sells abroad only from capacity added since the 1962 cutover, and never more than
that capacity. Plant is added only by the home-market rule (`econ-firms::desired`):
- **Pull:** utilisation against target, plus the *home* margin's return over the real rate and a risk premium.
- **Trend term:** the economy's trend growth.

So export orders can fill plant that exists, but nothing builds plant for export. Three gaps:

1. **No export pull on investment.** The pull uses the home price. A recipe whose export price beats its cost, but whose home market is
   small, never expands.
2. **No pioneer plant.** A recipe with no capacity is skipped (`cap <= 0 → continue`). A newly opened line (apparel, canning) starts
   only if the Plan, a steer or foreign investment happens to build it.
3. **Lenders see the home margin.** `underwrite` sizes the loan on the home margin, so an export project looks unbankable even when it
   is profitable abroad.

Evidence:
- Package (a) grows 4.1% a year with the book on and 4.3% with it off.
- Manufacturing goes from 7% to 8-10% of output by 1972.
- Exports fall from 23% to 15-17% of GDP.

Classification: **engine fault** (a missing channel). The real appreciation and high tariffs in the packages are separate **policy**
settings (section 7).

## 2. The idea

For a small price-taker in world markets (Kerala's share of world light manufactures and frozen prawns is well under 1%), demand at the
world price is not the limit. What limits it:
- **Profitability:** the export price, net of duties and freight, against unit cost. The exchange rate, wages, productivity and input
  prices all move it.
- **Market entry:** buyers, quality and marketing networks. A line's exports can grow only so fast.
- **Finance and inputs:** own funds, the development bank, foreign investment, the capital-goods licence, labour.

Price-makers are different: cashew, coir and pepper already have a world demand curve in the world block. Expanding them lowers their
price, so they limit themselves.

## 3. Mechanism (all under `export.inv_on`, off before 1963-01)

**3.1 Which lines.** The nine A19 book recipes (`BOOK`, with their orientation chi and group), when unlocked and open:
- unlocked: the path or era gate;
- open: the book's policy gate. That gate already decides whether a line is open, so no new canon lever is needed.

**3.2 The export margin.** For each line r, every month:

    profit_x[r] = (P_exp_net[g] − UC[r]) × 12 × u_t / capital_per_unit[r]

- `P_exp_net` is the book's net export parity (world price × rate × (1 − export duty + export subsidy) − freight). It is already
  computed in the quote.
- `u_t` is the firms' target utilisation.
- Before a line's first month of production, `UC` is the recipe's standard unit cost (base price / (1 + markup)), as in the book.

**3.3 Market access.** The access ceiling `A[r]`, in output units a month:
- It opens at the pioneer plant's capacity × `u0` (the book's opening utilisation).
- It grows each month at `export.access_growth[group] / 12` when last month's orders filled at least 90% of it (a track record).
- It stays still otherwise.
- Price-makers have no ceiling: their world price limits them.

The book's cap becomes:

    orders[r] ≤ min(chi × (K[r] − K0[r]) × u0, A[r])

So orders still never exceed the plant; the access ceiling is a second limit. The ceiling is the "export target" a Korean-style system
pushes up, through the market-entry ramp under the export test or a free-trade zone (as in the book).

**3.4 The export pull.** In `firms::desired`, for a line with capacity:

    pull_x = alpha_x × (profit_x − real_rate − risk_x)
    gap    = (A[r](t + build_months) / u_t / chi) − K[r] − pipeline[r]

- If `pull_x > 0` and `gap > 0`, add an export expansion wish of `min(gap, book × clamp(kappa × pull_x, 0, max_monthly_invest))`.
  It sits on top of the home-market wish; no double count, because the home wish already prices the home part.
- `A[r](t + build_months)` is the ceiling projected at its growth rate: firms build for the market they expect when the plant is ready.
- A line's capacity grows at most `export.max_growth` a year: the gap is cut to `K × max_growth / 12`.

**3.5 Pioneer plants.** An open, unlocked line with no capacity, and with `profit_x > real_rate + risk_x + export.pioneer_hurdle` at
standard cost, gets one pioneer plant (the recipe's minimum plant size, `export.pioneer_units` units a month). The builder is:
- a foreign firm, through the FDI pool, if a free-trade zone is open (`fdi.ftz` > 0);
- otherwise the modern manufacturing pool (`modern_mfg_pool`), financed through 3.6.

At most one pioneer per line per `export.pioneer_gap_months` (24).

**3.6 Finance.** Export wishes go through the existing chain: own funds, then development-bank refinance, then a bank term loan.
- With `dfi.export_test_on`, the development bank's refinance takes export-pulled projects first.
- `underwrite` uses the export margin for the export part of a project (a weighted margin: chi × export + (1 − chi) × home). An export
  project becomes bankable when it pays abroad.
- Foreign investment: `export.fdi_share` (0.5) of the FDI pool goes to open book lines whose ceiling is above their capacity, before
  the pool's existing recipe choice.

**3.7 Limits (already in the engine).**
- The capital-goods licence scales what is built (`licence_scale`).
- Wages rise with labour demand and raise unit cost.
- Productivity and the infrastructure multipliers lower it.
- Bank credit room and leverage cap the loans.

Together these make the channel self-limiting: an appreciating rupee or rising wages close the margin and the pull stops.

## 4. Levers (`sim/policy/params/core_v3.yaml`, routed by the bridge)

| Lever | Unit | Default | Range | From | Source / note |
|---|---|---|---|---|---|
| `export.inv_on` | 0/1 | 0 (1 from 1963-01) | 0-1 | 1963 | switch |
| `export.alpha_x` | multiple of `alpha_profit` | 1.0 | 0.5-2.0 | 1963 | GUESS: same response to profit as at home |
| `export.risk_x` | /yr | 0.04 | 0.0-0.10 | 1963 | GUESS: export risk premium over the home premium |
| `export.access_growth.light` | /yr | 0.35 | 0.15-0.50 | 1963 | ESTIMATE (approximate): Korea's exports grew about 40% a year in 1962-71 and Taiwan's about 25% in the 1960s, from tiny bases; **check before relying** |
| `export.access_growth.prawns` | /yr | 0.25 | 0.10-0.40 | 1963 | ESTIMATE: the 1960s US and Japan frozen-shrimp boom (Neon's 9.5% world demand plus share gain) |
| `export.access_growth.cashew` / `.coir` | /yr | 0 (price-maker) | — | — | the world price limits them |
| `export.max_growth` | /yr of capacity | 0.40 | 0.20-0.60 | 1963 | GUESS: a line cannot more than about double in two years |
| `export.pioneer_units` | units a month | the recipe's `min_plant` (else 1 standard plant) | — | 1963 | recipe data |
| `export.pioneer_hurdle` | /yr | 0.03 | 0.0-0.08 | 1963 | GUESS |
| `export.pioneer_gap_months` | months | 24 | 12-48 | 1963 | GUESS |
| `export.fdi_share` | share of the FDI pool | 0.5 | 0-1 | 1963 | GUESS |
| `export.dfi_first` | 0/1 | 1 | 0-1 | 1963 | export-pulled projects first under the export test (Neon W4) |

Halt levers that drive the channel (exist already): the crawl and peg (`fx.*`), export duty and subsidy (`trade.export_subsidy.<sec>`
is not built yet, see section 8), tariffs on inputs, `dfi.export_test_on`, `fdi.ftz`, the 1960s path.

## 5. Accounting

Nothing new in the ledger:
- Plant is built by `build` (construction orders, imported machinery under the licence).
- Loans go through `draw_term`.
- Foreign investment goes through `foreign_investment`.
- New state (in `ExtState`, after the snapshot body, so the approved 1962-12 pickle loads): `A[r]`, the last pioneer month by line, and
  last month's fill by line.

## 6. Tests

| Test | What |
|---|---|
| X0 | `export.inv_on` 0: bit-identical (Rust and the 60-month mode-0 test) |
| X1 | An open line with a positive export margin gets a pioneer within 24 months and capacity growth within 36. Its exports rise and its capacity never exceeds `max_growth` a year |
| X2 | The same line with the margin made negative (a 30% real appreciation, or the world price cut 30%) builds nothing; existing exports fall |
| X3 | Price-maker (cashew): expansion lowers its world price and the pull stops; no runaway |
| X4 | Finance: with the export test, the development bank lends to export projects first; with no licence (cover under 1.5 months) building stalls |
| X5 | Look-ahead: size1, pkg_a, pkg_b, pkg_c, 1963-72. Reported, not targeted. Expect (a) and (b) to separate from (c), and manufacturing and exports to rise; if they don't, find out why before tuning anything |

## 7. Policy probe after the build (not a build)

Packages (a) and (b) with:
1. a competitive crawl (PPP weight 1.0, or a one-off devaluation in 1964);
2. lower tariffs on inputs and machinery (package tariffs 20-45% → 10-20%).

Report each against the package as set, to show what policy adds once the channel exists. This feeds the June 1963 halt card.

## 8. Not in this design

- `trade.export_subsidy.<sec>` (Neon's lever): a duty drawback or rebate. Small: one term in `P_exp_net`. Build it with this item if the
  user wants it as a halt lever.
- Export processing zones as places (taluks): the free-trade zone stays a lever.
- Linking new plant's power demand to the commissioned MW: the infrastructure multiplier carries power for now.
- Quality ladders and product upgrading (the 1970s-80s paths): the era gates handle them.

## 9. Build size

- Rust: about 300-400 lines.
  - `econ-world`: the access ceiling and the book cap.
  - `econ-firms`: the export pull.
  - `econ-engine::capital`: pioneers, the underwriting margin, development-bank priority, the FDI share.
- Bridge rows and yaml.
- Tests X0-X4 in Rust and Python.
- X5 and the section-7 probe in the look-ahead file (section 6D).
- One Sonnet worker.
