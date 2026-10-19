"""Manim building blocks for war-map videos: basemap world, unit blocks, self-drawing arrows, labels, cards.

Design (see video/style/STYLE.md):
* Everything on the map lives in a World (a Group around the basemap image). Zooms and pans move the World,
  so on-screen UI (date card, alternate-history tag) stays fixed without camera tricks.
* Positions are given as (lon, lat). World.pt() turns them into the CURRENT scene position, so anything
  redrawn every frame (arrows) stays glued to the terrain during zooms.
* Speed: manim's Cairo renderer resamples bitmaps slowly (0.4-0.7 s per frame for a 4K-6K map). So the World
  holds an invisible proxy rectangle, not the image. A MapScene logs the proxy's position every frame
  (the "map track"); manim renders only the vector overlay, with transparency; pipeline/mapcam.py draws the
  terrain from the track and finalize.py composites the two.
"""
from __future__ import annotations

from pathlib import Path

import manimpango
import numpy as np
import yaml
import json
import os

from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, UL, UR, Circle, Group, Line, Polygon, Rectangle, RoundedRectangle, Square,
                   Scene, Text, VGroup, VMobject, ValueTracker, always_redraw, config, rate_functions)

from . import env
from .geo import MapFrame

PAL = yaml.safe_load((env.VIDEO / "style" / "palette.yaml").read_text(encoding="utf-8"))
UI = PAL["ui"]
SCENE_W = 16.0  # basemap width in scene units (frame is 14.22 wide, so the map slightly overfills)


def setup(width: int = 1920, height: int = 1080, fps: int = 30) -> None:
    """Render settings and fonts. Call at import time of a scene module. Render with --transparent:
    the overlay is a .mov (qtrle, lossless RGBA) composited over the map track by finalize.py."""
    if os.environ.get("KV_RES"):  # quick previews: KV_RES=960x540 KV_FPS=15
        width, height = (int(x) for x in os.environ["KV_RES"].split("x"))
        fps = int(os.environ.get("KV_FPS", fps))
    config.pixel_width, config.pixel_height, config.frame_rate = width, height, fps
    _share_text_cache()
    for f in (env.KV_HOME / "assets" / "fonts").glob("*.ttf"):
        manimpango.register_font(str(f))


TEXT_CACHE = env.KV_HOME / "cache" / "texts"


def _share_text_cache() -> None:
    """One text cache for every scene and film. With the house fonts registered, Pango takes 3-6 s and about 230 MB
    for each NEW Text on this machine (measured 2026-10-19); a cached Text (an SVG keyed by text, font and size, not
    by resolution) loads in milliseconds. Manim writes and deletes a temporary copy next to each cached SVG, so
    parallel renders can't share one folder: each render's own text folder is seeded from KV_HOME/cache/texts, and
    the Texts it made are copied back when it exits."""
    import atexit
    import shutil
    local = Path(config.get_dir("text_dir"))
    local.mkdir(parents=True, exist_ok=True)
    TEXT_CACHE.mkdir(parents=True, exist_ok=True)
    have = {p.name for p in local.glob("*.svg")}
    for p in TEXT_CACHE.glob("*.svg"):
        if p.name not in have:
            shutil.copy2(p, local / p.name)

    def save():
        known = {p.name for p in TEXT_CACHE.glob("*.svg")}
        for p in local.glob("*.svg"):
            if p.name not in known and not p.stem.endswith("_") and p.stat().st_size > 0:
                tmp = TEXT_CACHE / (p.name + f".{os.getpid()}.tmp")
                shutil.copy2(p, tmp)
                os.replace(tmp, TEXT_CACHE / p.name)
    atexit.register(save)


def faction(key: str) -> dict:
    return PAL["factions"][key]


# ----------------------------------------------------------------------------------------------- world
class Layer(Group):
    """A picture layer drawn by mapcam.py from the track: an invisible proxy rectangle the size of the picture.
    Move/scale the Layer (or a World) and the picture follows; opacity 0-1 cross-fades it over the layers below."""
    z_next = 0

    def __init__(self, png: Path, width: float, height: float, **kw):
        super().__init__(**kw)
        self.basemap = str(png)
        self.image = Rectangle(width=width, height=height, stroke_width=0, fill_opacity=0)
        self.opacity = ValueTracker(0.0)  # 0 = invisible (black if nothing is below); animate with show()
        Layer.z_next += 1
        self.z = Layer.z_next  # later layers draw on top
        self.add(self.image)

    def show(self, value: float = 1.0):
        return self.opacity.animate.set_value(value)

    def state(self) -> dict:
        c = self.image.get_center()
        return {"cx": float(c[0]), "cy": float(c[1]), "w": float(self.image.width), "opacity":
                float(self.opacity.get_value()), "basemap": self.basemap, "z": self.z}


class Still(Layer):
    """A painting shown full-frame (cover), drawn by mapcam.py. drift() adds a slow push-in (Ken Burns)."""

    def __init__(self, png: Path, cover: float = 1.0, **kw):
        from PIL import Image
        with Image.open(png) as im:
            w, h = im.size
        fw, fh = config.frame_width, config.frame_height
        k = max(fw / w, fh / h) * cover
        super().__init__(png, w * k, h * k, **kw)

    def drift(self, rate: float = 0.012, pan=(0.0, 0.0)):
        """Updater: scale up by `rate` per second about the frame centre and pan by `pan` units per second."""
        def upd(m, dt):
            m.scale(1 + rate * dt, about_point=ORIGIN)
            m.shift(np.array([pan[0] * dt, pan[1] * dt, 0.0]))
        self.add_updater(upd)
        return self


class World(Layer):
    def __init__(self, basemap_png: Path, **kw):
        frame = MapFrame.load(Path(basemap_png).with_suffix(".json"))
        super().__init__(basemap_png, SCENE_W, SCENE_W * frame.height / frame.width, **kw)
        self.frame = frame  # the terrain itself is drawn by mapcam.py

    def pt(self, lon: float, lat: float) -> np.ndarray:
        """Current scene position of lon/lat (follows zooms and pans of the World)."""
        x, y, _ = self.frame.to_scene(lon, lat, SCENE_W)
        w, h = self.image.width, self.image.height
        c = self.image.get_center()
        return c + np.array([x / SCENE_W * w, y / (SCENE_W * self.frame.height / self.frame.width) * h, 0.0])

    def scale_now(self) -> float:
        return self.image.width / SCENE_W

    def focus(self, lon: float, lat: float, zoom: float):
        """Animation: put lon/lat at the screen centre with the map zoomed `zoom` times (relative to 1 = full)."""
        k = zoom / self.scale_now()
        target = self.pt(lon, lat)
        return self.animate.scale(k, about_point=target).shift(ORIGIN - target)

    def zoom_for(self, km: float) -> float:
        """Zoom at which the frame shows `km` kilometres from top to bottom."""
        frame_km = (self.frame.y1 - self.frame.y0) / 1000
        return frame_km * config.frame_height / (SCENE_W * self.frame.height / self.frame.width) / km

    def view(self, lon: float, lat: float, km: float):
        """Animation: centre lon/lat with `km` kilometres of map from the top of the frame to the bottom."""
        return self.focus(lon, lat, self.zoom_for(km))

    def set_view(self, lon: float, lat: float, km: float) -> "World":
        k = self.zoom_for(km) / self.scale_now()
        target = self.pt(lon, lat)
        self.scale(k, about_point=target).shift(ORIGIN - target)
        return self


class MapScene(Scene):
    """Scene that logs each World's state per frame to $KV_TRACK (JSON) for mapcam.py."""

    def setup(self):
        self.worlds: list[World] = []
        self._track: dict[int, list[dict]] = {}

    def add_world(self, world: Layer) -> Layer:
        self.worlds.append(world)
        self.add(world)
        return world

    add_layer = add_world

    def remove_layer(self, layer: Layer) -> None:
        """Stop drawing a layer (call once it has faded out) and drop it from the scene."""
        layer.clear_updaters()
        if layer in self.worlds:
            self.worlds.remove(layer)
        self.remove(layer)
        self._log()

    def _log(self) -> None:
        f = round(self.renderer.time * config.frame_rate)
        self._track[f] = [w.state() for w in self.worlds if w.opacity.get_value() > 0.001]

    def update_mobjects(self, dt: float) -> None:
        super().update_mobjects(dt)
        self._log()

    def tear_down(self):
        super().tear_down()
        n = round(self.renderer.time * config.frame_rate)
        self._track[n] = [w.state() for w in self.worlds if w.opacity.get_value() > 0.001]
        out = os.environ.get("KV_TRACK")
        if out:
            Path(out).write_text(json.dumps({"fps": config.frame_rate, "frames": n, "scene_w": SCENE_W,
                                             "frame_w": config.frame_width, "frame_h": config.frame_height,
                                             "track": {str(k): v for k, v in sorted(self._track.items())}}))


# ----------------------------------------------------------------------------------------------- labels
def halo_text(text: str, font: str, size: float, color: str, halo: str | None = None, halo_w: float = 5,
              spacing: float | None = None, slant: str = "NORMAL", weight: str = "NORMAL") -> VGroup:
    t = Text(text, font=font, font_size=size, color=color, slant=slant, weight=weight,
             **({"line_spacing": spacing} if spacing else {}))
    if halo:
        t.set_stroke(color=halo, width=halo_w, background=True)
        from manim.constants import LineJointType
        for m in t.family_members_with_points():
            m.joint_type = LineJointType.ROUND  # mitred joins spike on the points of V, A, N in Cinzel
    return t


def ink(color: str, k: float = 0.45) -> str:
    """A faction colour darkened toward black, for text on parchment (label contrast)."""
    c = color.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return "#{:02X}{:02X}{:02X}".format(*(round(x * (1 - k)) for x in (r, g, b)))


def region_label(text: str, size: float = 30, color: str | None = None) -> VGroup:
    """Polity / region name: spaced Cinzel capitals with a parchment halo."""
    spaced = " ".join(text.upper())
    return halo_text(spaced, UI["title_font"], size, ink(color, 0.3) if color else PAL["map"]["label_land"],
                     PAL["map"]["label_halo"], 5)


def sea_label(text: str, size: float = 26) -> VGroup:
    return halo_text(" ".join(text), UI["serif_font"], size, PAL["map"]["label_sea"], slant="ITALIC")


def place(name: str, size: float = 22, dot: float = 0.05, side=RIGHT) -> VGroup:
    d = Circle(radius=dot, color="#2B241C", fill_opacity=1, stroke_width=1.5).set_stroke("#F2EBDD")
    t = halo_text(name, UI["serif_font"], size, "#2B241C", PAL["map"]["label_halo"], 4)
    t.next_to(d, side, buff=0.2)  # room for an event marker ring on the dot
    g = VGroup(d, t)
    g.anchor = d  # position the group by its dot
    return g


def put(m, world: World, lon: float, lat: float):
    """Move a mobject (or a place() group by its dot) to lon/lat."""
    anchor = getattr(m, "anchor", m)
    m.shift(world.pt(lon, lat) - anchor.get_center())
    return m


# ----------------------------------------------------------------------------------------------- units
def unit_block(fac: str, kind: str = "infantry", strength: str | None = None, name: str | None = None,
               w: float = 0.62, h: float = 0.40) -> VGroup:
    """A Kings-and-Generals-style unit: faction block, white edge, drop shadow, NATO-like branch symbol."""
    f = faction(fac)
    shadow = Rectangle(width=w, height=h, fill_color=UI["shadow"], fill_opacity=0.45, stroke_width=0).shift(
        0.05 * RIGHT + 0.05 * DOWN)
    body = Rectangle(width=w, height=h, fill_color=f["color"], fill_opacity=1, stroke_color="#FFFFFF",
                     stroke_width=2.5)
    sym_c, sw = f["text"], 2.2
    inset = 0.07
    tl, tr = body.get_corner(UL) + [inset, -inset, 0], body.get_corner(UR) + [-inset, -inset, 0]
    bl, br = tl + [0, -(h - 2 * inset), 0], tr + [0, -(h - 2 * inset), 0]
    if kind == "infantry":
        sym = VGroup(Line(tl, br), Line(tr, bl))
    elif kind == "cavalry":
        sym = VGroup(Line(bl, tr))
    elif kind == "artillery":
        sym = VGroup(Circle(radius=h * 0.16, fill_opacity=1, fill_color=sym_c, stroke_width=0))
    elif kind == "irregular":  # infantry symbol, dashed edge implied by a thinner cross
        sym = VGroup(Line(tl, br), Line(tr, bl)).set_stroke(width=1.4)
    elif kind == "naval":
        sym = VGroup(Line(bl + [0, 0.05, 0], br + [0, 0.05, 0]))
    else:
        sym = VGroup()
    sym.set_stroke(sym_c, width=sw if kind != "irregular" else 1.4)
    g = VGroup(shadow, body, sym)
    if strength:
        s = halo_text(strength, UI["sans_font"], 18, "#1E1A14", PAL["map"]["label_halo"], 4, weight="BOLD")
        s.next_to(body, DOWN, buff=0.06)
        g.add(s)
    if name:
        n = halo_text(name, UI["serif_font"], 18, "#1E1A14", PAL["map"]["label_halo"], 4, slant="ITALIC")
        n.next_to(body, UP, buff=0.06)
        g.add(n)
    g.anchor = body
    return g


# ----------------------------------------------------------------------------------------------- arrows
def _spline(pts: np.ndarray, n: int = 200) -> np.ndarray:
    """Centripetal-ish Catmull-Rom through the control points, resampled to n points evenly by length."""
    p = np.vstack([pts[0], pts, pts[-1]])
    seg = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        seg.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    c = np.vstack(seg + [pts[-1:]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    return np.column_stack([np.interp(s, d, c[:, k]) for k in range(3)])


def arrow_shape(path: np.ndarray, progress: float, w0: float, w1: float, head_w: float, head_l: float,
                color: str, outline: str = "#1E1A14") -> VMobject:
    """Tapered arrow body following `path` (N x 3, scene units) up to `progress` (0-1), with a head.
    The body ends exactly at the head's base, and the head points along the path there."""
    if progress <= 0.001:
        return VMobject()
    full = path
    D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(full, axis=0), axis=1))]
    total = D[-1] * progress
    hl = min(head_l, total * 0.6)

    def at(s):  # point at arc length s
        return np.array([np.interp(s, D, full[:, k]) for k in range(3)])

    base_s = total - hl
    n = max(2, int(60 * progress) + 2)
    ss = np.linspace(0, base_s, n)
    body = np.array([at(x) for x in ss])
    tip = at(total)
    tang = np.gradient(body, axis=0)
    tang[-1] = tip - body[-1]
    tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
    nrm = np.column_stack([-tang[:, 1], tang[:, 0], np.zeros(len(body))])
    # taper from w0 at the tail to w1 at the head, measured on the FINISHED arrow so it doesn't pulse
    frac = (ss / max(D[-1], 1e-9))[:, None]
    half = (w0 + (w1 - w0) * frac) / 2
    left, right = body + nrm * half, body - nrm * half
    hn = nrm[-1]
    base = body[-1]
    pts = list(left) + [base + hn * head_w / 2, tip, base - hn * head_w / 2] + list(right[::-1])
    return Polygon(*pts, fill_color=color, fill_opacity=0.92, stroke_color=outline, stroke_width=2.2)


class GrowingArrow:
    """An arrow along (lon, lat) waypoints that draws itself as `tracker` goes 0 -> 1 and follows the World."""

    def __init__(self, world: World, waypoints: list[tuple[float, float]], fac: str, width: float = 0.22,
                 taper: float = 0.55):
        self.world, self.wp, self.color = world, waypoints, faction(fac)["color"]
        self.width, self.taper = width, taper
        self.tracker = ValueTracker(0.0)
        self.mob = always_redraw(self._draw)

    def path(self) -> np.ndarray:
        return _spline(np.array([self.world.pt(lo, la) for lo, la in self.wp]))

    def _draw(self) -> VMobject:
        k = self.world.scale_now()
        w = self.width * k ** 0.5  # grows a little when zoomed in, not proportionally
        return arrow_shape(self.path(), self.tracker.get_value(), w * self.taper, w, w * 2.3, w * 2.0, self.color)

    def point_at(self, t: float) -> np.ndarray:
        p = self.path()
        return p[min(len(p) - 1, max(0, int(t * (len(p) - 1))))]

    def grow(self, upto: float = 1.0, **kw):
        kw.setdefault("rate_func", rate_functions.ease_in_out_sine)
        return self.tracker.animate(**kw).set_value(upto)


# ----------------------------------------------------------------------------------------------- UI cards
def date_card(text: str) -> VGroup:
    t = Text(text, font=UI["serif_font"], font_size=34, color=UI["card_fg"])
    bg = RoundedRectangle(corner_radius=0.06, width=t.width + 0.6, height=t.height + 0.35,
                          fill_color=UI["card_bg"], fill_opacity=0.85, stroke_color=UI["accent"], stroke_width=1.5)
    t.move_to(bg)
    g = VGroup(bg, t)
    return g.to_corner(UL, buff=0.35)


def alt_tag() -> VGroup:
    t = Text("ALTERNATE HISTORY", font=UI["sans_font"], font_size=15, color=UI["alt_tag"], weight="BOLD")
    bg = RoundedRectangle(corner_radius=0.04, width=t.width + 0.3, height=t.height + 0.18,
                          fill_color=UI["card_bg"], fill_opacity=0.7, stroke_color=UI["alt_tag"], stroke_width=1)
    t.move_to(bg)
    return VGroup(bg, t).to_corner(UR, buff=0.3)


def title_card(title: str, subtitle: str) -> VGroup:
    t = Text(title.upper(), font=UI["title_font"], font_size=64, color=UI["card_fg"], weight="BOLD")
    rule = Line(LEFT, RIGHT, color=UI["accent"], stroke_width=2).set_width(t.width * 0.7)
    s = Text(subtitle, font=UI["serif_font"], font_size=34, color=UI["card_fg"], slant="ITALIC")
    g = VGroup(t, rule, s).arrange(DOWN, buff=0.22)
    for m in g:
        m.set_stroke(color="#000000", width=6, background=True, opacity=0.5)
    return g


def event_marker(text: str, color: str = "#1E1A14") -> VGroup:
    """Battle marker: crossed swords drawn as two strokes in a ring, with a caption."""
    ring = Circle(radius=0.17, fill_color="#F2EBDD", fill_opacity=0.95, stroke_color=color, stroke_width=2.5)
    a = Line(ring.get_center() + [-0.1, -0.1, 0], ring.get_center() + [0.1, 0.1, 0], stroke_width=3.5, color=color)
    b = Line(ring.get_center() + [-0.1, 0.1, 0], ring.get_center() + [0.1, -0.1, 0], stroke_width=3.5, color=color)
    cap = halo_text(text, UI["serif_font"], 20, "#1E1A14", PAL["map"]["label_halo"], 4, weight="BOLD")
    cap.next_to(ring, LEFT, buff=0.1)
    g = VGroup(ring, a, b, cap)
    g.anchor = ring
    return g


# ----------------------------------------------------------------------------------------------- pinning
def pin(m, world: World, lon: float, lat: float):
    """Keep a mobject (by its anchor) on lon/lat while the World zooms and pans, at constant screen size.
    Use for labels, unit blocks and markers; territories and lines use follow() instead."""
    put(m, world, lon, lat)
    m.add_updater(lambda mob: mob.shift(world.pt(lon, lat) - getattr(mob, "anchor", mob).get_center()))
    m.kv_world = world
    return m


def follow(m, world: World):
    """Make a mobject drawn in the World's current position (borders, the Lines) zoom and pan with it: each frame
    applies the World's change since the last frame (p' = (p - c0) * w1/w0 + c1). Stroke widths stay constant.
    Not a child of the World, so it can be faded and removed on its own."""
    ref = {"c": world.image.get_center().copy(), "w": world.image.width}

    def upd(mob):
        c, w = world.image.get_center(), world.image.width
        k = w / ref["w"]
        if abs(k - 1) > 1e-9 or np.linalg.norm(c - ref["c"]) > 1e-9:
            mob.shift(-ref["c"]).scale(k, about_point=ORIGIN).shift(c)
            ref["c"], ref["w"] = c.copy(), w
    m.add_updater(upd)
    m.kv_world = world
    return m


# ----------------------------------------------------------------------------------------------- borders
BDIR = env.VIDEO / "assets" / "borders"


def _ring_pts(world: World, coords) -> np.ndarray:
    return np.array([world.pt(lo, la) for lo, la in coords])


def _poly_vm(world: World, poly, color: str, alpha: float) -> VMobject:
    """A filled polygon with holes (exterior counter-clockwise, holes clockwise: nonzero winding cuts them out)."""
    from shapely.geometry.polygon import orient
    poly = orient(poly, 1.0)
    vm = VMobject(fill_color=color, fill_opacity=alpha, stroke_width=0)
    ext = _ring_pts(world, poly.exterior.coords)
    vm.set_points_as_corners(ext)
    for ring in poly.interiors:
        pts = _ring_pts(world, ring.coords)
        vm.start_new_path(pts[0])
        vm.add_points_as_corners(pts[1:])
    return vm


def _line_vm(world: World, coords, color: str, width: float, opacity: float, dashed: bool) -> VMobject:
    pts = _ring_pts(world, coords)
    vm = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
    vm.set_points_as_corners(pts)
    if dashed:
        from manim import DashedVMobject
        length = float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))
        return DashedVMobject(vm, num_dashes=max(2, int(length / 0.09)), dashed_ratio=0.55)
    return vm


def borders(world: World, year: int, alpha: float = 0.35, edge_w: float = 2.6, posts: bool = True,
            islands: bool = True, only: set[str] | None = None) -> VGroup:
    """Period borders from video/assets/borders/<year>.geojson, drawn in the World's current position and made to
    follow it (follow()). Territories at `alpha` of the owner's colour, edges solid or
    dashed as built by borders.py (80% opacity), posts as small diamonds and islands as dots in the owner's colour.
    `only`: restrict territories and edges to these owners (e.g. {"travancore"})."""
    from shapely.geometry import shape
    fc = json.loads((BDIR / f"{year}.geojson").read_text(encoding="utf-8"))
    terr, edges, marks = VGroup(), VGroup(), VGroup()
    # drop detail finer than half a screen pixel at the current view (Cairo redraws every point every frame)
    km_visible = (world.frame.y1 - world.frame.y0) / 1000 * config.frame_height / world.image.height
    tol = 0.5 * km_visible / config.pixel_height / 111.0
    for f in fc["features"]:
        p, g = f["properties"], shape(f["geometry"])
        if p["kind"] in ("territory", "edge"):
            g = g.simplify(tol, preserve_topology=True)
        if p["kind"] == "territory":
            if only and p["owner"] not in only:
                continue
            for poly in getattr(g, "geoms", [g]):
                terr.add(_poly_vm(world, poly, p["color"], alpha))
        elif p["kind"] == "edge":
            if only and not any(PAL["factions"].get(o, {}).get("color") == p["color"] for o in only):
                continue
            for ln in getattr(g, "geoms", [g]):
                edges.add(_line_vm(world, ln.coords, p["color"], edge_w, 0.8, p["style"] == "dashed"))
        elif (p["kind"] == "post" and posts) or (p["kind"] == "island" and islands):
            col = PAL["factions"][p["owner"]]["color"]
            if p["kind"] == "post":
                m = Square(side_length=0.13, fill_color=col, fill_opacity=1, stroke_color="#FFFFFF",
                           stroke_width=1.6).rotate(np.pi / 4)
            else:
                m = Circle(radius=0.045, fill_color=col, fill_opacity=1, stroke_color="#FFFFFF", stroke_width=1.2)
            m.move_to(world.pt(*g.coords[0]))
            m.name_ = p["name"]
            marks.add(m)
    g = VGroup(terr, edges, marks)
    g.terr, g.edges, g.marks = terr, edges, marks
    return follow(g, world)


def lines_nedumkotta(world: World, color: str = "#3B2A1E", width: float = 5.0, tick: float = 0.07,
                     every: float = 0.13) -> VGroup:
    """The Travancore Lines: a dark rampart line with ticks on the north (attacked) side, in the World's current
    position, following it. Returns VGroup(line, ticks); animate with Create(g[0]) then FadeIn(g[1])."""
    fc = json.loads((BDIR / "lines_nedumkotta.geojson").read_text(encoding="utf-8"))
    coords = fc["features"][0]["geometry"]["coordinates"]
    pts = _ring_pts(world, coords)
    line = VMobject(stroke_color=color, stroke_width=width)
    line.set_points_smoothly(pts) if len(pts) < 40 else line.set_points_as_corners(pts)
    seg = np.diff(pts, axis=0)
    d = np.r_[0, np.cumsum(np.linalg.norm(seg, axis=1))]
    ticks = VGroup()
    for s in np.arange(every / 2, d[-1], every):
        i = min(np.searchsorted(d, s) - 1, len(seg) - 1)
        p = pts[i] + seg[i] * (s - d[i]) / max(np.linalg.norm(seg[i]), 1e-9)
        t = seg[i] / max(np.linalg.norm(seg[i]), 1e-9)
        n = np.array([-t[1], t[0], 0.0])
        if n[1] < 0:
            n = -n
        ticks.add(Line(p, p + n * tick, stroke_color=color, stroke_width=width * 0.6))
    return follow(VGroup(line, ticks), world)


# ----------------------------------------------------------------------------------------------- captions
def caption(text: str, sub: str | None = None, size: float = 30) -> VGroup:
    """A plate at the top centre (between the date card and the tag): a treaty, a ruler, a demand."""
    t = Text(text, font=UI["serif_font"], font_size=size, color=UI["card_fg"], weight="BOLD")
    parts = [t]
    if sub:
        parts.append(Text(sub, font=UI["serif_font"], font_size=size * 0.72, color=UI["card_fg"], slant="ITALIC"))
    body = VGroup(*parts).arrange(DOWN, buff=0.1)
    bg = RoundedRectangle(corner_radius=0.06, width=body.width + 0.7, height=body.height + 0.4,
                          fill_color=UI["card_bg"], fill_opacity=0.85, stroke_color=UI["accent"], stroke_width=1.5)
    body.move_to(bg)
    return VGroup(bg, body).to_edge(UP, buff=0.32)


def loss_label(text: str, size: float = 20) -> VGroup:
    """Casualties under a unit block, e.g. '−2,055'."""
    return halo_text(text, UI["sans_font"], size, "#8E1020", PAL["map"]["label_halo"], 4, weight="BOLD")


def river_label(text: str, size: float = 18) -> VGroup:
    return halo_text(text, UI["serif_font"], size, PAL["map"]["label_sea"], PAL["map"]["label_halo"], 3,
                     slant="ITALIC")


def chapter_card(kicker: str, title: str, years: str) -> VGroup:
    """Chapter card: a small kicker ('Chapter 2'), the title in Cinzel 48 px capitals, a gold rule, the years."""
    k = Text(kicker.upper(), font=UI["sans_font"], font_size=20, color=UI["accent"], weight="BOLD")
    t = Text(title.upper(), font=UI["title_font"], font_size=48, color=UI["card_fg"], weight="BOLD")
    if t.width > 12.5:
        t.scale_to_fit_width(12.5)
    rule = Line(LEFT, RIGHT, color=UI["accent"], stroke_width=2).set_width(min(t.width * 0.6, 6))
    y = Text(years, font=UI["serif_font"], font_size=30, color=UI["card_fg"], slant="ITALIC")
    g = VGroup(k, t, rule, y).arrange(DOWN, buff=0.2)
    for m in g:
        m.set_stroke(color="#000000", width=6, background=True, opacity=0.5)
    return g.shift(0.5 * UP)
