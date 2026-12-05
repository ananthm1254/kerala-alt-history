# Running a year on Core v3 with the Rust engine (from 1962)

Written from the 1962 cycle (2026-12-05/06). Read with `SKILL.md`; the sub-skills point here. Update it whenever a year finds something new.

## What runs where
- `core_v3/year.py` sets `econ_rs.mode` to the lever `year.econ_rs_mode` (2) from 1962-01 (V3-326). The engine default stays 0, so v3's
  economic-core tests keep their own path. Later years carry the mode in the approved pickle's lever table.
- **Mode 2:** the Rust engine (`rust/kerala_econ`, module in `target/pymodule`) owns every economic flow:
  - production, prices, wages and jobs;
  - households, poverty and the cells;
  - the Treasury, banks, the RBK, trade and the BoP;
  - the ration and the Food Security Corporation.

  v3's economic steps (`tick.ECON_STEPS`) do not run. v3 keeps demography, health, education, politics, elections, the legislature,
  government, land, society, hazards, crops, fisheries and environment, which feed Rust through `econ_rs_bridge.py`.
- **Which figure wins** (user, 2026-12-05): the Rust engine's, unless another engine handles the item more robustly. Name the reason when
  another engine's figure is used.

## Commands and their quirks
- **The steering file** is this checkout's `sim/steer/YYYY.yaml` (`steer_v3.STEER_DIR`). Until V3-328 it pointed to another checkout and
  a missing file was silently empty, so the 1962 June answers did not apply and the year was rerun. A missing steer now stops the run. After
  every resume, **check that each answer took** (the lever's `changes` in the month's pickle, `hist['steer_done']`).
- **Steer format (v3):**
  - Read: `directives` (`set_param`, `forbid`), `shocks` (`pinned_bill`, `event`), `cabinet`, `elections`,
    `parliament.halt_sessions`.
  - Read but no effect: `parliament.role`, `parliament.sessions.<s>.accepted`.
  - Not read: `autonomy.stop_at`, `plans`, `budget`, `credits`. Their answers are levers or text.
- **Halts:**
  - The engine halts at the June budget month, a campaign and the major draws.
  - Any other planned stop (e.g. the October 1962 war) is `run`/`resume --stop-at YYYY-MM`.
  - `resume` keeps the last `--stop-at` in the run's meta, so pass `--stop-at YYYY-12` to run on to December.
- **Halt cards:** the adapter's `halts/YYYY-MM.md` budget preview reads v3's budget and shows 0 under mode 2 (1963 builds A9). Build the
  card's budget from the Rust Treasury:
  - load the halt pickle;
  - wrap `econ_rs_core._write` to capture each month's `out`;
  - step 12 months;
  - sum `fiscal_revenue`, `fiscal_expenditure`, `rev_*` (revenue heads), `public_wage_bill`, `gov_goods`, `gov_works`, `gov_transfers`,
    `gov_interest`, `plan_purchases`, `fsc_*`.

  The 1962 June appendix in `collab/1962-halts.md` is the model.
- **Look-ahead variants for a card:**
  - `import kerala_sim.core_v3.year` first (it puts the Rust module on the path);
  - `pickle.loads` the halt's `snapshots/YYYY-MM/sim.pkl`;
  - `sim.levers.set(name, value, "YYYY-MM")`;
  - step on, even past December into later years.

  Each variant is one possible future, not canon.
- **Ensembles:** the kickoff ensemble runs with shocks on, and the steering run with shocks off. With shocks on, v3's month rain ratio
  reaches Rust's paddy unweighted by season, so every seed's output is too low (1962: median Rs 697 against 759 crore; 1963 builds A8).
  Until A8 is fixed:
  - read the economy from the plain run (`lookahead YYYY --to YYYY-12`, shocks off, the canon basis);
  - read politics from the bands.
- **Events:** `months.json` events are the legislature core's log plus the month's Acts from the kernel's register (V3-327). Read Bills and
  stages from the pickle (`sim.legislature.leg.bills`, `.acts`).

## How an answer reaches the engines under mode 2
| Answer | Route |
|---|---|
| A devaluation | `set_param fx.border_mult` (1.15 = 15%) from the month; executive, no bill. `fx.follow_inr` 1 follows India's moves |
| A tax, a rate, the ration price, credit, the Plan's size | `set_param` on the v3 lever. The bridge (`econ_rs_bridge.LEVER_MAP`) moves the Rust lever; an unmapped economic lever is reported in `check.md` (`econ_rs.strict` 1 stops the run) |
| The next Plan | `plan.next.on/start/size/elast/alloc` (placeholders until a June halt adopts the Plan) |
| A Bill with effects | `pinned_bill` shock with `effects` (set_param); they act from commencement |
| Opinion | `event` shock: `grievance` (issues), `approval`, `salience` (axes); `target` filters **voter groups** (community, division, class), never a party |
| One-off spending (relief, an alert, a programme) | **no route yet** (1963 builds A11): canon text within existing heads |
| A cabinet change | `cabinet` |

## Known weak spots (check before quoting a figure)
| Weak spot | Detail | Fix |
|---|---|---|
| Devaluation pass-through | 30% gives +3.3% CPI in a year, the low end of the real range; the card must say so | 1963 A5 |
| Plan size | `plan.scale` and `plan.next.size` barely move output: ±10% is under 0.2% of GDP, and 2.0-3.0x gives about 3% growth while draining cover | 1963 A10, A12 |
| Revenue basis | Rust's Treasury excludes the ration (the Corporation's books from April 1962); the World's 1961 budget included it (the subsidy and the handling loss). Rust's `rev_corp_tax` carries the residual heads (land revenue, stamps, other indirect taxes) | 1963 A7 |
| Budget layout | Rust's budget is by economic type (wages, goods, works, transfers, interest); the World's was by department | Show both with the caveat |
| Unemployment | the engines' measure, about 8-9% (user 2026-12-05); the World's narrow 3.7% for 1961 is restated, kept as a note | |
| Rice | Rust's paddy tonnes against v3's crop series against the approved harvest: settle in the run review which is more robust | 1963 A6 |
| Imports | about 15% low in the cutover months (lumpy machinery) | |

## Repo hygiene
- Approved v3 pickles (`runs/v3-approved/YYYY-12/sim.pkl`, about 11 MB) and run dirs are not committed. Back up the approved pickle (it is the
  next year's only start).
- Stage exact files: `git add -A collab` once swept in the user's untracked Gemini file (1962).
