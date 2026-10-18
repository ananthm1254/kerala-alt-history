"""Revolt and Reform, 1800-1850: one manim scene per chapter (Seg0 = cold open and title, SegP, Seg1-Seg5, SegE).

Rendered by video/pipeline/make_revolt_and_reform.py, which writes the params file (KV_PARAMS) for each segment: the
segment's start in the video, the narration offset, word times, basemaps, illustrations and the gazetteer. The shot
list is video/shotlists/revolt-and-reform-1800-1850.yaml; every number shown comes from the canon or the sim runs it
names. Render with --transparent: terrain and paintings are drawn by pipeline/mapcam.py from the track. The Seg
helper class is copied from scenes/wars_for_kerala.py (see .claude/skills/make-video/scene-patterns.md).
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

REB = kg.faction("rebels")["color"]
# division labels for the whole-coast maps, set offshore: the Kerala strip is narrower than the words at these scales
DIV = {"Travancore": (75.55, 8.70), "Cochin": (74.95, 9.90), "Malabar": (74.45, 11.30), "Canara": (73.80, 12.50)}


# ================================================================================================ 0: cold open
class Seg0(Seg):
    def construct(self):
        s1 = self.still("01-kundara", drift=0.010)
        self.play(s1.show(), *self._ai(True), run_time=1.0)
        self.set_date("11 January 1809")
        self.until(self.W("Within", 1) - 0.6)
        s2 = self.still("11-mannadi", drift=0.010)
        self.drop_date(0.4)
        self.cut_to(s2, s1, dur=1.5)
        self.until(P["chapters"]["title"]["start"] + self.off - self.t0)
        title = kg.title_card("Revolt and Reform", "1800 – 1850").shift(0.3 * UP).set_z_index(15)
        self.play(s2.show(0.6), FadeIn(title, shift=0.2 * UP), run_time=1.5)
        self.until(self.length - 1.2)
        self.play(FadeOut(title), run_time=0.7)
        self.end_fade([s2])


# ================================================================================================ P: prologue
class SegP(Seg):
    def construct(self):
        card = self.card("02-coast-1800", "Prologue", "The Kingdom of 1800", "1800", self.para(2))
        w = self.world("coast", 75.8, 10.36, 820)
        self.borders(w, 1799, posts=True, islands=True)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1800")
        self.until(self.W("Kanyakumari", 2) - 0.2)
        self.show(self.note(w, "Kanyakumari", (77.55, 8.30), size=18))
        self.until(self.W("Mulki", 2) - 0.2)
        self.show(self.place(w, "Mulki", side=LEFT, size=18))
        self.until(self.W("islands", 2) - 0.2)
        self.show(self.region(w, "Laccadives", PL["Laccadives"], 22), self.region(w, "Amindivi", PL["Amindivi"], 18))
        for word, ll in (("Travancore", DIV["Travancore"]), ("Cochin", DIV["Cochin"]), ("Malabar", DIV["Malabar"]),
                         ("Canara", DIV["Canara"])):
            self.until(self.W(word, 2) - 0.2)
            self.show(self.region(w, word, ll, 24), rt=0.4)
        self.until(self.W("styled", 2) - 0.3)
        c = self.cap("Raja of Travancore and Kerala", "the king's style from 1800")
        self.until(self.W("Pazhassi", 2) - 0.3)
        self.uncap(c, 0.3)
        self.show(self.note(w, "Pazhassi Raja", (76.10, 11.62), size=18))
        self.until(self.W("Cannanore", 2) - 0.4)
        s = self.still("03-cannanore")
        self.cut_to(s, None, dur=0.8)
        c = self.cap("The Company's force at Cannanore", "by the treaty of 1795, at the kingdom's cost")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s, w])


# ================================================================================================ 1: the Dalawa
class Seg1(Seg):
    def construct(self):
        card = self.card("04-revenue-office", "Chapter 1", "The Dalawa", "1802 – 1805", self.para(3))
        self.set_date("1800")
        self.until(self.W("1802", 3) - 0.3)
        self.set_date("1802")
        c = self.cap("Velu Thampi, Dalawa", "from 1802")
        self.until(self.W("audited", 3) - 0.3)
        self.uncap(c, 0.3)
        self.until(self.W("1803", 3) - 0.6)
        w = self.world("north", 75.95, 11.55, 280)
        b = self.borders(w, 1799, posts=True, islands=False)
        wy = self.region(w, "Wayanad", PL["Wayanad"], 24, MYS)
        self.cut_to(w, card, dur=0.8)
        self.set_date("1803")
        self.show(self.region(w, "Malabar", (75.85, 11.25), 26))
        self.until(self.W("Wayanad", 3) - 0.2)
        b = self.swap_borders(w, b, 1803, posts=True, islands=False, rt=1.2)
        self.fade(wy, rt=0.3)
        self.show(self.region(w, "Wayanad", PL["Wayanad"], 24))
        self.until(self.W("Pazhassi", 3) - 0.2)
        self.show(self.note(w, "Pazhassi Raja, karyakkar", (76.13, 11.55), size=18))

        # ¶4: the 1804 mutiny (sim pol-1798-1807-centralise-s1799)
        self.until(self.W("1804", 4) - 0.5)
        s = self.still("05-mutiny-1804")
        self.cut_to(s, w, dur=0.8)
        self.set_date("1804")
        self.until(self.W("About", 4) - 0.6)
        w = self.world("south", 77.0, 8.70, 150)
        self.borders(w, 1803, posts=True, islands=False)
        self.place(w, "Thiruvananthapuram", side=LEFT, size=20)
        self.cut_to(w, s, dur=0.8)
        c = self.cap("The Nair brigade mutiny", "1804")
        mu = self.unit(w, "rebels", "infantry", "6,363", "Nair brigade", (77.12, 8.80))
        self.play(GrowFromCenter(mu), run_time=0.6)
        self.until(self.W("faced", 4) - 0.2)
        ec = self.unit(w, "eic", "infantry", "3,407", "Company", (76.80, 8.40))
        lo = self.unit(w, "travancore", "infantry", "1,699", "Loyal troops", (77.15, 8.40))
        self.play(GrowFromCenter(ec), GrowFromCenter(lo), run_time=0.6)
        self.until(self.W("chance", 4) - 0.3)
        arr = self.arrow(w, [(77.10, 8.72), (77.03, 8.58), (76.99, 8.50)], "rebels")
        self.play(arr.grow(1.0), run_time=1.0)
        self.until(self.W("Two", 4) - 0.2)
        self.show(self.loss(mu, "−2,423"), self.loss(lo, "−148"), rt=0.5)
        self.until(self.W("ringleaders", 4) - 0.2)
        self.play(mu.animate.set_opacity(0.25), run_time=0.8)

        # ¶5: the subsidiary treaty and the subsidy chart (econ-1798-1807-s1798)
        self.until(self.para(5) - 0.3)
        self.uncap(c, 0.3)
        s = self.still("03-cannanore", drift=0.008)
        self.cut_to(s, w, dur=0.8)
        self.set_date("12 January 1805")
        c = self.cap("Subsidiary treaty with the Company", "12 January 1805")
        self.until(self.W("subsidy", 5) - 0.6)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.revenue_chart()
        self.play(ch.intro(), run_time=0.6)
        self.play(*ch.show_years([1800, 1801, 1802, 1803, 1804]), run_time=1.2)
        self.until(self.W("fixed", 5) - 0.1)
        self.play(*ch.show_years([1805]), run_time=0.8)
        self.until(self.W("paid", 5))
        self.play(*ch.show_years([1806, 1807]), run_time=0.8)
        self.until(self.para(5, end=True) + 0.2)
        self.drop_chart(ch, 0.4)

        # ¶6: Sakthan Thampuran and Pazhassi
        self.set_date("1805")
        w = self.world("central", 76.30, 10.25, 150)
        self.borders(w, 1803, posts=True, islands=False)
        self.cut_to(w, s, dur=0.7)
        self.until(self.W("Sakthan", 6) - 0.3)
        thr = self.place(w, "Thrissur", side=RIGHT, size=22)
        self.play(FadeIn(thr), Indicate(thr[0], scale_factor=1.8), run_time=0.8)
        self.show(self.note(w, "Sakthan Thampuran d. September 1805", (76.40, 10.42), size=20))
        self.until(self.W("lived", 6) - 0.5)
        s2 = self.still("06-wayanad")
        self.cut_to(s2, w, dur=0.9)
        c = self.cap("Pazhassi Raja", "the crown's karyakkar in Wayanad")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s2])

    def revenue_chart(self):
        """Revenue, subsidy and surplus, 1800-1807 (sim econ-1798-1807-s1798 fiscal.csv); before 1805 the subsidy
        is the 1795 treaty's assumed Rs 2.4 lakh (A-T7, plan gap 2)."""
        yrs = list(range(1800, 1808))
        rev = dict(zip(yrs, [36.9, 38.4, 40.5, 43.2, 45.5, 45.4, 50.9, 52.5]))
        sub = dict(zip(yrs, [2.4] * 5 + [10.7] * 3))
        sur = dict(zip(yrs, [6.4, 6.8, 7.4, 8.2, 8.8, 0.6, 2.1, 2.6]))
        return charts.RevenueChart(yrs, rev, sub, sur, "sim run econ-1798-1807-s1798", assumed=tuple(range(1800, 1805)),
                                   title="Revenue, subsidy and surplus, 1800–1807", sub="Rupees lakh a year",
                                   ymax=60, step=10).set_z_index(12)


# ================================================================================================ 2: Velu Thampi's revolt
class Seg2(Seg):
    def construct(self):
        card = self.card("08-quilon-1809", "Chapter 2", "Velu Thampi's Revolt", "1808 – 1809", self.para(7))
        w = self.world("central", 76.40, 9.95, 170)
        self.borders(w, 1803, posts=True, islands=False)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1808")
        self.until(self.W("subsidy", 7) - 0.3)
        c = self.cap("The subsidy: 10.7 lakh rupees a year", "fixed by the 1805 treaty")
        self.until(self.W("resented", 7) - 0.3)
        self.uncap(c, 0.3)
        bol = self.place(w, "Bolghatty", side=LEFT, size=20, label="the Residency, Bolghatty")
        self.play(FadeIn(bol), Indicate(bol[0], scale_factor=1.8), run_time=0.8)
        self.until(self.W("Paliath", 7) - 0.3)
        pa = self.unit(w, "rebels", "irregular", None, "Paliath Achan", (76.62, 10.08), small=True)
        self.play(GrowFromCenter(pa), run_time=0.5)
        self.until(self.W("Malabar", 7) - 0.2)
        self.play(w.view(76.30, 10.30, 170), run_time=1.4, rate_func=SMOOTH)
        self.show(self.region(w, "Malabar", (76.05, 10.85), 24), rt=0.4)

        # ¶8: Bolghatty by night; the Kundara proclamation
        self.until(self.W("December", 8) - 0.4)
        self.set_date("December 1808")
        s = self.still("07-bolghatty-night")
        self.cut_to(s, w, dur=0.8)
        self.until(self.W("Then", 8) - 0.5)
        s2 = self.still("01-kundara", drift=0.008)
        self.cut_to(s2, s, dur=0.8)
        self.set_date("11 January 1809")
        c = self.cap("The Kundara Proclamation", "11 January 1809")

        # ¶9: Quilon (15 January) and Fort Cochin (19 January) (sim mil-1808-1817-velu-thampi-revolt-s1808)
        self.until(self.para(9) - 0.3)
        self.uncap(c, 0.3)
        w = self.world("south", 76.80, 8.95, 140)
        self.borders(w, 1803, posts=True, islands=False)
        self.place(w, "Kundara", side=RIGHT, size=20)
        q = self.place(w, "Quilon", side=LEFT, size=22)
        self.cut_to(w, s2, dur=0.8)
        self.set_date("15 January 1809")
        rb = self.unit(w, "rebels", "irregular", "28,387", "Nair levies", (76.95, 9.20))
        co = self.unit(w, "eic", "infantry", "2,763", "Chalmers", (76.66, 8.70))
        self.play(GrowFromCenter(rb), GrowFromCenter(co), run_time=0.6)
        self.until(self.W("best", 9) - 0.6)
        arr = self.arrow(w, [(76.92, 9.12), (76.76, 8.98), (76.62, 8.89)], "rebels", width=0.24)
        self.follow(rb, arr, offset=0.55 * UP + 0.4 * RIGHT)
        self.play(arr.grow(1.0), run_time=1.6)
        self.fade(q, rt=0.3)
        self.play(GrowFromCenter(self.marker(w, "Quilon", PL["Quilon"])), run_time=0.5)
        self.until(self.W("Nearly", 9) - 0.2)
        self.show(self.loss(rb, "−1,382"), self.loss(co, "−181"), rt=0.5)
        self.until(self.W("nineteenth", 9) - 0.5)
        s = self.still("x-fort-cochin", drift=0.008)
        self.cut_to(s, w, dur=0.8)
        self.set_date("19 January 1809")
        c = self.cap("Fort Cochin: 3,379 rebels repulsed", "by Major Hewitt's 892 · killed and wounded 446 and 41")

        # ¶10: Aramboly, Udayagiri, Padmanabhapuram
        self.until(self.para(10) - 0.3)
        self.uncap(c, 0.3)
        s2 = self.still("09-aramboly")
        self.cut_to(s2, s, dur=0.8)
        self.set_date("1809")
        self.until(self.W("held", 10) - 0.8)
        w = self.world("south", 77.25, 8.50, 130)
        self.borders(w, 1803, posts=True, islands=False)
        self.place(w, "Padmanabhapuram", side=LEFT, size=20)
        self.cut_to(w, s2, dur=0.8)
        rl = self.unit(w, "rebels", "irregular", "12,173", "Rebel lines", (77.38, 8.45))
        sl = self.unit(w, "eic", "infantry", "5,801", "Saint Leger", (77.72, 8.55))
        self.play(GrowFromCenter(rl), GrowFromCenter(sl), run_time=0.6)
        arr = self.arrow(w, [(77.70, 8.45), (77.61, 8.33), (77.53, 8.26)], "eic", width=0.22)
        self.play(arr.grow(1.0), run_time=1.0)
        self.until(self.W("fell", 10) - 0.2)
        self.play(GrowFromCenter(self.marker(w, "Aramboly", PL["Aramboly"], side=RIGHT)), run_time=0.5)
        self.show(self.loss(rl, "−2,901"), self.loss(sl, "−346"), rt=0.5)
        self.until(self.W("Udayagiri", 10) - 0.4)
        s = self.still("10-padmanabhapuram")
        self.cut_to(s, None, dur=0.8)
        c = self.cap("Udayagiri and Padmanabhapuram fall", "1809")

        # ¶11: Malabar quiet; Mannadi; the aftermath
        self.until(self.para(11) - 0.3)
        self.uncap(c, 0.3)
        w2 = self.world("full", 76.05, 10.30, 520)
        self.borders(w2, 1803, posts=False, islands=False)
        self.cut_to(w2, s, dur=0.8)
        self.drop_layer(w)
        w = w2
        self.show(self.region(w, "Malabar", (75.95, 11.35), 26), self.note(w, "quiet", (75.95, 11.12), size=20))
        self.until(self.W("Pazhassi", 11) - 0.2)
        self.show(self.note(w, "Pazhassi Raja: loyal", (76.25, 11.80), size=18))
        self.until(self.W("March", 11) - 0.6)
        s = self.still("11-mannadi")
        self.cut_to(s, w, dur=0.9)
        self.set_date("29 March 1809")
        c = self.cap("Velu Thampi dies at Mannadi", "29 March 1809")
        self.until(self.W("Paliath", 11) - 0.4)
        self.uncap(c, 0.3)
        c = self.cap("Ummini Thampi, Dewan", "the Paliath Achan deported; the Nair battalions disbanded")

        # ¶12: the cost
        self.until(self.para(12) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1809")
        w = self.world("south", 76.95, 8.75, 200)
        self.borders(w, 1803, posts=False, islands=False)
        self.cut_to(w, s, dur=0.8)
        for n, side in (("Quilon", LEFT), ("Aramboly", RIGHT), ("Mannadi", RIGHT)):
            self.show(self.marker(w, n, PL[n], side=side), rt=0.25)
        self.until(self.W("About", 12) - 0.2)
        c = self.cap("About 2,300 rebels and 9,000 civilians dead", "three months of war")
        self.until(self.W("indemnity", 12) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("Indemnity: 15.1 lakh rupees", "a quarter of a year's revenue · arrears cleared by 1811")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([w])


# ================================================================================================ 3: the Ranis and the Resident
class Seg3(Seg):
    def construct(self):
        card = self.card("12-rani-court", "Chapter 3", "The Ranis and the Resident", "1810 – 1829", self.para(13))
        self.set_date("November 1810")
        c = self.cap("Rani Gowri Lakshmi Bayi", "from November 1810")
        self.until(self.W("Munro", 13) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("Colonel John Munro", "Resident, and Dewan 1811–1814")
        self.until(self.W("courts", 13) - 0.6)
        self.uncap(c, 0.3)
        w = self.world("full", 75.6, 10.65, 640)
        self.borders(w, 1803, posts=False, islands=False)
        self.cut_to(w, card, dur=0.8)
        self.set_date("1811")
        for name, ll in DIV.items():
            self.show(self.region(w, name, ll, 24), rt=0.3)
        c = self.cap("New courts in all four divisions", "1811")
        self.until(self.W("temples", 13) - 0.4)
        self.uncap(c, 0.3)
        c = self.cap("1,471 temples taken over by the state", "348 major and 1,123 minor · September 1811")

        # ¶14: the slave-trade ban; vaccination; Swathi Thirunal; the regency
        self.until(self.W("1812", 14) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1812")
        c = self.cap("The sale of slaves banned in every division", "5 December 1812")
        self.until(self.W("1813", 14) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1813")
        c = self.cap("Vaccination begins", "1813")
        self.until(self.W("Swathi", 14) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("Swathi Thirunal born", "16 April 1813")
        self.until(self.W("1815", 14) - 0.4)
        self.uncap(c, 0.3)
        s = self.still("12-rani-court", drift=0.008)
        self.cut_to(s, None, dur=0.8)
        self.set_date("1815")
        c = self.cap("Gowri Parvathi Bayi, regent", "from 1815")

        # ¶15: the trustees' rising (1816); the Royal Rescript (1817)
        self.until(self.W("1816", 15) - 0.4)
        self.uncap(c, 0.3)
        self.back_to(w, s)
        self.set_date("1816")
        self.show(self.marker(w, "Temple trustees' rising", (76.75, 9.45), side=RIGHT), rt=0.4)
        self.until(self.W("June", 15) - 0.5)
        s = self.still("13-village-school")
        self.cut_to(s, None, dur=0.8)
        self.set_date("June 1817")
        c = self.cap("The Royal Rescript on education", "June 1817")
        self.until(self.W("money", 15) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("About 43,000 rupees a year", "village schools open to Ezhava, Tiyya and Nadar children")

        # ¶16: the rising against the open schools
        self.until(self.para(16) - 0.3)
        self.uncap(c, 0.3)
        s2 = self.still("14-school-burning")
        self.cut_to(s2, s, dur=0.8)
        self.until(self.W("More", 16) - 0.2)
        c = self.cap("The rising against the open schools, 1817", "killed and wounded: 1,142 rebels, 113 government")
        self.until(self.W("regency", 16) - 0.2)
        self.uncap(c, 0.3)

        # ¶17: cholera (epi-1818-1827-s1818)
        self.until(self.para(17) - 0.4)
        s = self.still("16-cholera-port")
        self.cut_to(s, s2, dur=0.8)
        self.set_date("September 1818")
        self.until(self.W("two", 17) - 0.3)
        self.back_to(w, s)
        self.set_date("1818 – 1819")
        for n, side in (("Mangalore", LEFT), ("Calicut", LEFT), ("Fort Cochin", LEFT), ("Quilon", LEFT)):
            self.show(self.place(w, n, side=side, size=18), rt=0.2)
        c = self.cap("Cholera: about 55,500 dead", "37,000 in 1818, 18,500 in 1819")

        # ¶18: girls' classes; the 1824 regulation; the Malabar landlords' rising (pol-1818-1827-grow-s1822)
        self.until(self.para(18) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1820")
        self.until(self.W("1824", 18) - 0.4)
        s = self.still("15-paddy-slaves")
        self.cut_to(s, None, dur=0.8)
        self.set_date("1824")
        c = self.cap("The slaves' protection regulation", "1824")
        self.until(self.W("landlords", 18) - 0.6)
        self.uncap(c, 0.3)
        w2 = self.world("north", 76.05, 11.25, 240)
        self.borders(w2, 1803, posts=False, islands=False)
        self.region(w2, "Malabar", (75.85, 11.60), 26)
        self.cut_to(w2, s, dur=0.8)
        self.drop_layer(w)
        w = w2
        self.until(self.W("five", 18) - 0.3)
        rb = self.unit(w, "rebels", "irregular", "4,857", "Landlords' retainers", (76.20, 11.15))
        self.play(GrowFromCenter(rb), run_time=0.5)
        self.until(self.W("Two", 18) - 0.2)
        ec = self.unit(w, "eic", "infantry", "615", "Company", (75.85, 10.85), small=True)
        kt = self.unit(w, "travancore", "infantry", "1,832", "Kerala", (76.25, 10.85), small=True)
        self.play(GrowFromCenter(ec), GrowFromCenter(kt), run_time=0.5)
        self.until(self.W("broke", 18) - 0.1)
        self.show(self.loss(rb, "−889"), self.loss(kt, "−70"), rt=0.4)

        # ¶19: the Channar clashes; the jacket for all (1829); Swathi Thirunal takes power
        self.until(self.para(19) - 0.3)
        w2 = self.world("south", 77.10, 8.55, 160)
        self.borders(w2, 1817, posts=False, islands=False)
        self.place(w2, "Nagercoil", side=LEFT, size=20)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1822")
        self.until(self.W("1822", 19) - 0.2)
        self.show(self.marker(w, "Channar clashes", (77.30, 8.32), side=RIGHT), rt=0.4)
        self.until(self.W("1827", 19) - 0.2)
        self.set_date("1827")
        self.until(self.W("1829", 19) - 0.4)
        s = self.still("13-village-school", drift=0.008)
        self.cut_to(s, None, dur=0.8)
        self.set_date("1829")
        c = self.cap("A jacket for any woman, of any caste or religion", "proclamation of 1829")
        self.until(self.W("April", 19) - 0.4)
        self.uncap(c, 0.3)
        s2 = self.still("12-rani-court", drift=0.008)
        self.cut_to(s2, s, dur=0.8)
        self.set_date("April 1829")
        c = self.cap("Swathi Thirunal takes power", "aged sixteen, April 1829")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s2, w])


# ================================================================================================ 4: Swathi Thirunal
class Seg4(Seg):
    def construct(self):
        card = self.card("19-canal-works", "Chapter 4", "Swathi Thirunal", "1829 – 1846", self.para(20))
        self.set_date("1829")
        self.until(self.W("reserve", 20) - 0.3)
        c = self.cap("The regency's reserve: about 65 lakh rupees", "January 1828")
        self.until(self.W("Subba", 20) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1830")
        c = self.cap("Subba Rao, Dewan", "1830")
        self.until(self.W("canals", 20) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("78 lakh rupees on canals, roads and tanks", "1830 – 1837")

        # ¶21: the institutions at Thiruvananthapuram
        self.until(self.para(21) - 0.3)
        self.uncap(c, 0.3)
        w = self.world("south", 76.95, 8.60, 130)
        self.borders(w, 1817, posts=False, islands=False)
        self.place(w, "Thiruvananthapuram", side=LEFT, size=22)
        self.cut_to(w, card, dur=0.8)
        items = [("survey", "1832", "survey office"), ("Press", "1834", "Government Press, Malayalam gazette"),
                 ("English", "1834", "English school"), ("college", "1836", "college department"),
                 ("observatory", "1837", "observatory"), ("hospital", "1837", "charity hospital")]
        for i, (word, yr, text) in enumerate(items):
            self.until(self.W(word, 21) - 0.25)
            if yr != self.date_text:
                self.set_date(yr, rt=0.3)
            self.show(self.note(w, f"{yr}  {text}", (77.30, 8.98 - i * 0.085), size=17, bold=True), rt=0.3)
            if word in ("Press", "observatory"):
                s = self.still("17-press" if word == "Press" else "18-observatory")
                self.cut_to(s, None, dur=0.7)
                self.until(self.W("English" if word == "Press" else "hospital", 21) - 0.6)
                self.back_to(w, s, dur=0.5)
        self.until(self.W("census", 21) - 0.3)
        self.set_date("1836")
        c = self.cap("Census of Travancore: 1,280,668", "perhaps four in five of those there")

        # ¶22: Pazhassi's death; Coorg; the Amara Sullia rising (pol-1828-1837-expanded-jacket-for-all-s1830)
        self.until(self.para(22) - 0.3)
        self.uncap(c, 0.3)
        w2 = self.world("ghats", 75.55, 12.15, 260)
        self.borders(w2, 1817, posts=False, islands=False)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1834")
        self.show(self.region(w, "Wayanad", PL["Wayanad"], 22),
                  self.note(w, "Pazhassi Raja d. 1834, aged 81", (76.13, 11.50), size=17))
        self.until(self.W("Coorg", 22) - 0.2)
        self.show(self.region(w, "Coorg", (75.85, 12.40), 26, EIC),
                  self.note(w, "the Company's, 1834", (75.85, 12.28), size=16))
        self.until(self.W("1837", 22) - 0.4)
        self.set_date("1837")
        mg = self.place(w, "Mangalore", side=LEFT, size=20)
        su = self.place(w, "Sullia", side=RIGHT, size=18)
        rb = self.unit(w, "rebels", "irregular", "2,996", "Coorg and Sullia", (75.55, 12.75))
        self.play(FadeIn(mg), FadeIn(su), GrowFromCenter(rb), run_time=0.6)
        self.until(self.W("marching", 22) - 0.4)
        arr = self.arrow(w, ["Sullia", (75.15, 12.80), (74.92, 12.87)], "rebels", width=0.22)
        self.follow(rb, arr, offset=0.5 * UP)
        self.play(arr.grow(1.0), run_time=1.6)
        self.until(self.W("regulars", 22) - 0.3)
        ec = self.unit(w, "eic", "infantry", "887", "Company", (74.95, 12.55), small=True)
        kt = self.unit(w, "travancore", "infantry", "2,325", "Kerala", (75.25, 12.55), small=True)
        self.play(GrowFromCenter(ec), GrowFromCenter(kt), run_time=0.5)
        self.show(self.loss(rb, "−766"), self.loss(kt, "−98"), rt=0.4)

        # ¶23: Vaikundar tolerated; the 1838 rising; the risings chart
        self.until(self.para(23) - 0.3)
        w2 = self.world("south", 77.15, 8.55, 150)
        self.borders(w2, 1817, posts=False, islands=False)
        self.cut_to(w2, w, dur=0.8)
        w = w2
        self.set_date("1833")
        self.until(self.W("Vaikundar", 23) - 0.3)
        sw = self.place(w, "Swamithope", side=RIGHT, size=20)
        self.play(FadeIn(sw), Indicate(sw[0], scale_factor=1.8), run_time=0.7)
        self.show(self.note(w, "Ayya Vaikundar", (77.55, 8.22), size=18))
        self.until(self.W("1838", 23) - 0.3)
        self.set_date("1838")
        rb = self.unit(w, "rebels", "irregular", "4,147", "Conservatives", (77.28, 8.65))
        kt = self.unit(w, "travancore", "infantry", "1,611", "Kerala", (76.95, 8.72), small=True)
        ec = self.unit(w, "eic", "infantry", "769", "Company", (76.95, 8.45), small=True)
        self.play(GrowFromCenter(rb), GrowFromCenter(kt), GrowFromCenter(ec), run_time=0.6)
        self.until(self.W("crushed", 23) - 0.2)
        self.show(self.loss(rb, "−1,092"), self.loss(kt, "−45"), rt=0.4)
        self.until(self.W("last", 23) - 0.4)
        self.drop_date(0.3)
        ch = self.risings_chart()
        self.play(ch.intro(), run_time=0.5)
        for i in range(7):
            self.play(*ch.row(i), run_time=0.35)
        self.until(self.para(24) + 3.5)
        self.drop_chart(ch, 0.4)

        # ¶24: Cullen and the treaty line
        self.set_date("1840")
        s = self.still("21-palace-temple", drift=0.008)
        self.cut_to(s, w, dur=0.8)
        c = self.cap("Major-General William Cullen, Resident", "from September 1840")
        self.until(self.W("kept", 24) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1842")
        c = self.cap("The king keeps his Dewan", "the Resident held to the treaty's business")

        # ¶25: the Free Birth Proclamation; four English schools; Swathi Thirunal's death
        self.until(self.para(25) - 0.3)
        self.uncap(c, 0.3)
        s2 = self.still("15-paddy-slaves", drift=0.008)
        self.cut_to(s2, s, dur=0.8)
        self.set_date("1843")
        c = self.cap("The Free Birth Proclamation, 1843", "the state's slaves freed · every child born to a slave free")
        self.until(self.W("English", 25) - 0.6)
        self.uncap(c, 0.3)
        w = self.world("full", 75.6, 10.65, 640)
        self.borders(w, 1817, posts=False, islands=False)
        self.cut_to(w, s2, dur=0.8)
        for word, name, side in (("Kollam", "Quilon", LEFT), ("Kottayam", "Kottayam", RIGHT),
                                 ("Calicut", "Calicut", LEFT), ("Mangalore", "Mangalore", LEFT)):
            self.until(self.W(word, 25) - 0.2)
            m = self.place(w, name, side=side, size=20, label=word)
            self.play(FadeIn(m), Indicate(m[0], scale_factor=1.8), run_time=0.4)
        self.until(self.W("December", 25) - 0.5)
        s = self.still("21-palace-temple", drift=0.008)
        self.cut_to(s, w, dur=0.8)
        self.set_date("27 December 1846")
        c = self.cap("Swathi Thirunal dies, aged 33", "27 December 1846")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s])

    def risings_chart(self):
        """Strengths and losses of the risings fought, 1804-1838 (pol and mil runs). The 1817 strengths were not
        recorded (A-V13 range only; plan gap 3). Cochin 1809 and the 1816 trustees are left off for space."""
        R, K, E = "rebels", "travancore", "eic"
        rows = [
            {"label": "1804", "sub": "the Nair brigade", "sides": [
                {"fac": R, "men": 6363, "loss": 2423}, {"fac": K, "name": "Government", "men": 5106, "loss": 148}]},
            {"label": "1809", "sub": "Quilon", "sides": [
                {"fac": R, "men": 28387, "loss": 1382}, {"fac": E, "name": "Company", "men": 2763, "loss": 181}]},
            {"label": "1809", "sub": "Aramboly", "sides": [
                {"fac": R, "men": 12173, "loss": 2901}, {"fac": E, "name": "Company", "men": 5801, "loss": 346}]},
            {"label": "1817", "sub": "against the open schools", "sides": [
                {"fac": R, "men": None, "loss": 1142}, {"fac": K, "name": "Government", "men": None, "loss": 113}]},
            {"label": "1824", "sub": "Malabar landlords", "sides": [
                {"fac": R, "men": 4857, "loss": 889}, {"fac": K, "name": "Government", "men": 2447, "loss": 70}]},
            {"label": "1837", "sub": "Coorg and Sullia", "sides": [
                {"fac": R, "men": 2996, "loss": 766}, {"fac": K, "name": "Government", "men": 3211, "loss": 98}]},
            {"label": "1838", "sub": "the conservatives", "sides": [
                {"fac": R, "men": 4147, "loss": 1092}, {"fac": K, "name": "Government", "men": 2380, "loss": 45}]},
        ]
        src = ("sim runs pol-1798-1807-centralise-s1799 · mil-1808-1817-velu-thampi-revolt-s1808 · "
               "pol-1808-1817-funded-open-s1811 · pol-1818-1827-grow-s1822 · pol-1828-1837-expanded-jacket-for-all-s1830"
               " · pol-1838-1847-grow-free-womb-tolerate-s1840")
        return charts.ForcesChart(rows, src, xmax=30000, title="Risings against the crown, 1804–1838",
                                  sub="Men engaged (bar) and killed or wounded (dark)").set_z_index(12)


# ================================================================================================ 5: Emancipation
class Seg5(Seg):
    def construct(self):
        card = self.card("22-tellicherry-press", "Chapter 5", "Emancipation", "1847 – 1850", self.para(26))
        s = self.still("21-palace-temple", drift=0.008)
        self.cut_to(s, card, dur=0.8)
        self.set_date("1847")
        self.until(self.W("February", 26) - 0.3)
        c = self.cap("Uthram Thirunal installed", "February 1847")
        self.until(self.W("Krishna", 26) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("Krishna Rao, Dewan", "the price of recognition")
        self.until(self.W("devout", 26) - 0.3)
        self.uncap(c, 0.3)

        # ¶27: newspapers; the petition; Mappila outbreaks (unrest-1838-1847-s1839, unrest-1848-1857-accommodate-s1849)
        self.until(self.W("newspapers", 27) - 0.5)
        s2 = self.still("22-tellicherry-press", drift=0.008)
        self.cut_to(s2, s, dur=0.8)
        c = self.cap("The first Malayalam newspapers", "Tellicherry, 1847")
        self.until(self.W("missionaries", 27) - 0.2)
        self.uncap(c, 0.3)
        self.until(self.W("Malabar", 27) - 0.6)
        w = self.world("north", 76.05, 11.20, 200)
        self.borders(w, 1817, posts=False, islands=False)
        self.place(w, "Calicut", side=LEFT, size=18)
        self.region(w, "Ernad", (76.30, 11.40), 22)
        self.cut_to(w, s2, dur=0.8)
        pts = [(76.18, 11.08), (75.98, 11.22), (76.30, 11.15), (76.05, 10.95)]
        for k, (word, yr) in enumerate((("one", "1847"), ("three", "1848"))):
            self.until(self.W(word, 27) - 0.2)
            self.set_date(yr, rt=0.3)
            ms = [self.marker(w, "", p) for p in ([pts[0]] if k == 0 else pts[1:])]
            self.play(*[GrowFromCenter(m) for m in ms], run_time=0.4)
        self.until(self.W("largest", 27) - 0.2)
        c = self.cap("A band of 64 kills 18", "and is killed by about 170 Kerala troops, 1848")

        # ¶28: the Ernad court; the Emancipation Proclamation
        self.until(self.para(28) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1850")
        self.until(self.W("Ernad", 28) - 0.2)
        self.show(self.region(w, "Valluvanad", PL["Valluvanad (1850)"], 20))
        c = self.cap("The Ernad court of rents and evictions", "1850")
        self.until(self.W("Emancipation", 28) - 0.5)
        self.uncap(c, 0.3)
        s = self.still("15-paddy-slaves", drift=0.008)
        self.cut_to(s, w, dur=0.8)
        c = self.cap("The Emancipation Proclamation", "1850 · all slavery abolished in the four divisions")
        self.until(self.W("bonds", 28) - 0.3)
        self.uncap(c, 0.3)
        c = self.cap("Ten-year bonds: 5 rupees a slave", "about 30 lakh rupees")

        # ¶29: freed
        self.until(self.para(29) - 0.3)
        self.uncap(c, 0.3)
        s2 = self.still("23-freed-families")
        self.cut_to(s2, s, dur=0.9)
        c = self.cap("About 600,000 people freed", "nearly one in seven of the kingdom")
        self.until(self.W("landholders", 29) - 0.2)
        self.uncap(c, 0.3)
        self.end_fade([s2])


# ================================================================================================ E: epilogue
class SegE(Seg):
    def construct(self):
        card = self.card("02-coast-1800", "Epilogue", "Fifty Years", "1800 – 1850", self.para(30))
        w = self.world("full", 75.6, 10.65, 640)
        self.borders(w, 1817, posts=False, islands=True)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1850")
        c = self.cap("Population: 3.35 million (1808) → 4.39 million (1848)",
                     "sim runs demog-1798-1807-s1798 · demog-1838-1847-s1838")
        self.until(self.W("courts", 30) - 0.4)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.schools_chart()
        self.play(ch.intro(), run_time=0.6)
        self.until(self.W("schools", 30) - 0.3)
        self.play(*ch.series(0), run_time=1.0)
        self.until(self.W("ten", 30) - 0.2)
        self.play(*ch.series(1), run_time=0.8)
        self.play(*ch.series(2), run_time=0.8)
        self.until(self.W("enemies", 30) - 0.2)
        self.drop_chart(ch, 0.5)
        self.play(w.view(76.05, 11.25, 380), run_time=1.2, rate_func=SMOOTH)
        self.show(self.region(w, "Malabar", (75.95, 11.35), 26))
        self.until(self.W("answer", 30) - 0.5)
        s = self.still("18-observatory", drift=0.008)
        self.cut_to(s, w, dur=1.0, opacity=0.55)
        nxt = kg.chapter_card("Next film", "The University and the Railway", "1850 –").set_z_index(15)
        self.play(FadeIn(nxt, shift=0.2 * UP), run_time=1.2)
        self.until(self.length - 3.2)
        note = kg.caption("An alternate history", "built from the project's timeline and simulations").set_z_index(15)
        self.play(FadeOut(nxt), FadeIn(note), run_time=0.8)
        self.end_fade([s])

    def schools_chart(self):
        """State school places per 100 school-age children, and male literacy in Travancore (all men, and Ezhava,
        Tiyya and Nadar men), 1817-1847 (timeline 1817, 1827, 1837, 1847 from the soc runs)."""
        yrs = [1817, 1827, 1837, 1847]
        series = [
            {"name": "school places per 100 children", "color": "#C9A227",
             "values": {1817: 1.2, 1827: 3.9, 1837: 6.9, 1847: 9.8}},
            {"name": "men literate, Travancore (%)", "color": TRAV,
             "values": {1817: 11.0, 1827: 12.1, 1837: 13.5, 1847: 15.5}},
            {"name": "Ezhava, Tiyya and Nadar men (%)", "color": "#6B4C9A",
             "values": {1827: 1.6, 1837: 2.9, 1847: 4.9}},
        ]
        src = "sim runs soc-1808-1817-s1808 · soc-1818-1827-s1818 · soc-1828-1837-s1828 · soc-1838-1847-s1838"
        return charts.GroupedBars(yrs, series, src, "Schools and literacy, 1817–1847",
                                  "Places per 100 school-age children, and literacy of men", ymax=20,
                                  step=5).set_z_index(12)
