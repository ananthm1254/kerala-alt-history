"""Demo of the full-coverage map style and the pins (KG-STUDY.md §4 items 4-5): 1789 to 1792 on one map, no
narration. Everything shown is approved canon from the first film (timeline/1789.md, 1790.md, 1792.md); borders
from video/assets/borders/1789 and 1792; neighbours without a sourced border (Mysore's plateau, the Carnatic) are
labels only. Medallions use the portrait registry (KV_HOME/assets/portraits/portraits.yaml) and show emblems until a
face is approved there.

Rendered by video/pipeline/make_kg_demo.py (params in KV_PARAMS). Seg comes from the second film's scene file with
the pins mixin in front of it, as a film would do it (scene-patterns.md, "Full-coverage maps and pins").
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manim import LEFT, RIGHT  # noqa: E402

from pipeline import kgmap, pins  # noqa: E402
from revolt_and_reform import PL, Seg as _Seg  # noqa: E402


class Seg(pins.SegPins, _Seg):
    pass


class Demo(Seg):
    def construct(self):
        w = self.world("south", 76.6, 10.55, 560)
        f = self.kg_fills(w, 1789)
        trav = self.polity(w, "Travancore", kgmap.realm_geom(1789, "travancore"), max_size=40)
        mys = self.polity(w, "Mysore", waypoints=[(75.95, 12.72), (76.6, 12.62), (77.3, 12.7)], size=40)
        carn = self.polity(w, "Carnatic", waypoints=[(77.95, 10.95), (78.5, 10.35), (78.95, 9.75)], size=34)
        sea = self.sea(w, "Arabian Sea", (73.6, 11.2), size=24)
        self.cut_to(w, None, dur=1.0)
        self.set_date("1789")
        ports = self.ports(w, 1789, names={"Fort Cochin", "Cranganore", "Chettuva", "Anjengo", "Tellicherry", "Mahé"},
                           sides={"Mahé": RIGHT})
        towns = [self.town(w, "Trivandrum", PL["Thiruvananthapuram"]), self.town(w, "Calicut", side=RIGHT),
                 self.town(w, "Seringapatam"), self.town(w, "Coimbatore"), self.town(w, "Dindigul"),
                 self.town(w, "Mangalore", side=RIGHT)]
        self.show(ports, *towns, rt=0.8)

        # 31 July 1789: Cranganore and Ayacotta bought from the Dutch
        self.until(2.6)
        self.set_date("31 July 1789", rt=0.4)
        c = self.callout(w, "Rs 3 lakh to the Dutch", "revenue", (74.55, 10.45))
        self.until(5.4)
        self.fade(c, rt=0.4)

        # 28/29 December 1789: the night assault on Nedumkotta
        self.play(w.view(76.45, 10.3, 300), run_time=1.6)
        self.set_date("December 1789", rt=0.4)
        ln = self.lines(w, draw=1.2)
        self.smoke(w, (76.40, 10.25), size=1.5, rt=2.4)
        b = self.banner(w, "Battle of Nedumkotta", "28 – 29 December 1789", (76.40, 10.33), icon="battle", size=24)
        self.until(12.4)
        self.fade(b, ln, rt=0.5)
        self.play(w.view(76.6, 10.55, 560), run_time=1.5)

        # 1790-92: the Third Mysore War, Travancore with the Company
        self.set_date("1790", rt=0.4)
        war = self.banner(w, "Third Anglo-Mysore War", "1790 – 1792", (77.3, 11.15), icon="war", size=24)
        dr = self.medallion(w, "dharma-raja", (78.05, 9.85), "Dharma Raja", emblem="crown", r=0.45)
        tp = self.medallion(w, "tipu-sultan", (79.0, 12.55), "Tipu Sultan", emblem="battle", r=0.45, target=True)
        self.until(16.4)
        al = self.callout(w, "With the Company", "alliance", (77.75, 8.75))
        self.until(19.0)
        self.fade(war, al, dr, tp, rt=0.5)

        # 18 March 1792: Treaty of Seringapatam; Malabar to Travancore
        self.set_date("18 March 1792", rt=0.4)
        tr = self.banner(w, "Treaty of Seringapatam", "18 March 1792", PL["Seringapatam"], icon="treaty", size=24,
                         at="below")
        self.until(21.8)
        h = self.hatch(w, kgmap.unit_geom("malabar"), "travancore", rt=1.8)
        self.until(24.6)
        self.fade(tr, rt=0.4)
        self.set_date("1792", rt=0.4)
        trav2 = self.polity(w, "Travancore", kgmap.realm_geom(1792, "travancore"), max_size=44)
        f = self.swap_fills(w, f, 1792)
        self.fade(h, trav, rt=0.6)
        self.show(trav2, rt=0.6)
        self.end_fade([w])
