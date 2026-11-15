"""The politics engine's local-body layer (D19, T-0127): a mixin so the engine file stays small. Everything is gated by date
(`politics.local_bodies.from` in params/world_adapters.yaml, default 1959-01), so a run before it is untouched: no draw, no state, no file.
The pure functions are in kerala_sim/politics/localbodies.py; assumptions A-LBD-* are registered in sim/ENGINES.md.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ...politics import localbodies as lb

LB_DIR = "local_bodies"
DEFAULT_FROM = "1959-01"


class LocalBodiesMixin:
    # ------------------------------------------------------------------ config and state
    def _lb_cfg(self) -> dict:
        from .politics import _load_adapters
        return (_load_adapters().get("politics", {}) or {}).get("local_bodies") or {}

    def _lb_active(self, label: str) -> bool:
        return label >= str(self._lb_cfg().get("from", DEFAULT_FROM)) and getattr(self, "pw", None) is not None

    def _lb_df(self) -> pd.DataFrame:
        if getattr(self, "_lb_bodies", None) is None:
            self._lb_bodies = lb.load_bodies()
        return self._lb_bodies

    def _lb_reset_out(self) -> None:
        self._lb_out = {"indicators": {}, "events": [], "draws": [], "assumptions": [], "proposals": []}

    # ------------------------------------------------------------------ step 2: the figures, every January
    def _lb_pre(self, world, tick) -> None:
        """Called every month before the vote model runs: from `local_bodies.from`, each January slice this month's demography.N and household
        cells to the bodies (A-LBD-4..A-LBD-6)."""
        self._lb_reset_out()
        if not self._lb_active(tick.label) or tick.month != 1:
            return
        if world.mode_of("demography", tick.year) != "native":
            return
        try:
            N = world.get("demography.N", self.key)
        except KeyError:
            return
        from ...econ import regions
        from ...econ.state import SECTORS
        from .. import crosswalk
        cfg = self._lb_cfg()
        bodies = self._lb_df()
        tids = self._lb_tids()
        if "tag" not in bodies.columns:
            bodies["tag"] = lb.econ_tags(bodies, regions.build(tick.year), SECTORS)
        slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
        hh = world.by_key.get("households")
        cells = getattr(hh, "cells_view", None) if (hh is not None and world.mode_of("households", tick.year) == "native") else None
        min_age = int((self._lb_adapters().get("roll_min_age", 21)))
        fig = lb.figures(bodies, N, slots, tids, cells, float(cfg.get("household_size", 5.5)), min_age, bodies["tag"].tolist())
        fig["label"] = tick.label
        self._lb_fig = fig
        self._lb_review(tick, fig)
        bodies = self._lb_df()
        ub, fu, _ = lb.collapse(bodies, fig)
        k = ub.kind
        ind = {f"lb_bodies_{kind}": int((k == kind).sum()) for kind in lb.KINDS}
        ind["lb_pop_town_m"] = round(float(fig["pop_u"][:, 1].sum()) / 1e6, 4)
        ind["lb_pop_city_m"] = round(float(fig["pop_u"][:, 2].sum()) / 1e6, 4)
        ind["lb_adults_m"] = round(float(fig["adults_c"].sum()) / 1e6, 4)
        self._lb_out["indicators"] = ind
        self._lb_out["assumptions"] = ["A-LBD-1", "A-LBD-4", "A-LBD-5", "A-LBD-6"]

    # ------------------------------------------------------------------ step 4: the local elections
    def _lb_election_year(self, tick) -> bool:
        """The fixed cycle (D19-4): first_election (1960), then every `period` (5) years, in `month` (11). An early dissolution of the Assembly
        does not move it."""
        cfg = self._lb_cfg()
        first, period, month = int(cfg.get("first_election", 1960)), int(cfg.get("period", 5)), int(cfg.get("month", 11))
        return tick.year >= first and (tick.year - first) % period == 0 and tick.month == month and tick.year not in getattr(self, "_lb_done", set())

    def _lb_F(self, tick):
        """F (S, T) of the sitting map and its taluk ids (the rolls' pieces; built here if the rolls have not made them yet)."""
        from ...politics import geography, rolls
        F = getattr(self, "_roll_F", None)
        if F is not None and F.shape[0] == len(self.pw.E.seats):
            return F, self._roll_tids
        F, tids, resid = rolls.pieces(self.pw.E.seats, geography.at(tick.year), self._cut_weights(tick.year))
        if resid > 1e-6:
            raise ValueError(f"A-LBD-7: seat pieces do not rebuild the delimitation (residual {resid:.2e})")
        return F, tids

    def _lb_ensure_fig(self, world, tick) -> bool:
        if getattr(self, "_lb_fig", None) is not None:
            return True
        if world.mode_of("demography", tick.year) != "native":
            return False
        saved = tick.month
        tick_jan = type("T", (), {"label": tick.label, "month": 1, "year": tick.year})()
        self._lb_pre(world, tick_jan)
        self._lb_reset_out()
        return getattr(self, "_lb_fig", None) is not None

    def _lb_month(self, world, tick) -> None:
        """Every month from `local_bodies.from`: on a local-election month, one contest per body (A-LBD-8..A-LBD-12) on its own random stream."""
        if not self._lb_active(tick.label):
            return
        if self._lb_election_year(tick):
            self._lb_hold(world, tick)
        self._lb_refresh(world, tick)

    def _lb_hold(self, world, tick) -> None:
        if not self._lb_ensure_fig(world, tick):
            return
        bodies = self._lb_df()
        if len(self._lb_fig["pop"]) != len(bodies):
            return
        F, ftids = self._lb_F(tick)
        bodies, fu, B = lb.collapse(bodies, self._lb_fig, lb.seat_matrix(F, ftids, bodies))      # merged bodies (a census review) count once
        self._lb_units_fig = fu
        rng = np.random.default_rng(np.random.SeedSequence([int(world.seed), 1919, int(tick.year)]))      # its own stream: no other draw moves
        prev = getattr(self, "_lb_last", None)
        res = lb.run_local(self.pw, bodies, fu, B, rng, prev, self._lb_cfg().get("election"))
        self._lb_results = {**getattr(self, "_lb_results", {}), int(tick.year): res}
        self._lb_last = res
        self._lb_done = getattr(self, "_lb_done", set()) | {int(tick.year)}
        summ = lb.summarise(res)
        names = {p.key: p.name for p in self.pw.parties}
        from ...politics.params import DIVS  # noqa: F401
        top = sorted(res.party_control.value_counts().items(), key=lambda kv: -kv[1])
        councils = ", ".join(f"{names.get(k, k)} {v}" for k, v in top)
        towns = ", ".join(f"{names.get(k, k)} {v}" for k, v in sorted(summ["towns"].items(), key=lambda kv: -kv[1]))
        text = (f"Local-body elections {tick.label}: {len(res)} bodies ({summ['n'].get('panchayat', 0)} panchayats, "
                f"{summ['n'].get('municipality', 0) + summ['n'].get('corporation', 0)} municipal bodies and corporations). Councils won: {councils}. "
                f"Towns: {towns}. {summ['no_majority']} councils without a majority; turnout {float((res.turnout * res.electorate).sum() / res.electorate.sum()):.1%}")
        o = self._lb_out
        o["events"].append({"date": "1 " + ("January February March April May June July August September October November December".split()[tick.month - 1]),
                            "y": tick.year, "m": tick.month, "day": 1, "section": "politics", "marker": "S", "importance": "high", "text": text,
                            "run_id": getattr(world, "run_id", ""), "engine": self.key})
        o["draws"].append({"kind": "politics", "p": 1.0, "outcome": "local_election", "text": text, "id": f"local-election-{tick.year}",
                           "label": tick.label, "proposal": False})
        o["proposals"].append({"engine": "politics", "kind": "local_election", "p": 1.0, "id": f"local-election-{tick.year}", "text": text,
                               "result": summ, "report_md": self._lb_report(res, summ, names)})
        o["assumptions"] = sorted(set(o["assumptions"]) | {"A-LBD-8", "A-LBD-9", "A-LBD-10", "A-LBD-11", "A-LBD-12"})
        self._lb_feedback(tick, res, B, fu["pop"])

    # ------------------------------------------------------------------ step 5: feedback to the Assembly
    def _lb_fb_cfg(self) -> dict:
        return lb.feedback_cfg(self._lb_cfg().get("feedback"))

    def _lb_feedback(self, tick, res, B, pop) -> None:
        """At a local election: (A-LBD-13) each party's organisation in a seat moves with its share of the seat's councils; the factor of the
        last election is taken off first, so effects do not compound. (A-LBD-16) the state-wide local vote is kept for the published intention."""
        from ...politics.params import COMMUNITIES
        cfg = self._lb_fb_cfg()
        keys = [p.key for p in self.pw.parties]
        sig = lb.seat_signals(B, res, keys, pop, COMMUNITIES)
        fac = lb.org_factor(sig, cfg)
        S = fac.shape[0]
        applied = getattr(self, "_lb_org_applied", None) or {}
        for j, p in enumerate(self.pw.parties):
            if p.pos is None or not p.active:
                continue
            cur = np.asarray(self.pw.seat_org.get(p.key, 1.0), float)
            cur = np.full(S, float(cur)) if cur.ndim == 0 else cur.copy()
            old = applied.get(p.key)
            if old is not None and len(old) == S:
                cur = cur / np.asarray(old, float)
            self.pw.seat_org[p.key] = cur * fac[:, j]
            applied[p.key] = fac[:, j].tolist()
        self._lb_org_applied = applied
        self._lb_poll_state = {"year": int(tick.year), "month": int(tick.month), "state_vote": sig["state_vote"]}
        self._lb_out["assumptions"] = sorted(set(self._lb_out["assumptions"]) | {"A-LBD-13", "A-LBD-16"})

    def _lb_refresh(self, world, tick) -> None:
        """Every month once a local election has been held: the grievance against the councils' parties (A-LBD-14, grows with months in office) and
        the council presidents of each seat (A-LBD-15), on the sitting seat map, set on the political world for election.prepare. Recomputed when the
        seat map changes (the delimitation calls this too)."""
        res = getattr(self, "_lb_last", None)
        pw = self.pw
        if res is None or pw is None:
            return
        poll = getattr(self, "_lb_poll_state", None)
        if poll is None:
            return
        from ...politics.params import COMMUNITIES
        cfg = self._lb_fb_cfg()
        months = (tick.year - poll["year"]) * 12 + tick.month - poll["month"]
        bodies = self._lb_df()
        if getattr(self, "_lb_fig", None) is None or len(self._lb_fig["pop"]) != len(bodies):
            return
        F, ftids = self._lb_F(tick)
        bodies, fu, Bu = lb.collapse(bodies, self._lb_fig, lb.seat_matrix(F, ftids, bodies))
        if len(res) != len(bodies):
            return
        key = (len(pw.E.seats), id(F), int(res["electorate"].sum()), min(max(months, 0), int(cfg["tenure_months"])))
        if getattr(self, "_lb_refresh_key", None) == key and getattr(pw, "lb_local", None) is not None:
            return
        keys = [p.key for p in pw.parties]
        sig = lb.seat_signals(Bu, res, keys, fu["pop"], COMMUNITIES)
        pw.lb_local = lb.grievance(sig, cfg, months)
        pw.lb_pool = sig["pool"]
        pw.lb_pool_bonus = cfg["pool_bonus"]
        self._lb_refresh_key = key
        self._lb_out["assumptions"] = sorted(set(self._lb_out["assumptions"]) | {"A-LBD-14", "A-LBD-15"})

    def _lb_poll(self, tick, intention: dict) -> dict:
        """A-LBD-16: until the next Assembly election, the published vote intention takes the state-wide local vote as one input, fading over
        `poll_months` (the raw intention still drives the campaign momentum)."""
        poll = getattr(self, "_lb_poll_state", None)
        if poll is None or not self._lb_active(tick.label) or self.pw is None:
            return intention
        le = self.pw.last_election
        if le is not None and le > poll["year"]:
            return intention
        cfg = self._lb_fb_cfg()
        months = (tick.year - poll["year"]) * 12 + tick.month - poll["month"]
        if months < 0 or months > cfg["poll_months"]:
            return intention
        w = cfg["poll_weight"] * (1.0 - months / max(cfg["poll_months"], 1))
        return lb.blend_intention(intention, poll["state_vote"], w)

    @staticmethod
    def _lb_report(res, summ, names) -> str:
        parties = [k for k in res.party_control.value_counts().index]
        lines = ["| Division | " + " | ".join(names.get(k, k) for k in parties) + " |", "|---|" + "---|" * len(parties)]
        for d, g in res[res.kind == "panchayat"].groupby("division"):
            vc = g.party_control.value_counts()
            lines.append(f"| {d} (panchayats) | " + " | ".join(str(int(vc.get(k, 0))) for k in parties) + " |")
        tw = res[res.kind != "panchayat"].party_control.value_counts()
        lines.append("| Municipalities and corporations | " + " | ".join(str(int(tw.get(k, 0))) for k in parties) + " |")
        return chr(10).join(lines)

    def _lb_review(self, tick, fig) -> None:
        """A-LBD-17 (D19-5): the January after a census (first 1962), list the promotions and mergers the rule gives. They are a proposal for the
        user, never applied silently: `local_bodies.reviews."YYYY".apply` ("all" or action ids) in params/world_adapters.yaml applies them."""
        cfg = self._lb_cfg()
        rc = cfg.get("review") or {}
        if not lb.review_year(tick.year, lb.review_cfg(rc)) or tick.year in (getattr(self, "_lb_reviews", None) or {}):
            return
        bodies = self._lb_df()
        ub, fu, _ = lb.collapse(bodies, fig)
        acts = lb.review(ub, fu, tick.year, rc)
        self._lb_reviews = {**(getattr(self, "_lb_reviews", None) or {}), int(tick.year): acts}
        o = self._lb_out
        apply = (cfg.get("reviews") or {}).get(str(tick.year), {}).get("apply") if isinstance(cfg.get("reviews"), dict) else None
        text = (f"Census review {tick.year}: " + ("; ".join(f"{a['action'].replace('_', ' ')} {a['new_name']} ({a['pop']:,} people"
                                                       + (f", swallowing {len(a['absorb'])} small panchayats" if a['absorb'] else "") + ")" for a in acts)
                                                 or "no body crosses a line") + (". Applied." if apply else ". Proposed; not applied."))
        o["proposals"].append({"engine": "politics", "kind": "local_review", "p": 1.0, "id": f"local-review-{tick.year}", "text": text, "actions": acts,
                               "applied": bool(apply)})
        o["assumptions"] = sorted(set(o["assumptions"]) | {"A-LBD-17"})
        if apply and acts:
            self._lb_bodies = lb.apply_review(bodies, acts, apply)
            self._lb_changed = True

    def _lb_adapters(self) -> dict:
        from .politics import _load_adapters
        return _load_adapters().get("politics", {}) or {}

    def _lb_tids(self) -> list[str]:
        if getattr(self, "_lb_tids_c", None) is None:
            from . import demography as dm
            self._lb_tids_c = [str(x) for x in dm.Geo().base.taluk_id]
        return self._lb_tids_c

    # ------------------------------------------------------------------ the engine's hooks at the end of the step
    def _lb_finish(self, indicators: dict, res_draws: list, events: list, assumptions: list, proposals: list) -> None:
        o = getattr(self, "_lb_out", None)
        if not o:
            return
        indicators.update(o["indicators"])
        res_draws.extend(o["draws"])
        events.extend(o["events"])
        proposals.extend(o["proposals"])
        for a in o["assumptions"]:
            if a not in assumptions:
                assumptions.append(a)

    # ------------------------------------------------------------------ save / load (a folder only once the layer has run)
    def _lb_save(self, folder: Path) -> None:
        fig = getattr(self, "_lb_fig", None)
        if fig is None:
            return
        d = Path(folder) / LB_DIR
        d.mkdir(parents=True, exist_ok=True)
        b = self._lb_df()
        cols = {"body_id": b.body_id.to_numpy(), "pop": fig["pop"], "households": fig["households"], "income_head": fig["income_head"],
                "female": fig["female"], "tag": fig["tag"]}
        for c in range(5):
            cols[f"pop_c{c}"] = fig["pop_c"][:, c]
            cols[f"adults_c{c}"] = fig["adults_c"][:, c]
        for c in range(3):
            cols[f"pop_u{c}"] = fig["pop_u"][:, c]
            cols[f"band{c}"] = fig["bands"][:, c]
        for c in range(6):
            cols[f"class_mix{c}"] = fig["class_mix"][:, c]
        pd.DataFrame(cols).to_csv(d / "figures.csv", index=False, float_format="%.6g")
        (d / "state.json").write_text(json.dumps({"label": fig["label"], "done": sorted(getattr(self, "_lb_done", set())),
                                                       "org_applied": getattr(self, "_lb_org_applied", None), "poll": getattr(self, "_lb_poll_state", None)}), encoding="utf-8")
        for y, res in (getattr(self, "_lb_results", None) or {}).items():
            res.to_csv(d / f"local_elections_{y}.csv", index=False)
        for y, acts in (getattr(self, "_lb_reviews", None) or {}).items():
            (d / f"review_{y}.json").write_text(json.dumps(acts, indent=1), encoding="utf-8")
        if getattr(self, "_lb_changed", False):
            b.to_csv(d / "bodies.csv", index=False)

    def _lb_load(self, folder: Path) -> None:
        d = Path(folder) / LB_DIR
        f = d / "figures.csv"
        if not f.is_file():
            return
        if (d / "bodies.csv").is_file():
            self._lb_bodies, self._lb_changed = lb.load_bodies(d / "bodies.csv"), True
        self._lb_reviews = {int(g.stem.split("_")[-1]): json.loads(g.read_text(encoding="utf-8")) for g in sorted(d.glob("review_*.json"))}
        b = self._lb_df()
        t = pd.read_csv(f, keep_default_na=False)
        st = json.loads((d / "state.json").read_text(encoding="utf-8"))
        g = lambda p, n: np.stack([pd.to_numeric(t[f"{p}{i}"], errors="coerce").to_numpy() for i in range(n)], axis=1)   # noqa: E731
        self._lb_fig = {"pop": pd.to_numeric(t["pop"], errors="coerce").to_numpy(), "households": pd.to_numeric(t["households"], errors="coerce").to_numpy(),
                        "income_head": pd.to_numeric(t["income_head"], errors="coerce").to_numpy(), "female": pd.to_numeric(t["female"], errors="coerce").to_numpy(),
                        "pop_c": g("pop_c", 5), "adults_c": g("adults_c", 5), "pop_u": g("pop_u", 3), "bands": g("band", 3),
                        "class_mix": g("class_mix", 6), "tag": t["tag"].tolist(), "label": st["label"]}
        if "tag" not in b.columns:
            b["tag"] = t["tag"].tolist()
        self._lb_done = set(int(y) for y in st.get("done", []))
        self._lb_org_applied = st.get("org_applied")
        self._lb_poll_state = st.get("poll")
        self._lb_results = {int(f.stem.split("_")[-1]): pd.read_csv(f, dtype={"taluk_id": str}, keep_default_na=False) for f in sorted(d.glob("local_elections_*.csv"))}
        self._lb_last = self._lb_results[max(self._lb_results)] if self._lb_results else None
