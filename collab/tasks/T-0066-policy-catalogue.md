status: open
runner: Sonnet subagent (phase C one-shot; user 2026-10-31 "Do the full Phase C in one shot")
model: sonnet
created: 2026-10-31 by Claude
phase: C, task C-0a (`sim/design/D12-build-phase-C.md` §3; design `sim/design/D5-decisions.md` §1, §2, §8)
depends: main at or after the gate B bundle (4e1d566)

# T-0066: Policy catalogue: schema, loader, validator, parametric families, and the approved 1947–51 decisions as `canon` entries

## Goal
The government agent (T-0069) will choose policies from a catalogue held as data. This task builds that catalogue's
code and fills it with the decisions the user has already approved for 1947–51, so the agent sees them as the status
quo. Nothing reads the catalogue yet, so **no engine number may change**: parity P′ and the full suite must pass as
they do on main.

## Scope (the only files you may create or change; one path per bullet)
- `sim/kerala_sim/world/catalogue.py`
- `sim/kerala_sim/world/__main__.py`
- `sim/policy/catalogue/README.md`
- `sim/policy/catalogue/_families.yaml`
- `sim/policy/catalogue/canon_1947_1951.yaml`
- `sim/policy/README.md`
- `sim/tests/test_catalogue.py`
- `sim/ENGINES.md`
- `collab/reports/T-0066.md`

## Read this first
- The working rules of `collab/tasks/T-0035-*.md` ("Read this first"), with this task's worktree in place of T-0035's paths.
- `collab/PROTOCOL.md`, "Firm rules for the worker". The firm rule that matters most here: **never invent a real-world
  fact or an approved decision.** Every canon entry must point to the approved text it comes from. If you cannot find
  it, leave the entry out and list it in the report.

## Steps
1. **Schema and loader** (`kerala_sim/world/catalogue.py`).
   - An entry has the fields of D5 §1.1: `id`, `title`, `domain`, `kind`, `origin`, `real`, `available` (`from`,
     `until`, `requires`, `excludes`, `when`), `instrument`, `cost`, `shift`, `controversy`, `stances`, `politics`,
     `matrix`, `importance`, `evidence`.
   - Allowed values:
     - `kind`: act, money_measure, executive, institution, treaty_initiative, programme.
     - `origin`: canon, transplant, mirror, analogue, user, family.
     - `importance`: minor, normal, major, critical.
     - `domain`: land, labour, tax, spending, education, health, food, industry, money, trade, foreign, defence,
       language, community, constitution, media, science, social, transport, power.
   - Canon entries add `canon: {adopted: "YYYY-MM", decision: "<text of the decisions.md or timeline row>", source:
     "<repo path>"}`, and optionally `repealed: "YYYY-MM"`.
   - `Catalogue.load(folder=None)` reads every `*.yaml` in `sim/policy/catalogue/` except names starting with `_`, then
     the families from `_families.yaml`. Ids must be unique across files.
   - `Catalogue.in_force(label)`: the canon entries adopted on or before `label` and not repealed by it.
   - `Catalogue.available(label, in_force, when_ctx=None)`: the entries whose `available.from`/`until` include `label`,
     whose `requires` are all in `in_force`, whose `excludes` are all outside it, and which are not themselves in force.
     `when` is a string like `"land.tenant_share > 0.25"`: evaluate it only with a small safe parser over `when_ctx`
     (names, numbers, `< <= > >= == and or not`); never `eval`. A missing name makes the condition false.
2. **Validator** (`Catalogue.validate(tree=None) -> list[str]`, empty when clean). It reports:
   - unknown enum values, a missing required field, a duplicate id;
   - a `requires` or `excludes` id that does not exist;
   - an `instrument.param` that is not in the param tree (`ParamTree.load()`), unless the entry lists it under
     `new_params` (the params T-0069 will create);
   - a `politics` key missing from `sim/params/politics_policies.yaml`;
   - a `matrix` row missing from `sim/design/interaction_matrix.csv`;
   - a canon entry without `canon.adopted`, `canon.decision` or `canon.source`, or whose `source` file does not exist;
   - stance values outside −1..1, `controversy` outside 0..1.
3. **Parametric families** (`_families.yaml`; D5 §1.2 "Engine-made"). A family generates entries on load with
   `origin: family`. Three families now, as examples the agent will use in T-0069:
   - `tax_rate_step`: for each tax-rate param in the tree (a list in the family), a raise and a cut by a step.
   - `spending_head_growth`: for each budget head in `sim/params/policy_ledger.yaml` and the fiscal heads, growth by
     +5%, +10% or a cut of 10% (`kind: money_measure`).
   - `wage_floor_step`: for each `labour.min_wage.*` param, a raise by a step.
   Generated ids are `family.<family>.<param or head>.<variant>`. Use only params that exist; if a family finds none,
   it generates nothing and the report says so. Shift, controversy and stances for families are logged assumptions
   (A-CT1..), weak, written in ENGINES.md.
4. **The canon entries** (`canon_1947_1951.yaml`). One entry per approved policy decision of 1947-08..1951-12 that is
   still in force or matters to the status quo: acts, executive measures, institutions, money measures, treaty
   initiatives and programmes.
   - **Where to find them** (read in this order):
     - `state/decisions.md` (rows dated 2026-10-12 onwards that approve a 1947–51 year);
     - `timeline/1947/`..`timeline/1951/`: the `decisions:` front matter of each page and the year pages' "Year
       proposal" sections;
     - `sim/params/policy_ledger.yaml` (budget heads);
     - the param tree's `by: canon:` and `by: k7-` changes (`sim/policy/params/*.yaml`);
     - the K7 menus `sim/params/negotiations/*.yaml` and the approved draws in the runs listed by
       `sim/params/canon_runs.yaml` and `amendments.APPROVED_1951_RUN`;
     - the Constitution's chapters (`kerala_sim/legislature/constitution.py`, the 1951 run's legislature state).
   - Leave out one-off events that are not policies (a vote at the UN, a recognition, a visit) unless they set a
     standing policy. A treaty in force is an entry (`kind: treaty_initiative`, `canon.adopted` = entry into force).
   - `instrument` names only params that exist. Where the decision should set a param that does not exist yet, put it
     in `new_params` with the value the approved text gives; never a value from your own judgement.
   - `shift`, `controversy` and `stances` for canon entries: fill them only where the approved text or the politics
     engine's existing `politics_policies.yaml` effects give a basis, and say which in `evidence`. Otherwise leave them
     out; the validator allows canon entries without them.
   - Expect roughly 40–80 entries. List in the report every candidate you left out and why.
5. **CLI** (`python -m kerala_sim.world catalogue check` and `catalogue list --at 1952-01 [--available]`).
   `check` prints the validator's findings and exits 1 if there are any. `list` prints id, kind, origin and status.
6. **Tests** (`tests/test_catalogue.py`): loading; unique ids; the validator catches each listed fault on a small
   fixture written to `tmp_path`; `in_force` and `available` on a fixture with `requires`, `excludes`, `when` and
   `until`; the `when` parser refuses anything outside its grammar; the real catalogue validates clean; families
   generate the expected ids for a fixture tree; and `in_force("1952-01")` on the real catalogue includes every canon
   entry not repealed.
7. **Docs.** `sim/policy/catalogue/README.md` (the schema, with one full example, and how to add an entry); a line in
   `sim/policy/README.md` pointing to it; the A-CT assumptions in ENGINES.md.

## Done when
- `python -m kerala_sim.world catalogue check` prints nothing and exits 0.
- The full suite passes, with P′ (`tests/test_canon_parity_B.py`) and `tests/test_parity_1951.py` unchanged.
- The report lists: the canon entries by domain, each with its source; the candidates left out; the `new_params`
  wanted; the families' generated counts; token use.

## Checks to run (from `sim/`, `PYTHONPATH=.`)
- `../.venv/Scripts/python.exe -m kerala_sim.world catalogue check`
- `../.venv/Scripts/python.exe -m pytest -q tests/test_catalogue.py`
- `../.venv/Scripts/python.exe -m pytest -q -n auto --dist loadfile` (tail only)

## Context to read first
- `sim/design/D5-decisions.md` §1, §2, §8
- `sim/design/D12-build-phase-C.md` §2
- `sim/kerala_sim/world/params_tree.py`
- `sim/policy/README.md`, `sim/policy/params/hazard_facts.yaml`
- `sim/params/policy_ledger.yaml`, `sim/params/politics_policies.yaml`

## Review
<!-- Claude fills this in: merged / rejected and why -->
