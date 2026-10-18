"""Draw the picture layers (terrain basemaps and still paintings) from a map track (written by kg.MapScene) as raw RGB.

Each frame crops the right window out of each visible layer's PNG and resizes it to the output size (PIL resize
with a fractional box: ~20-40 ms a layer for a 6K source). Layers are composited bottom to top ("over", by each
layer's opacity), so a map can cross-fade into another map or into a painting. Frames between track samples hold
the last sample (manim skips the per-frame update during static waits, when nothing moves), and a frame whose
layers are unchanged is reused rather than redrawn.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

import numpy as np
from PIL import Image

PAD = 512  # pixels of edge colour added around each layer so camera moves past the edge don't show black


def _load(png: str, cache: dict) -> tuple[Image.Image, int]:
    if png not in cache:
        im = Image.open(png).convert("RGB")
        edge = im.getpixel((2, 2))  # top-left is open sea in our map frames
        padded = Image.new("RGB", (im.width + 2 * PAD, im.height + 2 * PAD), edge)
        padded.paste(im, (PAD, PAD))
        cache[png] = (padded, im.width)
    return cache[png]


def _layer(st: dict, fw: float, fh: float, width: int, height: int, cache: dict) -> Image.Image:
    img, src_w = _load(st["basemap"], cache)
    px_per_unit = src_w / st["w"]  # source pixels per scene unit at the current zoom
    # scene-frame window [-fw/2, fw/2] x [-fh/2, fh/2] in layer-local coordinates (origin = layer centre)
    x0 = (-fw / 2 - st["cx"]) * px_per_unit + img.width / 2
    x1 = (fw / 2 - st["cx"]) * px_per_unit + img.width / 2
    y0 = img.height / 2 - (fh / 2 - st["cy"]) * px_per_unit
    y1 = img.height / 2 - (-fh / 2 - st["cy"]) * px_per_unit
    return img.resize((width, height), Image.BICUBIC, box=(x0, y0, x1, y1),
                      reducing_gap=2.0 if (x1 - x0) > 2 * width else None)


def frames(track_json: Path, width: int = 1920, height: int = 1080) -> Iterator[bytes]:
    T = json.loads(Path(track_json).read_text())
    track = {int(k): v for k, v in T["track"].items()}
    keys = sorted(track)
    fw, fh = T["frame_w"], T["frame_h"]
    cache: dict = {}
    black = bytes(width * height * 3)
    ki = 0
    last_key, last = None, black
    for i in range(T["frames"]):
        while ki + 1 < len(keys) and keys[ki + 1] <= i:
            ki += 1
        states = track[keys[ki]] if keys and keys[0] <= i else []
        states = sorted((s for s in states if s["opacity"] > 0.001), key=lambda s: s.get("z", 0))
        key = json.dumps(states, sort_keys=True)
        if key == last_key:
            yield last
            continue
        if not states:
            out = black
        else:
            # start from the topmost fully opaque layer; everything under it is hidden
            start = max((k for k, s in enumerate(states) if s["opacity"] >= 0.999), default=0)
            acc = None
            for s in states[start:]:
                fr = np.asarray(_layer(s, fw, fh, width, height, cache), dtype=np.float32)
                a = min(1.0, s["opacity"])
                acc = fr * a if acc is None else acc * (1 - a) + fr * a
            out = np.clip(acc, 0, 255).astype(np.uint8).tobytes()
        last_key, last = key, out
        yield out
