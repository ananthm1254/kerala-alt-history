status: open
runner: opencode (DeepSeek), branch oc/T-0146 from exp/core-v3, worktree C:/Users/anant/kerala-oc/T-0146
created: 2026-11-23 by Claude (user: "do the full build"; growth build plan B1 + B2)

# T-0146: Core v3 capital stock by sector (B1, `cap.v2.on`) and term credit (B2, `credit.term.on`)

Why: in Core v3 no investment builds capacity, and bank credit is working capital only, so the Plan, FDI, credit and investment levers do
nothing to growth (audit `collab/core-v3/GROWTH-AUDIT-2026-11-23.md`). The design is Neon's: read **only** sections "Rank 1" and "Rank 2"
of `collab/core-v3/gemini/raw/neon-f.txt` (maths is garbled by copy; the equations are restated below) and the plan
`collab/core-v3/GROWTH-BUILD-PLAN.md`. Other blocks are built in parallel by others: B3 (Plan financing, T-0147), B4 (infrastructure
multiplier, Claude), B5 (labour pools, T-0148). Do not touch their files beyond what is listed under Scope.

## Rules (Core v3)
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe`, run from `sim/` with `PYTHONPATH=.`.
  `from kerala_sim.core_v3.tick import build; sim = build(seed=1962); r = sim.step()` (r has gdp, cpi, unemployment, cover, I). To set a
  lever for a test, load levers first: `lv = Levers.load(); t = lv.t[name]; t["changes"] = []; t["value"] = v; sim = build(seed=1962, levers=lv)`
  (`from kerala_sim.core_v3.levers import Levers`). Setting a lever after build misses calibrate-time reads.
- Each block has a switch (`cap.v2.on`, `credit.term.on`). **Off (0) must be bit-identical to today** (compare 60 months of gdp, cpi,
  cover, unemployment, sum of q with `==`). Default 1 once its tests pass.
- Every number is a lever in `sim/policy/params/core_v3.yaml` (value, unit, tier policy or calibration, note citing the V3 number).
  That file is CRLF: edit it with an editor-style string replace that keeps `\r\n`, never `sed -i` or a Python text-mode rewrite; check
  `git diff --stat` after each edit (only added lines expected).
- Assumptions: add V3-268 (B1) and V3-269 (B2) to `collab/core-v3/ASSUMPTIONS.md` (mixed line endings: append with the same care).
- Tests: one file per block, `sim/tests/test_core_v3_cap_v2.py`, `sim/tests/test_core_v3_credit_term.py`. Run only your tests while
  building; the full suite once at the end: `PYTHONPATH=. python -m pytest tests -q -n auto --dist loadgroup 2>&1 | tail -15`
  (**never single-core**). Cap every command's output with `tail` or `head`.
- Commit after each step on `oc/T-0146`. Never switch branch, push or merge.

## Step 1: B1 capital stock (V3-268, `cap.v2.on`)
Current code: capacity step `sim/kerala_sim/core_v3/market_trade.py` from the line `# ---- capacity: investment (real) over ICOR`
(about line 349) to `sec.cap = sec.cap + dcap`; supply-led output in `production.py` (around line 53, `crop_volume`); private
investment in `households.py` (`_kaleckian`, about lines 243-275, and line 360 `inv = ...`); Plan completions `m["gate_compl_real"]`,
`m["gate_compl_j"]` (project_gate.py line 130); named works in `works.py`; FDI pipeline `m["fdi"]["K"]` (fdi_core.py line 271).

Model (monthly, sectors s in 0..12 except 11, public admin, which stays payroll-led):
- Destination investment I_s = private I_s^priv + Plan completions to productive sectors + opened named works + FDI completed capital
  (the month's increase in `m["fdi"]["K"]`, deflated) + term-credit-funded investment (step 2).
  - Private: total real household/firm investment split by destination share
    `s_s = s0_s * exp(g_pi*(pi_s/pi_s0 - 1) + g_u*(u_s/uref_s - 1))`, normalised (s0 = cutover capital shares; g_pi 1.5, g_u 1.0, guesses).
  - Plan: `infra_core` already takes `infra.plan_share` of sectors 8 and 9 completions as infrastructure; only the rest of 8-9 plus the
    completions destined to productive sectors enter K. Multiply Plan capital by `m.get("plan_quality", 1.0)` (B3 writes it).
- WIP pipeline for private and aid investment: `W_s += I_s - W_s/tau_s`, completions `W_s/tau_s` (Plan, works and FDI arrive already
  completed from their own pipelines).
- Capital: `K_s = (1 - dep_s/12) K_s + completions_s + wedge_s`.
- Capacity: `cap_s = A_s * M_s * K_s / (12 nu_s)`, M_s = `m.get("infra_M", ones)[s]` (B4 writes it; 1.0 at the cutover).
- Levers (vectors over 13 sectors): `cap.icor` nu = [3.5, 4.0, 2.0, 2.0, 2.8, 2.8, 2.2, 3.8, 6.5, 3.2, 5.0, 0, 2.0];
  `cap.lag` tau months = [12, 48, 9, 9, 12, 12, 6, 18, 36, 12, 18, 0, 6]; `cap.dep` = [0.03, 0.03, 0.05, 0.05, 0.06, 0.06, 0.05, 0.06,
  0.03, 0.06, 0.025, 0, 0.08]; `cap.icor_ftz` 2.2 (export-zone FDI capital in sector 7); `cap.g_pi` 1.5, `cap.g_u` 1.0.
- Neutral cutover: K0_s = 12 nu_s cap0_s; W0_s = tau_s I0_s. Freeze once, at calibrate, each sector's opening capacity growth g_s
  (supply-led 0-5: the older kernel's `h["prod_gm"]` at the cutover; demand-led: the trend implied by the accelerator over 1962, or the
  1961 sector growth in `state.marks` if present; say which you used) and back-solve a constant real wedge (own-account investment not
  recorded) so that at 1961 levers `(completions0 + wedge - dep K0/12)/K0 = g_s/12`; wedge >= 0, and where g_s < 0 set wedge 0 and keep A_s
  drift negative instead (A_s grows at a back-solved constant rate). In the on-branch set the effect of `prod.cap_pull` and
  `capacity.accelerator` to zero. Under `crop_on`, sectors 0-2 keep the crop layer's capacity (do not double count), but their
  processing capital still gets K (a factor `cap.crop_proc` 0.2 weight on K growth).
- FDI export term (market_trade): extra exports of sector 7 = `cap.fdi_x` (0.8) x output of the completed export-class FDI capital
  (fdi_core marks export-class; look for `fdi.export_class`).
- Kaleckian private investment in the on-branch: replace the hard clip [invest.lo, invest.hi] and the `ramp_pts` limit with partial
  adjustment `I = I_prev + cap.lam_i (0.15) (I* - I_prev)`, with I* scaled by K/K0 so investment can grow with the capital stock;
  `invest.eps_g` effective 2.0 in the on-branch (lever `cap.eps_g`).
- Labour-militancy drag `m["inv_drag"]` scales private investment, not dcap.
- Publish `m["K"]` (13 array, real lakh), `m["cap_v2"] = {"I_dest", "wedge", "icor_real"}`.

Tests (B1): off path bit-identical; with the switch on, months 1-12 of 1962 within 0.5% of today's gdp and the 1962-71 baseline growth
reported (expect 2-3.6% a year); an extra Plan (plan.scale 1.5) and an export zone (fdi.ftz 1, fdi.hol.months 60) each raise 1971 real
output more than today (today +2.0% and 0.0%); `crop.pl.rubber.replant_ha` 8000 from 1962 moves plantation capacity (dip, then gain);
investment/output and realised ICOR printed.

## Step 2: B2 term credit (V3-269, `credit.term.on`)
Current code: `finance.py` `_credit` (about line 280): loans are working capital `Ld = wc_share x output`; `Lmax = min(Lcar, Lliq)`.
- Working capital keeps first claim. Split the cutover loan stock into working capital (`Ld0`) and term loans `L_term0 = loans - Ld0`
  (no ledger change; if negative use 0).
- New term credit available: `dLavail = max(0, phi_term (Lmax - L_wc - L_term)) + dfi` where dfi = `credit.dfi.lakh_pa`/12 (0 at the
  cutover; a development bank or refinance window) and `credit.refinance` keeps entering Lliq. `rbk.export_rediscount` (0) adds
  `x * exports of sectors 6-7 of last month` to Lliq.
- Internal funds `F_s = invest.ret_share x domestic profit_s` (exclude the foreign share from `ownership`/fdi to avoid double counting).
  Desired term borrowing `G_s = max(0, I*_s - F_s)`, capped by leverage `L_term_s <= lev_max K_s` (lev_max 0.55).
- Allocation when dLavail < sum G: by weights `bank.directed` (13 ones; a policy lever) x G_s. Realised private investment
  `I_s = min(I*_s, F_s + dL_s)`: finance binds only when desired investment outruns internal funds plus credit, so at 1961 levers it
  should not bind (check). Amortise term loans over `credit.term.months` 72; post with `L.loan("bank", "firm", dL)` (repayments negative).
- Levers: `credit.term.on`, `credit.term.phi` 0.20, `credit.term.months` 72, `credit.term.lev_max` 0.55, `bank.directed` (vector),
  `credit.dfi.lakh_pa` 0, `rbk.export_rediscount` 0.
- Publish `m["credit_term"] = {"L_term", "avail", "gap", "bind"}` and the term-funded investment by sector into B1.

Tests (B2): off path bit-identical; the ledger invariants still hold (the existing invariant test file covers them: run it); raising
`bank.slr` to 0.35 lowers 1971 output and private investment; `credit.dfi.lakh_pa` 500 with `bank.directed` 2.0 on modern_mfg raises
modern_mfg capital and output; at 1961 levers finance does not bind in 1962.

## Step 3: growth table and report
Run 1962-71 (120 months, seed 1962) and write `collab/reports/T-0146.md` with a table: 1963-71 growth a year, 1971 investment/output,
realised ICOR, 1971 unemployment and CPI, for: baseline; plan.scale 1.5; fdi.ftz 1 + fdi.hol.months 60; credit.dfi.lakh_pa 500;
crop.pl.rubber.replant_ha 8000; all four together. Guides (not targets): baseline 2-3.6% a year; a strong package 4.5-6.8% (Malaysia
1966-73 about 7%); investment 16-24% of output by 1971 in the package. Never tune an output; change an explicit lever and log it.
End the report with a code map (files, functions, levers, V3 numbers). Set status: done.
