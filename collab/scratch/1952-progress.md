# 1952 build progress (branch build/1952; stopped by the user's time limit)
Setup note: the worktree started behind main; `build/1952` was cut from main (77fa003). A launcher `py.sh` (untracked) calls the main venv.
- T-0078 item 1 (senate): DONE. senate.py, params/senate.yaml, legislature engine _council (pass-all 1952, senate mode, delays, constitutional defeat), adapter election 1953-03 and half-renewals; tests/test_senate.py; A-SN1..7. NOT done: the offices.yaml senate entry (a run-time record, not written to state/).
- T-0078 item 2 (force directives): DONE (government._forced; tests/test_force_directive.py).
- T-0078 item 3 (deficit financing): PARTIAL. kits/deficit.py waterfall + tests, A-DF1..4. NOT wired into the budget pass or ledger: the reserve leg needs a design choice (ledger legs for the RBK selling foreign exchange to the treasury without a new I-3 hole). The existing L-1 financing (random mix tbill/rbk_advance/loan) is untouched.
- T-0078 item 4 (ration): PARTIAL. param food.ration.issue_price, family ration_issue_price_step (raise/cut, cooldown 18, reversal 48), kits/ration.py cost function, A-RT1..3, tests/test_ration.py. NOT done: the budget line posting the ration cost, and ration quantities/prices from agriculture_v2 (none found in the engines).
- T-0078 item 5 (menus): DONE (params/negotiations/1952.yaml; tests/test_menus_1952.py). Foreign-engine scaling of yearly-file menus is not wired (static weights).
- T-0078 item 6 (CPK roster): DONE. Cause and fix in sim/tools_fix_k6_roster.py docstring; world_approved patched (7-line diff); candidates.next_pid; tests/test_k6_roster.py.
- T-0078 item 7 (toddy unit): DONE (labour._late_units; A-LB-11; tests/test_toddy_unit.py).
- test_params_tree count updated (the 1952 premises had already broken it on main).
- T-0079 items 1-4 (J1 grievance and leaders, J2 covert, J3 planning board, J4 export promotion): NOT STARTED.
- 30-seed ensemble digest: NOT RUN (nothing in T-0079 to digest; gate_c ensemble has no steer argument yet).
