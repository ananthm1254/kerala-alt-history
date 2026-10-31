# Phase C batch 2 progress (builder)
Branch: worktree-agent-a5c310c918ca48b74. Spec: collab/PHASE-C-BATCH-2.md. Python: main checkout venv, run from sim/ with PYTHONPATH=.
Bash tool refuses compound commands (heredoc+git, cd to computed path); use Write for files, plain commands, edit helper scripts in the scratchpad (ed.py rep()).
Design: transplants available.from 1952-01 with requires ladders (real dates in `real:`); tax readers via government add_to_revenue
ledger rows (persistent tax_rows); wage floor reader in labour (W>=floor); ration share param read in agriculture premium; politics `scale`=1-evasion.
DONE + committed: items 1+2 (b0ac5c1-1), item 3 G-BT1/G-BT2 harness (b0ac5c1), item 5 budget choice + families repeatable (1513839).
Findings: G-BT1 agent ~0.16 vs random 0.14 (bar 0.5): choice counts are catalogue-limited (pool exhausted early), calibration grid in sim/runs/_gate_c/calibration_search1.json.
TODO: item 4 live calibration (background runs, 20 cores), item 6 D-1 fertility, item 7 loose ends, item 8 gate_c steer, item 9 30-seed ensemble,
reports collab/reports/T-0068b.md + T-0075a.md, ENGINES.md rows (CRLF; use ed.append), matrix status, full suite once, SubagentHandback (<400 words).
