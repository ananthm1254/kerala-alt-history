"""The Reserve Bank of Kerala's policy rule (T-0105 step 6, A-RB-2; user decisions 2026-11-10 and 2026-11-11, params/reserve_policy.yaml).

A monthly review in the decide phase reads last month's RBK sheet (cover of the imports from outside India over a twelve-month window) and the price
gap against India (Kerala's CPI over India's WPI since the last setting) and decides, as a central bank would:
  - cover under 4 months: TIGHTEN, once a quarter while it lasts: the bank rate +1 point (the money engine adds it), and a licence cut on consumer imports;
  - cover under 4 months for two quarters after tightening began, or Kerala's prices 10% above India's since the last setting: DEVALUE against the
    Indian rupee by 10% (20% when cover is under 3 months). The peg (`peg_rate`, 1.0 = par) scales the rupee price of imports and exports from the
    month after the change;
  - cover back over 6 months: the tightening is withdrawn a quarter at a time;
  - cover over 15 months: no revaluation; the licences are eased and the share of the reserve gain sterilised (Stabilisation Fund, RBK securities) is reported.
Every decision is published as `rbk_policy.policy` and as an event. A devaluation of 20% or more writes a proposal of kind `run_review_flag`.
The rule is a function of its inputs (`decide`), so each branch can be tested on a synthetic sheet."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from ... import paths
from .. import entities
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache


def load_pol() -> dict:
    return yamlcache.load((paths.SIM / "params" / "reserve_policy.yaml"))


class RBKPolicy(BaseEngine):
    key = "rbk_policy"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ("~rbk.sheet", "~money.month", "drivers.month")
    writes = ("rbk_policy.policy",)
    posts = ()

    def __init__(self) -> None:
        self.s = self.new_state()

    @staticmethod
    def new_state() -> dict:
        return {"peg_rate": 1.0, "peg_effective": 1.0, "bank_rate_add": 0.0, "licence_cut": 0.0, "last_set": None, "ratio_at_set": None,
                "tight_quarters": 0, "tight_months": 0, "last_tighten": None, "devalued_total": 0.0, "decisions": []}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    @staticmethod
    def decide(s: dict, label: str, cover: float | None, ratio: float | None, pol: dict) -> list[dict]:
        """One month's review on state `s` (changed in place). `cover`: months of non-India imports the reserves cover; `ratio`: Kerala's CPI over India's
        WPI now. Returns the decisions of the month (usually none)."""
        r = pol["rule"]
        out: list[dict] = []
        month = int(label[5:7])
        s["peg_effective"] = s["peg_rate"]                           # a change takes effect the month after it is made
        if s["ratio_at_set"] is None and ratio is not None:
            s["ratio_at_set"] = ratio
        if cover is None:
            return out
        quarter_end = month in (3, 6, 9, 12)
        under = cover < float(r["tighten_below_months"])
        gap = (ratio / s["ratio_at_set"] - 1.0) if (ratio is not None and s["ratio_at_set"]) else 0.0
        devalue = None
        if under and quarter_end and s["last_tighten"] != label:
            s["tight_quarters"] += 1
            s["last_tighten"] = label
            s["bank_rate_add"] = min(float(r["bank_rate_max_add"]), s["bank_rate_add"] + float(r["bank_rate_step"]))
            s["licence_cut"] = min(float(r["licence_cut_max"]), s["licence_cut"] + float(r["licence_cut_step"]))
            out.append({"kind": "tighten", "label": label, "cover": round(cover, 3), "bank_rate_add": s["bank_rate_add"], "licence_cut": s["licence_cut"],
                        "text": f"The Reserve Bank of Kerala tightens: cover is {cover:.1f} months of imports from outside India; bank rate +{s['bank_rate_add']:.0f} point(s), "
                                f"consumer import licences cut {s['licence_cut']:.0%}."})
        if under and quarter_end and s["tight_quarters"] >= int(r["devalue_after_quarters"]) + 1:             # tightened, then two further quarters under
            devalue = float(r["devalue_step_deep"]) if cover < float(r["deep_below_months"]) else float(r["devalue_step"])
        elif gap >= float(r["cpi_gap_devalue"]):
            devalue = float(r["devalue_step"])
        if devalue:
            s["peg_rate"] *= 1.0 + devalue
            s["devalued_total"] = s["peg_rate"] - 1.0
            s["last_set"], s["ratio_at_set"], s["tight_quarters"] = label, ratio, 0
            out.append({"kind": "devalue", "label": label, "size": devalue, "peg_rate": round(s["peg_rate"], 4), "cover": round(cover, 3), "price_gap": round(gap, 4),
                        "flag": devalue >= float(r["flag_devaluation"]) - 1e-12,
                        "text": f"The Reserve Bank of Kerala devalues the rupee-peg by {devalue:.0%} against the Indian rupee (cover {cover:.1f} months, prices {gap:+.0%} against India's "
                                f"since the last setting); the peg is now {s['peg_rate']:.3f}, effective next month."})
        if cover >= float(r["relax_above_months"]) and quarter_end and (s["bank_rate_add"] > 0 or s["licence_cut"] > 0):
            s["bank_rate_add"] = max(0.0, s["bank_rate_add"] - float(r["bank_rate_step"]))
            s["licence_cut"] = max(0.0, s["licence_cut"] - float(r["licence_cut_step"]))
            s["tight_quarters"] = 0
            out.append({"kind": "relax", "label": label, "cover": round(cover, 3), "bank_rate_add": s["bank_rate_add"], "licence_cut": s["licence_cut"],
                        "text": f"The Reserve Bank of Kerala withdraws part of its tightening: cover is {cover:.1f} months."})
        if cover > float(r["ease_above_months"]) and (s["licence_cut"] > 0 or s["bank_rate_add"] > 0):
            s["licence_cut"], s["bank_rate_add"] = 0.0, 0.0
            out.append({"kind": "ease", "label": label, "cover": round(cover, 3), "text": f"Cover is {cover:.1f} months: import licences are eased in full."})
        return out

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        pol = load_pol()
        if tick.year < int(pol["from"]):
            return Result()
        try:
            sheet = world.get("~rbk.sheet", self.key)
        except KeyError:
            sheet = None
        cover = (sheet or {}).get("cover_nonindia_months")
        ratio = None
        try:
            cpi = float(world.get("~money.month", self.key)["cpi_kerala"])
            wpi = float(world.get("drivers.month", self.key)["wpi_india"])
            ratio = cpi / wpi
        except (KeyError, TypeError):
            pass
        step = entities.mod(world, "rbk_cover_step", 0.0)                # A-NE5 (T-0110, default off): the Governor's stance moves the cover the bank asks for, in months
        if step != 0.0 and cover is not None:
            cover = cover - step
        decisions = self.decide(self.s, tick.label, cover, ratio, pol)
        self.s["decisions"].extend(decisions)
        fund = float((sheet or {}).get("fund_lakh") or 0.0)
        res = float((sheet or {}).get("reserves_lakh") or 0.0)
        world.put("rbk_policy.policy", {"label": tick.label, "peg_rate": self.s["peg_effective"], "peg_set": self.s["peg_rate"], "bank_rate_add": self.s["bank_rate_add"],
                                        "licence_cut": self.s["licence_cut"], "cover_nonindia_months": cover, "price_ratio": ratio, "decisions": decisions,
                                        "sterilised_fund_lakh": fund, "reserves_lakh": res, "sterilised_share": round(fund / res, 4) if res > 0 else None}, self.key)
        from .labour import MN
        events = [{"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": "economy", "marker": "S",
                   "importance": "major" if d["kind"] == "devalue" else "medium", "text": d["text"], "run_id": "", "engine": self.key, "causes": ["rbk_policy"]}
                  for d in decisions]
        proposals = [{"engine": self.key, "kind": "run_review_flag", "p": None, "id": f"rbk-devaluation-{d['label']}",
                      "text": f"The Reserve Bank of Kerala devalued the peg by {d['size']:.0%} in {d['label']}: flagged for the run review (D15 reserve policy, 2026-11-11)."}
                     for d in decisions if d["kind"] == "devalue" and d.get("flag")]
        return Result(events=events, proposals=proposals, assumptions=["A-RB-2"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "policy.json").write_text(json.dumps(self.s), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "policy.json"
        self.s = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else self.new_state()
