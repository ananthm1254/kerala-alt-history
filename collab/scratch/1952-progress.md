# 1952 build progress (branch build/1952; stopped by the user's time limit)
Setup note: the worktree started behind main; `build/1952` was cut from main (77fa003). A launcher `py.sh` (untracked) calls the main venv.
- T-0078 item 1 (senate): DONE. senate.py, params/senate.yaml, legislature engine _council (pass-all 1952, senate mode, delays, constitutional defeat), adapter election 1953-03 and half-renewals; tests/test_senate.py; A-SN1..7 in ENGINES.md. NOT done: offices.yaml senate entry (a run-time record, not written to state/).
- T-0078 item 2 (force directives): DONE (government._forced; tests/test_force_directive.py).
- T-0078 item 6 (CPK roster): DONE. Cause and fix in sim/tools_fix_k6_roster.py docstring; world_approved politics+legislature patched (7-line diff: 3 names, Kasaragod member P00321 -> P00492, Krishna Pillai row added); candidates.next_pid; tests/test_k6_roster.py. Seats, votes and draws unchanged (only names and one pid differ).
- T-0078 item 7 (toddy unit): DONE (labour._late_units, labour.yaml late_units, A-LB-11, tests/test_toddy_unit.py).
- T-0078 item 5 (1952 menus): DONE (params/negotiations/1952.yaml, seven menus; tests/test_menus_1952.py). Scaling by the foreign engine is not wired for yearly-file menus (negotiations reads them as static weights); noted in report.
- Items 3,4 of T-0078 and all of T-0079: NOT STARTED.
