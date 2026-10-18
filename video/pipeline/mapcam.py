"""Draw the terrain layer from a map track (written by kg.MapScene) as raw RGB frames.

Each frame crops the right window out of the big basemap PNG and resizes it to the output size
(PIL resize with a fractional box: ~20-40 ms a frame for a 6K source). Frames between track samples hold
the last sample (manim skips the per-frame update during static waits, when nothing moves).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

import numpy as np
from PIL import Image

PAD = 512  # pixels of sea added around the basemap so camera moves past the edge don't show black


def _load(png: str, cache: dict) -> tuple[Image.Image, int]:
    if png not in cache:
        im = Image.open(png).convert("RGB")
        edge = im.getpixel((2, 2))  # top-left is open sea in our frames
        padded = Image.new("RGB", (im.width + 2 * PAD, im.height + 2 * PAD), edge)
        padded.paste(im, (PAD, PAD))
        cache[png] = (padded, im.width)
    return cache[png]


def frames(track_json: Path, width: int = 1920, height: int = 1080) -> Iterator[bytes]:
    T = json.loads(Path(track_json).read_text())
    track = {int(k): v for k, v in T["track"].items()}
    keys = sorted(track)
    fw, fh = T["frame_w"], T["frame_h"]
    cache: dict = {}
    black = bytes(width * height * 3)
    ki = 0
    for i in range(T["frames"]):
        while ki + 1 < len(keys) and keys[ki + 1] <= i:
            ki += 1
        states = track[keys[ki]] if keys and keys[0] <= i else []
        if not states or states[0]["opacity"] <= 0.001:
            yield black
            continue
        st = states[0]  # one World per scene for now; a second World would cross-fade here
        img, src_w = _load(st["basemap"], cache)
        px_per_unit = src_w / st["w"]  # source pixels per scene unit at the current zoom
        # scene-frame window [-fw/2, fw/2] x [-fh/2, fh/2] in map-local coordinates (origin = map centre)
        x0 = (-fw / 2 - st["cx"]) * px_per_unit + img.width / 2
        x1 = (fw / 2 - st["cx"]) * px_per_unit + img.width / 2
        y0 = img.height / 2 - (fh / 2 - st["cy"]) * px_per_unit
        y1 = img.height / 2 - (-fh / 2 - st["cy"]) * px_per_unit
        fr = img.resize((width, height), Image.BICUBIC, box=(x0, y0, x1, y1),
                        reducing_gap=2.0 if (x1 - x0) > 2 * width else None)
        if st["opacity"] < 0.999:
            fr = Image.fromarray((np.asarray(fr, dtype=np.float32) * st["opacity"]).astype(np.uint8))
        yield fr.tobytes()
