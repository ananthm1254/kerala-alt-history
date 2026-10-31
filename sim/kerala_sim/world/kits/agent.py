"""The government agent's kit (T-0069, D5 sections 4, 5, 9): utility, choice, budget allocation, fork detection.

Pure functions over plain dicts, so each is testable without a World. The engine (engines/government.py) builds the
context from the channels and calls these. Code never names a catalogue id; every weight is in params/government.yaml
(A-GV1..). Missing inputs give a zero term, never an error.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import yaml

from ... import paths

AXES = ("econ", "social", "identity", "crown", "india", "bloc")
CONFIG_PATH = paths.SIM / "params" / "government.yaml"
POLICIES_PATH = paths.SIM / "params" / "politics_policies.yaml"
TERMS = ("ideo", "vote", "press", "crisis", "for", "cost", "veto", "ally", "lead", "bias", "base", "ident")


def load_config(path: Path | None = None) -> dict:
    return yaml.safe_load(Path(path or CONFIG_PATH).read_text(encoding="utf-8"))


def load_politics_policies(path: Path | None = None) -> dict:
    p = Path(path or POLICIES_PATH)
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {} if p.is_file() else {}


def family_of(party_name: str, cfg: dict) -> str:
    for rule in cfg.get("families", []):
        if rule["match"].lower() in (party_name or "").lower():
            return rule["family"]
    return cfg.get("default_family", "regional")


def weights_for(family: str, cfg: dict) -> dict:
    w = cfg["weights"]
    return dict(w.get(family) or w[cfg.get("default_family", "regional")])


def _vec(d: dict | None) -> np.ndarray:
    return np.array([float((d or {}).get(a, 0.0)) for a in AXES])


def dist(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(np.asarray(a, float) - np.asarray(b, float)))


def target_share(target: dict | None, cfg: dict) -> float:
    """Population share of an effect's target (A-GV6 prior): None = everyone."""
    if not target:
        return float(cfg.get("all_share", 1.0))
    gs = cfg.get("group_share", {})
    return min(1.0, sum(float(gs.get(v, 0.0)) for vals in target.values() for v in vals))


def delta_votes(entry: dict, policies: dict, cfg: dict) -> float:
    """ΔV_p (D5 4.2), a linearisation: sum over the policy's politics effects of approval x target share x vote_scale."""
    eff = (policies.get(entry.get("politics") or "") or {}).get("effects") or []
    return float(cfg.get("vote_scale", 1.0)) * sum(float(e.get("approval", 0.0)) * target_share(e.get("target"), cfg) for e in eff)


def urgency(entry: dict, ctx: dict, cfg: dict) -> float:
    """Crisis urgency 0..1 from named channels (D5 4.2): food stock, reserve cover, unrest."""
    c, dom = cfg["crisis"], entry.get("domain")
    u = 0.0
    food = ctx.get("food_stock_months")
    if food is not None and food < c["food_stock_months"] and dom in c["food_domains"]:
        u = max(u, (c["food_stock_months"] - food) / c["food_stock_months"])
    cover = ctx.get("reserve_cover_months")
    if cover is not None and cover < c["reserve_cover_months"] and dom in c["reserve_domains"]:
        u = max(u, (c["reserve_cover_months"] - cover) / c["reserve_cover_months"])
    unrest = ctx.get("unrest")
    if unrest is not None and unrest > c["unrest"] and dom in c["unrest_domains"]:
        u = max(u, min(1.0, (unrest - c["unrest"]) / max(1e-9, 1.0 - c["unrest"]) * 3.0))
    damage = ctx.get("disaster_damage")           # F-1: relief is an executive measure whose urgency is the damage
    if damage and entry.get("relief"):
        u = max(u, min(1.0, float(damage)))
    return min(1.0, u)


def utility(entry: dict, ctx: dict, w: dict, cfg: dict, policies: dict) -> tuple[float, dict]:
    """U(p) of D5 4.2 and its terms. ctx keys (all optional): s0 (status quo, dict on AXES), coalition (list of
    {pos, seat_share}), fiscal_room_lakh, food_stock_months, reserve_cover_months, unrest, disaster_damage,
    movements ({issue: strength}), relations ({country: weight}), partners ({party: seat_share}), allied_orgs (list of
    org ids), minister_trait ({domain: trait}), bias ({id: float})."""
    shift = _vec(entry.get("shift") or cfg.get("default_shift"))
    s0 = _vec(ctx.get("s0"))
    t = dict.fromkeys(TERMS, 0.0)
    for p in ctx.get("coalition") or []:
        x = np.asarray(p["pos"], float)
        t["ideo"] += float(p["seat_share"]) * (dist(x, s0) - dist(x, s0 + shift))
    t["vote"] = delta_votes(entry, policies, cfg)
    pol = policies.get(entry.get("politics") or "") or {}
    mv = ctx.get("movements") or {}
    t["press"] = sum(float(mv.get(i, 0.0)) for i in (pol.get("concedes") or []))
    t["crisis"] = urgency(entry, ctx, cfg)
    stances = entry.get("stances") or {}
    rel = ctx.get("relations") or {}
    t["for"] = sum(float(rel.get(k, 0.0)) * float(v) for k, v in (stances.get("foreign") or {}).items())
    room = max(float(ctx.get("fiscal_room_lakh") or 0.0), float(cfg["fiscal_room_floor_lakh"]))
    cost = entry.get("cost") or {}
    gain = float((ctx.get("revenue") or {}).get(entry.get("id"), 0.0))     # T-0068b: a tax step's yearly revenue is a negative cost
    t["cost"] = (float((cost.get("setup_lakh") or 0.0) + (cost.get("annual_lakh") or 0.0)) - gain) / room
    partners = ctx.get("partners") or {}
    t["veto"] = sum(float(share) * max(0.0, -float((stances.get("parties") or {}).get(k, 0.0)) - 0.5) for k, share in partners.items())
    orgs = stances.get("orgs") or {}
    t["ally"] = sum(max(0.0, -float(orgs.get(o, 0.0))) for o in ctx.get("allied_orgs") or [])
    t["lead"] = float((ctx.get("minister_trait") or {}).get(entry.get("domain"), 0.0))
    t["bias"] = float((ctx.get("bias") or {}).get(entry.get("id"), 0.0))
    pr = ctx.get("identity") or {}
    home = entry.get("division") or entry.get("siting")
    if home in pr and len(pr) > 1:     # A-GV18 (T-0074): a siting choice gains by the pressure it relieves at home and costs the others' grievance
        others = [v for d, v in pr.items() if d != home]
        t["ident"] = float(pr[home]) - sum(others) / len(others)
    t["base"] = float((cfg.get("base_appeal") or {}).get(entry.get("importance"), 0.0))      # A-GV16 (weak): momentum of an entry with no modelled effect
    return combine(t, w, cfg), {k: round(v, 6) for k, v in t.items()}


def combine(t: dict, w: dict, cfg: dict) -> float:
    """U from the terms (D5 4.2). Split from `utility` so that a calibration can re-weight cached terms. `cost_scale` (A-GV23) scales the cost term and
    `base_scale` (A-GV16) the base appeal; both are fitted at calibration (T-0068b item 4)."""
    return float(w["w_ideo"] * t["ideo"] + w["w_vote"] * t["vote"] + w["w_press"] * t["press"] + w["w_crisis"] * t["crisis"]
                 + w["w_for"] * t["for"] - float(cfg.get("cost_scale", 1.0)) * w["w_cost"] * t["cost"] - w["w_veto"] * t["veto"] - w["w_ally"] * t["ally"]
                 + w["w_lead"] * t["lead"] + t["bias"] + float(cfg.get("base_scale", 1.0)) * t["base"] + float(cfg.get("w_ident", 0.0)) * t["ident"])


def softmax(scores: list[float], temperature: float) -> list[float]:
    a = np.asarray(scores, float) / max(1e-9, temperature)
    a -= a.max()
    e = np.exp(a)
    return (e / e.sum()).tolist()


def choose(scored: list[tuple[str, float]], k: int, temperature: float, top_n: int, rng) -> list[dict]:
    """D5 4.2: a softmax over the top `top_n` by score, k picks without replacement. Each pick is logged with its
    probability at the moment of the draw and the top five alternatives with theirs."""
    pool = sorted(scored, key=lambda x: (-x[1], x[0]))[:top_n]
    picks = []
    for slot in range(min(k, len(pool))):
        probs = softmax([s for _, s in pool], temperature)
        order = sorted(range(len(pool)), key=lambda i: (-probs[i], pool[i][0]))
        i = int(rng.choice(len(pool), p=np.asarray(probs) / sum(probs)))
        picks.append({"id": pool[i][0], "score": round(pool[i][1], 6), "prob": round(probs[i], 6), "slot": slot,
                      "alternatives": [{"id": pool[j][0], "prob": round(probs[j], 6)} for j in order[:5] if j != i][:5]})
        pool.pop(i)
    return picks


def fork_flag(pick: dict, entry: dict, cfg: dict) -> dict | None:
    """D5 9 / D6 4: a major or critical choice is a fork when its probability is under the threshold or it contradicts a
    long-range direction; critical kinds always stop the run."""
    f = cfg["forks"]
    imp = entry.get("importance")
    if imp not in ("major", "critical"):
        return None
    reasons = []
    if pick["prob"] < f["top_prob_below"]:
        reasons.append(f"probability {pick['prob']:.2f} under {f['top_prob_below']}")
    dirs = f.get("long_range_directions") or []
    if entry.get("id") in dirs or entry.get("domain") in dirs:
        reasons.append("contradicts a long-range direction")
    stop = bool(f.get("critical_kinds_stop")) and imp == "critical"
    if stop:
        reasons.append("critical kind")
    if not reasons:
        return None
    return {"id": entry["id"], "importance": imp, "reasons": reasons, "stop": stop, "prob": pick["prob"]}


def ensemble_unstable(choices_by_seed: list[list[str]], below: float = 0.6) -> dict:
    """The ensemble fork test (D6 4): for each choice id, the share of seeds that made it; the choice is unstable when
    the modal outcome (chosen / not chosen) holds in fewer than `below` of the seeds. Returns {id: modal_share}."""
    n = len(choices_by_seed)
    ids = {i for c in choices_by_seed for i in c}
    out = {}
    for i in sorted(ids):
        share = sum(i in c for c in choices_by_seed) / n
        out[i] = max(share, 1 - share)
    return {i: round(s, 4) for i, s in out.items() if s < below}


# ---------------------------------------------------------------- the budget (D5 section 5)
def allocate(envelope_lakh: float, heads: dict, need: dict, priority: dict, step: float, diminishing: float,
             cut_cap: float, spend_weight: float = 1.0, save_weight: float = 0.0) -> dict:
    """Steps 3 of D5 5: split the discretionary envelope across heads by marginal utility, greedy in `step` lakh.
    heads {head: level_lakh}; need {head: need level}; priority {head: weight}. The gain of one more step in a head is
    priority x (level / need)^-diminishing x step. A negative envelope cuts the heads with the lowest gain per lakh,
    each by at most cut_cap of its level. The envelope is a choice (T-0068b item 5): with `save_weight` > 0 a step is spent only while
    spend_weight x gain >= save_weight x (spent + step) / envelope, i.e. while the value of the step in the head beats the value of saving the
    fiscal room, which rises with the share of the room already used (the fiscal-room term of U). Returns {head: delta_lakh}."""
    delta = dict.fromkeys(heads, 0.0)
    level = dict(heads)

    def gain(h):
        return float(priority.get(h, 1.0)) * (max(level[h], 1e-9) / max(float(need.get(h, level[h])), 1e-9)) ** (-diminishing)

    if envelope_lakh >= 0:
        n = int(envelope_lakh // step)
        for k in range(n):
            h = max(sorted(level), key=gain)
            if save_weight > 0 and spend_weight * gain(h) < save_weight * ((k + 1) * step) / envelope_lakh:
                break
            level[h] += step
            delta[h] += step
    else:
        n = int((-envelope_lakh) // step)
        cap = {h: cut_cap * heads[h] for h in heads}
        for _ in range(n):
            ok = [h for h in sorted(level) if -delta[h] + step <= cap[h] + 1e-9]
            if not ok:
                break
            h = min(ok, key=gain)
            level[h] -= step
            delta[h] -= step
    return {h: round(d, 6) for h, d in delta.items()}


def envelope(revenue_lakh: float, spending_lakh: float, gdp_lakh: float, deficit_gdp: float) -> float:
    """Steps 1-2 of D5 5: allowed deficit minus the projected deficit (positive = discretionary room)."""
    return deficit_gdp * gdp_lakh - (spending_lakh - revenue_lakh)


# ---------------------------------------------------------------- the agenda (T-0076 items 2 and 3, D5 4.2 and 6.1)
def issue_of(entry: dict, cfg: dict) -> str | None:
    """The issue an entry answers: the entry's own `issue`, else `salience.issue_of_domain[domain]` (A-GV26). None = ungated."""
    return entry.get("issue") or (cfg.get("salience", {}).get("issue_of_domain") or {}).get(entry.get("domain"))


def event_driven(entry: dict, cfg: dict) -> bool:
    """A disaster relief or a bank-failure measure has its own trigger (its `when` names an event channel), so salience does not gate it."""
    from ..catalogue import when_names
    ev = set(cfg.get("salience", {}).get("event_channels") or [])
    a = entry.get("available") or {}
    return bool(entry.get("relief")) or bool(a.get("when") and ev & set(when_names(a["when"])))


def salience_target(issue: str, inputs: dict, cfg: dict, answered: float) -> float:
    """The level the salience of `issue` is pulled towards (A-GV25, Kingdon's problem stream): a weighted sum of the issue's grievance, the
    strength of its movements, the community organisations' demands and its extra drivers, each over its norm and capped at 1, then capped at 1
    and cut by the share of the issue that in-force policies answer."""
    s = cfg["salience"]
    w = s["weights"]
    n = s["norms"]
    g = min(1.0, float(inputs.get("grievance", 0.0)) / float(n["grievance"]))
    m = min(1.0, float(inputs.get("movement", 0.0)) / float(n["movement"]))
    o = min(1.0, float(inputs.get("orgs", 0.0)) / float(n["orgs"]))
    x = min(1.0, float(inputs.get("extra", 0.0)))
    raw = float(w["grievance"]) * g + float(w["movement"]) * m + float(w["orgs"]) * o + float(w["extra"]) * x
    return min(1.0, raw) * (1.0 - min(float(s["answer_cap"]), max(0.0, answered)))


def salience_step(prev: float | None, target: float, cfg: dict) -> float:
    """One month of the stock: an exponential pull towards the target with time constant `salience.tau_months`; the first month starts at the target."""
    if prev is None:
        return float(target)
    return float(prev) + (float(target) - float(prev)) / float(cfg["salience"]["tau_months"])


def answered_share(adopted: list, issue: str, label: str, entries: dict, cfg: dict) -> float:
    """Share of an issue that policies adopted by this government in the last `answer_months` answer: the sum of their importance weights
    (A-GV27). `adopted` is [(entry id, adoption label)]."""
    s = cfg["salience"]
    now = int(label[:4]) * 12 + int(label[5:])
    tot = 0.0
    for i, at in adopted:
        e = entries.get(i) or {}
        if issue_of(e, cfg) != issue or e.get("origin") == "canon":
            continue
        if now - (int(at[:4]) * 12 + int(at[5:])) <= int(s["answer_months"]):
            tot += float(s["answer_weight"].get(e.get("importance"), 0.0))
    return tot


def in_pool(entry: dict, salience: dict, platform: set, cfg: dict) -> bool:
    """An entry joins the agenda pool when its issue's salience is over the threshold, or it is a platform item of the governing party,
    or it is event-driven; an entry with no issue is ungated (A-GV25)."""
    if entry.get("id") in platform or event_driven(entry, cfg):
        return True
    iss = issue_of(entry, cfg)
    if iss is None:
        return True
    return float(salience.get(iss, 0.0)) >= float(cfg["salience"]["threshold"])
