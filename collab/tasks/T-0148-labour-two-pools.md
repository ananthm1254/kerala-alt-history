status: done
runner: agy (Gemini Flash), branch agy/T-0148 from exp/core-v3
created: 2026-11-23 by Claude (growth build plan B5)

# T-0148: Core v3 labour market with an educated queue and endogenous informal absorption (B5, `labour.pool.on`, V3-272)

Why: unemployment falls from 9% to 6% by 1971 at 1% growth a head, and under 2% on fast paths, because labour demand rises almost one for
one with output and a fixed 30% of labour-force growth is absorbed informally. Real Kerala's educated youth queued for salaried jobs, so
unemployment stayed high. Design: section "Rank 5" of `collab/core-v3/gemini/raw/neon-f.txt` and section 3 of
`collab/core-v3/gemini/raw/neon-e2.txt` (maths garbled by copy; restated here). Data: `collab/core-v3/gemini/raw/hydrogen-e1.txt` sections
1-4 (read with head/sed, 180 lines). **The user's guide:** unemployment need not match real Kerala exactly; this Kerala is expected to grow
faster, like Malaysia. Slow growth should leave unemployment high; fast growth should bring general unemployment down while educated
unemployment stays sticky.

## Rules
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe`, from `sim/` with `PYTHONPATH=.`.
  Build: `from kerala_sim.core_v3.tick import build; from kerala_sim.core_v3.levers import Levers; lv = Levers.load();
  t = lv.t[name]; t["changes"] = []; t["value"] = v; sim = build(seed=1962, levers=lv); r = sim.step()`.
- Switch `labour.pool.on`: at 0 **bit-identical** to today (60 months of gdp, cpi, unemployment with `==`). Default 1 once tested.
- Levers in `sim/policy/params/core_v3.yaml` (CRLF: keep `\r\n`, no `sed -i`, no Python text-mode rewrite; check `git diff --stat`), each
  with value, unit, tier, note citing V3-272; V3-272 in `collab/core-v3/ASSUMPTIONS.md`.
- Test file `sim/tests/test_core_v3_labour_pool.py`. Full suite once at the end: `PYTHONPATH=. python -m pytest tests -q -n auto --dist loadgroup 2>&1 | tail -15`
  (**never single-core**). Cap all output. Commit on `agy/T-0148`; never switch branch, push or merge.

## Scope (files you may change)
`sim/kerala_sim/core_v3/households.py` (employment block, about lines 286-310, and its calibrate part near line 57),
`sim/kerala_sim/core_v3/production.py` only where sector labour demand is computed (if it is there), `sim/kerala_sim/core_v3/labour_core.py`
only for the Lewis/wage slack input, the yaml, ASSUMPTIONS.md, your test file, `collab/reports/T-0148.md`. Another worker is changing the
capital block in market_trade.py and the investment function in households.py (`_kaleckian`): do not edit those.

## Build
1. Labour force: participation by cell rises with schooling: `p_c = p_c0 + gamma_ed x d(educated share of the cell)`, gamma 0.25 women,
   0.08 men (levers `labour.pool.gamma_f`, `labour.pool.gamma_m`; the educated share from education_core if it publishes one, else the
   cells' literacy/education attribute: say which). Net emigration `labour.emig_rate` 0.0005 a year of the labour force (1962-72), on top
   of any project_gate/brain-drain outflow already there (do not count that twice).
2. Pools: educated labour force LF_ed (SSLC and above) and general LF_gen. Educated jobs per sector `omega_ed` (lever vector over 13
   sectors): public admin 0.85, it_business 0.90, finance 0.70, trade 0.25, modern_mfg 0.20, other_traditional and construction 0.10,
   primary sectors 0-5 0.03. Educated unmatched `U_ed_raw = max(0, LF_ed - sum omega_ed L_s)`; a spill share `psi` 0.15 (lever) takes general
   work; `U_ed = (1 - psi) U_ed_raw`.
3. Sector labour demand: `d ln L*_s = theta_s d ln q_s - gamma_prod max(0, d ln(K_s/L_s))`, smoothed by the existing hoarding EMA. theta
   (lever vector): rice 0.15; plantations, coconut, cashew, fisheries, forestry 0.40; other_traditional 0.50; modern_mfg 0.55;
   construction 0.65; trade 0.50; finance and it 0.45; public admin follows the payroll as now. `K_s` from `sim.m.get("K")` (another
   worker adds it; if absent use 0 for the offset). gamma_prod 0.2.
4. Informal absorption replaces `labour.informal_absorb` x dLF in the on-branch: only the general pool's excess supply
   `E_gen = max(0, LF_gen + psi U_ed_raw - sum (1 - omega_ed) L_s)` is absorbed,
   `L_inf += alpha_inf x dE_gen x (1 - L_inf/LF_gen)`, alpha_inf solved in calibrate so the December 1961 unemployment equals today's
   (`cal["u_ref"]`). Open unemployment `U = (E_gen - L_inf) + U_ed`; keep the cell-level spread of unemployment by class as now.
5. Publish `m["u_gen"]`, `m["u_ed"]` (rates of each pool) and keep `m["unemp_rate"]` the total. Feed `u_gen` (not the total) to the wage
   rule's slack wherever `u_ref`/the Phillips or Lewis term reads unemployment (`production.py` line ~98, `labour_core.py` line ~162), with
   the Lewis point `lewis.u_ltp` read against u_gen.
6. Tests: off path bit-identical; December 1961 / January 1962 total unemployment equals today within 0.1 point; 1962-71 baseline: total
   unemployment in 1971 between 7% and 14% and not below its 1962 level minus 1 point; educated unemployment above general throughout;
   a demand boost (`plan.scale` 2.0) lowers u_gen more than u_ed and total stays above 3%.
7. Report `collab/reports/T-0148.md`: total, general and educated unemployment 1962/1966/1971 with the switch off and on, and with
   `plan.scale` 2.0; real wage growth; a code map. Set status: done.
