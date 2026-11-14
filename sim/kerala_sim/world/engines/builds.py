"""The 1954 builds engine (T-0087; params/first_plan_builds.yaml; ENGINES.md A-WE*, A-FL*, A-HR2).

Native from 1954-01; quiet (writes nothing) before. What it carries:
  * W-1E (B2): the Government land sold from 1954-08 (20,000 acres a year, 100,000 in all, by crop), its proceeds, the planting that follows after the lag
    (published as builds.plantings, planted by the plantations engine), the private planting investment, the Plantation Finance Corporation (a credit line that the
    `plantation_credit_1954` fact sets, lent to buyers), the five commodity boards and the Export Promotion Board (institution records), the earmarked export cess.
  * The debt-service check (B3): each January, the previous year's external debt service (the Development Fund's loans and the Corporation's line) over that year's
    export earnings; the run halts for the user above the ceiling (0.05).
  * The public face of the high-range settlement (the High Range Colonisation Scheme: colonies, acres, families, the grant). The scheme's bias, the exposure hazard and the
    practice gap are hidden items; they live in politics/highrange.py and never reach an indicator, an event or a page from here.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..kits import development as devkit
from ..kits import first_plan as fp
from ..kits import new_land as nl

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LAND_HEAD = "land revenue"
CESS_REV_HEAD = "customs, excise and stamps"
CESS_SPEND_HEAD = "Commodity boards and export cess (new)"
HRCS_HEAD = "High Range Colonisation Scheme (new)"


def _entry(eid: str, year: int, kind: str, head: str, lakh: float, title: str, source: str) -> dict:
    return {"id": eid, "year": year, "kind": kind, "head": head, "lakh": round(float(lakh), 1), "rename_to": None, "title": title, "source": source}


class Builds(BaseEngine):
    key = "builds"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ("~effects.facts", "~econ_m.sector_month", "~plantations.value")
    writes = ("builds.plantings", "builds.ledger", "builds.institutions", "builds.debt_check", "builds.new_land")
    posts = ()

    def __init__(self) -> None:
        self.s: dict = self._new()
        self.ledger: list[dict] = []

    @staticmethod
    def _new() -> dict:
        return {"sold": {}, "proceeds_lakh": 0.0, "invest_lakh": 0.0, "founded": [], "pfc": {"fact": None, "line_lakh": 0.0, "drawn_lakh": 0.0, "year_drawn": {}, "loans": []},
                "exports": {}, "checks": {}, "plantation_value": {}, "hrcs_public": {}}

    # ---- the month
    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _facts(self, world) -> dict:
        try:
            return world.get("~effects.facts", self.key) or {}
        except KeyError:
            return {}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        c = fp.cfg()
        if tick.label < c["active_from"]:
            return Result()
        s = self.s
        e = c["export_crops"]
        res = Result(assumptions=["A-WE1", "A-WE2", "A-WE3", "A-WE4", "A-WE5", "A-WE6"])
        label = tick.label

        # 1. land sold now; planted after the lag; the proceeds and the investment follow the planting
        sold = fp.monthly_acres(label, c)
        for k, v in sold.items():
            s["sold"][k] = s["sold"].get(k, 0.0) + v
        s["proceeds_lakh"] += sum(sold.values()) * float(e["proceeds_rs_per_acre"]) / 1.0e5
        lag_label = fp.label_of(fp.month_index(label) - int(e["planting_lag_months"]))
        planting = fp.monthly_acres(lag_label, c)
        ha = fp.plant_ha(planting, c)
        invest = sum(planting.values()) * float(e["planted_fraction"]) * float(e["invest_rs_per_acre"]) / 1.0e5
        s["invest_lakh"] += invest
        world.put("builds.plantings", {"label": label, "ha": ha, "acres_cardamom": planting.get("cardamom", 0.0), "acres_pepper_spices": planting.get("pepper_spices", 0.0),
                                       "invest_lakh": round(invest, 4)}, self.key)

        # 2. the institutions (public) and the Corporation's line
        facts = self._facts(world)
        events: list[dict] = []
        if label == e["from"]:
            for inst in [{"key": "pfc", "name": "Plantation Finance Corporation"}] + e["boards"] + [e["export_promotion_board"]]:
                s["founded"].append(inst["key"])
            events.append(self._event(world, tick, "economy", "high",
                                      "Kerala begins to sell 100,000 acres of Government land over five years for rubber, coffee, tea, cardamom, pepper and spices, "
                                      "half of it to smallholders. The Plantation Finance Corporation, boards for rubber, tea and coffee, spices, coir and cashew, "
                                      "and the Export Promotion Board are set up to finance and market the crops."))
        pfc = s["pfc"]
        if pfc["fact"] is None and facts.get(e["pfc"]["fact"]) is not None:
            pfc["fact"] = str(facts[e["pfc"]["fact"]])
            pfc["line_lakh"] = fp.pfc_line(pfc["fact"], c)
            txt = {"arranged": "arranges the full", "partly": "arranges part of its", "not arranged": "fails to arrange a"}.get(pfc["fact"], "settles its")
            events.append(self._event(world, tick, "economy", "medium", f"The Plantation Finance Corporation {txt} foreign credit line"
                                      + (f" (Rs {pfc['line_lakh']:.0f} lakh)." if pfc["line_lakh"] > 0 else ".")))
        lend = 0.0
        if pfc["line_lakh"] > 0:
            lend = min(max(0.0, pfc["line_lakh"] - pfc["drawn_lakh"]), invest * float(e["pfc"]["lend_share_of_invest"]))
        if lend > 0:
            pfc["drawn_lakh"] += lend
            pfc["year_drawn"][str(tick.year)] = pfc["year_drawn"].get(str(tick.year), 0.0) + lend

        # 3. exports and plantation value of the month before (the lagged read), by the label it carries
        try:
            sm = world.get("~econ_m.sector_month", self.key)
        except KeyError:
            sm = None
        if sm and sm.get("sectors") and sm.get("label"):
            y = str(sm["label"][:4])
            s["exports"][y] = s["exports"].get(y, 0.0) + sum(float(v.get("export_lakh", 0.0)) for v in sm["sectors"].values())
        try:
            pv = world.get("~plantations.value", self.key)
        except KeyError:
            pv = None
        if pv:
            s["plantation_value"][str(tick.year)] = s["plantation_value"].get(str(tick.year), 0.0) + sum(float(v) for v in pv.values())

        # 4. the January check on the year just closed (B3)
        ind: dict = {}
        if tick.month == 1 and tick.year >= 1955:
            self._debt_check(world, tick, c, res, ind)

        # 5. December: the next year's ledger entries; the Corporation's year of drawings becomes a loan
        if tick.month == 12:
            self._december(tick, c, pfc)

        # 6. the High Range Colonisation Scheme's public face (the visible fact)
        h = c["high_range"]
        if label >= h["from"] and tick.month in (1, 4, 7, 10) and label > h["from"]:
            fam = self._families_to(label)
            if fam > 0:
                events.append(self._event(world, tick, "society", "medium",
                                          f"High Range Colonisation Scheme: {int(fam / float(h['families_per_colony']))} colonies, {int(fam * float(h['plot_acres'])):,} acres allotted in "
                                          f"five-acre plots to {int(fam):,} families (a grant of Rs {int(h['grant_rs']):,} each)."))

        # 7. D16 phase 6C (T-0122, A-NL-1..7): what the colony plots and the land sales' cardamom and pepper grow, from new_land.yaml `from`
        if label >= nl.cfg()["from"]:
            nlm = nl.month(label)
            world.put("builds.new_land", nlm, self.key)
            ind["nl_tapioca_t_year"] = round(nlm["tonnes_year"]["tapioca"], 1)
            ind["nl_pepper_t_year"] = round(nlm["tonnes_year"]["pepper"], 2)
            ind["nl_cardamom_t_year"] = round(nlm["tonnes_year"]["cardamom"], 2)

        world.put("builds.ledger", list(self.ledger), self.key)
        world.put("builds.institutions", {"founded": list(s["founded"]), "pfc": {k: pfc[k] for k in ("fact", "line_lakh", "drawn_lakh")}}, self.key)
        res.indicators.update({"w1e_acres_sold": round(sum(s["sold"].values())), "w1e_proceeds_lakh": round(s["proceeds_lakh"], 1),
                               "pfc_drawn_lakh": round(pfc["drawn_lakh"], 1), **ind})
        res.events.extend(events)
        return res

    # ---- pieces
    def _families_to(self, label: str) -> float:
        n, lb = 0.0, fp.cfg()["high_range"]["from"]
        i, j = fp.month_index(lb), fp.month_index(label)
        for k in range(i, j + 1):
            n += fp.families_in(fp.label_of(k))
        return n

    def _event(self, world, tick: Tick, section: str, importance: str, text: str) -> dict:
        return {"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": section, "marker": "S", "importance": importance,
                "text": text, "run_id": getattr(world, "run_id", ""), "engine": self.key}

    def _december(self, tick: Tick, c: dict, pfc: dict) -> None:
        y = tick.year
        e = c["export_crops"]
        nxt = [fp.label_of(fp.month_index(f"{y + 1}-01") + i) for i in range(12)]
        acres = sum(sum(fp.monthly_acres(lb, c).values()) for lb in nxt)
        src = "collab/tasks/T-0087-1954-builds.md items 2 and 4; world/engines/builds.py"
        if y == 1954:                                   # one entry each: the ledger carries a head forward (A-LG2, A-LG5), so a yearly repeat would double it
            land = acres * float(e["proceeds_rs_per_acre"]) / 1.0e5
            if land > 0:
                self.ledger.append(_entry("BLD-1955-landsales", 1955, "add_to_revenue", LAND_HEAD, land, "Proceeds of the W-1E land sales (A-WE1)", src))
            val = self.s["plantation_value"].get(str(y), 0.0)
            cess = val * float(e["cess_rate"])
            if cess > 0:
                self.ledger.append(_entry("BLD-1955-cess-in", 1955, "add_to_revenue", CESS_REV_HEAD, cess, "The earmarked export cess (A-WE6)", src))
                self.ledger.append(_entry("BLD-1955-cess-out", 1955, "set_head", CESS_SPEND_HEAD, cess, "The commodity boards and the Export Promotion Board, funded by the cess (A-WE6)", src))
            h = c["high_range"]
            fam = sum(fp.families_in(lb, c) for lb in nxt)
            if fam > 0:
                self.ledger.append(_entry("BLD-1955-hrcs", 1955, "set_head", HRCS_HEAD, fam * float(h["grant_rs"]) / 1.0e5, "Interest-free loans to High Range Colonisation Scheme settlers (Rs 2,000 each; booked as spending, no repayment modelled)", src))
        drawn = pfc["year_drawn"].get(str(y), 0.0)
        if drawn > 0:
            p = e["pfc"]
            pfc["loans"].append({"project": "pfc", "source": "london_market", "principal": drawn, "outstanding": drawn, "rate_pct": float(p["rate_pct"]),
                                 "maturity_years": int(p["maturity_years"]), "grace_years": int(p["grace_years"]), "start_year": y})

    def _debt_check(self, world, tick: Tick, c: dict, res: Result, ind: dict) -> None:
        """B3: the year just closed (tick.year - 1): service of the Development Fund's external loans and of the Corporation's line, over export earnings."""
        y = tick.year - 1
        s = self.s
        dev = world.by_key.get("development")
        paid = ((getattr(dev, "state", None) or {}).get("debt_paid") or {}).get(str(y), {})
        service = float(paid.get("interest_lakh", 0.0)) + float(paid.get("principal_lakh", 0.0))
        pfc_service = 0.0
        if c["foreign_finance"]["pfc_service_in_check"] and s["pfc"]["loans"]:
            tmp = {"loans": [dict(l) for l in s["pfc"]["loans"]], "debt_paid": {}}
            tmp, r = devkit.debt_service(tmp, y)
            pfc_service = float(r["total_lakh"])
            s["pfc"]["loans"] = tmp["loans"]
        exports = float(s["exports"].get(str(y), 0.0))
        ratio = fp.debt_ratio(service + pfc_service, exports)
        ceiling = float(c["foreign_finance"]["debt_service_ceiling"])
        rec = {"year": y, "service_lakh": round(service, 2), "pfc_service_lakh": round(pfc_service, 2), "exports_lakh": round(exports, 1), "ratio": round(ratio, 5), "ceiling": ceiling,
               "breach": fp.breach(ratio, ceiling)}
        s["checks"][str(y)] = rec
        world.put("builds.debt_check", rec, self.key)
        ind["ext_debt_service_ratio"] = rec["ratio"]
        res.assumptions.append("A-FL1")
        if rec["breach"]:
            res.proposals.append({"engine": self.key, "kind": "debt_service_breach", "id": f"debt-service-{y}", "p": 1.0,
                                  "text": f"External debt service in {y} was {ratio:.1%} of export earnings (Rs {service + pfc_service:.0f} lakh of Rs {exports:.0f} lakh), above the "
                                          f"{ceiling:.0%} ceiling the user set. The run halts for the user's decision: reschedule, cut the loans, or raise the ceiling."})
            if not getattr(world, "halt", None):
                world.halt = {"label": tick.label, "engine": self.key, "reason": f"external debt service {ratio:.1%} of exports in {y} exceeds {ceiling:.0%}"}

    # ---- persistence
    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if self.s != self._new() or self.ledger:
            (folder / "builds.json").write_text(json.dumps({"s": self.s, "ledger": self.ledger}, indent=1), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "builds.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.s = {**self._new(), **d["s"]}
            self.ledger = d.get("ledger", [])
