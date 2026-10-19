"""On-map pins (video/style/KG-STUDY.md §4 item 5): ribbon event banners with a date ribbon, icon roundels,
keyword callouts, a smoke burst for battle sites, and the Seg mixin that puts them (and kgmap's full-coverage
style) on a map.

    class Seg(pins.SegPins, kg.MapScene): ...   # in a film's scene file: the mixin before the base

Drawing functions build mobjects in screen units around ORIGIN; the SegPins methods pin them to lon/lat (constant
screen size), tag them with their layer and play their entrance. Colours: palette.yaml `pins`.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, Animation, Circle, Create, Dot, Ellipse, FadeIn, Group, Line,
                   Polygon,
                   Rectangle, Restore, RoundedRectangle, Text, VGroup, VMobject, rate_functions)

from . import env, kg, kgmap
from .kg import PAL, UI

PIN = PAL["pins"]


# ----------------------------------------------------------------------------------------------- icons
# Each icon is drawn in a [-1, 1] box in the icon colour (details cut in the disc colour) and scaled by roundel().
def _poly(pts, color=None, **kw) -> Polygon:
    return Polygon(*[(x, y, 0) for x, y in pts], fill_color=color or PIN["icon"], fill_opacity=1, stroke_width=0,
                   **kw)


def _sword() -> VGroup:
    blade = _poly([(-0.32, 0.07), (0.88, 0.07), (1.08, 0.0), (0.88, -0.07), (-0.32, -0.07)])
    fuller = Line((-0.25, 0, 0), (0.8, 0, 0), stroke_color=PIN["disc"], stroke_width=1.2)
    guard = RoundedRectangle(corner_radius=0.03, width=0.1, height=0.5, fill_color=PIN["icon"], fill_opacity=1,
                             stroke_width=0).move_to((-0.37, 0, 0))
    grip = Rectangle(width=0.32, height=0.09, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (-0.58, 0, 0))
    pommel = Circle(radius=0.08, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to((-0.78, 0, 0))
    return VGroup(blade, fuller, guard, grip, pommel).shift(-0.15 * RIGHT)


def icon_battle() -> VGroup:
    return VGroup(_sword().rotate(np.pi / 4, about_point=ORIGIN), _sword().rotate(3 * np.pi / 4, about_point=ORIGIN))


def _cannon() -> VGroup:
    barrel = _poly([(-0.85, 0.17), (0.82, 0.11), (0.82, -0.11), (-0.85, -0.17)])
    muzzle = Rectangle(width=0.1, height=0.3, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (0.84, 0, 0))
    band = Rectangle(width=0.06, height=0.38, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (-0.55, 0, 0))
    knob = Circle(radius=0.1, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to((-0.95, 0, 0))
    bore = Dot((0.84, 0, 0), radius=0.045, color=PIN["disc"])
    return VGroup(barrel, muzzle, band, knob, bore)


def icon_war() -> VGroup:
    a = _cannon().rotate(np.radians(32), about_point=ORIGIN).shift(0.15 * UP)
    b = _cannon().rotate(np.radians(148), about_point=ORIGIN).shift(0.15 * UP)
    balls = VGroup(*[Circle(radius=0.11, fill_color=PIN["icon"], fill_opacity=1, stroke_color=PIN["disc"],
                            stroke_width=1).move_to(p) for p in ((-0.12, -0.72, 0), (0.12, -0.72, 0),
                                                                  (0.0, -0.53, 0))])
    return VGroup(a, b, balls)


def icon_treaty() -> VGroup:
    """A quill over a scroll's edge."""
    t = np.linspace(0, 1, 30)
    spine = np.column_stack([-0.55 + 1.25 * t, -0.65 + 1.45 * t ** 0.9])
    tang = np.gradient(spine, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    nrm = np.column_stack([-tang[:, 1], tang[:, 0]])
    wl = 0.30 * np.sin(np.pi * t ** 0.75) * (t > 0.12)
    wr = 0.16 * np.sin(np.pi * t ** 0.75) * (t > 0.12)
    feather = _poly(list(spine + nrm * wl[:, None]) + list((spine - nrm * wr[:, None])[::-1]))
    shaft = VMobject(stroke_color=PIN["disc"], stroke_width=1.4).set_points_smoothly(
        [(x, y, 0) for x, y in spine[4:]])
    nib = _poly([(-0.55, -0.65), (-0.66, -0.88), (-0.5, -0.7)])
    scroll = VGroup(RoundedRectangle(corner_radius=0.08, width=1.5, height=0.2, fill_color=PIN["icon"],
                                     fill_opacity=1, stroke_width=0).move_to((0.05, -0.85, 0)))
    return VGroup(scroll, feather, shaft, nib)


def icon_alliance() -> VGroup:
    """Two linked rings (the bond of an alliance): ring b is redrawn over ring a at one crossing."""
    a = Circle(radius=0.42, stroke_color=PIN["icon"], stroke_width=5).shift(0.27 * LEFT)
    b = Circle(radius=0.42, stroke_color=PIN["icon"], stroke_width=5).shift(0.27 * RIGHT)
    under = VMobject().pointwise_become_partial(b, 0.31, 0.42).set_stroke(PIN["disc"], 10)
    over = VMobject().pointwise_become_partial(b, 0.31, 0.42).set_stroke(PIN["icon"], 5)
    return VGroup(a, b, under, over).rotate(np.radians(20))


def icon_revenue() -> VGroup:
    """A stack of coins."""
    g = VGroup()
    for i in range(4):
        y = -0.55 + 0.24 * i
        side = Rectangle(width=1.1, height=0.18, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
            (0, y - 0.09, 0))
        top = Ellipse(width=1.1, height=0.36, fill_color=PIN["icon"], fill_opacity=1, stroke_color=PIN["disc"],
                      stroke_width=1.2).move_to((0, y, 0))
        bot = Ellipse(width=1.1, height=0.36, fill_color=PIN["icon"], fill_opacity=1, stroke_color=PIN["disc"],
                      stroke_width=1.2).move_to((0, y - 0.18, 0))
        g.add(bot, side, top)
    return g.shift(0.1 * DOWN)


def icon_school() -> VGroup:
    """An open book."""
    lp = _poly([(-0.95, 0.42), (-0.04, 0.28), (-0.04, -0.6), (-0.95, -0.42)])
    rp = _poly([(0.95, 0.42), (0.04, 0.28), (0.04, -0.6), (0.95, -0.42)])
    lines = VGroup(*[Line((-0.8, 0.22 - 0.2 * i, 0), (-0.18, 0.12 - 0.2 * i, 0)) for i in range(3)],
                   *[Line((0.8, 0.22 - 0.2 * i, 0), (0.18, 0.12 - 0.2 * i, 0)) for i in range(3)])
    lines.set_stroke(PIN["disc"], 1.3)
    return VGroup(lp, rp, lines)


def icon_fort() -> VGroup:
    body = _poly([(-0.6, -0.75), (-0.6, 0.35), (0.6, 0.35), (0.6, -0.75)])
    merlons = VGroup(*[Rectangle(width=0.26, height=0.26, fill_color=PIN["icon"], fill_opacity=1,
                                 stroke_width=0).move_to((x, 0.48, 0)) for x in (-0.47, 0, 0.47)])
    door = VGroup(Rectangle(width=0.32, height=0.3, fill_color=PIN["disc"], fill_opacity=1, stroke_width=0).move_to(
        (0, -0.6, 0)), Circle(radius=0.16, fill_color=PIN["disc"], fill_opacity=1, stroke_width=0).move_to(
        (0, -0.45, 0)))
    return VGroup(body, merlons, door)


def icon_crown() -> VGroup:
    """A crown (a ruler's emblem)."""
    body = _poly([(-0.75, -0.45), (-0.85, 0.35), (-0.45, 0.0), (0.0, 0.55), (0.45, 0.0), (0.85, 0.35),
                  (0.75, -0.45)])
    base = Rectangle(width=1.5, height=0.22, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (0, -0.6, 0))
    gems = VGroup(*[Circle(radius=0.09, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(q)
                    for q in ((-0.85, 0.45, 0), (0.0, 0.67, 0), (0.85, 0.45, 0))])
    band = VGroup(*[Dot((x, -0.6, 0), radius=0.05, color=PIN["disc"]) for x in (-0.45, 0, 0.45)])
    return VGroup(body, base, gems, band).shift(0.05 * UP)


def icon_rail() -> VGroup:
    """A railway track in perspective: two rails and sleepers (film 4)."""
    rails = VGroup(Line((-0.55, -0.8, 0), (-0.12, 0.8, 0)), Line((0.55, -0.8, 0), (0.12, 0.8, 0)))
    rails.set_stroke(PIN["icon"], 5)
    ties = VGroup(*[Line((-0.62 + 0.11 * k, -0.62 + 0.3 * k, 0), (0.62 - 0.11 * k, -0.62 + 0.3 * k, 0))
                    for k in range(5)]).set_stroke(PIN["icon"], 3)
    return VGroup(ties, rails)


def icon_factory() -> VGroup:
    """A mill: a saw-tooth roof and a chimney (film 4)."""
    body = _poly([(-0.85, -0.7), (-0.85, 0.0), (-0.45, 0.3), (-0.45, 0.0), (-0.05, 0.3), (-0.05, 0.0), (0.35, 0.3),
                  (0.35, -0.7)])
    stack = Rectangle(width=0.26, height=1.35, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (0.62, -0.03, 0))
    smoke = VGroup(*[Circle(radius=r, fill_color=PIN["icon"], fill_opacity=0.8, stroke_width=0).move_to(q)
                     for r, q in ((0.1, (0.72, 0.78, 0)), (0.13, (0.88, 0.9, 0)))])
    wins = VGroup(*[Rectangle(width=0.18, height=0.18, fill_color=PIN["disc"], fill_opacity=1,
                              stroke_width=0).move_to((x, -0.3, 0)) for x in (-0.6, -0.25, 0.1)])
    return VGroup(body, stack, smoke, wins)


def icon_law() -> VGroup:
    """Scales of justice (a law, a proclamation's effect; film 4)."""
    post = Rectangle(width=0.1, height=1.3, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (0, -0.05, 0))
    beam = Rectangle(width=1.5, height=0.09, fill_color=PIN["icon"], fill_opacity=1, stroke_width=0).move_to(
        (0, 0.55, 0))
    base = _poly([(-0.4, -0.8), (0.4, -0.8), (0.15, -0.62), (-0.15, -0.62)])
    pans = VGroup()
    for x in (-0.68, 0.68):
        pans.add(Line((x, 0.55, 0), (x - 0.22, 0.0, 0)).set_stroke(PIN["icon"], 2),
                 Line((x, 0.55, 0), (x + 0.22, 0.0, 0)).set_stroke(PIN["icon"], 2),
                 _poly([(x - 0.3, 0.0), (x + 0.3, 0.0), (x + 0.18, -0.14), (x - 0.18, -0.14)]))
    return VGroup(post, beam, base, pans)


ICONS = {"crown": icon_crown, "battle": icon_battle, "war": icon_war, "treaty": icon_treaty, "alliance": icon_alliance,
         "revenue": icon_revenue, "school": icon_school, "fort": icon_fort, "rail": icon_rail,
         "factory": icon_factory, "law": icon_law}


def roundel(icon: str, r: float = 0.3) -> VGroup:
    """A gold-ringed dark disc with an icon (ICONS)."""
    shadow = Circle(radius=r, fill_color="#000000", fill_opacity=0.4, stroke_width=0).shift([0.03, -0.035, 0])
    ring = Circle(radius=r, fill_color=PIN["ring"], fill_opacity=1, stroke_color=PIN["ring_dark"], stroke_width=1.5)
    disc = Circle(radius=r * 0.8, fill_color=PIN["disc"], fill_opacity=1, stroke_color=PIN["ring_dark"],
                  stroke_width=1.5)
    ic = ICONS[icon]()
    ic.scale(r * 0.52).move_to(disc.get_center())
    g = VGroup(shadow, ring, disc, ic)
    g.anchor = ring
    return g


# ----------------------------------------------------------------------------------------------- ribbons
def ribbon(text: str, size: float = 28, color: str | None = None, fg: str | None = None, tails: str = "both",
           pad: float = 0.32, font: str | None = None, inner: bool = True) -> VGroup:
    """A ribbon plate: a band with serif capitals, folded swallowtail ends behind it. tails: both|left|right|none."""
    color, fg = color or PIN["ribbon"], fg or PIN["ribbon_text"]
    dark = kgmap.shade(color, 0.35)
    t = Text(text.upper(), font=font or UI["title_font"], font_size=size, color=fg, weight="BOLD")
    w, h = t.width + 2 * pad, t.height + 0.24
    band = Rectangle(width=w, height=h, fill_color=color, fill_opacity=1, stroke_color=dark, stroke_width=1.2)
    parts = [Rectangle(width=w, height=h, fill_color="#000000", fill_opacity=0.35, stroke_width=0).shift(
        [0.035, -0.045, 0])]
    tl, dy, notch = h * 0.65, h * 0.2, h * 0.28
    for sgn, key in ((-1, "left"), (1, "right")):
        if tails not in ("both", key):
            continue
        x_in, x_out = sgn * (w / 2 - 0.06), sgn * (w / 2 + tl)
        top, bot = h / 2 - dy, -h / 2 - dy
        parts.append(_poly([(x_in, top), (x_out, top), (x_out - sgn * notch, (top + bot) / 2), (x_out, bot),
                            (x_in, bot)], dark))
        parts.append(_poly([(sgn * w / 2, -h / 2), (sgn * (w / 2 - 0.06), -h / 2 - dy), (sgn * w / 2, -h / 2 - dy)],
                           kgmap.shade(color, 0.6)))
    parts.append(band)
    if inner:
        parts.append(Rectangle(width=w - 0.1, height=h - 0.1, stroke_color=fg, stroke_width=1.0,
                               stroke_opacity=0.55, fill_opacity=0))
    t.move_to(band)
    parts.append(t)
    g = VGroup(*parts)
    g.band = band
    return g


def date_ribbon(text: str, size: float = 17) -> VGroup:
    return ribbon(text, size, color=PIN["date_bg"], fg=PIN["date_text"], tails="none", pad=0.2,
                  font=UI["serif_font"], inner=False)


def banner(title: str, date: str | None = None, icon: str | None = None, size: float = 28,
           at: str = "above") -> VGroup:
    """Event banner: a red ribbon plate, a small cream date ribbon under it, an icon roundel on top (optional).
    Parts: .main (ribbon), .date, .icon. Anchor (what sits on the place): the bottom centre of the stack when the
    banner is `at` "above" the place, the top centre for "below" (near the top of the frame), the middle for
    "center"."""
    main = ribbon(title, size)
    parts = [main]
    d = ic = None
    if date:
        d = date_ribbon(date)
        d.next_to(main.band, DOWN, buff=-0.04)
        parts.insert(0, d)
    if icon:
        ic = roundel(icon, r=main.band.height * 0.85)
        ic.next_to(main.band, UP, buff=-main.band.height * 0.35)
        parts.append(ic)
    g = VGroup(*parts)
    g.main, g.date, g.icon = main, d, ic
    spot = {"above": g.get_bottom() + 0.12 * DOWN, "below": g.get_top() + 0.12 * UP, "center": g.get_center()}[at]
    g.anchor = Dot(spot, radius=0.001, fill_opacity=0)
    g.add(g.anchor)
    return g


def callout(text: str, icon: str, size: float = 22) -> VGroup:
    """Keyword callout: an icon roundel overlapping the left end of a short red ribbon. Anchor: the roundel."""
    rb = ribbon(text, size, tails="right", pad=0.25)
    ic = roundel(icon, r=rb.band.height * 0.78)
    rb.next_to(ic, RIGHT, buff=-ic.width * 0.25)
    g = VGroup(rb, ic)
    g.main, g.icon = rb, ic
    g.anchor = ic.anchor
    return g


def unfurl(b: VGroup, rt: float = 0.8):
    """Entrance for a banner or callout: the ribbon unrolls from its centre, the roundel pops, the date fades in.
    Plays Restore on the whole pin (so no part is left on screen on its own)."""
    b.save_state()
    c = b.main.band.get_center()
    b.main.stretch(0.03, 0, about_point=c)
    if getattr(b, "icon", None) is not None:
        b.icon.scale(0.05)
    if getattr(b, "date", None) is not None:
        b.date.set_opacity(0)
    return Restore(b, run_time=rt, rate_func=rate_functions.ease_out_back)


# ----------------------------------------------------------------------------------------------- medallions
PORTRAITS = env.KV_HOME / "assets" / "portraits"


def registry() -> dict:
    """The portrait registry (STYLE.md, "Portraits"): KV_HOME/assets/portraits/portraits.yaml, a mapping of id ->
    entry (optionally under `people:`) or a list of entries with `id`. An entry's `files` maps an age key ("1790",
    "young", "default"...) to an image path (relative to the portraits folder; `file` for just one); `ai: false`
    marks a period original. Only approved faces belong there. Empty if the registry isn't made yet."""
    f = PORTRAITS / "portraits.yaml"
    if not f.exists():
        return {}
    d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    d = d.get("people", d) if isinstance(d, dict) else d
    return {e["id"]: e for e in d} if isinstance(d, list) else d


def portrait_file(pid: str, age: str | None = None):
    """(image path, entry) for a registry id at an age (default: the entry's first file), or None."""
    e = registry().get(pid)
    if not e:
        return None
    files = e.get("files") or ({"default": e["file"]} if e.get("file") else {})
    if not files:
        return None
    rel = (files.get(str(age)) if age is not None else None) or next(iter(files.values()))
    path = Path(rel) if Path(rel).is_absolute() else PORTRAITS / rel
    return (path, e) if path.exists() else None


def _disc_image(src: Path, px: int = 320, sepia: bool = True) -> Path:
    """A round crop of a portrait (square, weighted to the top where the face is), toned sepia for the house
    engraving look; cached in KV_HOME/renders/_medallions."""
    from PIL import Image, ImageDraw, ImageOps
    out = env.RENDERS / "_medallions" / f"{src.stem}-{px}{'-s' if sepia else ''}.png"
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    im = Image.open(src).convert("RGB")
    w, h = im.size
    side = min(w, h)
    top = int((h - side) * 0.15)
    im = im.crop(((w - side) // 2, top, (w - side) // 2 + side, top + side)).resize((px, px), Image.LANCZOS)
    if sepia:
        im = ImageOps.colorize(ImageOps.grayscale(im), black="#2A1C10", white="#F1E2C2", mid="#9A7A55")
    mask = Image.new("L", (px, px), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, px - 1, px - 1), fill=255)
    im = im.convert("RGBA")
    im.putalpha(mask)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def medallion(pid: str | None = None, name: str | None = None, emblem: str = "crown", age: str | None = None,
              r: float = 0.55, target: bool = False, sepia: bool = True) -> Group:
    """Portrait medallion: the registry face (by id, at an age) in a gold ring, with a name ribbon below. Falls back
    to an emblem medallion (ICONS key) when the id has no approved portrait yet, and is the emblem medallion for
    minor figures (pid None). `target`: a red crosshair over it. Attributes: .ai (an AI face: show the
    "AI illustration" label), .emblem (True when no face was used)."""
    found = portrait_file(pid, age) if pid else None
    shadow = Circle(radius=r * 1.04, fill_color="#000000", fill_opacity=0.45, stroke_width=0).shift([0.04, -0.05, 0])
    ring = Circle(radius=r, fill_color=PIN["ring"], fill_opacity=1, stroke_color=PIN["ring_dark"], stroke_width=2)
    inner = Circle(radius=r * 0.86, fill_color=PIN["disc"], fill_opacity=1, stroke_color=PIN["ring_dark"],
                   stroke_width=1.5)
    parts = [shadow, ring, inner]
    ai = False
    if found:
        from manim import ImageMobject
        path, entry = found
        ai = entry.get("ai", True) is not False
        img = ImageMobject(str(_disc_image(path, sepia=sepia)))
        img.height = 2 * r * 0.84
        parts.append(img.move_to(inner.get_center()))
    else:
        parts.append(ICONS[emblem]().scale(r * 0.5).move_to(inner.get_center()))
        if pid:
            print(f"medallion: no approved portrait for {pid!r} in {PORTRAITS / 'portraits.yaml'}; emblem {emblem!r}")
    g = Group(*parts)
    if target:
        red = "#C8202A"
        c = ring.get_center()
        g.add(VGroup(Circle(radius=r * 1.18, stroke_color=red, stroke_width=4).move_to(c),
                     *[Line(c + d * r * 0.9, c + d * r * 1.45, stroke_color=red, stroke_width=4)
                       for d in (UP, DOWN, LEFT, RIGHT)]))
    if name:
        rb = ribbon(name, 18, pad=0.18)
        rb.next_to(ring, DOWN, buff=-r * 0.22)
        g.add(rb)
    g.anchor = ring
    g.ai, g.emblem = ai, not found
    return g


# ----------------------------------------------------------------------------------------------- smoke
class SmokeBurst(Animation):
    """A dark smoke burst at a battle site: a flash, puffs that bloom outward and drift, specks thrown out, then
    gone. Follows the World (lon/lat recomputed each frame). Play it, then remove the mobject (SegPins.smoke)."""

    def __init__(self, world, lon: float, lat: float, size: float = 1.0, seed: int = 0, n: int = 34, **kw):
        rng = np.random.default_rng(seed)
        self.world, self.lonlat, self.size = world, (lon, lat), size
        ang = rng.uniform(0, 2 * np.pi, n)
        self.dirs = np.column_stack([np.cos(ang), np.sin(ang) * 0.75, np.zeros(n)])
        self.dist = rng.uniform(0.15, 1.0, n) ** 0.7 * size
        self.r0 = rng.uniform(0.08, 0.16, n) * size
        self.r1 = rng.uniform(0.3, 0.6, n) * size
        self.delay = rng.uniform(0, 0.25, n)
        self.peak = rng.uniform(0.7, 0.95, n)
        cols = [PIN["smoke"], PIN["smoke_light"]]
        puffs = VGroup()
        for i in range(n):
            col = cols[i % 2]
            puffs.add(VGroup(*[Circle(radius=1, fill_color=col, fill_opacity=0, stroke_width=0) for _ in range(3)]))
        m = 26
        sa = rng.uniform(0, 2 * np.pi, m)
        self.sdirs = np.column_stack([np.cos(sa), np.sin(sa), np.zeros(m)])
        self.sdist = rng.uniform(0.7, 1.6, m) * size
        specks = VGroup(*[Circle(radius=rng.uniform(0.018, 0.04) * size, fill_color=PIN["smoke"], fill_opacity=0, stroke_width=0)
                          for _ in range(m)])
        flash = Circle(radius=1, fill_color=PIN["flash"], fill_opacity=0, stroke_width=0)
        self.puffs, self.specks, self.flash = puffs, specks, flash
        mob = VGroup(flash, puffs, specks)
        mob.kv_world = world
        kw.setdefault("run_time", 2.4)
        super().__init__(mob, rate_func=rate_functions.linear, suspend_mobject_updating=False, **kw)

    def interpolate_mobject(self, a: float) -> None:
        c = self.world.pt(*self.lonlat)
        f = min(1.0, a / 0.12)
        self.flash.set_width(2 * max(0.01, 0.4 * self.size * f)).move_to(c)
        self.flash.set_fill(opacity=0.85 * (1 - f) if a < 0.12 else 0)
        for i, p in enumerate(self.puffs):
            u = float(np.clip((a - self.delay[i]) / (1 - self.delay[i]), 0, 1))
            e = 1 - (1 - u) ** 2.4
            pos = c + self.dirs[i] * self.dist[i] * e + UP * 0.18 * self.size * u
            r = self.r0[i] + (self.r1[i] - self.r0[i]) * e
            op = self.peak[i] * min(1.0, u / 0.06) * (1 - u ** 1.6) ** 1.2 if u > 0 else 0.0  # holds, then thins
            for k, circ in enumerate(p):
                circ.set_width(2 * r * (1.0, 0.78, 0.55)[k]).move_to(pos)
                circ.set_fill(opacity=op * (0.3, 0.45, 0.65)[k])
        for i, s in enumerate(self.specks):
            u = float(np.clip(a / 0.6, 0, 1))
            s.move_to(c + self.sdirs[i] * self.sdist[i] * (1 - (1 - u) ** 3) + DOWN * 0.3 * self.size * u ** 2)
            s.set_fill(opacity=0.9 * (1 - u) if a > 0.03 else 0)


# ----------------------------------------------------------------------------------------------- Seg mixin
class SegPins:
    """Seg helpers for the full-coverage map style and the pins. Mix in before the film's base:
    `class Seg(pins.SegPins, kg.MapScene)` in a scene file whose Seg defines keep() and fade() (see
    .claude/skills/make-video/scene-patterns.md). Places are gazetteer names or (lon, lat)."""

    # ---- full-coverage map
    def kg_fills(self, w, year, **kw):
        """Muted fills, inner bands, border lines and islands for a year; faded in by the next cut_to / show()."""
        return self.keep(kgmap.fills(w, year, **kw).set_z_index(1))

    def swap_fills(self, w, old, year, rt=1.2, **kw):
        new = self.kg_fills(w, year, **kw)
        fades, ids = self._outs([old])
        self.play(*fades, FadeIn(new), run_time=rt)
        self._purge(ids)
        old.clear_updaters()
        self.ov.remove(old)
        return new

    def polity(self, w, text, geom=None, waypoints=None, **kw):
        """Curved polity name: along a territory (geom, e.g. kgmap.realm_geom(1789, 'mysore')) or, for a neighbour
        with no sourced border, along waypoints you choose (label only)."""
        return self.keep(kgmap.curved_label(w, text, geom, waypoints, **kw).set_z_index(3))

    def ports(self, w, year, names=None, sides=None):
        g = kgmap.ports(w, year, names, sides).set_z_index(4)
        return self.keep(g)

    def town(self, w, name, lonlat=None, side=RIGHT, size=13):
        return self.keep(kgmap.town(w, name, lonlat, side, size).set_z_index(4))

    def sea(self, w, text, lonlat, size=26, angle=0.0):
        return self.keep(kgmap.sea_name(w, text, lonlat, size, angle).set_z_index(2))

    def hatch(self, w, geom, fac, rt=1.5, **kw):
        """Hatch a territory in a faction's colour (occupation, a sphere, a vassal); draws it in now if rt."""
        h = self.keep(kgmap.hatch(w, geom, kg.faction(fac)["color"], **kw).set_z_index(2))
        if rt:
            self.play(Create(h, lag_ratio=0.03), run_time=rt, rate_func=rate_functions.linear)
        return h

    # ---- pins
    def _pin(self, m, w, lonlat, z):
        return self.keep(kg.pin(m, w, *kgmap.ll(lonlat)).set_z_index(z))

    def banner(self, w, title, date, lonlat, icon=None, size=28, at="above", show=True, rt=0.8):
        """Event banner pinned above (or `at` below / center) a place."""
        b = self._pin(banner(title, date, icon, size, at), w, lonlat, 9)
        if show:
            self.play(unfurl(b, rt))
        return b

    def callout(self, w, text, icon, lonlat, size=22, show=True, rt=0.6):
        c = self._pin(callout(text, icon, size), w, lonlat, 8)
        if show:
            self.play(unfurl(c, rt))
        return c

    def roundel(self, w, icon, lonlat, r=0.3, show=True, rt=0.4):
        m = self._pin(roundel(icon, r), w, lonlat, 8)
        if show:
            from manim import GrowFromCenter
            self.play(GrowFromCenter(m), run_time=rt)
        return m

    def medallion(self, w, pid, lonlat, name=None, emblem="crown", age=None, r=0.55, target=False, show=True,
                  rt=0.6):
        """Portrait medallion pinned on a ruler's territory: the registry face for `pid`, an emblem until one is
        approved (pid None for a minor figure). An AI face brings up the "AI illustration" label while it is on
        screen."""
        from manim import GrowFromCenter
        m = self._pin(medallion(pid, name, emblem, age, r, target), w, lonlat, 9)
        if show:
            self.play(GrowFromCenter(m), *self._ai_sync(extra=[m]), run_time=rt)
        return m

    def _ai_sync(self, extra=(), gone=()) -> list:
        """Animations for the "AI illustration" label: on while a painting is on top or an AI portrait is up."""
        if not hasattr(self, "ai"):
            return []
        live = [m for m in list(self.mobjects) + list(extra) if getattr(m, "ai", False) is True and m not in gone]
        top = next((l for l in reversed(self.worlds) if l.opacity.get_value() > 0.5), None)
        return self._ai(bool(live) or isinstance(top, kg.Still))

    def fade(self, *ms, rt=0.6):
        """Seg.fade, also taking the "AI illustration" label away with the last AI portrait."""
        fades, ids = self._outs(ms)
        self.play(*fades, *self._ai_sync(gone=ms), run_time=rt)
        self._purge(ids)
        for m in ms:
            m.clear_updaters()
            if m in self.ov:
                self.ov.remove(m)

    def smoke(self, w, lonlat, size=1.0, rt=2.4, seed=0, extra=()):
        """Smoke burst at a battle site (plays now; gone at the end). `extra` animations play alongside."""
        sb = SmokeBurst(w, *kgmap.ll(lonlat), size=size, seed=seed, run_time=rt)
        sb.mobject.set_z_index(8)
        self.play(sb, *extra)
        self.remove(sb.mobject)
