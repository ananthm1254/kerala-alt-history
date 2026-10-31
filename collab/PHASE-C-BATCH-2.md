# Phase C batch 2: catalogue from research, calibration, and the gate C runs (T-0068b, T-0075a)

Written by Claude on 2026-10-31, after the first phase C batch merged (3e48985) and the research came in. One Sonnet builder
does all of it on one branch, as in batch 1 (`collab/PHASE-C-BATCH.md` §1: stacked commits, limited tests per item, the full
suite once at the end, progress in `collab/scratch/phaseC-progress.md`). Claude writes the gate report and the 1952 proposal
(canon belongs to the user).

## Why
- The government agent works, but in 1952–55 it makes only 2 choices and no bills.
  - Most catalogue entries have no effects, so the cost term outweighs a weak base appeal.
  - Gate C needs plausible choices with no hand weights.
- The research is now in, so the catalogue can carry real templates and the weights can be calibrated.

## Inputs (research intakes; read the "use rule" in each header)
- `research/gemini/R-C-P-laws-land-labour-food-1952-75.md`: land, labour, education, health, food, tax. It ends with a
  spot-check section: `[S]` rows were confirmed at source.
- `research/gemini/R-C-X2-laws-1952-75.md`: industry, power, transport, banking, language, reservations, India programmes.
- `research/gemini/R-C-X-phaseC.md`: backtest lists (7a, 7b), organisations, firms, foreign, capacity, borders. It is weak:
  half its rows are `[!]`.
- Existing: `research/real-1955-1975-kerala-india.md`, `research/real-ceylon-srilanka-1948-2009.md`.

**The rule.** A `[W]` row may shape an entry as a weak prior: its domain, kind, instrument, sides, controversy and lags.
A real date becomes a backtest target only if it is `[S]`, or if two independent repo sources agree on it. A `[!]` row is
never used for a number.

## Items
1. **Transplant catalogue (T-0068b).** Write `sim/policy/catalogue/transplants_1952_1975.yaml` (extend the existing
   file): one entry per template in the intakes' "For T-0068" notes.
   - That covers the land ladder, labour, education, health, food and ration size, the tax measures, the industry and
     finance corporations, the transport corporation, co-operatives, the backward-classes commission and reservations,
     official languages, panchayats and municipalities, and family planning.
   - **Fields:**
     - `real` holds the real Kerala law and its date; `available.from` is 1952-01 unless `requires` says otherwise;
     - `requires` and `excludes` follow the ladders (for example, ceilings need tenancy fixity; vesting needs ceilings);
     - `stances` come from the rows' sides, by a written rule that maps each named body to the community-engine
       organisations and classes;
     - `controversy` comes from the conflict column;
     - `cost` and the lags come from the rows where they're given, otherwise from the A-CT priors;
     - `evidence` cites the intake row.
   - **Canon wins.** Where approved canon already covers a subject, the entry is a change on top of it, not a new
     creation. Canon has the 1948 tenancy act, rationing since 1947, the property chapter, and the minorities' schools
     chapter.
   - **Instruments.** They set params that an engine reads. Add readers where cheap:
     - a tax rate scales its revenue head (elasticity 1, logged);
     - the ration size scales the food subsidy and the food-stress channel;
     - a minimum-wage step moves the labour unit's floor;
     - a land-ladder stage moves the politics land grievance through its `politics` key and the land evasion share.
     - Everything else is `new_params`.
2. **Families with real params.** Add the tax-rate params the families need to the param tree, with dated values only
   from canon or `[S]` rows (otherwise the 1951 value stays as is): sales tax, a plantation tax, an agricultural income
   tax, excise. Do the same for the `labour.min_wage.*` floors that labour units read. `tax_rate_step` and
   `wage_floor_step` must then generate entries.
3. **Decoys and G-BT1.**
   - Rebuild `sim/backtests/g_bt1.py`'s fixture from Part 7a of R-C-X: only acts whose date is `[S]`, or confirmed by
     R-C-P, R-C-X2 or the repo's real research, with the ruling side.
   - Run G-BT1 in its real mode (D5 §10): real governments 1957–75 as given in the same sources, against the catalogue
     plus decoys.
   - Report the score against the 50% bar and the 15% random baseline.
   - G-BT2 likewise, on the Ceylon rows that are `[S]` or in the repo's Ceylon file.
4. **Calibration (D5 §10; A-GV weights, A-GV16 base appeal, the cost scale, temperature).**
   - Fit the party-family weights and the cost scale by a coarse search (history matching: rule out settings, don't
     optimise one number).
   - **Targets:**
     - (a) the G-BT1 score;
     - (b) choice counts in a plausible band: executive measures 4–15 a year, major bills 1–3 a session, as in the
       legislature's RESEARCH.md for Kerala 1957–70s;
     - (c) budget deficits not pinned at the rule's ceiling every year;
     - (d) head shares within the Kerala and Sri Lanka ranges in the research, such as the health share of 8.24% in
       1960-61.
   - Log each fitted value in ENGINES.md with source "calibration 2026-10-31, G-BT1/G-BT2 and the bands", and keep the
     ruled-out region in the report.
   - **No hand weights:** every weight comes from the fit or a logged prior with a reason.
5. **Budget fix.** The budget pass spends the whole 1.5%-of-GDP envelope every year, so in the 1950–51 check every head is
   above canon.
   - Make the envelope a choice: the agent scores spending against saving the room, by the fiscal-room term.
   - Re-run the budget check and report it.
6. **D-1 fertility calibration** (gate B carry).
   - The native demography's fertility is 6–14% below canon's by community, so the crude birth rate falls 42.8 → 39.2 at
     the 1952 handover.
   - Add a logged fertility level calibration (A-DM-C, by community, fitted to canon's 1949–51 fertility) so that 1952 continues 1951.
   - P′ and parity 1951 must not move.
7. **Loose ends from batch 1:**
   - `ensemble.py` writes `forks.json`;
   - a chosen `treaty_initiative` calls `Foreign.ask`;
   - the firms' MISSING-FLOW: post sales receipts with legs, and report the remaining gap;
   - remove the stale "BLOCKED" comment in `params/government.yaml`.
8. **The 1956 election halt.**
   - For gate runs only, add `sim/steer/gate_c.yaml` (not canon, marked draft). It sets the general election due in
     1956 to February 1956, five years after the February 1951 election, under whatever electoral law is in force then.
   - The real choice goes to the user in the 1952 proposal.
9. **Gate runs.** From the approved end-1951 World, with the gate steer:
   - a 30-seed native ensemble 1952-01..1956-12;
   - report per year: choices by kind and domain, bills introduced and passed, budgets and deficits, forks (D5 §9) with
     their probabilities and modal shares, CPI, approval, the election result in 1956, and any halt;
   - write `sim/runs/_gate_c/summary.json` and `forks.json`, which are not committed if large.

## At the end
1. Run the full suite once.
2. Update ENGINES.md, the matrix status, and the reports `collab/reports/T-0068b.md` and `T-0075a.md`.
3. Reply to Claude in under 400 words:
   - the branch and last commit;
   - the full-suite line;
   - the G-BT1 and G-BT2 scores;
   - the fitted weights in one line;
   - choices per year (mean and range over seeds);
   - forks found;
   - the 1956 election outcomes across seeds;
   - anything blocked.
