"""Build "The Kingdom Remade, 1850-1900" (copy of make_building_the_kingdom.py; kg-style basemaps; `reused` images).

    python video/pipeline/make_kingdom_remade.py                    # everything (cached steps are skipped)
    python video/pipeline/make_kingdom_remade.py --segs 2,4         # re-render only these segments, then re-assemble
    python video/pipeline/make_kingdom_remade.py --preview          # 960x540 at 15 fps, for checking timing quickly
    python video/pipeline/make_kingdom_remade.py --assemble-only    # rebuild the final mix from rendered segments
    python video/pipeline/make_kingdom_remade.py --reterrain        # images arrived: redo only terrain/paintings
                                                                     # (no manim), then re-assemble

Inputs (made in stage 2): the Kokoro narration and its word times (pipeline/narrate.py --backend kokoro, then
--words), basemaps for every frame in shotlists/<slug>.frames.yaml (rendered here if missing), and the
illustrations (KV_HOME/assets/generated/<slug>/images/<id>.png, 16:9 crops of the Gemini downloads; a missing image
gets a labelled placeholder so the timing can be checked before the images arrive).

Each chapter is its own manim scene (video/scenes/kingdom_remade.py: Seg0, SegP, Seg1-6, SegE) rendered as a
transparent overlay plus a map track, up to three at a time on the CPU. Each segment then gets its terrain/paintings
from the track (mapcam.py) and is encoded with NVENC; the segments are joined without re-encoding, the narration is
laid under them, and the subtitles are written (.srt for YouTube) and burned into a review copy.
Outputs in KV_HOME/output/<slug>/: <slug>.mp4 (clean, for upload), <slug>.subbed.mp4, .srt, .ass, frames/,
contact_sheet.jpg, report.json.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import basemap, env, finalize, subtitles  # noqa: E402
from pipeline.geo import MapFrame  # noqa: E402
from pipeline.gpumon import GpuMonitor  # noqa: E402

SLUG = "kingdom-remade-1850-1900"
OFF = 1.0          # the narration starts 1 s into the video
END_CARD = 8.0     # next-film card after the last word
SEGS = ["0", "P", "1", "2", "3", "4", "5", "6", "E"]
CROP = (2428, 1366)  # centred 16:9 crop of Gemini's 2752x1536: drops the sparkle and any painted "signature"

GEN = env.GEN_ASSETS / SLUG
WORK = env.RENDERS / SLUG
OUT = env.OUTPUT / SLUG
BASEMAPS = WORK / "basemaps"
IMAGES = GEN / "images"


# ------------------------------------------------------------------------------------------------ inputs
def narration() -> tuple[dict, list]:
    t = json.loads((GEN / "narration_kokoro.json").read_text(encoding="utf-8"))
    w = json.loads((GEN / "narration_kokoro.words.json").read_text(encoding="utf-8"))
    return t, w


def segments(t: dict) -> list[dict]:
    """Segment boundaries in video seconds: the cold open runs to the end of the title slot; each chapter starts
    with its card and runs to the next card; the epilogue adds the end card."""
    ch = {c["id"]: c for c in t["chapters"]}
    starts = [0.0] + [OFF + ch[s]["start"] for s in SEGS[1:]]
    ends = starts[1:] + [OFF + t["seconds"] + END_CARD]
    out = []
    for sid, a, b in zip(SEGS, starts, ends):
        # snap to whole frames so the joined segments keep the narration in sync
        out.append({"id": sid, "t0": round(a * 30) / 30, "t1": round(b * 30) / 30})
    return out


def basemaps() -> dict:
    frames = yaml.safe_load((env.VIDEO / "shotlists" / f"{SLUG}.frames.yaml").read_text(encoding="utf-8"))["frames"]
    BASEMAPS.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, f in frames.items():
        png = BASEMAPS / f"{name}.png"
        if not png.exists():
            kw = {"crs": f["crs"]} if "crs" in f else {}
            basemap.render(MapFrame.around(f["lon"], f["lat"], f["height_km"], **kw), BASEMAPS / name,
                           f.get("style", "kg"))   # full-coverage map style from film 4 (KG-STUDY item 4)
        out[name] = str(png)
    return out


def images() -> tuple[dict, list]:
    """The 16:9 crop of each Gemini download (cropped here from <id>_gemini.png if needed), else a placeholder."""
    from PIL import Image, ImageDraw, ImageFont
    spec = yaml.safe_load((env.VIDEO / "shotlists" / f"{SLUG}.images.yaml").read_text(encoding="utf-8"))
    ids = [i["id"] for i in spec["images"]] + list(spec.get("reused", {}))   # reused: x-<id>.png copied in
    out, missing = {}, []
    for i in ids:
        crop, raw = IMAGES / f"{i}.png", IMAGES / f"{i}_gemini.png"
        if not crop.exists() and raw.exists():
            with Image.open(raw) as im:
                w, h = im.size
                cw, ch = CROP if (w, h) == (2752, 1536) else (round(w * 0.882), round(w * 0.882 * 9 / 16))
                x0, y0 = (w - cw) // 2, (h - ch) // 2
                im.convert("RGB").crop((x0, y0, x0 + cw, y0 + ch)).save(crop)
        if crop.exists():
            out[i] = str(crop)
            continue
        ph = WORK / "placeholders" / f"{i}.png"
        if not ph.exists():
            ph.parent.mkdir(parents=True, exist_ok=True)
            im = Image.new("RGB", (1920, 1080), (120, 104, 78))
            d = ImageDraw.Draw(im)
            font = ImageFont.truetype(str(env.KV_HOME / "assets" / "fonts" / "EBGaramond[wght].ttf"), 64) \
                if (env.KV_HOME / "assets" / "fonts" / "EBGaramond[wght].ttf").exists() else None
            d.text((960, 540), f"image {i}\n(pending download)", fill=(235, 225, 205), anchor="mm", font=font,
                   align="center")
            im.save(ph)
        out[i] = str(ph)
        missing.append(i)
    return out, missing


# ------------------------------------------------------------------------------------------------ render
def render_segment(seg: dict, common: dict, preview: bool) -> dict:
    sid = seg["id"]
    sdir = WORK / "segs" / sid
    sdir.mkdir(parents=True, exist_ok=True)
    params = common | seg
    (sdir / "params.json").write_text(json.dumps(params, ensure_ascii=False), encoding="utf-8")
    track = sdir / "track.json"
    env_vars = os.environ | {"KV_PARAMS": str(sdir / "params.json"), "KV_TRACK": str(track)}
    if preview:
        env_vars |= {"KV_RES": "960x540", "KV_FPS": "15"}
    t0 = time.time()
    log = open(sdir / "manim.log", "w", encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "manim", "render", str(env.VIDEO / "scenes" / "kingdom_remade.py"),
                        f"Seg{sid}", "--media_dir", str(sdir / "manim"), "-o", f"seg{sid}", "--disable_caching",
                        "--transparent", "--progress_bar", "none"], env=env_vars, stdout=log, stderr=subprocess.STDOUT)
    log.close()
    if r.returncode != 0:
        tail = (sdir / "manim.log").read_text(encoding="utf-8", errors="replace")[-3000:]
        raise RuntimeError(f"manim Seg{sid} failed:\n{tail}")
    t_manim = time.time() - t0
    overlay = max((sdir / "manim").rglob(f"seg{sid}.mov"), key=lambda p: p.stat().st_mtime)
    size, fps = ((960, 540), 15) if preview else ((1920, 1080), 30)
    t1 = time.time()
    mp4 = sdir / f"seg{sid}.mp4"
    finalize.finalize(overlay, mp4, track=track, size=size, fps=fps)
    T = json.loads(track.read_text())
    got, want = T["frames"] / fps, seg["t1"] - seg["t0"]
    return {"seg": sid, "manim_s": round(t_manim, 1), "terrain_encode_s": round(time.time() - t1, 1),
            "seconds": round(got, 3), "expected": round(want, 3), "mp4": str(mp4)}


def reterrain(seg: dict, imgs: dict, preview: bool) -> dict:
    """Point each segment's track at the current images (placeholders replaced by the real crops) and redo only
    the terrain/painting layer and the encode; the manim overlay is reused."""
    sid = seg["id"]
    sdir = WORK / "segs" / sid
    track = sdir / "track.json"
    T = json.loads(track.read_text())
    by_name = {Path(v).stem: v for v in imgs.values()}
    for states in T["track"].values():
        for st in states:
            stem = Path(st["basemap"]).stem
            if "placeholders" in st["basemap"] or stem in by_name:
                st["basemap"] = by_name.get(stem, st["basemap"])
    track.write_text(json.dumps(T))
    overlay = max((sdir / "manim").rglob(f"seg{sid}.mov"), key=lambda p: p.stat().st_mtime)
    size, fps = ((960, 540), 15) if preview else ((1920, 1080), 30)
    t1 = time.time()
    finalize.finalize(overlay, sdir / f"seg{sid}.mp4", track=track, size=size, fps=fps)
    return {"seg": sid, "terrain_encode_s": round(time.time() - t1, 1)}


def probe_seconds(p: Path) -> float:
    out = subprocess.run([str(env.FFPROBE), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)],
                         capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def assemble(segs: list[dict], t: dict, words: list, preview: bool) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    lst = WORK / "segs" / "concat.txt"
    lst.write_text("".join(f"file '{(WORK / 'segs' / s['id'] / ('seg' + s['id'] + '.mp4')).as_posix()}'\n"
                           for s in segs), encoding="utf-8")
    picture = WORK / "picture.mp4"
    subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(picture)], check=True)
    # subtitles from the word times (the script's spelling), offset to the video
    cues = subtitles.cues([(a, b, w) for a, b, w, _ in words])
    subtitles.write(cues, OUT / SLUG, offset=OFF)
    wav = GEN / "narration_kokoro.wav"
    final = OUT / (f"{SLUG}.preview.mp4" if preview else f"{SLUG}.mp4")
    ms = int(OFF * 1000)
    # clean master: picture copied, narration mixed in (AAC 192k), padded to the picture's length
    subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-i", str(picture), "-i", str(wav),
                    "-filter_complex", f"[1:a]adelay={ms}|{ms},aresample=48000,pan=stereo|c0=c0|c1=c0,apad[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(final)], check=True)
    subbed = None
    if not preview:
        subbed = OUT / f"{SLUG}.subbed.mp4"
        finalize.finalize(picture, subbed, narration=wav, at=OFF, subs=OUT / f"{SLUG}.ass")
    return {"final": str(final), "subbed": str(subbed) if subbed else None, "seconds": round(probe_seconds(final), 2)}


def frames_and_sheet(final: Path, every: float = 15.0) -> Path:
    from PIL import Image, ImageDraw
    fdir = OUT / "frames"
    fdir.mkdir(parents=True, exist_ok=True)
    for old in fdir.glob("*.jpg"):
        old.unlink()
    dur = probe_seconds(final)
    ts = [round(x, 1) for x in [2.0 + k * every for k in range(int((dur - 2) // every) + 1)]]
    for t in ts:
        subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-ss", str(t), "-i", str(final), "-frames:v",
                        "1", "-q:v", "3", str(fdir / f"t{t:06.1f}.jpg")], check=True)
    thumbs = sorted(fdir.glob("t*.jpg"))
    cols, tw = 6, 384
    th = tw * 9 // 16
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (20, 18, 14))
    d = ImageDraw.Draw(sheet)
    for k, p in enumerate(thumbs):
        im = Image.open(p).resize((tw, th))
        x, y = (k % cols) * tw, (k // cols) * (th + 22)
        sheet.paste(im, (x, y))
        t = float(p.stem[1:])
        d.text((x + 6, y + th + 4), f"{int(t // 60)}:{t % 60:04.1f}", fill=(230, 220, 200))
    out = OUT / "contact_sheet.jpg"
    sheet.save(out, quality=88)
    return out


# ------------------------------------------------------------------------------------------------ main
def main(only: list[str] | None, preview: bool, assemble_only: bool, workers: int,
         reterrain_only: bool = False) -> None:
    env.ensure_dirs()
    WORK.mkdir(parents=True, exist_ok=True)
    report = {"slug": SLUG, "preview": preview, "steps": []}
    t, words = narration()
    segs = segments(t)
    with GpuMonitor("basemaps") as m:
        bms = basemaps()
    report["steps"].append(m.summary())
    imgs, missing = images()
    report["missing_images"] = missing
    gaz = yaml.safe_load((env.VIDEO / "assets" / "places.yaml").read_text(encoding="utf-8"))
    common = {"slug": SLUG, "narr_at": OFF, "words": words, "chapters": {c["id"]: c for c in t["chapters"]},
              "paras": {str(p["n"]): [p["start"], p["end"]] for p in t["paragraphs"]}, "basemaps": bms,
              "images": imgs, "gaz": gaz}
    todo = [s for s in segs if (only is None or s["id"] in only)]
    if reterrain_only:
        with GpuMonitor("terrain/paintings only + NVENC") as m:
            report["segments"] = [reterrain(s, imgs, preview) for s in todo]
        report["steps"].append(m.summary())
    elif not assemble_only:
        with GpuMonitor("segments: manim overlays + terrain + NVENC") as m:
            def safe(s):
                try:
                    return render_segment(s, common, preview)
                except Exception as e:  # one failed chapter must not stop the others
                    print(f"Seg{s['id']} FAILED: {e}", flush=True)
                    return {"seg": s["id"], "error": str(e)[-600:]}
            with ThreadPoolExecutor(max_workers=workers) as ex:
                results = list(ex.map(safe, todo))
        report["steps"].append(m.summary())
        report["segments"] = results
        failed = [r["seg"] for r in results if "error" in r]
        if failed:
            (OUT / "report.failed.json").parent.mkdir(parents=True, exist_ok=True)
            (OUT / "report.failed.json").write_text(json.dumps(results, indent=1))
            raise SystemExit(f"segments failed: {failed} (details in report.failed.json); not assembling")
        for r in results:
            if abs(r["seconds"] - r["expected"]) > 0.05:
                print(f"WARNING Seg{r['seg']}: rendered {r['seconds']} s, expected {r['expected']} s")
    with GpuMonitor("assemble: concat + narration + subtitles (+ burned-in copy, NVENC)") as m:
        res = assemble(segs, t, words, preview)
    report["steps"].append(m.summary())
    report |= res
    sheet = frames_and_sheet(Path(res["final"]))
    report["contact_sheet"] = str(sheet)
    report["gpu_peak_mib"] = max(s["gpu_peak_mib"] for s in report["steps"])
    (OUT / ("report.preview.json" if preview else "report.json")).write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "segments"}, indent=1))
    for r in report.get("segments", []):
        print(r)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--segs", help="comma-separated segment ids to (re)render: 0,P,1,2,3,4,5,6,E")
    ap.add_argument("--preview", action="store_true", help="960x540 at 15 fps")
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--reterrain", action="store_true", help="redo paintings/terrain from the tracks (no manim)")
    a = ap.parse_args()
    main(a.segs.split(",") if a.segs else None, a.preview, a.assemble_only, a.workers, a.reterrain)
