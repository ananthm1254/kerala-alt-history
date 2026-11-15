"""Build sim/data/local_bodies/bodies_1961.csv, the local bodies of 1961 (D19, T-0127 step 1, A-LBD-1..A-LBD-3).

One row per body (panchayat, municipality, corporation), tagged to a taluk with its share of the taluk's people. A body does not hold a
population of its own: it holds shares of the taluk's settlement classes (rural, town, city) in demography.N, so a body's people are
``N[taluk, class] x share`` and the bodies of a taluk add back to it exactly, whatever demography does next.

Inputs
  * the 76 taluks (data/politics/geography/taluks_base.csv) and the real 1961 taluk people (data/manual/taluk_pop_1951_1971.csv);
  * the taluks' class shares: demography.N of the approved 1956 World (the class split is demography's own, not the 1951 town list);
  * the 1951 town list (data/manual/towns_1951.csv) with demography_v2.yaml `towns_to_taluk`: which town lies in which taluk;
  * research/real/census-taluks-1951-1961.md Part B: the 1961 panchayat count per district, the 28 municipal towns of the Kerala
    districts, Mangalore (1961 pop 142,231) and Udipi (24,592).

Rules
  * Towns. Every 1951 town row becomes a body in its taluk, weighted by its 1951 people inside the taluk's class (cities in the city
    class, other towns in the town class). A municipality of the 1961 lists (or of the 1951 list in Kanyakumari and Shenkottai, which
    are inside the Kingdom) is a `municipality`; Trivandrum is the `corporation`; any other town is a town `panchayat`. A taluk with
    class people but no town row gets one generic town-area body; City-class people in a taluk with no city go to its town bodies by their weights.
  * Panchayats. The 1961 count per district is split into the town panchayats above and the rural ones, which are spread over the
    district's taluks by rural people (largest remainder, at least one per taluk). Kanyakumari and Shenkottai have no 1961 count: the
    mean rural people per rural panchayat of the counted districts gives theirs (estimated). Sizes inside a taluk are lognormal
    (sigma 0.35, seeded), names are the taluk name plus a number: all `estimated`. In the CSV `estimated` is yes (generated), size (a real name and kind, size from demography's class people and the 1951
    town weights; Mangalore and Udipi also carry the real 1961 count in `pop_1961_real`).

Usage:  python tools/build_local_bodies.py [--check]    (from sim/, PYTHONPATH=.)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kerala_sim import paths, yamlcache                                  # noqa: E402
from kerala_sim.world.engines import demography as dm                    # noqa: E402

OUT = ROOT / "data" / "local_bodies" / "bodies_1961.csv"
N_SOURCE = paths.RUNS / "world-1956-01_1956-12-steer-s1956" / "world_approved" / "demography" / "demography_N.npz"
SEED = 19610301

# 1961 districts (District Census Handbooks, research Part B) -> taluks (by 2011 name, as in taluks_base.csv) and panchayat count.
# The taluk to district assignment of the 1961 districts is estimated where the 1961 boundaries are not in hand (Mallappally, Ranni,
# Kozhenchery, Adoor; Wayanad's three taluks; Kasaragod and Hosdurg with Cannanore).
DISTRICTS = {
    "Trivandrum": (70, "real", ["Chirayinkeezhu", "Nedumangad", "Thiruvananthapuram", "Neyyattinkara"]),
    "Quilon": (87, "real", ["Karunagappally", "Kunnathur", "Pathanapuram", "Kottarakkara", "Kollam", "Adoor", "Kozhenchery", "Ranni"]),
    "Alleppey": (93, "real", ["Cherthala", "Ambalappuzha", "Kuttanad", "Karthikappally", "Chengannur", "Mavelikkara", "Thiruvalla",
                              "Mallappally"]),
    "Kottayam": (76, "real", ["Meenachil", "Vaikom", "Kottayam", "Changanassery", "Kanjirappally", "Thodupuzha", "Udumbanchola",
                              "Peerumade", "Devikulam"]),
    "Ernakulam": (94, "estimated", ["Kochi", "Kanayannur", "Aluva", "Paravur", "Kunnathunad", "Muvattupuzha", "Kothamangalam"]),
    "Trichur": (78, "real", ["Thrissur", "Talappilly", "Kodungallur", "Mukundapuram", "Chavakkad"]),
    "Palghat": (112, "real", ["Chittur", "Palakkad", "Ottappalam", "Mannarkad", "Alathur"]),
    "Kozhikode": (85, "approx", ["Vadakara", "Quilandy", "Kozhikode", "Ernad", "Nilambur", "Perinthalmanna", "Tirur", "Tirurangadi",
                                 "Ponnani", "Sulthanbathery", "Vythiri"]),
    "Cannanore": (197, "real", ["Kasaragod", "Hosdurg", "Taliparamba", "Kannur", "Thalassery", "Mananthavady"]),
    "South Kanara": (392, "real", ["Kundapura", "Udupi", "Karkal", "Mangalore", "Bantval", "Beltangadi", "Puttur", "Sulya"]),
    "Kanyakumari-Shenkottai": (None, "estimated", ["Shenkottai", "Vilavancode", "Kalkulam", "Thovala", "Agastheeswaram"]),
}

# The 28 municipal towns of the Kerala districts in 1961 (research Part B), as spelled in towns_1951.csv;
# Perumbavoor is spelled Perumpavur there. Plus Mangalore and Udipi (S. Kanara) and the 1951 municipalities of the
# Kanyakumari and Shenkottai taluks (real 1951 status, estimated for 1961).
MUNI_1961 = {"Attingal", "Neyyattinkara", "Quilon", "Alleppey", "Kayamkulam", "Mavelikkara", "Sherthalla", "Thiruvalla", "Changanachery",
             "Kottayam", "Palai", "Vaikom", "Alwaye", "Fort Cochin", "Mattancheri", "Ernakulam", "Muvattupuzha", "Parur",
             "Irinjalakkuda", "Kunnamkulam", "Trichur", "Chittur-Thathamangalam", "Palghat", "Badagara", "Kozhikode", "Cannanore",
             "Tellicherry", "Perumpavur"}
MUNI_OTHER = {"Mangalore", "Udipi", "Nagercoil", "Colachel", "Padmanabhapuram", "Kuzhithura", "Shenkotta"}
CORPORATION = {"Trivandrum"}
REAL_1961_POP = {"Mangalore": 142231, "Udipi": 24592}
GENERIC_TOWN_NAME: dict = {}                                       # no 1961 municipal town lacks a 1951 row (Perumbavoor is Perumpavur)
SIGMA = 0.35


def largest_remainder(weights: np.ndarray, total: int, minimum: int = 1) -> np.ndarray:
    n = len(weights)
    if total < minimum * n:
        minimum = 0
    base = np.full(n, minimum, int)
    left = total - base.sum()
    w = np.asarray(weights, float)
    ideal = w / w.sum() * left
    take = np.floor(ideal).astype(int)
    rem = left - take.sum()
    order = np.argsort(-(ideal - take), kind="stable")
    take[order[:rem]] += 1
    return base + take


def class_pop_shares() -> np.ndarray:
    geo = dm.Geo()
    N = np.load(N_SOURCE)["N"]
    X = N[geo.slot].sum(axis=(2, 3, 4))                                      # (76, 3) rural, town, city
    return X / X.sum(axis=1, keepdims=True)


def build() -> pd.DataFrame:
    geo = dm.Geo()
    cfg = yamlcache.load(paths.SIM / "params" / "demography_v2.yaml")
    t2t = cfg["towns_to_taluk"]
    cities = {t for ts in cfg["settlement"]["cities"].values() for t in ts}
    towns = pd.read_csv(paths.SIM / "data" / "manual" / "towns_1951.csv")
    towns["taluk"] = towns.town.map(t2t)
    tp = pd.read_csv(paths.SIM / "data" / "manual" / "taluk_pop_1951_1971.csv", dtype={"taluk_id": str}).set_index("taluk_id")
    cs = class_pop_shares()
    base = geo.base
    pop61 = np.array([float(tp.loc[str(i), "pop1961"]) for i in base.taluk_id])
    idx = {n: i for i, n in enumerate(geo.name)}
    dist_of = {tk: d for d, (_, _, tks) in DISTRICTS.items() for tk in tks}
    assert set(dist_of) == set(geo.name), set(geo.name) ^ set(dist_of)

    # ---- town bodies: (taluk, name, kind, shares in town class, shares in city class)
    rows = []
    for tk in geo.name:
        i = idx[tk]
        tws = towns[towns.taluk == tk]
        city = tws[tws.town.isin(cities)]
        oth = tws[~tws.town.isin(cities)]
        bodies = []
        for _, r in pd.concat([city, oth]).iterrows():
            kind = "corporation" if r.town in CORPORATION else ("municipality" if r.town in MUNI_1961 | MUNI_OTHER else "panchayat")
            bodies.append({"name": r.town, "kind": kind, "w": float(r.population), "is_city": r.town in cities,
                           "est": "size", "real_pop": REAL_1961_POP.get(r.town)})
        if not bodies and (cs[i, 1] + cs[i, 2]) > 0:
            g = GENERIC_TOWN_NAME.get(tk)
            bodies.append({"name": g or f"{tk} town area", "kind": "municipality" if g else "panchayat", "w": 1.0, "is_city": False,
                           "est": "yes", "real_pop": None})
        wt = sum(b["w"] for b in bodies if not b["is_city"])
        wc = sum(b["w"] for b in bodies if b["is_city"])
        for b in bodies:
            if b["is_city"]:
                b["sh_city"] = b["w"] / wc
                b["sh_town"] = 0.0
            else:
                b["sh_town"] = b["w"] / wt if wt else 0.0
                b["sh_city"] = 0.0
        if wc == 0 and cs[i, 2] > 0 and wt > 0:                         # city-class people with no city in the taluk: to the town bodies
            for b in bodies:
                b["sh_city"] = b["sh_town"]
        if wt == 0 and wc > 0 and cs[i, 1] > 0:                         # town-class people with only cities: to the cities by weight
            for b in bodies:
                b["sh_town"] = b["sh_city"]
        for b in bodies:
            rows.append({"taluk": tk, "sh_rural": 0.0, **b})

    # ---- panchayat quotas per district
    rural_pop = {tk: pop61[idx[tk]] * cs[idx[tk], 0] for tk in geo.name}
    mean_rural = {}
    num = den = 0.0
    for d, (q, _, tks) in DISTRICTS.items():
        if q is None:
            continue
        n_tp = sum(1 for r in rows if r["taluk"] in tks and r["kind"] == "panchayat")
        num += sum(rural_pop[t] for t in tks)
        den += q - n_tp
    mean_per = num / den
    rng = np.random.default_rng(SEED)
    out = []
    quota_used = {}
    for d, (q, qsrc, tks) in DISTRICTS.items():
        n_tp = sum(1 for r in rows if r["taluk"] in tks and r["kind"] == "panchayat")
        rp = np.array([rural_pop[t] for t in tks])
        n_rur = q - n_tp if q is not None else int(round(rp.sum() / mean_per))
        quota_used[d] = (n_rur + n_tp, q)
        counts = largest_remainder(rp, n_rur, 1)
        for tk, c in zip(tks, counts):
            w = np.exp(rng.normal(0, SIGMA, c))
            w = w / w.sum()
            for k in range(c):
                out.append({"taluk": tk, "name": f"{tk} {k + 1}", "kind": "panchayat", "sh_rural": float(w[k]), "sh_town": 0.0, "sh_city": 0.0,
                            "est": "yes", "real_pop": None})
    out.extend(rows)
    df = pd.DataFrame(out)
    # ---- final columns
    res = []
    for r in df.itertuples():
        i = idx[r.taluk]
        share = r.sh_rural * cs[i, 0] + r.sh_town * cs[i, 1] + r.sh_city * cs[i, 2]
        parts = {"rural": r.sh_rural * cs[i, 0], "town": r.sh_town * cs[i, 1], "city": r.sh_city * cs[i, 2]}
        main = max(parts, key=parts.get)
        d = dist_of[r.taluk]
        qsrc = DISTRICTS[d][1]
        src = "research/real/census-taluks-1951-1961.md Part B; towns_1951.csv" if r.kind != "panchayat" or r.sh_rural == 0.0 else \
            f"count {DISTRICTS[d][0] if DISTRICTS[d][0] else 'estimated'} ({qsrc}); size drawn"
        res.append({"taluk_id": str(base.taluk_id.iloc[i]), "taluk": r.taluk, "name": r.name, "kind": r.kind, "district": d,
                    "division": base.division.iloc[i], "pop_share_in_taluk": share, "urban_class": main,
                    "sh_rural": r.sh_rural, "sh_town": r.sh_town, "sh_city": r.sh_city,
                    "pop_1961_est": round(pop61[i] * share), "pop_1961_real": r.real_pop if r.real_pop else "",
                    "estimated": r.est, "source": src})
    o = pd.DataFrame(res)
    order = {tk: i for i, tk in enumerate(geo.name)}
    o["_o"] = o.taluk.map(order)
    o["_k"] = o.kind.map({"corporation": 0, "municipality": 1, "panchayat": 2})
    o = o.sort_values(["_o", "_k", "name"], kind="stable").drop(columns=["_o", "_k"]).reset_index(drop=True)
    o.insert(0, "body_id", [f"LB{n + 1:04d}" for n in range(len(o))])
    o = o.drop(columns=["taluk"]).rename(columns={})
    return o, quota_used, mean_per


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="print the checks, write nothing")
    a = ap.parse_args()
    df, quota, mean_per = build()
    print(f"{len(df)} bodies; mean rural people per rural panchayat {mean_per:,.0f}")
    print(df.groupby("kind").size().to_string())
    for d, (used, q) in quota.items():
        print(f"  {d}: panchayat bodies {used} (count {q})")
    if not a.check:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(OUT, index=False, float_format="%.9g")
        print("wrote", OUT)


if __name__ == "__main__":
    main()
