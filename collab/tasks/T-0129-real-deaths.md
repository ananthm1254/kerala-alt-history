status: built (tests pending full run)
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
Built inline, same branch. params/actors/real_deaths.yaml (months of nine real deaths), actors.death_month, roster marked on a dated real death (seat opens a by-election), politics age_out no longer draws real members from 1958. Tests: tests/test_real_deaths.py. A. J. John was already in the registry (death 1957-10); Vallathol is in it (1958, now March).
