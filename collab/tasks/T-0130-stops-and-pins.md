status: open
runner: pilot-inline (Sonnet session, branch pilot/1958-stops-and-pins from main)
created: 2026-11-15 by Claude

# T-0130: Budget and plan pins, halts and 1958 pinned bills

## Goal
autonomy.stop_at acted on; steer pins for budget heads, tax rates, plan shares and projects; pinned bills and commissions of the 1958 proposal (teachers service code, Land Reforms Commission, Foreign Investment Act, Panchayats amendment, Delimitation Commission); Ceylon relief shock. Needed before the June budget and August Planning Board stops.

## Scope
To be fixed when the build starts (read the engine code first; advisor call 2 before any engine-logic change).

## Done when
A run halts at a chosen month, and a rerun with a decisions file applies the pins; the pinned bills appear in the stated sessions.

## Checks to run
- sim tests, from sim/: ../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup

## Review
(open)
