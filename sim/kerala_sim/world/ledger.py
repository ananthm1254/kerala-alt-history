"""The monthly stock-flow ledger (D2) and, from D22 G0, the sub-account convention and the revaluation account.

Sub-accounts (D22 4.1, A-FS-1). A named entity is a sub-account `<id>` of its institution: `firm:<id>` is written as
institution `firm`, sub `<id>`. The bin of a sector is `bin:<sector>:<owner_class>`. `main` stays the unnamed remainder.
A sector's balance is the sum of its subs, so naming an entity (moving a balance from `main` or a bin to a sub) changes no
sector total and no invariant. `Ledger.sector_balance` and `Ledger.subs` read this.

Revaluation (D22 4.3, A-FS-2). A holding gain is not a flow: `Ledger.revalue` moves a holding to a new value and records the
gain under `revaluation[label][institution]`, outside net lending (I-1, I-3). Both sides of a financial instrument move.
"""
from __future__ import annotations

import copy
import math
from pathlib import Path
from typing import Any

import yaml

from .. import paths
from .errors import InvariantError

LEGS_PATH = paths.SIM / "params" / "ledger_legs.yaml"
OWNERS_PATH = paths.SIM / "params" / "stock_owners.yaml"

LEGACY_INSTITUTIONS = ("hh", "firm", "se", "coop", "bank", "rbk", "gov", "row")
NEW_INSTITUTIONS = ("nbfi", "ins")                       # D22 G0: non-bank finance; insurance and provident funds
INSTITUTIONS = LEGACY_INSTITUTIONS + NEW_INSTITUTIONS
LEGACY_INSTRUMENTS = ("currency", "deposits", "loans", "gov_debt_dom", "gov_debt_ext", "reserves", "equity", "fund")
NEW_INSTRUMENTS = ("small_savings", "chit", "ins_reserves", "debentures", "public_deposits", "refinance")   # D22 G0, nothing posts yet
INSTRUMENTS = LEGACY_INSTRUMENTS + NEW_INSTRUMENTS

DEFAULT_LIABILITIES: dict[str, set[str]] = {
    "currency": {"rbk"},
    "reserves": {"row"},
    "fund": {"rbk"},
    "gov_debt_dom": {"gov"},
    "gov_debt_ext": {"gov"},
    "deposits": {"bank", "coop", "nbfi"},
    "loans": {"hh", "firm", "se", "gov"},                  # D22 4.2: nbfi and ins mostly lend (asset by default) but may borrow:
                                                           # a sub's side is set per sub (opening `side:` or a `sides` leg rule)
    "equity": {"firm", "se", "bank"},
    "small_savings": {"gov"},
    "chit": {"nbfi"},
    "ins_reserves": {"ins"},
    "debentures": {"firm", "se"},
    "public_deposits": {"firm", "nbfi"},
    "refinance": {"bank", "coop", "nbfi"},               # an asset of rbk
}


def load_leg_spec(path: Path | None = None) -> dict:
    """params/ledger_legs.yaml (T-0052): the leg rules, the sides of the settlement sub-accounts, the A-LD2 cash share
    and the balances allowed to run below zero."""
    return yaml.safe_load(Path(path or LEGS_PATH).read_text(encoding="utf-8"))


class Ledger:
    """The monthly stock-flow ledger and balance sheet (D2 §§1-5).

    `apply` adds the financial legs of the current flows when it has leg rules (`set_legs`, T-0052); a Ledger built
    without them applies the posts as given, as before."""

    def __init__(self, opening: dict | list | None = None) -> None:
        self._balances: dict[str, dict[str, dict[str, float]]] = {
            inst: {} for inst in LEGACY_INSTITUTIONS
        }
        self._sides: dict[tuple[str, str, str], str] = {}
        self._net_lending: dict[str, dict[str, float]] = {}
        self._capital: dict[str, dict[str, float]] = {}
        self._nfa_open: dict[str, dict[str, float]] = {}
        self._physical: dict[str, dict] = {}
        self._posts_by_label: dict[str, list[dict]] = {}
        self._negative: dict[str, list[dict]] = {}
        self._overdrafts: dict[str, list[dict]] = {}
        # T-0052: leg rules (not saved with the books; the engine installs them on init and on load)
        self._legs: dict | None = None
        self._rules: list[dict] = []
        self._side_defaults: dict[tuple[str, str, str], str] = {}
        self._overdraft_ok: set[tuple[str, str, str]] = set()
        self._missing: dict[str, dict[str, int]] = {}
        self._leg_totals: dict[str, dict[str, float]] = {}
        self._year_posts: dict[str, dict[str, Any]] = {}     # year -> {"months": [labels], "kinds": {kind: lakh}} of econ_m
        # D22 G0 (A-FS-2): holding gains outside the flows, and non-financial assets valued by later phases
        self._reval: dict[str, dict[str, dict[str, float]]] = {}   # label -> institution -> instrument -> signed gain (Rs lakh)
        self._nonfin: dict[str, dict[str, float]] = {}             # institution -> asset -> value (Rs lakh)

        if opening:
            self._load_opening(opening)

    def _default_side(self, inst: str, instrument: str) -> str:
        if inst in DEFAULT_LIABILITIES.get(instrument, set()):
            return "liability"
        return "asset"

    def _get_side(self, inst: str, sub: str, instrument: str) -> str:
        key = (inst, sub, instrument)
        if key in self._sides:
            return self._sides[key]
        if key in self._side_defaults:
            return self._side_defaults[key]
        return self._default_side(inst, instrument)

    # ------------------------------------------------------------------------------------------------- legs (T-0052)
    def set_legs(self, spec: dict | None) -> None:
        """Install the leg rules of params/ledger_legs.yaml (None: no legs)."""
        self._legs = spec
        self._rules = list((spec or {}).get("rules", []))
        self._side_defaults = {(r["institution"], r["sub"], r["instrument"]): r["side"]
                               for r in (spec or {}).get("sides", [])}
        self._overdraft_ok = {(r["institution"], r["instrument"], r.get("sub", "main"))
                              for r in (spec or {}).get("overdraft_ok", [])}

    def has_legs(self) -> bool:
        return self._legs is not None

    def _match_rule(self, post: dict) -> dict | None:
        """The rule for a post: kind equal, or starting with a rule kind that ends in ":"; the longest kind wins, then a
        rule that names the engine, then one that names the instrument. None: MISSING-LEG."""
        kind = post["kind"]
        engine = post.get("engine")
        instrument = post.get("instrument") or "none"
        best, best_score = None, None
        for r in self._rules:
            rk = r["kind"]
            if not (kind == rk or (rk.endswith(":") and kind.startswith(rk))):
                continue
            if "engine" in r and r["engine"] != engine:
                continue
            if "instrument" in r and r["instrument"] != instrument:
                continue
            score = (len(rk), "engine" in r, "instrument" in r)
            if best_score is None or score > best_score:
                best, best_score = r, score
        return best

    @staticmethod
    def _leg(kind: str, frm: str, to: str, amount: float, instrument: str, direction: str,
             frm_sub: str = "main", to_sub: str = "main") -> dict:
        return {"kind": "leg:" + kind, "leg_of": kind, "engine": "ledger", "frm": frm, "to": to,
                "amount_lakh": float(amount), "instrument": instrument, "direction": direction,
                "sub": {"frm_sub": frm_sub, "to_sub": to_sub}}

    def _payer_leg(self, kind: str, who: str, amount: float) -> tuple[dict | None, str]:
        """(leg, issuer of the money paid) for an institution that pays `amount`."""
        if who in ("rbk", "bank"):
            return None, who                                  # pays by creating its own liability
        if who == "row":
            return self._leg(kind, "rbk", "row", amount, "reserves", "increase"), "rbk"
        if who == "gov":
            return self._leg(kind, "gov", "rbk", amount, "deposits", "decrease", "treasury", "gov_treasury"), "rbk"
        return self._leg(kind, who, "bank", amount, "deposits", "decrease"), "bank"

    def _payee_leg(self, kind: str, who: str, amount: float) -> tuple[dict | None, str]:
        if who in ("rbk", "bank"):
            return None, who
        if who == "row":
            return self._leg(kind, "rbk", "row", amount, "reserves", "decrease"), "rbk"
        if who == "gov":
            return self._leg(kind, "rbk", "gov", amount, "deposits", "increase", "gov_treasury", "treasury"), "rbk"
        return self._leg(kind, "bank", who, amount, "deposits", "increase"), "bank"

    label_hint: str | None = None          # the month being closed or sheeted (set by the ledger and rbk engines), for rules that start in a given month

    def _cash_via_rbk(self, label: str | None) -> bool:
        """A-RB-3 (T-0105 step 6): from `cash_via_rbk_from` the treasury holds no notes. What households pay it in notes goes back to the Reserve Bank
        (the notes are retired) and the treasury is credited in its deposit there; what it pays out in notes is issued by the Reserve Bank against that deposit."""
        start = (self._legs or {}).get("cash_via_rbk_from")
        lbl = label or self.label_hint
        return bool(start and lbl and lbl >= str(start))

    def currency_board(self, label: str | None) -> bool:
        """A-RB-4 (T-0105 8b): from `currency_board_from` the notes in issue are the RBK's ledger currency alone (backed by reserves, fiduciary 0): the money engine
        keeps no price-level rule for them, so they change only through the posted flows (the treasury's cash legs, a run)."""
        start = (self._legs or {}).get("currency_board_from")
        lbl = label or self.label_hint
        return bool(start and lbl and lbl >= str(start))

    def _pay_legs(self, post: dict, rule: dict, label: str | None = None) -> list[dict]:
        """The money channel (params/ledger_legs.yaml header): the legs of `post` paid from its payer to its payee."""
        kind, payer, payee, amount = post["kind"], post["frm"], post["to"], float(post["amount_lakh"])
        cash = 0.0
        cash_payer = False                                          # T-0095: the notes come from the household
        if rule.get("cash") and payee == "hh" and payer not in ("hh", "rbk", "bank", "row"):
            cash = amount * float((self._legs or {}).get("cash_share", {}).get("value", 0.0))
        elif rule.get("cash_payer") and payer == "hh" and payee not in ("hh", "rbk", "bank", "row"):
            # T-0095 (A-FL-2): a household pays part of a purchase in notes, the same cash_share it receives on
            cash_payer = True
            cash = amount * float((self._legs or {}).get("cash_share", {}).get("value", 0.0))
        cash_firm = False                                           # A-FL-10 (T-0108 step 2): the treasury pays growers in notes too
        if (cash == 0.0 and rule.get("cash_firm") and payer == "gov" and payee == "firm" and self._cash_via_rbk(label)
                and (label or self.label_hint or "") >= str((self._legs or {}).get("cash_firm_from", "9999-99"))):
            cash_firm = True
            cash = amount * float((self._legs or {}).get("cash_share", {}).get("value", 0.0))
        dep = amount - cash
        legs: list[dict] = []
        out_leg, out_issuer = self._payer_leg(kind, payer, dep)
        in_leg, in_issuer = self._payee_leg(kind, payee, dep)
        for leg in (out_leg, in_leg):
            if leg is not None and dep > 0.0:
                legs.append(leg)
        if out_issuer != in_issuer and dep > 0.0:
            # the banks settle with the RBK in their reserve balance there
            direction = "decrease" if out_issuer == "bank" else "increase"
            legs.append(self._leg(kind, "bank", "rbk", dep, "reserves", direction, "at_rbk", "bank_balances"))
        if cash > 0.0:
            if cash_payer and payee == "gov" and self._cash_via_rbk(label):
                legs.append(self._leg(kind, "hh", "rbk", cash, "currency", "decrease"))
                legs.append(self._payee_leg(kind, "gov", cash)[0])
            elif (not cash_payer) and payer == "gov" and self._cash_via_rbk(label):
                legs.append(self._payer_leg(kind, "gov", cash)[0])
                legs.append(self._leg(kind, "firm" if cash_firm else "hh", "rbk", cash, "currency", "increase"))
            else:
                legs.append(self._leg(kind, "hh", payee, cash, "currency", "transfer") if cash_payer
                            else self._leg(kind, payer, "hh", cash, "currency", "transfer"))
        return legs

    def _explicit_legs(self, post: dict, rule: dict) -> list[dict]:
        who = {"payer": post["frm"], "payee": post["to"]}
        out = []
        for spec in rule.get("legs", []):
            amount = float(post["amount_lakh"]) * float(spec.get("share", 1.0))
            out.append(self._leg(post["kind"], who.get(spec["frm"], spec["frm"]), who.get(spec["to"], spec["to"]), amount,
                                 spec["instrument"], spec["direction"], spec.get("frm_sub", "main"), spec.get("to_sub", "main")))
        return out

    def legs_for(self, post: dict, label: str | None = None) -> list[dict]:
        """The financial legs of one post by the rules (empty for a post that is itself a leg, an `own`, `leg` or `open`
        kind, or a kind with no rule: that is recorded as MISSING-LEG for `label`)."""
        if self._legs is None or post.get("leg_of") or float(post["amount_lakh"]) <= 0.0:
            return []
        rule = self._match_rule(post)
        if rule is None:
            if label is not None:
                miss = self._missing.setdefault(label, {})
                miss[post["kind"]] = miss.get(post["kind"], 0) + 1
            return []
        typ = rule.get("type")
        if typ == "pay":
            return self._pay_legs(post, rule, label)
        if typ == "legs":
            return self._explicit_legs(post, rule)
        return []                                             # own, leg, open

    def delta_after(self, posts: list[dict], institution: str, instrument: str, sub: str = "main") -> float:
        """T-0056 item 1: the change `apply(posts)` would make to one balance, with the legs of the rules, without applying it (the RBK
        sheet reads the month's reserves from it before the ledger closes the month). Legs already in `posts` (tagged "leg_of") are
        taken as they are; the rules add the others. The direction rule is `apply`'s."""
        total = 0.0
        for p in posts:
            for q in [p] + self.legs_for(p):
                instr = q.get("instrument")
                if not instr or instr != instrument:
                    continue
                amt = float(q["amount_lakh"])
                s = q.get("sub")
                frm_sub, to_sub = (s.get("frm_sub", "main"), s.get("to_sub", "main")) if isinstance(s, dict) else ("main", s if isinstance(s, str) else "main")
                side_frm = self._get_side(q["frm"], frm_sub, instr)
                side_to = self._get_side(q["to"], to_sub, instr)
                direction = q.get("direction") or ("transfer" if side_frm == side_to else "increase")
                d_frm = {"transfer": -amt, "increase": amt, "decrease": -amt}[direction]
                d_to = {"transfer": amt, "increase": amt, "decrease": -amt}[direction]
                if q["frm"] == institution and frm_sub == sub:
                    total += d_frm
                if q["to"] == institution and to_sub == sub:
                    total += d_to
        return total

    def missing_legs(self, label: str) -> dict[str, int]:
        """MISSING-LEG: post kinds of the month that no rule covers, with their counts."""
        return dict(self._missing.get(label, {}))

    def leg_totals(self, label: str) -> dict[str, float]:
        """Rs lakh of legs added in the month, by the kind they belong to."""
        return {k: round(v, 6) for k, v in self._leg_totals.get(label, {}).items()}

    def _set_balance(self, inst: str, sub: str, instrument: str, amount: float, side: str | None = None) -> None:
        if inst not in self._balances:
            self._balances[inst] = {}
        if sub not in self._balances[inst]:
            self._balances[inst][sub] = {}
        self._balances[inst][sub][instrument] = float(amount)
        if side is None:
            side = self._default_side(inst, instrument)
        self._sides[(inst, sub, instrument)] = side

    def _load_opening(self, opening: dict | list) -> None:
        if isinstance(opening, list):
            for row in opening:
                inst = row["institution"]
                sub = row.get("sub", "main")
                instr = row["instrument"]
                amt = float(row.get("amount_lakh", 0.0))
                side = row.get("side", self._default_side(inst, instr))
                self._set_balance(inst, sub, instr, amt, side=side)
        elif isinstance(opening, dict):
            if "entries" in opening and isinstance(opening["entries"], list):
                self._load_opening(opening["entries"])
                return
            for inst, subs in opening.items():
                if not isinstance(subs, dict):
                    continue
                for sub, instrs in subs.items():
                    if not isinstance(instrs, dict):
                        continue
                    for instr, val in instrs.items():
                        if isinstance(val, dict):
                            amt = float(val.get("amount_lakh", 0.0))
                            side = val.get("side", self._default_side(inst, instr))
                        else:
                            amt = float(val)
                            side = self._default_side(inst, instr)
                        self._set_balance(inst, sub, instr, amt, side=side)

    def balance(self, institution: str, instrument: str, sub: str | None = None) -> float:
        """Balance of an instrument for an institution, optionally filtered by sub-account."""
        inst_dict = self._balances.get(institution, {})
        if sub is not None:
            return float(inst_dict.get(sub, {}).get(instrument, 0.0))
        return float(sum(s_dict.get(instrument, 0.0) for s_dict in inst_dict.values()))

    def posts_for(self, label: str) -> list[dict]:
        """The posts applied for month `label`, with the financial legs `apply` added (read-only copies)."""
        return [dict(p) for p in self._posts_by_label.get(label, [])]

    @staticmethod
    def sub_pair(post: dict) -> tuple[str, str]:
        """(frm_sub, to_sub) of a post, as `apply` reads them."""
        sub = post.get("sub")
        if isinstance(sub, dict):
            return sub.get("frm_sub", "main"), sub.get("to_sub", "main")
        if isinstance(sub, str):
            return "main", sub
        return "main", "main"

    def net_lending(self, label: str) -> dict[str, float]:
        """Net lending (receipts - outlays from current flows) by institution for month label."""
        month_nl = self._net_lending.get(label, {})
        return {inst: float(month_nl.get(inst, 0.0)) for inst in self._reported(month_nl)}

    def _reported(self, *dicts: dict) -> list[str]:
        """The institutions a result dict lists: the eight of D2 always (so every existing channel and file is unchanged),
        and `nbfi` / `ins` only once they hold a balance or a flow (D22 G0)."""
        out = list(LEGACY_INSTITUTIONS)
        for inst in NEW_INSTITUTIONS:
            if self._balances.get(inst) or any(abs(float(d.get(inst, 0.0))) > 0.0 for d in dicts):
                out.append(inst)
        return out

    def _nfa_all(self) -> dict[str, float]:
        nfa = {inst: 0.0 for inst in INSTITUTIONS}
        for inst in INSTITUTIONS:
            for sub, instrs in self._balances.get(inst, {}).items():
                for instr, amt in instrs.items():
                    sign = 1.0 if self._get_side(inst, sub, instr) == "asset" else -1.0
                    nfa[inst] += sign * amt
        return nfa

    def net_financial_assets(self) -> dict[str, float]:
        """Assets minus liabilities over every instrument and sub-account, by institution."""
        nfa = self._nfa_all()
        return {inst: nfa[inst] for inst in self._reported()}

    # --------------------------------------------------------------------------------- sub-accounts and revaluation (D22 G0)
    def sector_balance(self, institution: str, instrument: str) -> float:
        """A-FS-1: the sector's balance of an instrument = the sum over every sub-account (named entities, bins, main)."""
        return float(sum(s.get(instrument, 0.0) for s in self._balances.get(institution, {}).values()))

    def subs(self, institution: str, instrument: str | None = None) -> list[str]:
        """The sub-accounts of an institution (that hold `instrument` if given), sorted."""
        out = []
        for sub, instrs in self._balances.get(institution, {}).items():
            if instrument is None or instrument in instrs:
                out.append(sub)
        return sorted(out)

    def side(self, institution: str, sub: str, instrument: str) -> str:
        return self._get_side(institution, sub, instrument)

    def set_nonfin(self, institution: str, asset: str, value: float) -> None:
        """Set a non-financial asset (land, gold, dwellings, fixed capital, inventories) of an institution, Rs lakh."""
        self._nonfin.setdefault(institution, {})[asset] = float(value)

    def nonfin(self, institution: str | None = None) -> dict:
        if institution is None:
            return copy.deepcopy(self._nonfin)
        return dict(self._nonfin.get(institution, {}))

    def net_worth(self) -> dict[str, float]:
        """Net financial assets + non-financial assets, by institution."""
        nfa = self._nfa_all()
        return {inst: nfa[inst] + sum(self._nonfin.get(inst, {}).values()) for inst in self._reported(
            {i: v for i, v in self._nonfin.items() if v})}

    def revaluation(self, label: str) -> dict[str, dict[str, float]]:
        """Holding gains recorded for month `label`: institution -> instrument -> signed gain."""
        return copy.deepcopy(self._reval.get(label, {}))

    def revalue(self, institution: str, sub: str, instrument: str, new_value: float, label: str,
                counterpart: tuple[str, str] | str | None = None) -> float:
        """A-FS-2. Set a holding to `new_value` and record the holding gain under revaluation[label][institution]; this is not
        a flow, so net lending (I-1) and I-3 are untouched (i3_gaps takes the gain out).

        A financial instrument: the issuer's other side moves by the same amount, so I-2 holds. `counterpart` is that side,
        `(institution, sub)` or "institution:sub"; omitting it raises. A non-financial asset (an instrument not in
        INSTRUMENTS): the value of nonfin[institution][instrument] is set, no counterpart. Returns the signed gain of
        `institution` (positive raises its net worth)."""
        new_value = float(new_value)
        if not math.isfinite(new_value):
            raise ValueError(f"revalue: non-finite value {new_value!r}")
        rec = self._reval.setdefault(label, {})
        if instrument not in INSTRUMENTS:
            old = self._nonfin.get(institution, {}).get(instrument, 0.0)
            gain = new_value - old
            self._nonfin.setdefault(institution, {})[instrument] = new_value
            rec.setdefault(institution, {})
            rec[institution][instrument] = rec[institution].get(instrument, 0.0) + gain
            return gain
        if counterpart is None:
            raise ValueError(f"revalue of financial instrument {instrument!r} at {institution}/{sub} needs a counterpart "
                             f"(the issuer's side moves by the same amount, I-2)")
        if isinstance(counterpart, str):
            c_inst, _, c_sub = counterpart.partition(":")
            c_sub = c_sub or "main"
        else:
            c_inst, c_sub = counterpart
        if label not in self._nfa_open:                       # the month's opening net financial assets, as `apply` does
            self._nfa_open[label] = self._nfa_all()
        old = self.balance(institution, instrument, sub=sub)
        delta = new_value - old
        side_h = self._get_side(institution, sub, instrument)
        side_c = self._get_side(c_inst, c_sub, instrument)
        c_old = self.balance(c_inst, instrument, sub=c_sub)
        c_delta = delta if side_h != side_c else -delta       # opposite sides move together, the same side moves against
        self._set_balance(institution, sub, instrument, new_value, side=side_h)
        self._set_balance(c_inst, c_sub, instrument, c_old + c_delta, side=side_c)
        gain = delta if side_h == "asset" else -delta
        c_gain = c_delta if side_c == "asset" else -c_delta
        rec.setdefault(institution, {})
        rec[institution][instrument] = rec[institution].get(instrument, 0.0) + gain
        rec.setdefault(c_inst, {})
        rec[c_inst][instrument] = rec[c_inst].get(instrument, 0.0) + c_gain
        return gain

    def i3_gaps(self, label: str) -> dict[str, float]:
        """I-3 (D2 §3), report only: per institution, the change in net financial assets over the month less net
        lending from current posts and capital transfers. A non-zero gap is a current flow posted without its
        financial leg (or the reverse); nothing is invented to close it."""
        if label not in self._nfa_open:
            return {inst: 0.0 for inst in self._reported()}
        now = self._nfa_all()
        nl = self.net_lending(label)
        cap = self._capital.get(label, {})
        rev = self._reval.get(label, {})                      # holding gains are not flows (A-FS-2)
        opened = self._nfa_open[label]
        return {
            inst: float(now[inst] - opened.get(inst, 0.0) - nl.get(inst, 0.0) - cap.get(inst, 0.0)
                        - sum(rev.get(inst, {}).get(i, 0.0) for i in INSTRUMENTS))
            for inst in self._reported(nl)
        }

    def apply(self, posts: list[dict], label: str) -> None:
        """Apply a list of posts for month label.
        Current flows (no instrument) change net lending.
        Financial flows (instrument given) move that instrument between balance sheets.
        With leg rules (set_legs) the financial legs of every post are added after it, tagged "leg_of" (T-0052).
        """
        if label not in self._posts_by_label:
            self._posts_by_label[label] = []
        self.label_hint = label
        if self._legs is not None:
            with_legs: list[dict] = []
            for p in posts:
                with_legs.append(p)
                legs = self.legs_for(p, label)
                with_legs.extend(legs)
                if legs:
                    tot = self._leg_totals.setdefault(label, {})
                    tot[p["kind"]] = tot.get(p["kind"], 0.0) + sum(float(g["amount_lakh"]) for g in legs)
                if p.get("engine") == "econ_m" and p["kind"].startswith(("wage:", "tax:", "gov_purchase:", "transfer:")):
                    yr = self._year_posts.setdefault(label[:4], {"months": [], "kinds": {}})
                    if label not in yr["months"]:
                        yr["months"].append(label)
                    yr["kinds"][p["kind"]] = yr["kinds"].get(p["kind"], 0.0) + float(p["amount_lakh"])
            posts = with_legs
        self._posts_by_label[label].extend(posts)

        if label not in self._nfa_open:
            self._nfa_open[label] = self._nfa_all()
        if label not in self._net_lending:
            self._net_lending[label] = {inst: 0.0 for inst in LEGACY_INSTITUTIONS}
            self._capital[label] = {inst: 0.0 for inst in LEGACY_INSTITUTIONS}

        for p in posts:
            frm = p["frm"]
            to = p["to"]
            amt = float(p["amount_lakh"])
            instr = p.get("instrument")
            sub = p.get("sub")
            if isinstance(sub, dict):
                frm_sub = sub.get("frm_sub", "main")
                to_sub = sub.get("to_sub", "main")
            elif isinstance(sub, str):
                frm_sub = "main"
                to_sub = sub
            else:
                frm_sub = "main"
                to_sub = "main"

            if not instr:
                if p.get("capital"):
                    # Capital transfer: moves net worth, not net lending (D2 §3)
                    self._capital[label][to] = self._capital[label].get(to, 0.0) + amt
                    self._capital[label][frm] = self._capital[label].get(frm, 0.0) - amt
                else:
                    # Current flow
                    self._net_lending[label][to] = self._net_lending[label].get(to, 0.0) + amt
                    self._net_lending[label][frm] = self._net_lending[label].get(frm, 0.0) - amt
            else:
                # Financial flow. direction: "transfer" | "increase" | "decrease"; default is a transfer when both
                # sides hold the instrument on the same side of the balance sheet, an increase when they differ.
                side_frm = self._get_side(frm, frm_sub, instr)
                side_to = self._get_side(to, to_sub, instr)
                direction = p.get("direction") or ("transfer" if side_frm == side_to else "increase")
                if direction not in ("transfer", "increase", "decrease"):
                    raise ValueError(f"unknown post direction {direction!r}")
                bal_frm = self.balance(frm, instr, sub=frm_sub)
                bal_to = self.balance(to, instr, sub=to_sub)
                d_frm = {"transfer": -amt, "increase": amt, "decrease": -amt}[direction]
                d_to = {"transfer": amt, "increase": amt, "decrease": -amt}[direction]
                self._set_balance(frm, frm_sub, instr, bal_frm + d_frm, side=side_frm)
                self._set_balance(to, to_sub, instr, bal_to + d_to, side=side_to)

    def physical(self, account: str) -> dict:
        """Physical account state and history."""
        return self._physical.get(account, {"stock": 0.0, "history": {}})

    def open_physical(self, account: str, stock: float) -> None:
        """Set the opening stock of a physical account (no flows)."""
        self._physical[account] = {"stock": float(stock), "history": {}}

    def post_physical(self, account: str, label: str, **flows) -> None:
        """Post a physical account movement (e.g. rice harvest, imports, consumption)."""
        if account not in self._physical:
            self._physical[account] = {"stock": 0.0, "history": {}}

        prev_stock = float(self._physical[account]["stock"])

        if account == "rice":
            harvest = float(flows.get("harvest", 0.0))
            imports = float(flows.get("imports", 0.0))
            consumption = float(flows.get("consumption", 0.0))
            losses = float(flows.get("losses", 0.0))
            exports = float(flows.get("exports", 0.0))
            expected_stock = prev_stock + harvest + imports - consumption - losses - exports
        elif account == "population":
            births = float(flows.get("births", 0.0))
            deaths = float(flows.get("deaths", 0.0))
            departures = float(flows.get("departures", 0.0))
            returns = float(flows.get("returns", 0.0))
            expected_stock = prev_stock + births - deaths - departures + returns
        else:
            additions = float(flows.get("inflow", 0.0) + flows.get("additions", 0.0))
            subtractions = float(flows.get("outflow", 0.0) + flows.get("subtractions", 0.0))
            expected_stock = prev_stock + additions - subtractions

        if "stock" in flows:
            actual_stock = float(flows["stock"])
        else:
            actual_stock = expected_stock

        self._physical[account]["stock"] = actual_stock
        self._physical[account]["history"][label] = {
            "prev_stock": prev_stock,
            "expected_stock": expected_stock,
            "actual_stock": actual_stock,
            "flows": flows,
        }

    def negative_stocks(self, label: str) -> list[dict]:
        """Balances below zero found by the last check(label) (a warning, not an error: T-0048 item 7)."""
        return [dict(row) for row in self._negative.get(label, [])]

    def overdrafts(self, label: str) -> list[dict]:
        """Declared overdrafts (params/ledger_legs.yaml overdraft_ok, A-LD4) found by the last check(label): settlement
        balances that run below zero because the flows that refill them are not posted yet."""
        return [dict(row) for row in self._overdrafts.get(label, [])]

    def check(self, label: str) -> None:
        """Check invariants I-1 to I-4 (D2 §5). Tolerance 1e-9 relative; raise InvariantError."""
        # F10: a non-finite balance passes the sums below (abs(nan) > tol is False), and an unknown institution or
        # instrument is never summed, so all of these raise here. A negative stock is listed as a warning.
        negative: list[dict] = []
        overdrafts: list[dict] = []
        for inst, subs in self._balances.items():
            if inst not in INSTITUTIONS:
                raise InvariantError(f"unknown institution {inst!r} holds balances in {label}")
            for sub, instrs in subs.items():
                for instr, amt in instrs.items():
                    if instr not in INSTRUMENTS:
                        raise InvariantError(f"unknown instrument {instr!r} at {inst}/{sub} in {label}")
                    if not math.isfinite(amt):
                        raise InvariantError(f"non-finite balance {amt!r} at {inst}/{sub}/{instr} in {label}")
                    if amt < -1e-9:
                        row = {"institution": inst, "sub": sub, "instrument": instr, "amount_lakh": round(amt, 2)}
                        (overdrafts if (inst, instr, sub) in self._overdraft_ok else negative).append(row)
        self._negative[label] = negative
        self._overdrafts[label] = overdrafts

        # I-1: Every post has both sides; Σ over institutions of net lending = 0 (relative 1e-9)
        nl = self.net_lending(label)
        sum_nl = sum(nl.values())
        scale_nl = max(1.0, sum(abs(v) for v in nl.values()))
        if abs(sum_nl) > 1e-9 * scale_nl:
            posts = self._posts_by_label.get(label, [])
            raise InvariantError(
                f"I-1 failed: net lending does not sum to zero in {label} (sum={sum_nl}, scale={scale_nl}). Posts: {posts}"
            )

        # I-2: Each instrument: Σ assets = Σ liabilities (tolerance 1e-9)
        for instr in INSTRUMENTS:
            assets = 0.0
            liabilities = 0.0
            for inst in INSTITUTIONS:
                for sub, instrs in self._balances.get(inst, {}).items():
                    amt = instrs.get(instr, 0.0)
                    if amt == 0.0:
                        continue
                    side = self._get_side(inst, sub, instr)
                    if side == "asset":
                        assets += amt
                    else:
                        liabilities += amt
            scale_i = max(1.0, abs(assets), abs(liabilities))     # T-0065: abs(), so a large negative pair (households' deposits) gets its relative tolerance too
            if abs(assets - liabilities) > 1e-9 * scale_i:
                posts = self._posts_by_label.get(label, [])
                raise InvariantError(
                    f"I-2 failed: instrument '{instr}' unbalanced in {label} (assets={assets}, liabilities={liabilities}). Posts: {posts}"
                )

        # I-3: stocks follow flows. Report only this phase: see i3_gaps(label); the engines post some current flows
        # without their financial leg, so a gap here is a MISSING-FLOW, not an error.

        # I-4: Physical accounts close (tolerance 1e-9)
        for account, data in self._physical.items():
            if label in data.get("history", {}):
                h = data["history"][label]
                expected = h["expected_stock"]
                actual = h["actual_stock"]
                scale_p = max(1.0, abs(expected), abs(actual))
                if abs(actual - expected) > 1e-9 * scale_p:
                    posts = self._posts_by_label.get(label, [])
                    raise InvariantError(
                        f"I-4 failed: physical account '{account}' does not close in {label}: "
                        f"expected stock {expected}, actual stock {actual}. Posts: {posts}"
                    )

    def to_plain(self) -> dict:
        return {
            "balances": copy.deepcopy(self._balances),
            "sides": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in self._sides.items()},
            "net_lending": copy.deepcopy(self._net_lending),
            "capital": copy.deepcopy(self._capital),
            "physical": copy.deepcopy(self._physical),
            "year_posts": copy.deepcopy(self._year_posts),
            **({"revaluation": copy.deepcopy(self._reval)} if self._reval else {}),     # D22 G0: only when used, so old files are unchanged
            **({"nonfin": copy.deepcopy(self._nonfin)} if self._nonfin else {}),
        }

    @classmethod
    def from_plain(cls, d: dict) -> Ledger:
        ledger = cls(opening={})
        ledger._balances = copy.deepcopy(d.get("balances", {}))
        sides_raw = d.get("sides", {})
        ledger._sides = {}
        for k_str, v in sides_raw.items():
            parts = k_str.split("|")
            if len(parts) == 3:
                ledger._sides[(parts[0], parts[1], parts[2])] = v
        ledger._net_lending = copy.deepcopy(d.get("net_lending", {}))
        ledger._capital = copy.deepcopy(d.get("capital", {}))
        ledger._physical = copy.deepcopy(d.get("physical", {}))
        ledger._year_posts = copy.deepcopy(d.get("year_posts", {}))
        ledger._reval = copy.deepcopy(d.get("revaluation", {}))
        ledger._nonfin = copy.deepcopy(d.get("nonfin", {}))
        return ledger


# ------------------------------------------------------------------------------------------------------ I-5 and I-6
I6_KEYS = {"wage:private": "wage", "wage:public": "wage_public", "tax:direct": "tax_direct",
           "tax:indirect": "tax_indirect", "gov_purchase:budget": "gov_purchase", "transfer:other": "transfer"}


def load_owners(path: Path | None = None) -> dict:
    """params/stock_owners.yaml (T-0052): the owner of each stock, the other figures, the known I-5 and I-6 conflicts."""
    return yaml.safe_load(Path(path or OWNERS_PATH).read_text(encoding="utf-8"))


def audit_read(world, path: str):
    """An audit read of a World path: the real state first, then the shadow store. Report-only: the result goes into
    ledger.month["i5"] and ["i6"] and never into an indicator, event, draw or another engine's input, so it cannot leak a
    shadow value into canon (D11 R2). KeyError if the path is in neither store."""
    parts = path.split(".")
    for store in (world.state, getattr(world, "shadow", {})):
        curr: Any = store
        for k in parts:
            if isinstance(curr, dict) and k in curr:
                curr = curr[k]
            else:
                curr = None
                break
        if curr is not None:
            return curr
    raise KeyError(path)


def _rel(a: float, b: float) -> float:
    return abs(a - b) / max(abs(a), abs(b), 1.0)


def check_totals(world, label: str, ledger: "Ledger | None" = None, strict: bool = False,
                 known: list[dict] | None = None, tol_i5: float = 1e-6, tol_i6: float = 1e-9) -> dict:
    """I-5 (totals agree across engines) and I-6 (December: the posted months of econ_m against econ's year), D2 section 5.

    I-5, tolerance `tol_i5` (relative):
      population: demography's cohort total against the legacy population engine against the annual econ model's
      per-head denominator (econ.states[year].population, thousand), for the values that exist;
      output: econ_m's crop-sector values against agriculture's crop value, where agriculture publishes one.
    I-6, December only, `tol_i6`: the ledger's sum of the year's econ_m posts per flow against econ's annual flow for the
    year (monthly.annual_flows of the published plan). Not applicable when econ_m posted nothing that year (shadow).

    Returns {"i5": {...}, "i6": {...}, "failures": [{"check", "pair", "rel", "known"}]}. With `strict` a failure not in
    `known` (stock_owners.yaml known_conflicts: {"check", "pair"}) raises InvariantError; otherwise it is report-only."""
    import numpy as np

    known_set = {(k["check"], frozenset(k["pair"])) for k in (known or [])}
    failures: list[dict] = []

    def compare(check: str, values: dict[str, float], tol: float) -> dict:
        names = sorted(values)
        out = {"values": {k: round(v, 6) for k, v in values.items()}, "diffs": {}}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                rel = _rel(values[a], values[b])
                bad = rel > tol
                out["diffs"][f"{a}~{b}"] = {"rel": rel, "fail": bad}
                if bad:
                    failures.append({"check": check, "pair": [a, b], "rel": rel,
                                     "known": (check, frozenset((a, b))) in known_set})
        return out

    year = int(label[:4])
    # population
    pops: dict[str, float] = {}
    try:
        pops["demography"] = float(np.sum(audit_read(world, "demography.N")))
    except KeyError:
        pass
    try:
        pops["population"] = float(audit_read(world, "population.total"))
    except KeyError:
        pass
    econ_eng = getattr(world, "by_key", {}).get("econ")
    st = (getattr(econ_eng, "states", None) or {}).get(year)
    if st is not None and getattr(st, "population", None) is not None:
        pops["econ"] = float(np.sum(st.population)) * 1000.0
    i5: dict[str, Any] = {"population": compare("population", pops, tol_i5) if len(pops) > 1 else
                          {"applicable": False, "values": pops}}

    # output: crop sectors
    try:
        crop = audit_read(world, "agriculture.food.crop_value_lakh")
    except KeyError:
        crop = None
    if crop is None:
        i5["output"] = {"applicable": False, "reason": "agriculture publishes no crop value by sector yet"}
    else:
        try:
            sm = audit_read(world, "econ_m.sector_month")
        except KeyError:
            sm = None
        if not sm or sm.get("label") != label:
            i5["output"] = {"applicable": False, "reason": "econ_m has no sector month this month"}
        else:
            em = {s: float(sm["sectors"][s]["value_lakh"]) for s in crop}
            i5["output"] = compare("output", {"econ_m": sum(em.values()), "agriculture": float(sum(crop.values()))}, tol_i5)

    # I-6, December only
    i6: dict[str, Any] = {"applicable": False}
    if label[5:7] == "12":
        yp = (ledger._year_posts.get(str(year)) if ledger is not None else None)
        if not yp:
            i6 = {"applicable": False, "reason": "econ_m posted nothing to the ledger this year (shadow)"}
        else:
            eng = getattr(world, "by_key", {}).get("econ")
            st = (getattr(eng, "states", None) or {}).get(year)
            realised = (getattr(st, "meta", None) or {}).get("realised") if st is not None else None
            flows, i6, source = None, {"applicable": False}, "realised"
            try:
                from ..econ import monthly
                view = eng.plan_view(world, year) if hasattr(eng, "plan_view") else None
                if view is None:
                    view = audit_read(world, "econ.plan")
                planned = monthly.annual_flows(view.plan, view)          # the PlanView carries the model parameters
            except Exception as exc:                                     # no plan on this World
                planned, i6 = None, {"applicable": False, "reason": f"no plan to compare with ({exc!r})"}
            if realised is not None:
                flows = {k: np.asarray(v, float) for k, v in realised.items()}      # econ's closed year, as the months gave it
            elif planned is not None:
                flows, source = planned, "plan"
            if flows is not None:
                rows = {}
                for kind, key in I6_KEYS.items():
                    ann = float(np.asarray(flows[key])[0]) * monthly.LAKH_PER_CRORE
                    posted = float(yp["kinds"].get(kind, 0.0))
                    rel = _rel(posted, ann)
                    rows[kind] = {"posted_lakh": round(posted, 6), "annual_lakh": round(ann, 6), "rel": rel}
                    if planned is not None:
                        pl = float(np.asarray(planned[key])[0]) * monthly.LAKH_PER_CRORE
                        rows[kind]["planned_lakh"] = round(pl, 6)            # the shocks of the year: realised against plan
                    if rel > tol_i6 and (posted > 0.0 or ann > 0.0):
                        failures.append({"check": "i6", "pair": ["econ_m", "econ"], "rel": rel,
                                         "known": ("i6", frozenset(("econ_m", "econ"))) in known_set, "flow": kind})
                i6 = {"applicable": True, "against": source, "months_posted": len(yp["months"]), "flows": rows}
    result = {"i5": i5, "i6": i6, "failures": failures}
    unknown = [f for f in failures if not f["known"]]
    if strict and unknown:
        raise InvariantError(
            "I-5/I-6 failed in " + label + ": " + "; ".join(
                f"{f['check']} {f['pair'][0]}~{f['pair'][1]} rel={f['rel']:.3g}" for f in unknown))
    return result


# ------------------------------------------------------------------------------------ T-0096: the money-stock re-basing
def _rebase_targets(ledger: "Ledger", cfg: dict) -> dict:
    """T-0096 (D15 phase 1 item 4, A-FL-3): the holdings the re-basing sets, from the notes in issue (rbk currency) and the
    deposits households and firms hold together. Reads balances only through `ledger.balance(..., sub="main")`."""
    n = ledger.balance("rbk", "currency", sub="main")
    dsum = ledger.balance("hh", "deposits", sub="main") + ledger.balance("firm", "deposits", sub="main")
    firm_c = float(cfg["firm_notes_share"]) * n
    hh_d = float(cfg["hh_deposit_share"]) * dsum
    return {"N": n, "Dsum": dsum, "firm_currency": firm_c, "gov_currency": 0.0, "hh_currency": n - firm_c,
            "hh_deposits": hh_d, "firm_deposits": dsum - hh_d}


def rebase_hh_money(ledger: "Ledger", cfg: dict) -> float:
    """The households' notes plus deposits (Rs lakh) once `rebase_posts` has been applied: (1 - firm_notes_share) x N
    + hh_deposit_share x Dsum."""
    t = _rebase_targets(ledger, cfg)
    return float(t["hh_currency"] + t["hh_deposits"])


def rebase_posts(ledger: "Ledger", cfg: dict) -> list[dict]:
    """T-0096: the posts that move the pre-1956 artefact out of the money stock, once. Households hand notes and
    deposits to the firms and the government's notes to zero; each financial transfer has a capital post of the same
    amount so I-3 stays at zero. A transfer that would be negative is posted the other way round."""
    t = _rebase_targets(ledger, cfg)
    cur_firm = t["firm_currency"] - ledger.balance("firm", "currency", sub="main")
    cur_gov = t["gov_currency"] - ledger.balance("gov", "currency", sub="main")
    dep_firm = t["firm_deposits"] - ledger.balance("firm", "deposits", sub="main")
    kind = "rebase:money_stock"
    out: list[dict] = []

    def move(instrument: str, who: str, amount: float) -> float:
        amount = round(amount, 6)
        if abs(amount) < 1e-9:
            return 0.0
        frm, to = ("hh", who) if amount > 0 else (who, "hh")
        out.append({"kind": kind, "frm": frm, "to": to, "amount_lakh": abs(amount), "instrument": instrument,
                    "direction": "transfer", "engine": "ledger"})
        return amount

    def capital(who: str, amount: float) -> None:
        amount = round(amount, 6)
        if abs(amount) < 1e-9:
            return
        frm, to = ("hh", who) if amount > 0 else (who, "hh")
        out.append({"kind": kind, "frm": frm, "to": to, "amount_lakh": abs(amount), "capital": True, "engine": "ledger"})

    a = move("currency", "firm", cur_firm)
    b = move("currency", "gov", cur_gov)
    c = move("deposits", "firm", dep_firm)
    capital("firm", a + c)
    capital("gov", b)
    return out


# ------------------------------------------------------------------------------------ T-0101: the deposit accounts squared
def deposit_gaps(ledger: "Ledger") -> dict:
    """T-0101: holders less issuer, Rs lakh. `main`: hh + firm + se deposits less the banks' `main` liability; `treasury`: the
    government's treasury account less the RBK's `gov_treasury`; `development_fund`: the government's other deposit
    sub-accounts less the banks' `development_fund` liability."""
    main = (ledger.balance("hh", "deposits", sub="main") + ledger.balance("firm", "deposits", sub="main")
            + ledger.balance("se", "deposits", sub="main") - ledger.balance("bank", "deposits", sub="main"))
    treasury = ledger.balance("gov", "deposits", sub="treasury") - ledger.balance("rbk", "deposits", sub="gov_treasury")
    fund = sum(float(v.get("deposits", 0.0)) for sub, v in ledger._balances.get("gov", {}).items()
               if sub != "treasury" and "deposits" in v) - ledger.balance("bank", "deposits", sub="development_fund")
    return {"main": float(main), "treasury": float(treasury), "development_fund": float(fund)}


def square_deposit_posts(ledger: "Ledger") -> list[dict]:
    """T-0101: the posts that square the three deposit gaps once (kind `rebase:deposit_accounts`). Only issuer-side
    liabilities and the settlement in reserves move, so no institution's net financial assets change."""
    g = deposit_gaps(ledger)
    kind = "rebase:deposit_accounts"
    out: list[dict] = []

    def post(instrument: str, direction: str, frm: str, frm_sub: str, to: str, to_sub: str, amount: float) -> None:
        amount = round(amount, 6)
        if abs(amount) < 1e-9:
            return
        if amount < 0:
            if direction == "transfer":
                frm, frm_sub, to, to_sub = to, to_sub, frm, frm_sub
            else:
                direction = "decrease"
            amount = -amount
        out.append({"kind": kind, "frm": frm, "to": to, "amount_lakh": amount, "instrument": instrument,
                    "direction": direction, "engine": "ledger", "sub": {"frm_sub": frm_sub, "to_sub": to_sub}})

    post("deposits", "transfer", "bank", "development_fund", "bank", "main", -g["development_fund"])
    post("deposits", "transfer", "rbk", "gov_treasury", "bank", "main", -g["treasury"])
    post("reserves", "increase", "bank", "at_rbk", "rbk", "bank_balances", -g["treasury"])
    return out
