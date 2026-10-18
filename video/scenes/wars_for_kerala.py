"""The Wars for Kerala, 1757-1799: one manim scene per chapter (Seg0 = cold open and title, SegP, Seg1-Seg5, SegE).

Rendered by video/pipeline/make_wars_for_kerala.py, which writes the params file (KV_PARAMS) for each segment: the
segment's start in the video, the narration offset, word times, basemaps, illustrations and the gazetteer. The shot
list is video/shotlists/wars-for-kerala-1757-1799.yaml; every number shown comes from the canon or the sim runs it
names. Render with --transparent: terrain and paintings are drawn by pipeline/mapcam.py from the track.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from manim import (DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromCenter, Indicate,  # noqa: E402
                   ReplacementTransform, Transform, VGroup, rate_functions)

from pipeline import charts, kg  # noqa: E402

kg.setup()
P = json.loads(Path(os.environ["KV_PARAMS"]).read_text(encoding="utf-8"))
PL = {k: (v["lon"], v["lat"]) for sec in ("places", "islands", "rivers", "regions") for k, v in P["gaz"][sec].items()}
SMOOTH = rate_functions.ease_in_out_cubic


def norm(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower())


class Seg(kg.MapScene):
    """Shared helpers. Times are local to the segment (0 = the segment's first frame)."""

    def setup(self):
        super().setup()
        self.t0, self.off = P["t0"], P["narr_at"]
        self.ov: list = []          # overlay mobjects, each tagged with its layer (kv_world)
        self.hidden: list = []      # overlay faded out under a still, to come back with back_to()
        self.date, self.date_text, self.caps = None, None, []
        self.tag = kg.alt_tag().set_z_index(20)
        self.add(self.tag)
        from manim import Text
        self.ai = Text("AI illustration", font=kg.UI["sans_font"], font_size=13, color=kg.UI["card_fg"],
                       slant="ITALIC").set_stroke("#000000", 3, background=True, opacity=0.6)
        self.ai.next_to(self.tag, DOWN, buff=0.08).align_to(self.tag, RIGHT).set_z_index(20)

    def _ai(self, on: bool) -> list:
        """Animations that show or hide the 'AI illustration' label (shown whenever a painting is on top)."""
        if on and self.ai not in self.mobjects:
            return [FadeIn(self.ai)]
        if not on and self.ai in self.mobjects:
            return [FadeOut(self.ai)]
        return []

    # ---- time
    def W(self, word: str, para: int, nth: int = 1, end: bool = False) -> float:
        """Local time of the nth occurrence of `word` (or a hyphen/space-joined phrase's first word) in a paragraph."""
        k = 0
        for a, b, w, p in P["words"]:
            if p == para and norm(w) == norm(word):
                k += 1
                if k == nth:
                    return (b if end else a) + self.off - self.t0
        raise KeyError(f"{word!r} #{nth} not in paragraph {para}")

    def para(self, n: int, end: bool = False) -> float:
        a, b = P["paras"][str(n)]
        return (b if end else a) + self.off - self.t0

    def until(self, t: float) -> None:
        now = self.renderer.time
        if t > now + 1e-3:
            self.wait(t - now)

    @property
    def length(self) -> float:
        return P["t1"] - P["t0"]

    # ---- layers
    def still(self, img_id: str, drift: float = 0.012, pan=(0.0, 0.0)) -> kg.Still:
        s = self.add_layer(kg.Still(P["images"][img_id]))
        return s.drift(drift, pan) if drift else s

    def world(self, name: str, lon: float, lat: float, km: float) -> kg.World:
        w = self.add_layer(kg.World(P["basemaps"][name]))
        return w.set_view(lon, lat, km)

    def _outs(self, ms) -> tuple[list, set]:
        """FadeOut animations for `ms` and for any of their parts that are on screen as separate top-level mobjects
        (animating a part, e.g. Create(line) or Indicate(dot), adds it to the scene on its own), plus the ids to purge
        from the scene afterwards."""
        fam = {id(x) for m in ms for x in m.get_family()}
        tops = [x for x in self.mobjects if id(x) in fam]
        return [FadeOut(x) for x in tops], {id(x) for x in tops}

    def _purge(self, ids: set) -> None:
        self.mobjects = [x for x in self.mobjects if id(x) not in ids]

    def cut_to(self, new, old=None, dur: float = 1.0, opacity: float = 1.0):
        """Cross-fade to a layer created just before (so it is on top). Overlay that belongs to other layers fades
        out: if its layer is `old` it is disposed of with the layer, otherwise it is hidden and comes back with
        back_to(). Overlay already made for `new` (e.g. its borders) fades in with it."""
        out = [m for m in self.ov if getattr(m, "kv_world", None) is not new and m not in self.hidden]
        inn = [m for m in self.ov if getattr(m, "kv_world", None) is new and m not in self.mobjects]
        fades, ids = self._outs(out)
        self.play(new.show(opacity), *fades, *[FadeIn(m) for m in inn],
                  *self._ai(isinstance(new, kg.Still)), run_time=dur)
        self._purge(ids)
        for m in out:
            self.hidden.append(m)
        if old is not None:
            self.drop_layer(old)
        return new

    def back_to(self, layer, still, dur: float = 0.7):
        """Fade a still (or upper map) away to reveal `layer` below, with `layer`'s hidden overlay."""
        back = [m for m in self.hidden if getattr(m, "kv_world", None) is layer]
        self.play(still.show(0.0), *[FadeIn(m) for m in back], *self._ai(isinstance(layer, kg.Still)), run_time=dur)
        self.hidden = [m for m in self.hidden if m not in back]
        self.drop_layer(still)

    def drop_layer(self, layer):
        """Remove a layer and dispose of its overlay (visible or hidden)."""
        mine = [m for m in self.ov if getattr(m, "kv_world", None) is layer]
        for m in mine:
            m.clear_updaters()
        self._purge({id(x) for m in mine for x in m.get_family()})
        self.ov = [m for m in self.ov if m not in mine]
        self.hidden = [m for m in self.hidden if m not in mine]
        self.remove_layer(layer)

    # ---- UI
    def set_date(self, text: str, rt: float = 0.6):
        d = kg.date_card(text).set_z_index(20)
        if self.date is None:
            self.play(FadeIn(d), run_time=rt)
        else:
            self.play(ReplacementTransform(self.date, d), run_time=rt)
        self.date, self.date_text = d, text

    def drop_date(self, rt: float = 0.5):
        if self.date is not None:
            self.play(FadeOut(self.date), run_time=rt)
            self.date, self.date_text = None, None

    def cap(self, text: str, sub: str | None = None):
        c = kg.caption(text, sub).set_z_index(15)
        self.play(FadeIn(c, shift=0.1 * DOWN), run_time=0.6)
        self.caps.append(c)
        return c

    def uncap(self, c, rt: float = 0.5):
        self.play(FadeOut(c), run_time=rt)
        self.caps.remove(c)

    # ---- map overlay
    def keep(self, *ms):
        self.ov += [m for m in ms if m not in self.ov]
        return ms[0] if len(ms) == 1 else ms

    def place(self, w, name: str, side=RIGHT, size: float = 22, label: str | None = None):
        m = kg.pin(kg.place(label or name, size=size, side=side), w, *PL[name]).set_z_index(4)
        return self.keep(m)

    def region(self, w, text: str, lonlat, size: float = 30, color: str | None = None):
        m = kg.pin(kg.region_label(text, size, color), w, *lonlat).set_z_index(3)
        return self.keep(m)

    def river(self, w, name: str, dx: float = 0.0, dy: float = 0.0):
        lo, la = PL[name]
        m = kg.pin(kg.river_label(name), w, lo + dx, la + dy).set_z_index(3)
        return self.keep(m)

    def unit(self, w, fac, kind, strength, name, lonlat, small=False):
        kw = {"w": 0.5, "h": 0.32} if small else {}
        m = kg.pin(kg.unit_block(fac, kind, strength, name, **kw), w, *lonlat).set_z_index(6)
        return self.keep(m)

    def marker(self, w, text, lonlat, side=LEFT):
        m = kg.event_marker(text)
        if side is RIGHT:
            m[3].next_to(m[0], RIGHT, buff=0.1)
        m = kg.pin(m, w, *lonlat).set_z_index(7)
        return self.keep(m)

    def loss(self, unit, text):
        m = kg.loss_label(text).set_z_index(7)
        m.add_updater(lambda x: x.next_to(unit, DOWN, buff=0.04))
        m.update()
        m.kv_world = getattr(unit, "kv_world", None)
        return self.keep(m)

    def note(self, w, text, lonlat, size=18, bold=False, color="#1E1A14"):
        m = kg.halo_text(text, kg.UI["serif_font"], size, color, kg.PAL["map"]["label_halo"], 4,
                         **({"weight": "BOLD"} if bold else {"slant": "ITALIC"}))
        return self.keep(kg.pin(m, w, *lonlat).set_z_index(4))

    def arrow(self, w, wps, fac, width=0.2):
        names = [PL[x] if isinstance(x, str) else x for x in wps]
        a = kg.GrowingArrow(w, names, fac, width=width)
        a.mob.set_z_index(5)
        a.mob.kv_world = w
        self.add(a.mob)
        self.keep(a.mob)
        return a

    def follow(self, unit, arrow, lag=0.12, offset=0.5 * RIGHT):
        start = unit.anchor.get_center()
        unit.clear_updaters()

        def f(m):
            t = arrow.tracker.get_value()
            tgt = arrow.point_at(max(0.0, t - lag)) + offset if t > lag else start
            m.shift(tgt - m.anchor.get_center())
        unit.add_updater(f)

    def borders(self, w, year, **kw):
        """Borders for a map; not yet shown (FadeIn, or cut_to the map to fade them in with it)."""
        return self.keep(kg.borders(w, year, **kw).set_z_index(1))

    def swap_borders(self, w, old, year, rt=1.2, **kw):
        new = self.borders(w, year, **kw)
        fades, ids = self._outs([old])
        self.play(*fades, FadeIn(new), run_time=rt)
        self._purge(ids)
        old.clear_updaters()
        self.ov.remove(old)
        return new

    def lines(self, w, draw: float | None = 2.0):
        """The Lines on a map: drawn now (`draw` seconds), or just made (shown with the next cut_to / FadeIn)."""
        g = self.keep(kg.lines_nedumkotta(w).set_z_index(2))
        if draw:
            self.play(Create(g[0]), run_time=draw, rate_func=rate_functions.linear)
            self.play(FadeIn(g[1]), run_time=0.5)
        return g

    def fade(self, *ms, rt=0.6):
        fades, ids = self._outs(ms)
        self.play(*fades, run_time=rt)
        self._purge(ids)
        for m in ms:
            m.clear_updaters()
            if m in self.ov:
                self.ov.remove(m)

    def drop_chart(self, ch, rt: float = 0.4, *extra):
        """Fade a chart out and remove every part of it: bars that animated in were also added to the scene on
        their own, so fading the chart group alone would leave them behind."""
        on = [m for m in [ch] + ch.animated if m in self.mobjects]
        self.play(*[FadeOut(m) for m in on], *extra, run_time=rt)
        gone = {id(m) for m in on}
        self.mobjects = [m for m in self.mobjects if id(m) not in gone]

    def show(self, *ms, rt=0.5, **kw):
        if ms:
            self.play(*[FadeIn(m) for m in ms], run_time=rt, **kw)

    # ---- cards and ends
    def card(self, img_id: str, kicker: str, title: str, years: str, until: float):
        s = self.still(img_id)
        c = kg.chapter_card(kicker, title, years).set_z_index(15)
        self.play(s.show(0.6), FadeIn(c, shift=0.2 * UP), *self._ai(True), run_time=1.2)
        self.until(until - 0.6)
        self.play(FadeOut(c), run_time=0.6)
        return s

    def end_fade(self, layers):
        self.until(self.length - 0.5)
        anims = [l.show(0.0) for l in layers]
        fades, ids = self._outs(self.ov + self.caps)
        anims += fades + self._ai(False)
        if self.date is not None:
            anims.append(FadeOut(self.date))
        self.play(*anims, run_time=0.5)


TRAV, COCH, ZAM, MYS, EIC = (kg.faction(k)["color"] for k in ("travancore", "cochin", "zamorin", "mysore", "eic"))


# ================================================================================================ 0: cold open
class Seg0(Seg):
    def construct(self):
        s1 = self.still("15-night-assault", drift=0.010)
        self.play(s1.show(), *self._ai(True), run_time=1.0)
        self.set_date("December 1789")
        self.until(self.W("For", 1) - 0.6)
        s2 = self.still("01-lines-dusk", drift=0.010)
        self.drop_date(0.4)
        self.cut_to(s2, s1, dur=1.5)
        self.until(P["chapters"]["title"]["start"] + self.off - self.t0)
        title = kg.title_card("The Wars for Kerala", "1757 – 1799").shift(0.3 * UP).set_z_index(15)
        self.play(s2.show(0.65), FadeIn(title, shift=0.2 * UP), run_time=1.5)
        self.until(self.length - 1.2)
        self.play(FadeOut(title), run_time=0.7)
        self.end_fade([s2])


# ================================================================================================ P: prologue
class SegP(Seg):
    def construct(self):
        card = self.card("02-colachel", "Prologue", "The Kingdom of Padmanabha", "to 1757", self.para(2))
        w = self.world("full", 76.85, 9.15, 300)
        self.borders(w, 1757, posts=False, islands=False)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1757")
        self.show(self.region(w, "Travancore", (77.05, 9.05), 32), self.place(w, "Padmanabhapuram"))
        self.until(self.W("Padmanabha", 2) - 0.3)
        tvm = self.place(w, "Thiruvananthapuram", side=LEFT)
        self.play(FadeIn(tvm), Indicate(tvm[0], scale_factor=1.6), run_time=1.0)

        # ¶3: the army; Colachel 1741; De Lannoy; the regulars; Mavelikkara 1753
        self.until(self.W("Colachel", 3) - 0.5)
        s = self.still("02-colachel")
        self.cut_to(s, w, dur=1.0)
        self.set_date("1741")
        self.until(self.W("drilled", 3) - 0.6)
        s2 = self.still("03-udayagiri-drill")
        self.cut_to(s2, s, dur=1.0)
        self.until(self.W("ten", 3) - 0.3)
        self.set_date("1757")
        army = self.army_bar()
        self.play(FadeIn(army[0]), FadeIn(army[1]), run_time=0.8)
        self.play(FadeIn(army[2]), FadeIn(army[3]), run_time=0.8)
        self.until(self.W("1753", 3) - 0.4)
        w = self.world("full", 76.6, 9.6, 320)
        self.borders(w, 1757, posts=False, islands=False)
        self.play(FadeOut(army), run_time=0.3)
        self.cut_to(w, s2, dur=0.8)
        self.set_date("1753")
        fc = self.place(w, "Fort Cochin", side=LEFT, label="Fort Cochin (Dutch)")
        self.play(FadeIn(fc), Indicate(fc[0], scale_factor=1.8), run_time=0.8)
        c = self.cap("Peace with the Dutch at Mavelikkara, 1753", "neutrality, and pepper")

        # ¶4: the north, the coast powers, Mysore
        self.until(self.para(4) - 0.2)
        self.uncap(c, 0.4)
        self.set_date("1757")
        self.play(w.view(76.1, 10.95, 560), run_time=2.2, rate_func=SMOOTH)
        self.until(self.W("Zamorin", 4) - 0.2)
        self.show(self.region(w, "Zamorin", (76.30, 11.30), 28, ZAM))
        self.until(self.W("overrun", 4))
        self.show(self.region(w, "Cochin", (76.85, 10.30), 24),
                  self.note(w, "occupied by the Zamorin", (76.85, 10.16), color="#5A4A20"))
        self.until(self.W("Dutch", 4) - 0.2)
        posts = kg.borders(w, 1757, posts=True, islands=False).marks.set_z_index(4)
        self.keep(kg.follow(posts, w))
        self.play(FadeIn(posts), Indicate(fc[0], scale_factor=1.8), run_time=0.6)
        for n, side, lab in (("Tellicherry", LEFT, "Tellicherry (English)"), ("Mahé", RIGHT, "Mahé (French)")):
            self.until(self.W(n, 4) - 0.3)
            self.show(self.place(w, n, side=side, size=20, label=lab), rt=0.4)
        self.until(self.W("Mysore", 4) - 0.3)
        self.show(self.region(w, "Mysore", (76.75, 12.15), 34, MYS), rt=0.7)
        self.until(self.W("Hyder", 4) - 0.2)
        self.show(self.note(w, "Hyder Ali", (76.75, 11.97), size=22), rt=0.6)
        self.end_fade([w])

    def army_bar(self):
        """Army of Travancore, 1757: 50,000 men, 10,000 of them regulars (state/initial-1757.yaml, timeline/1757)."""
        from manim import Rectangle, RoundedRectangle, Text
        ui = kg.UI
        x0, wfull, y = -5.0, 10.0, 2.45
        bg = RoundedRectangle(corner_radius=0.08, width=wfull + 1.0, height=1.4, fill_color=ui["card_bg"],
                              fill_opacity=0.85, stroke_color=ui["accent"], stroke_width=1.2).move_to([0, y - 0.1, 0])
        title = Text("The army of Travancore, 1757", font=ui["serif_font"], font_size=26, color=ui["card_fg"],
                     weight="BOLD").move_to([0, y + 0.32, 0])
        allbar = Rectangle(width=wfull, height=0.32, fill_color="#C9B99A", fill_opacity=0.9, stroke_width=0)
        allbar.move_to([0, y - 0.18, 0])
        reg = Rectangle(width=wfull / 5, height=0.32, fill_color=TRAV, fill_opacity=1, stroke_color="#FFFFFF",
                        stroke_width=1.5).move_to([x0 + wfull / 10, y - 0.18, 0])
        t1 = Text("50,000 men", font=ui["sans_font"], font_size=18, color=ui["card_fg"], weight="BOLD")
        t1.next_to(allbar, DOWN, buff=0.06).align_to(allbar, RIGHT)
        t2 = Text("10,000 drilled regulars", font=ui["sans_font"], font_size=18, color=ui["card_fg"], weight="BOLD")
        t2.next_to(reg, DOWN, buff=0.06).align_to(reg, LEFT)
        return VGroup(VGroup(bg, title), VGroup(allbar, t1), reg, t2).set_z_index(15)


# ================================================================================================ 1: the Northern Expedition
class Seg1(Seg):
    def construct(self):
        card = self.card("04-paravur", "Chapter 1", "The Northern Expedition", "1757 – 1764", self.para(5))
        w = self.world("central", 76.33, 9.98, 175)
        self.borders(w, 1757, posts=True, islands=False)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1757")
        self.show(self.region(w, "Cochin", (76.36, 10.40), 26),
                  self.region(w, "Travancore", (76.88, 9.68), 28),
                  self.place(w, "Thripunithura"), thr := self.place(w, "Thrissur", side=LEFT),
                  self.place(w, "Alappuzha", side=LEFT))
        self.until(self.W("October", 5) - 0.3)
        self.set_date("October 1757")
        c = self.cap("The Cochin–Travancore Alliance", "October 1757")
        self.until(self.W("marched", 5) - 0.3)
        self.uncap(c, 0.4)
        dl = self.unit(w, "travancore", "infantry", "3,985", "De Lannoy", (76.42, 9.47))
        irr = self.unit(w, "travancore", "irregular", "18,999", "Irregulars", (76.62, 9.47), small=True)
        self.play(GrowFromCenter(dl), GrowFromCenter(irr), run_time=0.8)
        self.until(self.W("Zamorin", 5) - 0.2)
        zam = self.unit(w, "zamorin", "irregular", "11,936", "The Zamorin", (76.38, 10.62))
        self.play(GrowFromCenter(zam), run_time=0.8)

        # ¶6: Paravur (October), the Cranganore stockade (November), Thrissur (December)
        self.until(self.para(6) - 0.4)
        arr = self.arrow(w, ["Alappuzha", "Thripunithura", "Paravur", "Cranganore", "Thrissur"], "travancore")
        self.follow(dl, arr, offset=0.55 * RIGHT)
        irr.clear_updaters()
        irr.add_updater(lambda m: m.next_to(dl.anchor, RIGHT, buff=0.35))
        self.play(arr.grow(0.42), run_time=2.6)
        self.play(GrowFromCenter(self.marker(w, "Paravur", PL["Paravur"])), run_time=0.5)
        self.until(self.W("November", 6) - 0.3)
        self.set_date("November 1757")
        self.play(arr.grow(0.62), run_time=1.6)
        cr = self.marker(w, "Cranganore stockade", (PL["Cranganore"][0] + 0.02, PL["Cranganore"][1] + 0.02))
        self.play(GrowFromCenter(cr), run_time=0.5)
        self.until(self.W("December", 6) - 0.3)
        self.set_date("December 1757")
        zam.clear_updaters()
        self.play(arr.grow(0.97), zam.animate.shift(0.9 * UP).set_opacity(0.0), run_time=2.4)
        self.fade(thr, rt=0.3)  # the battle marker names Thrissur; the place label would print on top of it
        self.play(GrowFromCenter(self.marker(w, "Thrissur", PL["Thrissur"])), run_time=0.5)
        self.until(self.W("cost", 6) - 0.2)
        dl.clear_updaters()
        irr.clear_updaters()
        zam2 = self.unit(w, "zamorin", "irregular", "11,936", "The Zamorin", (76.46, 10.62))
        self.play(FadeIn(zam2), FadeIn(self.loss(dl, "−2,055")), run_time=0.5)
        self.until(self.W("Zamorin", 6) - 0.1)
        self.play(FadeIn(self.loss(zam2, "−3,326")), run_time=0.4)

        # ¶7: the council table: the 1758 pledge, Dharma Raja, 1759, the 1762 cession
        self.until(self.para(7) - 0.3)
        s = self.still("05-thrissur-1757")
        self.cut_to(s, w, dur=1.0)
        self.until(self.W("1758", 7) - 0.5)
        w = self.world("central", 76.33, 9.98, 175)
        b = self.borders(w, 1757, posts=True, islands=False)
        self.region(w, "Cochin", (76.36, 10.40), 26)
        self.region(w, "Travancore", (76.88, 9.68), 28)
        self.cut_to(w, s, dur=0.8)
        self.set_date("1758")
        c = self.cap("Cochin pledges half its revenue", "against the cost of the war, 1758")
        self.until(self.W("July", 7) - 0.3)
        self.uncap(c, 0.4)
        self.set_date("July 1758")
        c = self.cap("Dharma Raja", "succeeds Marthanda Varma, July 1758")
        self.until(self.W("1759", 7) - 0.3)
        self.uncap(c, 0.4)
        self.set_date("1759")
        c = self.cap("Cochin hands Travancore its defence", "and foreign affairs, 1759")
        self.until(self.W("1762", 7) - 0.3)
        self.uncap(c, 0.4)
        self.set_date("1762")
        b = self.swap_borders(w, b, 1762, posts=True, islands=False)
        self.show(self.place(w, "Paravur", side=LEFT), self.place(w, "Alangad"))
        self.until(self.W("Dutch", 7) - 0.2)
        fc = self.place(w, "Fort Cochin", side=LEFT, label="Fort Cochin (Dutch)")
        self.play(FadeIn(fc), Indicate(fc[0], scale_factor=1.8), run_time=1.0)

        # ¶8: the Bharathapuzha, 1763
        self.until(self.para(8) - 0.3)
        s = self.still("06-bharathapuzha")
        self.cut_to(s, w, dur=1.0)
        self.set_date("1763")
        self.until(self.W("De", 8) - 0.4)
        w = self.world("bharathapuzha", 76.15, 10.68, 100)
        self.river(w, "Bharathapuzha", dy=-0.04)
        self.place(w, "Thrissur")
        self.cut_to(w, s, dur=0.8)
        z = self.unit(w, "zamorin", "irregular", "13,561", "The Zamorin", (76.30, 11.05))
        t1 = self.unit(w, "travancore", "infantry", "5,250", "De Lannoy", (75.98, 10.66))
        t2 = self.unit(w, "travancore", "irregular", "9,789", "Irregulars", (76.16, 10.66), small=True)
        self.play(GrowFromCenter(z), GrowFromCenter(t1), GrowFromCenter(t2), run_time=0.8)
        z.clear_updaters()
        self.play(z.animate.shift(w.pt(76.30, 10.90) - w.pt(76.30, 11.05)), run_time=1.2)
        self.play(GrowFromCenter(self.marker(w, "The Bharathapuzha", (PL["Bharathapuzha"][0],
                                                                       PL["Bharathapuzha"][1] + 0.01))), run_time=0.5)
        self.until(self.W("Five", 8) - 0.2)
        l1 = self.loss(z, "−5,070")
        self.play(FadeIn(l1), run_time=0.4)
        self.until(self.W("seven", 8) - 0.3)
        self.play(FadeIn(self.loss(t1, "−689")), run_time=0.4)
        self.until(self.W("paid", 8) - 0.2)
        self.play(z.animate.shift(0.8 * UP).set_opacity(0), FadeOut(l1), run_time=1.0)
        c = self.cap("Peace with the Zamorin", "Rs 1.5 lakh, and his claim to Cochin given up")

        # ¶9: the Instrument of Union, 1764
        self.until(self.para(9) - 0.2)
        self.uncap(c, 0.3)
        s = self.still("07-union-1764")
        self.cut_to(s, w, dur=1.0)
        self.until(self.W("1764", 9) - 0.5)
        self.set_date("1764")
        c = self.cap("The Instrument of Union", "1764")
        self.until(self.W("Thripunithura", 9) + 0.6)
        self.uncap(c, 0.4)
        w = self.world("central", 76.33, 10.05, 190)
        b = self.borders(w, 1762, posts=True, islands=False)
        self.cut_to(w, s, dur=0.8)
        b = self.swap_borders(w, b, 1764, posts=True, islands=False)
        self.show(self.place(w, "Thripunithura"), self.region(w, "Travancore", (76.75, 9.80), 30))
        self.until(self.W("Malabar", 9) - 0.3)
        ml = self.region(w, "Malabar", (76.12, 10.72), 28)
        self.play(FadeIn(ml), Indicate(b.edges, color="#FFFFFF", scale_factor=1.0), run_time=1.0)
        self.end_fade([w])


# ================================================================================================ 2: Hyder Ali and the Lines
class Seg2(Seg):
    def construct(self):
        card = self.card("08-calicut-1766", "Chapter 2", "Hyder Ali and the Lines", "1766 – 1777", self.para(10))
        w = self.world("north", 76.05, 11.35, 320)
        b = self.borders(w, 1764, posts=True, islands=False)
        self.region(w, "Mysore", (76.75, 12.15), 32, MYS)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1761")
        hy = self.unit(w, "mysore", "infantry", None, "Hyder Ali", (76.45, 12.35))
        self.play(GrowFromCenter(hy), run_time=0.6)
        self.until(self.W("1766", 10) - 0.3)
        self.set_date("1766")
        arr = self.arrow(w, [(76.1, 12.45), "Chirakkal", PL["Kottayam (Malabar)"], PL["Kadathanad"], "Calicut",
                             PL["Valluvanad"]], "mysore")
        self.follow(hy, arr, offset=0.55 * RIGHT)
        self.show(self.place(w, "Chirakkal", size=20), self.place(w, "Calicut", side=LEFT, size=20))
        self.play(arr.grow(0.6), run_time=3.0)
        self.until(self.W("spring", 10) - 0.2)
        b = self.swap_borders(w, b, 1766, posts=True, islands=False)
        self.until(self.W("Zamorin", 10) - 0.4)
        s = self.still("08-calicut-1766")
        self.cut_to(s, None, dur=0.8)
        self.until(self.W("Then", 10) - 0.4)
        self.back_to(w, s)
        self.play(arr.grow(1.0), run_time=1.0)
        hy.clear_updaters()
        c = self.cap("Hyder demands tribute for Cochin")
        self.until(self.W("refused", 10) - 0.2)
        r = kg.halo_text("Refused", kg.UI["title_font"], 30, "#8E1020", kg.PAL["map"]["label_halo"], 4)
        r.next_to(c, DOWN, buff=0.15).set_z_index(15)
        self.play(FadeIn(r, scale=1.2), run_time=0.5)

        # ¶11: Nedumkotta, April 1766
        self.until(self.para(11) - 0.2)
        self.play(FadeOut(c), FadeOut(r), run_time=0.4)
        w2 = self.world("lines", 76.45, 10.30, 80)
        self.borders(w2, 1764, posts=True, islands=False)
        self.place(w2, "Thrissur", size=20)
        self.place(w2, "Alwaye", size=20)
        self.river(w2, "Periyar", dy=-0.03)
        self.cut_to(w2, w, dur=0.9)
        w = w2
        self.set_date("1762")
        self.until(self.W("fortified", 11) - 0.3)
        ln = self.keep(kg.lines_nedumkotta(w).set_z_index(2))
        ln.remove(ln[1])  # no ticks on the unfinished line (they would show its full course)
        self.play(Create(ln[0]), run_time=2.0, rate_func=lambda t: 0.6 * t)  # begun, far from finished
        self.show(self.note(w, "Nedumkotta, the Travancore Lines", (76.70, 10.47), size=22, color="#3B2A1E"))
        self.until(self.W("April", 11) - 0.3)
        self.set_date("April 1766")
        h1 = self.unit(w, "mysore", "infantry", "5,051", "Hyder Ali", (76.42, 10.56))
        h2 = self.unit(w, "mysore", "irregular", "12,710", None, (76.62, 10.56), small=True)
        d1 = self.unit(w, "travancore", "infantry", "5,722", "De Lannoy", (76.32, 10.17))
        d2 = self.unit(w, "travancore", "irregular", "16,824", None, (76.52, 10.17), small=True)
        self.play(*[GrowFromCenter(m) for m in (h1, h2, d1, d2)], run_time=0.8)
        self.until(self.W("broke", 11) - 0.3)
        s = self.still("09-breach-1766")
        self.cut_to(s, None, dur=0.8)
        self.until(self.W("beaten", 11) - 0.5)
        self.back_to(w, s)
        arr = self.arrow(w, [(76.47, 10.50), (76.42, 10.30), (76.36, 10.17)], "mysore", width=0.24)
        for m in (h1, h2, d1, d2):
            m.clear_updaters()
        self.play(arr.grow(1.0), h1.animate.shift(w.pt(76.42, 10.30) - w.pt(76.42, 10.56)),
                  h2.animate.shift(w.pt(76.62, 10.30) - w.pt(76.62, 10.56)),
                  d1.animate.shift(w.pt(76.32, 10.12) - w.pt(76.32, 10.17)),
                  d2.animate.shift(w.pt(76.52, 10.12) - w.pt(76.52, 10.17)), run_time=2.0)
        self.until(self.W("Mysore", 11) - 0.2)
        self.play(FadeIn(self.loss(h1, "−1,331")), run_time=0.4)
        self.until(self.W("Cochin", 11) - 0.2)
        self.play(FadeIn(self.loss(d1, "−8,436")), run_time=0.4)

        # ¶12: the monsoon; two lakh a year; arms and the outpost at Thrissur; Madras 1769
        self.until(self.para(12) - 0.2)
        w2 = self.world("full", 76.45, 10.55, 200)
        self.borders(w2, 1766, posts=False, islands=False)
        lnf = self.lines(w2, draw=None)
        self.place(w2, "Palakkad", size=20)
        self.place(w2, "Coimbatore", size=20)
        self.cut_to(w2, w, dur=0.9)
        w = w2
        self.set_date("June 1766")
        hy = self.unit(w, "mysore", "infantry", None, "Hyder Ali", (76.32, 10.42))
        self.play(GrowFromCenter(hy), run_time=0.5)
        arr = self.arrow(w, [(76.32, 10.42), "Palakkad", "Coimbatore"], "mysore")
        self.follow(hy, arr, offset=0.5 * UP)
        self.play(arr.grow(1.0), run_time=2.4)
        self.until(self.W("paid", 12) - 0.2)
        ch = self.tribute_chart()
        self.play(FadeIn(ch), run_time=0.8)
        self.until(self.W("two", 12) - 0.1)
        self.play(*ch.pay([1766]), run_time=0.8)
        self.until(self.W("bought", 12) - 0.3)
        self.drop_chart(ch, 0.5)
        th = self.place(w, "Thrissur", side=LEFT, size=20)
        self.play(FadeIn(th), Indicate(lnf[0], color=TRAV, scale_factor=1.0), run_time=1.0)
        self.show(self.note(w, "Thrissur: an outpost beyond the Lines", (75.92, 10.64), color="#3B2A1E"))
        self.until(self.W("Madras", 12) - 0.6)
        self.set_date("1769")
        ch2 = self.tribute_chart(paid_shown=[1766])
        self.play(FadeIn(ch2), run_time=0.6)
        self.until(self.W("fourth", 12) - 1.2)
        self.play(*ch2.pay([1767, 1768, 1769]), run_time=1.4)

        # ¶13: the Marathas; the arrears
        self.until(self.para(13) - 0.2)
        w2 = self.world("southindia", 77.2, 12.4, 640)
        self.region(w2, "Mysore", (76.9, 12.7), 32, MYS)
        self.drop_chart(ch2, 0.3)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1770")
        mar = self.unit(w, "maratha", "cavalry", None, "Marathas", (76.6, 14.55))
        self.play(GrowFromCenter(mar), run_time=0.5)
        arr = self.arrow(w, [(76.6, 14.55), (76.9, 13.6), (76.9, 12.95)], "maratha")
        self.follow(mar, arr, offset=0.6 * RIGHT)
        self.play(arr.grow(1.0), run_time=2.2)
        self.until(self.W("stopped", 13) - 0.6)
        ch3 = self.tribute_chart(paid_shown=[1766, 1767, 1768, 1769])
        self.play(FadeIn(ch3), run_time=0.6)
        self.until(self.W("arrears", 13) - 0.3)
        self.play(*ch3.owe([1770, 1771, 1772, 1773]), run_time=2.0)

        # ¶14: 1773, the refugees; Pazhassi Raja; the Lines finished, 1775
        self.until(self.para(14) - 0.2)
        w2 = self.world("north", 75.95, 11.25, 300)
        self.borders(w2, 1766, posts=False, islands=False)
        self.drop_chart(ch3, 0.3)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1773")
        hy = self.unit(w, "mysore", "infantry", None, "Hyder Ali", (76.35, 12.25))
        self.play(GrowFromCenter(hy), run_time=0.5)
        arr = self.arrow(w, [(76.35, 12.25), (75.95, 11.75), "Calicut"], "mysore")
        self.follow(hy, arr, offset=0.6 * RIGHT)
        self.play(arr.grow(1.0), run_time=1.8)
        self.until(self.W("fled", 14) - 0.3)
        refs = [self.arrow(w, [a, c], "neutral", width=0.14) for a, c in
                [((75.85, 11.6), (76.25, 10.35)), ((75.85, 11.2), (76.15, 10.3)), ((76.2, 10.95), (76.35, 10.3))]]
        self.play(*[r.grow(1.0) for r in refs], run_time=2.0)
        self.show(self.note(w, "about 19,000 refugees", (76.6, 10.75), size=20, bold=True))
        self.until(self.W("refugees", 14) + 0.3)
        s = self.still("10-refugees")
        self.cut_to(s, None, dur=0.8)
        self.until(self.W("Wayanad", 14) - 0.6)
        self.back_to(w, s)
        self.show(self.region(w, "Wayanad", PL["Wayanad"], 24),
                  self.note(w, "Pazhassi Raja fights on", (76.13, 11.58)))
        self.until(self.W("1775", 14) - 0.4)
        w2 = self.world("lines", 76.45, 10.30, 80)
        self.borders(w2, 1766, posts=True, islands=False)
        self.place(w2, "Krishnankotta", side=LEFT, size=20, label="Krishnankotta, near Kodungallur")
        self.river(w2, "Chalakudy", dy=0.03)
        self.region(w2, "Anamalai hills", PL["Anamalai hills"], 20)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1775")
        self.lines(w, draw=3.5)

        # ¶15: the 1776 demand; Sardar Khan at Thrissur; Chettuva and the Cranganore lands
        self.until(self.para(15) - 0.2)
        ch4 = self.tribute_chart(paid_shown=[1766, 1767, 1768, 1769], owed_shown=[1770, 1771, 1772, 1773])
        self.play(FadeIn(ch4), run_time=0.6)
        self.set_date("1776")
        self.play(*ch4.owe([1774, 1775, 1776]), run_time=1.4)
        self.play(ch4.note("demand"), run_time=0.5)
        self.until(self.W("Dutch", 15) - 0.4)
        w2 = self.world("central", 76.2, 10.42, 120)
        b = self.borders(w2, 1766, posts=True, islands=False)
        self.lines(w2, draw=None)
        for n, side in (("Chettuva", LEFT), ("Cranganore", LEFT)):
            self.place(w2, n, side=side, size=20)
        self.drop_chart(ch4, 0.3)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.until(self.W("Sardar", 15) - 0.3)
        sk = self.unit(w, "mysore", "infantry", "9,123", "Sardar Khan", (76.02, 10.85))
        tg = self.unit(w, "travancore", "infantry", "3,199", None, (76.30, 10.43), small=True)
        self.play(GrowFromCenter(sk), GrowFromCenter(tg), run_time=0.6)
        arr = self.arrow(w, [(76.02, 10.85), (76.07, 10.62), (76.18, 10.53)], "mysore")
        self.follow(sk, arr, offset=0.75 * UP + 0.3 * LEFT)
        self.play(arr.grow(1.0), run_time=2.0)
        sk.clear_updaters()
        self.play(GrowFromCenter(self.marker(w, "Thrissur, 1776", PL["Thrissur"], side=RIGHT)), run_time=0.5)
        self.until(self.W("threw", 15) - 0.6)
        s = self.still("11-thrissur-1776")
        self.cut_to(s, None, dur=0.8)
        self.until(self.W("Sardar", 15, nth=2) - 0.6)
        self.back_to(w, s)
        self.play(FadeIn(self.loss(sk, "−1,600")), FadeIn(self.loss(tg, "−114")), run_time=0.5)
        self.until(self.W("Chettuva", 15) - 0.4)
        b = self.swap_borders(w, b, 1776, posts=True, islands=False)

        # ¶16: De Lannoy dies; Rs 16 lakh owing
        self.until(self.para(16) - 0.2)
        s = self.still("03-udayagiri-drill", drift=0.008)
        self.cut_to(s, w, dur=1.0)
        self.set_date("1777")
        c = self.cap("Eustachius De Lannoy", "dies at Udayagiri, 1777")
        self.until(self.W("Hyder", 16) - 0.4)
        self.uncap(c, 0.4)
        ch5 = self.tribute_chart(paid_shown=[1766, 1767, 1768, 1769],
                                 owed_shown=[1770, 1771, 1772, 1773, 1774, 1775, 1776])
        self.play(FadeIn(ch5), run_time=0.6)
        self.until(self.W("sixteen", 16) - 0.6)
        self.play(*ch5.owe([1777]), run_time=0.8)
        self.play(ch5.note("owed"), run_time=0.5)
        self.until(self.length - 0.5)
        self.drop_chart(ch5, 0.5, s.show(0.0), FadeOut(self.date), *self._ai(False))

    def tribute_chart(self, paid_shown=(), owed_shown=()):
        """econ-1758-1767-s1758 and econ-1768-1777-refuse-s1768 (tribute_rs: Rs 2 lakh in 1766-69, 0 from 1770);
        arrears = Rs 2 lakh for each unpaid year from 1770 (timeline 1770-1777: Rs 14 lakh demanded in 1776, Rs 16
        lakh owing in 1777)."""
        paid = {y: 2.0 for y in (1766, 1767, 1768, 1769)}
        owed = {y: 2.0 * (y - 1769) for y in range(1770, 1778)}
        ch = charts.TributeChart(paid, owed, "sim runs econ-1758-1767-s1758 · econ-1768-1777-refuse-s1768",
                                 {"demand": (1776, "1776: Hyder demands Rs 14 lakh"),
                                  "owed": (1777, "Rs 16 lakh still owing")})
        for y in paid_shown:
            ch.add(ch.bars[y])
        for y in owed_shown:
            ch.add(ch.arrear_bars[y])
        return ch.set_z_index(12)


# ================================================================================================ 3: Choosing a Side
class Seg3(Seg):
    def construct(self):
        card = self.card("12-tellicherry", "Chapter 3", "Choosing a Side", "1778 – 1784", self.para(17))
        w = self.world("north", 75.75, 11.55, 220)
        b = self.borders(w, 1776, posts=True, islands=False)
        self.place(w, "Mahé", size=20)
        self.place(w, "Tellicherry", side=LEFT, size=20)
        self.place(w, "Calicut", side=LEFT, size=20)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1779")
        self.until(self.W("Mahé", 17) - 0.3)
        b = self.swap_borders(w, b, 1779, posts=True, islands=False, rt=0.8)
        self.until(self.W("siege", 17) - 0.3)
        sm = self.marker(w, "Siege of Tellicherry", PL["Tellicherry"], side=RIGHT)
        my = self.unit(w, "mysore", "infantry", None, None, (75.75, 11.95), small=True)
        self.play(GrowFromCenter(sm), GrowFromCenter(my), run_time=0.6)
        self.until(self.W("1780", 17) - 0.4)
        w2 = self.world("southindia", 78.2, 12.0, 720)
        self.region(w2, "Mysore", (76.9, 12.7), 30, MYS)
        self.region(w2, "Carnatic", PL["Carnatic"], 30)
        self.region(w2, "Travancore", (77.0, 9.0), 26)
        self.place(w2, "Madras", side=LEFT, size=20)
        self.place(w2, "Seringapatam", side=LEFT, size=20)
        self.cut_to(w2, w, dur=0.9)
        w = w2
        self.set_date("1780")
        hy = self.unit(w, "mysore", "infantry", None, "Hyder Ali", PL["Seringapatam"])
        self.play(GrowFromCenter(hy), run_time=0.5)
        arr = self.arrow(w, ["Seringapatam", "Bangalore", (79.4, 12.9)], "mysore")
        self.follow(hy, arr, offset=0.5 * UP)
        self.play(arr.grow(1.0), run_time=2.4)
        c = self.cap("The Second Anglo-Mysore War", "1780–1784")
        self.until(self.W("stayed", 17) - 0.3)
        self.uncap(c, 0.4)
        self.until(self.W("rice", 17) - 0.8)
        s = self.still("12-tellicherry")
        self.cut_to(s, w, dur=0.9)

        # ¶18: 1782; Travancore declares for the Company; Hyder dies
        self.until(self.para(18) - 0.2)
        w = self.world("north", 75.85, 11.45, 260)
        self.borders(w, 1779, posts=True, islands=False)
        tl = self.place(w, "Tellicherry", side=LEFT, size=20)
        self.cut_to(w, s, dur=0.8)
        self.set_date("January 1782")
        self.play(Indicate(tl[0], color=EIC, scale_factor=1.8), run_time=0.8)
        self.until(self.W("February", 18) - 0.3)
        self.set_date("February 1782")
        self.play(GrowFromCenter(self.marker(w, "Calicut taken", PL["Calicut"], side=RIGHT)), run_time=0.5)
        self.until(self.W("declared", 18) - 0.4)
        c = self.cap("Travancore declares for the Company", "1782")
        self.until(self.W("armed", 18) - 0.3)
        self.uncap(c, 0.4)
        ex = self.unit(w, "travancore", "irregular", None, "Malabar princes", (76.25, 10.55), small=True)
        self.play(GrowFromCenter(ex), run_time=0.5)
        arrs = [self.arrow(w, [(76.25, 10.55), (76.05, 10.95), t], "travancore", width=0.16)
                for t in [(75.95, 11.45), (76.25, 11.2)]]
        self.follow(ex, arrs[0], offset=0.5 * RIGHT)
        self.play(*[a.grow(1.0) for a in arrs], run_time=2.0)
        self.until(self.W("December", 18) - 0.3)
        self.set_date("December 1782")
        tp = self.unit(w, "mysore", "infantry", None, "Tipu", (75.95, 11.75))
        self.play(GrowFromCenter(tp), run_time=0.5)
        arr = self.arrow(w, [(75.95, 11.75), (76.35, 12.1), (76.75, 12.35)], "mysore")
        self.follow(tp, arr, offset=0.5 * UP)
        self.play(arr.grow(1.0), run_time=1.6)

        # ¶19: Fullarton, 1783; Mangalore, 1784; the Christians deported
        self.until(self.para(19) - 0.2)
        s = self.still("13-fullarton")
        self.cut_to(s, w, dur=0.9)
        self.set_date("1783")
        self.until(self.W("Palakkad", 19) - 0.6)
        w = self.world("southindia", 77.3, 10.9, 420)
        for n, side in (("Dindigul", RIGHT), ("Palakkad", LEFT), ("Coimbatore", RIGHT)):
            self.place(w, n, side=side, size=20)
        self.cut_to(w, s, dur=0.8)
        fu = self.unit(w, "eic", "infantry", None, "Fullarton", (77.95, 10.55))
        tv = self.unit(w, "travancore", "infantry", "3,753", None, (77.95, 10.25), small=True)
        self.play(GrowFromCenter(fu), GrowFromCenter(tv), run_time=0.5)
        arr = self.arrow(w, ["Dindigul", (77.2, 10.55), "Palakkad", "Coimbatore"], "eic")
        self.follow(fu, arr, offset=0.5 * UP)
        tv.clear_updaters()
        tv.add_updater(lambda m: m.next_to(fu.anchor, DOWN, buff=0.45))
        self.play(arr.grow(0.72), run_time=2.0)
        self.set_date("November 1783")
        self.play(GrowFromCenter(self.marker(w, "Palakkad", PL["Palakkad"])), run_time=0.5)
        self.until(self.W("halted", 19) - 0.4)
        self.play(arr.grow(1.0), run_time=1.0)
        fu.clear_updaters()
        tv.clear_updaters()
        self.until(self.W("Canara", 19) - 0.4)
        w2 = self.world("southindia", 75.9, 11.4, 520)
        self.borders(w2, 1779, posts=False, islands=False)
        self.place(w2, "Mangalore", side=LEFT, size=20)
        self.place(w2, "Seringapatam", size=20)
        self.place(w2, "Fort Cochin", side=LEFT, size=20, label="Cochin")
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.until(self.W("January", 19) - 0.3)
        self.set_date("January 1784")
        self.play(GrowFromCenter(self.marker(w, "Mangalore surrenders", PL["Mangalore"], side=RIGHT)), run_time=0.5)
        self.until(self.W("deporting", 19) - 0.3)
        dep = self.arrow(w, ["Mangalore", (75.8, 12.55), "Seringapatam"], "mysore", width=0.14)
        self.play(dep.grow(1.0), run_time=1.6)
        self.until(self.W("escaped", 19) - 0.3)
        sea = self.arrow(w, [(74.7, 12.75), (75.2, 11.4), (75.85, 10.2)], "travancore", width=0.14)
        self.play(sea.grow(1.0), run_time=1.6)
        self.show(self.note(w, "about 1,500 escape by sea", (74.35, 11.5)), rt=0.4)

        # ¶20: the Treaty of Mangalore
        self.until(self.para(20) - 0.2)
        w2 = self.world("full", 76.0, 10.9, 520)
        b = self.borders(w2, 1785, posts=True, islands=False)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("March 1784")
        c = self.cap("Treaty of Mangalore", "March 1784")
        self.until(self.W("Mysore", 20) - 0.2)
        self.play(FadeIn(self.region(w, "Malabar", PL["Malabar"], 26)),
                  FadeIn(self.place(w, "Chettuva", side=LEFT, size=20)), Indicate(b.terr, scale_factor=1.0),
                  run_time=0.8)
        self.until(self.W("named", 20) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("The Raja of Travancore", "a friend and ally of the Company")
        self.show(self.region(w, "Travancore", (76.9, 9.3), 28))
        self.until(self.length - 1.0)
        self.uncap(c, 0.4)
        self.end_fade([w])


# ================================================================================================ 4: Tipu and the Lines
class Seg4(Seg):
    def construct(self):
        card = self.card("14-cranganore-fort", "Chapter 4", "Tipu and the Lines", "1787 – 1792", self.para(21))
        w = self.world("north", 76.05, 11.15, 300)
        self.borders(w, 1785, posts=True, islands=False)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1788")
        tp = self.unit(w, "mysore", "infantry", None, "Tipu", (76.45, 12.3))
        self.play(GrowFromCenter(tp), run_time=0.5)
        arr = self.arrow(w, [(76.45, 12.3), (75.95, 11.7), "Calicut"], "mysore")
        self.follow(tp, arr, offset=0.6 * RIGHT)
        self.play(arr.grow(1.0), run_time=1.8)
        self.until(self.W("drove", 21) - 0.3)
        refs = [self.arrow(w, [a, c], "neutral", width=0.14) for a, c in
                [((75.85, 11.6), (76.25, 10.3)), ((75.85, 11.2), (76.15, 10.25)), ((76.2, 10.95), (76.4, 10.25))]]
        self.play(*[r.grow(1.0) for r in refs], run_time=2.0)
        self.show(self.note(w, "about 48,000 refugees", (76.6, 10.7), size=20, bold=True))
        self.until(self.W("demanded", 21) - 0.4)
        w2 = self.world("lines", 76.45, 10.30, 80)
        b = self.borders(w2, 1785, posts=True, islands=False)
        ln = self.lines(w2, draw=None)
        for n, side in (("Cranganore", LEFT), ("Ayacotta", LEFT), ("Thrissur", RIGHT)):
            self.place(w2, n, side=side, size=20)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.play(Indicate(ln[0], color="#8E1020", scale_factor=1.0), run_time=1.0)
        c = self.cap("Tipu: pull down the Lines", "where they stand on old Cochin land")
        self.until(self.W("refused", 21) - 0.2)
        self.uncap(c, 0.3)
        self.until(self.W("hired", 21) - 0.3)
        e1 = self.unit(w, "eic", "infantry", None, "Company", (76.55, 10.20), small=True)
        e2 = self.unit(w, "eic", "infantry", None, None, (76.72, 10.20), small=True)
        self.play(GrowFromCenter(e1), GrowFromCenter(e2), run_time=0.6)

        # ¶22: July 1789, the Dutch forts
        self.until(self.para(22) - 0.2)
        s = self.still("14-cranganore-fort")
        self.cut_to(s, None, dur=0.8)
        self.set_date("July 1789")
        c = self.cap("Cranganore and Ayacotta bought from the Dutch", "Rs 3 lakh, July 1789")
        self.until(self.W("covered", 22) - 0.4)
        self.uncap(c, 0.3)
        self.back_to(w, s)
        b = self.swap_borders(w, b, 1789, posts=True, islands=False, rt=0.8)
        self.until(self.W("objected", 22) - 0.2)
        c = self.cap("Tipu objects, and so does Madras")
        self.until(self.para(23) - 0.4)
        self.uncap(c, 0.3)

        # ¶23: the night of 28 December 1789
        self.set_date("28 December 1789")
        self.play(w.show(0.5), run_time=0.8)
        tp = self.unit(w, "mysore", "infantry", "12,461", "Tipu", (76.38, 10.52))
        df = self.unit(w, "travancore", "infantry", "14,734", None, (76.30, 10.12), small=True)
        self.play(GrowFromCenter(tp), GrowFromCenter(df), run_time=0.6)
        arr = self.arrow(w, [(76.38, 10.50), (76.38, 10.40), (76.38, 10.30)], "mysore", width=0.22)
        self.follow(tp, arr, offset=0.85 * RIGHT + 0.35 * UP)
        self.play(arr.grow(1.0), run_time=2.0)
        tp.clear_updaters()
        self.until(self.W("ambushed", 23) - 0.6)
        s = self.still("15-night-assault")
        self.cut_to(s, None, dur=0.8)
        self.until(self.W("Mysore", 23) - 0.6)
        self.back_to(w, s)
        self.play(w.show(0.8), GrowFromCenter(self.marker(w, "The Lines, December 1789", (76.38, 10.28), side=LEFT)),
                  FadeIn(self.loss(tp, "−2,609")), run_time=0.6)
        self.until(self.W("defenders", 23) - 0.2)
        self.play(FadeIn(self.loss(df, "−249")), run_time=0.4)
        self.until(self.W("Cornwallis", 23) - 0.3)
        c = self.cap("Cornwallis: a breach of the treaty", "the Third Anglo-Mysore War, 1790–1792")

        # ¶24: April 1790; the forces chart; Medows; what the line spared
        self.until(self.para(24) - 0.2)
        self.uncap(c, 0.3)
        self.until(self.W("April", 24) - 0.5)
        s = self.still("16-siege-guns-1790")
        self.cut_to(s, w, dur=0.8)
        self.set_date("April 1790")
        self.until(self.W("Company", 24) - 0.6)
        w = self.world("lines", 76.45, 10.30, 80)
        self.borders(w, 1789, posts=True, islands=False)
        ln = self.lines(w, draw=None)
        self.cut_to(w, s, dur=0.8)
        tp = self.unit(w, "mysore", "infantry", "30,714", "Tipu", (76.40, 10.52))
        ar = self.unit(w, "mysore", "artillery", None, "siege train", (76.62, 10.52), small=True)
        df = self.unit(w, "travancore", "infantry", None, None, (76.36, 10.13), small=True)
        e1 = self.unit(w, "eic", "infantry", None, "Company", (76.62, 10.13), small=True)
        self.play(*[GrowFromCenter(m) for m in (tp, ar, df, e1)], run_time=0.6)
        self.play(e1.animate.set_opacity(0.25), run_time=0.8)
        self.until(self.W("held", 24) - 1.3)
        arr = self.arrow(w, [(76.40, 10.50), (76.40, 10.36), (76.40, 10.31)], "mysore", width=0.24)
        self.play(arr.grow(1.0), run_time=1.0)
        self.play(Indicate(ln[0], color=TRAV, scale_factor=1.0), run_time=0.6)
        # the chart carries "Tipu lost ... and as General Medows advanced from the east, Tipu withdrew"
        ch = self.forces_chart()
        self.play(ch.intro(), run_time=0.5)
        for i in range(5):
            self.play(*ch.row(i), run_time=0.35)
        self.until(self.W("lost", 24) + 0.1)
        self.play(*ch.row(5), run_time=0.8)
        self.until(self.W("Behind", 24) - 0.6)
        self.drop_chart(ch, 0.4)
        w2 = self.world("lines", 76.40, 10.25, 70)
        self.borders(w2, 1789, posts=True, islands=False)
        self.lines(w2, draw=None)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        for n, side in (("Cranganore", LEFT), ("Alwaye", RIGHT), ("Paravur", LEFT)):
            m = self.place(w, n, side=side, size=20)
            self.play(FadeIn(m), Indicate(m[0], scale_factor=1.6), run_time=0.7)

        # ¶25: the Third Mysore War; Seringapatam, 1792; Malabar to Travancore
        self.until(self.para(25) - 0.2)
        w2 = self.world("southindia", 77.6, 11.9, 560)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1790")
        tv = self.unit(w, "travancore", "infantry", "7,778", "Travancore", (76.6, 10.35))
        ec = self.unit(w, "eic", "infantry", None, "Company", (77.35, 10.35))
        self.play(GrowFromCenter(tv), GrowFromCenter(ec), run_time=0.6)
        for n, side, yr in (("Coimbatore", RIGHT, "1790"), ("Cannanore", LEFT, "1790"),
                            ("Bangalore", RIGHT, "1791")):
            self.until(self.W(n, 25) - 0.3)
            self.set_date(yr, rt=0.3) if yr != self.date_text else None
            self.play(GrowFromCenter(self.marker(w, n, PL[n], side=side)), run_time=0.5)
        self.until(self.W("March", 25) - 0.4)
        s = self.still("17-seringapatam")
        self.cut_to(s, w, dur=0.9)
        self.set_date("March 1792")
        c = self.cap("Treaty of Seringapatam", "March 1792")
        self.until(self.W("Cornwallis", 25) - 0.4)
        self.uncap(c, 0.3)
        w = self.world("north", 76.0, 11.25, 300)
        b = self.borders(w, 1789, posts=True, islands=False)
        self.cut_to(w, s, dur=0.8)
        self.until(self.W("Malabar", 25) - 0.2)
        b = self.swap_borders(w, b, 1792, posts=True, islands=False, rt=1.4)
        self.show(self.region(w, "Malabar", PL["Malabar"], 28), self.place(w, "Tellicherry", side=LEFT, size=20))
        self.until(self.W("Wayanad", 25) - 0.3)
        self.show(self.region(w, "Wayanad", PL["Wayanad"], 24, MYS))
        self.end_fade([w])

    def forces_chart(self):
        """Strengths and losses from the sim runs (draw.json, stages.csv and summary.md of each)."""
        rows = [
            {"label": "1757", "sub": "Paravur to Thrissur", "sides": [
                {"fac": "travancore", "men": 22985, "loss": 2055}, {"fac": "zamorin", "men": 11936, "loss": 3326}]},
            {"label": "1763", "sub": "the Bharathapuzha", "sides": [
                {"fac": "travancore", "men": 15038, "loss": 689}, {"fac": "zamorin", "men": 13561, "loss": 5070}]},
            {"label": "1766", "sub": "Nedumkotta", "sides": [
                {"fac": "travancore", "men": 22546, "loss": 8436}, {"fac": "mysore", "men": 17761, "loss": 1331}]},
            {"label": "1776", "sub": "Thrissur", "sides": [
                {"fac": "travancore", "men": 3199, "loss": 114}, {"fac": "mysore", "men": 9123, "loss": 1600}]},
            {"label": "Dec 1789", "sub": "the Lines", "sides": [
                {"fac": "travancore", "men": 14734, "loss": 249}, {"fac": "mysore", "men": 12461, "loss": 2609}]},
            {"label": "Apr 1790", "sub": "the Lines", "sides": [
                {"fac": "travancore", "men": None, "loss": 2205}, {"fac": "mysore", "men": 30714, "loss": 6113}]},
        ]
        src = ("sim runs mil-1757-northern-expedition-A-s1757 · mil-1758-1767-bharathapuzha-1763-s1763 · "
               "mil-1758-1767-hyder-thrissur-1766-s1766 · mil-1768-1777-sardar-khan-1776-s1776 · "
               "mil-1788-1797-tipu-nedumkotta-s1789")
        return charts.ForcesChart(rows, src).set_z_index(12)


# ================================================================================================ 5: The Coast Made Whole
class Seg5(Seg):
    def construct(self):
        card = self.card("18-laccadives", "Chapter 5", "The Coast Made Whole", "1792 – 1799", self.para(26))
        w = self.world("north", 75.95, 11.35, 280)
        self.borders(w, 1793, posts=True, islands=False)
        for n, ll in (("Kolathiri", PL["Kolathiri"]), ("Kottayam", PL["Kottayam (Malabar)"]),
                      ("Kadathanad", PL["Kadathanad"]), ("Calicut", PL["Calicut"])):
            self.region(w, n, ll, 18)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1792")
        c = self.cap("Malabar's rajas restored", "as hereditary revenue officers")
        self.until(self.W("Pazhassi", 26) - 0.3)
        self.show(self.note(w, "Pazhassi Raja", (76.13, 11.72)), rt=0.4)
        self.until(self.W("1794", 26) - 0.4)
        self.uncap(c, 0.3)
        w2 = self.world("islands", 73.6, 10.3, 470)
        b = self.borders(w2, 1793, posts=True, islands=True)
        self.place(w2, "Cannanore", size=20, label="Cannanore (Arakkal)")
        self.region(w2, "Laccadives", PL["Laccadives"], 22)
        self.region(w2, "Amindivi", PL["Amindivi"], 20, MYS)
        self.note(w2, "Minicoy", (PL["Minicoy"][0], PL["Minicoy"][1] - 0.2), size=20)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1794")
        self.until(self.W("islands", 26) - 0.2)
        b = self.swap_borders(w, b, 1794, posts=True, islands=True, rt=1.0)
        self.until(self.W("1795", 26) - 0.5)
        s = self.still("19-fort-cochin-1795")
        self.cut_to(s, w, dur=0.9)
        self.set_date("1795")
        self.until(self.W("Fort", 26) - 0.2)
        w = self.world("central", 76.3, 9.95, 180)
        b = self.borders(w, 1794, posts=True, islands=False)
        fc = self.place(w, "Fort Cochin", side=LEFT, size=20, label="Fort Cochin (British)")
        self.cut_to(w, s, dur=0.8)
        b = self.swap_borders(w, b, 1795, posts=True, islands=False, rt=0.8)
        self.play(Indicate(fc[0], scale_factor=1.8), run_time=0.8)
        self.until(self.W("November", 26) - 0.3)
        self.set_date("November 1795")
        c = self.cap("Treaty with Jonathan Duncan", "a Company force in the kingdom, at the kingdom's cost")
        self.play(GrowFromCenter(self.unit(w, "eic", "infantry", None, "Company force", (76.75, 9.55))),
                  run_time=0.5)

        # ¶27: 1798, 1799; Canara to the Mulki; the Amindivi; the captives
        self.until(self.para(27) - 0.2)
        self.uncap(c, 0.3)
        s = self.still("07-union-1764", drift=0.008)
        self.cut_to(s, w, dur=0.9)
        self.set_date("February 1798")
        c = self.cap("Dharma Raja dies", "after forty years on the throne")
        self.until(self.W("May", 27) - 0.4)
        self.uncap(c, 0.3)
        s2 = self.still("17-seringapatam")
        self.cut_to(s2, s, dur=0.9)
        self.set_date("May 1799")
        self.until(self.W("seven", 27) - 0.3)
        tv = kg.unit_block("travancore", "infantry", "7,057", "Travancore").set_z_index(8).move_to([4.6, 1.5, 0])
        self.play(GrowFromCenter(tv), run_time=0.5)
        self.until(self.W("Canara", 27) - 0.5)
        self.play(FadeOut(tv), run_time=0.3)
        w = self.world("canara", 75.22, 12.75, 192)
        b = self.borders(w, 1795, posts=True, islands=False)
        self.place(w, "Kasaragod", size=20)
        self.place(w, "Mangalore", size=20)
        self.river(w, "Mulki", dy=0.04)
        self.cut_to(w, s2, dur=0.8)
        b = self.swap_borders(w, b, 1799, posts=True, islands=False, rt=1.4)
        self.show(self.region(w, "Canara", PL["Canara"], 26), rt=0.4)
        self.until(self.W("Amindivi", 27) - 0.5)
        w2 = self.world("islands", 73.9, 11.1, 330)
        self.borders(w2, 1799, posts=True, islands=True)
        self.region(w2, "Amindivi", PL["Amindivi"], 22, TRAV)
        self.place(w2, "Mangalore", size=20)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.until(self.W("captives", 27) - 0.4)
        self.cap("Tipu's captives come home")
        self.end_fade([w])


# ================================================================================================ E: epilogue
class SegE(Seg):
    def construct(self):
        card = self.card("20-mulki", "Epilogue", "From Cochin to the Mulki", "1757 – 1799", self.para(28))
        w = self.world("full", 75.6, 10.65, 640)
        b = self.borders(w, 1757, posts=False, islands=True)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1757")
        self.until(self.W("1799", 28) - 0.4)
        self.set_date("1799")
        b = self.swap_borders(w, b, 1799, posts=False, islands=True, rt=1.6)
        self.show(self.region(w, "Travancore", (76.98, 9.98), 34))
        self.until(self.W("beaten", 28) - 1.4)
        self.play(w.view(76.55, 10.25, 240), run_time=1.2, rate_func=SMOOTH)
        for word, text, ll, side in (("beaten", "Paravur, 1757", PL["Paravur"], LEFT),
                                     ("lost", "Nedumkotta, 1766", (76.33, 10.31), LEFT),
                                     ("held", "the Lines, 1789–90", (76.62, 10.33), RIGHT)):
            self.until(self.W(word, 28) - 0.2)
            self.play(GrowFromCenter(self.marker(w, text, ll, side=side)), run_time=0.4)
        self.until(self.W("price", 28) - 0.2)
        self.play(GrowFromCenter(self.unit(w, "eic", "infantry", None, "Company force", (76.72, 9.70))), run_time=0.5)
        self.until(self.W("How", 28) - 0.3)
        s = self.still("07-union-1764", drift=0.008)
        self.cut_to(s, w, dur=1.0, opacity=0.55)
        nxt = kg.chapter_card("Companion film", "Building the Kingdom", "1757 – 1799").set_z_index(15)
        self.play(FadeIn(nxt, shift=0.2 * UP), run_time=1.2)
        self.until(self.length - 3.2)
        note = kg.caption("An alternate history",
                          "the description lists which events are real, altered and invented").set_z_index(15)
        self.play(FadeOut(nxt), FadeIn(note), run_time=0.8)
        self.end_fade([s])
