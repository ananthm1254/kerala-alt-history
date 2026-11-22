"""The floor (D29, packet P2 of D27): the user in the House as a minister, the Leader of the House or the Speaker.

A `Floor` is built each month from the steering file's `parliament` block (world/engines/legislature.py) and handed to the Legislature
(`leg._floor`). The Legislature calls it at six points: the session opening, before each sitting, the bill queue, a bill stage, the
select-committee referral, and the Speaker's business (admission, suspension, casting vote, guillotine). Every hook is a no-op without a
Floor, so a run without the block replays exactly.

A halt the Floor asks for (`leg._floor_halt`) stops the month's remaining sittings; the adapter makes it `world.halt`. `world resume YYYY` steps the
halted month again with the decision in the file (A-PA-1, A-RS-1): every draw before the halt point is the same, so the decision acts there.

Decisions the floor takes at marks are logged in `leg.floor_log` (saved with the Legislature's state, created on first use), so a deferral
holds for the rest of its session across months.
"""
from __future__ import annotations

ROLES = ("minister", "leader_of_house", "speaker")
STAGES = ("introduce", "consider", "clauses", "third")
DECISIONS = ("proceed", "withdraw", "defer", "concede")
BLOCK_KEYS = {"role", "accepted", "halt", "order", "defer", "withdraw", "select_committee", "sittings_add", "guillotine", "marks",
              "decisions", "speaker", "sittings", "note"}
ROLE_KEYS = {"as", "portfolio", "office_holder", "from"}
SPEAKER_KEYS = {"adjournment_admit", "suspend", "casting", "guillotine"}
SESSION_KINDS = ("spring", "budget", "winter")
STAGE_OF = {"agenda": "introduce", "introduced": "consider", "reported": "consider", "considered": "clauses", "third": "third"}


def validate(block) -> list[str]:
    """Errors in a steering file's `parliament` block (steer.validate raises on the first)."""
    errs: list[str] = []
    if not isinstance(block, dict):
        return ["parliament must be a mapping"]
    for k in block:
        if k not in ("role", "sessions", "halt_sessions", "note"):
            errs.append(f"parliament: unknown key '{k}'")
    hs = block.get("halt_sessions")
    if hs is not None and not (isinstance(hs, list) and all(x in SESSION_KINDS for x in hs)):
        errs.append(f"parliament.halt_sessions must be a list of {', '.join(SESSION_KINDS)}")
    if block.get("role") is not None:
        errs += _role_errs(block["role"], "parliament.role")
    for sid, b in (block.get("sessions") or {}).items():
        w = f"parliament.sessions.{sid}"
        if not isinstance(b, dict):
            errs.append(f"{w} must be a mapping")
            continue
        for k in b:
            if k not in BLOCK_KEYS:
                errs.append(f"{w}: unknown key '{k}'")
        if b.get("role") is not None:
            errs += _role_errs(b["role"], f"{w}.role")
        if b.get("halt", "session") not in ("session", "sittings"):
            errs.append(f"{w}.halt must be session or sittings")
        for k in ("order", "defer", "withdraw", "guillotine"):
            if k in b and not (isinstance(b[k], list) and all(isinstance(x, str) for x in b[k])):
                errs.append(f"{w}.{k} must be a list of bill keys")
        if "select_committee" in b and not (isinstance(b["select_committee"], dict)
                                            and all(isinstance(v, bool) for v in b["select_committee"].values())):
            errs.append(f"{w}.select_committee maps bill keys to true or false")
        if "sittings_add" in b and not (isinstance(b["sittings_add"], int) and 0 <= b["sittings_add"] <= 20):
            errs.append(f"{w}.sittings_add must be an integer 0-20")
        for m in b.get("marks") or []:
            if not (isinstance(m, dict) and isinstance(m.get("bill"), str) and m.get("stage") in STAGES):
                errs.append(f"{w}.marks: each is {{bill, stage}} with stage one of {', '.join(STAGES)}")
        for k, d in (b.get("decisions") or {}).items():
            if ":" not in str(k) or str(k).rsplit(":", 1)[1] not in STAGES or d not in DECISIONS:
                errs.append(f"{w}.decisions: '{k}: {d}' must be '<bill>:<stage>': one of {', '.join(DECISIONS)}")
        sp = b.get("speaker")
        if sp is not None:
            if not isinstance(sp, dict) or any(k not in SPEAKER_KEYS for k in sp):
                errs.append(f"{w}.speaker keys are {', '.join(sorted(SPEAKER_KEYS))}")
            else:
                a = sp.get("adjournment_admit")
                if a is not None and not (isinstance(a, (int, float)) and 0 <= a <= 1):
                    errs.append(f"{w}.speaker.adjournment_admit must be 0-1")
                if sp.get("casting", "against") not in ("against", "for"):
                    errs.append(f"{w}.speaker.casting must be against or for")
                if sp.get("guillotine", "accept") not in ("accept", "refuse"):
                    errs.append(f"{w}.speaker.guillotine must be accept or refuse")
                if "suspend" in sp and not isinstance(sp["suspend"], bool):
                    errs.append(f"{w}.speaker.suspend must be true or false")
        if "sittings" in b and not isinstance(b["sittings"], dict):
            errs.append(f"{w}.sittings maps sitting numbers to directives")
    return errs


def _role_errs(r, where) -> list[str]:
    if not isinstance(r, dict) or r.get("as") not in ROLES:
        return [f"{where}: as must be one of {', '.join(ROLES)}"]
    errs = [f"{where}: unknown key '{k}'" for k in r if k not in ROLE_KEYS]
    if r["as"] == "minister" and not r.get("portfolio"):
        errs.append(f"{where}: a minister needs a portfolio")
    return errs


class Floor:
    def __init__(self, block: dict | None, autonomous: bool = False, concede: tuple = (0.15, 0.10)):
        self.block = dict(block or {})
        self.autonomous = bool(autonomous)
        self.concede_controversy, self.concede_dilution = concede

    # ------------------------------------------------------------------ the session and the role
    def session(self, sid: str) -> dict:
        return dict((self.block.get("sessions") or {}).get(sid) or {})

    def role(self, sid: str, label: str) -> dict | None:
        r = self.session(sid).get("role")
        if r:
            return dict(r)
        r = self.block.get("role")
        if r and str(r.get("from", "0000-00")) <= label:
            return dict(r)
        return None

    @staticmethod
    def office_holder(leg, role: dict) -> str:
        if role.get("office_holder"):
            return str(role["office_holder"])
        if role["as"] == "speaker":
            return leg.house.speaker_name() or "the Speaker"
        if role["as"] == "minister":
            return leg._minister_for(role["portfolio"])
        return leg.house.pm or "the Prime Minister"

    @staticmethod
    def office(role: dict) -> str:
        return {"speaker": "the Speaker", "leader_of_house": "the Leader of the House",
                "minister": f"the Minister for {role.get('portfolio', '')}"}[role["as"]]

    def can(self, b, role: dict | None, leg=None) -> bool:
        """The role may direct this bill: the Leader every government bill, a minister those of the portfolio or that the minister
        sponsors (routine bills carry no portfolio), the Speaker none."""
        if not role or not b.is_gov() or b.kind in ("appropriation", "finance"):
            return False
        if role["as"] == "leader_of_house":
            return True
        if role["as"] == "minister":
            p = str(role.get("portfolio", "")).lower()
            if p and p in str(b.portfolio).lower():
                return True
            return leg is not None and bool(b.sponsor) and b.sponsor == self.office_holder(leg, role)
        return False

    # ------------------------------------------------------------------ halts
    def halts_at(self, sid: str) -> bool:
        """The session's kind is one the run halts at: `parliament.halt_sessions` (user, 2026-11-22: from 1962 only the budget session,
        answered with the June budget halt); absent, every session halts (the 1959-61 runs). Special sessions always halt."""
        hs = self.block.get("halt_sessions")
        if hs is None:
            return True
        kind = str(sid).split("-", 1)[1] if "-" in str(sid) else str(sid)
        return kind.startswith("special") or kind in hs

    def opening_halt(self, sid: str, label: str) -> bool:
        return ((not self.autonomous) and self.role(sid, label) is not None and self.halts_at(sid)
                and not self.session(sid).get("accepted"))

    def sitting_halt(self, sid: str, label: str, n: int) -> bool:
        blk = self.session(sid)
        return (not self.autonomous and self.role(sid, label) is not None and blk.get("halt") == "sittings"
                and str(n) not in {str(k) for k in (blk.get("sittings") or {})})

    def mark(self, sid: str, label: str, key: str, stage: str) -> tuple[bool, str | None]:
        """(marked, decision): a marked stage and the decision for it (None while unanswered)."""
        if self.role(sid, label) is None:
            return False, None
        blk = self.session(sid)
        if not any(m.get("bill") == key and m.get("stage") == stage for m in blk.get("marks") or []):
            return False, None
        return True, (blk.get("decisions") or {}).get(f"{key}:{stage}")

    # ------------------------------------------------------------------ directives
    def _list(self, sid, label, k, sitting: int | None = None) -> list:
        blk = self.session(sid)
        out = list(blk.get(k) or [])
        if sitting is not None:
            st = (blk.get("sittings") or {}).get(str(sitting)) or (blk.get("sittings") or {}).get(sitting) or {}
            out = list(st.get(k) or out)
        return out

    def order(self, sid, label, sitting=None) -> list:
        return self._list(sid, label, "order", sitting)

    def deferred(self, sid, label) -> set:
        return set(self._list(sid, label, "defer"))

    def withdrawn(self, sid, label) -> list:
        return self._list(sid, label, "withdraw")

    def guillotine(self, sid, label) -> list:
        r = self.role(sid, label)
        return self._list(sid, label, "guillotine") if r and r["as"] == "leader_of_house" else []

    def sittings_add(self, sid, label) -> int:
        r = self.role(sid, label)
        return int(self.session(sid).get("sittings_add") or 0) if r and r["as"] == "leader_of_house" else 0

    def select_committee(self, sid, label, key) -> bool | None:
        return (self.session(sid).get("select_committee") or {}).get(key)

    def speaker(self, sid, label) -> dict:
        r = self.role(sid, label)
        return dict(self.session(sid).get("speaker") or {}) if r and r["as"] == "speaker" else {}


# ---------------------------------------------------------------------- briefs
def order_paper(leg, sid: str) -> list[dict]:
    """Every bill before the House with what the user needs to order it."""
    from . import votes as V
    rows = []
    for k in leg.order:
        b = leg.bills[k]
        if b.status != "open" or b.kind in ("private", "private_resolution", "appropriation", "finance") or b.stage in ("assent",):
            continue
        cid = b.notes.split(":", 1)[1] if str(b.notes).startswith("catalogue:") else None
        row = {"bill": b.key, "title": b.title, "stage": b.stage, "next": STAGE_OF.get(b.stage, b.stage), "sponsor": b.sponsor,
               "portfolio": b.portfolio, "priority": b.priority, "controversy": round(float(b.controversy), 2),
               "hours_next": round(float(b.hours_left), 1), "support": round(float(V.expected_support(leg.house, b, leg.sq, leg.P)), 3),
               "canon_session": b.canon_session or None, "pinned": leg._pinned(b), "routine": b.routine, "earliest": b.earliest or None}
        if b.routine and not leg._pinned(b):         # B4 (A-LG-B10): a routine bill is paper unless given effects at the halt
            from .bills import routine_levers
            row["levers"] = routine_levers(b.title)
            row["paper"] = True
        if cid:
            row["catalogue"] = cid
            try:
                from ..world import acts_contract as ac
                from ..world.catalogue import Catalogue
                e = Catalogue.load().by_id.get(cid)
                row["open_builds"] = ac.open_builds(e) if e else []
            except Exception:
                row["open_builds"] = []
        rows.append(row)
    return rows


def mark_brief(leg, b) -> dict:
    from . import votes as V
    ln = V.lines(leg.house, b, leg.sq, leg.P)
    seats = leg.house.seats()
    aye = sum(seats.get(k, 0) for k, v in ln.items() if v == "aye")
    no = sum(seats.get(k, 0) for k, v in ln.items() if v == "no")
    return {"bill": b.key, "title": b.title, "stage": STAGE_OF.get(b.stage, b.stage), "lines": ln,
            "seats_on_line": {"aye": aye, "no": no}, "support": round(float(V.expected_support(leg.house, b, leg.sq, leg.P)), 3),
            "controversy": round(float(b.controversy), 2), "dilution": round(float(b.dilution), 2),
            "amendments": dict(b.amendments), "divisions": len(b.divisions)}
