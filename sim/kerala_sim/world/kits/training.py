"""T-0125 step 5 (B3, A-SK1..A-SK4): the skills stock of modern manufacturing. Pure functions; the development engine calls `step` each month from `from`.
Fellows go abroad (about 100 a year with the Colombo Plan, the menu fact colombo_fellows_1957) and return after `fellow_return_months`; the two training institutes
(Kalamassery and Quilon, from 1958) turn out `institute_trainees_pa` a year, fewer without a foreign partner (fact training_partner_1957). The stock of skilled people decays
(`decay_pa`) and raises modern-manufacturing output by `cap` x S / (S + half), a capped, lagged TFP gain (weak). Nothing acts before `from`."""
from __future__ import annotations

from functools import lru_cache

import yaml

from ... import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "training.yaml"


@lru_cache(maxsize=1)
def cfg() -> dict:
    return yamlcache.load(PATH)


def _add_months(label: str, n: int) -> str:
    t = int(label[:4]) * 12 + int(label[5:7]) - 1 + n
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def new_state() -> dict:
    return {"stock": 0.0, "pipeline": [], "abroad": 0.0, "trained": 0.0}


def step(sk: dict | None, label: str, facts: dict | None, c: dict | None = None) -> tuple[dict, dict]:
    """(new skills state, {"skills_stock", "skills_tfp", "fellows_abroad"}). The state is not changed in place."""
    c = c or cfg()
    sk = {**new_state(), **(sk or {})}
    sk["pipeline"] = [list(x) for x in sk["pipeline"]]
    if label < str(c["from"]):
        return sk, {"skills_stock": 0.0, "skills_tfp": 0.0, "fellows_abroad": 0.0}
    facts = facts or {}
    fellows_pa = float(c["fellows_pa"].get(facts.get("colombo_fellows_1957"), c["fellows_pa"]["default"]))
    pf = float(c["partner_factor"].get(facts.get("training_partner_1957"), c["partner_factor"]["default"]))
    out_fellows = fellows_pa / 12.0
    out_inst = float(c["institute_trainees_pa"]) * pf / 12.0
    due = [x for x in sk["pipeline"] if x[0] <= label]
    sk["pipeline"] = [x for x in sk["pipeline"] if x[0] > label]
    back = sum(x[1] for x in due)
    sk["pipeline"].append([_add_months(label, int(c["fellow_return_months"])), out_fellows * float(c["fellow_skill"])])
    sk["pipeline"].append([_add_months(label, int(c["institute_months"])), out_inst * float(c["trainee_skill"])])
    sk["abroad"] = out_fellows * float(c["fellow_return_months"])          # fellows abroad at any time: a year's intake over the course
    sk["stock"] = sk["stock"] * (1.0 - float(c["decay_pa"]) / 12.0) + back
    tfp = float(c["cap"]) * sk["stock"] / (sk["stock"] + float(c["half_stock"])) if sk["stock"] > 0 else 0.0
    return sk, {"skills_stock": round(sk["stock"], 2), "skills_tfp": round(tfp, 6), "fellows_abroad": round(sk["abroad"], 1)}
