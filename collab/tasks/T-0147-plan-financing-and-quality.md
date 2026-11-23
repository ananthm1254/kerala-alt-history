status: open
runner: agy (Gemini Flash), branch agy/T-0147 from exp/core-v3
created: 2026-11-23 by Claude (growth build plan B3)

# T-0147: Core v3 Plan size, financing and project quality (B3, `plan.v2.on`, V3-270)

Why: the Plan's size is fixed in real terms (`cal["Plan0"]` x prices x `plan.scale`), it does not follow revenue, aid or project credit,
and there is no lever for project quality or overruns. Design: section "Rank 3" of `collab/core-v3/gemini/raw/neon-f.txt` (read only that
section; the maths is garbled by copy, the equations are restated here). Other growth blocks are built in parallel (T-0146 capital and
credit; Claude: infrastructure; T-0148 labour): change only the files under Scope.

## Rules
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe`, from `sim/` with `PYTHONPATH=.`.
  Build: `from kerala_sim.core_v3.tick import build; from kerala_sim.core_v3.levers import Levers; lv = Levers.load();
  t = lv.t[name]; t["changes"] = []; t["value"] = v; sim = build(seed=1962, levers=lv); r = sim.step()`.
- Switch `plan.v2.on`: at 0 the run is **bit-identical** to today (60 months of gdp, cpi, cover, Plan with `==`). Default 1 once tested.
- Levers go in `sim/policy/params/core_v3.yaml`, a CRLF file: keep `\r\n` (no `sed -i`, no Python text-mode rewrite); check
  `git diff --stat`. Each lever: value, unit, tier, note citing V3-270. Add V3-270 to `collab/core-v3/ASSUMPTIONS.md`.
- Test file `sim/tests/test_core_v3_plan_v2.py`. Full suite once at the end: `PYTHONPATH=. python -m pytest tests -q -n auto --dist loadgroup 2>&1 | tail -15`
  (**never single-core**). Cap all output with `tail`/`head`. Commit on `agy/T-0147`; never switch branch, push or merge.

## Scope (files you may change)
`sim/kerala_sim/core_v3/fiscal.py` (the Plan line, about line 108, and the July budget step), `sim/kerala_sim/core_v3/project_gate.py`
(build months and cost per unit), `sim/kerala_sim/core_v3/works.py` (overrun on named works), the yaml, ASSUMPTIONS.md, your test file,
`collab/reports/T-0147.md`.

## Build
1. Plan envelope (fiscal.py): in the on-branch
   `Plan = Plan_base + rev_pass * max(0, dRev) + aid_pass * max(0, dAid) + proj_pass * ProjCred + ss_pass * max(0, dSS)`, where
   - `Plan_base` = today's formula; or, when `plan.target_gdp` > 0, `plan.target_gdp x` the 12-month average monthly nominal output
     (a user's Plan size as a share of output; 0 = off, neutral);
   - dRev = own-tax revenue (12-month average) minus the revenue path the cutover implies (cutover revenue x px x ridx, the same
     indices the current spending uses), so only buoyancy and tax decisions add to the Plan;
   - dAid = external aid above the cutover aid x E (find aid in fiscal/finance: `aid.scale`); ProjCred = `credit.proj.lakh_pa`/12 when the
     project credit is drawn (find where `credit.proj.*` is read and use the same flow; do not count it twice);
   - dSS = small savings collected above the cutover (`m["ss_collected"]` from portfolio.py if present, else 0).
   Levers: `plan.v2.on`, `plan.rev_pass` 0.5, `plan.aid_pass` 0.7, `plan.proj_pass` 1.0, `plan.ss_pass` 0.6, `plan.target_gdp` 0.
   Financing stays as today (the treasury, bonds to banks, the RBK residual); that is where crowding out, inflation and reserve loss show.
2. If fiscal has an automatic July tax ratchet (look for `tax_mult` or `budget.step_*`), add `budget.auto_tax_on` (1 = today) so a
   user budget can switch it off; do not change its default.
3. Project quality: `plan.quality` (1.0; range 0.4-1.3) published as `m["plan_quality"]` every month (the capital block T-0146 and the
   infrastructure core read it; you only publish it).
4. Overruns: `plan.overrun` (1.0, >= 1): project_gate's build months x overrun and real capital per rupee of completion / overrun**0.5;
   named works in works.py take the same months factor.
5. Tests: off path bit-identical; at defaults with the switch on, months 1-6 of 1962 Plan equal today within 0.1% (dRev starts at 0);
   `plan.target_gdp` 0.05 raises the Plan to about 5% of output and 1971 CPI rises (financing); `aid.scale` 2 raises the Plan;
   `plan.overrun` 1.5 delays completions (`m["gate_compl_real"]` lower in 1963-65); `m["plan_quality"]` equals the lever.
6. Report `collab/reports/T-0147.md`: Plan/output 1962, 1966, 1971 with the switch off and on, and with `plan.target_gdp` 0.05; 1963-71
   growth and 1971 CPI and reserve cover for each; a code map. Set status: done.
