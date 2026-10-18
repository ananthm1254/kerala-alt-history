"""Report PASS / WARN / FAIL / SKIP for every tool in the video pipeline and for the GPU.

    %KV_HOME%\\.venv\\Scripts\\python.exe video\\check_setup.py          # quick (~30 s)
    %KV_HOME%\\.venv\\Scripts\\python.exe video\\check_setup.py --deep   # also runs Kokoro + Whisper on the GPU

Exit code 1 if anything FAILs.
"""
from __future__ import annotations

import argparse
import importlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline import env  # noqa: E402

RESULTS: list[tuple[str, str, str]] = []


def rec(status: str, name: str, detail: str = "") -> None:
    RESULTS.append((status, name, detail))


def run(cmd, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=kw.pop("timeout", 120), **kw)


def check_python() -> None:
    v = sys.version_info
    ok = (v.major, v.minor) == (3, 11) and Path(sys.prefix).resolve() == (env.KV_HOME / ".venv").resolve()
    rec("PASS" if ok else "FAIL", "Python 3.11 venv", f"{sys.version.split()[0]} at {sys.prefix}")


def check_binaries() -> None:
    for name, cmd, want in [("git", ["git", "--version"], None), ("Node 22", ["node", "--version"], "v22.")]:
        exe = shutil.which(cmd[0])
        if not exe:
            rec("FAIL", name, "not on PATH")
            continue
        out = run(cmd).stdout.strip()
        rec("PASS" if (want is None or out.startswith(want)) else "WARN", name, out)
    if not env.FFMPEG.exists():
        rec("FAIL", "ffmpeg", f"missing {env.FFMPEG}")
        return
    ver = run([str(env.FFMPEG), "-version"]).stdout.splitlines()[0]
    encs = run([str(env.FFMPEG), "-hide_banner", "-encoders"]).stdout
    have = [e for e in ("h264_nvenc", "hevc_nvenc", "av1_nvenc") if e in encs]
    rec("PASS" if "h264_nvenc" in have else "FAIL", "ffmpeg + NVENC encoders", f"{ver[:40]} | {', '.join(have)}")
    with tempfile.TemporaryDirectory() as td:
        r = run([str(env.FFMPEG), "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-t", "1",
                 "-c:v", "h264_nvenc", "-y", str(Path(td) / "t.mp4")])
        rec("PASS" if r.returncode == 0 else "FAIL", "NVENC test encode (1080p)", r.stderr.strip()[:120])
        r = run([str(env.FFMPEG), "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-t", "1",
                 "-c:v", "hevc_nvenc", "-y", str(Path(td) / "t.mp4")])
        rec("PASS" if r.returncode == 0 else "WARN", "NVENC HEVC encode", r.stderr.strip()[:120])
        # libass (subtitle burn-in) present?
        rec("PASS" if "--enable-libass" in run([str(env.FFMPEG), "-version"]).stdout else "FAIL", "ffmpeg libass")


def check_libs() -> None:
    mods = ["geopandas", "shapely", "rasterio", "pyproj", "matplotlib", "numpy", "pandas", "scipy", "manim",
            "manimpango", "moviepy", "cairo", "PIL", "kokoro", "misaki", "soundfile", "faster_whisper", "ctranslate2",
            "pynvml", "yaml", "en_core_web_sm"]
    for m in mods:
        try:
            mod = importlib.import_module(m)
            rec("PASS", f"import {m}", str(getattr(mod, "__version__", "")))
        except Exception as e:  # noqa: BLE001
            rec("FAIL", f"import {m}", repr(e)[:120])


def check_gpu() -> None:
    try:
        import torch
    except Exception as e:  # noqa: BLE001
        rec("FAIL", "PyTorch", repr(e)[:120])
        return
    if not torch.cuda.is_available():
        rec("FAIL", "torch.cuda.is_available()", f"torch {torch.__version__}")
        return
    p = torch.cuda.get_device_properties(0)
    rec("PASS", "torch.cuda.is_available()", f"torch {torch.__version__} CUDA {torch.version.cuda} | {p.name} "
        f"{p.total_memory / 2**30:.1f} GB sm_{p.major}{p.minor}")
    x = torch.randn(2048, 2048, device="cuda", dtype=torch.float16)
    rec("PASS" if float((x @ x).abs().mean()) > 0 else "FAIL", "CUDA fp16 matmul")
    env.add_cuda_dlls()
    try:
        import ctranslate2
        n = ctranslate2.get_cuda_device_count()
        rec("PASS" if n > 0 else "FAIL", "CTranslate2 CUDA (faster-whisper)", f"{n} device(s)")
    except Exception as e:  # noqa: BLE001
        rec("FAIL", "CTranslate2 CUDA", repr(e)[:120])
    try:
        import pynvml
        pynvml.nvmlInit()
        h = pynvml.nvmlDeviceGetHandleByIndex(0)
        drv = pynvml.nvmlSystemGetDriverVersion()
        mem = pynvml.nvmlDeviceGetMemoryInfo(h)
        rec("PASS", "NVML", f"driver {drv}, {mem.used / 2**20:.0f}/{mem.total / 2**20:.0f} MiB used")
    except Exception as e:  # noqa: BLE001
        rec("WARN", "NVML", repr(e)[:120])


def check_assets() -> None:
    ne = env.GEODATA / "naturalearth"
    layers = [d.name for d in ne.iterdir() if d.is_dir()] if ne.exists() else []
    rec("PASS" if len(layers) >= 10 else "FAIL", "Natural Earth layers", f"{len(layers)} in {ne}")
    tiles = list((env.GEODATA / "dem" / "cop90").glob("*.tif"))
    rec("PASS" if len(tiles) >= 40 else "FAIL", "Copernicus DEM tiles", f"{len(tiles)}")
    fonts = list((env.KV_HOME / "assets" / "fonts").glob("*.ttf"))
    rec("PASS" if len(fonts) >= 5 else "FAIL", "fonts", ", ".join(f.stem.split("[")[0] for f in fonts))
    hf = env.MODELS / "hf" / "hub"
    rec("PASS" if (hf / "models--hexgrad--Kokoro-82M").exists() else "WARN", "Kokoro-82M weights cached",
        "downloads on first use otherwise")
    for size in ("medium", "small"):
        p = hf / f"models--Systran--faster-whisper-{size}"
        rec("PASS" if p.exists() else ("WARN" if size == "medium" else "SKIP"), f"Whisper {size} cached",
            "" if p.exists() else "downloads on first use")


def check_comfy() -> None:
    if not (env.COMFYUI / "main.py").exists():
        rec("FAIL", "ComfyUI", f"missing {env.COMFYUI}")
        return
    rev = run(["git", "-C", str(env.COMFYUI), "log", "-1", "--format=%h %cs"]).stdout.strip()
    rec("PASS", "ComfyUI checkout", rev)
    if not env.COMFY_PYTHON.exists():
        rec("FAIL", "ComfyUI venv", f"missing {env.COMFY_PYTHON}")
    else:
        r = run([str(env.COMFY_PYTHON), "-c", "import torch;print(torch.__version__, torch.cuda.is_available())"])
        rec("PASS" if r.stdout.strip().endswith("True") else "FAIL", "ComfyUI venv torch CUDA", r.stdout.strip())
    ck = env.COMFYUI / "models" / "checkpoints"
    for f, req in [("v1-5-pruned-emaonly.safetensors", True), ("sd_xl_base_1.0.safetensors", False)]:
        p = ck / f
        rec("PASS" if p.exists() else ("FAIL" if req else "SKIP"), f"checkpoint {f}",
            f"{p.stat().st_size / 2**30:.2f} GB" if p.exists() else ("" if req else "not downloaded (user choice)"))


def check_optional() -> None:
    try:
        from pipeline.tts import gemini_key
        gemini_key()  # never printed
        rec("PASS", "GEMINI_API_KEY (Gemini TTS)", "set")
    except Exception:  # noqa: BLE001
        rec("WARN", "GEMINI_API_KEY (Gemini TTS)", "not set: Kokoro only")
    rec("SKIP", "Blender", "not installed (user choice, 2026-10-18)")
    rec("SKIP", "Remotion", "not installed: manim + ffmpeg cover the needs (see video/README.md)")


def deep() -> None:
    from pipeline import subtitles, tts
    from pipeline.gpumon import GpuMonitor
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "t.wav"
        with GpuMonitor("kokoro") as m:
            d = tts.synth("The armies of Travancore marched north.", wav, backend="kokoro")
        rec("PASS" if d > 1 else "FAIL", "Kokoro synth on GPU", f"{d:.1f}s audio in {m.seconds:.1f}s, peak {m.peak_mib:.0f} MiB")
        tts._pipe = None
        with GpuMonitor("whisper") as m:
            words = subtitles.transcribe(wav)
        text = " ".join(w[2] for w in words)
        rec("PASS" if "Travancore" in text else "WARN", "Whisper medium on CUDA",
            f"{text!r} in {m.seconds:.1f}s, peak {m.peak_mib:.0f} MiB")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rec("PASS" if env.KV_HOME.exists() else "FAIL", "KV_HOME", str(env.KV_HOME))
    for f in (check_python, check_binaries, check_libs, check_gpu, check_assets, check_comfy, check_optional):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            rec("FAIL", f.__name__, repr(e)[:160])
    if a.deep:
        try:
            deep()
        except Exception as e:  # noqa: BLE001
            rec("FAIL", "deep GPU tests", repr(e)[:160])
    if a.json:
        print(json.dumps(RESULTS, indent=1))
    else:
        w = max(len(n) for _, n, _ in RESULTS)
        for s, n, d in RESULTS:
            print(f"[{s:4}] {n:<{w}}  {d}")
        counts = {s: sum(1 for r in RESULTS if r[0] == s) for s in ("PASS", "WARN", "FAIL", "SKIP")}
        print("\n" + "  ".join(f"{k} {v}" for k, v in counts.items()))
    return 1 if any(s == "FAIL" for s, _, _ in RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main())
