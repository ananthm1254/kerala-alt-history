"""Pipeline smoke test: the Travancore–Zamorin War, 1757 (canon: timeline/1757.md, run mil-1757-northern-expedition-A-s1757).

Rendered by video/pipeline/make_smoke_test.py, which writes the params file this scene reads
(basemap, painting, narration start and Whisper word times). Render with --transparent: the terrain is
drawn separately from the map track (see pipeline/kg.py).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from manim import (DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, GrowFromCenter, ImageMobject, Rectangle,  # noqa: E402
                   ReplacementTransform, ValueTracker, rate_functions)

from pipeline import kg  # noqa: E402

kg.setup()
P = json.loads(Path(os.environ["KV_PARAMS"]).read_text())

# Real coordinates (lon, lat)
ALAPPUZHA = (76.34, 9.50)
TRIPUNITHURA = (76.35, 9.95)
PARAVUR = (76.23, 10.14)   # North Paravur
THRISSUR = (76.21, 10.53)
KOCHI = (76.24, 9.965)
CALICUT = (75.78, 11.26)
KOLLAM = (76.61, 8.89)


def word_time(word: str) -> float:
    for a, b, w in P["words"]:
        if w.strip(".,").lower() == word.lower():
            return P["narration_at"] + a
    raise KeyError(word)


class SmokeTest(kg.MapScene):
    def construct(self):
        def wait_until(t):
            now = self.renderer.time
            if t > now + 1e-3:
                self.wait(t - now)

        # ---- shot 1: illustration + title (0 - 6.5 s)
        paint = ImageMobject(P["painting"]).scale_to_fit_height(8.0)
        if paint.width < 14.3:
            paint.scale_to_fit_width(14.3)
        shade = Rectangle(width=15, height=8.2, fill_color="#000000", fill_opacity=0.35, stroke_width=0)
        title = kg.title_card("Travancore–Zamorin War", "The Northern Expedition · 1757").shift(0.4 * DOWN)
        tag = kg.alt_tag().set_z_index(10)
        self.add(paint, shade)
        paint.add_updater(lambda m, dt: m.scale(1 + 0.013 * dt))  # slow push-in (~1.08 over 6 s)
        self.play(FadeIn(title, shift=0.2 * UP), FadeIn(tag), run_time=1.5)
        wait_until(5.3)
        self.play(FadeOut(title), run_time=0.7)

        # ---- shot 2: map (terrain comes from the map track; the World here is an invisible proxy)
        world = self.add_world(kg.World(P["basemap"]))
        paint.clear_updaters()
        self.play(FadeOut(paint), FadeOut(shade), world.show(1.0), run_time=1.0)

        date = kg.date_card("October 1757").set_z_index(10)
        self.play(world.focus(76.36, 10.0, 2.4), FadeIn(date), run_time=2.5,
                  rate_func=rate_functions.ease_in_out_cubic)

        # Labels are made after the zoom so their sizes are screen sizes; they then belong to the World.
        # Keep them off the route and out of the subtitle band (bottom ~18% of the frame).
        labels = [
            (kg.region_label("Travancore", 34), (76.95, 9.62)),
            (kg.region_label("Cochin", 28, kg.faction("cochin")["color"]), (76.95, 10.12)),
            (kg.region_label("Calicut", 30), (76.30, 10.93)),
            (kg.sea_label("Arabian Sea", 30), (75.55, 9.80)),
        ]
        places = [(kg.place("Thrissur"), THRISSUR), (kg.place("Paravur"), PARAVUR),
                  (kg.place("Cochin (Dutch)", side=LEFT), KOCHI), (kg.place("Alappuzha", side=LEFT), ALAPPUZHA)]
        overlay = []
        for m, ll in labels + places:
            kg.put(m, world, *ll)
            m.set_z_index(2)
            world.add(m)
            overlay.append(m)
        self.play(*[FadeIn(m) for m in overlay], run_time=0.8)

        trav = kg.unit_block("travancore", "infantry", "4,000", "De Lannoy").set_z_index(5)
        irr = kg.unit_block("travancore", "irregular", "19,000", "Irregulars", w=0.5, h=0.32).set_z_index(5)
        zam = kg.unit_block("zamorin", "infantry", "11,900", "Zamorin").set_z_index(5)
        kg.put(trav, world, ALAPPUZHA[0] + 0.12, ALAPPUZHA[1] + 0.05)
        irr.next_to(trav.anchor, RIGHT, buff=0.35)
        kg.put(zam, world, THRISSUR[0] + 0.16, THRISSUR[1] + 0.16)
        self.play(GrowFromCenter(trav), GrowFromCenter(irr), GrowFromCenter(zam), run_time=0.8)

        # ---- the march: the arrow draws itself; the units follow behind the head, offset east of the route
        arrow = kg.GrowingArrow(world, [ALAPPUZHA, TRIPUNITHURA, PARAVUR, THRISSUR], "travancore")
        arrow.mob.set_z_index(3)
        self.add(arrow.mob)
        lag, east = 0.14, 0.55 * RIGHT
        start = trav.anchor.get_center()

        def follow(m):
            t = arrow.tracker.get_value()
            target = arrow.point_at(max(0.0, t - lag)) + east if t > lag else start
            m.shift(target - m.anchor.get_center())

        trav.add_updater(follow)
        irr.add_updater(lambda m: m.next_to(trav.anchor, RIGHT, buff=0.35))
        self.play(arrow.grow(0.5), run_time=4.0)

        battle1 = kg.event_marker("Battle of Paravur").set_z_index(6)
        kg.put(battle1, world, *PARAVUR)
        self.play(GrowFromCenter(battle1), run_time=0.6)

        # ---- December (synchronised with the narration's word "December")
        wait_until(word_time("December") - 0.3)
        date2 = kg.date_card("December 1757").set_z_index(10)
        self.play(ReplacementTransform(date, date2), arrow.grow(0.96),
                  zam.animate.shift(world.pt(*CALICUT) - world.pt(*THRISSUR)).scale(0.8).set_opacity(0),
                  run_time=3.5)
        trav.clear_updaters()
        irr.clear_updaters()
        battle2 = kg.event_marker("Relief of Thrissur").set_z_index(6)
        kg.put(battle2, world, *THRISSUR)
        self.play(GrowFromCenter(battle2), run_time=0.6)

        wait_until(P["length"] - 1.0)
        arrow.mob.clear_updaters()
        self.play(*[FadeOut(m) for m in self.mobjects if not isinstance(m, ValueTracker)], world.show(0.0),
                  run_time=1.0)
