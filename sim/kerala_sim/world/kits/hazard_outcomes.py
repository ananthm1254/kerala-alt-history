"""K1 outcome sub-models (A-HZo, A-CMo), copied verbatim from sim/periods/y1947_1948_canon.py (which stays as it is,
so the canon scripts still reproduce). Any change here must keep test_hazard's replay tests passing."""
from __future__ import annotations

import numpy as np


def _pick(rng, w: dict):
    ks = list(w); p = np.array([w[k] for k in ks], float); p /= p.sum()
    return ks[int(rng.choice(len(ks), p=p))]


def _logn(rng, med, p90):
    return float(med * np.exp(np.log(p90 / med) / 1.2816 * rng.standard_normal()))


def outcome(key: str, rng, y: int, m: int) -> dict:
    """Size, place and result of a hazard that fired (A-HZo, A-CMo; weak, set by analogy with Kerala and Madras
    incidents of the 1940s)."""
    day = int(rng.integers(15 if (y, m) == (1947, 8) else 1, 29))     # August 1947 starts on independence day
    if key == "strike":
        sec = _pick(rng, {"coir (Alappuzha)": 0.35, "cashew (Kollam)": 0.30, "plantations (the high ranges)": 0.15,
                          "state transport": 0.10, "textile mills (Thrissur and Kollam)": 0.10})
        return {"day": day, "sector": sec, "workers": int(round(_logn(rng, 15000, 50000), -2)), "days": max(3, int(_logn(rng, 12, 35))),
                "result": _pick(rng, {"settled with a wage rise": 0.55, "compromise through the labour office": 0.30,
                                      "called off without gains": 0.15}),
                "wage_rise_pct": round(_logn(rng, 12, 25), 1)}
    if key in ("communal_minor", "communal_deadly"):
        place = _pick(rng, {"Kozhikode": 0.25, "Tellicherry": 0.2, "Manjeri": 0.15, "Ponnani": 0.1, "Kannur": 0.1,
                            "Kasaragod": 0.1, "Mangalore": 0.1})
        cause = _pick(rng, {"a procession past a mosque": 0.35, "a dispute over a temple festival": 0.25,
                            "rumours from the north": 0.25, "a market quarrel": 0.15})
        d = {"day": day, "place": place, "cause": cause, "arrests": int(_logn(rng, 40, 150))}
        if key == "communal_deadly":
            dead = max(1, int(round(_logn(rng, 4, 15))))
            d.update(dead=dead, injured=int(dead * _logn(rng, 5, 10)), curfew_days=max(2, int(_logn(rng, 4, 10))))
        else:
            d.update(injured=int(_logn(rng, 8, 30)))
        return d
    if key == "epidemic":
        wet = m in (6, 7, 8, 11, 12)
        kind = _pick(rng, {"cholera": 0.5 if wet else 0.3, "smallpox": 0.3 if wet else 0.6, "plague (Canara)": 0.1})
        div = "Canara" if "plague" in kind else _pick(rng, {"Travancore": 0.35, "Cochin": 0.15, "Malabar": 0.4, "Canara": 0.1})
        return {"day": day, "disease": kind, "division": div, "deaths": max(100, int(round(_logn(rng, 250, 1200), -1)))}
    if key == "jenmi":
        return {"day": day, "kind": _pick(rng, {"a mass protest and hartal by landholders": 0.7, "riots against tenants": 0.3}),
                "place": _pick(rng, {"Kozhikode and Ernad taluks": 0.4, "Palakkad and Walluvanad": 0.35, "Ponnani": 0.25}),
                "dead": int(rng.random() < 0.3) * max(1, int(_logn(rng, 2, 6)))}
    if key == "firing":
        return {"day": day, "dead": max(1, int(round(_logn(rng, 3, 10)))), "place": _pick(rng, {"Alappuzha": 0.4, "Kollam": 0.3, "Malabar": 0.3})}
    if key == "land_clash":
        return {"day": day, "place": _pick(rng, {"Chirakkal": 0.3, "Kurumbranad": 0.25, "Ernad": 0.25, "Walluvanad": 0.2}),
                "injured": int(_logn(rng, 10, 40)), "dead": int(rng.random() < 0.25)}
    if key == "tamil":
        return {"day": day, "place": _pick(rng, {"Nagercoil": 0.4, "Thuckalay": 0.3, "the high ranges (Devikulam)": 0.3}),
                "kind": _pick(rng, {"a hartal and march": 0.75, "a clash with police": 0.25})}
    if key == "kannada":
        return {"day": day, "place": _pick(rng, {"Mangalore": 0.5, "Kasaragod": 0.3, "Puttur": 0.2})}
    if key == "landslide":
        return {"day": day, "place": _pick(rng, {"the high ranges": 0.4, "Wayanad": 0.3, "the Ghats east of Kozhikode": 0.3}),
                "dead": int(_logn(rng, 6, 30))}
    if key == "cyclone":
        return {"day": day, "dead": int(_logn(rng, 10, 60))}
    if key == "bank":
        return {"day": day, "kind": _pick(rng, {"a run, met by the Reserve Bank": 0.7, "a failure": 0.3})}
    return {"day": day}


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
