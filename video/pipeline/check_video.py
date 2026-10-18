"""Checks for a video build: word cues against the narration, and frame sheets of rendered segments.

    python video/pipeline/check_video.py cues <slug> <scene.py>       # every self.W("word", para[, nth=]) exists
    python video/pipeline/check_video.py sheet <slug> <segment> [--every 7]   # frame sheet of one segment
    python video/pipeline/check_video.py frame <slug> <seconds> [--out f.jpg] # one full-size frame of the final video

`cues` catches the commonest render failure before a long render: a cue word that is not in that paragraph
(possessives are separate words: "Zamorin's" is not "Zamorin"; numbers are words as spoken: "twenty-eighth").
Loop cues such as `for n in (...): self.W(n, 25)` are not seen; list them with --extra "Tellicherry:4,Mahé:4".
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402


def norm(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower())


def cues(slug: str, scene: Path, extra: str = "") -> int:
    words = json.loads((env.GEN_ASSETS / slug / "narration_kokoro.words.json").read_text(encoding="utf-8"))
    src = scene.read_text(encoding="utf-8")
    calls = [(m.group(1), int(m.group(2)), int(m.group(3) or 1)) for m in
             re.finditer(r'self\.W\(\s*"([^"]+)",\s*(\d+)(?:,\s*nth=(\d+))?', src)]
    calls += [(w.split(":")[0], int(w.split(":")[1]), 1) for w in extra.split(",") if w]
    bad = []
    for w, p, n in calls:
        c = sum(1 for _, _, x, q in words if q == p and norm(x) == norm(w))
        if c < n:
            bad.append(f"{w!r} #{n} in paragraph {p} (found {c})")
    print(f"{len(calls)} cues checked; {len(bad)} bad")
    for b in bad:
        print("  BAD", b)
    return 1 if bad else 0


def probe(p: Path) -> float:
    out = subprocess.run([str(env.FFPROBE), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)],
                         capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def sheet(slug: str, seg: str, every: float) -> Path:
    from PIL import Image, ImageDraw
    d = env.RENDERS / slug / "segs" / seg
    mp4 = d / f"seg{seg}.mp4"
    dur = probe(mp4)
    ts = [1.5 + k * every for k in range(int((dur - 1.5) // every) + 1)]
    W, H, cols = 480, 270, 3
    sh = Image.new("RGB", (W * cols, (H + 16) * ((len(ts) + cols - 1) // cols)), (20, 18, 14))
    dr = ImageDraw.Draw(sh)
    for k, t in enumerate(ts):
        f = d / f"chk_{k}.jpg"
        subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-ss", str(t), "-i", str(mp4), "-frames:v", "1",
                        str(f)], check=True)
        x, y = (k % cols) * W, (k // cols) * (H + 16)
        sh.paste(Image.open(f).resize((W, H)), (x, y))
        dr.text((x + 4, y + H + 2), f"{t:.1f}s", fill=(230, 220, 200))
    out = d / "sheet.jpg"
    sh.save(out, quality=85)
    print(out)
    return out


def frame(slug: str, t: float, out: Path | None) -> Path:
    src = env.OUTPUT / slug / f"{slug}.subbed.mp4"
    if not src.exists():
        src = env.OUTPUT / slug / f"{slug}.mp4"
    out = out or env.OUTPUT / slug / f"frame_{t:07.1f}.jpg"
    subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-ss", str(t), "-i", str(src), "-frames:v", "1",
                    str(out)], check=True)
    print(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("cues"); a1.add_argument("slug"); a1.add_argument("scene", type=Path)
    a1.add_argument("--extra", default="")
    a2 = sub.add_parser("sheet"); a2.add_argument("slug"); a2.add_argument("seg"); a2.add_argument("--every", type=float, default=7)
    a3 = sub.add_parser("frame"); a3.add_argument("slug"); a3.add_argument("t", type=float); a3.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.cmd == "cues":
        sys.exit(cues(a.slug, a.scene, a.extra))
    if a.cmd == "sheet":
        sheet(a.slug, a.seg, a.every)
    else:
        frame(a.slug, a.t, a.out)
