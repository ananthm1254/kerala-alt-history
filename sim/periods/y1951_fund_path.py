"""Project the Commodity Stabilisation Fund on the real price series, 1950-08 to 1954-12 (evidence for the 1951 proposal)."""
from kerala_sim.world.kits import commodity as ck
from kerala_sim.world import drivers

cfg = ck.load()
st = ck.new_state(cfg)
names = [c["price"] for c in cfg["commodities"].values() if c["price"]]
rows = []
for y in range(1950, 1955):
    for m in range(1, 13):
        lbl = f"{y}-{m:02d}"
        try:
            prices = {n: drivers.price(n, lbl)[0] for n in names}
        except Exception as e:
            print(lbl, "no price", e); break
        st, out = ck.month_step(cfg, st, lbl, prices)
        if out["active"]:
            rows.append((lbl, out["duty_total_lakh"], out["release_total_lakh"], out["fund_total_lakh"],
                         {k: round(v, 2) for k, v in out["rel"].items()}))
for r in rows:
    print(r[0], f"duty {r[1]:6.1f} release {r[2]:6.1f} fund {r[3]:7.1f}", r[4])
