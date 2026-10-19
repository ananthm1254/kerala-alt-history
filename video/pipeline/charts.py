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


class LineChart(VGroup):
    """Yearly series over a long span: lines, or (stacked=True) bands stacked on each other so the top edge is the
    total. series = [{name, color, points: {year: value}}], bottom band first when stacked. notes = {key: (year,
    value, text[, "down"])}: a dot on the curve with an italic note above it (value None: on the top band, or the first line). Beats:
    intro() (panel, axes, legend), draw(k) (one series), note(key)."""

    def __init__(self, series: list[dict], source: str, title: str, sub: str, x0yr: int, x1yr: int,
                 ymax: float, step: float, xstep: int = 10, stacked: bool = False, fmt: str = "{:g}",
                 notes: dict | None = None):
        super().__init__()
        from manim import Polygon, VMobject
        self.animated, self.stacked = [], stacked
        self.add(panel(), header(title, sub, source))
        x0, x1, y0, y1 = -5.6, 5.6, BOTTOM + 0.45, TOP - 1.15
        self.X = lambda yr: x0 + (yr - x0yr) / (x1yr - x0yr) * (x1 - x0)
        self.Y = lambda v: y0 + v / ymax * (y1 - y0)
        axis = VGroup(Line([x0, y0, 0], [x1, y0, 0], stroke_color=MUTED, stroke_width=1.5))
        v = step
        while v <= ymax + 1e-9:
            axis.add(DashedLine([x0, self.Y(v), 0], [x1, self.Y(v), 0], stroke_color=MUTED, stroke_width=0.8,
                                stroke_opacity=0.5, dash_length=0.06),
                     _t(fmt.format(v), 16, MUTED).next_to([x0, self.Y(v), 0], LEFT, buff=0.12))
            v += step
        first = x0yr + (-x0yr) % xstep
        for yr in range(first, x1yr + 1, xstep):
            axis.add(Line([self.X(yr), y0, 0], [self.X(yr), y0 - 0.08, 0], stroke_color=MUTED, stroke_width=1.2),
                     _t(str(yr), 15, MUTED).move_to([self.X(yr), y0 - 0.27, 0]))
        self.add(axis)
        base = None
        self.curves, self.top = [], None
        for se in series:
            yrs = sorted(se["points"])
            vals = [se["points"][y] for y in yrs]
            if stacked:
                below = [base[y] if base else 0.0 for y in yrs]
                tops = [b + v for b, v in zip(below, vals)]
                pts = [[self.X(y), self.Y(t), 0] for y, t in zip(yrs, tops)]
                low = [[self.X(y), self.Y(b), 0] for y, b in zip(yrs, below)][::-1]
                band = Polygon(*pts, *low, fill_color=se["color"], fill_opacity=0.85, stroke_color="#F2EBDD",
                               stroke_width=1.0)
                lab = _t(se["name"], 15, "#1A0F0A" if se.get("dark_text") else INK, weight="BOLD")
                lab.move_to([self.X(yrs[-1]) - lab.width / 2 - 0.15, self.Y((below[-1] + tops[-1]) / 2), 0])
                if self.Y(tops[-1]) - self.Y(below[-1]) < lab.height + 0.2:
                    lab.set_opacity(0)              # too thin to name inside: the legend and the value name it
                val = _t(fmt.format(vals[-1]) if "lab_fmt" not in se else se["lab_fmt"].format(vals[-1]), 14, INK)
                val.next_to([self.X(yrs[-1]), self.Y((below[-1] + tops[-1]) / 2), 0], RIGHT, buff=0.1)
                self.curves.append(VGroup(band, lab, val))
                base = dict(zip(yrs, tops))
            else:
                line = VMobject(stroke_color=se["color"], stroke_width=4.5)
                line.set_points_as_corners([[self.X(y), self.Y(v), 0] for y, v in zip(yrs, vals)])
                end = _t(se.get("end_label", fmt.format(vals[-1])), 15, se["color"], weight="BOLD")
                end.next_to(line.get_end(), RIGHT, buff=0.08)
                self.curves.append(VGroup(line, end))
                base = base or dict(zip(yrs, vals))   # notes sit on the first line
        self.top = base
        legend = VGroup(*[VGroup(Rectangle(width=0.3, height=0.2, fill_color=se["color"], fill_opacity=0.95,
                                           stroke_width=0), _t(se["name"], 16, INK)).arrange(RIGHT, buff=0.1)
                          for se in series]).arrange(RIGHT, buff=0.4)
        legend.move_to([0, TOP - 0.62, 0])
        self.add(legend)
        self.notes = {}
        from manim import Dot
        for key, (yr, val, text, *where) in (notes or {}).items():
            v = self.top[yr] if val is None else val
            d = Dot([self.X(yr), self.Y(v), 0], radius=0.06, color=UI["accent"])
            n = _t(text, 16, UI["accent"], font=UI["serif_font"], slant="ITALIC")
            n.next_to(d, DOWN if where == ["down"] else UP, buff=0.14)
            lim = config.frame_width / 2 - 0.4
            if n.get_right()[0] > lim:
                n.shift(LEFT * (n.get_right()[0] - lim))
            if n.get_left()[0] < x0 + 0.1:          # keep clear of the value axis
                n.shift(RIGHT * (x0 + 0.1 - n.get_left()[0]))
            if n.get_top()[1] > TOP - 0.9:
                n.next_to(d, DOWN, buff=0.12)
            self.notes[key] = VGroup(d, n)

    def intro(self):
        return FadeIn(self, run_time=0.7)

    def draw(self, k, run_time=2.5):
        g = self.curves[k]
        g.set_z_index(self.z_index + 1)
        if self.stacked:
            anims = [GrowFromEdge(g[0], DOWN, run_time=run_time * 0.6), FadeIn(g[1]), FadeIn(g[2])]
        else:
            anims = [Create(g[0], run_time=run_time), FadeIn(g[1])]
        self.animated += [a.mobject for a in anims]
        return anims

    def note(self, key):
        g = self.notes[key]
        g.set_z_index(self.z_index + 2)
        self.animated.append(g)
        return FadeIn(g, shift=0.1 * DOWN)


class TimelineStrip(VGroup):
    """A dated strip across the panel: spans (a term of office, an era) as coloured bars on the axis, events as
    pins; labels alternate above and below. items = [{start, end (optional), label, sub (optional), color
    (optional), up (bool), level (1, 2 or 3), align ("left" of the stem by default, or "right")}]: the last three
    override the automatic layout when labels collide. Beats: intro() (panel and axis), item(i)."""

    def __init__(self, items: list[dict], source: str, title: str, sub: str, x0yr: int, x1yr: int,
                 xstep: int = 10):
        super().__init__()
        self.animated = []
        self.add(panel(), header(title, sub, source))
        x0, x1, ya = -6.0, 6.0, (TOP + BOTTOM) / 2 - 0.25
        X = lambda yr: x0 + (yr - x0yr) / (x1yr - x0yr) * (x1 - x0)
        axis = VGroup(Line([x0, ya, 0], [x1, ya, 0], stroke_color=MUTED, stroke_width=2))
        first = x0yr + (-x0yr) % xstep
        for yr in range(first, x1yr + 1, xstep):
            axis.add(Line([X(yr), ya - 0.07, 0], [X(yr), ya + 0.07, 0], stroke_color=MUTED, stroke_width=1.2),
                     _t(str(yr), 13, MUTED).move_to([X(yr), ya - 0.22, 0]))
        self.add(axis)
        self.items, cols = [], ["#C9B99A", "#9DB7C4", "#C79A7A", "#A8B88A", "#B9A3C9", "#D8C48A"]
        for i, it in enumerate(items):
            col = it.get("color", cols[i % len(cols)])
            up = it.get("up", i % 2 == 0)
            lvl = 0.62 * it.get("level", 1 + (i // 2) % 2)   # two heights on each side, so neighbours don't collide
            yl = ya + lvl if up else ya - lvl - 0.18
            if it.get("end"):
                mark = Rectangle(width=max(X(it["end"]) - X(it["start"]), 0.05), height=0.22, fill_color=col,
                                 fill_opacity=0.95, stroke_color="#1A0F0A", stroke_width=1)
                mark.move_to([(X(it["start"]) + X(it["end"])) / 2, ya, 0])
                xa = X(it["start"]) + min(0.25, mark.width / 2)
            else:
                from manim import Dot
                mark = Dot([X(it["start"]), ya, 0], radius=0.08, color=col)
                xa = X(it["start"])
            stem = Line([xa, ya + (0.12 if up else -0.36), 0], [xa, yl + (-0.18 if up else 0.18), 0],
                        stroke_color=col, stroke_width=1.2)
            lab = VGroup(_t(it["label"], 17, INK, font=UI["serif_font"], weight="BOLD"))
            if it.get("sub"):
                lab.add(_t(it["sub"], 13, MUTED, slant="ITALIC"))
            lab.arrange(DOWN, buff=0.05, aligned_edge=LEFT)
            right = it.get("align") == "right"
            lab.arrange(DOWN, buff=0.05, aligned_edge=RIGHT if right else LEFT)
            lab.move_to([xa + (0.05 if right else -0.05), yl + (lab.height / 2 - 0.1 if up else -lab.height / 2 + 0.1),
                         0], aligned_edge=RIGHT if right else LEFT)
            lim = config.frame_width / 2 - 0.4
            if lab.get_right()[0] > lim:
                lab.shift(LEFT * (lab.get_right()[0] - lim))
            if lab.get_left()[0] < -lim:
                lab.shift(RIGHT * (-lim - lab.get_left()[0]))
            self.items.append(VGroup(mark, stem, lab))

    def intro(self):
        return FadeIn(self, run_time=0.7)

    def item(self, i):
        g = self.items[i]
        g.set_z_index(self.z_index + (1 if isinstance(g[0], Rectangle) else 2))  # pins above spans
        mark, stem, lab = g
        anims = [GrowFromEdge(mark, LEFT) if isinstance(mark, Rectangle) else FadeIn(mark, scale=1.6),
                 Create(stem), FadeIn(lab, shift=0.08 * (UP if stem.get_end()[1] > stem.get_start()[1] else DOWN))]
        self.animated += [a.mobject for a in anims]
        return anims


__all__ = ["TributeChart", "ForcesChart", "RevenueChart", "GroupedBars", "LineChart", "TimelineStrip", "panel",
           "header", "Create"]
