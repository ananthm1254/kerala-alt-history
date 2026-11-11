"""The Reserve Bank of Kerala's balance sheet (T-0056 item 1, M04). Native from 1952-01; close phase, before the ledger.

The ledger holds the RBK's stocks; this engine writes the sheet the month closes with. The month's reserves are the ledger's balance plus
the legs of every post of the month (`Ledger.delta_after`, the rules the ledger will apply), so every foreign-exchange flow posted by any
engine is in the figure and the ledger's reserves equal the sheet's: `owner_drift` for `rbk_reserves` is zero (params/stock_owners.yaml,
the getter `money_reserves` reads `rbk.sheet` in a v2 month).

rbk.sheet (Rs lakh): reserves, securities, notes, bank balances, government deposits, the Stabilisation Fund, `net` (assets less liabilities,
zero by construction since T-0065: securities balance the sheet; `backing_pct` shows the reserves over the notes), `cover_months` (reserves over the mean of the last `window` months' imports, M04) and `active`.
M04 (A-EC31, monthly): cover under `crisis_below` months raises a proposal of kind `reserve_crisis`, never canon.
"""
from __future__ import annotations

import json
from pathlib import Path

from ...econ import monthly
from ..contract import BaseEngine, Result, Tick


class RBK(BaseEngine):
    key = "rbk"
    cadence = frozenset({"M"})
    phase = "close"
    reads = ()
    writes = ("rbk.sheet",)
    posts = ()

    def __init__(self) -> None:
        self.imports_hist: list[float] = []      # Rs lakh of imports posted, by month (the cover's window)
        self.imports_ni_hist: list[float] = []   # the same from outside India (A-EC-G7 basis; posts without a partner count as non-India)
        self.crisis_open = False                 # a proposal is raised once per spell under the threshold

    def load_canon(self, world, tick: Tick, canon) -> Result:
        """An import year: canon has no RBK sheet; the engine is off before 1952 (world_modes.yaml)."""
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        led_engine = world.by_key.get("ledger")
        L = getattr(led_engine, "ledger", None)
        if L is None:
            world.put("rbk.sheet", {"label": tick.label, "active": False}, self.key)
            return Result()
        posts = getattr(world, "month_record", {}).get("posts", [])
        L.label_hint = tick.label                             # A-RB-3: the legs the sheet reads follow the month's rules
        cfg = monthly.money_config()["reserve_cover"]

        def bal(instrument: str, sub: str, inst: str = "rbk") -> float:
            return L.balance(inst, instrument, sub=sub) + L.delta_after(posts, inst, instrument, sub)

        reserves = bal("reserves", "main")
        notes = bal("currency", "main")
        bank_bal = bal("reserves", "bank_balances")
        gov_dep = bal("deposits", "gov_treasury")
        fund = bal("fund", "stabilisation_fund")
        imports = sum(float(p["amount_lakh"]) for p in posts if str(p.get("kind", "")) == "import")
        self.imports_hist.append(imports)
        ni = sum(float(p["amount_lakh"]) for p in posts if str(p.get("kind", "")) == "import" and p.get("partner") != "india")
        self.imports_ni_hist.append(ni)
        wni = self.imports_ni_hist[-12:]                      # A-RB-2: the policy rule's window is a year
        mean_ni = sum(wni) / len(wni)
        window = self.imports_hist[-int(cfg["window"]):]
        mean_imports = sum(window) / len(window)
        cover = reserves / mean_imports if mean_imports > 0.0 else None
        liabilities = notes + bank_bal + gov_dep + fund
        # T-0065 item 2: securities are the balancing asset (the T-0056 spec; canon states the issue 100% backed and the RBK holds no other
        # asset line in the ledger). The ledger's own `gov_debt_dom` held by the RBK is zero, so reading it left the sheet short by every
        # liability beyond the reserves (-727 lakh each month). `backing_pct` (reserves over notes) is the number that carries information.
        securities = liabilities - reserves
        assets = reserves + securities
        sheet = {"label": tick.label, "active": True, "reserves_lakh": round(reserves, 6), "securities_lakh": round(securities, 6),
                 "notes_lakh": round(notes, 6), "bank_balances_lakh": round(bank_bal, 6), "gov_deposits_lakh": round(gov_dep, 6),
                 "fund_lakh": round(fund, 6), "backing_pct": round(100.0 * reserves / notes, 3) if notes > 0.0 else None, "net_lakh": round(assets - liabilities, 6), "imports_lakh": round(imports, 3),
                 "cover_months": None if cover is None else round(cover, 4),
                 "imports_nonindia_lakh": round(ni, 3), "cover_nonindia_months": round(reserves / mean_ni, 4) if mean_ni > 0.0 else None}
        world.put("rbk.sheet", sheet, self.key)
        proposals = []
        low = cover is not None and cover < float(cfg["crisis_below"])
        if low and not self.crisis_open:
            proposals.append({"engine": "rbk", "kind": "reserve_crisis", "p": None, "id": f"rbk-reserve-crisis-{tick.label}",
                              "text": f"Foreign-exchange reserves cover {cover:.2f} months of imports (under {cfg['crisis_below']}): the Reserve Bank of Kerala "
                                      f"faces a balance-of-payments crisis. How the Kingdom responds is the user's to decide."})
        self.crisis_open = bool(low)
        ind = {"rbk_cover_months": sheet["cover_months"]} if cover is not None else {}
        return Result(indicators=ind, proposals=proposals, assumptions=["A-EC31"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "rbk.json").write_text(json.dumps({"imports_hist": self.imports_hist[-12:], "imports_ni_hist": self.imports_ni_hist[-12:], "crisis_open": self.crisis_open}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "rbk.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.imports_hist = list(d.get("imports_hist", []))
            self.imports_ni_hist = list(d.get("imports_ni_hist", []))
            self.crisis_open = bool(d.get("crisis_open", False))
