> **Ported 2026-11-20 (1959 pilot), renumbered from adv/1959-spending's T-0133:** not ported. On this branch the D21 Annual Plan
> (A-PF-P1..P8, from 1959-07) paces the Plan's core, counts the Fund's spending and releases the reserve with credits, so this release would spend the Plan twice.

status: built 2026-11-16 (session B); see collab/reports/T-0144-T-0145.md
runner: inline Sonnet session with the advisor (call 2 before the engine-logic change); branch `adv/1959-spending` from main
created: 2026-11-15 by Claude

# T-0144: Plan spending against outlay (1959 proposal C2 (a)) and the June budget stop (C1 (b))

## Goal
Only the Second Plan's sector shares act in the engine; its outlay (Rs 19,200 lakh; core 15,700, reserve 3,500) does not (dev_spent ~Rs 315 lakh a year against a Plan pace near 3,840).
Build a pared-down spending against outlay: the outlay paced over the sectors and released as the budget and the six-month RBK cover floor (deficit financing at most about Rs 500 lakh) allow;
the reserve list released on its triggers (a foreign credit or partner signed, e.g. Kayamkulam unit 2 on a Soviet or other credit). A-J3j, A8 of the 1958 gaps.
Then the June 1959 budget working session (steer `stop_at` is already in steer/1959.yaml).

## Also in session B (phase 3)
- Growth review second report (`collab/advisor/1959-growth-review.md`): growth-accounting print of `production.step` terms for 1957-1960; why 1959 plan growth is 4.0% against 1.97%.
- Fact-check `research/real/1959.md` with one `fact-checker` (apply corrections by hand; `status: fact-checked`).
- Land (B (d)): the run review checks that no ceiling or tenant-purchase act is drawn (`land.agrarian_relations_act_1960`); `forbid` directives are validated but not applied by the agent.

## Done when
Tests (from sim/): ../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup pass; a short ensemble shows the effect; ENGINES.md has the assumption ids; collab/BOARD.md updated.

See also T-0145 (project list, budget-head pins, budget-balance gap), which the June session also needs.
