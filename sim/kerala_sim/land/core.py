"""K1 land and tenure: the pure model (sim/design/D26-land-tenure.md). No World access here; world/engines/land.py feeds it.

Grid: division (D=5) x settlement (U=3) x community (C=5), the households engine's cells. Flows are expected values (no draws), so the
engine uses no random stream and a shadow run cannot move any other engine's draws.

State (acres unless noted):
  own_op   (D,U,C)    land the owner class operates itself
  lease_out(D,U,C)    land owner cells let out (the lessors' side)
  lease_in (D,U,C,2)  land tenant cells hold, [protected, at will]  (sum rule: lease_in.sum over (U,C,·) = lease_out.sum over (U,C) per division)
  ten_hh   (D,U,C,2)  tenant households, [protected, at will]
  own_hh   (D,U,C)    owner households
  kudi     (D,U,C,2)  kudikidappukar households, [protected, owning their plot]
  cases    {filed, pending, decided} cumulative and pending tribunal cases
  price    (D,) index (opening 100) and rs_acre (D,)
"""
from __future__ import annotations

import math

import numpy as np

D, U, C = 5, 3, 5
PROT, WILL = 0, 1


def _v(d: dict, order) -> np.ndarray:
    return np.array([float(d.get(k, 0.0)) for k in order])


def opening(hh: np.ndarray, p: dict, communities: list[str], settlements: list[str], divisions: list[str]) -> dict:
    """The 1 January opening from households by cell and class (D,U,C,K with K = owner, tenant, labourer, ...), A-LD-1..9."""
    own = hh[..., 0] * _v(p["settlement_land"], settlements)[None, :, None]
    ten = hh[..., 1] * _v(p["settlement_land"], settlements)[None, :, None]
    lab = hh[..., 2]
    avg = _v(p["avg_holding_acres"], divisions)
    ls = _v(p["leased_share"], divisions)
    prot = _v(p["protected_share"], divisions)
    lw = _v(p["lessor_weight"], communities)
    area = (own + ten).sum(axis=(1, 2)) * avg                         # (D,) operated area
    leased = area * ls
    own_op = np.zeros((D, U, C))
    lease_out = np.zeros((D, U, C))
    lease_in = np.zeros((D, U, C, 2))
    for d in range(D):
        if own[d].sum() > 0:
            own_op[d] = (area[d] - leased[d]) * own[d] / own[d].sum()
            w = own[d] * lw[None, :]
            lease_out[d] = leased[d] * w / max(w.sum(), 1e-12)
        if ten[d].sum() > 0:
            li = leased[d] * ten[d] / ten[d].sum()
            lease_in[d, ..., PROT] = li * prot[d]
            lease_in[d, ..., WILL] = li * (1 - prot[d])
    ten_hh = np.stack([ten * prot[:, None, None], ten * (1 - prot[:, None, None])], axis=-1)
    kudi = np.stack([lab * float(p["kudikidappu_share_of_labourers"]), np.zeros_like(lab)], axis=-1)
    return {"own_op": own_op, "lease_out": lease_out, "lease_in": lease_in, "ten_hh": ten_hh, "own_hh": own.copy(), "kudi": kudi,
            "cases": {"filed": 0.0, "pending": 0.0, "decided": 0.0, "decided_month": 0.0},
            "price_index": np.full(D, 100.0), "rs_acre": np.zeros(D), "fair_rs_acre": np.zeros(D), "rent_pa0": None, "sav0": None,
            "secure0": None, "surplus": {"potential": 0.0, "declared": 0.0, "queue": [], "taken": 0.0, "assigned_hh": 0.0},
            "bill_since": None, "ceiling_from": None, "vested": False, "paid": {"purchase_lakh": 0.0, "compensation_lakh": 0.0}}


def size_bins(owned: float, households: float, p: dict) -> tuple[np.ndarray, np.ndarray]:
    """(households, acres) by size bin for a division's owners (A-LD-6)."""
    return np.asarray(p["bin_household_share"], float) * households, np.asarray(p["bin_area_share"], float) * owned


def fair_share_of_surplus(p: dict, divisions: list[str]) -> np.ndarray:
    """(D,) the fair rent as a share of the cells' gross surplus (A-LD-10, A-LD-11)."""
    fr, wet = p["fair_rent"], _v(p["wet_share"], divisions)
    return (wet * float(fr["wet"]) + (1 - wet) * float(fr["dry"])) / float(p["surplus_to_gross"])


def compliance(p: dict, st: dict, org: float) -> float:
    c = p["compliance"]
    ca = st["cases"]
    reach = ca["decided"] / ca["filed"] if ca["filed"] > 0 else 0.0
    return float(min(float(c["max"]), float(c["base"]) + float(c["k_tribunal"]) * reach + float(c["k_org"]) * org))


def rent_share(st: dict, p: dict, customary: np.ndarray, org: float, divisions: list[str]) -> np.ndarray:
    """(D,U,C) the share of a tenant cell's gross surplus paid as rent: customary on land at will; on protected land the fair rent where
    one is in force, with compliance; nothing on vested land."""
    fair = fair_share_of_surplus(p, divisions)
    inforce = _v(p["fair_rent"]["in_force"], divisions)
    comp = compliance(p, st, org)
    prot_rate = np.where(inforce > 0, comp * np.minimum(fair, customary) + (1 - comp) * customary, customary)     # (D,)
    if st["vested"]:
        prot_rate = np.zeros(D)
    li = st["lease_in"]
    tot = li.sum(-1)
    w_prot = np.where(tot > 0, li[..., PROT] / np.maximum(tot, 1e-12), 0.0)
    return w_prot * prot_rate[:, None, None] + (1 - w_prot) * customary[:, None, None]


def calibrate_customary(st: dict, p: dict, target: np.ndarray, org: float, divisions: list[str]) -> np.ndarray:
    """A-LD-36: the customary rent share by division that makes the opening's blended rent (rent_share, weighted by leased acres) equal
    `target` (households' rent_share, which already holds the canon acts' effect). Where a fair rent is in force and binds,
    blended = c - w x comp x (c - fair), so c = (target - w x comp x fair) / (1 - w x comp); kept at or above the fair rent."""
    fair = fair_share_of_surplus(p, divisions)
    inforce = _v(p["fair_rent"]["in_force"], divisions)
    comp = compliance(p, st, org)
    li = st["lease_in"].sum(axis=(1, 2))
    w = np.where(li.sum(-1) > 0, li[:, PROT] / np.maximum(li.sum(-1), 1e-12), 0.0)
    target = np.asarray(target, float)
    c = np.where(inforce > 0, (target - w * comp * fair) / np.maximum(1 - w * comp, 1e-9), target)
    return np.where((inforce > 0) & (c < fair), target, c)


def evasion(p: dict, lead_months: float) -> float:
    e = p["evasion"]
    if int(float(e.get("use_fixed", 0))):
        return float(e["share"])
    boards = float(p["boards"]["active"])
    return float(e["e_max"]) * (1 - math.exp(-max(lead_months, 0.0) / float(e["tau_months"]))) * (1 - float(e["k_boards"]) * boards)


def ceiling_cap(p: dict) -> float:
    c = p["ceiling"]
    caps = [float(c.get(k) or 0) for k in ("cap_acres", "family_std_acres")]
    caps = [x for x in caps if x > 0]
    return min(caps) if caps else 0.0


def potential_surplus(st: dict, p: dict, cap: float) -> np.ndarray:
    """(D,) acres above the ceiling in the owners' size bins, less exempt land (A-LD-22)."""
    out = np.zeros(D)
    if cap <= 0:
        return out
    owned = (st["own_op"] + st["lease_out"]).sum(axis=(1, 2))
    for d in range(D):
        hh, ac = size_bins(owned[d], st["own_hh"][d].sum(), p)
        mean = np.where(hh > 0, ac / np.maximum(hh, 1e-12), 0.0)
        out[d] = float((np.maximum(mean - cap, 0.0) * hh).sum())
    ex = float(p["ceiling"]["exempt_share"]) if int(float(p["ceiling"]["exemptions_plantations_trusts"])) else 0.0
    return out * (1 - ex)


def month(st: dict, p: dict, inp: dict, divisions: list[str]) -> dict:
    """One month. `inp`: customary (D,), org (float), bill_pending (bool), label (str), tenant_surplus (D,U,C) Rs lakh a month (None
    before households publish it), saving_growth (float), capacity (cases a month). Mutates `st`; returns the month's flows."""
    label = inp["label"]
    f = {"evicted_hh": np.zeros((D, U, C)), "purchased_hh": np.zeros((D, U, C)), "assigned_hh": np.zeros((D, U, C)),
         "hut_bought_hh": 0.0, "compensation_lakh": 0.0, "purchase_lakh": 0.0, "hutment_state_lakh": 0.0, "evicted_acres": 0.0, "purchased_acres": 0.0, "surplus_taken_acres": 0.0, "events": []}
    org = float(inp.get("org", 0.0))
    # ---- rent
    rs = rent_share(st, p, inp["customary"], org, divisions)
    f["rent_share"] = rs
    # ---- evictions (L1)
    ev = p["eviction"]
    stay = int(float(ev["stay"]))
    rise = float(inp.get("price_rise_12m", 0.0))
    mult = (1 + float(ev["k_price"]) * max(rise, 0.0)) * (1 + float(ev["k_bill"]) * float(bool(inp.get("bill_pending"))))
    h_will = 0.0 if stay else 1 - (1 - float(ev["at_will_rate"]) * mult) ** (1 / 12)
    h_prot = 1 - (1 - float(ev["protected_rate"])) ** (1 / 12)
    for k, h in ((WILL, h_will), (PROT, h_prot)):
        hh = st["ten_hh"][..., k] * h
        ac = st["lease_in"][..., k] * h
        st["ten_hh"][..., k] -= hh
        st["lease_in"][..., k] -= ac
        f["evicted_hh"] += hh
        f["evicted_acres"] += float(ac.sum())
        _return_to_lessors(st, ac.sum(axis=(1, 2)), to_owner_op=True)
    # ---- the purchase right and vesting (L2)
    mult_fr = float(p["tenant"]["purchase_multiple_of_fair_rent"])
    vest = int(float(p["vesting"]["landlord_rights_to_state"]))
    if vest and not st["vested"]:
        st["vested"] = True
        f["events"].append({"kind": "vesting", "text": "landlords' rights in tenanted land vest in the state"})
    ca = st["cases"]
    if mult_fr > 0 or st["vested"]:
        a = float(p["tenant"]["apply_rate"]) * (1 + float(p["tenant"]["k_org"]) * org)
        eligible = max(float(st["ten_hh"][..., PROT].sum()) - ca["pending"], 0.0)
        new = eligible * min(a, 1.0)
        ca["filed"] += new
        ca["pending"] += new
    dec = min(ca["pending"], float(inp.get("capacity", p["tribunals"]["capacity_cases_month"])))
    ca["pending"] -= dec
    ca["decided"] += dec
    ca["decided_month"] = dec
    if dec > 0:
        tot = float(st["ten_hh"][..., PROT].sum())
        share = dec / tot if tot > 0 else 0.0
        hh = st["ten_hh"][..., PROT] * share
        ac = st["lease_in"][..., PROT] * share
        st["ten_hh"][..., PROT] -= hh
        st["lease_in"][..., PROT] -= ac
        st["own_hh"] += hh
        st["own_op"] += ac
        _return_to_lessors(st, ac.sum(axis=(1, 2)), to_owner_op=False)
        f["purchased_hh"] = hh
        f["purchased_acres"] = float(ac.sum())
    # ---- ceilings (L3)
    cap = ceiling_cap(p)
    su = st["surplus"]
    if cap > 0 and st["ceiling_from"] is None:
        st["ceiling_from"] = label
        lead = _months(st["bill_since"], label) if st["bill_since"] else float(p["ceiling"]["lead_default_months"])
        pot = potential_surplus(st, p, cap)
        e = evasion(p, lead)
        decl = pot * (1 - e)
        su.update(potential=float(pot.sum()), declared=float(decl.sum()), evasion=e, lead_months=lead)
        su["queue"].append({"due": _add(label, int(float(p["ceiling"]["surplus_lag_months"]))), "acres": decl.tolist()})
        f["events"].append({"kind": "ceiling", "text": f"a ceiling of {cap:g} acres acts: {pot.sum():,.0f} acres above it, "
                                                         f"{decl.sum():,.0f} declared (evasion {e:.0%})"})
    keep = []
    for q in su["queue"]:
        if q["due"] <= label:
            acres = np.asarray(q["acres"], float)
            n = acres / float(p["ceiling"]["assign_acres"])
            for d in range(D):
                take = min(acres[d], float(st["own_op"][d].sum()))
                if take > 0:
                    st["own_op"][d] -= take * st["own_op"][d] / max(st["own_op"][d].sum(), 1e-12)
                lab = st["kudi"][d].sum(-1)
                if lab.sum() > 0 and n[d] > 0:
                    w = lab / lab.sum()
                    f["assigned_hh"][d] += n[d] * w
                    st["own_hh"][d] += n[d] * w
                    st["own_op"][d] += take * w
            su["taken"] += float(acres.sum())
            su["assigned_hh"] += float(n.sum())
            f["surplus_taken_acres"] += float(acres.sum())
        else:
            keep.append(q)
    su["queue"] = keep
    # ---- homesteads
    hs = float(p["hutment"]["purchase_share_of_market_value"])
    if hs > 0:
        buy = st["kudi"][..., 0] * float(p["hutment"]["apply_rate"])
        st["kudi"][..., 0] -= buy
        st["kudi"][..., 1] += buy
        f["hut_bought_hh"] = float(buy.sum())
    # ---- the land price (L4)
    ts = inp.get("tenant_surplus")
    if ts is not None:
        ts = np.asarray(ts, float)
        ring = st.setdefault("rent_ring", [])                                          # monthly rent and surplus by division, Rs lakh
        ring.append([(ts * rs).sum(axis=(1, 2)).tolist(), ts.sum(axis=(1, 2)).tolist()])
        del ring[:-12]
        n = len(ring)
        rent_lakh = np.sum([r[0] for r in ring], axis=0) * 12.0 / n                    # (D,) Rs lakh a year, trailing (seasons average out at 12)
        surp_lakh = np.sum([r[1] for r in ring], axis=0) * 12.0 / n
        leased = st["lease_in"].sum(axis=(1, 2, 3))
        rent_pa = np.where(leased > 0, rent_lakh * 1e5 / np.maximum(leased, 1e-9), 0.0)  # Rs an acre a year
        if st["rent_pa0"] is None and n == 12:
            st["rent_pa0"] = rent_pa.tolist()                                          # the base: the first full year's rent
        r0 = np.asarray(st["rent_pa0"], float) if st["rent_pa0"] is not None else rent_pa
        sav = float(inp.get("saving_growth", 0.0))
        target = 100.0 * np.where(r0 > 0, rent_pa / np.maximum(r0, 1e-9), 1.0) * (1 + float(p["price"]["k_saving"]) * sav)
        if inp.get("bill_pending") or mult_fr > 0:
            target *= 1 - float(p["price"]["reform_discount"])
        a = float(p["price"]["adjust"])
        st["price_index"] = (1 - a) * np.asarray(st["price_index"], float) + a * target
        st["rs_acre"] = r0 / float(p["price"]["discount_rate"]) * np.asarray(st["price_index"]) / 100.0
        surplus_acre = np.where(leased > 0, surp_lakh * 1e5 / np.maximum(leased, 1e-9), 0.0)
        st["fair_rs_acre"] = surplus_acre * fair_share_of_surplus(p, divisions)
        f["rent_lakh_year"] = rent_lakh
    # ---- payments (L2): instalments of purchases, the state's compensation under vesting
    fr_acre = np.asarray(st.get("fair_rs_acre", np.zeros(D)), float)
    if f["purchased_acres"] > 0:
        per_d = f["purchased_hh"].sum(axis=(1, 2)) / max(f["purchased_hh"].sum(), 1e-12) * f["purchased_acres"]
        value = float((per_d * fr_acre).sum()) / 1e5
        if st["vested"]:
            f["compensation_lakh"] = value * float(p["vesting"]["compensation_multiple"])
            st["paid"]["compensation_lakh"] += f["compensation_lakh"]
        else:
            f["purchase_lakh"] = value * mult_fr
            st["paid"]["purchase_lakh"] += f["purchase_lakh"]
    if f["hut_bought_hh"] > 0:                       # the state pays the rest of the plot's market value (A-LD-26)
        f["hutment_state_lakh"] = f["hut_bought_hh"] * float(p["hutment"]["plot_acres"]) * float(np.mean(st["rs_acre"])) * (1 - hs) / 1e5
    return f


def _return_to_lessors(st: dict, acres_by_div: np.ndarray, to_owner_op: bool) -> None:
    """Land leaving a tenancy leaves the lessors' leased-out land; with `to_owner_op` it goes back to them as owner-operated (an eviction),
    otherwise it has passed to the tenant (a purchase), so the lessors' owned land falls."""
    for d in range(D):
        lo = st["lease_out"][d]
        if lo.sum() <= 0 or acres_by_div[d] <= 0:
            continue
        take = lo * min(acres_by_div[d] / lo.sum(), 1.0)
        st["lease_out"][d] -= take
        if to_owner_op:
            st["own_op"][d] += take


def sum_gap(st: dict) -> float:
    """Tenants' land minus the lessors' leased-out land (the D26 sum rule), acres."""
    return float(st["lease_in"].sum() - st["lease_out"].sum())


def secure_share(st: dict) -> float:
    """Share of farm land operated under secure tenure (owner-operated or protected)."""
    tot = st["own_op"].sum() + st["lease_in"].sum()
    return float((st["own_op"].sum() + st["lease_in"][..., PROT].sum()) / tot) if tot > 0 else 0.0


def _months(a: str, b: str) -> float:
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def _add(label: str, n: int) -> str:
    y, m = int(label[:4]), int(label[5:7]) - 1 + n
    return f"{y + m // 12:04d}-{m % 12 + 1:02d}"
