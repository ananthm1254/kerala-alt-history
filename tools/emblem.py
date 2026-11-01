"""The emblem of the Kingdom of Kerala (Constitution, Art. 6(2): "The emblem of the State is the conch").

Drawn from code as a line engraving, after the arms of Travancore of 1939: two elephants with raised trunks
flanking a dextral conch (valampiri shankha) in a laurel wreath, a small crown above the wreath and a bow below,
standing on acanthus scrollwork, over a banner with the motto Dharmo'smat Kuladaivatam ("Dharma is our family
deity") in Malayalam script.

Writes media/emblem/kerala-emblem.svg (black, for print) and kerala-emblem-gold.svg (gold on cream), and PNGs of
both through headless Chrome.

Usage:  python tools/emblem.py
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "media/emblem"
BROWSERS = [Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")]
W, H = 840, 500
CX = 420
MOTTO = "ധർമ്മോസ്മത് കുലദൈവതം"
STYLES = {"black": dict(ink="#111", paper="#fff", bg="none"),
          "gold": dict(ink="#6b4a0c", paper="#fbf4e2", bg="#fbf4e2")}


def f(x: float) -> str:
    return f"{x:.1f}"


def line(d: str, ink: str, w: float = 1.0, extra: str = "") -> str:
    return f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" ' \
           f'stroke-linejoin="round" {extra}/>'


def shape(d: str, ink: str, paper: str, w: float = 1.6, extra: str = "") -> str:
    return f'<path d="{d}" fill="{paper}" stroke="{ink}" stroke-width="{w}" stroke-linejoin="round" {extra}/>'


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def bez_tan(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(3 * u * u * (b - a) + 6 * u * t * (c - b) + 3 * t * t * (d - c) for a, b, c, d in zip(p0, p1, p2, p3))


# ------------------------------------------------------------------------------------------------- leaves and scrolls
def leaf(x, y, ang, length, width, ink, paper, vein=True, w=1.1) -> str:
    """An almond leaf from (x, y) pointing at angle ang (radians)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def p(a, b):     # a along, b across
        return f"{f(x + a * ca - b * sa)} {f(y + a * sa + b * ca)}"
    d = (f"M {p(0, 0)} C {p(length * 0.3, width)} {p(length * 0.75, width * 0.8)} {p(length, 0)} "
         f"C {p(length * 0.75, -width * 0.8)} {p(length * 0.3, -width)} {p(0, 0)} Z")
    out = shape(d, ink, paper, w)
    if vein:
        out += line(f"M {p(length * 0.08, 0)} L {p(length * 0.85, 0)}", ink, w * 0.7)
    return out


def spiral(cx, cy, r0, turns, sign, start, ink, w, shrink=0.78) -> str:
    """A volute: a logarithmic spiral from radius r0 at angle `start`, winding inward."""
    pts = []
    n = int(40 * turns)
    b = -math.log(shrink) / (2 * math.pi)
    for i in range(n + 1):
        th = start + sign * 2 * math.pi * turns * i / n
        r = r0 * math.exp(-b * 2 * math.pi * turns * i / n)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return line("M " + " L ".join(f"{f(a)} {f(b_)}" for a, b_ in pts), ink, w)


def acanthus(p0, p1, p2, p3, n, size0, ink, paper, side=1, curl=True) -> str:
    """An acanthus frond along a cubic spine: alternating scalloped lobes on both sides, tapering, ending in a curl."""
    out = []
    spine = f"M {f(p0[0])} {f(p0[1])} C {f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])} {f(p3[0])} {f(p3[1])}"
    for i in range(1, n + 1):
        t = i / (n + 1)
        x, y = bez(p0, p1, p2, p3, t)
        tx, ty = bez_tan(p0, p1, p2, p3, t)
        a = math.atan2(ty, tx)
        sz = size0 * (1 - 0.6 * t)
        for s in (1, -1):
            ang = a + s * 0.5
            out.append(leaf(x, y, ang, sz, sz * 0.42, ink, paper, vein=True, w=1.0))
            out.append(leaf(x, y, a + s * 1.05, sz * 0.6, sz * 0.3, ink, paper, vein=False, w=0.9))
    out.append(line(spine, ink, 1.8))
    if curl:
        tx, ty = bez_tan(p0, p1, p2, p3, 1.0)
        a = math.atan2(ty, tx)
        r = size0 * 0.32
        cxc, cyc = p3[0] - r * math.sin(a) * side, p3[1] + r * math.cos(a) * side
        out.append(spiral(cxc, cyc, r, 1.6, side, a - math.pi / 2 * side, ink, 1.6))
    return "\n".join(out)


# --------------------------------------------------------------------------------------------------------- conch
def conch(cx, cy, scale, rot, ink, paper) -> str:
    """A dextral conch, spire at the top before rotation, aperture on the right, engraved."""
    s = scale

    def P(x, y):
        return f"{f(x * s)} {f(y * s)}"
    whorls = [(0, -150), (6, -138), (12, -126), (19, -113), (27, -99), (37, -83)]
    d = [f"M {P(0, -150)}"]
    for (w0, y0), (w1, y1) in zip(whorls, whorls[1:]):
        d.append(f"C {P(-w0 - 4, y0 + 3)} {P(-w1 - 4, y1 - 6)} {P(-w1, y1)}")
    d.append(f"C {P(-58, -72)} {P(-74, -46)} {P(-74, -10)} C {P(-74, 38)} {P(-48, 82)} {P(-16, 112)}"
             f" C {P(-10, 122)} {P(-7, 136)} {P(-4, 150)} L {P(4, 150)} C {P(6, 136)} {P(10, 124)} {P(18, 114)}"
             f" C {P(52, 80)} {P(80, 36)} {P(78, -10)} C {P(76, -46)} {P(62, -70)} {P(40, -80)}")
    rw = list(reversed(whorls))
    for (w0, y0), (w1, y1) in zip(rw, rw[1:]):
        d.append(f"C {P(w0 + 4, y0 - 6)} {P(w1 + 4, y1 + 3)} {P(w1, y1)}")
    outline = " ".join(d) + " Z"
    g = [f'<g transform="translate({f(cx)} {f(cy)}) rotate({rot})">',
         f'<clipPath id="conchclip"><path d="{outline}"/></clipPath>',
         shape(outline, ink, paper, 2.0)]
    # engraved shading: fine strokes on the left flank and under the shoulder
    hatch = []
    for k in range(16):
        y = -70 + k * 12
        hatch.append(f"M {P(-80, y)} C {P(-60, y + 4)} {P(-44, y + 10)} {P(-30, y + 18)}")
    g.append(f'<g clip-path="url(#conchclip)">' + "".join(line(h, ink, 0.8) for h in hatch) + "</g>")
    for w, y in whorls[1:]:
        g.append(line(f"M {P(-w, y)} C {P(-w / 2, y + 5)} {P(w / 2, y + 5)} {P(w, y)}", ink, 1.2))
    for k, y in enumerate([-58, -36, -12, 14, 40, 66]):
        half = 74 * (1.0 - (y + 58) / 300)
        g.append(line(f"M {P(-half, y)} C {P(-half * 0.4, y + 9)} {P(half * 0.2, y + 9)} {P(14, y + 4)}", ink,
                      1.3 if k % 2 == 0 else 0.8))
        for kk in range(-2, 1):          # knobs on the shoulder cord
            if k == 0:
                g.append(f'<circle cx="{f((kk * 20 - 10) * s)}" cy="{f((y + 6) * s)}" r="{f(2.2 * s)}" '
                         f'fill="{paper}" stroke="{ink}" stroke-width="0.9"/>')
    ap = (f"M {P(30, -76)} C {P(62, -62)} {P(76, -20)} {P(72, 24)} C {P(68, 64)} {P(42, 96)} {P(12, 122)}"
          f" C {P(8, 82)} {P(10, 0)} {P(30, -76)} Z")
    g.append(shape(ap, ink, paper, 1.8))
    inner = (f"M {P(32, -52)} C {P(54, -38)} {P(62, -4)} {P(58, 28)} C {P(54, 60)} {P(36, 86)} {P(18, 104)}"
             f" C {P(16, 70)} {P(18, 0)} {P(32, -52)} Z")
    g.append(f'<clipPath id="mouthclip"><path d="{inner}"/></clipPath>')
    g.append(shape(inner, ink, paper, 1.2))
    g.append('<g clip-path="url(#mouthclip)">' + "".join(
        line(f"M {P(10, y)} L {P(70, y - 30)}", ink, 0.7) for y in range(-60, 140, 7)) + "</g>")
    for y in (-10, 16, 42):
        g.append(line(f"M {P(20, y)} C {P(28, y - 4)} {P(34, y - 2)} {P(38, y + 3)}", ink, 1.2))
    g.append("</g>")
    return "\n".join(g)


# ------------------------------------------------------------------------------------------------------ elephant
ELEPHANT = ("M 30 120 C 34 80 74 56 120 54 C 148 52 166 50 180 44 C 192 30 214 28 226 40"
            " C 236 50 240 66 238 82 C 248 84 258 76 262 60 C 266 44 262 24 270 10"
            " C 276 0 290 0 292 10 C 294 20 284 22 282 16 C 278 26 280 44 276 62"
            " C 272 84 260 100 244 106 C 238 110 232 112 226 110 C 222 120 218 132 214 144"
            " C 216 180 220 240 222 290 L 226 300 L 192 300 L 192 260 C 190 220 186 196 180 186"
            " C 156 196 110 198 84 188 C 84 220 82 262 80 292 L 84 300 L 48 300 L 46 262"
            " C 42 220 34 190 28 168 C 24 150 26 134 30 120 Z")
FAR_LEGS = ("M 160 190 L 162 294 L 166 300 L 138 300 L 136 196 Z "
            "M 108 192 L 112 292 L 114 300 L 88 300 L 90 194 Z")
EAR = "M 196 52 C 178 50 168 66 170 88 C 172 108 184 120 198 116 C 204 100 206 72 196 52 Z"
TRUNK = ((250, 98), (266, 82), (268, 40), (281, 12))


def elephant(ink, paper) -> str:
    """An Asian elephant facing right, trunk raised in an S; local box about 296 x 302, feet on y = 300."""
    g = [f'<clipPath id="elbody"><path d="{ELEPHANT}"/></clipPath>',
         f'<clipPath id="elfar"><path d="{FAR_LEGS}"/></clipPath>']
    g.append(shape(FAR_LEGS, ink, paper, 1.5))
    g.append('<g clip-path="url(#elfar)">' + "".join(
        line(f"M {x} 196 L {x + 3} 300", ink, 0.5) for x in range(92, 168, 8)) + "</g>")
    g.append(shape(ELEPHANT, ink, paper, 2.0))
    hatch = []
    for k in range(3):                        # the underside of the belly, in shadow
        y = 178 + k * 5
        hatch.append(line(f"M 70 {y} C 110 {y + 12} 150 {y + 12} 184 {y + 2}", ink, 0.55))
    for k in range(4):                        # the back edge of each near leg
        hatch.append(line(f"M {50 + k * 3} 214 C {49 + k * 3} 240 {49 + k * 3} 270 {50 + k * 3} 298", ink, 0.6))
        hatch.append(line(f"M {194 + k * 3} 222 C {194 + k * 3} 250 {194 + k * 3} 276 {195 + k * 3} 298", ink, 0.6))
    for k in range(4):                        # the throat under the jaw
        hatch.append(line(f"M {204 + k * 4} 112 C {208 + k * 3} 124 {210 + k * 2} 134 {212 + k * 1} 144", ink, 0.6))
    for k in range(3):                        # the rump
        hatch.append(line(f"M {28 + k * 5} 126 C {26 + k * 5} 146 {30 + k * 5} 162 {36 + k * 5} 176", ink, 0.6))
    for k in range(3):                        # the cheek and the dome of the head
        hatch.append(line(f"M {214 + k * 5} 78 C {220 + k * 4} 90 {226 + k * 3} 98 {232 + k * 2} 104", ink, 0.5))
    g.append('<g clip-path="url(#elbody)">' + "".join(hatch) + "</g>")
    # the twin domes of the head, and the trunk's rings
    g.append(line("M 200 40 C 206 46 210 50 212 58", ink, 0.9))
    for k in range(1, 13):
        t = k / 13
        x, y = bez(*TRUNK, t)
        tx, ty = bez_tan(*TRUNK, t)
        n = math.hypot(tx, ty)
        nx, ny = -ty / n, tx / n
        half = 10 - 4 * t
        g.append(line(f"M {f(x - nx * half)} {f(y - ny * half)} Q {f(x + tx / n * 2)} {f(y + ty / n * 2)} "
                      f"{f(x + nx * half)} {f(y + ny * half)}", ink, 0.8))
    # ear with folds
    g.append(shape(EAR, ink, paper, 1.8))
    for k in range(3):
        g.append(line(f"M {190 - k * 6} {62 + k * 4} C {180 - k * 5} 80 {182 - k * 4} {100 + k * 3} "
                      f"{192 - k * 2} {112 - k * 2}", ink, 0.8))
    # eye, brow, tusk
    g.append(f'<ellipse cx="222" cy="64" rx="3.2" ry="2.2" fill="{ink}"/>')
    g.append(line("M 214 56 C 220 52 228 53 232 57", ink, 1.1))
    g.append(shape("M 228 104 C 242 114 256 116 266 110 C 258 124 240 126 224 116 Z", ink, paper, 1.6))
    g.append(line("M 230 110 C 242 117 254 118 262 114", ink, 0.6))
    # wrinkles on the legs, toenails
    for x0, x1 in ((48, 80), (192, 222)):
        for y in (236, 250, 264):
            g.append(line(f"M {x0 + 3} {y} C {(x0 + x1) / 2} {y + 4} {(x0 + x1) / 2} {y + 4} {x1 - 3} {y}", ink,
                          0.7))
    for x in (54, 64, 74, 198, 208, 218):
        g.append(line(f"M {x - 4} 298 C {x - 2} 294 {x + 2} 294 {x + 4} 298", ink, 0.9))
    # tail with a tuft
    g.append(line("M 30 124 C 20 142 18 166 22 190", ink, 1.8))
    g.append(line("M 22 188 l -5 12 M 22 188 l -1 13 M 22 188 l 4 12", ink, 1.2))
    return "\n".join(g)


# ----------------------------------------------------------------------------------------------- wreath and crown
def wreath(cx, cy, rx, ry, ink, paper) -> str:
    out = []
    for side in (1, -1):
        n = 13
        for i in range(n):
            t = i / (n - 1)
            th = math.pi / 2 - side * (t * math.radians(158))        # from the bottom, up each side
            x, y = cx + rx * math.cos(th), cy + ry * math.sin(th)
            tx, ty = -rx * math.sin(th) * -side, ry * math.cos(th) * -side
            a = math.atan2(ty, tx)
            ln = 24 - 9 * t
            out.append(leaf(x, y, a + 0.55, ln, ln * 0.32, ink, paper))
            out.append(leaf(x, y, a - 0.55, ln, ln * 0.32, ink, paper))
            if i % 3 == 1:
                bx, by = x + math.cos(a + 1.3) * 9, y + math.sin(a + 1.3) * 9
                out.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="2.6" fill="{paper}" stroke="{ink}" '
                           f'stroke-width="1"/>')
        # the branch
        pts = []
        for i in range(41):
            th = math.pi / 2 - side * (i / 40 * math.radians(160))
            pts.append((cx + rx * math.cos(th), cy + ry * math.sin(th)))
        out.insert(0, line("M " + " L ".join(f"{f(a)} {f(b)}" for a, b in pts), ink, 2.0))
    # the bow at the foot of the wreath
    by = cy + ry + 6
    out.append(shape(f"M {cx} {by} C {cx - 18} {by - 16} {cx - 34} {by - 6} {cx - 26} {by + 6} "
                     f"C {cx - 20} {by + 14} {cx - 8} {by + 6} {cx} {by} Z", ink, paper, 1.5))
    out.append(shape(f"M {cx} {by} C {cx + 18} {by - 16} {cx + 34} {by - 6} {cx + 26} {by + 6} "
                     f"C {cx + 20} {by + 14} {cx + 8} {by + 6} {cx} {by} Z", ink, paper, 1.5))
    out.append(shape(f"M {cx - 4} {by + 2} C {cx - 12} {by + 16} {cx - 18} {by + 26} {cx - 26} {by + 34} "
                     f"L {cx - 20} {by + 30} L {cx - 18} {by + 38} C {cx - 10} {by + 26} {cx - 4} {by + 16} "
                     f"{cx + 1} {by + 6} Z", ink, paper, 1.3))
    out.append(shape(f"M {cx + 4} {by + 2} C {cx + 12} {by + 16} {cx + 18} {by + 26} {cx + 26} {by + 34} "
                     f"L {cx + 20} {by + 30} L {cx + 18} {by + 38} C {cx + 10} {by + 26} {cx + 4} {by + 16} "
                     f"{cx - 1} {by + 6} Z", ink, paper, 1.3))
    out.append(f'<ellipse cx="{cx}" cy="{by + 1}" rx="5" ry="4" fill="{paper}" stroke="{ink}" stroke-width="1.4"/>')
    return "\n".join(out)


def crown(cx, base, ink, paper) -> str:
    """A small jewelled crown over the wreath: a band, five points with pearls, and a centre jewel."""
    out = [shape(f"M {cx - 26} {base} L {cx - 30} {base - 22} L {cx - 18} {base - 12} L {cx - 10} {base - 30} "
                 f"L {cx} {base - 16} L {cx + 10} {base - 30} L {cx + 18} {base - 12} L {cx + 30} {base - 22} "
                 f"L {cx + 26} {base} Z", ink, paper, 1.6)]
    for x, y in ((cx - 30, base - 22), (cx - 10, base - 30), (cx + 10, base - 30), (cx + 30, base - 22)):
        out.append(f'<circle cx="{x}" cy="{y - 3}" r="3" fill="{paper}" stroke="{ink}" stroke-width="1.2"/>')
    out.append(shape(f"M {cx} {base - 40} C {cx - 6} {base - 32} {cx - 6} {base - 24} {cx} {base - 18} "
                     f"C {cx + 6} {base - 24} {cx + 6} {base - 32} {cx} {base - 40} Z", ink, paper, 1.4))
    out.append(f'<rect x="{cx - 28}" y="{base}" width="56" height="8" rx="2" fill="{paper}" stroke="{ink}" '
               f'stroke-width="1.6"/>')
    for k in range(5):
        out.append(f'<circle cx="{cx - 20 + k * 10}" cy="{base + 4}" r="1.8" fill="{ink}"/>')
    for k in range(6):
        out.append(line(f"M {cx - 22 + k * 8} {base - 2} L {cx - 20 + k * 8} {base - 10}", ink, 0.7))
    return "\n".join(out)


# --------------------------------------------------------------------------------------------- base and banner
def scrollwork(ink, paper) -> str:
    """Acanthus scrollwork across the foot: a central shell of C-scrolls and fronds sweeping out to each side."""
    out = []
    y0 = 354
    for side in (1, -1):
        def X(x):
            return CX + side * x
        # the long frond under each elephant, ending in a curl at the outer edge
        out.append(acanthus((X(40), y0 + 18), (X(150), y0 - 6), (X(300), y0 + 30), (X(370), y0 + 2), 13, 34,
                            ink, paper, side=-side))
        # C-scrolls of the central shell
        out.append(spiral(X(34), y0 + 10, 18, 1.4, side, math.pi if side > 0 else 0, ink, 2.0))
        out.append(line(f"M {X(16)} {y0 + 10} C {X(10)} {y0 - 14} {X(28)} {y0 - 34} {X(54)} {y0 - 26}", ink, 1.8))
    # the central shell (a scallop) between the scrolls
    out.append(shape(f"M {CX - 26} {y0 + 30} C {CX - 34} {y0 - 6} {CX - 16} {y0 - 30} {CX} {y0 - 32} "
                     f"C {CX + 16} {y0 - 30} {CX + 34} {y0 - 6} {CX + 26} {y0 + 30} Z", ink, paper, 1.8))
    for k in range(-3, 4):
        out.append(line(f"M {CX} {y0 + 30} L {CX + k * 8} {y0 - 26 + abs(k) * 4}", ink, 0.9))
    return "\n".join(out)


def banner(ink, paper) -> str:
    y, x0, x1, h, sag = 424, 215, 625, 36, 16
    band = (f"M {x0} {y} Q {CX} {y + 2 * sag} {x1} {y} L {x1} {y + h} Q {CX} {y + h + 2 * sag} {x0} {y + h} Z")
    out = []
    for sgn, xe in ((-1, x0), (1, x1)):
        xo = xe + sgn * 56
        out.append(shape(f"M {xe} {y - 10} L {xo} {y - 16} L {xo - sgn * 16} {y + h / 2 - 8} L {xo} {y + h - 2} "
                         f"L {xe} {y + h - 4} Z", ink, paper, 1.6))
        out.append('<g>' + "".join(line(f"M {xe + sgn * k} {y - 10} L {xe + sgn * k} {y + h - 4}", ink, 0.6)
                                   for k in range(4, 40, 5)) + '</g>')
        out.append(shape(f"M {xe} {y} L {xe} {y + h} L {xe + sgn * 0.1} {y + h - 4} L {xe} {y - 10} Z", ink, paper,
                         1.2))
    out.append(shape(band, ink, paper, 1.8))
    out.append(line(f"M {x0} {y + 4} Q {CX} {y + 4 + 2 * sag} {x1} {y + 4}", ink, 0.7))
    out.append(line(f"M {x0} {y + h - 4} Q {CX} {y + h - 4 + 2 * sag} {x1} {y + h - 4}", ink, 0.7))
    tp = f"M {x0 + 14} {y + h / 2 + 7} Q {CX} {y + h / 2 + 7 + 2 * sag} {x1 - 14} {y + h / 2 + 7}"
    out.append(f'<path id="mottopath" d="{tp}" fill="none" stroke="none"/>')
    out.append(f'<text font-family="Nirmala UI, Kartika, sans-serif" font-size="20" font-weight="bold" fill="{ink}">'
               f'<textPath href="#mottopath" startOffset="50%" text-anchor="middle">{MOTTO}</textPath></text>')
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------- the achievement
def emblem(style: str) -> str:
    st = STYLES[style]
    ink, paper = st["ink"], st["paper"]
    g = []
    if st["bg"] != "none":
        g.append(f'<rect width="{W}" height="{H}" fill="{st["bg"]}"/>')
    g.append(scrollwork(ink, paper))
    # supporters: the left one faces right; the right one is its mirror. Trunks rise over the wreath.
    g.append(f'<g transform="translate(78 62) scale(0.97)">{elephant(ink, paper)}</g>')
    g.append(f'<g transform="translate({2 * CX - 78} 62) scale(-0.97 0.97)">{elephant(ink, paper)}</g>')
    g.append(wreath(CX, 204, 66, 92, ink, paper))
    g.append(conch(CX + 4, 208, 0.52, -18, ink, paper))
    g.append(crown(CX, 94, ink, paper))
    g.append(banner(ink, paper))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<title>Emblem of the Kingdom of Kerala</title>' + "\n".join(g) + "</svg>")


def png(svg_path: Path, png_path: Path, width: int = 1680):
    browser = next(b for b in BROWSERS if b.exists())
    height = round(width * H / W)
    page = svg_path.with_suffix(".render.html")
    page.write_text(f'<!doctype html><html><body style="margin:0;background:#fff">'
                    f'<img src="{svg_path.name}" style="width:{width}px;height:{height}px;display:block"></body></html>',
                    encoding="utf-8")
    subprocess.run([str(browser), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={width},{height}", f"--screenshot={png_path}", page.as_uri()],
                   check=True, capture_output=True, timeout=120)
    page.unlink()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for style, name in (("black", "kerala-emblem"), ("gold", "kerala-emblem-gold")):
        svg = OUT / f"{name}.svg"
        svg.write_text(emblem(style), encoding="utf-8")
        png(svg, OUT / f"{name}.png")
        print(svg)


if __name__ == "__main__":
    main()
