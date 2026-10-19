"""Building the Kingdom, 1757-1850: one manim scene per chapter (Seg0 = cold open and title, SegP, Seg1-Seg5, SegE).

The administrative, social and cultural companion to "The Wars for Kerala" and "Revolt and Reform". Rendered by
video/pipeline/make_building_the_kingdom.py, which writes the params file (KV_PARAMS) for each segment. The shot list
is video/shotlists/building-the-kingdom-1757-1850.yaml; every number shown comes from the canon or the sim runs it
names. Render with --transparent: terrain and paintings are drawn by pipeline/mapcam.py from the track. The Seg
helper class is copied from scenes/revolt_and_reform.py (see .claude/skills/make-video/scene-patterns.md); the charts
use pipeline/charts.py (LineChart, TimelineStrip and GroupedBars).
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



    # ---- added for this film
    def recap(self, c, text: str, sub: str | None = None, at=None):
        """Swap the current caption (or None) for a new one; `at` places it (e.g. in a chart's empty corner, so it
        doesn't cover the chart's title)."""
        if c is not None and c in self.caps:
            self.uncap(c, 0.3)
        if at is None:
            return self.cap(text, sub)
        c = kg.caption(text, sub, size=24).set_z_index(15).move_to([*at, 0])
        self.play(FadeIn(c, shift=0.1 * DOWN), run_time=0.6)
        self.caps.append(c)
        return c

    def pin_in(self, w, name: str, side=RIGHT, size: float = 20, label: str | None = None):
        """A place pin that fades in with a pulse on its dot."""
        p = self.place(w, name, side=side, size=size, label=label)
        self.play(FadeIn(p), Indicate(p[0], scale_factor=1.8), run_time=0.7)
        return p


TRAV, COCH, ZAM, MYS, EIC = (kg.faction(k)["color"] for k in ("travancore", "cochin", "zamorin", "mysore", "eic"))
# division labels for the whole-coast maps, set offshore: the Kerala strip is narrower than the words at these scales
DIV = {"Travancore": (75.55, 8.70), "Cochin": (74.95, 9.90), "Malabar": (74.45, 11.30), "Canara": (73.80, 12.50)}
SAND, SKY, CLAY, SAGE = "#C9B99A", "#9DB7C4", "#C79A7A", "#A8B88A"
CHART_CAP = (-2.05, 1.50)   # the empty upper left of the revenue chart (1760s-1800, 60-100 lakh)

# Revenue in Rs lakh a year, total_rs from the econ runs (1757: Travancore only, econ-1757-s1757)
REV = dict(zip(range(1757, 1851), [21.4, 26.9, 26.9, 24.5, 26.9, 20.6, 26.9, 28.2, 25.8, 26.6, 31.0, 33.8, 32.2, 37.8,
    41.1, 31.8, 31.7, 31.4, 31.2, 34.0, 32.2, 30.5, 31.9, 35.1, 34.7, 32.9, 30.4, 30.5, 28.1, 24.7, 32.6, 32.6, 29.7,
    37.0, 37.8, 43.2, 49.5, 45.5, 43.7, 36.7, 40.2, 37.9, 36.4, 36.9, 38.4, 40.5, 43.2, 45.5, 45.4, 50.9, 52.5, 59.7,
    60.0, 61.4, 67.4, 72.0, 70.8, 66.4, 65.4, 55.6, 63.9, 62.7, 61.8, 66.8, 66.9, 69.9, 74.5, 76.8, 89.6, 88.4, 88.9,
    92.4, 88.5, 86.0, 77.7, 84.4, 90.7, 80.9, 91.6, 88.5, 84.2, 90.8, 90.3, 93.1, 82.6, 92.8, 94.8, 93.2, 89.7, 85.4,
    92.9, 89.2, 87.2, 84.6]))
REV_SRC = "sim runs econ-1757-s1757 … econ-1848-1857-s1848 (fiscal.csv)"
# Population in millions on 1 January, by division (demog runs; timeline 1757, 1777, 1787, 1847)
POP_YEARS = [1758, 1768, 1778, 1788, 1798, 1808, 1818, 1828, 1838, 1848]
POP = {"Travancore": [1.036, 1.077, 1.151, 1.215, 1.279, 1.350, 1.430, 1.519, 1.643, 1.784],
       "Malabar": [1.029, 1.071, 1.118, 1.182, 1.244, 1.325, 1.414, 1.483, 1.590, 1.711],
       "Cochin": [0.251, 0.258, 0.279, 0.295, 0.312, 0.330, 0.350, 0.373, 0.404, 0.440],
       "Canara": [0.264, 0.280, 0.297, 0.301, 0.320, 0.349, 0.372, 0.391, 0.419, 0.452]}


# ================================================================================================ 0: cold open
class Seg0(Seg):
    def construct(self):
        s1 = self.still("01-capital-move", drift=0.010)
        self.play(s1.show(), *self._ai(True), run_time=1.0)
        self.set_date("1795")
        self.until(self.W("moved", 1) - 0.4)
        w = self.world("south", 77.12, 8.40, 120)
        self.borders(w, 1795, posts=False, islands=False)
        self.place(w, "Padmanabhapuram", side=RIGHT, size=20)
        self.cut_to(w, s1, dur=0.8)
        tvm = self.place(w, "Thiruvananthapuram", side=LEFT, size=22)
        arr = self.arrow(w, ["Padmanabhapuram", (77.18, 8.37), "Thiruvananthapuram"], "travancore", width=0.16)
        self.play(arr.grow(1.0), run_time=1.6, rate_func=SMOOTH)
        self.play(FadeIn(tvm), Indicate(tvm[0], scale_factor=1.8), run_time=0.6)
        self.until(self.W("school", 1) - 0.5)
        s2 = self.still("x-revenue-office", drift=0.010)
        self.cut_to(s2, w, dur=1.0)
        c = self.cap("A school for the clerks of the revenue service", "Thiruvananthapuram, 1795")
        self.until(P["chapters"]["title"]["start"] + self.off - self.t0)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        title = kg.title_card("Building the Kingdom", "1757 – 1850").shift(0.3 * UP).set_z_index(15)
        self.play(s2.show(0.6), FadeIn(title, shift=0.2 * UP), run_time=1.5)
        self.until(self.length - 1.2)
        self.play(FadeOut(title), run_time=0.7)
        self.end_fade([s2])


# ================================================================================================ P: prologue
class SegP(Seg):
    def construct(self):
        card = self.card("x-udayagiri-drill", "Prologue", "A State Built for War", "1757", self.para(2))
        w = self.world("full", 76.90, 9.40, 340)
        b = self.borders(w, 1757, posts=True, islands=False)
        self.region(w, "Travancore", PL["Travancore"], 26)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1757")
        self.until(self.W("million", 2) - 0.4)
        c = self.cap("About 1.04 million people", "Travancore, January 1758 · demog-1757-s1757")
        self.until(self.W("revenue", 2) - 0.3)
        c = self.recap(c, "Revenue: 21.4 lakh rupees", "1757 · econ-1757-s1757 · pepper sold as a state monopoly")
        self.until(self.W("Fifty", 2) - 0.3)
        c = self.recap(c, "About 50,000 men under arms")
        self.until(self.W("Schools", 2) - 0.4)
        self.uncap(c, 0.3)
        s = self.still("x-village-school", drift=0.010)
        self.cut_to(s, None, dur=0.8)
        c = self.cap("Village schools, Sanskrit colleges, Ayurvedic physicians", "private, with no part for the state")

        # ¶3: the frame of the film: the kingdom of 1799 on the whole coast
        self.until(self.para(3) - 0.3)
        self.uncap(c, 0.3)
        self.back_to(w, s, dur=0.8)
        self.until(self.W("everything", 3) - 0.6)
        self.set_date("1757 – 1850")
        b = self.swap_borders(w, b, 1799, posts=False, islands=True, rt=1.0)
        self.play(w.view(75.60, 10.65, 640), run_time=2.0, rate_func=SMOOTH)
        for k in ("Cochin", "Malabar", "Canara"):
            self.show(self.region(w, k, DIV[k], 22), rt=0.3)
        self.end_fade([w])


# ================================================================================================ 1: the king's men
class Seg1(Seg):
    def construct(self):
        card = self.card("x-union-1764", "Chapter 1", "The King's Men", "1758 – 1799", self.para(4))
        self.set_date("July 1758")
        c = self.cap("Karthika Thirunal Rama Varma, the Dharma Raja", "reigned 1758–1798")
        self.until(self.W("Dalawa", 4) - 0.4)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.ministers_chart()
        self.play(ch.intro(), run_time=0.6)
        for i, word in enumerate(["Ayyappan", "Subbayyan", "Gopalayyan", "Vadiswaran", "Mullan"]):
            self.until(self.W(word, 4) - 0.2)
            self.play(*ch.item(i), run_time=0.7)
        self.until(self.para(4, end=True) - 0.2)
        self.play(*ch.item(5), run_time=0.5)
        self.play(*ch.item(6), run_time=0.5)

        # ¶5: Cochin taken from the inside (borders 1757 -> 1762)
        self.until(self.para(5) - 0.4)
        w = self.world("central", 76.33, 10.10, 150)
        b = self.borders(w, 1757, posts=True, islands=False)
        self.region(w, "Cochin", (76.45, 10.35), 26, COCH)
        self.drop_chart(ch, 0.4)
        self.cut_to(w, card, dur=0.8)
        self.until(self.W("1758", 5) - 0.3)
        self.set_date("1758")
        c = self.cap("The Raja of Cochin pledges half his revenue", "against the cost of the war")
        self.until(self.W("1759", 5) - 0.3)
        self.set_date("1759")
        c = self.recap(c, "Cochin hands over defence and foreign affairs", "its court split: the Dutch party and Travancore's")
        self.until(self.W("1760", 5) - 0.3)
        self.set_date("1760")
        self.uncap(c, 0.3)
        self.pin_in(w, "Thripunithura", side=RIGHT, size=20)
        self.until(self.W("garrison", 5) - 0.3)
        c = self.cap("A Travancore garrison at Thripunithura", "the Raja's seat, after the succession quarrel")
        self.until(self.W("1762", 5) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1762")
        b = self.swap_borders(w, b, 1762, posts=True, islands=False, rt=1.0)
        self.show(self.place(w, "Paravur", side=LEFT, size=18), self.place(w, "Alangad", side=RIGHT, size=18))

        # ¶6: the Union of 1764
        self.until(self.W("Union", 6) - 0.3)
        self.set_date("1764")
        b = self.swap_borders(w, b, 1764, posts=True, islands=False, rt=1.2)
        c = self.cap("The Instrument of Union", "1764")
        self.until(self.W("palace", 6) - 0.5)
        s = self.still("x-thrissur-1757")
        self.cut_to(s, None, dur=0.8)
        c = self.recap(c, "The Raja keeps his palace and the great temples", "Thrissur and Thripunithura")
        self.until(self.W("courts", 6) - 0.3)
        c = self.recap(c, "Cochin's courts carry on", "with judges sent from Trivandrum")
        self.until(self.W("Mattancherry", 6) - 0.5)
        self.uncap(c, 0.3)
        self.back_to(w, s, dur=0.7)
        self.pin_in(w, "Mattancherry", side=LEFT, size=20)
        c = self.cap("Jewish, Konkani and Christian merchants", "keep their old privileges")
        self.until(self.W("revenue", 6) - 0.3)
        c = self.recap(c, "Cochin division revenue: 3.1 → 4.0 lakh rupees", "1764 → 1767 · econ-1758-1767-s1758")

        # ¶7: Raja Kesavadas
        self.until(self.W("Kesavan", 7) - 0.4)
        self.uncap(c, 0.3)
        s = self.still("03-alappuzha-port")
        self.cut_to(s, w, dur=0.8)
        self.set_date("1789")
        c = self.cap("Kesavan Pillai: Raja Kesavadas", "Sarvadhikaryakkar 1788 · Dewan 22 September 1789")
        self.until(self.W("Alappuzha", 7) - 0.3)
        c = self.recap(c, "Alappuzha built up as a port")
        self.until(self.W("salaried", 7) - 0.5)
        self.uncap(c, 0.3)
        w = self.world("south", 76.95, 8.88, 220)
        self.borders(w, 1795, posts=False, islands=False)
        self.place(w, "Alappuzha", side=RIGHT, size=20, label="Alappuzha · port")
        self.cut_to(w, s, dur=0.8)
        self.until(self.W("arsenal", 7) - 0.3)
        self.show(self.marker(w, "arsenal · European artisans", PL["Udayagiri"], side=RIGHT))
        self.until(self.W("capital", 7) - 0.4)
        self.set_date("1795")
        self.place(w, "Padmanabhapuram", side=LEFT, size=18)
        tvm = self.place(w, "Thiruvananthapuram", side=LEFT, size=20)
        arr = self.arrow(w, ["Padmanabhapuram", (77.18, 8.37), "Thiruvananthapuram"], "travancore", width=0.14)
        self.play(arr.grow(1.0), *[FadeIn(m) for m in self.ov if getattr(m, "kv_world", None) is w
                                    and m not in self.mobjects and m is not arr.mob], run_time=1.2, rate_func=SMOOTH)
        self.until(self.W("hundred", 7) - 0.6)
        s = self.still("x-revenue-office")
        self.cut_to(s, None, dur=0.8)
        c = self.cap("The writers' school: about 120 places", "Malayalam, Tamil, accounts and some English")

        # ¶8: the Dharma Raja dies; Kesavadas falls; his work survives
        self.until(self.W("February", 8) - 0.3)
        self.set_date("February 1798")
        c = self.recap(c, "Balarama Varma, aged sixteen", "in the hands of a palace faction")
        self.until(self.W("ousted", 8) - 0.3)
        c = self.recap(c, "Kesavadas ousted", "he died on 21 April 1799")
        self.until(self.W("Nampoothiri", 8) - 0.2)
        c = self.recap(c, "Jayanthan Sankaran Nampoothiri, Dewan", "forced levies on officials and ryots")
        self.until(self.W("march", 8) - 0.3)
        self.set_date("1799")
        c = self.recap(c, "A march on the capital", "led by Velu Thampi, karyakkar of Thalakulam")
        self.until(self.W("Kesavadas's", 8) - 0.6)
        self.uncap(c, 0.3)
        s2 = self.still("03-alappuzha-port", drift=0.008)
        self.cut_to(s2, s, dur=0.8)
        c = self.cap("Port, arsenal, school and salaried service", "all outlived him")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s2])

    def ministers_chart(self):
        items = [{"start": 1758, "label": "Ayyappan Marthanda Pillai", "sub": "Dalawa, 1758"},
                 {"start": 1763, "label": "Subbayyan", "sub": "Dalawa, 1763"},
                 {"start": 1768, "label": "Krishna Gopalayyan", "sub": "Dalawa, 1768"},
                 {"start": 1776, "label": "Vadiswaran Subramanya Iyer", "sub": "Dalawa, 1776"},
                 {"start": 1780, "label": "Mullan Chempakaraman Pillai", "sub": "Dalawa, 1780"},
                 {"start": 1789, "label": "Raja Kesavadas", "sub": "Dewan, 1789"},
                 {"start": 1798, "label": "Jayanthan Sankaran Nampoothiri", "sub": "Dewan, 1798"}]
        return charts.TimelineStrip(items, "timeline/1758–1799", "The King's Men",
                                    "Chief ministers under the Dharma Raja (1758–1798) and after", 1755, 1800,
                                    5).set_z_index(12)


# ================================================================================================ 2: pepper, prices, ports
class Seg2(Seg):
    def construct(self):
        card = self.card("02-pepper-warehouse", "Chapter 2", "Pepper, Prices and Ports", "1757 – 1850", self.para(9))
        self.set_date("1758")
        self.until(self.W("rice", 9) - 0.2)
        c = self.cap("Rice and pepper")
        self.until(self.W("three", 9) - 0.3)
        c = self.recap(c, "Pepper for the Dutch: 3,000 candies a year from Travancore",
                       "and 2,000 from the conquests · treaty of Mavelikkara")
        self.until(self.W("1761", 9) - 0.5)
        self.uncap(c, 0.3)
        s = self.still("x-fort-cochin-1795")
        self.cut_to(s, card, dur=0.8)
        self.set_date("1761")
        c = self.cap("Amsterdam price: 0.43 guilders a pond", "the lowest for a decade")
        self.until(self.W("precedence", 9) - 0.4)
        c = self.recap(c, "The Dutch accept Travancore's precedence in pepper", "and keep Fort Cochin")

        # ¶10: the revenue line, 1757-1850 (econ runs)
        self.until(self.para(10) - 0.3)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.revenue_chart()
        self.play(ch.intro(), run_time=0.6)
        self.play(*ch.draw(0, run_time=4.0), rate_func=rate_functions.linear)
        for word, key in (("flood", "flood"), ("1771", "peak"), ("drought", "drought")):
            self.until(self.W(word, 10) - 0.2)
            self.play(ch.note(key), run_time=0.5)
        self.until(self.W("tribute", 10) - 0.3)
        c = self.recap(None, "Tribute to Hyder Ali: 2 lakh a year, 1766–1769",
                       "refusing it after 1769: about 16 lakh better off over the decade", at=CHART_CAP)

        # ¶11: Malabar and the subsidy
        self.until(self.W("Malabar", 11) - 0.3)
        self.uncap(c, 0.3)
        self.play(ch.note("malabar"), run_time=0.5)
        self.until(self.W("thirteen", 11) - 0.2)
        c = self.recap(None, "1797: revenue 40.2 lakh, of it 13.0 from Malabar", "econ-1788-1797-s1788", at=CHART_CAP)
        self.until(self.W("Alappuzha", 11) - 0.5)
        self.uncap(c, 0.3)
        s = self.still("03-alappuzha-port")
        self.drop_chart(ch, 0.4)
        self.cut_to(s, None, dur=0.8)
        self.set_date("1797")
        c = self.cap("Alappuzha: two canals", "merchants from Surat and Kutch · pepper and timber")
        self.until(self.W("subsidy", 11) - 0.5)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.revenue_chart()
        self.play(ch.intro(), *ch.draw(0, run_time=0.8),
                  *[ch.note(k) for k in ("flood", "peak", "drought", "malabar")], run_time=0.8)
        self.play(*ch.draw(1, run_time=1.5))
        c = self.recap(None, "Subsidy to the Company: 10.7 lakh rupees a year", "fixed in 1805, paid every year to 1850",
                       at=CHART_CAP)

        # ¶12: prices, the reserve and the works
        self.until(self.W("1820s", 12) - 0.3)
        self.uncap(c, 0.3)
        self.play(ch.note("prices"), run_time=0.5)
        self.until(self.W("reserve", 12) - 0.3)
        c = self.recap(None, "From 1830: a reserve of about a year's revenue", "the rest spent on works", at=CHART_CAP)
        self.until(self.W("canals", 12) - 0.5)
        self.uncap(c, 0.3)
        s2 = self.still("x-canal-works")
        self.drop_chart(ch, 0.4)
        self.cut_to(s2, s, dur=0.8)
        self.set_date("1830 – 1847")
        c = self.cap("Canals, roads and tanks")
        self.until(self.W("seventy-eight", 12) - 0.2)
        c = self.recap(c, "78 lakh rupees, 1830–1837", "and 85 lakh more, 1838–1847")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s2])

    def revenue_chart(self):
        return charts.LineChart(
            [{"name": "revenue", "color": SAND, "points": REV},
             {"name": "subsidy to the Company", "color": EIC, "points": {y: 10.7 for y in range(1805, 1851)},
              "end_label": "10.7"}],
            REV_SRC, "Revenue, 1757–1850", "Rupees lakh a year", 1757, 1850, 100, 20,
            notes={"flood": (1762, None, "flood", "down"), "peak": (1771, None, "grain prices peak"),
                   "drought": (1786, None, "drought", "down"), "malabar": (1792, None, "Malabar joins"),
                   "prices": (1825, None, "higher prices")}).set_z_index(12)


# ================================================================================================ 3: people and land
class Seg3(Seg):
    def construct(self):
        card = self.card("06-karyakkar-court", "Chapter 3", "People and Land", "1758 – 1850", self.para(13))
        ch = self.pop_chart()
        self.play(ch.intro(), run_time=0.6)
        self.until(self.W("nearly", 13) - 0.2)
        for k in range(4):
            self.play(*ch.draw(k, run_time=0.9), run_time=0.5)
        self.play(ch.note("t58"), run_time=0.4)
        self.until(self.W("1848", 13) - 0.2)
        self.play(ch.note("t48"), run_time=0.5)

        # ¶14: flood, drought and cholera
        self.until(self.para(14) - 0.4)
        s = self.still("04-flood-1762")
        self.drop_chart(ch, 0.4)
        self.cut_to(s, card, dur=0.8)
        self.until(self.W("1762", 14) - 0.3)
        self.set_date("1762")
        c = self.cap("The flood of 1762: about 24,100 dead", "monsoon 71% above normal · clim-1758-1767-s1758")
        self.until(self.W("Droughts", 14) - 0.3)
        self.set_date("1786 – 1796")
        c = self.recap(c, "Droughts of 1786, 1789 and 1796: about 8,000 dead", "demog runs 1778–1797")
        self.until(self.W("cholera", 14) - 0.5)
        self.uncap(c, 0.3)
        s2 = self.still("x-cholera-port")
        self.cut_to(s2, s, dur=0.8)
        self.set_date("1818")
        c = self.cap("Cholera, 1818–1819: about 55,500 dead", "epi-1818-1827-s1818")

        # ¶15: refugees from Malabar, 1773-74 and 1788
        self.until(self.para(15) - 0.3)
        self.uncap(c, 0.3)
        w = self.world("full", 76.20, 10.75, 420)
        b = self.borders(w, 1766, posts=False, islands=False)
        self.region(w, "Malabar", (75.95, 11.35), 22, MYS)
        self.cut_to(w, s2, dur=0.8)
        self.until(self.W("1773", 15) - 0.3)
        self.set_date("1773")
        self.until(self.W("Kallara", 15) - 0.3)
        self.pin_in(w, "Kallara", side=RIGHT, size=18, label="Kallara, near Vaikom")
        self.until(self.W("nineteen", 15) - 0.4)
        a1 = self.arrow(w, [(75.80, 11.80), (75.95, 11.10), (76.20, 10.40), (76.45, 9.78)], "zamorin", width=0.2)
        self.play(a1.grow(1.0), run_time=1.4, rate_func=SMOOTH)
        c = self.cap("About 19,000 refugees, 1773–1774", "mig-1768-1777-s1774")
        self.until(self.W("Tipu's", 15) - 0.3)
        self.set_date("1788")
        b = self.swap_borders(w, b, 1785, posts=False, islands=False, rt=0.8)
        a2 = self.arrow(w, [(75.85, 11.30), (76.05, 10.75), (76.30, 10.20)], "neutral", width=0.26)
        self.play(a2.grow(1.0), run_time=1.2, rate_func=SMOOTH)
        c = self.recap(c, "About 48,000 more from 1788", "fleeing forced conversion · mig-1788-1797-s1788")
        self.until(self.W("housed", 15) - 0.5)
        self.uncap(c, 0.3)
        s3 = self.still("x-refugees")
        self.cut_to(s3, None, dur=0.8)
        c = self.cap("Exiled chiefs housed and pensioned")
        self.until(self.W("home", 15) - 0.3)
        c = self.recap(c, "Most go home after 1792")

        # ¶16: the Malabar settlement (the map comes back with the 1792 border)
        self.until(self.para(16) - 0.4)
        self.uncap(c, 0.3)
        old_w = w
        w = self.world("full", 75.95, 11.30, 360)
        self.borders(w, 1792, posts=False, islands=False)
        self.region(w, "Malabar", (75.95, 11.35), 24)
        self.cut_to(w, s3, dur=0.8)
        self.drop_layer(old_w)
        self.set_date("1792")
        self.until(self.W("karyakkar", 16) - 0.5)
        s4 = self.still("06-karyakkar-court")
        self.cut_to(s4, w, dur=0.8)
        c = self.cap("The old rajas as karyakkar", "collecting under a Travancore survey, keeping a fifth")
        self.until(self.W("Pazhassi", 16) - 0.3)
        c = self.recap(c, "Pazhassi Raja, karyakkar of the Kottayam lowlands")
        self.until(self.W("Cultivating", 16) - 0.3)
        c = self.recap(c, "Cultivating tenants confirmed in their holdings",
                       "returning landlords: title and a fixed rent")

        # ¶17: Thrissur, and the Canara captives
        self.until(self.W("Thrissur", 17) - 0.5)
        self.uncap(c, 0.3)
        s5 = self.still("05-vadakkunnathan")
        self.cut_to(s5, s4, dur=0.8)
        self.set_date("1790")
        c = self.cap("Sakthan Thampuran, the crown's karyakkar at Thrissur", "from 1790")
        self.until(self.W("Yogiatiripads", 17) - 0.3)
        c = self.recap(c, "The temple chiefs broken", "the temples taken under the state")
        self.until(self.W("Canara", 17) - 0.4)
        self.uncap(c, 0.3)
        w2 = self.world("southindia", 75.70, 12.25, 440)
        b2 = self.borders(w2, 1785, posts=False, islands=False)
        self.place(w2, "Mangalore", side=LEFT, size=18)
        self.place(w2, "Seringapatam", side=RIGHT, size=18)
        self.cut_to(w2, s5, dur=0.8)
        self.set_date("1784")
        self.until(self.W("deported", 17) - 0.3)
        a3 = self.arrow(w2, ["Mangalore", (75.60, 12.70), "Seringapatam"], "mysore", width=0.2)
        self.play(a3.grow(1.0), run_time=1.2, rate_func=SMOOTH)
        self.until(self.W("fifteen", 17) - 0.3)
        tel = self.place(w2, "Tellicherry", side=LEFT, size=18)
        a4 = self.arrow(w2, [(74.80, 12.70), (74.95, 12.20), (75.40, 11.78)], "neutral", width=0.14)
        self.play(a4.grow(1.0), FadeIn(tel), run_time=1.0, rate_func=SMOOTH)
        c = self.cap("About 1,500 escape by sea", "to Tellicherry and the kingdom's ports · the model's estimate")
        self.until(self.W("Seringapatam", 17, 2) - 0.3)
        self.uncap(c, 0.3)
        self.set_date("1799")
        self.fade(a3.mob, a4.mob, rt=0.3)
        b2 = self.swap_borders(w2, b2, 1799, posts=False, islands=False, rt=0.8)
        a5 = self.arrow(w2, ["Seringapatam", (75.70, 12.60), "Mangalore"], "travancore", width=0.2)
        self.play(a5.grow(1.0), run_time=1.2, rate_func=SMOOTH)
        c = self.cap("About 7,600 captives come home", "in the model · lands and churches restored")
        self.until(self.W("lands", 17) - 0.3)
        self.uncap(c, 0.3)
        s6 = self.still("07-captives-return")
        self.cut_to(s6, w2, dur=0.8)
        self.until(self.length - 1.0)
        self.end_fade([s6])

    def pop_chart(self):
        cols = [SAND, SKY, CLAY, SAGE]
        return charts.LineChart(
            [{"name": k, "color": c, "points": dict(zip(POP_YEARS, v)), "lab_fmt": "{:.2f} M"}
             for (k, v), c in zip(POP.items(), cols)],
            "sim runs demog-1757-s1757 … demog-1838-1847-s1838", "People, 1758–1848",
            "Millions, on 1 January, by division", 1758, 1848, 5, 1, stacked=True,
            notes={"t58": (1758, None, "2.58 M"), "t48": (1848, None, "4.39 M")}).set_z_index(12)


# ================================================================================================ 4: churches and faiths
class Seg4(Seg):
    def construct(self):
        card = self.card("08-syrian-church", "Chapter 4", "Churches and Faiths", "1760 – 1850", self.para(18))
        s = self.still("09-synagogue")
        self.cut_to(s, card, dur=0.8)
        self.until(self.W("Mattancherry", 18) - 0.3)
        self.set_date("c. 1760")
        c = self.cap("The Paradesi Synagogue's clock tower", "Hebrew, Roman and Malayalam numerals")
        self.until(self.W("Dharma", 18) - 0.5)
        self.uncap(c, 0.3)
        s2 = self.still("08-syrian-church")
        self.cut_to(s2, s, dur=0.8)
        c = self.cap("The Syrian Christians", "growers and traders of much of the pepper")
        self.until(self.W("1770", 18) - 0.3)
        self.set_date("1770")
        c = self.recap(c, "Mar Thoma the Sixth becomes Mar Dionysius the First", "head of the Malankara church")
        self.until(self.W("1772", 18) - 0.3)
        self.set_date("1772")
        c = self.recap(c, "Mar Kurilose, metropolitan", "the line of Thozhiyur")

        # ¶19: the journey to Rome and Lisbon (timeline strip), and Angamaly
        self.until(self.para(19) - 0.3)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.journey_chart()
        self.play(ch.intro(), run_time=0.6)
        for i, word in enumerate(("1778", "named", "Lisbon", "Goa", "February")):
            self.until(self.W(word, 19) - 0.2)
            self.play(*ch.item(i), run_time=0.6)
        self.until(self.W("Angamaly", 19) - 0.4)
        w = self.world("central", 76.33, 10.10, 150)
        self.borders(w, 1799, posts=False, islands=False)
        self.drop_chart(ch, 0.4)
        self.cut_to(w, s2, dur=0.8)
        self.set_date("February 1787")
        self.pin_in(w, "Angamaly", side=RIGHT, size=20)
        c = self.cap("84 churches pledge loyalty to Paremmakkal", "Angamaly, 1 February 1787")

        # ¶20: the missions
        self.until(self.W("Missionaries", 20) - 0.4)
        self.uncap(c, 0.3)
        w2 = self.world("coast", 76.20, 10.12, 760)
        self.borders(w2, 1817, posts=False, islands=False)
        self.cut_to(w2, w, dur=0.8)
        self.until(self.W("Mylaudy", 20) - 0.3)
        self.set_date("1806")
        self.pin_in(w2, "Mylaudy", side=RIGHT, size=18, label="Mylaudy · Ringeltaube, 1806")
        self.until(self.W("Kottayam", 20) - 0.4)
        self.set_date("1815")
        self.pin_in(w2, "Kottayam", side=RIGHT, size=18)
        self.until(self.W("seminary", 20) - 0.3)
        s3 = self.still("12-kottayam-seminary")
        self.cut_to(s3, None, dur=0.8)
        c = self.cap("The seminary at Kottayam", "classes from 1815 · English missionaries help the Syrian church")
        self.until(self.W("Synod", 20) - 0.3)
        self.set_date("1836")
        c = self.recap(c, "The Synod of Mavelikkara breaks with them", "16 January 1836")
        self.until(self.W("Basel", 20) - 0.4)
        self.uncap(c, 0.3)
        self.back_to(w2, s3, dur=0.7)
        self.set_date("1834")
        self.pin_in(w2, "Mangalore", side=RIGHT, size=18, label="Mangalore · Basel Mission, 1834")
        self.until(self.W("Tellicherry", 20) - 0.3)
        self.set_date("1839")
        self.pin_in(w2, "Illikkunnu", side=RIGHT, size=18, label="Tellicherry · Gundert, 1839")

        # ¶21: Vaikundar and Mampuram
        self.until(self.W("Nadars", 21) - 0.4)
        w3 = self.world("south", 77.30, 8.40, 150)
        self.borders(w3, 1817, posts=False, islands=False)
        self.cut_to(w3, w2, dur=0.8)
        self.set_date("1833")
        self.pin_in(w3, "Swamithope", side=RIGHT, size=20)
        c = self.cap("Ayya Vaikundar preaches against caste", "the crown leaves him alone")
        self.until(self.W("Malabar", 21) - 0.4)
        self.uncap(c, 0.3)
        s4 = self.still("13-malabar-mosque")
        self.cut_to(s4, w3, dur=0.8)
        self.set_date("1845")
        c = self.cap("Mampuram Sayyid Alavi Thangal", "died 1844 or 1845 · succeeded by his son, Sayyid Fazl")
        self.until(self.length - 1.0)
        self.uncap(c, 0.3)
        self.end_fade([s4])

    def journey_chart(self):
        items = [{"start": 1778, "label": "Sail for Rome", "sub": "Kariattil and Paremmakkal, 4 May 1778",
                  "up": True, "level": 1},
                 {"start": 1782, "label": "Archbishop of Cranganore", "sub": "Kariattil named, 1782", "up": False,
                  "level": 1},
                 {"start": 1783, "label": "Consecrated at Lisbon", "sub": "17 February 1783", "up": True, "level": 2},
                 {"start": 1786, "label": "Dies at Goa", "sub": "10 September 1786", "up": False, "level": 2},
                 {"start": 1787, "label": "Angamaly", "sub": "84 churches, 1 February 1787", "up": True, "level": 1,
                  "align": "right"}]
        return charts.TimelineStrip(items, "timeline/1778–1787", "A Bishop of Their Own Rite",
                                    "The Syrian Catholics' journey, 1778–1787", 1776, 1789, 2).set_z_index(12)


# ================================================================================================ 5: music, print, schools
class Seg5(Seg):
    def construct(self):
        card = self.card("10-kathakali", "Chapter 5", "Music, Print and Schools", "1758 – 1850", self.para(22))
        self.set_date("1758 – 1798")
        self.until(self.W("Kunchan", 22) - 0.3)
        c = self.cap("Kunchan Nambiar, the poet of thullal", "at the courts of Marthanda Varma and the Dharma Raja")
        self.until(self.W("Kathakali", 22) - 0.3)
        c = self.recap(c, "The Dharma Raja writes Kathakali plays", "and a Sanskrit treatise on dance")
        self.until(self.W("Swathi", 22) - 0.5)
        self.uncap(c, 0.3)
        s = self.still("11-court-music")
        self.cut_to(s, card, dur=0.8)
        self.set_date("1813")
        c = self.cap("Swathi Thirunal, born 16 April 1813", "to a lullaby by Irayimman Thampi")
        self.until(self.W("compose", 22) - 0.3)
        self.set_date("1830s")
        c = self.recap(c, "A composer in five languages", "Sanskrit, Malayalam, Telugu, Hindustani, Kannada")
        self.until(self.W("Thanjavur", 22) - 0.3)
        c = self.recap(c, "Musicians from Thanjavur at his court")

        # ¶23: Malayalam in print (timeline strip)
        self.until(self.para(23) - 0.3)
        self.uncap(c, 0.3)
        s2 = self.still("x-press")
        self.cut_to(s2, s, dur=0.8)
        self.drop_date(0.3)
        self.until(self.W("changed", 23) - 0.5)
        ch = self.print_chart()
        self.play(ch.intro(), *ch.item(0), run_time=0.8)
        for i, word in enumerate(("1821", "1829", "1834", "1846"), start=1):
            self.until(self.W(word, 23) - 0.2)
            self.play(*ch.item(i), run_time=0.7)

        # ¶24: schools and literacy
        self.until(self.para(24) - 0.4)
        s3 = self.still("x-village-school")
        self.drop_chart(ch, 0.4)
        self.cut_to(s3, s2, dur=0.8)
        self.set_date("1797")
        self.until(self.W("ten", 24) - 0.3)
        c = self.cap("About one man in ten can read", "a third of high-caste men; almost no Ezhavas or women")
        self.until(self.W("rescript", 24) - 0.3)
        self.set_date("1817")
        c = self.recap(c, "The rescript of 1817", "state village schools")
        self.until(self.W("1847", 24) - 0.4)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.schools_chart()
        self.play(ch.intro(), *ch.series(0), run_time=0.8)
        self.until(self.W("place", 24) - 0.2)
        self.play(*ch.series(2), run_time=0.8)
        self.until(self.W("among", 24) - 0.2)
        self.play(*ch.series(1), run_time=0.8)

        # ¶25: the caste disabilities
        self.until(self.para(25) - 0.4)
        s4 = self.still("x-paddy-slaves")
        self.drop_chart(ch, 0.4)
        self.cut_to(s4, s3, dur=0.8)
        self.set_date("1797")
        c = self.cap("Every legal disability in force", "slavery; bans on roads, temples and dress")
        self.until(self.W("1812", 25) - 0.3)
        self.set_date("1812")
        c = self.recap(c, "The slave trade banned")
        self.until(self.W("1829", 25) - 0.3)
        self.set_date("1829")
        c = self.recap(c, "The jacket allowed to every woman")
        self.until(self.W("1843", 25) - 0.3)
        self.set_date("1843")
        c = self.recap(c, "Free Birth Proclamation", "children of slaves born free")
        self.until(self.W("index", 25) - 0.5)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.caste_chart()
        self.play(ch.intro(), *ch.draw(0, run_time=1.6), run_time=1.6)
        self.play(ch.note("end"), run_time=0.5)
        self.until(self.length - 0.9)
        self.drop_chart(ch, 0.4)
        self.end_fade([s4])

    def print_chart(self):
        items = [{"start": 1772, "label": "Printed at Rome", "sub": "the few Malayalam books, 1772", "up": True,
                  "level": 1},
                 {"start": 1821, "label": "Type cut", "sub": "Bailey, Kottayam, 1821", "up": False, "level": 1},
                 {"start": 1829, "label": "New Testament", "sub": "Kottayam, 1829", "up": True, "level": 1,
                  "align": "right"},
                 {"start": 1834, "label": "Government Press", "sub": "and gazette, 1834", "up": False, "level": 2},
                 {"start": 1846, "end": 1847.6, "label": "Dictionary, press, newspapers",
                  "sub": "Kottayam, Mannanam, Tellicherry, 1846–47", "up": True, "level": 2, "align": "right"}]
        return charts.TimelineStrip(items, "timeline/1772–1847", "Malayalam in Print",
                                    "From manuscript to newspaper", 1765, 1850, 10).set_z_index(12)

    def schools_chart(self):
        series = [
            {"name": "men who can read, %", "color": SAND,
             "values": {1797: 10.8, 1817: 11.0, 1827: 12.1, 1837: 13.5, 1847: 15.5}},
            {"name": "Ezhava, Tiyya and Nadar men, %", "color": CLAY, "values": {1827: 1.6, 1837: 2.9, 1847: 4.9}},
            {"name": "school places per 100 children", "color": SKY,
             "values": {1817: 1.2, 1827: 3.9, 1837: 6.9, 1847: 9.8}}]
        return charts.GroupedBars([1797, 1817, 1827, 1837, 1847], series,
                                  "sim runs soc-1788-1797-s1788 · soc-1818-1827-s1818 · soc-1838-1847-s1838",
                                  "Schools and Literacy, 1797–1847", "Travancore", ymax=20, step=5).set_z_index(12)

    def caste_chart(self):
        return charts.LineChart(
            [{"name": "index of caste disabilities (1797 = 1)", "color": CLAY,
              "points": {1797: 1.0, 1827: 0.71, 1837: 0.67, 1847: 0.63}, "end_label": "0.63"}],
            "sim runs soc-1788-1797-s1788 · soc-1818-1827-s1818 · soc-1838-1847-s1838",
            "The Rules of Caste, 1797–1847", "The project's index of legal caste disabilities", 1797, 1847, 1.0,
            0.25, fmt="{:.2f}", notes={"end": (1847, None, "about two thirds")}).set_z_index(12)


# ================================================================================================ E: epilogue
class SegE(Seg):
    def construct(self):
        card = self.card("x-observatory", "Epilogue", "The Kingdom in 1850", "1850", self.para(26))
        w = self.world("full", 75.6, 10.65, 640)
        self.borders(w, 1817, posts=False, islands=True)
        for k in ("Travancore", "Cochin", "Malabar", "Canara"):
            self.region(w, k, DIV[k], 22)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1850")
        self.until(self.W("million", 26) - 0.3)
        c = self.cap("4.39 million people", "January 1848 · demog-1838-1847-s1838")
        self.until(self.W("revenue", 26) - 0.3)
        c = self.recap(c, "Revenue: 84.6 lakh rupees", "1850 · econ-1848-1857-s1848")
        self.until(self.W("capital", 26) - 0.4)
        self.uncap(c, 0.3)
        s = self.still("x-observatory", drift=0.008)
        self.cut_to(s, w, dur=0.8)
        c = self.cap("A college, a press and an observatory", "Thiruvananthapuram")
        self.until(self.W("slavery", 26) - 0.5)
        self.uncap(c, 0.3)
        s2 = self.still("x-freed-families")
        self.cut_to(s2, s, dur=0.8)
        c = self.cap("1850: slavery abolished", "the Emancipation Proclamation")
        self.until(self.W("Two", 26) - 0.3)
        c = self.recap(c, "Kerala Varma, born 1845 · Raja Ravi Varma, born 1848")
        self.until(self.para(26, end=True) + 0.6)
        self.uncap(c, 0.3)
        nxt = kg.chapter_card("Companion to", "The Wars for Kerala · Revolt and Reform", "1757 – 1850").set_z_index(15)
        self.play(s2.show(0.55), FadeIn(nxt, shift=0.2 * UP), run_time=1.2)
        self.until(self.length - 3.2)
        note = kg.caption("An alternate history", "built from the project's timeline and simulations").set_z_index(15)
        self.play(FadeOut(nxt), FadeIn(note), run_time=0.8)
        self.end_fade([s2])
