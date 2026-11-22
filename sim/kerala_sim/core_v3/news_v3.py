"""news_v3 (V3-78): political news into v3 politics, as the legacy World politics engine carries it (world/engines/politics.py,
`_campaign_news`, `_active_news_tick`, the dated and hazard news, the outside pushes), driven from the v3 state.

Each month, before the sentiment step (lever politics.news.on; off = the old path, bit-identical):
  1. carried news: the items the approved World still had running at the cut (once, at the first month);
  2. event news, one month late (politics_news.yaml lag_months): last month's strikes and lockouts from labour_core become the catalogue's
     `strike` item (shocks runs only: the plain run's disputes are expected values and already act through wages and output);
  3. dated news: politics_news.yaml `dated` and params/news_YYYY.yaml (the approved news for that year);
  4. campaign news, inside the campaign window of a steer-named election (politics.campaign draws: scandal, gaffe, communal incident, strike,
     community bodies' endorsements, defection). Shocks runs draw on the core's own stream `news`. The plain run takes the expectation:
     the mean of `politics.news.ev_samples` draws from a fixed stream, each event scaled by 1/K, so no single draw reaches the plain path.
     Every campaign event also lands at once as the campaign transient (campaign.kick), as in legacy;
  5. the outside pushes (lever politics.news.outside): the regional movements' constant grievance on Tamil speakers (regional.events) and
     the High Range practice gap (highrange.gap_events). Legacy passed them every month from 1953; v3 had dropped them.
The month's events: every active item's event (news that started inside the window carries `mult`; hazard news `direct_scale`), then each
item's months run down. Reporters only: no names are generated (campaign texts name existing parties and bodies)."""
from __future__ import annotations

import pickle
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "news_1961-12.pkl"
EV_SEED = 19610


def load_news(cut: str = DEFAULT) -> list:
    """The approved World's active news items at the cut (V3-78), cached per cut."""
    path = cache("news", cut, CACHE)
    if not path.is_file():
        from .cuts import world as world_at
        items = list(getattr(world_at(cut).by_key["politics"], "news_active", []) or [])
        path.parent.mkdir(parents=True, exist_ok=True)
        import os
        tmp = path.with_suffix(f".{os.getpid()}.tmp")                            # atomic: parallel test workers may build it at once
        tmp.write_bytes(pickle.dumps(items, protocol=4))
        os.replace(tmp, path)
    return pickle.loads(path.read_bytes())


def param_at(fname: str, key: str, label: str, default=0.0):
    """A legacy policy lever (sim/policy/params/<fname>) at `label`: default, then dated changes."""
    from ..paths import SIM
    p = SIM / "policy" / "params" / fname
    if not p.is_file():
        return default
    e = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get(key)
    if not isinstance(e, dict):
        return default
    v = e.get("default", default)
    for c in sorted(e.get("changes") or [], key=lambda c: str(c["from"])):
        if str(c["from"]) <= label:
            v = c["value"]
    return v


def _scale(ev: dict, k: float) -> dict:
    out = {}
    for key, v in ev.items():
        if key == "approval":
            out[key] = float(v) * k
        elif key in ("grievance", "salience") and isinstance(v, dict):
            out[key] = {a: float(b) * k for a, b in v.items()}
        else:
            out[key] = v
    return out


def _prev(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    return f"{y - 1:04d}-12" if m == 1 else f"{y:04d}-{m - 1:02d}"


class NewsV3:
    def __init__(self, cut: str):
        from ..world import news
        self.cut = cut
        self.cfg = news.load()
        self.yearly: dict = {}
        self.active: list = []
        self._carried = False
        self.log: list = []                                                      # what entered, for the report: {label, source, kind}

    def _world_cfg(self):
        if getattr(self, "_wc", None) is None:
            from ..paths import SIM
            self._wc = yaml.safe_load((SIM / "policy" / "params" / "core_v3_world_events.yaml").read_text(encoding="utf-8")) or {}
        return self._wc

    def _year_cfg(self, year: int):
        from ..paths import SIM
        from ..world import news
        if year not in self.yearly:
            f = SIM / "params" / f"news_{year}.yaml"
            self.yearly[year] = news.load(f) if f.is_file() else None
        return self.yearly[year]

    def _add(self, items, label, kind):
        for it in items:
            it.setdefault("start", label)
            self.active.append(it)
            self.log.append({"label": label, "source": str(it.get("source", "")), "kind": kind})

    def month(self, sim, pw, camp_label) -> list:
        from ..world import news
        from ..politics import campaign, regional, highrange
        label = sim.state.label
        if not self._carried:                                                    # 1. the cut's running news, once
            self._carried = True
            for it in load_news(self.cut):
                it = dict(it); it.setdefault("start", "carried")
                self.active.append(it)
        # 2. event news, one month late: last month's disputes (shocks runs only)
        lab = getattr(sim, "labour", None)
        if sim.shocks and lab is not None and float(sim.L("politics.news.strikes")) > 0:
            pl, smin = _prev(label), float(sim.L("politics.news.strike_min_share"))
            evs = [e for e in getattr(lab, "events", []) if e.get("label") == pl and float(e.get("share", 0.0)) >= smin]
            if evs and "strike" in self.cfg.get("hazards", {}):
                self._add(news.from_hazards({"strike": {}}, self.cfg, pl), label, "strike")
        # 3. dated news
        self._add(news.dated_for(label, self.cfg), label, "dated")
        yc = self._year_cfg(int(label[:4]))
        if yc is not None:
            items = news.dated_for(label, yc)
            entries = [e for e in yc.get("dated", []) if e.get("label") == label]
            for it, en in zip(items, entries):
                if "id" in en:
                    it["id"], it["source"] = en["id"], f"dated:{en['id']}:{label}"
                if "issue" in en:
                    it["issue"] = en["issue"]
            self._add(items, label, "dated")
        if float(sim.L("politics.news.world")) > 0:                                  # V3-201: the dated world events (China war, Nehru, India-Pakistan war, devaluation)
            self._add(news.dated_for(label, self._world_cfg()), label, "dated")
        # 4. campaign news inside the window
        if camp_label is not None and float(sim.L("politics.news.campaign")) > 0:
            pw.endorse_leanings = float(param_at("politics_covert.yaml", "politics.campaign.endorse_leanings", label) or 0.0) >= 1.0
            mult = float(campaign.cfg()["campaign_news_mult"])
            intention = pw.intention()
            if sim.shocks:
                draws = [(e, 1.0) for e in campaign.draw_events(pw, label, sim.rng("news"), intention)]
            else:
                K = max(1, int(sim.L("politics.news.ev_samples")))
                rng = np.random.default_rng([EV_SEED, int(label[:4]), int(label[5:7])])
                draws = [(e, 1.0 / K) for _ in range(K) for e in campaign.draw_events(pw, label, rng, intention)]
            for n, (e, k) in enumerate(draws):
                ev = _scale(e["event"], k)
                self._add([{"source": f"campaign:{e['kind']}:{label}", "event": ev, "left": int(e["months"]), "start": label}], label, f"campaign:{e['kind']}")
                campaign.kick(pw, ev, mult)
        # the month's events
        PP = pw.P or {}
        sc, cutyr = float(PP.get("news_direct_hazard_scale", 1.0)), int(PP.get("news_direct_from", 9999))
        mult = float(campaign.cfg()["campaign_news_mult"])
        events = []
        for it in self.active:
            ev, src = it["event"], str(it.get("source", ""))
            if "approval" in ev:
                mm = re.search(r"(1[89]\d\d|20\d\d)-\d\d", src)
                if mm and int(mm.group(1)) < cutyr:
                    ev = dict(ev, legacy=True)
                elif src.startswith("hazard:"):
                    ev = dict(ev, direct_scale=sc)
            if camp_label and campaign.window(str(it.get("start", "")), camp_label):
                ev = {**ev, "mult": mult}
            events.append(ev)
        for it in self.active:
            it["left"] -= 1
        self.active = [it for it in self.active if it["left"] > 0]
        # 5. the outside pushes
        if float(sim.L("politics.news.outside")) > 0:
            events += regional.events(SimpleNamespace(label=label, year=int(label[:4]), month=int(label[5:7])))
            if label >= highrange.cfg()["active_from"]:
                events += highrange.gap_events(label)
        return events
