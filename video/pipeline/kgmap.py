"""Full-coverage map style (video/style/KG-STUDY.md §4 item 4): the political layer for a `--style kg` basemap.

* fills(): every sourced territory of a year filled in its muted colour (palette `fills`), with a darker inner
  border band along its land borders (none along the coast, none where the realm runs on off the map), thin
  border lines (dashed where borders.py says the line is unsure), islands as dots.
* curved_label(): a polity name in big spaced capitals that follows the territory's shape (auto centreline from
  the polygon, or your own waypoints), white with a soft dark shadow. Scales with the map (follow()).
* ports(): posts in their holder's colour (dot and label), from the year's geojson. town(), sea_name(): small white
  capitals with a dot; wide-spaced italic sea names.
* hatch(): diagonal stripes over a territory, for occupation, a sphere of influence or a vassal.

Borders come only from video/assets/borders/<year>.geojson (built by borders.py from periods.yaml, sources in its
header). A neighbour with no sourced border for a year gets a label only (curved_label with waypoints, or
region-style), never an invented fill: add its units to periods.yaml first, with the user's approval.
Everything is built in the World's CURRENT position and follows it (kg.follow) or is pinned (kg.pin).
"""
from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import yaml
from manim import LEFT, RIGHT, Circle, Text, VGroup, VMobject, config
from shapely.geometry import LineString, MultiPolygon, Polygon, shape
from shapely.geometry.polygon import orient
from shapely.ops import transform, unary_union

from . import env, kg
from .kg import BDIR, PAL, UI, World

KG = {**PAL["map"], **PAL["map_kg"]}
FILLS = PAL["fills"]


def _gazetteer() -> dict:
    g = yaml.safe_load((env.VIDEO / "assets" / "places.yaml").read_text(encoding="utf-8"))
    return {k: (v["lon"], v["lat"]) for sec in ("places", "islands", "rivers", "regions")
            for k, v in (g.get(sec) or {}).items()}


PL = _gazetteer()


def ll(x):
    """A (lon, lat) from a gazetteer name or a pair."""
    return PL[x] if isinstance(x, str) else x


def px(n: float) -> float:
    """Scene units for n pixels at 1080p (the frame is 8 units tall at any resolution)."""
    return n * config.frame_height / 1080


def shade(color: str, k: float) -> str:
    """Darken (k > 0) toward black or lighten (k < 0) toward white."""
    c = color.lstrip("#")
    rgb = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)
    rgb = rgb * (1 - k) if k >= 0 else rgb + (255 - rgb) * -k
    return "#{:02X}{:02X}{:02X}".format(*np.clip(np.round(rgb), 0, 255).astype(int))


def fill_color(owner: str) -> str:
    return FILLS.get(owner) or kg.faction(owner)["color"]


# ----------------------------------------------------------------------------------------------- geometry
@lru_cache(maxsize=None)
def _year(year: int) -> dict:
    return json.loads((BDIR / f"{year}.geojson").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _units() -> dict:
    fc = json.loads((BDIR / "units.geojson").read_text(encoding="utf-8"))
    return {f["properties"]["unit"]: shape(f["geometry"]) for f in fc["features"]}


def unit_geom(*names: str):
    """Union of units from units.geojson (lon/lat)."""
    return unary_union([_units()[n] for n in names])


def owners(year: int) -> dict[str, str]:
    """unit -> owner in a year."""
    return {f["properties"]["unit"]: f["properties"]["owner"] for f in _year(year)["features"]
            if f["properties"]["kind"] == "territory"}


def realm_geom(year: int, owner: str):
    """Everything `owner` holds in `year` (lon/lat), or None."""
    gs = [shape(f["geometry"]) for f in _year(year)["features"]
          if f["properties"]["kind"] == "territory" and f["properties"]["owner"] == owner]
    return unary_union(gs) if gs else None


def _to_scene(world: World, lon, lat):
    """Vectorised World.pt: lon/lat arrays to current scene x, y."""
    x, y, _ = world.frame.to_scene(np.asarray(lon, float), np.asarray(lat, float), kg.SCENE_W)
    sh = kg.SCENE_W * world.frame.height / world.frame.width
    c = world.image.get_center()
    return c[0] + x / kg.SCENE_W * world.image.width, c[1] + y / sh * world.image.height


def scene_geom(world: World, geom):
    """A lon/lat shapely geometry in current scene coordinates, simplified to half a screen pixel."""
    g = transform(lambda x, y, z=None: _to_scene(world, x, y), geom)
    return g.simplify(0.5 * config.frame_height / config.pixel_height, preserve_topology=True)


def _polys(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [p for x in getattr(g, "geoms", []) for p in _polys(x)]


def _lines(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, LineString):
        return [g]
    return [p for x in getattr(g, "geoms", []) for p in _lines(x)]


def _pts3(coords) -> np.ndarray:
    a = np.asarray(coords, float)[:, :2]
    return np.column_stack([a, np.zeros(len(a))])


def poly_vm(poly: Polygon, color: str, alpha: float) -> VMobject:
    """A filled scene-coordinate polygon with holes (nonzero winding cuts them out)."""
    poly = orient(poly, 1.0)
    vm = VMobject(fill_color=color, fill_opacity=alpha, stroke_width=0)
    vm.set_points_as_corners(_pts3(poly.exterior.coords))
    for ring in poly.interiors:
        p = _pts3(ring.coords)
        vm.start_new_path(p[0])
        vm.add_points_as_corners(p[1:])
    return vm


def line_vm(line: LineString, color: str, width: float, opacity: float = 1.0, dashed: bool = False) -> VMobject:
    pts = _pts3(line.coords)
    vm = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
    vm.set_points_as_corners(pts)
    if dashed:
        from manim import DashedVMobject
        n = max(2, int(line.length / px(10)))
        return DashedVMobject(vm, num_dashes=n, dashed_ratio=0.55)
    return vm


# ----------------------------------------------------------------------------------------------- fills
def fills(world: World, year: int, alpha: float | None = None, band: bool = True, lines: bool = True,
          islands: bool = True, only: set[str] | None = None, colors: dict | None = None) -> VGroup:
    """The year's territories in muted fills with inner border bands and border lines; follows the World.
    Returns VGroup(terr, bands, edges, marks) with those attributes. `colors`: owner -> fill override."""
    fc = _year(year)
    alpha = KG["fill_alpha"] if alpha is None else alpha
    own = owners(year)
    terr, bands, edges, marks = VGroup(), VGroup(), VGroup(), VGroup()
    d = px(KG["band_px"])
    # border lines in scene coordinates, with the owners on each side
    elines = []
    for f in fc["features"]:
        p = f["properties"]
        if p["kind"] != "edge":
            continue
        g = scene_geom(world, shape(f["geometry"]))
        elines.append((g, {own.get(p["a"]), own.get(p["b"])} - {None}, p["style"] == "dashed"))
    realms = {}
    for f in fc["features"]:
        p = f["properties"]
        if p["kind"] == "territory" and (not only or p["owner"] in only):
            realms.setdefault(p["owner"], []).append(shape(f["geometry"]))
    for owner, gs in realms.items():
        col = (colors or {}).get(owner) or fill_color(owner)
        g = scene_geom(world, unary_union(gs)).buffer(0)
        for poly in _polys(g):
            terr.add(poly_vm(poly, col, alpha))
        if band:
            ring = g.difference(g.buffer(-d))
            for dashed in (False, True):
                near = [e.buffer(d * 1.6) for e, side, ds in elines if owner in side and ds == dashed]
                if not near:
                    continue
                b = ring.intersection(unary_union(near))
                for poly in _polys(b):
                    bands.add(poly_vm(poly, shade(col, KG["band_dark"]), 0.85 if not dashed else 0.45))
    if lines:
        for g, side, dashed in elines:
            if only and not (side & only):
                continue
            col = shade(fill_color(sorted(side)[0]) if side else FILLS["neutral"], KG["edge_dark"])
            for ln in _lines(g):
                edges.add(line_vm(ln, col, KG["edge_px"], 0.9, dashed))
    if islands:
        for f in fc["features"]:
            p = f["properties"]
            if p["kind"] == "island" and (not only or p["owner"] in only):
                m = Circle(radius=px(5), fill_color=fill_color(p["owner"]), fill_opacity=1, stroke_color="#F4EEDF",
                           stroke_width=1.2)
                m.move_to(world.pt(*shape(f["geometry"]).coords[0]))
                marks.add(m)
    g = VGroup(terr, bands, edges, marks)
    g.terr, g.bands, g.edges, g.marks = terr, bands, edges, marks
    return kg.follow(g, world)


# ----------------------------------------------------------------------------------------------- curved names
def _quad_centreline(sg, frac: float):
    """Centreline of a scene polygon: its major axis by PCA of interior sample points, bent by a quadratic through
    the mid-points of slices across the axis. Returns (origin, axis, normal, coeffs, t_lo, t_hi, thickness):
    the line is origin + t*axis + polyval(coeffs, t)*normal for t in [t_lo, t_hi]."""
    from shapely.geometry import Point
    from shapely.prepared import prep
    poly = max(_polys(sg), key=lambda p: p.area)
    x0, y0, x1, y1 = poly.bounds
    xs, ys = np.meshgrid(np.linspace(x0, x1, 70), np.linspace(y0, y1, 70))
    pp = prep(poly)
    pts = np.array([(x, y) for x, y in zip(xs.ravel(), ys.ravel()) if pp.contains(Point(x, y))])
    if len(pts) < 10:
        c = np.array(poly.representative_point().coords[0])
        return c, np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.zeros(3), -0.5, 0.5, 0.3
    c = pts.mean(axis=0)
    w, v = np.linalg.eigh(np.cov((pts - c).T))
    ax = v[:, np.argmax(w)]
    if ax[0] < 0:
        ax = -ax                       # read left to right
    nrm = np.array([-ax[1], ax[0]])
    t, s = (pts - c) @ ax, (pts - c) @ nrm
    lo, hi = np.percentile(t, [6, 94])
    bins = np.linspace(lo, hi, 11)
    ts, mids, thick = [], [], []
    for a, b in zip(bins[:-1], bins[1:]):
        m = (t >= a) & (t < b)
        if m.sum() >= 3:
            ts.append((a + b) / 2)
            mids.append((s[m].min() + s[m].max()) / 2)
            thick.append(s[m].max() - s[m].min())
    coeffs = np.polyfit(ts, mids, 2) if len(ts) >= 3 else np.zeros(3)
    tc, half = (hi + lo) / 2, (hi - lo) / 2 * frac
    sag = abs(coeffs[0]) * half ** 2   # limit the bend: sagitta at most 12% of the label's length
    if sag > 0.24 * half:
        coeffs[0] *= 0.24 * half / sag
    return c, ax, nrm, coeffs, tc - half, tc + half, float(np.median(thick))


def _path_from_quad(origin, ax, nrm, coeffs, t_lo, t_hi, n=120) -> np.ndarray:
    t = np.linspace(t_lo, t_hi, n)
    p = origin[None, :] + t[:, None] * ax[None, :] + np.polyval(coeffs, t)[:, None] * nrm[None, :]
    return np.column_stack([p, np.zeros(n)])


def text_on_path(text: str, path: np.ndarray, size: float, color: str, shadow: str | None, font: str | None = None,
                 spacing: str = " ", weight: str = "NORMAL", slant: str = "NORMAL") -> VGroup:
    """Glyphs of `text` laid along `path` (N x 3 scene points), centred on it, each rotated to the tangent."""
    spaced = spacing.join(text) if spacing else text
    t = Text(spaced, font=font or UI["title_font"], font_size=size, color=color, weight=weight, slant=slant)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    over = (t.width - d[-1]) / 2 + 0.2
    if over > 0:  # text longer than the path: run on straight along the end tangents
        a0 = (path[0] - path[1]) / max(np.linalg.norm(path[0] - path[1]), 1e-9)
        a1 = (path[-1] - path[-2]) / max(np.linalg.norm(path[-1] - path[-2]), 1e-9)
        path = np.vstack([path[0] + a0 * over, path, path[-1] + a1 * over])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    L = d[-1]
    s0 = (L - t.width) / 2
    left, mid_y = t.get_left()[0], t.get_center()[1]
    out, shadows = VGroup(), VGroup()
    for g in t.submobjects:
        gx, gy = g.get_center()[0] - left, g.get_center()[1] - mid_y
        s = np.clip(s0 + gx, 0, L)
        p = np.array([np.interp(s, d, path[:, k]) for k in range(3)])
        i = min(max(np.searchsorted(d, s), 1), len(path) - 1)
        tan = path[i] - path[i - 1]
        ang = np.arctan2(tan[1], tan[0])
        nrm = np.array([-np.sin(ang), np.cos(ang), 0.0])
        g.move_to(p + nrm * gy)
        g.rotate(ang)
        if shadow:
            sh = g.copy().set_fill(shadow, opacity=0.45).set_stroke(width=0).shift([px(2.2), -px(2.2), 0])
            shadows.add(sh)
        out.add(g)
    if shadow:
        out.set_stroke(shadow, width=3, opacity=0.35, background=True)
    return VGroup(shadows, out)


def curved_label(world: World, text: str, geom=None, waypoints=None, size: float | None = None,
                 frac: float = 0.72, max_size: float = 64, min_size: float = 18, fit: float = 0.55,
                 color: str | None = None, follow: bool = True) -> VGroup:
    """A polity name that follows its territory. `geom`: a lon/lat shapely geometry (e.g. realm_geom(1789,
    'mysore')): the label runs along its curved centreline over `frac` of its length, sized to fit (letters at most
    `fit` of the shape's thickness). Or `waypoints` [(lon, lat) or names]: a smooth path you choose, for a
    label-only neighbour (no sourced border). Scales and moves with the map."""
    upper = text.upper()
    if waypoints is not None:
        pts = np.array([world.pt(*ll(w)) for w in waypoints])
        path = kg._spline(pts, 160) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 160)
        thick = None
    else:
        sg = scene_geom(world, geom)
        *q, thick = _quad_centreline(sg, frac)
        path = _path_from_quad(*q)
    L = float(np.sum(np.linalg.norm(np.diff(path, axis=0), axis=1)))
    if size is None:
        probe = Text(" ".join(upper), font=UI["title_font"], font_size=48)
        size = 48 * L / probe.width
        if thick:
            size = min(size, 48 * fit * thick / probe.height)
        size = float(np.clip(size, min_size, max_size))
    g = text_on_path(upper, path, size, color or KG["label_land"], KG["label_shadow"])
    return kg.follow(g, world) if follow else g


def realm_label(world: World, year: int, owner: str, text: str | None = None, **kw) -> VGroup:
    return curved_label(world, text or kg.faction(owner)["name"], realm_geom(year, owner), **kw)


# ----------------------------------------------------------------------------------------------- ports, towns, seas
def _small_caps(text: str, size: float, color: str, halo: str) -> VGroup:
    return kg.halo_text(text.upper(), UI["serif_font"], size, color, halo, 3.5, weight="BOLD")


def town(world: World, name: str, lonlat=None, side=RIGHT, size: float = 13) -> VGroup:
    """A town: tiny white capitals and a small white dot, pinned (constant screen size)."""
    d = Circle(radius=px(4.2), fill_color=KG["town"], fill_opacity=1, stroke_color=KG["town_halo"], stroke_width=1.4)
    t = _small_caps(name, size, KG["town"], KG["town_halo"])
    t.next_to(d, side, buff=px(6))
    g = VGroup(d, t)
    g.anchor = d
    return kg.pin(g, world, *ll(lonlat or name))


def ports(world: World, year: int, names=None, sides: dict | None = None, side=LEFT, size: float = 12) -> VGroup:
    """The year's posts, each a dot and label in its holder's colour (lightened for the dark sea), pinned.
    `names`: only these; `sides`: per-port label side (default left, onto the sea)."""
    out = VGroup()
    for f in _year(year)["features"]:
        p = f["properties"]
        if p["kind"] != "post" or (names and p["name"] not in names):
            continue
        col = kg.faction(p["owner"])["color"]
        d = Circle(radius=px(5.5), fill_color=col, fill_opacity=1, stroke_color="#F4EEDF", stroke_width=1.5)
        t = _small_caps(p["name"], size, shade(col, -0.35), KG["town_halo"])
        t.next_to(d, (sides or {}).get(p["name"], side), buff=px(6))
        g = VGroup(d, t)
        g.anchor = d
        g.owner = p["owner"]
        out.add(kg.pin(g, world, *shape(f["geometry"]).coords[0]))
    out.kv_world = world
    return out


def sea_name(world: World, text: str, lonlat, size: float = 26, angle: float = 0.0, follow: bool = False) -> VGroup:
    """Sea name: wide-spaced italic serif capitals in pale teal. Pinned (or follow=True to scale with the map)."""
    words = ["  ".join(w) for w in text.upper().split()]
    t = Text("     ".join(words), font=UI["serif_font"], font_size=size, color=KG["label_sea"], slant="ITALIC")
    t.rotate(np.radians(angle))
    if follow:
        t.move_to(world.pt(*ll(lonlat)))
        return kg.follow(t, world)
    return kg.pin(t, world, *ll(lonlat))


# ----------------------------------------------------------------------------------------------- hatching
def hatch(world: World, geom, color: str, spacing_px: float | None = None, width: float | None = None,
          angle: float = 45.0, opacity: float = 0.9) -> VGroup:
    """Diagonal stripes in `color` clipped to a lon/lat geometry (occupation, a sphere, a vassal); follows the
    World. Animate in with Create(h, lag_ratio=0.02)."""
    sg = scene_geom(world, geom).buffer(0)
    sp = px(spacing_px or KG["hatch_px"])
    x0, y0, x1, y1 = sg.bounds
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    R = np.hypot(x1 - x0, y1 - y0) / 2 + sp
    a = np.radians(angle)
    u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    g = VGroup()
    for k in np.arange(-R, R, sp):
        seg = LineString([c + n * k - u * R, c + n * k + u * R]).intersection(sg)
        for ln in _lines(seg):
            g.add(line_vm(ln, color, width or KG["hatch_w"], opacity))
    return kg.follow(g, world)
