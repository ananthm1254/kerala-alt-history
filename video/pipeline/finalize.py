"""Final mix: [terrain from a map track] + manim overlay + narration (+ music) + burned-in subtitles -> NVENC.

    python video/pipeline/finalize.py --video overlay.mov [--track track.json] --narration n.wav --at 7.0 \
        --subs subs.ass --out final.mp4

With --track, the terrain is rendered by mapcam.py and piped into ffmpeg as raw frames, and the overlay
(manim --transparent .mov) is laid over it.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env, mapcam  # noqa: E402

NVENC = ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "19", "-b:v", "12M",
         "-maxrate", "20M", "-bufsize", "40M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "60", "-bf", "3"]
CPU_FALLBACK = ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p"]


def finalize(video: Path, out: Path, narration: Path | None = None, at: float = 0.0, subs: Path | None = None,
             music: Path | None = None, music_db: float = -22.0, cpu: bool = False, track: Path | None = None,
             size: tuple[int, int] = (1920, 1080), fps: int = 30) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        cmd = [str(env.FFMPEG), "-y", "-hide_banner", "-loglevel", "error", "-stats"]
        n = 0
        filters, amix = [], []
        if track:
            cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "pipe:0"]
            bg, n = n, n + 1
        cmd += ["-i", str(video)]
        fg, n = n, n + 1
        if track:
            filters.append(f"[{bg}:v][{fg}:v]overlay=format=auto:shortest=0[pic]")
        else:
            filters.append(f"[{fg}:v]null[pic]")
        if narration:
            cmd += ["-i", str(narration)]
            ms = int(at * 1000)
            filters.append(f"[{n}:a]adelay={ms}|{ms},aresample=48000,pan=stereo|c0=c0|c1=c0[nar]")
            amix.append("[nar]")
            n += 1
        if music:
            cmd += ["-stream_loop", "-1", "-i", str(music)]
            filters.append(f"[{n}:a]aresample=48000,volume={music_db}dB[mus]")
            amix.append("[mus]")
            n += 1
        if amix:  # apad + -shortest: audio is padded with silence to exactly the picture's length
            filters.append("".join(amix) + f"amix=inputs={len(amix)}:normalize=0,alimiter=limit=0.95,apad[aout]"
                           if len(amix) > 1 else f"{amix[0]}apad[aout]")
        if subs:
            # libass wants a plain relative path; copy the subs and fonts into the working dir
            shutil.copy(subs, td / "subs.ass")
            shutil.copytree(env.KV_HOME / "assets" / "fonts", td / "fonts")
            filters.append("[pic]subtitles=subs.ass:fontsdir=fonts[vout]")
        else:
            filters.append("[pic]null[vout]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "[vout]"]
        if amix:
            cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
        cmd += (CPU_FALLBACK if cpu else NVENC) + ["-r", str(fps), "-movflags", "+faststart", str(out.resolve())]

        if not track:
            subprocess.run(cmd, check=True, cwd=td)
        else:
            p = subprocess.Popen(cmd, cwd=td, stdin=subprocess.PIPE)
            err: list[BaseException] = []

            def feed():
                try:
                    for fr in mapcam.frames(track, *size):
                        p.stdin.write(fr)
                except BaseException as e:  # noqa: BLE001
                    err.append(e)
                finally:
                    p.stdin.close()

            th = threading.Thread(target=feed)
            th.start()
            th.join()
            if p.wait() != 0 or err:
                raise RuntimeError(f"ffmpeg failed ({p.returncode}) {err}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", type=Path, required=True, help="manim output (.mov with alpha if --track)")
    ap.add_argument("--track", type=Path, help="map track JSON written by kg.MapScene")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--narration", type=Path)
    ap.add_argument("--at", type=float, default=0.0, help="narration start, seconds")
    ap.add_argument("--subs", type=Path)
    ap.add_argument("--music", type=Path)
    ap.add_argument("--cpu", action="store_true", help="libx264 instead of NVENC")
    a = ap.parse_args()
    print(finalize(a.video, a.out, a.narration, a.at, a.subs, a.music, cpu=a.cpu, track=a.track))
