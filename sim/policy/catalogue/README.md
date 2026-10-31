# The policy catalogue (D5 section 1; T-0066)

Policies held as data. The government agent (T-0069) chooses from them; the 1947-51 decisions the user approved are
the status quo (`canon_1947_1951.yaml`). Code: `kerala_sim/world/catalogue.py`.

## Files
- `*.yaml` (not starting with `_`): lists of entries. Ids must be unique across all files.
- `_families.yaml`: parametric families generated on load (`origin: family`); weak assumptions A-CT1..3 in ENGINES.md.

## Fields
`id`, `title`, `domain`, `kind`, `origin`, `importance` are required. Others: `real`, `available`
(`from`, `until`, `requires`, `excludes`, `when`), `instrument`, `new_params`, `cost`, `shift`, `controversy`,
`stances`, `politics`, `matrix`, `evidence`, `decoy`.
- kind: act, money_measure, executive, institution, treaty_initiative, programme
- origin: canon, transplant, mirror, analogue, user, family
- importance: minor, normal, major, critical
- domain: land, labour, tax, spending, education, health, food, industry, money, trade, foreign, defence, language,
  community, constitution, media, science, social, transport, power
- `instrument` names params in the param tree; a param that does not exist yet goes in `new_params` (with
  `source`) and the value must come from approved text.
- `politics` is a key of `sim/params/politics_policies.yaml`; `matrix` rows are ids of `sim/design/interaction_matrix.csv`.
- `when` is a string over a context: names, numbers, `< <= > >= == !=`, `and or not`, brackets. A missing name is false.
- Canon entries add `canon: {adopted: YYYY-MM, decision: "<approved text>", source: <repo path>}` and optionally
  `repealed: YYYY-MM`. Canon entries are history: `in_force(label)` lists them, `available()` never offers them.

## Example
```yaml
- id: land.malabar_canara_tenancy_act
  title: "Malabar and Canara Tenancy Act 1948"
  domain: land
  kind: act
  origin: canon
  available: {from: "1948-03"}
  canon:
    adopted: "1948-03"
    decision: "Act 4 of 1948: fixity of tenure, fair rent, no eviction; no ceiling"
    source: timeline/1948/03.md
  instrument:
    - {param: hazard.fact.tenancy_act, value: true}
  politics: land_tenure_fixity
  importance: critical
  evidence: ["timeline/1948/_year.md P1"]
```

## Adding an entry
Add it to a `*.yaml` file, keep the id unique, cite the approved text (canon) or the research file (`evidence`), and run
`python -m kerala_sim.world catalogue check` from `sim/` with `PYTHONPATH=.` (prints nothing and exits 0 when clean).
`catalogue list --at 1952-01 [--available]` shows id, kind, origin and status.
