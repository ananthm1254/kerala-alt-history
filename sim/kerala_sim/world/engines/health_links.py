"""K7 health links (sim/design/D41 section 3A): poverty, staffing, sanitation and medical research into health's other-causes mortality.
A factor by division and age band that health multiplies into health.mort_mult; every term is exactly 1 in its switch's first live month
(A-HL-0, the opening captured then). Assumptions A-HL-1..4 (sim/ENGINES.md). Not built: HL05 (demography's IMR indicator)."""
from __future__ import annotations

import numpy as np

from ... import paths, yamlcache
from ..levers import overlay

FILE = paths.SIM / "params" / "health_links.yaml"
BAND_GROUP = ("child", "child", "adult", "adult", "old")      # health's bands 0-5, 5-15, 15-45, 45-60, 60+


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "health_links", label)
    return p


def live(p: dict, name: str, label: str) -> bool:
    return int(label[:4]) >= int(float(((p.get("links") or {}).get(name) or {}).get("live_from", 9999)))


def _staff_ratio(world) -> float | None:
    try:
        py = world.get("payroll.year", "health")
    except Exception:
        return None
    c = (py or {}).get("cadres") or {}
    posts = sum(float((c.get(k) or {}).get("posts", 0.0) or 0.0) for k in ("hospital_staff", "dispensary_staff"))
    filled = sum(float((c.get(k) or {}).get("filled", 0.0) or 0.0) for k in ("hospital_staff", "dispensary_staff"))
    return filled / posts if posts > 0 else None


def factor(world, label: str, opens: dict, san: np.ndarray, elasticity: float, n_bands: int) -> tuple[np.ndarray, dict]:
    """The (D, B) factor and its parts. `opens` holds each term's opening value and is updated in place (saved by health)."""
    p = par(world, label)
    D = len(san)
    f = np.ones((D, n_bands))
    info = {}
    lag = getattr(world, "lag", {}) or {}
    if live(p, "poverty", label):
        dep = (lag.get("households.month") or {}).get("deprived_by_division_pct")
        if dep is not None:
            dep = [float(x) for x in dep]
            opens.setdefault("poverty", dep)
            w = np.array([float(p["poverty"]["band_w"][BAND_GROUP[min(b, 4)]]) for b in range(n_bands)])
            term = np.array([1.0 + float(p["poverty"]["k_pov"]) * (dep[d] - opens["poverty"][d]) / 100.0 for d in range(D)])
            f *= 1.0 + (term[:, None] - 1.0) * w[None, :]
            info["deprived_mort_term"] = round(float(term.mean()), 6)
    if live(p, "staffing", label):
        s = _staff_ratio(world)
        if s is not None:
            opens.setdefault("staffing", s)
            t = (s / max(opens["staffing"], 1e-9)) ** (-float(p["staffing"]["theta"]) * float(elasticity))
            f *= t
            info["staffing_ratio"] = round(s, 5)
    if live(p, "sanitation", label):
        opens.setdefault("sanitation", [float(x) for x in san])
        t = np.array([max(0.1, 1.0 - float(p["sanitation"]["k_san"]) * (float(san[d]) - opens["sanitation"][d])) for d in range(D)])
        f *= t[:, None]
        info["sanitation_term"] = round(float(t.mean()), 6)
    if live(p, "research", label):
        lz = float(((lag.get("research.year") or {}).get("lnZ") or {}).get(p["research"]["field"], 0.0) or 0.0)
        opens.setdefault("research", lz)
        t = float(np.exp(-float(p["research"]["k_res"]) * (lz - opens["research"])))
        f *= t
        info["research_term"] = round(t, 6)
    return f, info
