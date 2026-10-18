"""End-to-end smoke test: basemap -> SD image -> Kokoro narration -> Whisper subtitles -> manim -> NVENC mix.

    python video/pipeline/make_smoke_test.py [--force]

Steps run one after another so that only one GPU model is resident at a time (4 GB VRAM).
Writes KV_HOME/output/smoke-test/{smoke-test.mp4, .srt, report.json, frames/*.jpg}.
Copy this file as the starting point for a real video's build script.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import basemap, env, finalize, imagegen, subtitles, tts  # noqa: E402
from pipeline.geo import MapFrame  # noqa: E402
from pipeline.gpumon import GpuMonitor  # noqa: E402

SLUG = "smoke-test"
NARRATION_AT = 7.0
LENGTH = 25.0


def narration_text() -> str:
    md = (env.VIDEO / "scripts" / f"{SLUG}.md").read_text(encoding="utf-8")
    body = md.split("# Narration", 1)[1]
    paras = [p.strip() for p in body.split("\n\n") if p.strip() and not p.strip().startswith("<!--")]
    return "\n".join(paras)


def main(force: bool = False, skip_ai: bool = False) -> None:
    env.ensure_dirs()
    work = env.RENDERS / SLUG
    out_dir = env.OUTPUT / SLUG
    work.mkdir(parents=True, exist_ok=True)
    (out_dir / "frames").mkdir(parents=True, exist_ok=True)
    report = []

    # 1. basemap (CPU)
    bm = work / "kerala_full"
    with GpuMonitor("basemap") as m:
        if force or not bm.with_suffix(".png").exists():
            basemap.render(MapFrame.around(76.25, 10.6, 600), bm)
    report.append(m.summary())

    # 2. illustration (ComfyUI, SD 1.5, low-VRAM), then stop ComfyUI to free the GPU
    sys.path.insert(0, str(env.VIDEO / "scenes"))
    os.environ.setdefault("KV_PARAMS", str(work / "params.json"))
    prompt = ("historical oil painting, 18th century Indian army marching along a palm-lined tropical coast in "
              "Kerala, soldiers in white cloth with muskets and swords, red war banners, coconut palms, backwater "
              "lagoon, monsoon clouds, golden evening light, dramatic sky, detailed brushwork, masterpiece")
    painting = env.GEN_ASSETS / SLUG / "title_bg.png"
    with GpuMonitor("image (ComfyUI SD1.5, incl. server start)") as m:
        if force or not painting.exists():
            proc = imagegen.start_server()
            imagegen.generate(prompt, painting, "sd15", seed=1767)
            imagegen.stop_server(proc)
    report.append(m.summary())

    # 3. narration (Kokoro, GPU)
    text = narration_text()
    wav = env.GEN_ASSETS / SLUG / "narration.wav"
    words_json = env.GEN_ASSETS / SLUG / "words.json"
    if not (skip_ai and words_json.exists()):
        with GpuMonitor("voice (Kokoro, incl. model load)") as m:
            dur = tts.synth(text, wav)
        report.append(m.summary() | {"audio_seconds": round(dur, 2)})
        tts._pipe = None
        import torch
        torch.cuda.empty_cache()

        # 4. subtitles (faster-whisper medium, CUDA) aligned to the script
        with GpuMonitor("subtitles (Whisper medium, incl. model load)") as m:
            words = subtitles.align(subtitles.transcribe(wav), text)
            cues = subtitles.cues(words)
            subtitles.write(cues, out_dir / SLUG, offset=NARRATION_AT)
            words_json.write_text(json.dumps(words))
        report.append(m.summary())
        subtitles._model = None
        torch.cuda.empty_cache()
    words = json.loads(words_json.read_text())

    # 5. animation overlay (manim, CPU / Cairo, transparent) + map track
    params = {"basemap": str(bm.with_suffix(".png")), "painting": str(painting), "narration_at": NARRATION_AT,
              "words": [[a, b, w] for a, b, w in words], "length": LENGTH}
    Path(os.environ["KV_PARAMS"]).write_text(json.dumps(params, indent=1))
    track = work / "map_track.json"
    with GpuMonitor("animation overlay (manim 1080p30, transparent)") as m:
        subprocess.run([sys.executable, "-m", "manim", "render", str(env.VIDEO / "scenes" / "smoke_test.py"),
                        "SmokeTest", "--media_dir", str(work / "manim"), "-o", "smoke", "--disable_caching",
                        "--transparent", "--progress_bar", "none"], check=True,
                       env=os.environ | {"KV_PARAMS": str(work / "params.json"), "KV_TRACK": str(track)})
    report.append(m.summary())
    overlay = max((work / "manim").rglob("smoke.mov"), key=lambda p: p.stat().st_mtime)

    # 6. terrain from the map track + composite + subtitles + narration, encoded with NVENC
    final = out_dir / f"{SLUG}.mp4"
    with GpuMonitor("terrain + composite + final mix (NVENC h264)") as m:
        finalize.finalize(overlay, final, wav, NARRATION_AT, out_dir / f"{SLUG}.ass", track=track)
    report.append(m.summary())

    # 7. frames for inspection
    for t in (2.0, 6.5, 9.0, 12.5, 15.0, 19.0, 22.5):
        subprocess.run([str(env.FFMPEG), "-y", "-loglevel", "error", "-ss", str(t), "-i", str(final), "-frames:v",
                        "1", "-q:v", "2", str(out_dir / "frames" / f"t{t:05.1f}.jpg")], check=True)
    probe = subprocess.run([str(env.FFPROBE), "-v", "error", "-show_entries",
                            "stream=codec_name,width,height,r_frame_rate,bit_rate:format=duration,bit_rate",
                            "-of", "json", str(final)], capture_output=True, text=True).stdout
    rep = {"steps": report, "final": str(final), "probe": json.loads(probe)}
    (out_dir / "report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-render basemap and image even if cached")
    ap.add_argument("--skip-ai", action="store_true", help="reuse cached narration, words and subtitles")
    a = ap.parse_args()
    main(a.force, a.skip_ai)
