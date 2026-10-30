status: draft
runner: Claude (inline), then sim-validator (Opus)
created: 2026-10-25 by Claude
phase: B, gate (D8 gate B; `sim/design/D11-build-phase-B.md`)
depends: T-0050 to T-0060 merged (loops 1–4); T-0061 to T-0063 can follow the gate

# T-0064: Gate B: loops 1–4 in a native 1952, a 30-seed kickoff, and the retro-fill amendment bundle

**Refreshed by Claude on 2026-10-30, after T-0065 merged. Built inline by Claude.**

Methods, as built:
- Loop traces: `sim/backtests/gate_b_loops.py`. Each pair (base and twin) starts from the approved end-1951 World at seed 1952,
  as `ref 1952` does. Output goes to `sim/backtests/gate_b/`.
  - Loops 1 and 2 run to 1953-12; loops 3 and 4 run to 1960-12, because projects and literacy need years.
  - The twin's strike chance is the sum of the bargaining rounds' `p_fail`, not the drawn count.
  - Loop 3 also runs with the A-DV-P1 default supply path off (`loop3b`). With the path on, power is not short before about 1965,
    so W02 can't move.
- Kickoff: a draft `sim/steer/1952.yaml` with no directives or decisions, started from the approved end-1951 World. It is not canon.
- Retro-fill data: `sim/backtests/gate_b_retrofill.py`. It runs a fresh 1947-08..1951-12 at seed 1950, as P′ does, carried past the
  February 1951 politics halt. A `--wpi` variant loads the real India WPI.

## Goal
Show that phase B closed the loops, and hand the user the canon amendments it implies for 1949–51.

## Items
1. **Loop traces:** a native 1952 run, seed 1952, with four perturbed twins against it.

   | Loop | Perturbation | Expected path, each step with sign and size and the matrix row that carries it |
   |---|---|---|
   | 1 | the 1952 monsoon at 70% of real | crops → food stress and rice premium → CPI → wages and strikes → approval |
   | 2 | a cholera seed | cases → deaths by age → population → labour supply |
   | 3 | a rubber price +30% | duty and fund → projects → power → econ_m utilisation → wages |
   | 4 | an education spending head +20% | capacity → literacy → approval (G04 stays partial until C-1) |

   Each step must move with its row's sign. A step that does not is a gate failure, with its cause.
2. **The 30-seed 1952 kickoff** (`world kickoff 1952`). Report the spread of the headline indicators against the
   pre-phase-B kickoff of T-0042, and the time it takes (bar: under 5 minutes).
3. **P′** and the full suite. Report the suite's time.
4. **The retro-fill amendment bundle** (D7 §3.4, §6). One proposal per engine for 1949–51:
   - demography (with the Christian clash);
   - agriculture (crops other than rice);
   - econ_m and the ledger (balance sheets, the owner conflicts of T-0052);
   - health (deaths by cause);
   - labour (wages, units).
   - money and prices (the user, 2026-10-27): the Korean-war boom in 1950-51 (real India WPI from about 391 to 457.5 in
     April 1951 and 433.1 in December 1951), which the approved runs missed (their WPI is flat at 376);
   - disasters (the user, 2026-10-27): a September 1950 flood from the real rain (2.66 times normal in Canara, 1.8 in the
     Kerala subdivision), with simulated deaths and damage;
   - labour: canon's 0 strikes in 1950-51 stay as clash records, listed for information only (the user, 2026-10-27).
   Each proposal gives its offsets, clashes and new detail, for the user to approve or amend. Nothing is applied until
   the user decides.
5. **sim-validator review** of the coupled 1952 World: assumptions, data, the loop traces.

## Done when
- The loop traces pass.
- The kickoff runs within its bar.
- The amendment bundle is with the user.
- The validator's findings are listed, and each one is fixed or carried to phase C.

## Review
**Done, 2026-10-30 (Claude): gate B passes with carries.** Full report: `collab/reports/T-0064.md`.
- The loop traces close where their channels are built.
- Loop 3's power step needs a larger shock than +30%, because the Fund's industry account sits at its overdraft (carried to C-1).
- Loop 4 stops at teachers until D-edu.
- Fixed: the capacity baseline (A-FC-5).
- The kickoff took 30 s. The suite has 716 passing and P′ holds.
- The amendment bundle is with the user (`collab/reports/T-0064-retrofill-bundle.md`).
- The validator review was skipped by the user.
