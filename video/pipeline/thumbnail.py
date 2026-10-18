"""YouTube thumbnail (1280x720): a painting, darkened toward the title side, with the title in Cinzel, the years in
gold, and the ALTERNATE HISTORY tag (STYLE.md: the tag is on everything the channel publishes).

    python video/pipeline/thumbnail.py --image <painting.png> --title "The Wars for|Kerala" --years "1757–1799" \
        --out <thumbnail.jpg> [--focus 0.6]

`|` breaks the title line. `--focus` is the horizontal centre of the crop in the painting (0 = left, 1 = right);
the title sits on the left third, so put the painting's subject right of centre.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

PAL = yaml.safe_load((env.VIDEO / "style" / "palette.yaml").read_text(encoding="utf-8"))
W, H = 1280, 720
FONTS = env.KV_HOME / "assets" / "fonts"


def font(name: str, size: int, weight: str | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def make(image: Path, title: str, years: str, out: Path, focus: float = 0.6) -> Path:
    im = Image.open(image).convert("RGB")
    k = H / im.height
    im = im.resize((round(im.width * k), H), Image.LANCZOS)
    x0 = int(min(max(focus * im.width - W / 2, 0), im.width - W))
    im = im.crop((x0, 0, x0 + W, H))
    # darken toward the left (title side) and slightly overall, so the type reads at phone size
    a = np.asarray(im, dtype=np.float32)
    ramp = np.clip(1.0 - np.linspace(0.62, -0.25, W), 0.38, 1.0)[None, :, None]
    im = Image.fromarray((a * ramp * 0.92).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    ui = PAL["ui"]
    lines = title.upper().split("|")
    tf = font("Cinzel[wght].ttf", 96, "Bold")
    y = 190
    for ln in lines:
        # soft shadow, then the title in the card cream
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).text((62, y + 4), ln, font=tf, fill=255)
        im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(im)
        d.text((60, y), ln, font=tf, fill=ui["card_fg"])
        y += 112
    d.line((64, y + 12, 64 + 360, y + 12), fill=ui["accent"], width=4)
    d.text((62, y + 30), years, font=font("EBGaramond[wght].ttf", 64, "SemiBold"), fill=ui["accent"])
    # the ALTERNATE HISTORY tag, top left
    tag = "ALTERNATE HISTORY"
    tgf = font("NotoSans[wdth,wght].ttf", 30, "Bold")
    bx = d.textbbox((0, 0), tag, font=tgf)
    pad = 12
    d.rounded_rectangle((48, 44, 48 + bx[2] + 2 * pad, 44 + bx[3] + 2 * pad), radius=6, fill=ui["card_bg"],
                        outline=ui["alt_tag"], width=3)
    d.text((48 + pad, 44 + pad - 2), tag, font=tgf, fill=ui["alt_tag"])
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=92)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", type=Path, required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--years", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--focus", type=float, default=0.6)
    a = ap.parse_args()
    print(make(a.image, a.title, a.years, a.out, a.focus))
