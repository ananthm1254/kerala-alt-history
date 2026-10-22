from __future__ import annotations

import json
from pathlib import Path
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick, labels
from ..errors import ModeError
from ...politics.world import PoliticalWorld
from .. import news
from .agriculture import prev_label


def _load_adapters() -> dict:
    p = paths.SIM / "params" / "world_adapters.yaml"
    if p.is_file():
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {}


class Politics(BaseEngine):
    """Monthly politics engine adapter wrapping kerala_sim.politics.world.PoliticalWorld."""

    NEWS_PATH = None
    key = "politics"
    cadence = frozenset({"M"})
    calendar_keys = ("politics", "opinion", "government", "elections")
    reads = ("econ.politics_inputs", "agriculture.food", "money.month", "~hazards.outcomes")
    writes = ("politics.approval", "politics.intention", "politics.unrest", "politics.proposals_seen")

    def __init__(self) -> None:
        self.pw: PoliticalWorld | None = None
        self.cpi_hist: list[float] = []
        self._election_due_years: set[int] = set()
        self.news_active: list[dict] = []
        self._news_cfg = None
        self._last_was_import = False

    def load_canon(self, world, tick: Tick, canon) -> Result:
        rec = canon.month(tick.label).record
        self.cpi_hist.append(rec["money"]["cpi_kerala"])
        ind = rec["indicators"]
        world.put("politics.approval", ind["govt_approval_pct"], self.key)
        world.put(
            "politics.intention",
            {
                "kerala_state_congress": ind["intention_ksc"],
                "communist_party": ind["intention_cpk"],
            },
            self.key,
        )
        world.put("politics.unrest", ind["unrest"], self.key)
        self._last_was_import = True
        return Result()

    def _active_news_tick(self) -> list[dict]:
        """Events to pass this month: the event of every active item; then decrement `left` and drop items at 0."""
        events = [item["event"] for item in self.news_active]
        for item in self.news_active:
            item["left"] -= 1
        self.news_active = [item for item in self.news_active if item["left"] > 0]
        return events

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        if canon.last_label(prev) != prev:
            raise ModeError("politics handover only at the end of an approved span")

        pol_dir = canon.run_for(prev).politics_dir()
        self.pw = PoliticalWorld.load(pol_dir)
        world.put("politics.proposals_seen", len(self.pw.proposals), self.key)

        if not self.cpi_hist:
            for lbl in labels(canon.first_label(), prev):
                if canon.covers(lbl):
                    self.cpi_hist.append(canon.month(lbl).record["money"]["cpi_kerala"])

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        growth = world.get("econ.politics_inputs", self.key)["growth"]
        cpi = world.get("money.month", self.key)["cpi_kerala"]
        self.cpi_hist.append(cpi)
        infl_yoy = cpi / self.cpi_hist[-13] - 1 if len(self.cpi_hist) >= 13 else 0.0
        inflation = max(0.0, infl_yoy)

        food = world.get("agriculture.food", self.key)
        cfg = _load_adapters().get("politics", {})
        food_prem_weight = cfg.get("food_premium_weight", 0.5)
        food_in = float(food["shortfall"] + food_prem_weight * food["open_market_premium"])
        union = cfg.get("union", 0.37)
        lang_status = cfg.get("lang_status", 0.7)

        y = tick.year
        m = tick.month
        self.pw.year = y + (m - 1) / 12

        if self._news_cfg is None:
            self._news_cfg = news.load(self.NEWS_PATH)
        if not self._last_was_import:
            try:
                lagged = world.get("~hazards.outcomes", self.key) or {}
            except KeyError:
                lagged = {}
            self.news_active += news.from_hazards(lagged, self._news_cfg, prev_label(tick.label))
        self._last_was_import = False
        self.news_active += news.dated_for(tick.label, self._news_cfg)
        events = self._active_news_tick()

        inp = {
            "growth": growth,
            "inflation": float(inflation),
            "union": union,
            "lang_status": lang_status,
            "food": food_in,
            "events": events,
            "policy_effects": list(self.pw.policies_in_force),
        }
        self.pw.step(1 / 12, inp, rng, auto=True, legitimacy=self.pw.legitimacy())

        props_seen = world.get("politics.proposals_seen", self.key)
        new_props = self.pw.proposals[props_seen:]
        res_proposals = []
        res_draws = []
        for p in new_props:
            res_proposals.append({"engine": "politics", **p})
            res_draws.append({
                "kind": "politics",
                "p": p["p"],
                "outcome": p["kind"],
                "text": p["text"],
                "id": p["id"],
                "proposal": True,
            })
        world.put("politics.proposals_seen", len(self.pw.proposals), self.key)

        is_election_due = self.pw.due(y) or any(
            getattr(d, "engine", d.get("engine") if isinstance(d, dict) else "") == "elections"
            for d in due
        )
        if is_election_due and y not in self._election_due_years:
            self._election_due_years.add(y)
            res_proposals.append({
                "engine": "politics",
                "kind": "general_election_due",
                "text": "General election due (run by the elections task; stops for the user)",
                "p": 1.0,
                "id": f"election-due-{y}",
            })

        approval_val = self.pw.approval()
        approval_pct = round(100 * approval_val, 1)
        intention = self.pw.intention()
        unrest = round(self.pw.unrest(), 4)

        world.put("politics.approval", approval_pct, self.key)
        world.put("politics.intention", intention, self.key)
        world.put("politics.unrest", unrest, self.key)

        indicators = {
            "govt_approval_pct": approval_pct,
            "intention_ksc": round(intention.get("kerala_state_congress", 0.0), 3),
            "intention_cpk": round(intention.get("communist_party", 0.0), 3),
            "unrest": unrest,
            "news_active": len(events),
        }

        return Result(
            draws=res_draws,
            indicators=indicators,
            proposals=res_proposals,
            assumptions=["A-PO-N1", "A-PO-N2", "A-PO-N3"],
        )

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if self.pw is not None:
            self.pw.save(folder)
        (folder / "cpi_hist.json").write_text(json.dumps(self.cpi_hist), encoding="utf-8")
        (folder / "election_due_years.json").write_text(
            json.dumps(list(self._election_due_years)), encoding="utf-8"
        )
        (folder / "news_active.json").write_text(
            json.dumps(self.news_active, indent=2), encoding="utf-8"
        )

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        if (folder / "state.json").is_file():
            self.pw = PoliticalWorld.load(folder)
        p_cpi = folder / "cpi_hist.json"
        if p_cpi.is_file():
            self.cpi_hist = json.loads(p_cpi.read_text(encoding="utf-8"))
        p_el = folder / "election_due_years.json"
        if p_el.is_file():
            self._election_due_years = set(json.loads(p_el.read_text(encoding="utf-8")))
        p_news = folder / "news_active.json"
        if p_news.is_file():
            self.news_active = json.loads(p_news.read_text(encoding="utf-8"))
