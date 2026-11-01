# 1952 build progress (branch build/1952-r2, continuing build/1952 after main was merged in; python: ./py.sh at the worktree root, untracked, calls the main checkout's venv; run pytest from sim/)
Branch note: `build/1952` is locked by a stale worktree of the first run, so the continuation is `build/1952-r2` (cut from build/1952, main merged).
- T-0078 item 1 (senate): DONE. item 2 (force directives): DONE. item 5 (menus): DONE (static weights; the foreign engine's scaling of yearly-file menus is not wired).
- T-0078 item 6 (CPK roster): DONE. The 1951 run's `world/` roster is patched too (tools_fix_k6_roster.py), so `test_approve_1951_parity` passes again.
- T-0078 item 7 (toddy): DONE; reads labour.toddy.workforce_k (now 40 thousand); A-LB-11 text fixed.
- T-0078 item 3 (deficit): kit + tests done; the budget document now carries a RECORD-ONLY `waterfall` (A-DF5). NOT posted: the ledger legs of the reserve draw are a design question. STOPPED, reported.
- T-0078 item 4 (ration): param, family step and cost kit done. NOT done: the budget line and the ration quantities (no engine carries them). STOPPED, reported.
- T-0079 item 1 (J1): DONE (politics/leaders.py, params/leaders.yaml, hooks in sentiment/movements/vote/parties/world, engines/politics.py; tests/test_j1_leaders.py; A-J1a..k).
- T-0079 item 2 (J2): DONE (politics/covert.py, params/covert.yaml, catalogue/covert_1952.yaml, labour hook, foreign impact; tests/test_j2_covert.py; A-J2a..j).
- T-0079 item 3 (J3): DONE (kits/plan.py, params/plan.yaml, government hooks, catalogue/user_1952.yaml, steer pin d3; tests/test_j3_j4.py; A-J3a..g).
- T-0079 item 4 (J4): DONE (kits/export_promo.py, params/export_promo.yaml, commodities stock + price premium, econ_m demand inputs, development payment; steer pin d4; A-J4a..f).
- gate_c: `--steer <file>` argument and a digest (digest_seeds.json, summary.json "digest").
- DONE: full suite (839 passed, 6 failed, all fixed; touched areas re-run green), 30-seed ensemble in sim/runs/_p1952_built, report collab/reports/T-0078-T-0079.md. OPEN: T-0078 items 3 and 4 wiring (design choices, see the report); the full suite was not re-run after the last fixes.
- r2 continuation (builder 2): A recap leg fixed (one internal gov treasury -> industry_jv transfer; head added to non_consumption; I-3 closed 1953-08). B DONE: E1 deposits/market/ways-and-means/unfunded posted from the 1952-07 budget (A-DF6; tests/test_government_b.py, test_deficit_kit.py). Next: C ration, D J1 bust, E full suite + ensemble + report.
- C DONE: E2 ration (kits/ration.py month_line, agriculture.ration, budget line, issue price default 17.86 = 0.8 x 1951-12 cost; A-RT1,4-7). Next: D, E.
- D DONE: J1 bust distress (leaders.bust_push, sentiment.bust_hurts, A-J1l..n); gate_c digest extended (legs, ration, debt stocks, bust). Next: E full suite, ensemble, report.
- E DONE: full suite 848 passed, 2 xdist-flaky (pass alone); 30-seed ensemble runs/_p1952_built2; report updated. Items A-E complete.
