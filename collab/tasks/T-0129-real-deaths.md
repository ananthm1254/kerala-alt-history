status: open
runner: pilot-inline (Sonnet session, branch pilot/1958-real-deaths from main)
created: 2026-11-15 by Claude

# T-0129: Real death dates (1958)

## Goal
The World learns real people real death dates from the registry (A. J. John was added by hand at the 1957 approval). Check whether non-members such as Vallathol (13 Mar 1958) are in the registry.

## Scope
To be fixed when the build starts (read the engine code first; advisor call 2 before any engine-logic change).

## Done when
A real member dies on the registry date in a test; no invented death for a real person.

## Checks to run
- sim tests, from sim/: ../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup

## Review
(open)
