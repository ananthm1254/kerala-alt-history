"""Charts for the videos, drawn in manim in the house palette (STYLE.md, Charts): EB Garamond titles, Noto Sans
numbers, the sim run ids in small type. Each chart is a VGroup on a dark panel that keeps clear of the subtitle band
(bottom 18%), with methods that return the animations for each beat, so a scene can time them to the narration.
"""
from __future__ import annotations

from manim import (DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, GrowFromEdge, Line, Rectangle,
                   RoundedRectangle, Text, VGroup, config)

from . import kg

UI, FAC = kg.UI, kg.PAL["factions"]
INK, MUTED = UI["card_fg"], "#B9AE98"
TOP, BOTTOM = 3.05, -2.25          # usable band: below the date card / tag, above the subtitles


def _t(s, size, color=INK, font=None, **kw):
    return Text(s, font=font or UI["sans_font"], font_size=size, color=color, **kw)


def panel() -> VGroup:
    """The dark backing card, full width, from the top of the frame to the subtitle band."""
    w, h = config.frame_width - 0.5, TOP - BOTTOM + 1.25
    bg = RoundedRectangle(corner_radius=0.08, width=w, height=h, fill_color=UI["card_bg"], fill_opacity=0.93,
                          stroke_color=UI["accent"], stroke_width=1.2)
    return VGroup(bg.move_to([0, (TOP + 0.85 + BOTTOM - 0.4) / 2, 0]))


def header(title: str, sub: str, source: str) -> VGroup:
    t = _t(title, 36, font=UI["serif_font"], weight="BOLD").move_to([0, TOP + 0.35, 0])
    s = _t(sub, 20, MUTED, font=UI["serif_font"], slant="ITALIC").next_to(t, DOWN, buff=0.08)
    src = _t(source, 13, MUTED)
    if src.width > config.frame_width - 1.3:  # a long list of run ids must stay on the panel
        src.scale_to_fit_width(config.frame_width - 1.3)
    src.to_edge(RIGHT, buff=0.55).set_y(BOTTOM - 0.25)
    return VGroup(t, s, src)


class TributeChart(VGroup):
    """Tribute paid to Mysore (bars) and arrears owed (stepped bars, outlined), 1766-1777, in Rs lakh."""
    YEARS = list(range(1766, 1778))

    def __init__(self, paid: dict[int, float], arrears: dict[int, float], source: str, notes: dict[str, tuple]):
        super().__init__()
        self.animated = []
        self.add(panel(), header("Tribute to Mysore, 1766–1777", "Rupees lakh a year paid, and arrears owed", source))
        x0, x1, y0, y1 = -5.6, 5.9, BOTTOM + 0.45, TOP - 0.55
        self.ymax = 16.0
        self.sx = (x1 - x0) / len(self.YEARS)
        self.y0, self.sy = y0, (y1 - y0) / self.ymax
        self.x0 = x0
        axis = VGroup(Line([x0, y0, 0], [x1, y0, 0], stroke_color=MUTED, stroke_width=1.5))
        for v in (4, 8, 12, 16):
            yy = y0 + v * self.sy
            axis.add(DashedLine([x0, yy, 0], [x1, yy, 0], stroke_color=MUTED, stroke_width=0.8, stroke_opacity=0.5,
                                dash_length=0.06))
            axis.add(_t(f"{v}", 16, MUTED).next_to([x0, yy, 0], LEFT, buff=0.12))
        for i, yr in enumerate(self.YEARS):
            axis.add(_t(str(yr), 16, MUTED).move_to([self.cx(yr), y0 - 0.25, 0]))
        self.axis = axis
        self.add(axis)
        col = FAC["mysore"]["color"]
        self.bars, self.arrear_bars, self.notes = {}, {}, {}
        for yr, v in paid.items():
            b = Rectangle(width=self.sx * 0.62, height=v * self.sy, fill_color=col, fill_opacity=0.95,
                          stroke_color="#FFFFFF", stroke_width=1.2)
            b.move_to([self.cx(yr), y0 + v * self.sy / 2, 0])
            lab = _t(f"{v:g}", 16, INK, weight="BOLD").next_to(b, UP, buff=0.06)
            self.bars[yr] = VGroup(b, lab)
        for yr, v in arrears.items():
            b = Rectangle(width=self.sx * 0.62, height=v * self.sy, fill_color=col, fill_opacity=0.18,
                          stroke_color=col, stroke_width=2.4)
            b.move_to([self.cx(yr), y0 + v * self.sy / 2, 0])
            lab = _t(f"{v:g}", 16, INK, weight="BOLD").next_to(b, UP, buff=0.06)
            self.arrear_bars[yr] = VGroup(b, lab)
        legend = VGroup(
            Rectangle(width=0.3, height=0.2, fill_color=col, fill_opacity=0.95, stroke_color="#FFFFFF",
                      stroke_width=1), _t("paid", 16, INK),
            Rectangle(width=0.3, height=0.2, fill_color=col, fill_opacity=0.18, stroke_color=col, stroke_width=2),
            _t("arrears owed", 16, INK)).arrange(RIGHT, buff=0.15)
        legend.move_to([x0 + legend.width / 2 + 0.1, TOP - 0.2, 0])
        self.add(legend)
        for key, (yr, text) in notes.items():
            n = _t(text, 17, UI["accent"], font=UI["serif_font"], slant="ITALIC")
            tgt = self.arrear_bars.get(yr) or self.bars.get(yr)
            n.next_to(tgt, UP, buff=0.12)
            if n.get_right()[0] > config.frame_width / 2 - 0.4:
                n.shift(LEFT * (n.get_right()[0] - config.frame_width / 2 + 0.4))
            self.notes[key] = n

    def cx(self, yr: int) -> float:
        return self.x0 + (self.YEARS.index(yr) + 0.5) * self.sx

    def intro(self):
        return FadeIn(VGroup(*[m for m in self.submobjects]), run_time=0.8)

    # Animating a part puts it on screen as its own top-level mobject, outside the chart group; every animated
    # part is recorded in self.animated so the scene can fade and remove it with the chart (Seg.drop_chart)
    def _track(self, anims):
        self.animated += [a.mobject for a in anims]
        return anims

    def pay(self, years):
        return self._track([GrowFromEdge(self.bars[y][0], DOWN) for y in years] +
                           [FadeIn(self.bars[y][1]) for y in years])

    def owe(self, years):
        return self._track([GrowFromEdge(self.arrear_bars[y][0], DOWN) for y in years] +
                           [FadeIn(self.arrear_bars[y][1]) for y in years])

    def note(self, key):
        return self._track([FadeIn(self.notes[key], shift=0.1 * DOWN)])[0]


class ForcesChart(VGroup):
    """Strength and losses for both sides of each fight: two horizontal bars a row, losses as the dark inner part."""

    def __init__(self, rows: list[dict], source: str, xmax: float = 32000, title: str = "Forces and losses, 1757–1790",
                 sub: str = "Men engaged (bar) and killed or wounded (dark)"):
        super().__init__()
        self.animated = []
        self.add(panel(), header(title, sub, source))
        lx, x0, x1 = -6.55, -2.3, 5.2
        self.k = (x1 - x0) / xmax
        n = len(rows)
        top, bot = TOP - 0.45, BOTTOM + 0.15
        step = (top - bot) / n
        bh = step * 0.36
        self.rows = []
        for i, r in enumerate(rows):
            yc = top - step * (i + 0.5)
            g = VGroup()
            g.add(_t(r["label"], 19, INK, font=UI["serif_font"], weight="BOLD").move_to([lx, yc + 0.11, 0],
                                                                                         aligned_edge=LEFT))
            g.add(_t(r["sub"], 15, MUTED, font=UI["serif_font"], slant="ITALIC").move_to([lx, yc - 0.17, 0],
                                                                                         aligned_edge=LEFT))
            for j, side in enumerate(r["sides"]):
                y = yc + (0.5 - j) * (bh + 0.04)
                col = FAC[side["fac"]]["color"]
                if side.get("men"):
                    bar = Rectangle(width=side["men"] * self.k, height=bh, fill_color=col, fill_opacity=0.9,
                                    stroke_width=0).move_to([x0 + side["men"] * self.k / 2, y, 0])
                    num = _t(f"{side['men']:,}", 15, INK, weight="BOLD").next_to(bar, RIGHT, buff=0.08)
                else:
                    bar = Rectangle(width=0.01, height=bh, stroke_width=0, fill_opacity=0).move_to([x0, y, 0])
                    num = _t("strength not recorded", 14, MUTED, slant="ITALIC")
                    num.move_to([x0 + side["loss"] * self.k + 0.15 + num.width / 2, y, 0])
                loss = Rectangle(width=max(side["loss"] * self.k, 0.02), height=bh, fill_color="#1A0F0A",
                                 fill_opacity=0.85, stroke_color=col, stroke_width=1.2)
                loss.move_to([x0 + side["loss"] * self.k / 2, y, 0])
                lt = _t(f"−{side['loss']:,}", 13, "#F2EBDD", weight="BOLD")
                if lt.width + 0.1 < loss.width:
                    lt.move_to(loss)
                else:
                    lt.next_to(loss, RIGHT, buff=0.05).shift(0.0 * UP)
                    if side.get("men"):
                        num.next_to(bar, RIGHT, buff=0.08)
                        if lt.get_right()[0] > bar.get_right()[0]:
                            num.next_to(lt, RIGHT, buff=0.12)
                    else:
                        num.next_to(lt, RIGHT, buff=0.15)
                tag = _t(side.get("name") or FAC[side["fac"]]["name"].split(" (")[0], 12, MUTED).move_to([x0 - 0.08, y, 0],
                                                                                     aligned_edge=RIGHT)
                g.add(VGroup(tag, bar, loss, lt, num))
            self.rows.append(g)
            self.add(g)
        self.axis = Line([x0, bot, 0], [x0, top, 0], stroke_color=MUTED, stroke_width=1.2)
        self.add(self.axis)

    def intro(self):
        parts = VGroup(*self.submobjects[:2], self.axis)
        self.animated.append(parts)
        return FadeIn(parts, run_time=0.6)

    def intro_parts(self):
        return VGroup(*self.submobjects[:2], self.axis)

    def row(self, i):
        g = self.rows[i]
        anims = [FadeIn(g[0]), FadeIn(g[1])]
        for side in g[2:]:
            tag, bar, loss, lt, num = side
            anims += [FadeIn(tag), GrowFromEdge(bar, LEFT), GrowFromEdge(loss, LEFT), FadeIn(lt), FadeIn(num)]
        self.animated += [a.mobject for a in anims]
        return anims


class RevenueChart(VGroup):
    """Yearly revenue (bars, Rs lakh) with the subsidy to the Company as the dark lower part and the surplus written
    above each bar. Years whose subsidy is an assumption (`assumed`) draw it hatched-grey and say so in the legend."""

    def __init__(self, years: list[int], revenue: dict, subsidy: dict, surplus: dict, source: str,
                 assumed: tuple = (), title: str = "Revenue, subsidy and surplus",
                 sub: str = "Rupees lakh a year", ymax: float = 60.0, step: int = 10):
        super().__init__()
        self.animated, self.years = [], list(years)
        self.add(panel(), header(title, sub, source))
        x0, x1, y0, y1 = -5.6, 5.9, BOTTOM + 0.45, TOP - 1.15
        self.x0, self.sx, self.y0, self.sy = x0, (x1 - x0) / len(years), y0, (y1 - y0) / ymax
        axis = VGroup(Line([x0, y0, 0], [x1, y0, 0], stroke_color=MUTED, stroke_width=1.5))
        for v in range(step, int(ymax) + 1, step):
            yy = y0 + v * self.sy
            axis.add(DashedLine([x0, yy, 0], [x1, yy, 0], stroke_color=MUTED, stroke_width=0.8, stroke_opacity=0.5,
                                dash_length=0.06), _t(f"{v}", 16, MUTED).next_to([x0, yy, 0], LEFT, buff=0.12))
        for yr in years:
            axis.add(_t(str(yr), 16, MUTED).move_to([self.cx(yr), y0 - 0.25, 0]))
        self.add(axis)
        rev_c, sub_c, grey = "#C9B99A", FAC["eic"]["color"], "#8C8577"
        self.bars = {}
        for yr in years:
            r, sb = revenue[yr], subsidy[yr]
            bw = self.sx * 0.62
            rb = Rectangle(width=bw, height=r * self.sy, fill_color=rev_c, fill_opacity=0.9, stroke_width=0)
            rb.move_to([self.cx(yr), y0 + r * self.sy / 2, 0])
            sbar = Rectangle(width=bw, height=sb * self.sy, fill_color=grey if yr in assumed else sub_c,
                             fill_opacity=0.95, stroke_color="#FFFFFF", stroke_width=1.0)
            sbar.move_to([self.cx(yr), y0 + sb * self.sy / 2, 0])
            rl = _t(f"{r:.1f}", 15, INK, weight="BOLD").next_to(rb, UP, buff=0.05)
            su = _t(f"+{surplus[yr]:.1f}", 15, UI["accent"], weight="BOLD").next_to(rl, UP, buff=0.04)
            self.bars[yr] = VGroup(rb, sbar, rl, su)
        items = [(rev_c, "revenue"), (sub_c, "subsidy to the Company"), (UI["accent"], "+ surplus")]
        if assumed:
            items.insert(2, (grey, "1795 treaty subsidy (assumed)"))
        legend = VGroup(*[VGroup(Rectangle(width=0.3, height=0.2, fill_color=c, fill_opacity=0.95, stroke_width=0),
                                 _t(t, 16, INK)).arrange(RIGHT, buff=0.1) for c, t in items]).arrange(RIGHT, buff=0.35)
        legend.move_to([0, TOP - 0.62, 0])
        self.add(legend)

    def cx(self, yr: int) -> float:
        return self.x0 + (self.years.index(yr) + 0.5) * self.sx

    def intro(self):
        # FadeIn(self) puts the chart itself in the scene, so Seg.drop_chart can find and remove it
        return FadeIn(self, run_time=0.7)

    def show_years(self, years):
        anims = []
        for y in years:
            self.bars[y].set_z_index(self.z_index + 1)  # bars are not chart parts: lift them above the panel
            rb, sb, rl, su = self.bars[y]
            anims += [GrowFromEdge(rb, DOWN), GrowFromEdge(sb, DOWN), FadeIn(rl), FadeIn(su)]
        self.animated += [a.mobject for a in anims]
        return anims


class GroupedBars(VGroup):
    """A few years, several series side by side (values in %, or per 100), each bar labelled."""

    def __init__(self, years: list, series: list[dict], source: str, title: str, sub: str, ymax: float = 40.0,
                 step: int = 10):
        super().__init__()
        self.animated, self.years = [], list(years)
        self.add(panel(), header(title, sub, source))
        x0, x1, y0, y1 = -5.4, 5.9, BOTTOM + 0.45, TOP - 1.15
        gw = (x1 - x0) / len(years)
        sy = (y1 - y0) / ymax
        axis = VGroup(Line([x0, y0, 0], [x1, y0, 0], stroke_color=MUTED, stroke_width=1.5))
        for v in range(step, int(ymax) + 1, step):
            yy = y0 + v * sy
            axis.add(DashedLine([x0, yy, 0], [x1, yy, 0], stroke_color=MUTED, stroke_width=0.8, stroke_opacity=0.5,
                                dash_length=0.06), _t(f"{v}", 16, MUTED).next_to([x0, yy, 0], LEFT, buff=0.12))
        for i, yr in enumerate(years):
            axis.add(_t(str(yr), 18, INK, weight="BOLD").move_to([x0 + (i + 0.5) * gw, y0 - 0.27, 0]))
        self.add(axis)
        n = len(series)
        bw = gw * 0.78 / n
        self.groups = {k: VGroup() for k in range(n)}
        for k, se in enumerate(series):
            for i, yr in enumerate(years):
                v = se["values"].get(yr)
                if v is None:
                    continue
                cx = x0 + (i + 0.5) * gw + (k - (n - 1) / 2) * bw
                b = Rectangle(width=bw * 0.9, height=max(v * sy, 0.02), fill_color=se["color"], fill_opacity=0.95,
                              stroke_width=0).move_to([cx, y0 + v * sy / 2, 0])
                lab = _t(se.get("fmt", "{:g}").format(v), 14, INK, weight="BOLD").next_to(b, UP, buff=0.05)
                self.groups[k].add(VGroup(b, lab))
        legend = VGroup(*[VGroup(Rectangle(width=0.3, height=0.2, fill_color=se["color"], fill_opacity=0.95,
                                           stroke_width=0), _t(se["name"], 16, INK)).arrange(RIGHT, buff=0.1)
                          for se in series]).arrange(RIGHT, buff=0.4)
        legend.move_to([0, TOP - 0.62, 0])
        self.legend = legend
        self.add(legend)

    def intro(self):
        return FadeIn(self, run_time=0.7)

    def series(self, k):
        anims = []
        self.groups[k].set_z_index(self.z_index + 1)
        for g in self.groups[k]:
            anims += [GrowFromEdge(g[0], DOWN), FadeIn(g[1])]
        self.animated += [a.mobject for a in anims]
        return anims


__all__ = ["TributeChart", "ForcesChart", "RevenueChart", "GroupedBars", "panel", "header", "Create"]
