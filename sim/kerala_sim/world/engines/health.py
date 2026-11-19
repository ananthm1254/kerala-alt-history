"""Health v1 in the World (T-0054, D11 R1-R8): diseases by division, the malaria stock model, programmes, and the mortality
factor demography multiplies its base rates by. Phase `physical`, before demography.

  1949-51 (shadow, conditioned, D7 section 3): the canon epidemics reach it from the bus as `epidemic_outbreak` (hazards' canon
    outcomes). For each one it solves a beta multiplier so that the focus it runs ends with the canon death count; the multiplier
    is the offset `A-CC-health-<year>`, and an outbreak it cannot reach within the bounds is a clash record (used, never clipped).
    It draws nothing of its own in these years.
  From 1952-01 (native): it draws imports of cholera and smallpox, runs each focus with the SEIR kit, emits bus `epidemic_outbreak`
    when the weekly incidence crosses a threshold and `epidemic_end` when it falls back (A-HE-4), runs the malaria stock model on
    rain and spray coverage (A-HE-2), and writes health.mort_mult[division, age] = malaria x other causes x epidemic excess.
The hazards catalogue's `epidemic` hazard stops at 1951-12 (`native_until`); the engine owns epidemics from 1952.

Assumptions A-HE-1 (focus SEIR), A-HE-2 (malaria stock), A-HE-3 (capacity replaces the CDR cut), A-HE-4 (imports and thresholds),
A-HE-5 (the mortality intake in demography); the programmes' 1952 values are canon's (sim/policy/params/health.yaml)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from .. import entities
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak
from ..events import make_event
from ..kits import disease as dk
from kerala_sim import yamlcache

DIVS = ("travancore", "cochin", "malabar", "canara")
DIV_NAMES = {"travancore": "Travancore", "cochin": "Cochin", "malabar": "Malabar", "canara": "Canara"}
DISEASES = ("cholera", "smallpox")
WEEKS_PER_MONTH = 365.25 / 12 / 7


def load_cfg(path: Path | None = None) -> dict:
    p = path or (paths.SIM / "params" / "health.yaml")
    return yamlcache.load(Path(p))


def load_conditioning() -> dict:
    d = yamlcache.load((paths.SIM / "params" / "conditioning.yaml"))
    return d.get("health") or {}


_POLICY: dict | None = None


def policy_defaults() -> dict:
    """{path: default} of sim/policy/params/health.yaml: the programmes' status quo (canon, 1952)."""
    global _POLICY
    if _POLICY is None:
        d = yamlcache.load((paths.SIM / "policy" / "params" / "health.yaml"))
        _POLICY = {k: v["default"] for k, v in d.items()}
    return _POLICY


_FALLBACK_MX: np.ndarray | None = None


def fallback_mx_band(cfg: dict) -> np.ndarray:
    """(B,) base death rate per year of each band when demography has no state: its base mx on the census shape (A-DM2-1, A-DM2-5)."""
    global _FALLBACK_MX
    if _FALLBACK_MX is None:
        from . import demography as dm
        dcfg = dm.load_cfg()
        _, mx = dm.base_rates(dcfg)                      # (A, 2, 5)
        shape = dm.census_shape(dcfg)                    # (A, 2) summing to 1
        # one value per age: the community-mean mx weighted by the age-sex shape
        w = shape[:, :, None] * np.ones(5)[None, None, :]
        age_mx = (mx * w).sum(axis=(1, 2)) / np.maximum(w.sum(axis=(1, 2)), 1e-12)
        age_w = shape.sum(axis=1)
        out = []
        for lo, hi in cfg["band_ages"]:
            hi = min(hi, len(age_mx))
            out.append(float((age_mx[lo:hi] * age_w[lo:hi]).sum() / max(age_w[lo:hi].sum(), 1e-12)))
        _FALLBACK_MX = np.array(out)
    return _FALLBACK_MX


class Health(BaseEngine):
    key = "health"
    cadence = frozenset({"M"})
    phase = "physical"
    reads = ("~climate.month", "~development.health", "~agriculture.food", "~capacity.index", "~households.month", "~research.year")   # the last two: K7 (D41)
    writes = ("health.mort_mult", "health.month")
    handles = ("epidemic_outbreak",)

    def __init__(self, cfg: dict | None = None, cond: dict | None = None) -> None:
        self.cfg = cfg or load_cfg()
        self.cond = cond if cond is not None else load_conditioning()
        self.r: np.ndarray | None = None                 # (4,) malaria prevalence, multiple of the unsprayed endemic level
        self.r0: np.ndarray | None = None                # (4,) its level at the status-quo programmes, normal rain
        self.focus: dict[str, dict] = {}                 # "<disease>/<division index>" -> {"S","E","I","R": [B], "cases","deaths","outbreak","beta_mult","months"}
        self.pending: list[dict] = []                    # canon outbreaks waiting to be conditioned (shadow years)
        self.k7_open: dict = {}                           # K7 (D41): each health_links term's opening value
        self.offsets: dict[str, dict] = {}               # A-CC-health-<year> -> {"outbreaks": [...], "bounds": [...]}
        self.clashes: list[dict] = []
        self._omega: np.ndarray | None = None
        self._mx_fallback: np.ndarray | None = None

    # ---------------------------------------------------------------------------------------------------- config helpers
    @property
    def bands(self) -> int:
        return len(self.cfg["bands"])

    def _wet(self, month: int) -> bool:
        return month in self.cfg["diseases"]["cholera"]["season"]["wet_months"]

    def _programme(self, world, name: str) -> np.ndarray:
        """The programme's level by division from the policy parameter tree (C-1); the tree file's default when the World has no
        such parameter (a toy World)."""
        out = []
        for d in DIVS:
            try:
                out.append(float(world.param(f"health.{name}.{d}")))
            except Exception:
                out.append(float(policy_defaults()[f"health.{name}.{d}"]))
        return np.array(out)

    def _endemic(self) -> np.ndarray:
        return np.array([self.cfg["malaria"]["endemic_share"][d] for d in DIVS])

    # ---------------------------------------------------------------------------------------------------- tables from demography
    def _tables(self, world) -> tuple[np.ndarray, np.ndarray]:
        """(N_band (4, B) persons, mx_band (4, B) base deaths per person-year). From demography's cohort array when it has one,
        else the fallback population of health.yaml on the census shape (shadow years before demography has a state)."""
        dem = world.by_key.get("demography")
        ages = self.cfg["band_ages"]
        core = getattr(dem, "core", None)
        if core is not None and core.N is not None:
            agg = core.aggregate()                                    # (4, A, 2, 5)
            n_age = agg.sum(axis=(2, 3))                              # (4, A)
            mx = core.mx                                              # (A, 2, 5)
            d_age = (agg * mx[None]).sum(axis=(2, 3))                 # (4, A) deaths per year at base rates
            n_b = np.stack([n_age[:, lo:hi].sum(axis=1) for lo, hi in ages], axis=1)
            d_b = np.stack([d_age[:, lo:hi].sum(axis=1) for lo, hi in ages], axis=1)
            return n_b, d_b / np.maximum(n_b, 1.0)
        tot = float(self.cfg["fallback_population"]["total"]) * np.array([self.cfg["fallback_population"]["share"][d] for d in DIVS])
        share = np.array(self.cfg["band_population_share"], float)
        if self._mx_fallback is None:
            self._mx_fallback = fallback_mx_band(self.cfg)
        return tot[:, None] * share[None, :] / share.sum(), np.tile(self._mx_fallback, (4, 1))

    # ---------------------------------------------------------------------------------------------------- init
    def _ensure_init(self, world) -> None:
        if self.r is not None:
            return
        cov = self._programme(world, "spray_coverage")
        self.r0 = 1.0 - self.cfg["malaria"]["eff_spray"] * cov
        self.r = self.r0.copy()
        self._omega = dk.malaria_weights(np.array(self.cfg["malaria"]["band_share"], float), self._endemic(), self.r0)

    def omega(self) -> np.ndarray:
        return self._omega

    # ---------------------------------------------------------------------------------------------------- one focus
    def _beta(self, disease: str, d: int, month: int, ratio: float, san: np.ndarray, beta_mult: float) -> float:
        c = self.cfg["diseases"][disease]
        if disease == "cholera":
            s = c["season"]
            season = s["wet"] if month in s["wet_months"] else s["dry"]
            rain = dk.rain_mult(ratio, c["rain_elasticity"], 0.5, 2.0)
            return dk.beta_for(c["r0"], c["gamma"], season, rain, float(san[d]) - self.cfg["programmes"]["sanitation_status_quo"],
                               c["sanitation_effect"], beta_mult)
        return dk.beta_for(c["r0"], c["gamma"], 1.0, 1.0, 0.0, 0.0, beta_mult)

    def _new_focus(self, disease: str, d: int, vacc: np.ndarray, shares: np.ndarray, beta_mult: float = 1.0,
                   pop: float | None = None) -> dict:
        """A fresh focus of `pop` people (default the median of the size distribution)."""
        c = self.cfg["diseases"][disease]
        pop = float(self.cfg["diseases"]["focus_pop"]["median"] if pop is None else pop)
        eff = c.get("vaccine_efficacy", 0.0) if disease == "smallpox" else 0.0
        S, R = dk.seed_focus(pop, shares, float(vacc[d]) if disease == "smallpox" else 0.0, eff)
        return {"S": S.tolist(), "E": [0.0] * self.bands, "I": [0.0] * self.bands, "R": R.tolist(), "cases": 0.0, "deaths": 0.0,
                "outbreak": False, "beta_mult": float(beta_mult), "months": 0, "pop": pop}

    def _draw_pop(self, rng) -> float:
        """A focus size from the lognormal calibrated to the catalogue's outbreak deaths (A-HE-1): median M, log-sd sigma."""
        fp = self.cfg["diseases"]["focus_pop"]
        return float(fp["median"] * np.exp(fp["sigma"] * float(rng.standard_normal())))

    def _run_focus(self, disease: str, d: int, f: dict, month: int, ratio: float, san: np.ndarray, seed: bool):
        """One month of one focus; returns (cases (B,), deaths (B,))."""
        c = self.cfg["diseases"][disease]
        S, E, I, R = (np.array([f[k]], float) for k in ("S", "E", "I", "R"))
        imports = None
        if seed:
            imports = np.zeros_like(S)
            imports[0, 2] = float(self.cfg["diseases"]["import_seed_cases"])
        beta = np.array([self._beta(disease, d, month, ratio, san, f["beta_mult"])])
        S, E, I, R, cases, deaths = dk.seir_step(S, E, I, R, beta, c["sigma"], c["gamma"], np.array(c["cfr"], float), imports,
                                                 pop0=np.array([f.get("pop", self.cfg["diseases"]["focus_pop"]["median"])], float))
        f["S"], f["E"], f["I"], f["R"] = S[0].tolist(), E[0].tolist(), I[0].tolist(), R[0].tolist()
        f["cases"] += float(cases.sum())
        f["deaths"] += float(deaths.sum())
        f["months"] += 1
        return cases[0], deaths[0]

    def simulate_focus_deaths(self, disease: str, d: int, beta_mult: float, month: int, ratio: float = 1.0,
                              san: np.ndarray | None = None, vacc: np.ndarray | None = None, max_months: int = 24,
                              pop: float | None = None) -> float:
        """Total deaths of an isolated focus seeded in `month` (conditioning and tests)."""
        san = np.full(4, self.cfg["programmes"]["sanitation_status_quo"]) if san is None else san
        vacc = np.zeros(4) if vacc is None else vacc
        shares = np.array(self.cfg["band_population_share"], float)
        f = self._new_focus(disease, d, vacc, shares, beta_mult, pop)
        for k in range(max_months):
            self._run_focus(disease, d, f, (month - 1 + k) % 12 + 1, ratio, san, seed=(k == 0))
            if sum(f["E"]) + sum(f["I"]) < 0.5:
                break
        return f["deaths"]

    # ---------------------------------------------------------------------------------------------------- the step
    def _climate_ratio(self, world) -> float:
        try:
            # last month's rain (C04, lag 1): contamination and mosquito breeding follow the rain by weeks
            return float((world.get("~climate.month", self.key) or {}).get("ratio", 1.0))
        except KeyError:
            return 1.0

    def _import_mult(self, world, month: int) -> float:
        """The hazards catalogue's multipliers on the epidemic rate (hazards.yaml, A-HZ8), applied to the import rate: public health x0.6, the
        approved vaccination and water drive x0.8 (A-M50f, the fact `hazard.fact.h2_drive`), the monsoon x1.5 in June-August and
        food stress 1 + 2 x last month's shortfall."""
        im = self.cfg["diseases"]["import_multipliers"]
        mult = float(im["public_health"])
        try:
            drive = bool(world.param("hazard.fact.h2_drive"))
        except Exception:
            drive = True
        if drive:
            mult *= float(im["h2_drive"])
        if month in im["monsoon_months"]:
            mult *= float(im["monsoon"])
        try:
            short = float((world.get("~agriculture.food", self.key) or {}).get("shortfall", 0.0))
        except (KeyError, ShadowLeak):
            short = 0.0
        return mult * (im["food_stress_a"] + im["food_stress_b"] * short)

    def _dev_cut(self, world) -> float:
        try:
            return float((world.get("~development.health", self.key) or {}).get("cdr_cut_per_1000", 0.0))
        except (KeyError, ShadowLeak):
            return 0.0

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y, m = tick.year, tick.month
        mode = world.mode_of(self.key, y)
        self._ensure_init(world)
        cfg = self.cfg
        mal = cfg["malaria"]
        dis = cfg["diseases"]
        ratio = self._climate_ratio(world)
        cov = self._programme(world, "spray_coverage")
        vacc = self._programme(world, "vaccination_coverage")
        san = self._programme(world, "sanitation_index")
        from . import infra as _if                          # D33 A-IF-17: + the change in I1's water and latrine index while infra.links.health_water is live
        _w = _if.read(world, tick.label, "health_water", "infra.water")
        if _w:
            _o = float(_if.par(world, tick.label)["water"]["safe_open"])
            san = san + np.array([float(_w["sanitation_index"].get(d, _o)) - _o for d in DIVS])
        n_band, mx_band = self._tables(world)
        shares = n_band / np.maximum(n_band.sum(axis=1, keepdims=True), 1.0)

        # malaria: the stock moves towards its level
        rain = np.full(4, dk.rain_mult(ratio, mal["rain_elasticity"], 0.5, 2.0))
        self.r = dk.malaria_step(self.r, dk.malaria_eq(rain, mal["eff_spray"], cov), mal["tau_months"])

        draws, events, bus = [], [], []
        assumptions = ["A-HE-1", "A-HE-2", "A-HE-3"]
        new_outbreaks: list[dict] = []
        cases_m = {k: {d: 0.0 for d in DIVS} for k in DISEASES}
        deaths_m = {k: {d: 0.0 for d in DIVS} for k in DISEASES}
        epi_deaths = np.zeros((4, self.bands))

        # canon outbreaks to condition to (shadow years) and the native imports
        starts: dict[str, bool] = {}
        if mode == "shadow":
            starts.update(self._condition_pending(world, tick, vacc, shares, san, ratio, assumptions))
        else:
            wet = "wet" if self._wet(m) else "dry"
            dw = dis["import_disease_weights"][wet]
            mult = self._import_mult(world, m)
            for disease in DISEASES:
                for d, name in enumerate(DIVS):
                    lam = dis["import_events_per_year"] / 12.0 * mult * dis["import_division_weights"][name] * dw[disease]
                    n = int(rng.poisson(lam))
                    key = f"{disease}/{d}"
                    if n > 0:
                        pop = self._draw_pop(rng)
                        draws.append({"kind": "health_import", "disease": disease, "division": name, "n": n, "lambda": lam,
                                      "focus_pop": pop})
                        if key not in self.focus:
                            self.focus[key] = self._new_focus(disease, d, vacc, shares[d], 1.0, pop)
                            starts[key] = True

        # run every focus
        for key in sorted(self.focus):
            disease, d_s = key.split("/")
            d = int(d_s)
            f = self.focus[key]
            c, dth = self._run_focus(disease, d, f, m, ratio, san, seed=bool(starts.get(key)))
            cases_m[disease][DIVS[d]] += float(c.sum())
            deaths_m[disease][DIVS[d]] += float(dth.sum())
            epi_deaths[d] += dth
            if not f["outbreak"] and f["deaths"] >= dis["outbreak_deaths"]:         # the catalogue's "over 100 deaths"
                f["outbreak"] = True
                size = {"cases": int(round(f["cases"])), "deaths": int(round(f["deaths"]))}
                bus.append(make_event("epidemic_outbreak", self.key, tick, day=1, size=size, disease=disease,
                                      division=DIV_NAMES[DIVS[d]]))
                new_outbreaks.append({"disease": disease, "division": DIV_NAMES[DIVS[d]], "cases": size["cases"], "deaths": size["deaths"]})
                events.append(self._event(tick, f"An outbreak of {disease} in {DIV_NAMES[DIVS[d]]}: {size['deaths']:,} deaths so far, {size['cases']:,} cases."))
            ended = (sum(f["E"]) + sum(f["I"])) < 0.5
            if ended:
                if f["outbreak"]:
                    bus.append(make_event("epidemic_end", self.key, tick, day=1, size={"total_cases": int(round(f["cases"]))},
                                          disease=disease, division=DIV_NAMES[DIVS[d]]))
                    events.append(self._event(tick, f"The {disease} outbreak in {DIV_NAMES[DIVS[d]]} ends: about {int(round(f['cases'])):,} cases and "
                                                    f"{int(round(f['deaths'])):,} deaths."))
                del self.focus[key]

        # the factor on demography's base mortality
        cut = self._dev_cut(world)
        cap = np.array([cfg["other_causes"]["capacity_open_beds_per_1000"][d] for d in DIVS])
        cap_now = cap
        if tick.year >= 1952:                       # T-0058 (F01): beds built by ordinary spending move the open beds per 1,000 from the January 1952 level
            try:
                cap_now = cap * float(world.get("~capacity.index", self.key)["beds"])
            except KeyError:
                pass
        q_mult = entities.mod(world, "output_mult", 1.0)         # A-NE7 (T-0110, default off): named hospitals' quality scales the open beds' effect
        if q_mult != 1.0:
            cap_now = cap_now * q_mult
        other = dk.other_mult(cut, cfg["other_causes"]["cdr_ref_per_1000"], cap_now, cap, cfg["other_causes"]["capacity_elasticity"])
        mal_m = dk.malaria_mult(self._omega, self.r, self.r0)
        epi_m = dk.epidemic_mult(epi_deaths, n_band, mx_band)
        mm_b = dk.mort_mult(mal_m, other, epi_m)
        k7 = {}
        if tick.label >= "1959-01":                          # K7 (D41, A-HL-1..4): 1 everywhere until a health_links switch is live
            from . import health_links as _hl
            _f, k7 = _hl.factor(world, tick.label, self.k7_open, san, cfg["other_causes"]["capacity_elasticity"], mm_b.shape[1])
            mm_b = mm_b * _f
        mm = dk.expand_bands(mm_b, cfg["band_ages"])
        world.put("health.mort_mult", mm, self.key)
        world.put("health.month", {
            "month": tick.label,
            "cases": {k: dict(v) for k, v in cases_m.items()},
            "deaths": {k: dict(v) for k, v in deaths_m.items()},
            "malaria": {"r": {DIVS[i]: float(self.r[i]) for i in range(4)}, "r0": {DIVS[i]: float(self.r0[i]) for i in range(4)}},
            "transmission": {"rain_ratio": ratio, "cholera_beta": {DIVS[i]: self._beta("cholera", i, m, ratio, san, 1.0) for i in range(4)}},
            "new_outbreaks": new_outbreaks,
            "offsets": dict(self.offsets),
            "clashes": list(self.clashes), **({"k7": k7} if k7 else {})}, self.key)
        ind = {
            "health_epidemic_deaths": round(float(sum(sum(v.values()) for v in deaths_m.values())), 1),
            "health_malaria_r_mean": round(float(np.average(self.r / self.r0, weights=self._endemic())), 4),
            "health_mort_mult_mean": round(float(mm.mean()), 5),
        }
        return Result(events=events, draws=draws, indicators=ind, assumptions=assumptions, bus=bus)

    def _event(self, tick: Tick, text: str) -> dict:
        return {"date": f"1 {tick.label}", "y": tick.year, "m": tick.month, "day": 1, "section": "society", "marker": "S",
                "text": text, "importance": "high", "run_id": "", "engine": self.key}

    # ---------------------------------------------------------------------------------------------------- conditioning (shadow)
    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """A canon epidemic_outbreak (hazards' bus item). Only the conditioned shadow years use it (it queues the outbreak to solve);
        the engine's own bus items and any item in a native year are ignored."""
        if event.get("source") == self.key or world.mode_of(self.key, tick.year) != "shadow":
            return Result()
        disease = str(event.get("disease", "")).lower()
        div = str(event.get("division", "")).lower()
        deaths = (event.get("size") or {}).get("deaths")
        if disease not in DISEASES or div not in DIVS or deaths is None:
            self.clashes.append({"year": tick.year, "kind": "unmapped_outbreak", "id": event.get("id"), "disease": disease,
                                 "division": div, "deaths": deaths})
            return Result()
        self.pending.append({"id": event.get("id"), "year": tick.year, "month": tick.month, "disease": disease, "division": div,
                             "deaths": float(deaths)})
        return Result()

    def _condition_pending(self, world, tick: Tick, vacc, shares, san, ratio, assumptions: list) -> dict:
        """Solve a beta multiplier for each queued canon outbreak so its focus ends with the canon deaths (A-CC-health-<year>)."""
        bounds = tuple(self.cond.get("bounds", (0.5, 3.0)))
        starts: dict[str, bool] = {}
        todo, self.pending = self.pending, []
        for ob in todo:
            d = DIVS.index(ob["division"])
            disease = ob["disease"]
            month = ob["month"]
            mult, reached = dk.solve_beta_mult(
                lambda mm: self.simulate_focus_deaths(disease, d, mm, month, ratio, san, vacc), ob["deaths"], bounds)
            size = None
            if not reached:
                # beta at its bound is not enough: solve the focus size too (deaths rise with it), within the size bounds
                sb = tuple(self.cond.get("size_bounds", (0.25, 40.0)))
                med = float(self.cfg["diseases"]["focus_pop"]["median"])
                k, reached = dk.solve_beta_mult(
                    lambda kk: self.simulate_focus_deaths(disease, d, mult, month, ratio, san, vacc, pop=med * kk), ob["deaths"], sb)
                size = med * k
            tag = f"A-CC-health-{ob['year']}"
            rec = self.offsets.setdefault(tag, {"bounds": list(bounds), "outbreaks": []})
            rec["outbreaks"].append({"id": ob["id"], "disease": disease, "division": ob["division"], "canon_deaths": ob["deaths"],
                                     "beta_mult": mult, "focus_pop": size, "reached": bool(reached)})
            if tag not in assumptions:
                assumptions.append(tag)
            if not reached:
                self.clashes.append({"year": ob["year"], "kind": "epidemic_beta_size", "id": ob["id"], "disease": disease,
                                     "division": ob["division"], "canon_deaths": ob["deaths"], "beta_mult": mult, "focus_pop": size,
                                     "bounds": list(bounds)})
            key = f"{disease}/{d}"
            if key not in self.focus:
                self.focus[key] = self._new_focus(disease, d, vacc, shares[d], mult, size)
                starts[key] = True
        return starts

    # ---------------------------------------------------------------------------------------------------- canon and persistence
    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        doc = {"r": None if self.r is None else self.r.tolist(), "r0": None if self.r0 is None else self.r0.tolist(),
               "focus": self.focus, "pending": self.pending, "offsets": self.offsets, "clashes": self.clashes,
               **({"k7_open": self.k7_open} if getattr(self, "k7_open", None) else {})}
        (folder / "health.json").write_text(json.dumps(doc), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "health.json"
        if not p.is_file():
            return
        doc = json.loads(p.read_text(encoding="utf-8"))
        self.r = None if doc.get("r") is None else np.array(doc["r"], float)
        self.r0 = None if doc.get("r0") is None else np.array(doc["r0"], float)
        self.focus = doc.get("focus", {})
        self.pending = doc.get("pending", [])
        self.offsets = doc.get("offsets", {})
        self.clashes = doc.get("clashes", [])
        self.k7_open = doc.get("k7_open", {})
        if self.r0 is not None:
            self._omega = dk.malaria_weights(np.array(self.cfg["malaria"]["band_share"], float), self._endemic(), self.r0)
