"""Covert powers (T-0079 item 2, J2): two hidden actors, the United States (CIA and USIS) and the Soviet Union. Off before ``active_from``.

* **The United States** raises its budget with the CPK's chance of a majority (the MMP trigger's Monte Carlo measure, computed each January) times the
  cold-war temperature, and spends on Congress and community-list resources, rival unions, friendly papers and Catholic and NSS bodies.
* **The Soviet Union** spends on the CPK's press, its fronts and the party, with a budget that follows the temperature and the CPK's support, and moves
  the CPK's line (0 parliamentary .. 1 agitational) toward the Soviet line.
* **Effects** go through the existing channels: party resources at elections (a vote-utility term), union density and militancy (the labour engine reads
  ``politics.covert_labour``), press tone in approval (the ``press_tone`` input), the CPK line (movement radicalism and a utility penalty among propertied classes).
* **Exposure.** A monthly hazard rises with the last 12 months' spending. An exposure is a public event (``covert_exposed``): it hurts the funded parties
  (a decaying scandal term), the foreign relation with the sponsor moves (params/impacts/foreign.yaml), the sponsor retreats for a year, and the actor's
  earlier log entries become visible. Until then the log is in the run record only (``pw.covert["log"]``, ``visible: false``), never on a month page.
State is ``pw.covert`` (None before activation, saved only when set). All numbers are weak (A-J2a..j, NEEDS-DATA R-1952-J2).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import yaml

from .. import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "covert.yaml"


@lru_cache(maxsize=1)
def cfg() -> dict:
    return dict(yamlcache.load(PATH)["values"])


def active(label: str) -> bool:
    return label >= cfg()["active_from"]


def _interp(table: dict, year: float) -> float:
    ys = sorted(table)
    return float(np.interp(year, ys, [table[y] for y in ys]))


def _sat(x: float, half: float) -> float:
    return x / (x + half) if x > 0 else 0.0


def init(pw) -> dict:
    c = cfg()
    pw.covert = {"us": {"budget": c["us"]["start_lakh"], "hist": [], "retreat": 0, "split_hist": []},
                 "ussr": {"budget": c["ussr"]["start_lakh"], "hist": [], "retreat": 0, "split_hist": []},
                 "alpha": {}, "scandal": {}, "line": c["start_line"], "chance": None, "log": [], "exposures": [], "last_exposure": None,
                 "press_tone": 0.0, "labour": {"density_mult": 1.0, "militancy_mult": 1.0}}
    return pw.covert


def alpha(pw, key: str):
    """The resource and scandal terms in a party's vote utility (0 before activation). With ``core_pid`` > 0 (A-J2k, lever
    politics.covert.scandal_core_pid) the scandal term is weighted by max(0, 1 - PID / core_pid) in each voter cell: the party's own
    identifiers are not moved by an exposure, the other voters are. Returns a float, or an array over the cells when weighted."""
    cv = getattr(pw, "covert", None)
    if not cv:
        return 0.0
    res, sc = float(cv["alpha"].get(key, 0.0)), float(cv["scandal"].get(key, 0.0))
    core = float(cv.get("core_pid", 0.0) or 0.0)
    pid = getattr(pw, "PID", {}).get(key) if core > 0 and sc != 0.0 else None
    if pid is None:
        return res + sc
    return res + sc * np.clip(1.0 - np.asarray(pid) / core, 0.0, 1.0)


def line_penalty(pw, key: str) -> float:
    cv = getattr(pw, "covert", None)
    if not cv or key != "communist_party":
        return 0.0
    return cfg()["line_penalty"] * float(cv["line"])


def _annual(hist: list, field: str | None = None) -> float:
    return float(sum(hist[-12:]))


def step_month(pw, label: str, year: int, month: int, rng, chance: float | None = None, cpk_support: float = 0.2, laws: dict | None = None) -> list:
    """One month. ``chance``: the CPK's chance of a majority, passed in January (kept for the year). ``laws``: 0/1 flags ``disclosure``,
    ``foreign_contributions``, ``counter_intelligence`` (A-J2j). Returns the exposure events."""
    c = cfg()
    laws = laws or {}
    disc, fcra, ci = (float(laws.get(k, 0)) for k in ("disclosure", "foreign_contributions", "counter_intelligence"))
    shrink_party = max(0.0, 1.0 - 0.50 * disc - 0.35 * fcra)       # A-J2j (weak)
    shrink_other = max(0.0, 1.0 - 0.50 * fcra)
    cv = pw.covert
    if chance is not None:
        cv["chance"] = float(chance)
    ch = cv["chance"] if cv["chance"] is not None else 0.0
    temp = _interp(c["cold_war"], year + (month - 1) / 12)
    events = []
    # 1. budgets move toward their targets
    for who in ("us", "ussr"):
        a, k = cv[who], c[who]
        if who == "us":
            tgt = k["start_lakh"] + k["k_chance"] * ch * temp
        else:
            tgt = k["start_lakh"] + k["k_temp"] * temp * (0.5 + cpk_support)
        if a["retreat"] > 0:
            tgt = 0.5 * tgt
            a["retreat"] -= 1
        tgt = min(tgt, k["max_lakh"])
        a["budget"] = a["budget"] + k["adjust"] * (tgt - a["budget"])
        spend = a["budget"] / 12.0
        a["hist"] = (a["hist"] + [spend])[-12:]
        a["split_hist"] = (a["split_hist"] + [{s: spend * w for s, w in k["split"].items()}])[-12:]
        cv["log"].append({"label": label, "actor": who, "lakh": round(spend, 3), "split": {s: round(spend * w, 3) for s, w in k["split"].items()}, "visible": False})
    cv["log"] = cv["log"][-240:]
    ann = {who: {s: sum(h[s] for h in cv[who]["split_hist"]) for s in c[who]["split"]} for who in ("us", "ussr")}
    ef = c["effects"]
    # 2. effects
    cv["alpha"] = {}
    for p, w in c["us"]["party_share"].items():
        cv["alpha"][p] = ef["party_alpha_max"] * _sat(ann["us"]["party"] * w, c["half"] * w)
    cv["alpha"]["community_lists"] = cv["alpha"].get("community_lists", 0.0) + ef["bodies_alpha_max"] * _sat(ann["us"]["bodies"], c["half"])
    cv["alpha"]["communist_party"] = ef["party_alpha_max"] * _sat(ann["ussr"]["party"] + ann["ussr"]["press"], c["half"])
    cv["alpha"] = {p: v * shrink_party for p, v in cv["alpha"].items()}
    cv["labour"] = {"density_mult": 1.0 - shrink_other * ef["union_density_cut"] * _sat(ann["us"]["union"], c["half"]),
                    "militancy_mult": 1.0 + shrink_other * ef["union_militancy_gain"] * _sat(ann["ussr"]["fronts"], c["half"])}
    cv["press_tone"] = shrink_other * ef["press_tone"] * (_sat(ann["us"]["press"], c["half"]) - _sat(ann["ussr"]["press"], c["half"]))
    for p in list(cv["scandal"]):
        cv["scandal"][p] *= 1 - c["exposure"]["scandal_decay"]
    # 3. the CPK line follows the Soviet line, in proportion to Soviet spending
    sov = _interp(c["soviet_line"], year + (month - 1) / 12)
    pull = c["line_follow"] * _sat(cv["ussr"]["budget"], c["half"])
    cv["line"] = float(np.clip(cv["line"] + pull * (sov - cv["line"]) + rng.normal(0, c["line_noise"]), 0.0, 1.0))
    for m in pw.movements:
        if m.active and m.endorse.get("communist_party"):
            m.radicalism = float(np.clip(m.radicalism + c["line_radicalism"] / 12 * (cv["line"] - 0.5) * 2, 0.0, 1.0))
    # 4. exposure
    ex = c["exposure"]
    for who in ("us", "ussr"):
        k = c[who]
        h = (ex["base"] + ex["k"] * (_annual(cv[who]["hist"]) / k["max_lakh"])) * (1.0 + 1.0 * ci + 0.5 * disc)
        if rng.random() < h:
            for e in cv["log"]:
                if e["actor"] == who:
                    e["visible"] = True
            funded = [p for p in cv["alpha"] if (p in c["us"]["party_share"] if who == "us" else p == "communist_party")]
            for p in funded:
                cv["scandal"][p] = cv["scandal"].get(p, 0.0) + ex["scandal_alpha"]
            cv[who]["retreat"] = int(ex["retreat_months"])
            sponsor = "usa" if who == "us" else "ussr"
            ev = {"label": label, "actor": who, "sponsor": sponsor, "funded": funded, "annual_lakh": round(_annual(cv[who]["hist"]), 2)}
            if label >= str(ex.get("record_p_from", "9999-12")):    # T-0115: the draw's p goes on the record (from 1957-01)
                ev["p"] = round(float(h), 4)
            cv["exposures"].append(ev)
            cv["last_exposure"] = label
            events.append(ev)
    return events
