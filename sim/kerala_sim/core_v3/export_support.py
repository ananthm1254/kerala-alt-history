"""export_support (V3-250): export credit and the export promotion stock (old World kits export_credit.py and export_promo.py, T-0112 and T-0079 J4).
Promotion: the board's spending builds a stock S (Rs lakh) that decays with a half-life; its saturating effect x = S / (S + half_stock) raises Kerala's share of Western demand,
by sector, as the multiplier 1 + ceiling_s x (the legacy form). The cutover stock (18.43 lakh, the approved World's) is already inside the calibrated export shares, so the share is
multiplied by (1 + c x) / (1 + c x0). The board's budget is a dated lever; only what differs from its cutover level is new spending (the rest is already in the calibrated Plan).
Credit: the RBK refinances bank loans against export orders at a concessional rate. For an eligible sector with export share x_s the refinance outstanding is financed_share x
take-up x min(1, x_s / ref_share) x monthly exports x loan_months, scaled down together if the sum passes ceiling_share x the last twelve months' exports. The concession is
gap_cut x (lending rate - bank rate) a year on that outstanding: paid to the exporters by the RBK as `subsidy:export_credit` (a flow through the ledger), and treated as a fall in the
exporters' price: exports are multiplied by (1 + elast x relief / export value) against the same ratio in the first month. m["xs_mult"] is read by market_trade only when the core is on."""
from __future__ import annotations

import pickle

import numpy as np

from .cuts import OUT, DEFAULT, cache


def load_promo(cut: str = DEFAULT) -> float:
    path = cache("promo", cut, OUT / "promo_1961-12.pkl")
    if not path.is_file():
        from .cuts import world as world_at
        v = float(world_at(cut).by_key["commodities"].promo_stock)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(v, protocol=4))
    return float(pickle.loads(path.read_bytes()))


class ExportSupport:
    name = "export_support"

    def calibrate(self, sim) -> None:
        self.S = load_promo(sim.cut)
        self.ring = [float(sim.state.marks["exports_lakh"])] * 12
        self.Xp = np.asarray(sim.state.sec.export, float).copy()
        self.x0 = None
        self.cred0 = None
        self.b0 = None

    def step(self, sim) -> None:
        if float(sim.L("export.promo.on")) <= 0 and float(sim.L("export.credit.on")) <= 0:
            return
        s, m, L = sim.state, sim.m, sim.L
        mult = np.ones(13)
        out = {}
        if float(L("export.promo.on")) > 0:
            ann = float(L("export.promo.annual_lakh"))
            if self.b0 is None:
                self.b0 = ann
            self.S = self.S * 0.5 ** (1.0 / float(L("export.promo.half_life"))) + ann / 12.0
            x = self.S / (self.S + float(L("export.promo.half_stock")))
            c = np.asarray(L("export.promo.ceiling"), float)
            if self.x0 is None:
                self.x0 = self.S0x = load_promo(sim.cut) / (load_promo(sim.cut) + float(L("export.promo.half_stock")))
            mult = mult * (1.0 + c * x) / (1.0 + c * self.x0)
            extra = (ann - self.b0) / 12.0
            if extra != 0.0:
                m["G_purch"] = m["G_purch"] + extra
            out.update({"stock": self.S, "x": x, "spend": ann / 12.0, "extra_spend": extra})
        if float(L("export.credit.on")) > 0:
            lend = float(m.get("r_L", s.sc["lending_rate"])); bank = float(m.get("bank_rate", s.sc["bank_rate"]))
            elig = np.asarray(L("export.credit.eligible"), float)
            xv = np.maximum(self.Xp, 0.0)
            share = np.minimum(1.0, xv / np.maximum(np.asarray(s.sec.output, float), 1e-9) / float(L("export.credit.ref_share")))
            dem = float(L("export.credit.financed_share")) * float(L("export.credit.takeup")) * share * xv * elig * float(L("export.credit.loan_months"))
            ceil = float(L("export.credit.ceiling_share")) * float(sum(self.ring))
            scale = min(1.0, ceil / max(float(dem.sum()), 1e-9))
            relief = float(L("export.credit.gap_cut")) * max(lend - bank, 0.0) / 12.0 * dem * scale          # Rs lakh a month, by sector
            ratio = np.where(xv > 0, relief / np.maximum(xv, 1e-9), 0.0)
            if self.cred0 is None:
                self.cred0 = ratio.copy()
            mult = mult * (1.0 + float(L("export.credit.elast")) * ratio) / (1.0 + float(L("export.credit.elast")) * self.cred0)
            tot = float(relief.sum())
            if tot > 0.0:
                m["posts"].append(("subsidy:export_credit", "rbk", "firm", tot))
            out.update({"outstanding": float((dem * scale).sum()), "relief": tot, "scale": scale, "ceiling": ceil})
        m["xs_mult"] = mult
        m["export_support"] = out

    def after(self, sim) -> None:
        if "xs_mult" in sim.m:
            self.Xp = np.asarray(sim.m["X_s"], float).copy()
            self.ring.append(float(self.Xp.sum())); del self.ring[0]
