"""Build sim/data/manual/urban_taluk.csv (V3-207): the per-slot taluk table for the urban core. Every gap is an ESTIMATE and carries a source flag (user, 2026-11-23).
Run with the project venv:  python tools/build_urban_taluk.py"""
from pathlib import Path
import numpy as np, pandas as pd

R = Path(__file__).resolve().parents[1]
H = R / "collab/core-v3/gemini/hydrogen-r5"
base = pd.read_csv(R / "sim/data/politics/geography/taluks_base.csv")
pop = pd.read_csv(R / "sim/data/manual/taluk_pop_1951_1971.csv")
hq = pd.read_csv(H / "taluk_hq.csv").set_index("taluk")
t2011 = pd.read_csv(H / "taluk_2011.csv").set_index("taluk")
towns = pd.read_csv(H / "towns_1961_1971.csv")
ports = pd.read_csv(H / "ports.csv")
nf = pd.read_csv(H / "nonfarm_male.csv")
import json
geo = {f["properties"]["taluk"]: f["properties"] for f in json.load(open(R / "atlas/data/taluks.geojson"))["features"]}

towns = towns[~towns.town.eq("Cochin Corporation")].copy()                       # the corporation row is the sum of its constituent units (Ernakulam, Mattancherry, ...), counted once
small = towns.pop_1961[towns.pop_1961 < 20000].dropna()
est_town = float(np.median(small))                                               # ESTIMATE for a town with no 1961 count: the median of the reported small towns (below 20,000)
# ESTIMATES for a town with no 1961 count: where a 1971 count exists, back-cast it with its taluk's 1961/1971 population ratio; otherwise half the median of the reported
# small towns (about the 5,000 census threshold; most are non-municipal towns whose 1961 status is unknown)
ratio = (pop.set_index("taluk").pop1961 / pop.set_index("taluk").pop1971)
towns["est"] = towns.pop_1961.isna()
bc = towns.pop_1971 * towns.taluk_2011.map(ratio).fillna(0.83)
towns["p61"] = towns.pop_1961.fillna(bc).fillna(0.5 * est_town)
by = towns.groupby("taluk_2011").agg(urban_1961=("p61", "sum"), n_towns=("p61", "size"), n_est=("est", "sum"))

# non-farm male share 1961 by 2011 district code: reported where given, else the mean of the reported districts of the same division (ESTIMATE)
rep = {}
for _, r in nf.iterrows():
    v = pd.to_numeric(r.male_nonagri_1961_pct, errors="coerce")
    if pd.isna(v):
        continue
    for c in str(r.dist_2011).split("_"):
        rep[int(c)] = float(v)
divmean = {}
for d in base.division.unique():
    vs = [rep[int(c)] for c in base.district_2011[base.division == d].unique() if int(c) in rep]
    divmean[d] = float(np.mean(vs)) if vs else 45.0

pt = ports.copy()
pt["cargo"] = pd.to_numeric(pt.cargo_1960_61_t, errors="coerce")
pt["taluk"] = pt.taluk_2011.str.replace(r" \(enclave\)", "", regex=True)
pt["major"] = pt.type.str.contains("Major|Intermediate")
pc = pt.groupby("taluk").agg(port_cargo_1961_t=("cargo", "sum"), n_ports=("port", "size"), port_major=("major", "max"), n_cargo_na=("cargo", lambda x: int(x.isna().sum())))

rows = []
for i, b in base.iterrows():
    tn = b.taluk
    p61 = int(pop.pop1961[i]); assert pop.taluk[i] == tn
    ub = by.urban_1961.get(tn, 0.0)
    g = geo[tn]
    h = hq.loc[tn]
    c = pc.loc[tn] if tn in pc.index else None
    d = int(b.district_2011)
    rows.append(dict(slot=i, taluk_id=b.taluk_id, taluk=tn, division=b.division, district_2011=d, area_km2=round(g["area_km2"], 1), lat=h.lat, lon=h.lon, hq_town=h.hq_town, zone=h.zone,
        pop1961_file=p61, pop1961_source=pop.method[i], urban1961_file=round(float(ub)), urban_n_towns=int(by.n_towns.get(tn, 0)), urban_n_estimated=int(by.n_est.get(tn, 0)),
        urban1961_source="towns_1961_1971.csv reported" + ("; %d town(s) back-cast from 1971 or at half the median small town %d (ESTIMATE)" % (by.n_est.get(tn, 0), est_town) if by.n_est.get(tn, 0) else ""),
        nonfarm_male_1961_pct=rep.get(d, divmean[b.division]), nonfarm_source="district reported" if d in rep else "ESTIMATE: mean of the reported districts of the division",
        port_cargo_1961_t=0.0 if c is None else float(c.port_cargo_1961_t), n_ports=0 if c is None else int(c.n_ports), port_major=False if c is None else bool(c.port_major),
        port_source="" if c is None else ("reported" + ("; %d port(s) with no 1961 cargo count taken as 0 (ESTIMATE)" % c.n_cargo_na if c.n_cargo_na else "")),
        area_source="atlas taluks.geojson polygon area (2011 boundaries; ESTIMATE for 1961)"))
out = pd.DataFrame(rows)
out.to_csv(R / "sim/data/manual/urban_taluk.csv", index=False)
print(len(out), "taluks; urban share of file pop", out.urban1961_file.sum() / out.pop1961_file.sum(), "median small town", est_town)
print(out.groupby("division")[["urban1961_file", "pop1961_file"]].sum().assign(s=lambda d: d.urban1961_file / d.pop1961_file))
