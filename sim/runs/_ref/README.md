# Reference runs (not canon)

`sim/runs/_ref/` holds reference runs that later tasks compare against. They are **not canon**: no timeline page cites
them, and no approval applies to them.

- `phaseB-1952/`: the phase B reference (D11 R3). Native 1952-01..1952-12, seed 1952, status quo (no steering
  directives), from the approved end-1951 World (`runs/world-1951-03_1951-12-month-1951-s1951/world_approved`).
  Made by `python -m kerala_sim.world ref 1952`. A later run of 1952 is compared with it by
  `python -m kerala_sim.world diff --ref 1952 <run>`.
- `_superseded/`: earlier references, moved here (never deleted) when `ref` replaces them.

Refresh the reference at each merge that changes 1952 (D11 R3, Claude's step). Each refresh is logged in `runs/LOG.md`.

**Not in git.** The reference folders are about 22 MB each and rebuild in about 12 s, so `.gitignore` keeps them out
(only this README is committed). After a fresh clone, or when a diff needs it, rebuild with
`python -m kerala_sim.world ref 1952` from `sim/`; the run is deterministic (seed 1952).
