status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0020 (no shared files). T-0019 waits for this task (both change politics.py).

# T-0018: K7 effects layer: approved negotiation outcomes change engine inputs (P1-8)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0018`, branch `agy/T-0018`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0018\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0018\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim`: `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`.
  It should say `227 passed`. Write the number in your report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, all of `sim/kerala_sim/politics/` and
  `sim/kerala_sim/econ/` **except** the one change to `monthly/economy_m.py` in step 5.
- **The approved months 1947-08..1949-12 must stay identical** (`tests/test_world_big.py`, `tests/test_world_monthly.py`
  must pass unchanged).
- Commit on your branch at the end with the message `T-0018: K7 effects layer`.

## Goal
The `negotiations` engine (T-0014) draws the 1950 menus (`sim/params/negotiations/1950.yaml`, approved by the user) and
returns each outcome as a proposal, but nothing in the World changes: Burma delivering only half its rice does not touch
the food engine. This task adds **effects**: data under each menu option saying what that outcome changes, and a new
`effects` engine that applies them from the outcome's month through the engines' own inputs. Kinds:

| kind | Fields | Applied by | Meaning |
|---|---|---|---|
| `fact` | `name`, `value` | `effects` writes `effects.facts`; `hazards` merges them over its YAML facts | a named fact true from the outcome month |
| `news` | `months`, optional `approval`, `grievance`, `target` | `politics` adds it to its active news (T-0015 shape) | a politics event lasting `months` months, starting in the outcome month |
| `import_cap` | `mult`, `to` ("YYYY-MM") | `agriculture` multiplies its 60,000 t monthly import cap | supply limits from the outcome month to `to` inclusive; several multiply |
| `ledger` | `entry` (a policy-ledger entry: id, year, kind, head, lakh, title, source) | `econ` adds it to the model's ledger at its next annual step | a fiscal decision for a later year |
| `registry` | `registry`, `item`, `field`, `value` | the Result's `registry` list (run folder only) | a change to a registry (foreign relations, territory) |

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/effects.py` (new: schema, validation, helpers)
- `sim/kerala_sim/world/engines/effects.py` (new: the engine)
- `sim/kerala_sim/world/kits/negotiate.py` (only: `Menu` gets `effects`; `load` validates it)
- `sim/kerala_sim/world/engines/negotiations.py` (only: the new `negotiations.resolved` state, step 3)
- `sim/kerala_sim/world/engines/agriculture.py`, `politics.py`, `hazards.py`, `econ.py` (only the reads in step 4)
- `sim/kerala_sim/monthly/economy_m.py` (only step 5)
- `sim/params/negotiations/1950.yaml` (only: add the `effects` blocks given in step 6, nothing else)
- `sim/params/negotiations/README.md` (document `effects`)
- `sim/params/engines.yaml`, `sim/params/world_modes.yaml` (step 7)
- `sim/tests/test_world_effects.py` (new)
- plus the task status line and `collab/reports/T-0018.md`

## What to build

### 1. `sim/kerala_sim/world/effects.py`
```python
"""Effects of approved K7 outcomes (sim/BUILD-PLAN.md P1-8). A-NG5: the effect sizes in the menu files are Claude's
(weak) and act from the month the outcome is known."""
KINDS = ("fact", "news", "import_cap", "ledger", "registry")

def validate(effects: dict, menu_key: str, options: dict) -> None:
    """effects: {option string: [effect dict, ...]}. ValueError if an option is not one of the menu's options, a kind is
    not in KINDS, or a required field is missing (fact: name, value; news: months >= 1 and at least one of approval,
    grievance; import_cap: 0 < mult <= 1 and to; ledger: entry with id, year, kind, head; registry: registry, item,
    field, value). News grievance issues and targets are checked with kerala_sim.world.news.load's rules (reuse them)."""

def effects_of(menu, outcome: str) -> list[dict]:
    """menu.effects.get(outcome, []) (a copy)."""
```

### 2. `sim/kerala_sim/world/kits/negotiate.py`
`Menu` gets a last field `effects: dict = field(default_factory=dict)` (use `dataclasses.field`; keep the class frozen if
it is, using a default factory is allowed). `load` reads `m.get("effects") or {}` and calls `effects.validate` on it.

### 3. `sim/kerala_sim/world/engines/negotiations.py`
- `writes` gains `"negotiations.resolved"`.
- In `step`, collect `resolved = [{"key": k, "outcome": r["outcome"], "label": tick.label, "year": y,
  "effects": effects_of(menu, r["outcome"])}]` for every non-void item popped this month. To get the menu, keep a dict
  `self._menus = {key: Menu}` filled when a file is drawn (save/load: not needed, rebuild it from `load(year)` on demand
  if missing). `world.put("negotiations.resolved", resolved, self.key)` every month (an empty list when none).
- `load_canon` and `handover` put `[]`.

### 4. The `effects` engine: `sim/kerala_sim/world/engines/effects.py`
```python
class Effects(BaseEngine):
    """Applies K7 effects (P1-8, A-NG5). Import months: empty state. Native: from each resolved outcome's effects."""
    key = "effects"
    cadence = frozenset({"M"})
    reads = ("negotiations.resolved",)
    writes = ("effects.facts", "effects.news", "effects.import_cap_mult", "effects.ledger")
    # state: self.facts = {}; self.caps = [] (list of {"mult", "to", "source"}); self.ledger = [] (entry dicts, cumulative)
    # load_canon: put facts {}, news [], import_cap_mult 1.0, ledger [] ; return Result()
    # step:
    #   news_now = []; registry = []
    #   for item in world.get("negotiations.resolved", self.key):
    #     src = f"k7:{item['key']}:{item['label']}"
    #     for e in item["effects"]:
    #       fact -> self.facts[e["name"]] = e["value"]
    #       news -> news_now.append({"source": src, "event": {k: e[k] for k in ("approval", "grievance", "target") if k in e},
    #                                "left": e["months"]})
    #       import_cap -> self.caps.append({"mult": e["mult"], "to": e["to"], "source": src})
    #       ledger -> self.ledger.append(dict(e["entry"], source=src))
    #       registry -> registry.append({"registry": e["registry"], "item": e["item"], "field": e["field"],
    #                                     "value": e["value"], "source": src, "label": tick.label})
    #   self.caps = [c for c in self.caps if c["to"] >= tick.label]
    #   mult = product of c["mult"] for c in self.caps   (1.0 if none)
    #   world.put each of the four paths; indicators {"import_cap_mult": round(mult, 3)} only when mult != 1.0
    #   return Result(registry=registry, indicators=..., assumptions=["A-NG5"])
    # save/load: facts, caps, ledger as effects.json
```

Readers (each uses `try: ... except KeyError: <default>` so test Worlds without the effects engine still work):
- **agriculture** (`step` only): `mult = world.get("effects.import_cap_mult", self.key)` (default 1.0) and call
  `eco.food_month(..., import_cap_t=60000.0 * mult)`. Add `"effects.import_cap_mult"` to `reads`.
- **politics** (`step` only, next to the hazard news): `self.news_active += world.get("effects.news", self.key)`
  (default []), added **before** the call to `_active_news_tick`, so the items act this month. Add `"effects.news"`
  to `reads`.
- **hazards** (`step` only): `ctx = {**facts_at(...), **{k: v for k, v in effects_facts.items()}, ...}` with
  `effects_facts = world.get("effects.facts", self.key)` (default {}). Add `"effects.facts"` to `reads`.
- **econ** (`step` only, before `_ensure_model(y)` advances): for each entry in `world.get("effects.ledger", self.key)`
  (default []) whose id is not yet in the model's ledger: if `entry["year"] > self.model.core.year` (build the model
  first with `_ensure_model(y - 1)` if it is None), append `ledger.Entry(**{k: entry[k] for k in Entry fields})`;
  otherwise add the proposal `{"engine": "econ", "kind": "ledger_effect_too_late", "id": f"late-{entry['id']}",
  "p": 1.0, "text": ...}` to the Result. Add `"effects.ledger"` to `reads`. Check `econ/ledger.py` for the Entry fields.

### 5. `sim/kerala_sim/monthly/economy_m.py`
`food_month(fs, y, m, pop, harvests, horizon=4, import_cap_t: float = 60000.0)`: replace the literal `60000.0` in the
imports line with `import_cap_t`, and mention it in the docstring. Nothing else changes (the default keeps every canon
number identical).

### 6. Add these `effects` blocks to `sim/params/negotiations/1950.yaml` (Claude's design, A-NG5; copy exactly, each
under its menu, after `month:`)
```yaml
# india_republic
    effects:
      "confirmed by an exchange of letters": [{kind: fact, name: treaty_status, value: "confirmed with the Republic"}]
      "India asks to reopen the tariff and re-export clauses":
        - {kind: fact, name: treaty_status, value: "review of the tariff and re-export clauses"}
        - {kind: news, months: 3, approval: -0.005}
      "India asks for a new treaty":
        - {kind: fact, name: treaty_status, value: "new treaty asked for"}
        - {kind: news, months: 6, approval: -0.01, grievance: {india: 0.05}}
# rupee_changeover
    effects:
      "accepted, with a swap line between the Reserve Banks": [{kind: fact, name: rbk_inr_swap_line, value: true}]
      "accepted, with a request for consultation before any par change": [{kind: fact, name: india_par_consultation, value: true}]
      "India asks for a one-year delay (agreed)": [{kind: fact, name: krs_par_from, value: "1951-08"}]
# pakistan_legation_india
    effects:
      "no objection after the pact": [{kind: registry, registry: foreign_relations, item: Pakistan, field: level, value: "legation (1950)"}]
      "a formal note of concern":
        - {kind: registry, registry: foreign_relations, item: Pakistan, field: level, value: "legation (1950)"}
        - {kind: fact, name: india_note_on_karachi, value: true}
      "India asks Kerala to wait": [{kind: fact, name: pakistan_legation_delayed, value: true}]
# pak_trade
    effects:
      "signed for Kerala goods under certificates of origin":
        - {kind: fact, name: pak_trade_arrangement, value: true}
        - {kind: registry, registry: foreign_relations, item: Pakistan, field: trade, value: "arrangement for Kerala goods (1950)"}
# mahe_referendum
    effects:
      "postponed by France": [{kind: fact, name: mahe_status, value: "referendum postponed"}]
      "cancelled; France offers talks on a transfer instead": [{kind: fact, name: mahe_status, value: "transfer talks"}]
# mahe_vote
    effects:
      "merger with Kerala wins by over 80%":
        - {kind: fact, name: mahe_status, value: "voted to merge"}
        - {kind: registry, registry: territory, item: "Mahé", field: status, value: "voted to merge with Kerala; transfer to be negotiated"}
        - {kind: news, months: 3, approval: 0.01}
      "merger wins narrowly":
        - {kind: fact, name: mahe_status, value: "voted to merge"}
        - {kind: registry, registry: territory, item: "Mahé", field: status, value: "voted narrowly to merge with Kerala; transfer to be negotiated"}
        - {kind: news, months: 3, approval: 0.005}
      "Mahé stays French":
        - {kind: fact, name: mahe_status, value: "stays French"}
        - {kind: news, months: 3, approval: -0.005, target: {division: [malabar]}}
# point_four
    effects:
      "signed for public health and fisheries":
        - {kind: fact, name: point_four, value: "public health and fisheries"}
        - {kind: registry, registry: foreign_relations, item: United States, field: point_four, value: "public health and fisheries (1950)"}
      "signed for public health only":
        - {kind: fact, name: point_four, value: "public health"}
        - {kind: registry, registry: foreign_relations, item: United States, field: point_four, value: "public health (1950)"}
      "the US asks for a wider clause; no agreement": [{kind: fact, name: point_four, value: "none"}]
# china_relations
    effects:
      "relations with ambassadors, as with India": [{kind: registry, registry: foreign_relations, item: China, field: level, value: "ambassadors (1950)"}]
      "charge level only, as with Britain": [{kind: registry, registry: foreign_relations, item: China, field: level, value: "charge d'affaires (1950)"}]
      "no relations this year": [{kind: registry, registry: foreign_relations, item: China, field: level, value: "recognised, no relations"}]
# monazite_us
    effects:
      "a civil-use purchase contract": [{kind: fact, name: thorium_sales_us, value: "civil-use contract"}]
      "presses, linking aid": [{kind: fact, name: us_pressure_monazite, value: true}]
# colombo
    effects:
      "full participant": [{kind: fact, name: colombo_plan, value: "member"}]
      "observer": [{kind: fact, name: colombo_plan, value: "observer"}]
      "not invited": [{kind: fact, name: colombo_plan, value: "not invited"}]
# ceylon
    effects:
      "letters: Kerala takes back registrants": [{kind: fact, name: ceylon_letters, value: true}]
      "Ceylon grants citizenship to a quota of long-resident Malayalis": [{kind: fact, name: ceylon_quota, value: true}]
# burma_rice  (A-NG5: Burma is taken as about 60% of Kerala's rice imports; weak, no 1950 supplier data)
    effects:
      "most of the contract, late": [{kind: import_cap, mult: 0.9, to: "1950-12"}]
      "about half": [{kind: import_cap, mult: 0.75, to: "1950-12"}]
      "deliveries stop for months": [{kind: import_cap, mult: 0.55, to: "1950-12"}]
# siam_rice  (the 60,000 t contract is the baseline the cap already assumes)
    effects:
      "about 30,000 t": [{kind: import_cap, mult: 0.95, to: "1950-12"}]
      "price too high: spot purchases only": [{kind: import_cap, mult: 0.9, to: "1950-12"}]
# gatt
    effects:
      "admitted": [{kind: fact, name: gatt_member, value: true}]
```
(The `# key` comment lines only show where each block goes; do not copy them.) Option strings must match the menu's
options exactly; `validate` will tell you if one does not.

### 7. Registry and modes
- `engines.yaml`: add `- {key: effects,     module: kerala_sim.world.engines.effects,     class: Effects,          enabled: true}`
  directly after the `negotiations` line.
- `world_modes.yaml`: add `effects` at the end of the engines list of the 1947-1949 import rule.

### 8. Tests: `sim/tests/test_world_effects.py`
Copy the `restore_wpi_anchors` autouse fixture from `tests/test_world_big.py`. A module-scoped fixture runs the full
World (all engines) for seed 1950 from 1947-08 to 1950-12 (in Claude's check run with this seed: Burma "about half" in
1950-06, Siam renewed, Point Four for health and fisheries in 1950-07, Mahé cancelled with France offering talks; use what
you see and report it).
```python
def test_validate_rejects():           # unknown option, unknown kind, mult 1.5, news without months -> ValueError
def test_1950_file_valid():            # load("1950") succeeds; burma_rice has 3 effect lists
def test_food_month_default_unchanged():  # food_month with import_cap_t=60000.0 gives the same dict as without it
def test_import_unchanged(run1950):    # history events/draws/indicators 1947-08..1949-12 equal the canon records'
def test_import_cap_applied(run1950):  # from the Burma outcome month to 1950-12, every month's rice_imports_t <= 60000 x the
                                       # product of the active caps (+1e-6); and the indicator import_cap_mult is present
def test_facts_reach_state(run1950):   # effects.facts has point_four (or the fact the seed drew) and mahe_status
def test_registry_items(run1950):      # at least one registry item with registry "foreign_relations" in a 1950 record
def test_news_reaches_politics(tmp_path, monkeypatch):  # a tmp menus folder with a 1950.yaml of one menu, one option,
                                       # month "1950-02", effect news approval -0.2 for 6 months (Negotiations.FOLDER):
                                       # approval in 1950-06 is lower than in run1950 (print both)
def test_ledger_effect(tmp_path, monkeypatch):  # a tmp 1950.yaml with one menu whose effect is a ledger set_head of
                                       # Rs 10 lakh "test head" for 1951: run to 1951-02 with the election halt off
                                       # (tmp world_adapters with politics.autonomous true, via Politics.ADAPTERS_PATH):
                                       # the 1951 econ budget has "test head" = 10 (rounded)
def test_save_load(tmp_path):          # Effects save then load keeps facts, caps, ledger
```

## Done when
- All new tests pass; the full suite passes (227 + 10 = 237; report the number); `test_world_big.py`,
  `test_world_monthly.py`, `test_negotiate.py` pass unchanged.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag eff-smoke --no-log` completes.
  Paste in the report: the 1950 resolved outcomes with their effects, the monthly rice_imports_t and import_cap_mult
  for 1950, and the approval path. Not canon: write nothing into `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0018 diff --stat main` lists only Scope files.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0018\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_effects.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run; `git -C C:\Users\anant\kerala-agy\wt\T-0018 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/kits/negotiate.py`, `world/engines/negotiations.py`, `world/news.py`, `world/engines/politics.py`,
  `world/engines/hazards.py`, `world/engines/agriculture.py`, `world/engines/econ.py`, `econ/ledger.py`
- `sim/kerala_sim/monthly/economy_m.py` lines 100-135
- `sim/params/negotiations/1950.yaml`, `README.md`; `sim/tests/test_negotiate.py`, `test_world_big.py`

## Review
Merged 2026-10-22 by Claude. To spec; 10 tests; 246 pass on main with T-0020 (economy_m.py auto-merged: different
functions). The dispatcher flagged econ.py, hazards.py and politics.py as out of scope; that was a false alarm caused
by Claude's spec, which listed four paths on one Scope line. Lesson: one path per Scope bullet. Seed 1950 (not canon):
- Burma delivers "about half", so imports are capped at 45,000 t a month from June;
- approval in December is 35.9 against 36.5 without the effects;
- the Mahé result is void because France cancelled the referendum;
- facts and registry items reach state.
