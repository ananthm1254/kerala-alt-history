status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0013 (no shared files)

# T-0011: K1 hazard kit v1 and a `hazards` World engine (P1-1)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0011`, branch `agy/T-0011`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0011\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0011\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim`: `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`.
  It should say `157 passed`. Write the number in your report.
- **Read-only:** everything under `sim/runs/`, `state/`, `timeline/`, and **`sim/periods/` (the canon scripts must not
  change by a single byte)**. Tests read canon run files directly and never write into `sim/runs/`.
- Commit on your branch at the end with the message `T-0011: hazard kit v1 and hazards engine`.

## Goal
The approved monthly canon (Aug 1947 - Dec 1949) drew 14 "K1 hazards" every month (strikes, riots, epidemics,
floods...) with code that lives inside the canon scripts `sim/periods/y1947_1948_canon.py` (the catalogue `HZ`, the
1947-48 multipliers `hz_mults`, the outcome sub-model `outcome`) and `sim/periods/y1949_canon.py` (the 1949 multipliers
`hz_1949`). Native years (1950 on) have no hazards at all, so nothing happens in them. This task:
1. puts the catalogue and the 1949 multiplier rules into data (`sim/params/hazards.yaml`, written for you below);
2. writes a kit (`sim/kerala_sim/world/kits/`) that evaluates those rules, draws, and draws outcomes, **reproducing
   the logged canon draws exactly**;
3. adds a `hazards` engine to the World that imports 1947-49 and draws natively from 1950, emitting events.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/kits/__init__.py` (new, may be empty apart from a docstring)
- `sim/kerala_sim/world/kits/hazard.py` (new)
- `sim/kerala_sim/world/kits/hazard_outcomes.py` (new)
- `sim/params/hazards.yaml` (new; content given below, copy it exactly)
- `sim/kerala_sim/world/engines/hazards.py` (new)
- `sim/params/engines.yaml` (add exactly one line, see step 6)
- `sim/params/world_modes.yaml` (add `hazards` to one list, see step 6)
- `sim/tests/test_hazard.py` (new)
- plus the task status line and `collab/reports/T-0011.md`

## Facts about the canon files (check them yourself before coding)
- `sim/runs/month-1947-1948-s1948/months.json` and `sim/runs/month-1949-s1949/months.json`: a dict label -> record.
  Each record has `draws` (a list); the draws with `"kind": "hazard"` are exactly 14 per month, in catalogue order,
  each `{"kind","hazard","title","when","p","draw","fired","mults","base"}`. `mults` values are rounded to 3 decimals
  (`round(v, 3)`); `p` is computed from the **unrounded** multipliers.
- Records have `climate` (with bool `flood`), `food` (with float `shortfall`), `money` (with float `cpi_kerala`),
  `fired` (dict key -> True for the hazards that fired) and, when any fired, `outcomes` (dict key -> outcome dict).
- The canon loop each month (see `y1949_canon.py` around lines 305-315, and `y1947_1948_canon.py` around 386-396):
  ```python
  fired = {}
  for k_, h in HZ.items():                 # catalogue order
      mm = <multipliers for k_ this month>
      d = h.draw(rng_hz, mm, when)          # kits.Hazard.draw: one rng.random() per hazard
      D(y, m).append({"kind": "hazard", **d})
      fired[k_] = d["fired"]
      if k_ == "strike":
          ctx["strike_now"] = d["fired"]   # "firing" (drawn later the same month) reads this
  for k_ in [k for k, v in fired.items() if v]:
      outcomes[k_] = outcome(k_, rng_out, y, m)
  ```
  with `rng_hz = np.random.default_rng(SEED * 10 + 1)`, `rng_out = np.random.default_rng(SEED * 10 + 6)`, SEED = 1948
  for the 1947-48 run (whose first hazard month is 1947-08) and 1949 for the 1949 run (first month 1949-01). Neither
  rng is used for anything else in those scripts.
- 1949 context: `infl_yoy = cpi_kerala(this month) / cpi_kerala(12 months earlier) - 1`, using `money.cpi_kerala`
  from the 1947-48 run's records for 1948 months; `food_short = food.shortfall`; `flood = climate.flood`.
- `kits.Hazard` is in `sim/kerala_sim/monthly/kits.py`: `monthly_p = 1 - exp(-base * prod(mults) / 12)`. Reuse it;
  do not write your own formula.

## Files to write

### 1. `sim/params/hazards.yaml` (copy exactly; Claude wrote it from `hz_1949`)
```yaml
# K1 hazard catalogue and multiplier rules (sim/BUILD-PLAN.md P1-1). Order matters: one uniform is drawn per hazard
# per month in this order. Bases and notes from sim/periods/y1947_1948_canon.py HZ (A-HZ1..12, A-CM1, weak).
# Rules reproduce sim/periods/y1949_canon.py hz_1949 (A-L13) and are used from 1949-01 on. The 1947-48 rules
# (hz_mults) are not ported: those months are imported, never re-drawn.
# Rule forms (kerala_sim.world.kits.hazard.eval_rule): a number | {flag: fact, then: R, else: R} |
#   {months: [..], then: R, else: R} | {since: "YYYY-MM", then: R, else: R} | {window: ["YYYY-MM","YYYY-MM"], then: R, else: R} |
#   {squeeze: var, k: K, x0: X} -> 1 + K*max(0, var - X) | {linear: var, a: A, b: B} -> A + B*var | {var: name}
# A multiplier with `only_if: fact` is left out of the month's dict when the fact is false.
valid_from: "1949-01"
facts:                      # dated facts: the value of the latest change whose `from` <= the month, else `default`
  cpk_parl:     {default: false, changes: [{from: "1949-04", value: true}]}   # approved C1 draw (k7.json cpk_switch)
  rss_ban:      {default: false, changes: [{from: "1949-01", value: true}, {from: "1949-02", value: false}]}  # lifted Feb 1949 (C4)
  min_wages:    {default: true}
  tenancy_act:  {default: true}
  rbk:          {default: true}
  league_mult:  {default: 0.8}  # 1948 K7 League line: "loyal opposition, joint electorates" (month-1947-1948-s1948/k7.json)
hazards:
  - key: strike
    title: "Major strike (coir, cashew, plantations, transport; over 5,000 workers or a week)"
    base: 1.2
    section: economy
    importance: medium
    note: "A-HZ1: about one major strike a year in the coir and cashew belts in the 1940s (weak)"
    mults:
      - {name: "CPK line", rule: {flag: cpk_parl, then: 0.9, else: 1.8}}
      - {name: "price squeeze", rule: {squeeze: infl_yoy, k: 4, x0: 0.08}}
      - {name: "Minimum Wages Act", rule: 0.8, only_if: min_wages}
  - key: general_strike
    title: "General strike"
    base: 0.05
    section: economy
    importance: high
    note: "A-HZ2"
    mults:
      - {name: "CPK line", rule: {flag: cpk_parl, then: 0.9, else: 2.88}}
      - {name: "price squeeze", rule: {squeeze: infl_yoy, k: 4, x0: 0.08}}
  - key: firing
    title: "Police firing with deaths"
    base: 0.15
    section: society
    importance: high
    note: "A-HZ3"
    mults:
      - {name: "CPK line", rule: {flag: cpk_parl, then: 0.8, else: 2.5}}
      - {name: "strike this month", rule: {flag: strike_now, then: 2.0, else: 1.0}}
      - {name: "police restraint (P3)", rule: 0.6}
  - key: land_clash
    title: "Land-campaign clash in Malabar (Karshaka Sangham, jenmis, police)"
    base: 0.3
    section: society
    importance: medium
    note: "A-HZ4"
    mults:
      - {name: "CPK line", rule: {flag: cpk_parl, then: 0.7, else: 2.0}}
      - {name: "Tenancy Act in force", rule: 0.6, only_if: tenancy_act}
  - key: jenmi
    title: "Jenmi protest or riot against the Tenancy Act"
    base: 0.2
    section: society
    importance: medium
    note: "A-HZ5: the 1946 riots drew at 20%"
    mults:
      - {name: "Tenancy Act stage", rule: 0.7}          # stage "in force" from 1949
  - key: communal_minor
    title: "Hindu-Muslim clash, no deaths"
    base: 0.6
    section: society
    importance: medium
    note: "A-CM1"
    mults:
      - {name: "Ayodhya (Dec)", rule: {window: ["1949-12", "1949-12"], then: 1.5, else: 1.0}}
      - {name: "League line", rule: {var: league_mult}}
      - {name: "RSS banned", rule: 0.85, only_if: rss_ban}
  - key: communal_deadly
    title: "Hindu-Muslim riot with deaths"
    base: 0.06
    section: society
    importance: high
    note: "A-CM1"
    mults:
      - {name: "Ayodhya (Dec)", rule: {window: ["1949-12", "1949-12"], then: 1.5, else: 1.0}}
      - {name: "League line", rule: {var: league_mult}}
      - {name: "RSS banned", rule: 0.85, only_if: rss_ban}
  - key: tamil
    title: "Tamil-taluk agitation (merger with Madras)"
    base: 0.4
    section: politics
    importance: medium
    note: "A-HZ6"
    mults:
      - {name: "minority-taluk languages (canon)", rule: 0.5}
      - {name: "JVP report (Apr)", rule: {since: "1949-04", then: 0.7, else: 1.0}}
      - {name: "DMK founded (Sep)", rule: {since: "1949-10", then: 1.3, else: 1.0}}
  - key: kannada
    title: "Kannada-Tulu agitation in Canara"
    base: 0.15
    section: politics
    importance: low
    note: "A-HZ7"
    mults:
      - {name: "minority-taluk languages (canon)", rule: 0.5}
      - {name: "JVP report (Apr)", rule: {since: "1949-04", then: 0.7, else: 1.0}}
  - key: epidemic
    title: "Epidemic outbreak (cholera or smallpox, over 100 deaths)"
    base: 0.5
    section: society
    importance: high
    note: "A-HZ8"
    mults:
      - {name: "food stress", rule: {linear: food_short, a: 1, b: 2}}
      - {name: "monsoon", rule: {months: [6, 7, 8], then: 1.5, else: 1.0}}
      - {name: "public health (PHI cap)", rule: 0.6}
  - key: landslide
    title: "Flood or landslide damage"
    base: 0.4
    section: infrastructure
    importance: medium
    note: "A-HZ9"
    mults:
      - {name: "flood month", rule: {flag: flood, then: 6.0, else: {months: [6, 7, 8, 9, 10], then: 0.5, else: 0.0}}}
  - key: cyclone
    title: "Cyclone on the coast"
    base: 0.05
    section: infrastructure
    importance: medium
    note: "A-HZ10"
    mults:
      - {name: "season", rule: {months: [10, 11, 12, 5], then: 3.0, else: 0.0}}
  - key: bank
    title: "Bank run or failure"
    base: 0.1
    section: economy
    importance: medium
    note: "A-HZ11: 1921, 1927, 1933 in thirty years"
    mults:
      - {name: "Reserve Bank as lender of last resort", rule: {flag: rbk, then: 0.5, else: 1.0}}
      - {name: "price squeeze", rule: {squeeze: infl_yoy, k: 4, x0: 0.08}}
  - key: crown
    title: "Serious illness of the sovereign"
    base: 0.02
    section: crown
    importance: high
    note: "A-HZ12"
    proposal: true            # the sovereign is a real person: a fired draw becomes a canon question, never an event
    mults: []
```

### 2. `sim/kerala_sim/world/kits/hazard_outcomes.py`
Copy `_pick`, `_logn` and `outcome` from `sim/periods/y1947_1948_canon.py` (lines about 146-205) **character for
character** (same rng calls in the same order; keep the docstring). Add at the top a module docstring:
`"""K1 outcome sub-models (A-HZo, A-CMo), copied verbatim from sim/periods/y1947_1948_canon.py (which stays as it is,
so the canon scripts still reproduce). Any change here must keep test_hazard's replay tests passing."""`
Then add this function exactly (Claude wrote it; it turns an outcome into event text):
```python
MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]


def event_text(key: str, o: dict) -> str:
    """One sentence for a fired hazard's outcome (native years only; the canon months have their own prose)."""
    if key == "strike":
        tail = f" of {o['wage_rise_pct']}%" if o["result"] == "settled with a wage rise" else ""
        return f"A major strike in {o['sector']}: about {o['workers']:,} workers out for {o['days']} days; {o['result']}{tail}."
    if key == "general_strike":
        return "A general strike is called across the kingdom."
    if key == "firing":
        return f"Police open fire on a crowd at {o['place']}; {o['dead']} killed."
    if key == "land_clash":
        dead = f", {o['dead']} killed" if o["dead"] else ""
        return f"A land-campaign clash at {o['place']} (Karshaka Sangham, jenmis and police): {o['injured']} injured{dead}."
    if key == "jenmi":
        dead = f"; {o['dead']} killed" if o["dead"] else ""
        return f"Jenmis stage {o['kind']} in {o['place']}{dead}."
    if key == "communal_minor":
        return f"A Hindu-Muslim clash at {o['place']} after {o['cause']}: {o['injured']} injured, {o['arrests']} arrested."
    if key == "communal_deadly":
        return (f"A Hindu-Muslim riot at {o['place']} after {o['cause']}: {o['dead']} killed, {o['injured']} injured, "
                f"{o['arrests']} arrested; curfew for {o['curfew_days']} days.")
    if key == "tamil":
        return f"Tamil-taluk agitation for merger with Madras: {o['kind']} at {o['place']}."
    if key == "kannada":
        return f"Kannada-Tulu agitation in Canara: a protest at {o['place']}."
    if key == "epidemic":
        return f"An outbreak of {o['disease']} in {o['division']}: about {o['deaths']:,} deaths."
    if key == "landslide":
        return f"Floods and landslides in {o['place']}: {o['dead']} dead."
    if key == "cyclone":
        return f"A cyclone strikes the coast: {o['dead']} dead."
    if key == "bank":
        return f"A bank crisis: {o['kind']}."
    return f"Hazard {key} fired."
```

### 3. `sim/kerala_sim/world/kits/hazard.py`
```python
"""K1 hazard kit v1 (sim/BUILD-PLAN.md P1-1): catalogue and multiplier rules from sim/params/hazards.yaml, the monthly
draw (kits.Hazard, so the probabilities are the canon's), outcomes (hazard_outcomes). Assumptions A-HZ*, A-CM1, A-L13."""

@dataclass(frozen=True)
class HazardSpec:
    key: str
    title: str
    base: float
    section: str
    importance: str
    note: str
    mults: tuple            # tuple of dicts {name, rule, only_if?} exactly as in the YAML
    proposal: bool = False

    def hazard(self) -> kits.Hazard:
        """kits.Hazard(key, title, base, section, note)."""

@dataclass
class Catalogue:
    valid_from: str          # "YYYY-MM"
    facts: dict              # name -> {"default": v, "changes": [{"from": "YYYY-MM", "value": v}, ...]}
    hazards: dict            # key -> HazardSpec, in YAML order (a plain dict keeps insertion order)

def load_catalogue(path: Path | None = None) -> Catalogue:
    """Default path paths.SIM / "params" / "hazards.yaml". Open with encoding="utf-8"."""

def facts_at(facts: dict, label: str) -> dict:
    """{name: value} for the month `label`: the value of the latest change with change["from"] <= label (string
    comparison of "YYYY-MM" is correct), else the default. A fact without "changes" is its default."""

def eval_rule(rule, ctx: dict, y: int, m: int) -> float:
    """Evaluate one rule (forms listed in the YAML header). `then`/`else` may be numbers or nested rules (recurse).
    flag: bool(ctx.get(fact, False)). months: m in list. since: f"{y}-{m:02d}" >= date. window: lo <= label <= hi.
    squeeze: 1 + k * max(0.0, ctx[var] - x0). linear: a + b * float(ctx[var]). var: float(ctx[name]).
    A number returns float(number). Anything else raises ValueError naming the rule."""

def multipliers(spec: HazardSpec, ctx: dict, y: int, m: int, valid_from: str = "1949-01") -> dict[str, float]:
    """{name: value} in the spec's order; skip a mult whose only_if fact is false in ctx. Raise ValueError if
    f"{y}-{m:02d}" < valid_from (the 1947-48 rules are not ported)."""

def draw_month(cat: Catalogue, ctx: dict, y: int, m: int, rng_hz, rng_out, when: str,
               mults_fn=None) -> dict:
    """One month of K1 draws, exactly as the canon loop (see "Facts" above):
    for each spec in cat.hazards order: mm = mults_fn(key) if mults_fn else multipliers(spec, ctx, y, m, cat.valid_from);
    d = spec.hazard().draw(rng_hz, mm, when); draws.append({"kind": "hazard", **d}); fired[key] = d["fired"];
    if key == "strike": ctx["strike_now"] = d["fired"].
    Then for each key with fired True, in catalogue order: outcomes[key] = hazard_outcomes.outcome(key, rng_out, y, m).
    Return {"draws": draws, "fired": {k: True for fired}, "outcomes": outcomes}. `ctx` is changed in place
    (strike_now). mults_fn is for tests that replay logged multipliers."""
```
Imports: `from ...monthly import kits`, `from ... import paths`, `from . import hazard_outcomes`, `yaml`, `dataclasses`,
`pathlib.Path`.

### 4. `sim/kerala_sim/world/engines/hazards.py`
```python
"""K1 hazards in the World (P1-1). Import mode (1947-49): exposes the canon month's fired hazards and outcomes as state
and emits nothing (the canon engine re-emits the canon draws and events). Native: draws the catalogue each month with
rules from sim/params/hazards.yaml and emits events (marker "S"); a fired `proposal: true` hazard (the crown) becomes
a proposal instead. Assumptions A-HZ*, A-CM1, A-L13; A-HZ13: in native months one World rng stream serves both the
draws and the outcomes (draws first)."""

class Hazards(BaseEngine):
    key = "hazards"
    cadence = frozenset({"M"})
    reads = ("money.month", "agriculture.food", "climate.month")
    writes = ("hazards.fired", "hazards.outcomes")

    def __init__(self):  # self.cat = None; self.cpi_hist: list[float] = []; self.ctx: dict = {}
    def init(self, world, tick): # self.cat = load_catalogue()
    def load_canon(self, world, tick, canon) -> Result:
        # rec = canon.month(tick.label).record; append rec["money"]["cpi_kerala"] to self.cpi_hist;
        # world.put("hazards.fired", dict(rec.get("fired") or {}), self.key); same for "hazards.outcomes" from
        # rec.get("outcomes") or {}; return Result()   (no events, no draws, no indicators)
    def handover(self, world, tick, canon):
        # if self.cat is None: self.cat = load_catalogue()
        # if not self.cpi_hist: fill it from canon months like money.py's handover does (labels(canon.first_label(),
        # prev) where canon.covers(lbl)); use prev_label from .agriculture
    def step(self, world, tick, due, rng) -> Result:
        # cpi = world.get("money.month", self.key)["cpi_kerala"]; self.cpi_hist.append(cpi)
        # infl_yoy = cpi / self.cpi_hist[-13] - 1 if len(self.cpi_hist) >= 13 else 0.0
        # ctx = {**facts_at(self.cat.facts, tick.label), "infl_yoy": infl_yoy,
        #        "food_short": world.get("agriculture.food", self.key)["shortfall"],
        #        "flood": bool(world.get("climate.month", self.key)["flood"]), "strike_now": False}
        # when = f"{MN[tick.month]} {tick.year}"
        # out = draw_month(self.cat, ctx, tick.year, tick.month, rng, rng, when)
        # world.put("hazards.fired", out["fired"], self.key); world.put("hazards.outcomes", out["outcomes"], self.key)
        # for each key, o in out["outcomes"].items():
        #   spec = self.cat.hazards[key]
        #   if spec.proposal: proposals.append({"engine": "hazards", "kind": f"hazard_{key}", "p": <that draw's p>,
        #       "text": f"Hazard fired: {spec.title}. A real person is involved; the outcome is the user's to decide.",
        #       "id": f"hazard-{key}-{tick.label}"})
        #   else: events.append({"date": f"{o['day']} {MN[tick.month]}", "y": tick.year, "m": tick.month,
        #       "day": o["day"], "section": spec.section, "marker": "S", "text": event_text(key, o),
        #       "importance": spec.importance, "run_id": world.run_id, "engine": "hazards", "hazard": key, "outcome": o})
        # indicators = {"hazards_fired": len(out["fired"])}
        # return Result(events=events, draws=out["draws"], indicators=indicators, proposals=proposals,
        #               assumptions=["A-HZ13", "A-L13"])
    def save(self, folder): # write {"cpi_hist": self.cpi_hist} to folder/"hazards.json" (utf-8)
    def load(self, folder): # read it back if present; self.cat = load_catalogue()
```
Check how `world.run_id` is named on the World object (look in `world/state.py`); use the attribute that exists.

### 5. `sim/tests/test_hazard.py`
Helpers in the test file: `_runs()` loads both canon `months.json` files (utf-8) into one dict label -> record;
`_haz(rec)` = the record's draws with kind "hazard"; `_ctx_1949(recs, label)` builds the 1949 context:
`{**facts_at(cat.facts, label), "infl_yoy": cpi(label)/cpi(label 12 months earlier) - 1, "food_short":
rec["food"]["shortfall"], "flood": rec["climate"]["flood"], "strike_now": False}`.
```python
def test_catalogue_loads():          # 14 keys in this order: strike, general_strike, firing, land_clash, jenmi,
                                     # communal_minor, communal_deadly, tamil, kannada, epidemic, landslide, cyclone,
                                     # bank, crown; bases 1.2,0.05,0.15,0.3,0.2,0.6,0.06,0.4,0.15,0.5,0.4,0.05,0.1,0.02
def test_bases_match_canon_draws():  # every logged hazard draw (both runs) has "base" == the catalogue base for its key
def test_monthly_p_is_kits():        # for 3 mults dicts, spec.hazard().monthly_p(mm) == kits.Hazard(...).monthly_p(mm)
def test_eval_rule_forms():          # one assert per rule form (number, flag, months, since, window, squeeze, linear, var,
                                     # nested else) and ValueError for {"bogus": 1}
def test_facts_at():                 # rss_ban True in 1949-01, False in 1949-02; cpk_parl False 1949-03, True 1949-04
                                     # and 1950-06; league_mult 0.8
def test_regime_guard():             # multipliers(..., 1948, 12, ...) raises ValueError
def test_1949_mults_parity():        # for each 1949 month and each hazard: {k: round(v, 3)} of multipliers(...) equals
                                     # the logged "mults". strike_now for "firing" = that month's logged strike "fired".
def test_1949_p_parity():            # p from multipliers(...) vs logged p: abs difference <= 1e-12 for all 168 draws
def test_1949_full_replay():         # draw_month for 1949-01..12 with rng_hz=default_rng(19491), rng_out=default_rng(19496),
                                     # ctx from _ctx_1949 (one ctx dict per month): every draw dict equals the logged
                                     # one exactly (==) on every field except "p", which must agree within 1e-12 (the
                                     # YAML's 2.88 is 1.8 * 1.6 written out, so the last bit can differ); outcomes
                                     # equal rec.get("outcomes", {}) exactly
def test_1947_1948_uniform_replay(): # months 1947-08..1948-12 with rng_hz=default_rng(19481), rng_out=default_rng(19486)
                                     # and mults_fn returning the logged mults of that key and month: the "draw" values
                                     # equal the logged ones exactly (==); fired equals the logged fired for every draw
                                     # (report any that differ because of the rounding of mults; if any differ, write
                                     # BLOCKED with the list instead of loosening the test); outcomes equal exactly
def test_engine_import_emits_nothing():   # a World with only canon+climate+population+agriculture+money+hazards
                                     # (runner.make_world(seed=1949, only=[...])), run 1949-01..1949-03 with
                                     # CanonSource(): history events/draws/indicators of those months equal the canon
                                     # records' (same check as test_world_big.test_import_unchanged)
def test_engine_native_1950():       # same engines, run 1947-08..1950-12: every 1950 month has 14 hazard draws from
                                     # the hazards engine (history[lbl]["by_engine"]["hazards"] or the merged draws:
                                     # look at runner.step_month to see where draws land); at least one event with
                                     # "engine" == "hazards" in 1950 for seed 1950 (if none fire for that seed, try
                                     # seeds 1950..1955 and assert at least one seed gives an event; report which)
def test_engine_deterministic():     # two runs of the 1950 span above with the same seed give identical 1950 draws
def test_engine_save_load(tmp_path): # save then load restores cpi_hist
```
`only=` takes engine keys; check `registry.load_engines` for the exact behaviour. If a module-scoped fixture helps
(the 1947-08..1950-12 run takes time), use one. Some tests mutate `eco.WPI_ANCHORS`; copy the `restore_wpi_anchors`
autouse fixture from `tests/test_world_big.py`.

### 6. Registry and modes
- `sim/params/engines.yaml`: add this line **directly after the `festivals` line** (nothing else changes):
  `- {key: hazards,     module: kerala_sim.world.engines.hazards,     class: Hazards,          enabled: true}`
- `sim/params/world_modes.yaml`: in the first rule (`years: "1947-1949" ... mode: import`) add `hazards` at the end of
  the engines list. Nothing else changes.

## Done when
- All new tests pass, and the full suite passes (157 + 15 = 172; report the number you see).
- `test_world_big.py` still passes unchanged (the import months must stay identical).
- From `sim`: `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag hz-smoke --no-log`
  completes. In your report paste the 1950 hazard events (date, hazard, text) and the count of fired hazards per
  month. **This run is not canon**; do not write anything about it into `timeline/`, `wiki/` or `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0011 diff --stat main` lists only files in Scope (plus the report and this
  task file's status line).

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0011\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_hazard.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run above
- `git -C C:\Users\anant\kerala-agy\wt\T-0011 status --short`

## Context to read first (only these)
- `sim/periods/y1947_1948_canon.py` lines 46-124 and 146-207, 380-400 (read-only)
- `sim/periods/y1949_canon.py` lines 185-240, 300-320, 385-417 (read-only)
- `sim/kerala_sim/monthly/kits.py` (the `Hazard` class)
- `sim/kerala_sim/world/README.md`, `contract.py`, `runner.py`, `state.py`, `engines/money.py` (handover pattern),
  `engines/politics.py` (proposals pattern)
- `sim/tests/test_world_big.py` (fixtures and import check)

## Review
Merged 2026-10-22 by Claude. To spec; 14 tests (the spec's "15" was Claude's miscount); 171 pass. Claude reran the suite in
the worktree, checked the copied outcome model byte for byte against the canon script, and before dispatch checked the
YAML rules against all 168 logged 1949 draws. Every logged 1947-49 hazard uniform, fired flag and outcome replays exactly.
Smoke run (seed 1950, not canon): no hazard fired in 1950. At 1949 rates the expected count is about 2.5 a year, so a
quiet year has a chance of about 8%; seeds 1951-55 gave 1-3 events each. Open for later: hazard events do not yet feed the
politics engine (the canon did not either: shocks came from approved events); the facts in hazards.yaml move to the
policy ledger once both exist.
