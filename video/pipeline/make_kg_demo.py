"""Render the full-coverage map style and pins demo (scenes/kg_demo.py) and a frame sheet.

    python video/pipeline/make_kg_demo.py            # preview, 960x540 at 15 fps
    python video/pipeline/make_kg_demo.py --full     # 1080p30

Writes KV_HOME/output/kg-demo/{kg-demo.mp4, frames/*.jpg, frame_sheet.jpg}. CPU only (no GPU models).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import basemap, env, finalize  # noqa: E402
from pipeline.geo import MapFrame  # noqa: E402

SLUG = "kg-demo"
LENGTH = 30.0
WORK = env.RENDERS / SLUG
OUT = env.OUTPUT / SLUG


def main(full: bool) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    bm = WORK / "basemaps" / "south"
    if not bm.with_suffix(".png").exists():
        basemap.render(MapFrame.around(76.6, 10.6, 640, 3840, 2160), bm, "kg")
    gaz = yaml.safe_load((env.VIDEO / "assets" / "places.yaml").read_text(encoding="utf-8"))
    params = {"t0": 0.0, "t1": LENGTH, "narr_at": 0.0, "words": [], "paras": {}, "chapters": {}, "images": {},
              "basemaps": {"south": str(bm.with_suffix(".png"))}, "gaz": gaz}
    pj, track = WORK / "params.json", WORK / "track.json"
    pj.write_text(json.dumps(params, ensure_ascii=False), encoding="utf-8")
    ev = os.environ | {"KV_PARAMS": str(pj), "KV_TRACK": str(track)}
    if not full:
        ev |= {"KV_RES": "960x540", "KV_FPS": "15"}
    with open(WORK / "manim.log", "w", encoding="utf-8") as log:
        r = subprocess.run([sys.executable, "-m", "manim", "render", str(env.VIDEO / "scenes" / "kg_demo.py"), "Demo",
                            "--media_dir", str(WORK / "manim"), "-o", "demo", "--disable_caching", "--transparent",
                            "--progress_bar", "none"], env=ev, stdout=log, stderr=subprocess.STDOUT)
    if r.returncode:
        raise SystemExit((WORK / "manim.log").read_text(encoding="utf-8", errors="replace")[-3000:])
    overlay = max((WORK / "manim").rglob("demo.mov"), key=lambda p: p.stat().st_mtime)
    size, fps = ((1920, 1080), 30) if full else ((960, 540), 15)
    final = finalize.finalize(overlay, OUT / f"{SLUG}.mp4", track=track, size=size, fps=fps)
    print(final, "sheet:", sheet(final))


def sheet(final: Path) -> Path:
    from PIL import Image, ImageDraw
    ts = [0.9, 2.0, 4.2, 8.6, 10.6, 12.0, 15.2, 18.0, 21.0, 23.6, 26.4, 28.8]
    for old in (OUT / "frames").glob("*.jpg"):
        old.unlink()
    for t in ts:
        subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-ss", str(t), "-i", str(final), "-frames:v",
                        "1", "-q:v", "2", str(OUT / "frames" / f"t{t:05.1f}.jpg")], check=True)
    thumbs = sorted((OUT / "frames").glob("t*.jpg"))
    cols, tw = 3, 640
    th = tw * 9 // 16
    rows = (len(thumbs) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * (th + 22)), (20, 18, 14))
    d = ImageDraw.Draw(sh)
    for k, p in enumerate(thumbs):
        x, y = (k % cols) * tw, (k // cols) * (th + 22)
        sh.paste(Image.open(p).resize((tw, th)), (x, y))
        d.text((x + 6, y + th + 4), f"{float(p.stem[1:]):.1f} s", fill=(230, 220, 200))
    out = OUT / "frame_sheet.jpg"
    sh.save(out, quality=90)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    main(ap.parse_args().full)
