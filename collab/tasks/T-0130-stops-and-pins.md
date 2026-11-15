status: built (tests pending full run)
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
Built inline, same branch. autonomy.stop_at halt (runner._steer_stop), set_param applied by the params engine (tax rates and other tree params), pinned bills (legislature pinned_bill gains `existing:` for a bill already before the House), params/negotiations/1958.yaml (Ceylon relief), steer/1958.yaml carries stops and shocks. NOT built: budget-head, plan-share and project pins and the draft readout: they are for the working sessions, started only if the user asks. Commissions (Land Reforms, Delimitation) are recorded proposals, no engine effect. Tests: tests/test_stops_and_pins.py.
