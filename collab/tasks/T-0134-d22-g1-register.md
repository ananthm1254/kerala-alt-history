status: done (built inline by the lead session without the advisor, user 2026-11-16)
runner: inline (one Claude Code session on Sonnet with the Opus advisor tool on, the `simulate-with-advisor` pattern; same build branch as T-0133)
model: Sonnet + Opus advisor (four fixed calls)
created: 2026-11-16 by Claude

# T-0134: D22 phase G1 — the owner and entity register, opened at 1 January 1959

## Goal
Build the register of D22 section 5: owners, entities and dated links (holds, manages, operates), integrated ownership and control, groups,
the wedge and the concentration figures, opened at 1 January 1959 from approved canon, the firms block's 469 groups, the production layer's
works and the research files. The register is a **shadow**: it publishes `finance.register` and changes no other number. It is the base G2
(company accounts) and G3 (banks) build on.

## Why the advisor
G1 sets method that every later phase inherits (how owners map onto D14's entity kinds, how the 469 anonymous groups become named houses,
how the opening is conditioned on approved totals). Those three judgements go to the Opus advisor; the rest is mechanical and runs without it.

## Scope (the only files you may create or change; one path per bullet)
- `sim/kerala_sim/world/register.py` (new: pure functions, no World)
- `sim/kerala_sim/world/engines/finance.py` (the engine from T-0133: load the register, publish `finance.register`)
- `sim/kerala_sim/world/entities.py` (only if a link type or field is missing; no change to existing behaviour)
- `sim/params/finance/register_1959.yaml` (new: the opening register, every row with a source or an assumption id)
- `sim/params/finance/register.yaml` (new: thresholds and rules)
- `sim/params/prod/works.csv` (names only, see step 7)
- `sim/params/schema.yaml` (the `finance.register` channel only)
- `sim/policy/params/finance.yaml` (G1 levers)
- `sim/tests/test_d22_g1.py` (new)
- `sim/ENGINES.md`
- `sim/design/D22-finance-sector.md` (a "G1 as built" note under section 19 only)
- `collab/advisor/d22-g1-log.md` (new: the advisor log)
- `collab/reports/T-0134.md` (new)
- `collab/BOARD.md`

## What G0 left you (T-0133, merged; read `collab/reports/T-0133.md`)
- `Ledger.sector_balance`, `Ledger.subs`, `Ledger.side`, `Ledger.sub_pair`; the sub convention (`firm:<id>` = institution `firm`, sub `<id>`;
  bin `bin:<sector>:<owner_class>`; `main` the remainder) is in the `ledger.py` docstring. G1 posts nothing to the ledger: the register is
  people and links, not balances (balances on named subs are G2).
- The `finance` engine (`engines/finance.py`, phase close, native from 1959-01) already writes `finance.month` and `finance.year`. Add
  `finance.register` to `params/schema.yaml` (the runner refuses an undeclared channel; T-0133 needed the same) and to the engine's `writes`.
  `schema.yaml` is therefore in scope for this one line.
- `world/finance_era.py` (`gate_open`, `lead_years`) and `policy/params/finance.yaml` (`finance.on`, `finance.era.max_lead_years`): add the G1
  levers to that file. If the count in `tests/test_params_tree.py::test_load_all` moves, it already excludes `finance.*`; it should not.
- **In a cloud container** the full suite has a baseline of failing tests (the large world tables, `KSIM_WORLD_DATA`, are absent;
  `test_parity_1951`, `test_canon_parity_B` and some `test_world_*` among them). Pass means: the failing set is the same before and after
  your change (`grep -E '^(FAILED|ERROR)'` on both runs, `diff`). The `worldtrade` shadow engine needs `sim/data/world/trade_year.csv`,
  also absent: drop it from both runs of the no-change check, as T-0133 did, and say so. Install `pytest pytest-xdist` and `requirements.txt`
  first if missing.

## Steps
1. **Read** (chunked): D22 sections 5, 6.4 and 15; D14 sections on kinds and links (`sim/design/D14-named-entities.md`, about lines 60-175);
   `sim/kerala_sim/world/entities.py` (KINDS, the record fields, how links are stored); `research/d22-canon-survey.md` section 6;
   `research/real-kerala-companies-ownership.md` section 4; `research/real-kerala-large-firms-1947-1960.md` section 1;
   `sim/runs/firms-1938-1947-s1938/groups_top.json` and `summary.md`; `sim/econ/firms2.py` lines 1-60 and where the World keeps the firms block's
   state after 1948 (find it: the 1958 approved World's econ state); `sim/params/prod/works.csv`; how `sim/kerala_sim/prod/kernel.py` uses the
   `owner` column (line ~72).
2. **Advisor call 1: the data model.** Before writing code, read into the transcript: D14's KINDS and link storage, the canon company table
   (canon survey section 6), the top-15 groups and their fields, the prod `owner` codes and where they act. Then propose, in a short list:
   which D14 kind each owner type uses (a family or house, the state, a state holding body such as KIRI, a foreign parent, an institution, the
   public bin); how `holds`, `manages` and `operates` links are stored with dates; the id scheme (`group:kandathil`, `firm:fact`...); and the mapping
   rule from the 469 groups to named houses (canon's five houses Kandathil, Meenachil, Thrissur, Vanchinad, Venad to the five largest saved
   groups by community and home sector; the Kodial group as KIRI-held). Ask the advisor; log the answer.
3. **Pure functions** (`world/register.py`): build matrices A (entity × entity) and D (owner × entity) from the links valid at a date;
   `integrated(D, A)` = D (I − A)⁻¹ with a check that every column of A sums to at most 1 and I − A is invertible (refuse a cycle that does not
   converge); `controller(entity, date, thresholds)` by the weakest-link rule with the managing-agency override (D22 5.3, 5.4); `groups(date)`;
   `wedge(entity)` = control − cash-flow rights; `concentration(date)` = the top-5, 10 and 20 groups' shares of corporate capital and the state,
   foreign (sterling, Indian, other) and Kerala-private shares.
4. **The opening register** (`params/finance/register_1959.yaml`). Owners and entities with holdings, from (in this order of precedence):
   approved canon (FACT 51% state and 49% Seshasayee Brothers; Kerala State Minerals 60% state and 40% London Cosmopolitan; Kerala Titanium 52% state;
   KIRI's holdings including Punalur paper and plywood and the Kodial group's former assets; the Kerala Industrial Bank wholly state; KIDC up to 26%
   stakes; the Plantation Finance Corporation; KSFC; the group banks: Travancore National Bank to Kandathil, Meenachil Bank to Meenachil); then the
   research files (Travancore-Cochin Chemicals: state majority, FACT and Mettur Chemical minority; Indian Aluminium under Aluminium Ltd of Canada;
   Tata Oil Mills under Tata; ALIND under the Seshasayee group; the foreign houses and their estates, with Harrisons & Crosfield, Peirce Leslie and
   Aspinwall as managing agents; the Plantation Inquiry Commission shares); then D22 section 15's verdicts. Where a share is unknown, use an
   `A-FS-O*` assumption with a band, never a silent number. Each of the 15 prod works gets an `operates` link from its entity.
5. **Advisor call 2: the opening against canon.** Read into the transcript a table of the opening: each sector's capital by owner class from the
   register plus bins, against the approved figures it must match (the firms block's capital by sector and owner carried to 1958 from A-EC39;
   canon 1947 anchor: state 53.5%, Kerala firms 23.3%, European 16.5%; top five houses 12% of modern capital). Propose how the bins absorb the
   difference (a logged conditioning offset per sector, D7) and which gaps stay assumptions. Ask; log.
6. **The engine** (`engines/finance.py`): in January 1959 load the opening; each January publish `finance.register` (owners, entities,
   links valid that month, U, controllers, groups, wedges, concentration) and keep the link history (links are dated, never deleted or rewritten;
   a change closes a link and opens another). No lifecycle events in G1 (they are G8). Shadow: nothing else reads it yet.
7. **`works.csv`**: correct the names to canon (`fact` → "Fertilisers and Chemicals Kerala (FACT)"; `ttp` → "Kerala Titanium"; `ire` →
   "Kerala State Minerals rare-earths plant"). **Owner codes** (`indal` and `tomco` to `foreign`; `ire` to `state`): change them only if a 1959-60
   run shows prod's outputs unchanged; if the owner code moves any number, leave the codes, record the intended change in the register only, and
   say so in the report (the code change then waits for prod's live switch).
8. **Levers** (`policy/params/finance.yaml`): `finance.control.threshold_listed` (0.20), `finance.control.threshold_unlisted` (0.50),
   `finance.agency.fee_share` (0.10) as D22 section 21.
9. **Advisor call 3: the results.** Read into the transcript the 1959 concentration table, the ten largest groups with their entities and
   wedges, the state's integrated share through KIRI, and any entity whose controller looks wrong. Ask whether anything contradicts canon or
   the research; fix; log.
10. **Tests** (`tests/test_d22_g1.py`): U on a known three-level pyramid (hand-computed); the weakest-link rule and the agency override; a cycle
    that does not converge is refused; entities plus bins equal the sector totals within 1e-6; the canon shares above are reproduced exactly in the
    opening; every row of `register_1959.yaml` has `source` or `assumption`; links are append-only.
11. **The no-change check**: 1959-01 to 1960-12 from the approved 1958 World, with and without the register: identical apart from `finance.*`
    (and `prod.*` names only, if step 7 changed names).
12. **Advisor call 4: before the report.** Read the test tail, the diff result and the open-items list into the transcript; ask for anything
    missed; log. Then write `collab/reports/T-0134.md` (built, files, commands, run ids, the concentration table, assumptions added, open items for
    G2 and G3, advisor calls and what each changed), a BOARD line, and the "G1 as built" note in D22.

## Advisor rules (from `.claude/skills/simulate-with-advisor/SKILL.md`)
- Check at the start that the `advisor` tool is in the tool list; if not, stop and tell the user.
- The advisor sees only the transcript: read the evidence in first and state in one line what you are about to decide; commit work before a call.
- Four calls (steps 2, 5, 9, 12). One extra only when stuck (the same failure after two fixes). No "done?" calls.
- Where advice conflicts with evidence, decide from the evidence and log the conflict.
- Log each call in `collab/advisor/d22-g1-log.md`: number, question, what it changed (nothing / a fix / a different decision).

## Done when
- The full suite passes, the parity tests unchanged; `tests/test_d22_g1.py` passes.
- The 1959-60 pair differs only in `finance.*` (and prod names if renamed).
- The opening reproduces the canon shares; every number has a source or an assumption.
- Report, log and BOARD line committed on the build branch.

## Checks to run (from `sim/`)
- Windows: `../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup | tail -15`; Linux or cloud: `python -m pytest tests -q -n auto --dist loadgroup | tail -15`

## Rules
- No approved timeline, wiki, canon or state page is edited. A conflict with canon goes in the report for the user.
- Never invent a real-world fact: an unknown real share is an assumption with a band, flagged for checking (the user: research is checked during the build).
- Keep context small (chunked reads, `| tail`, `head`). Stop and report if the session nears its limit.

## Review
<!-- Claude fills this in: merged / rejected and why -->
