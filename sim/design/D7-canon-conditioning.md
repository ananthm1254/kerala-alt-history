# D7. Canon conditioning: deep engines over approved years

**The firm rule**: approved canon is never silently changed. **The user's choice (Q3)**: the approved months
1947-08 to 1951-12 are filled with the new detail by retro-fill, under the approved totals. Anything the detail
cannot fit comes back as an amendment.

## 1. What is approved and where it lives
| Span | Source | Engines imported |
|---|---|---|
| 1947-08 – 1948-12 | `month-1947-1948-s1948`, `leg-1947-1948-s1948` | all channels the canon run had |
| 1949 | `month-1949-s1949`, `leg-1949-s1949` | the same |
| 1950 – 1951-02 | `world-1947-08_1951-02-month-1950-s1950/world` (accepted 2026-10-22) | the World engines of that run |
| 1951-03 – 1951-12 | `world-1951-03_1951-12-month-1951-s1951/world_approved` (approved 2026-10-23) | the World engines of that run |

Task A-6 adds the 1950 and 1951 rows to `canon_runs.yaml` (today it lists only 1947–49) so that every approved month
imports through one path.

## 2. Anchors
An **anchor** is an approved number a deep engine must reproduce. The schema (D1 §5) marks each field's
`canon_anchor`.

| Kind | Anchors |
|---|---|
| Totals | population by division (annual), total births and deaths where canon states them, rice output and imports (monthly), CPI (monthly), the budget heads (ME 1124–1127), GDP (E1 canon), notes and reserves |
| Events | every canon event (place, size, deaths, dates): strikes, firings, epidemics, clashes, foundings, K7 outcomes, Acts, elections by seat, the cabinet |
| Registries | offices, memberships, people (births, deaths), records |

## 3. How a deep engine runs in an approved year
1. **Mode `shadow`, with `condition: true`** (a new flag in `world_modes.yaml`).
2. **Canon events replace draws.** In conditioned months the engine does not draw its own hazards. The canon's
   events are injected, so handlers process them (a canon strike cuts output days in `econ_m`; a canon epidemic
   gives deaths by age in `demography`). The deep state then agrees with the canon story.
3. **Offsets reproduce totals.** For each anchor the engine has one named **conditioning offset**, solved so the
   aggregate equals the anchor:

   | Engine | Offset | Solved how |
   |---|---|---|
   | demography | a fertility level multiplier and a mortality level multiplier per division-year | so births − deaths ± migration give the approved population |
   | agriculture v2 | a yield multiplier per season | so rice output equals canon |
   | econ_m | a price wedge per month | so the CPI equals canon |
   | labour | a militancy multiplier | so the strike count matches |

   - Offsets are logged as assumptions `A-CC-<engine>-<year>` with their values.
   - Offsets have **bounds** (default ±25% of the unconditioned value, set per offset in `params/conditioning.yaml`).
4. **Detail below the anchors is new.** Age pyramids, taluk splits, crops other than rice, wages by industry, bank
   balance sheets. It is shown to the user as an **amendment proposal** per year (BUILD-PLAN §5, the retro-fill
   cycle).
5. **On approval of the amendment**:
   - the conditioned shadow run becomes the import source for that engine in that year;
   - the month files gain sections;
   - `state/decisions.md` logs it.

## 4. Clashes
A clash is any one of:
- an offset solved outside its bounds;
- a canon event that the deep engine finds implausible (for example a canon epidemic death count above what SEIR
  can give with any bounded parameters);
- an invariant that fails under canon (the ledger cannot close the approved 1950 budget with the approved
  revenue).

Each clash goes to the user with its options:
1. accept a wider offset, as a logged assumption;
2. amend canon (a number or event changes, with an amendment note on the month page);
3. leave the engine off for that year (detail stays absent).

Claude recommends; the user decides. Nothing is resolved silently.

## 5. Handover to native years
- **The first native month is 1952-01** (decision Q4: no canon after 1951 until phases A–C pass).
- **At handover** each deep engine starts from its conditioned end-1951 state:
  - offsets end, and native behaviour starts;
  - a one-time jump in a rate (fertility, say) that the offsets were masking is reported in the 1952 proposal's
    alarms, so the discontinuity is visible.
- **Agents start with the approved status quo**: the policies in force (D5 §8), the approved cabinet, the
  Constitution of 25 July 1951.

## 6. Order of retro-fill
| Order | Engine | Why |
|---|---|---|
| 1 | demography v2 (with health) | everything per head depends on it; canon population is well defined |
| 2 | agriculture v2 | canon rice is monthly; other crops are new detail |
| 3 | econ_m and the ledger | CPI, budget and reserves are canon; wages, deposits and balance sheets are new detail |
| 4 | labour (bargaining), public order | canon strikes and firings as events |
| 5 | the rest as they are built | each with its own amendment proposal |

Retro-fill proposals are batched: one amendment proposal per engine covering 1947–51, not one per year.
