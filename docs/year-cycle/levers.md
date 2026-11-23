# Finding and setting a lever (Core v3)

Every number a halt answer, a proposal or an event may move is a lever in `sim/policy/params/core_v3.yaml` (1,219 levers: 321 policy,
898 calibration at 2026-11-23). How levers work is in `docs/engine/overview.md` section 4.

## Find one
| To find | Do |
|---|---|
| Levers by name, with the value in force at a month and the modules that read them | `python tools/v3_levers.py "<regex>" [--month YYYY-MM] [--tier policy]` from the worktree root |
| All policy levers by area | `docs/year-cycle/policy-levers.md` (generated) |
| A core's levers, calibration included | its facts sheet `docs/engine/cores/_facts/<module>.md`, or its page `docs/engine/cores/<module>.md` |
| What an assumption behind a lever was | the V3 number in the lever's note, then `collab/core-v3/ASSUMPTIONS.md` |
| World-engine levers (1952-61 runs) | `tools/lever_index.py` and `.claude/skills/simulate/levers-and-links.md` in the main checkout (they do not read `core_v3.yaml`) |

Regenerate the facts sheets and the policy table after any lever or core change: `python tools/doc_facts.py`.

## Set one
- **In a year run (the normal route):** a steer directive in `sim/steer/YYYY.yaml` (main checkout):
  ```yaml
  directives:
  - id: sales-tax-6pc-1962-07
    set_param: tax.sales.rate
    value: 0.06
    from: 1962-07
  ```
  `from` must be at or after the halt month. The run's `inputs.yaml` lists each item as applied or not supported (a name that is not a
  v3 lever is "not supported": check it with `v3_levers.py` first).
- **In a script or a scenario test:** `sim.levers.set(name, value, "YYYY-MM")`. It keeps later dated changes; to hold a value through
  them, strip them as well:
  ```python
  sim.levers.set("lewis.u_ltp", 0.03, "1962-01")
  t = sim.levers.t["lewis.u_ltp"]; t["changes"] = [c for c in t["changes"] if c["from"] <= "1962-01"]
  ```
- **In a build (a calibration or a new default):** edit `core_v3.yaml` with the Edit tool (the file has CRLF line endings; never
  `sed -i`), keep `value`, `unit`, `tier` and `note`, add a V3-n entry, and run the off-path and lever-response tests.

## Which tier
- **policy**: what a government, a central bank or the user would choose: tax rates, the Plan's pace, the ration price, the export zone,
  the peg, aid accepted, a Corporation's borrowing. The year cycle sets these, through halts and the steer.
- **calibration**: fitted to data (elasticities, ICORs, response speeds, seasonal shapes). Changed only in a build, with the data source
  in the note and a V3-n entry. Changing one in a year run to reach a result is fudging (CLAUDE.md firm rules).

## The levers halt cards use most (1962)
| Area | Levers |
|---|---|
| Budget and Plan | `plan.*` (pace, scale, borrowing share), `budget.*`, `tax.*` (sales, income, excise, land, customs), `pub.*` |
| Ration and food | `ration.*` (issue price, cost recovery, class tilt), `rice.cover_min`, `foodp.*` |
| Money and the peg | `rbk.*` (bank rate, cover band, refinance), `fx.*` (peg, devaluation), `bank.*` (branch growth, directed credit once G2 is built), `credit.*` |
| External | `aid.*`, `row.*`, `fdi.*` (zone, tax holiday, equity friction), `export.*` (slide duty, credit, promotion), `import.tariff` |
| Labour and wages | `labour.*`, `payroll.*` (posts by cadre), `hartals.*`, `wage.*` |
| Society | `education.*`, `health.*`, `land.*`, `own.*` (the estates' sale), `abkari.*` (prohibition by division), `justice.*` |
| Halts | `year.halt.*` |

Every core's on-switch (`<core>.on`) is a lever too; switching a core off in a year run is a design change, not a halt answer.
