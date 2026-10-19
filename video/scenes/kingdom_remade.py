"""The Kingdom Remade, 1850-1900: one manim scene per chapter (Seg0 = cold open and title, SegP, Seg1-Seg6, SegE).

The reform era between the abolition of slavery and the twentieth century, with its four risings. Rendered by
video/pipeline/make_kingdom_remade.py (params in KV_PARAMS). Shot list: video/shotlists/kingdom-remade-1850-1900.yaml;
every number shown comes from the canon or the sim runs it names. First film on the full-coverage kg maps and pins
(scene-patterns.md, "Full-coverage maps and pins"): the Seg helpers come from scenes/building_the_kingdom.py with
the pins mixin in front. Faces are public-domain period pictures from the portrait registry.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manim import DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, Indicate, rate_functions  # noqa: E402

from pipeline import charts, kg, kgmap, pins  # noqa: E402
from building_the_kingdom import P, PL, SMOOTH, Seg as _Seg  # noqa: E402


class Seg(pins.SegPins, _Seg):
    """Film 3's helpers (layers, captions, units, arrows) with the kg-map pins."""

    def until(self, t: float) -> None:
        """As film 3's, but logs every cue the scene reaches late (the cause of a segment overrunning its slot)."""
        late = self.renderer.time - t
        if late > 0.05:
            import inspect
            print(f"LATE {late:.2f}s at line {inspect.stack()[1].lineno}", flush=True)
        super().until(t)

    def divisions(self, w, year=1877, which=("Travancore", "Cochin", "Malabar", "Canara"), show=False, **kw):
        out = [self.polity(w, k, DIVG[k](), **({"max_size": 34, "min_size": 16} | kw)) for k in which]
        if show:
            self.show(*out, rt=0.5)
        return out

    def label(self, w, text, a, b, size=20):
        """A label-only curved name between two lon/lat points (a region with no sourced border)."""
        return self.polity(w, text, waypoints=[a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.02), b], size=size)

    def towns(self, w, names, side=RIGHT, size=14, rt=0.5):
        ts = [self.town(w, n, PL.get(n), side=side, size=size) for n in names]
        self.show(*ts, rt=rt)
        return ts

    def rising(self, w, rebels, gov, aux, capsub, where, title, year, rloss, gloss, words):
        """A rising at region level: rebels in place, the regulars and the subsidiary force arrive along arrows,
        smoke and a banner, then the losses. words = (arrive, battle, losses) cue tuples (word, para)."""
        reb = self.unit(w, "rebels", "irregular", rebels[0], rebels[1], rebels[2])
        self.play(FadeIn(reb), run_time=0.5)
        self.until(self.W(*words[0]) - 0.3)
        us, arrows = [], []
        for (fac, men, name, wps) in (gov, aux):
            u = self.unit(w, fac, "infantry", men, name, wps[0])
            a = self.arrow(w, wps, fac, width=0.12)
            self.follow(u, a, offset=0.45 * RIGHT)
            us += [u, a.mob]
            arrows.append(a)
        self.play(*[FadeIn(u) for u in us[::2]], run_time=0.3)
        self.play(*[a.grow(1.0) for a in arrows], run_time=1.8, rate_func=SMOOTH)
        self.until(self.W(*words[1]) - 0.3)
        b = self.banner(w, title, year, (where[0], where[1] + 0.32), icon="battle", size=22, show=False)
        self.smoke(w, where, size=1.3, rt=1.6, extra=[pins.unfurl(b, 0.8)])
        self.until(self.W(*words[2]) - 0.3)
        lr = self.loss(reb, rloss)
        self.show(lr, rt=0.4)
        c = self.cap(f"Government losses: {gloss}", capsub)
        return reb, us, b, lr, c


TRAV, EIC = (kg.faction(k)["color"] for k in ("travancore", "eic"))
RED = "#C8202A"
SAND, SKY, CLAY, SAGE = "#C9B99A", "#9DB7C4", "#C79A7A", "#A8B88A"
DIVG = {"Travancore": lambda: kgmap.unit_geom("trav_core", "trav_high"),
        "Cochin": lambda: kgmap.unit_geom("cochin", "paravur", "alangad", "cranganore"),
        "Malabar": lambda: kgmap.unit_geom("malabar", "wayanad"),
        "Canara": lambda: kgmap.unit_geom("canara")}
CAP_UR = (2.6, 1.55)     # empty upper right of the line charts that rise to the right? (set per chart below)

# Revenue in Rs lakh a year (econ runs 1848-1898: total_rs / revenue_rs, fiscal.csv)
REV = dict(zip(range(1848, 1901), [89.2, 87.2, 84.6, 68.9, 79.8, 76.0, 83.7, 82.6, 107.2, 119.1, 115.0, 136.6, 138.4,
    133.6, 138.7, 138.0, 112.8, 129.4, 130.4, 147.3, 154.9, 160.6, 158.8, 140.4, 134.5, 127.1, 130.4, 130.3, 123.0,
    129.6, 131.6, 123.4, 147.0, 150.8, 151.0, 148.0, 142.3, 129.0, 148.3, 152.3, 153.6, 156.3, 171.0, 169.6, 194.1,
    199.8, 213.9, 215.1, 203.5, 219.2, 242.5, 231.7, 242.6]))
REV_SRC = "sim runs econ-1848-1857-s1848 … econ-1898-1907-s1898 (fiscal.csv)"
SOC_SRC = "sim runs soc-1838-1847-s1838 … soc-1888-1897-s1888"
LIT = [("men, Travancore", SAND, {1847: 15.5, 1857: 18.0, 1867: 21.4, 1877: 25.7, 1887: 30.5, 1897: 35.4}),
       ("Ezhava, Tiyya and Nadar men", CLAY, {1847: 4.9, 1857: 7.4, 1867: 10.9, 1877: 15.3, 1887: 19.8, 1897: 24.6}),
       ("women, Travancore", SKY, {1847: 1.4, 1857: 2.6, 1867: 4.6, 1877: 7.8, 1887: 11.9, 1897: 16.6}),
       ("men of the former slave castes", SAGE, {1847: 2.2, 1857: 3.3, 1867: 5.3, 1877: 8.2, 1887: 11.3,
                                                 1897: 14.3})]


# ================================================================================================ 0: cold open
class Seg0(Seg):
    def construct(self):
        s = self.still("01-cart-1893", drift=0.010)
        self.play(s.show(), *self._ai(True), run_time=1.0)
        self.set_date("c. 1893")
        self.until(self.W("Ayyankali", 1) - 0.3)
        c = self.cap("Ayyankali", "a young Pulaya of Venganoor")
        self.until(self.W("Venganoor", 1) - 0.6)
        self.uncap(c, 0.3)
        w = self.world("south", 77.05, 8.55, 160)
        self.kg_fills(w, 1877)
        self.cut_to(w, s, dur=0.8)
        v = self.town(w, "Venganoor", side=LEFT, size=16)
        t = self.town(w, "Thiruvananthapuram", PL["Thiruvananthapuram"], side=LEFT, size=16)
        self.show(v, t, rt=0.5)
        m = self.medallion(w, "ayyankali", (77.17, 8.36), "Ayyankali", r=0.55)
        self.until(self.W("slaves", 1) - 0.3)
        c1 = self.callout(w, "Slaves within living memory", "law", (77.27, 8.86), size=18)
        self.until(self.W("custom", 1) - 0.3)
        c2 = self.callout(w, "Not his road by custom", "crown", (77.27, 8.76), size=18)
        self.until(self.W("law", 1) - 0.3)
        c3 = self.callout(w, "His by law since 1865", "law", (77.27, 8.66), size=18)
        self.until(self.W("law", 2) - 0.5)
        s2 = self.still("01-cart-1893", drift=0.008)
        self.cut_to(s2, w, dur=0.9)
        self.until(P["chapters"]["title"]["start"] + self.off - self.t0)
        self.drop_date(0.3)
        title = kg.title_card("The Kingdom Remade", "1850 – 1900").shift(0.3 * UP).set_z_index(15)
        self.play(s2.show(0.6), FadeIn(title, shift=0.2 * UP), run_time=1.5)
        self.until(self.length - 1.2)
        self.play(FadeOut(title), run_time=0.7)
        self.end_fade([s2])


# ================================================================================================ P: prologue
class SegP(Seg):
    def construct(self):
        card = self.card("x-alappuzha-port", "Prologue", "A Kingdom Among Empires", "1850", self.para(3))
        w = self.world("southindia", 77.6, 11.1, 800)
        f = self.kg_fills(w, 1817)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1850")
        self.until(self.W("empires", 3) - 0.3)
        mad = self.polity(w, "Madras Presidency", waypoints=[(77.7, 12.55), (78.6, 12.4), (79.5, 12.1)], size=24)
        mys = self.polity(w, "Mysore", waypoints=[(75.9, 13.3), (76.5, 13.0), (77.1, 12.95)], size=24)
        seas = [self.sea(w, "Arabian Sea", (73.6, 10.4), size=24), self.sea(w, "Bay of Bengal", (81.6, 11.0), size=20)]
        self.show(mad, mys, *seas, rt=0.8)
        self.until(self.W("Railways", 3) - 0.3)
        c1 = self.callout(w, "Railways, steamships, the telegraph", "rail", (77.9, 9.6), size=20)
        self.until(self.W("British", 3) - 0.3)
        c2 = self.callout(w, "The British: most of India", "crown", (78.2, 13.6), size=20)
        self.until(self.W("Hundreds", 3) - 0.3)
        c3 = self.callout(w, "Hundreds of princes, by treaty", "treaty", (77.6, 11.5), size=20)
        self.until(self.W("Residents", 3) - 0.3)
        c4 = self.callout(w, "British Residents at their courts", "alliance", (77.6, 10.9), size=20)

        # ¶4: the kingdom
        self.until(self.W("different", 4) - 0.3)
        self.fade(c1, c2, c3, c4, mad, mys, *seas, rt=0.5)
        self.play(w.view(76.6, 10.45, 660), run_time=1.6, rate_func=SMOOTH)
        self.until(self.W("Comorin", 4) - 0.3)
        cc = self.town(w, "Cape Comorin", (77.54, 8.08), side=RIGHT, size=14)
        self.show(cc, rt=0.4)
        self.until(self.W("Mulki", 4) - 0.3)
        mk = self.town(w, "Mulki", side=RIGHT, size=14)
        self.show(mk, rt=0.4)
        divs = self.divisions(w, 1817)
        for k, d in zip(("Travancore", "Cochin", "Malabar", "Canara"), divs):
            self.until(self.W(k, 4) - 0.2)
            self.show(d, rt=0.4)
        self.until(self.W("million", 4) - 0.3)
        c = self.cap("About 4.5 million people", "4.39 M in January 1848 · 4.77 M in January 1858 · demog runs")
        self.until(self.W("subsidy", 4) - 0.3)
        k1 = self.callout(w, "Subsidy: Rs 10.7 lakh a year", "revenue", (77.4, 10.0), size=20)
        self.until(self.W("affairs", 4) - 0.3)
        k2 = self.callout(w, "Its own affairs", "crown", (77.4, 9.45), size=20)

        # ¶5: the roadmap
        self.until(self.W("films", 5) - 0.3)
        self.uncap(c, 0.3)
        self.fade(k1, k2, rt=0.4)
        self.set_date("1757 – 1850")
        self.until(self.W("fifty", 5) - 0.3)
        self.set_date("1850 – 1900")
        self.until(self.W("wars", 5) - 0.3)
        c = self.cap("No foreign wars")
        self.until(self.W("laws", 5) - 0.3)
        c = self.recap(c, "Battles over laws", "slaves and land · roads and temples · schools and offices")
        self.until(self.W("four", 5) - 0.3)
        self.uncap(c, 0.3)
        bs = []
        for (yr, ll) in (("1853", (75.55, 12.35)), ("1870", (76.75, 11.35)), ("1882", (77.6, 9.75)),
                         ("1893", (77.3, 8.75))):
            bs.append(self.banner(w, "Rising", yr, ll, icon="battle", size=17, rt=0.5))

        # ¶6: the king and 1850
        self.until(self.W("Uthram", 6) - 0.4)
        self.fade(*bs, rt=0.4)
        m = self.medallion(w, "uthram-thirunal", (78.2, 9.0), "Uthram Thirunal", r=0.55)
        self.until(self.W("eighty-five", 6) - 0.3)
        k3 = self.callout(w, "Revenue 84.6 lakh · reserve 87.9", "revenue", (77.3, 10.4), size=18)
        self.until(self.W("slavery", 6) - 0.5)
        s = self.still("x-paddy-slaves")
        self.cut_to(s, w, dur=0.8)
        c = self.cap("1850: slavery abolished", "in every division at once")
        self.until(self.length - 0.9)
        self.uncap(c, 0.3)
        self.end_fade([s])


# ================================================================================================ 1: the price of freedom
class Seg1(Seg):
    def construct(self):
        card = self.card("02-proclamation-1850", "Chapter 1", "The Price of Freedom", "1850 – 1857", self.para(7))
        self.set_date("1850")
        c = self.cap("The Emancipation Proclamation", "1850")
        self.until(self.W("six", 7) - 0.3)
        c = self.recap(c, "About 600,000 freed", "most bound to the paddy fields of the great landlords")
        self.until(self.W("bonds", 7) - 0.3)
        c = self.recap(c, "Owners paid in ten-year bonds", "Rs 5 for every slave still bound · about Rs 30 lakh")
        self.until(self.W("house-plots", 7) - 0.6)
        s2 = self.still("x-freed-families")
        self.cut_to(s2, card, dur=0.8)
        c = self.recap(c, "House-plots on the state's waste land", "near the fields they had worked")
        self.until(self.W("penal", 7) - 0.3)
        c = self.recap(c, "One penal law", "for slave and free alike")

        # ¶8: the Ernad court
        self.until(self.W("court", 8) - 0.5)
        self.uncap(c, 0.3)
        w = self.world("north", 76.15, 11.15, 220)
        self.kg_fills(w, 1817)
        er = self.label(w, "Ernad", (75.95, 11.25), (76.35, 11.22), size=22)
        va = self.label(w, "Valluvanad", (76.05, 10.95), (76.55, 10.92), size=22)
        towns = [self.town(w, n, side=LEFT) for n in ("Calicut", "Tirurangadi", "Ponnani")]
        self.cut_to(w, s2, dur=0.8)
        self.show(*towns, rt=0.4)
        b = self.banner(w, "The Ernad Court", "1850", (76.45, 11.45), icon="law", size=22)
        self.until(self.W("rents", 8) - 0.3)
        k1 = self.callout(w, "Customary rents fixed", "law", (76.65, 11.05), size=18)
        self.until(self.W("evicted", 8) - 0.3)
        k2 = self.callout(w, "No eviction without a decree", "law", (76.65, 10.85), size=18)
        self.until(self.W("jenmis", 8) - 0.3)
        k3 = self.callout(w, "The jenmis: a second blow", "revenue", (76.65, 10.65), size=18)

        # ¶9: the landholders' rising of 1853
        self.until(self.W("1853", 9) - 0.4)
        self.fade(b, k1, k2, k3, er, va, rt=0.4)
        self.set_date("1853")
        self.play(w.view(76.05, 11.3, 280), run_time=1.0, rate_func=SMOOTH)
        reb, us, bn, lr, c = self.rising(
            w, ("2,396", "Jenmis' retainers", (76.05, 11.55)),
            ("travancore", "1,654", "Kerala regulars", [(76.4, 10.6), (76.32, 10.9), (76.25, 11.15)]),
            ("eic", "1,070", "Subsidiary force", [PL["Cannanore"], (75.55, 11.78), (75.72, 11.68)]),
            "rebels 581 · pol-1848-1857-abolish-1850-accommodate-s1850", (76.02, 11.5), "Landholders' Rising",
            "1853", "−581", 105, (("Against", 9), ("close", 9), ("lost", 9)))
        self.until(self.W("withdrawn", 9) - 0.6)
        self.uncap(c, 0.3)
        self.fade(reb, lr, *us, bn, rt=0.5)
        k = self.callout(w, "Proclamation and court stand", "law", (76.4, 11.2), size=20)

        # ¶10: the Mappila south
        self.until(self.W("schools", 10) - 0.5)
        self.fade(k, rt=0.3)
        s = self.still("04-mappila-school")
        self.cut_to(s, None, dur=0.8)
        self.set_date("1852")
        c = self.cap("Mappila schools, 1852", "Malayalam in the Arabic script, beside the Quran")
        self.until(self.W("Fazl", 10) - 0.5)
        self.uncap(c, 0.3)
        self.back_to(w, s)
        mp = self.town(w, "Mampuram", side=LEFT, size=15)
        self.show(mp, rt=0.4)
        k1 = self.callout(w, "Sayyid Fazl: adviser on qazis", "treaty", (76.05, 11.1), size=18)
        self.until(self.W("protested", 10) - 0.3)
        k2 = self.callout(w, "Madras and the Resident protest", "alliance", (76.2, 11.7), size=17)
        self.until(self.W("rarer", 10) - 0.3)
        c = self.cap("Mappila outbreaks: four in 1848–1857", "three of them in 1848 · unrest-1848-1857-accommodate-s1849")

        # ¶11: revenue
        self.until(self.para(11) - 0.5)
        self.uncap(c, 0.3)
        self.fade(k1, k2, mp, rt=0.3)
        self.drop_date(0.3)
        ch = self.revenue_chart()
        self.play(ch.intro(), run_time=0.6)
        self.play(*ch.draw(0, run_time=1.8), rate_func=rate_functions.linear)
        self.until(self.W("1851", 11) - 0.2)
        self.play(ch.note("drought"), run_time=0.5)
        self.until(self.W("1856", 11) - 0.2)
        self.play(ch.note("prices"), run_time=0.5)
        self.until(self.W("rice", 11) - 0.4)
        c = self.recap(None, "The kingdom rose and fell", "with the price of rice", at=(-2.9, 1.2))

        # ¶12: the university
        self.until(self.W("University", 12) - 0.6)
        self.uncap(c, 0.3)
        s = self.still("05-college-1857")
        self.drop_chart(ch, 0.4)
        self.cut_to(s, None, dur=0.8)
        self.set_date("1857")
        c = self.cap("The University of Kerala", "chartered 1857 · an examining body on the London model")
        self.until(self.W("colleges", 12) - 0.5)
        self.uncap(c, 0.3)
        w2 = self.world("coast", 76.0, 10.5, 720)
        self.kg_fills(w2, 1817)
        self.cut_to(w2, s, dur=0.8)
        for n in ("Thiruvananthapuram", "Kottayam", "Calicut", "Mangalore"):
            self.until(self.W(n, 12) - 0.2)
            t = self.town(w2, n, PL[n], side=RIGHT, size=15)
            self.play(FadeIn(t), run_time=0.4)
        self.until(self.W("Fifty-nine", 12) - 0.4)
        k = self.callout(w2, "First matriculation: 59 pass", "school", (77.4, 11.6), size=20)

        # ¶13: three boys
        self.until(self.W("Ravi", 13) - 0.3)
        c = self.cap("Raja Ravi Varma", "born 1848")
        self.until(self.W("Chattampi", 13) - 0.3)
        c = self.recap(c, "Chattampi Swamikal", "born 1853 · Kannammoola")
        self.until(self.W("Nanu", 13) - 0.4)
        c = self.recap(c, "Nanu, later Sree Narayana Guru", "born 1856 · Chempazhanthy")
        m = self.medallion(w2, "narayana-guru", (77.9, 8.9), "Narayana Guru", r=0.55)
        self.until(self.length - 0.9)
        self.uncap(c, 0.3)
        self.end_fade([w2])

    def revenue_chart(self):
        return charts.LineChart(
            [{"name": "revenue", "color": SAND, "points": REV, "end_label": "242.6"}],
            REV_SRC, "Revenue, 1848–1900", "Rupees lakh a year", 1848, 1900, 250, 50,
            notes={"drought": (1851, None, "1851: drought and low prices", "down"),
                   "prices": (1856, None, "1856: prices nearly double")}).set_z_index(12)


# ================================================================================================ 2: the mutiny year
class Seg2(Seg):
    def construct(self):
        card = self.card("06-garrison-1857", "Chapter 2", "The Year of the Mutiny", "1857 – 1858", self.para(14))
        w = self.world("southindia", 77.6, 11.1, 800)
        self.kg_fills(w, 1817)
        mad = self.polity(w, "Madras Presidency", waypoints=[(77.7, 12.55), (78.6, 12.4), (79.5, 12.1)], size=24)
        mys = self.polity(w, "Mysore", waypoints=[(75.9, 13.3), (76.5, 13.0), (77.1, 12.95)], size=24)
        self.cut_to(w, card, dur=0.9)
        self.set_date("May 1857")
        mt = self.town(w, "Madras", side=RIGHT, size=15)
        self.show(mt, rt=0.3)
        b = self.banner(w, "The Great Rising", "from May 1857", (77.6, 14.3), icon="war", size=22, at="below")
        self.until(self.W("treaty", 14) - 0.3)
        k1 = self.callout(w, "The treaty of 1805", "treaty", (77.4, 9.0), size=20)
        self.until(self.W("garrison", 14) - 0.4)
        u = self.unit(w, "travancore", "infantry", "about 2,000", "Kerala contingent", (76.9, 9.4))
        a = self.arrow(w, [(76.9, 9.4), (77.9, 10.6), (79.0, 11.9), (80.0, 12.85)], "travancore", width=0.16)
        self.follow(u, a, offset=0.5 * LEFT + 0.35 * UP)
        self.play(FadeIn(u), run_time=0.3)
        self.play(a.grow(1.0), run_time=2.6, rate_func=SMOOTH)
        self.until(self.W("north", 14) - 0.3)
        a2 = self.arrow(w, [(80.25, 13.2), (80.35, 13.9), (80.5, 14.75)], "eic", width=0.14)
        self.play(a2.grow(1.0), run_time=1.2)
        self.until(self.W("battle", 14) - 0.3)
        k2 = self.callout(w, "No battle · about Rs 5 lakh", "revenue", (78.0, 9.6), size=20)

        # ¶15: the Crown
        self.until(self.W("crushed", 15) - 0.3)
        self.fade(b, k1, k2, a2.mob, rt=0.4)
        self.set_date("1858")
        self.until(self.W("November", 15) - 0.3)
        q = self.banner(w, "The Queen's Proclamation", "1 November 1858", (74.3, 12.4), icon="crown", size=22)
        self.until(self.W("treaties", 15) - 0.3)
        k3 = self.callout(w, "The princes' treaties honoured", "treaty", (78.6, 11.2), size=18)
        self.until(self.W("lapse", 15) - 0.3)
        k4 = self.callout(w, "No more annexation by lapse", "law", (78.6, 10.6), size=18)
        self.until(self.W("1805", 15) - 0.3)
        k5 = self.callout(w, "The 1805 treaty passes to the Crown", "treaty", (78.6, 10.0), size=18)
        self.until(self.W("contingent", 15) - 0.3)
        self.fade(u, a.mob, rt=0.3)
        u2 = self.unit(w, "travancore", "infantry", None, "Home, with thanks", (80.0, 12.85))
        a3 = self.arrow(w, [(79.9, 12.7), (78.9, 11.7), (77.8, 10.4), (76.95, 9.5)], "travancore", width=0.12)
        self.follow(u2, a3, offset=0.5 * LEFT + 0.35 * UP)
        self.play(FadeIn(u2), run_time=0.3)
        self.play(a3.grow(1.0), run_time=2.0, rate_func=SMOOTH)
        self.until(self.W("sanad", 15) - 0.3)
        k6 = self.callout(w, "Adoption sanad, 1860–62", "treaty", (78.6, 9.4), size=18)

        # ¶16: the settlement of the age
        self.until(self.W("princes", 16) - 0.5)
        s = self.still("x-palace-temple")
        self.cut_to(s, w, dur=0.8)
        c = self.cap("The real settlement of the age")
        self.until(self.W("fear", 16) - 0.3)
        c = self.recap(c, "No annexation for misrule", "or for want of an heir")
        self.until(self.W("reform", 16) - 0.3)
        c = self.recap(c, "A treaty state free to reform", "paid on time · kept the peace")
        self.until(self.length - 0.9)
        self.uncap(c, 0.3)
        self.end_fade([s])


# ================================================================================================ 3: the Dewan
class Seg3(Seg):
    def construct(self):
        card = self.card("08-railway-1868", "Chapter 3", "The Dewan", "1858 – 1869", self.para(17))
        w = self.world("full", 76.4, 10.1, 520)
        self.kg_fills(w, 1817)
        divs = self.divisions(w, 1817)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1857")
        m1 = self.medallion(w, "madhava-rao", (74.9, 9.5), "Madhava Rao", r=0.6)
        self.until(self.W("Ayilyam", 17) - 0.4)
        self.set_date("1860")
        m2 = self.medallion(w, "ayilyam-thirunal", (74.9, 11.0), "Ayilyam Thirunal", age="1875", r=0.6)
        ks = []
        for word, text, icon, lat in (("monopolies", "Monopolies and petty taxes end", "revenue", 11.3),
                                      ("salaries", "Salaries raised by half", "revenue", 10.7),
                                      ("Public", "Public Works Department", "fort", 10.1),
                                      ("court", "A new high court", "law", 9.5),
                                      ("1861", "Pepper: an export duty", "revenue", 8.9)):
            self.until(self.W(word, 17) - 0.3)
            ks.append(self.callout(w, text, icon, (77.0, lat), size=17))

        # ¶18: Kayamkulam and the Dress Proclamation
        self.until(self.W("Caste", 18) - 0.3)
        self.fade(*ks, m1, m2, rt=0.4)
        w2 = self.world("central", 76.6, 9.45, 220)
        self.kg_fills(w2, 1817)
        self.cut_to(w2, w, dur=0.8)
        self.until(self.W("Kayamkulam", 18) - 0.3)
        self.set_date("1858")
        kt = self.town(w2, "Kayamkulam", side=LEFT, size=15)
        self.show(kt, rt=0.3)
        b1 = self.banner(w2, "Achippudava protest", "1858", (76.55, 9.3), icon="law", size=20)
        self.until(self.W("Dress", 18) - 0.3)
        self.set_date("1859")
        b2 = self.banner(w2, "Dress Proclamation", "1859", (76.95, 9.85), icon="law", size=22)
        self.until(self.W("furious", 18) - 0.3)
        k = self.callout(w2, "Risk of a rising: 19%", "battle", (77.05, 9.35), size=18)
        self.until(self.W("None", 18) - 0.2)
        k2 = self.callout(w2, "None came", "crown", (77.05, 9.15), size=18)

        # ¶19: coir
        self.until(self.para(19) - 0.4)
        s = self.still("07-coir-1860")
        self.cut_to(s, w2, dur=0.8)
        c = self.cap("Darragh, Smail and Company", "the first coir-mat factory · Alappuzha, 1859")
        self.until(self.W("twenty-five", 19) - 0.3)
        c = self.recap(c, "More than 25 European coir firms", "within a decade")
        self.until(self.W("Ezhavas", 19) - 0.3)
        c = self.recap(c, "Coir money for the Ezhavas", "and money bought schooling")

        # ¶20: the railways
        self.until(self.W("railway", 20) - 0.5)
        self.uncap(c, 0.3)
        w3 = self.world("full", 76.25, 10.75, 380)
        self.kg_fills(w3, 1817)
        self.cut_to(w3, s, dur=0.8)
        self.until(self.W("1861", 20) - 0.3)
        self.set_date("1861")
        ts = self.towns(w3, ["Beypore", "Tirur", "Pattambi", "Palakkad"], side=RIGHT, size=13)
        mr = self.arrow(w3, [PL["Palakkad"], (76.42, 10.8), PL["Pattambi"], (76.05, 10.86), PL["Tirur"],
                             (75.86, 11.06), PL["Beypore"]], "eic", width=0.15)
        self.play(mr.grow(1.0), run_time=1.4, rate_func=SMOOTH)
        k1 = self.callout(w3, "The Madras Railway", "rail", (75.0, 11.6), size=18)
        self.until(self.W("own", 20) - 0.3)
        self.set_date("1863")
        ts2 = self.towns(w3, ["Thrissur", "Ernakulam"], side=RIGHT, size=13)
        kr = self.arrow(w3, [PL["Pattambi"], (76.22, 10.62), PL["Thrissur"], (76.25, 10.25), PL["Ernakulam"]],
                        "travancore", width=0.15)
        self.play(kr.grow(1.0), run_time=1.6, rate_func=SMOOTH)
        k2 = self.callout(w3, "Kerala State Railway: 65 miles", "rail", (76.75, 10.35), size=18)
        self.until(self.W("crore", 20) - 0.3)
        k3 = self.callout(w3, "About Rs 1 crore · five years of deficit", "revenue", (76.75, 10.05), size=18)
        self.until(self.W("1868", 20) - 0.3)
        self.set_date("1868")
        b3 = self.banner(w3, "Opened", "1868", (76.27, 10.15), icon="rail", size=20, at="below")

        # ¶21: roads, Pattom, tenancy
        self.until(self.W("1865", 21) - 0.4)
        self.fade(k1, k2, k3, b3, rt=0.4)
        self.set_date("1865")
        self.play(w3.view(76.4, 10.2, 520), run_time=1.0, rate_func=SMOOTH)
        b4 = self.banner(w3, "Public roads open to all", "1865", (77.0, 9.05), icon="law", size=20)
        self.until(self.W("Pattom", 21) - 0.3)
        k4 = self.callout(w3, "Pattom: tenants become owners", "law", (77.1, 9.75), size=17)
        self.until(self.W("1867", 21) - 0.3)
        self.set_date("1867")
        b5 = self.banner(w3, "Tenancy laws", "1867 · every division", (76.35, 11.55), icon="law", size=20)
        self.until(self.W("arbitrary", 21) - 0.3)
        k5 = self.callout(w3, "No arbitrary eviction", "law", (77.1, 10.35), size=17)
        self.until(self.W("improvements", 21) - 0.3)
        k6 = self.callout(w3, "Compensation for improvements", "revenue", (77.1, 10.95), size=17)

        # ¶22: the risk and the schools
        self.until(self.W("four", 22) - 0.4)
        self.fade(b4, k4, k5, k6, rt=0.4)
        k7 = self.callout(w3, "Jenmi rising risk, 1867: 27%", "battle", (76.4, 11.85), size=18)
        self.until(self.W("none", 22) - 0.2)
        self.fade(k7, rt=0.3)
        self.until(self.W("schools", 22) - 0.4)
        self.drop_date(0.3)
        ch = self.literacy_chart()
        self.play(ch.intro(), run_time=0.6)
        self.play(*ch.draw(0, run_time=1.0))
        for i, word in ((1, "English"), (2, "grants"), (3, "vaccination")):
            self.until(self.W(word, 22) - 0.2)
            self.play(*ch.draw(i, run_time=0.9))
        self.until(self.W("Kerala", 22) - 0.3)
        c = self.recap(None, "Textbooks under Kerala Varma, 1867", "the making of modern Malayalam prose",
                       at=(-2.6, 1.3))
        self.until(self.length - 1.4)
        self.uncap(c, 0.3)
        self.drop_chart(ch, 0.4)
        self.end_fade([w3])

    def literacy_chart(self):
        return charts.LineChart(
            [{"name": n, "color": col, "points": pts, "end_label": f"{pts[1897]:.1f}%"} for n, col, pts in LIT],
            SOC_SRC, "Who Could Read, 1847–1897", "Percent literate, Travancore division", 1847, 1897, 40, 10,
            fmt="{:g}%").set_z_index(12)


# ================================================================================================ 4: labour, office, famine
class Seg4(Seg):
    def construct(self):
        card = self.card("10-famine-relief-1877", "Chapter 4", "Labour, Office and Famine", "1870 – 1879",
                         self.para(23))
        w = self.world("full", 76.4, 10.3, 480)
        self.kg_fills(w, 1817)
        divs = self.divisions(w, 1817)
        self.cut_to(w, card, dur=0.9)
        self.until(self.W("1870", 23) - 0.3)
        self.set_date("1870")
        b = self.banner(w, "Oozhiyam Abolition", "1870", (76.95, 9.2), icon="law", size=22)
        self.until(self.W("paid", 23) - 0.3)
        k = self.callout(w, "Unpaid labour ends", "revenue", (77.2, 9.9), size=18)
        self.until(self.W("rose", 23) - 0.4)
        self.fade(b, k, *divs, rt=0.4)
        self.play(w.view(76.05, 11.3, 280), run_time=1.0, rate_func=SMOOTH)

        # ¶24: the jenmi rising of 1870
        reb, us, bn, lr, c = self.rising(
            w, ("2,101", "Jenmis' retainers", (76.05, 11.55)),
            ("travancore", "1,221", "Kerala regulars", [(76.4, 10.6), (76.32, 10.9), (76.25, 11.15)]),
            ("eic", "1,055", "Subsidiary force", [PL["Cannanore"], (75.55, 11.78), (75.72, 11.68)]),
            "rebels 928 · pol-1868-1877-open-exam-abolish-1870-council-1875-s1870", (76.02, 11.5), "Jenmi Rising",
            "1870", "−928", 41, (("met", 24), ("broken", 24), ("lost", 24)))
        self.until(self.W("stood", 24) - 0.4)
        self.uncap(c, 0.3)
        self.fade(reb, lr, *us, bn, rt=0.4)
        k = self.callout(w, "Both laws stand", "law", (76.4, 11.2), size=20)

        # ¶25: the public service
        self.until(self.W("1871", 25) - 0.5)
        s = self.still("09-huzur-office-1871")
        self.cut_to(s, w, dur=0.8)
        self.set_date("1871")
        c = self.cap("The Public Service Proclamation", "an annual examination, open to every caste and religion")
        self.until(self.W("Ezhava", 25) - 0.3)
        c = self.recap(c, "Ezhava and Nadar clerks", "in the Huzur offices for the first time")
        self.until(self.W("enraged", 25) - 0.3)
        c = self.recap(c, "Risk of trouble: 22% and 22%", "officials · the orthodox")
        self.until(self.W("passed", 25) - 0.2)
        c = self.recap(c, "It passed")

        # ¶26: Madhava Rao goes; the council; the census
        self.until(self.para(26) - 0.4)
        self.uncap(c, 0.3)
        w2 = self.world("south", 76.95, 8.75, 200)
        self.kg_fills(w2, 1817)
        self.cut_to(w2, s, dur=0.8)
        self.set_date("1872")
        tv = self.town(w2, "Thiruvananthapuram", PL["Thiruvananthapuram"], side=LEFT, size=15)
        self.show(tv, rt=0.3)
        m = self.medallion(w2, "madhava-rao", (77.35, 9.0), "Madhava Rao", r=0.6)
        k1 = self.callout(w2, "Leaves office, 1872", "crown", (77.6, 8.65), size=18)
        self.until(self.W("1875", 26) - 0.3)
        self.fade(m, k1, rt=0.3)
        self.set_date("1875")
        b = self.banner(w2, "Legislative Council", "1875", (76.95, 8.65), icon="law", size=22)
        self.until(self.W("officials", 26) - 0.3)
        c = self.cap("The Dewan, six officials, four nominated", "a Nair, a Syrian Christian, an Ezhava, a Mappila")
        self.until(self.W("census", 26) - 0.3)
        c = self.recap(c, "The first census, 1875", "Travancore: 2.31 million counted · model 2.305 M")
        self.until(self.W("scholar", 26) - 0.3)
        c = self.recap(c, "Kerala Varma arrested", "confined 1875–1880")

        # ¶27: the Great Famine
        self.until(self.W("Famine", 27) - 0.4)
        self.uncap(c, 0.3)
        w3 = self.world("southindia", 77.6, 11.1, 800)
        f3 = self.kg_fills(w3, 1817)
        self.cut_to(w3, w2, dur=0.8)
        self.set_date("1876")
        fb = self.banner(w3, "The Great Famine", "1876 – 1878", (79.3, 11.7), icon="war", size=22)
        self.until(self.W("banned", 27) - 0.3)
        k1 = self.callout(w3, "Rice exports banned", "revenue", (77.5, 9.4), size=18)
        self.until(self.W("relief", 27) - 0.3)
        h = self.hatch(w3, kgmap.unit_geom("malabar", "wayanad", "canara"), "travancore", rt=1.2)
        k2 = self.callout(w3, "Relief works: Canara and Malabar", "fort", (77.5, 10.0), size=18)
        self.until(self.W("tapioca", 27) - 0.3)
        k3 = self.callout(w3, "Tapioca planted as famine food", "revenue", (77.5, 10.6), size=18)
        self.until(self.W("halved", 27) - 0.3)
        c = self.cap("Deaths in the north reckoned halved", "by relief")
        self.until(self.W("stayed", 27) - 0.3)
        c = self.recap(c, "Tapioca stayed", "the food of the poor")

        # ¶28: South-East Wynad and the High Range
        self.until(self.W("1877", 28) - 0.4)
        self.uncap(c, 0.3)
        w4 = self.world("north", 76.25, 11.35, 260)
        f4 = self.kg_fills(w4, 1817)
        self.cut_to(w4, w3, dur=0.8)
        self.set_date("1877")
        g = self.town(w4, "Gudalur", side=RIGHT, size=15)
        self.show(g, rt=0.3)
        self.until(self.W("ceded", 28) - 0.6)
        h = self.hatch(w4, kgmap.unit_geom("se_wynad"), "eic", rt=1.0)
        f4 = self.swap_fills(w4, f4, 1877, rt=0.8)
        self.fade(h, rt=0.3)
        k = self.callout(w4, "About 17,000 people to the Crown", "treaty", (76.75, 11.15), size=18)
        self.until(self.W("Poonjar", 28) - 0.5)
        w5 = self.world("central", 77.0, 9.85, 200)
        self.kg_fills(w5, 1877)
        self.cut_to(w5, w4, dur=0.8)
        pj = self.town(w5, "Poonjar", side=LEFT, size=15)
        hr = self.label(w5, "High Range", (76.95, 10.25), (77.3, 10.2), size=22)
        self.show(pj, hr, rt=0.4)
        self.until(self.W("thousand", 28, nth=2) - 0.3)
        k = self.callout(w5, "About 136,600 acres to J. D. Munro", "revenue", (77.3, 9.7), size=18)
        self.until(self.W("tea", 28) - 0.5)
        s = self.still("11-high-range-1879")
        self.cut_to(s, w5, dur=0.8)
        c = self.cap("Tea in the High Range", "from 1879")
        self.until(self.length - 0.9)
        self.uncap(c, 0.3)
        self.end_fade([s])


# ================================================================================================ 5: the temple roads
class Seg5(Seg):
    def construct(self):
        card = self.card("12-temple-road-1882", "Chapter 5", "The Temple Roads", "1880 – 1887", self.para(29))
        w = self.world("south", 76.85, 8.75, 200)
        self.kg_fills(w, 1877)
        self.cut_to(w, card, dur=0.9)
        self.set_date("1880")
        m1 = self.medallion(w, "ayilyam-thirunal", (77.4, 9.05), "Ayilyam Thirunal", age="1875", r=0.55)
        self.until(self.W("Visakham", 29) - 0.4)
        self.fade(m1, rt=0.3)
        m2 = self.medallion(w, "visakham-thirunal", (77.4, 9.05), "Visakham Thirunal", age="1868", r=0.55)
        self.until(self.W("taxes", 29) - 0.3)
        k1 = self.callout(w, "Last caste taxes abolished", "law", (77.35, 8.55), size=18)
        self.until(self.W("Varkala", 29) - 0.4)
        ts = self.towns(w, ["Thiruvananthapuram", "Varkala", "Kollam"], side=LEFT, size=14)
        a = self.arrow(w, [PL["Thiruvananthapuram"], (76.83, 8.6), PL["Varkala"], (76.66, 8.82), PL["Kollam"]],
                       "travancore", width=0.09)
        self.play(a.grow(1.0), run_time=1.8, rate_func=SMOOTH)
        self.until(self.W("Ravi", 29) - 0.3)
        c = self.cap("Raja Ravi Varma", "the Governor's gold medal, Madras, 1873")
        self.until(self.W("Baroda", 29) - 0.3)
        c = self.recap(c, "Out of favour at court", "a patron in Baroda")

        # ¶30: the Temple Roads Proclamation
        self.until(self.W("1882", 30) - 0.3)
        self.uncap(c, 0.3)
        self.fade(m2, k1, rt=0.3)
        self.set_date("1882")
        b = self.banner(w, "Temple Roads Proclamation", "1882", (77.0, 9.1), icon="law", size=22)
        self.until(self.W("entry", 30) - 0.3)
        k2 = self.callout(w, "Temple entry: untouched", "fort", (77.35, 8.55), size=18)
        self.until(self.W("ooralars", 30) - 0.5)
        s = self.still("13-trustees-rising-1882")
        self.cut_to(s, w, dur=0.8)
        c = self.cap("The ooralars rise", "about 4,800 men · central Travancore")

        # ¶31: the trustees' rising
        self.until(self.para(31) - 0.4)
        self.uncap(c, 0.3)
        w2 = self.world("central", 76.65, 9.45, 230)
        self.kg_fills(w2, 1877)
        self.cut_to(w2, s, dur=0.8)
        reb, us, bn, lr, c = self.rising(
            w2, ("4,775", "Trustees' men", (76.75, 9.5)),
            ("travancore", "2,192", "Kerala regulars", [(76.8, 8.85), (76.82, 9.05), (76.8, 9.22)]),
            ("eic", "1,097", "Subsidiary force", [(76.3, 9.15), (76.4, 9.3), (76.5, 9.42)]),
            "rebels 1,212 · pol-1878-1887-roads-1882-elected-1884-s1880", (76.75, 9.45), "Temple Trustees' Rising",
            "1882", "−1,212", 45, (("Against", 31), ("trustees", 31), ("lost", 31)))
        self.until(self.W("tried", 31) - 0.3)
        self.uncap(c, 0.3)
        self.fade(reb, lr, *us, bn, rt=0.4)
        k1 = self.callout(w2, "Leaders tried", "law", (76.95, 9.75), size=17)
        self.until(self.W("Devaswom", 31) - 0.4)
        k2 = self.callout(w2, "Rebel temples to the Devaswom", "fort", (76.95, 9.6), size=17)
        self.until(self.W("orthodox", 31) - 0.3)
        k3 = self.callout(w2, "The orthodox stay home", "crown", (76.95, 9.45), size=17)

        # ¶32: towns, rail, press
        self.until(self.para(32) - 0.4)
        w3 = self.world("coast", 75.95, 10.4, 720)
        self.kg_fills(w3, 1877)
        self.cut_to(w3, w2, dur=0.8)
        self.until(self.W("eleven", 32) - 0.3)
        self.set_date("1884")
        b = self.banner(w3, "Municipal Elections", "1884 · eleven towns", (77.9, 11.6), icon="law", size=20)
        tns = ["Thiruvananthapuram", "Kollam", "Alappuzha", "Kottayam", "Ernakulam", "Thrissur", "Palakkad",
               "Calicut", "Tellicherry", "Cannanore", "Mangalore"]
        ts = [self.town(w3, n, PL[n], side=RIGHT, size=12) for n in tns]
        self.play(*[FadeIn(t) for t in ts], lag_ratio=0.15, run_time=2.4)
        self.until(self.W("Kollam", 32) - 0.3)
        self.set_date("1885")
        a = self.arrow(w3, [PL["Ernakulam"], (76.33, 9.75), PL["Alappuzha"], (76.45, 9.2), PL["Kollam"]],
                       "travancore", width=0.09)
        self.play(a.grow(1.0), run_time=1.6, rate_func=SMOOTH)
        self.until(self.W("press", 32) - 0.3)
        self.fade(b, rt=0.3)
        for word, text, ll in (("Mithram", "Kerala Mithram, Cochin, 1881", (74.4, 9.9)),
                               ("Pathrika", "Kerala Pathrika, Calicut, 1884", (74.2, 11.25)),
                               ("Deepika", "Deepika, Mannanam, 1887", (74.6, 9.35))):
            self.until(self.W(word, 32) - 0.3)
            self.callout(w3, text, "school", ll, size=16)
        self.until(self.W("Congress", 32) - 0.4)
        k = self.callout(w3, "Kunhirama Menon to the first Congress, Bombay", "alliance", (74.0, 12.7), size=16)

        # ¶33: learning; ¶34: churches
        self.until(self.para(33) - 0.4)
        s = self.still("x-kottayam-seminary")
        self.cut_to(s, w3, dur=0.8)
        c = self.cap("Medical school 1883 · Sanskrit college 1885", "a women's college, 1886")
        self.until(self.W("Sakuntalam", 33) - 0.4)
        c = self.recap(c, "Kerala Varma's Malayalam Sakuntalam", "1882")
        self.until(self.W("Aniyoor", 33) - 0.3)
        c = self.recap(c, "Chattampi Swamikal meets Nanu Asan", "Aniyoor, about 1882")
        self.until(self.para(34) - 0.4)
        s2 = self.still("x-syrian-church")
        self.cut_to(s2, s, dur=0.8)
        c = self.recap(c, "Christians: about a fifth of Travancore", "19.5% in 1868 · demog-1858-1867-s1858")
        for word, t1, t2 in (("Catholics", "1861: the Rokos schism", "Chavara leads the resistance"),
                             ("Antioch", "1865: a rival Metropolitan", "consecrated at Antioch"),
                             ("Seminary", "1879: the Seminary case", "before the kingdom's court at Alappuzha"),
                             ("Pope", "1887: Syro-Malabar vicariates", "Thrissur and Kottayam")):
            self.until(self.W(word, 34) - 0.3)
            c = self.recap(c, t1, t2)

        # ¶35: Moolam Thirunal and the Periyar lease
        self.until(self.para(35) - 0.4)
        self.uncap(c, 0.3)
        w4 = self.world("central", 76.95, 9.65, 230)
        self.kg_fills(w4, 1877)
        self.cut_to(w4, s2, dur=0.8)
        self.set_date("1885")
        m = self.medallion(w4, "moolam-thirunal", (76.25, 10.1), "Moolam Thirunal", r=0.55)
        self.until(self.W("October", 35) - 0.3)
        self.set_date("October 1886")
        mp = self.town(w4, "Mullaperiyar", side=RIGHT, size=15)
        self.show(mp, rt=0.3)
        b = self.banner(w4, "The Periyar Lease", "29 October 1886", (77.15, 9.75), icon="treaty", size=22)
        self.until(self.W("rent", 35) - 0.3)
        k = self.callout(w4, "8,000 acres · Rs 5 an acre · 99 years", "revenue", (76.85, 9.35), size=17)
        self.until(self.W("1895", 35) - 0.5)
        s3 = self.still("17-periyar-dam-1895")
        self.cut_to(s3, w4, dur=0.8)
        c = self.cap("The Mullaperiyar dam", "finished 1895")
        self.until(self.W("1985", 35) - 0.4)
        c = self.recap(c, "The lease runs out in 1985")

        # ¶36: the price
        self.until(self.para(36) - 0.4)
        s4 = self.still("x-revenue-office")
        self.cut_to(s4, s3, dur=0.8)
        self.set_date("1887")
        c = self.recap(c, "Ordinary costs: 74% of revenue")
        self.until(self.W("loan", 36) - 0.3)
        c = self.recap(c, "The railway south on a loan", "Rs 1.1 crore at 4.5%")
        self.until(self.W("deficit", 36) - 0.3)
        c = self.recap(c, "A deficit every year from 1884")
        self.until(self.W("sixty-three", 36) - 0.4)
        c = self.recap(c, "Reserve: Rs 100 lakh in 1877, Rs 63 lakh in 1887", "econ runs")
        self.until(self.W("survey", 36) - 0.3)
        c = self.recap(c, "The remedy: survey and settlement", "begun 1882")
        self.until(self.length - 0.9)
        self.uncap(c, 0.3)
        self.end_fade([s4])


# ================================================================================================ 6: Udyoga
class Seg6(Seg):
    def construct(self):
        card = self.card("14-aruvippuram-1888", "Chapter 6", "Udyoga", "1888 – 1900", self.para(37))
        self.set_date("1888")
        c = self.cap("Aruvippuram", "on the Neyyar, 1888")
        self.until(self.W("Shiva", 37) - 0.4)
        self.uncap(c, 0.3)
        w = self.world("south", 77.0, 8.62, 150)
        self.kg_fills(w, 1877)
        self.cut_to(w, card, dur=0.8)
        ts = self.towns(w, ["Aruvippuram", "Thiruvananthapuram"], side=LEFT, size=15)
        m = self.medallion(w, "narayana-guru", (77.3, 8.5), "Narayana Guru", r=0.6)
        self.until(self.W("Council", 37) - 0.3)
        k1 = self.callout(w, "Council of 10: two seats from the towns", "law", (76.62, 8.92), size=17)
        self.until(self.W("Kandathil", 37) - 0.3)
        c = self.cap("The Malayala Manorama Company", "Kandathil Varghese Mappillai · Kottayam, 1888")

        # ¶38: the Malayali Memorial
        self.until(self.W("1891", 38) - 0.3)
        self.uncap(c, 0.3)
        self.fade(m, k1, rt=0.3)
        self.set_date("1891")
        b = self.banner(w, "Malayali Memorial", "1891", (76.95, 8.72), icon="treaty", size=22)
        self.until(self.W("ten", 38) - 0.3)
        k2 = self.callout(w, "10,028 signatures", "treaty", (77.15, 8.47), size=17)
        self.until(self.W("reserved", 38) - 0.3)
        k3 = self.callout(w, "Half the top posts to Kerala subjects", "law", (77.15, 8.36), size=17)

        # ¶39: Udyoga
        self.until(self.W("Japan", 39) - 0.4)
        w2 = self.world("coast", 76.2, 10.1, 700)
        self.kg_fills(w2, 1877)
        self.cut_to(w2, w, dur=0.8)
        k4 = self.callout(w2, "Japan's example", "school", (78.4, 8.75), size=20)
        self.until(self.W("Udyoga", 39) - 0.3)
        self.set_date("1892")
        b = self.banner(w2, "Udyoga", "1892 – 1897", (77.9, 11.4), icon="factory", size=24)
        self.until(self.W("Board", 39) - 0.3)
        k5 = self.callout(w2, "Board of Industries, 1892", "factory", (77.5, 10.4), size=17)
        self.until(self.W("Institute", 39) - 0.3)
        self.set_date("1893")
        k6 = self.callout(w2, "Technical Institute, 1893", "school", (77.5, 9.85), size=17)
        self.until(self.W("bursaries", 39) - 0.3)
        k7 = self.callout(w2, "12 bursaries a year: Britain, Germany", "school", (77.5, 9.3), size=17)
        for word, place, side in (("coir", "Alappuzha", LEFT), ("cotton", "Kollam", LEFT), ("tile", "Kundara", RIGHT),
                                  ("oil", "Kozhikode", LEFT)):
            self.until(self.W(word, 39) - 0.3)
            t = self.town(w2, place, PL[place], side=side, size=13)
            r = self.roundel(w2, "factory", PL[place], r=0.18, show=False)
            self.play(FadeIn(t), FadeIn(r, scale=1.6), run_time=0.4)

        # ¶40: the orthodox
        self.until(self.W("orthodox", 40) - 0.4)
        s = self.still("16-rising-1893")
        self.cut_to(s, w2, dur=0.8)
        c = self.cap("Crossing the sea", "forbidden by the orthodox")
        self.until(self.W("factories", 40) - 0.3)
        c = self.recap(c, "Every caste side by side", "in the state's mills")
        self.until(self.W("1893", 40) - 0.3)
        c = self.recap(c, "1893: about 3,900 men rise", "Namboothiri and Nair households · central Travancore")

        # ¶41: the conservative rising
        self.until(self.para(41) - 0.4)
        self.uncap(c, 0.3)
        w3 = self.world("central", 76.65, 9.45, 230)
        self.kg_fills(w3, 1877)
        self.cut_to(w3, s, dur=0.8)
        reb, us, bn, lr, c = self.rising(
            w3, ("3,861", "Conservatives' men", (76.72, 9.5)),
            ("eic", "1,475", "Subsidiary force", [(76.35, 9.0), (76.45, 9.15), (76.52, 9.28)]),
            ("travancore", "1,003", "Kerala regulars", [(76.25, 9.95), (76.4, 9.82), (76.5, 9.72)]),
            "rebels 704, about 300 dead · pol-1888-1897-s1890", (76.72, 9.45), "Conservative Rising", "1893",
            "−704", 80, (("fifteen", 41), ("fell", 41), ("government", 41)))
        self.until(self.W("tried", 41) - 0.3)
        self.uncap(c, 0.3)
        self.fade(reb, lr, *us, bn, rt=0.4)
        self.drop_date(0.3)
        ch = self.forces_chart()
        self.play(ch.intro(), run_time=0.6)
        self.play(*[a for i in range(4) for a in ch.row(i)], run_time=1.2)
        self.until(self.W("last", 41) - 0.4)
        self.drop_chart(ch, 0.4)
        c = self.cap("The last armed rising of the old order", "after 1893: petitions and agitation")
        self.until(self.para(41, end=True) - 0.1)
        self.uncap(c, 0.3)

        # ¶42: Ayyankali, the Ezhava Memorial, plague
        s2 = self.still("01-cart-1893", drift=0.010)
        self.until(self.W("Ayyankali", 42) - 0.6)
        self.cut_to(s2, w3, dur=0.8)
        self.set_date("1893")
        c = self.cap("Ayyankali's cart", "1893")
        self.until(self.W("1896", 42) - 0.4)
        self.uncap(c, 0.3)
        w4 = self.world("coast", 76.0, 10.4, 720)
        self.kg_fills(w4, 1877)
        self.cut_to(w4, s2, dur=0.8)
        self.set_date("1896")
        b = self.banner(w4, "Ezhava Memorial", "1896", (77.6, 9.1), icon="treaty", size=22)
        self.until(self.W("seats", 42) - 0.3)
        k1 = self.callout(w4, "Two Council seats · temple entry deferred", "law", (76.9, 9.8), size=17)
        self.until(self.W("plague", 42) - 0.3)
        self.fade(b, k1, rt=0.3)
        self.set_date("1897")
        ts = self.towns(w4, ["Mangalore", "Calicut", "Fort Cochin", "Alappuzha", "Kollam"], side=LEFT, size=12)
        k2 = self.callout(w4, "Plague quarantine at ports and stations", "fort", (76.9, 10.6), size=17)
        self.until(self.W("Haffkine's", 42) - 0.3)
        k3 = self.callout(w4, "Haffkine's inoculation", "school", (76.9, 10.0), size=17)

        # ¶43: the settlement, the council, the line to Cochin
        self.until(self.W("1898", 43) - 0.3)
        self.fade(k2, k3, *ts, rt=0.3)
        self.set_date("1898")
        k4 = self.callout(w4, "Settlement done: land revenue +8%", "revenue", (76.9, 10.6), size=17)
        self.until(self.W("surplus", 43) - 0.3)
        k5 = self.callout(w4, "Back in surplus", "revenue", (76.9, 10.0), size=17)
        self.until(self.W("fifteen", 43) - 0.3)
        k6 = self.callout(w4, "Legislative Council of 15", "law", (76.9, 9.4), size=17)
        self.until(self.W("1899", 43) - 0.3)
        self.set_date("1899", rt=0.4)
        sh = self.towns(w4, ["Shoranur", "Ernakulam"], side=LEFT, size=12, rt=0.4)
        a = self.arrow(w4, [PL["Shoranur"], (76.25, 10.45), PL["Thrissur"], (76.25, 10.2), PL["Ernakulam"]],
                       "travancore", width=0.08)
        self.until(self.W("Shoranur", 43) - 0.3)
        self.play(a.grow(1.0), run_time=1.0, rate_func=SMOOTH)
        self.end_fade([w4])

    def forces_chart(self):
        rows = [{"label": "Landholders' rising", "sub": "Malabar, 1853",
                 "sides": [{"fac": "rebels", "men": 2396, "loss": 581, "name": "rebels"},
                           {"fac": "travancore", "men": 2724, "loss": 105, "name": "government"}]},
                {"label": "Jenmi rising", "sub": "Malabar, 1870",
                 "sides": [{"fac": "rebels", "men": 2101, "loss": 928, "name": "rebels"},
                           {"fac": "travancore", "men": 2276, "loss": 41, "name": "government"}]},
                {"label": "Temple trustees' rising", "sub": "central Travancore, 1882",
                 "sides": [{"fac": "rebels", "men": 4775, "loss": 1212, "name": "rebels"},
                           {"fac": "travancore", "men": 3289, "loss": 45, "name": "government"}]},
                {"label": "Conservative rising", "sub": "central Travancore, 1893",
                 "sides": [{"fac": "rebels", "men": 3861, "loss": 704, "name": "rebels"},
                           {"fac": "travancore", "men": 2478, "loss": 80, "name": "government"}]}]
        return charts.ForcesChart(rows, "pol runs (events.json) 1848–1897 · government = Kerala regulars + "
                                        "subsidiary force", xmax=5200, title="Four Risings Against Reform, 1853–1893",
                                  sub="Men engaged (bar) and casualties (dark)").set_z_index(12)


# ================================================================================================ E: epilogue
class SegE(Seg):
    def construct(self):
        card = self.card("x-freed-families", "Epilogue", "A Kingdom Remade", "1900", self.para(44))
        self.set_date("1900")
        self.until(self.W("million", 44) - 0.3)
        c = self.cap("About 7 million people", "1 January 1898 · demog-1888-1897-s1888")
        self.until(self.W("revenue", 44) - 0.3)
        c = self.recap(c, "Revenue: Rs 242.6 lakh", "1900 · econ-1898-1907-s1898")
        self.until(self.W("third", 44) - 0.3)
        c = self.recap(c, "35% of men and 17% of women read", "Travancore, 1897 · soc-1888-1897-s1888")
        self.until(self.W("Ezhava", 44) - 0.3)
        c = self.recap(c, "Ezhava, Tiyya and Nadar men: 4.9% to 24.6%", "1847 to 1897")
        self.until(self.W("disabilities", 44) - 0.4)
        self.uncap(c, 0.3)
        self.drop_date(0.3)
        ch = self.caste_chart()
        self.play(ch.intro(), *ch.draw(0, run_time=2.0), run_time=2.0)
        self.until(self.W("door", 44) - 0.4)
        self.play(ch.note("end"), run_time=0.5)
        self.until(self.W("read", 44, nth=2) - 0.3)
        c = self.recap(None, "Among the literate: the kingdom first", "before caste and house · identity index 0.79",
                       at=(2.3, 1.2))

        # ¶45: the laws and the risings
        self.until(self.W("laws", 45) - 0.4)
        self.uncap(c, 0.3)
        self.drop_chart(ch, 0.3)
        st = self.laws_strip()
        self.play(st.intro(), run_time=0.5)
        laws = [i for i, it in enumerate(self.items) if not it.get("rising")]
        rises = [i for i, it in enumerate(self.items) if it.get("rising")]
        for i in laws:
            self.play(*st.item(i), run_time=0.35)
        self.until(self.W("rising", 45) - 0.3)
        for i in rises:
            self.play(*st.item(i), run_time=0.4)
        self.until(self.W("freedoms", 45) - 0.3)
        c = self.recap(None, "Won by proclamation", "guarded by the subsidiary force", at=(-4.4, -1.95))
        self.until(self.para(46) - 0.4)
        self.uncap(c, 0.3)
        self.drop_chart(st, 0.4)

        # ¶46: what comes next
        s = self.still("01-cart-1893", drift=0.008)
        self.cut_to(s, card, dur=0.8)
        self.until(self.para(46, end=True) + 0.6)
        nxt = kg.chapter_card("Next", "The Kingdom and the Century", "1900 – 1947").set_z_index(15)
        self.play(s.show(0.55), FadeIn(nxt, shift=0.2 * UP), run_time=1.2)
        self.until(self.length - 3.2)
        note = kg.caption("An alternate history", "built from the project's timeline and simulations").set_z_index(15)
        self.play(FadeOut(nxt), FadeIn(note), run_time=0.8)
        self.end_fade([s])

    def caste_chart(self):
        return charts.LineChart(
            [{"name": "index of legal caste disabilities", "color": CLAY,
              "points": {1847: 0.63, 1857: 0.53, 1867: 0.44, 1877: 0.23, 1887: 0.13, 1897: 0.13}, "end_label": "0.13"}],
            SOC_SRC, "The Rules of Caste, 1847–1897", "The project's index (1797 = 1)", 1847, 1897, 0.8, 0.2,
            fmt="{:.1f}", notes={"end": (1897, None, "only temple entry left")}).set_z_index(12)

    def laws_strip(self):
        self.items = [
            {"start": 1850, "label": "Emancipation", "sub": "1850", "up": True, "level": 1},
            {"start": 1853, "label": "Rising", "sub": "Malabar, 1853", "up": False, "level": 1, "color": RED,
             "rising": True},
            {"start": 1859, "label": "Dress", "sub": "1859", "up": True, "level": 2},
            {"start": 1865, "label": "Roads · Pattom", "sub": "1865", "up": True, "level": 1},
            {"start": 1867, "label": "Tenancy", "sub": "1867", "up": False, "level": 2},
            {"start": 1870, "label": "Oozhiyam ends", "sub": "1870", "up": True, "level": 3},
            {"start": 1870.4, "label": "Rising", "sub": "Malabar, 1870", "up": False, "level": 1, "color": RED,
             "rising": True},
            {"start": 1871, "label": "Public service", "sub": "1871", "up": False, "level": 3},
            {"start": 1875, "label": "Council", "sub": "1875", "up": True, "level": 2},
            {"start": 1880, "label": "Caste taxes end", "sub": "1880", "up": False, "level": 2},
            {"start": 1882, "label": "Temple roads", "sub": "1882", "up": True, "level": 1},
            {"start": 1882.4, "label": "Rising", "sub": "central Travancore, 1882", "up": False, "level": 1,
             "color": RED, "rising": True},
            {"start": 1891, "label": "Memorial", "sub": "1891", "up": True, "level": 3, "align": "right"},
            {"start": 1893, "label": "Rising", "sub": "central Travancore, 1893", "up": False, "level": 3,
             "color": RED, "rising": True, "align": "right"}]
        items = [{k: v for k, v in it.items() if k != "rising"} for it in self.items]
        return charts.TimelineStrip(items, "timeline/1850–1893", "Every Law, and Its Rising",
                                    "Proclamations above · armed risings below", 1847, 1897, 10).set_z_index(12)
