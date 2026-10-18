"""Paths and environment for the video pipeline.

Heavy files (venv, tools, model weights, geodata, renders) live OUTSIDE the OneDrive-synced repo,
in KV_HOME (default C:\\Users\\<you>\\kerala-video). The repo's video/ folder holds only code and docs.

Import this module first in every pipeline script: it sets the model-cache variables and puts
ffmpeg and torch's CUDA DLLs on the path before anything else loads.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VIDEO = REPO / "video"
KV_HOME = Path(os.environ.get("KV_HOME", Path.home() / "kerala-video"))

TOOLS = KV_HOME / "tools"
FFMPEG = TOOLS / "ffmpeg" / "bin" / "ffmpeg.exe"
FFPROBE = TOOLS / "ffmpeg" / "bin" / "ffprobe.exe"
COMFYUI = TOOLS / "ComfyUI"
COMFY_PYTHON = KV_HOME / ".venv-comfy" / "Scripts" / "python.exe"
MODELS = KV_HOME / "models"
GEODATA = KV_HOME / "assets" / "geodata"
GEN_ASSETS = KV_HOME / "assets" / "generated"   # SD images, TTS audio
RENDERS = KV_HOME / "renders"                   # intermediate clips (manim, matplotlib frames)
OUTPUT = KV_HOME / "output"                     # final masters

os.environ.setdefault("HF_HOME", str(MODELS / "hf"))
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ["PATH"] = str(FFMPEG.parent) + os.pathsep + os.environ.get("PATH", "")
# moviepy/imageio look for this variable
os.environ.setdefault("IMAGEIO_FFMPEG_EXE", str(FFMPEG))


def add_cuda_dlls() -> None:
    """Let CTranslate2 (faster-whisper) find cuBLAS 12 / cuDNN 9 shipped inside the torch wheel."""
    if sys.platform != "win32":
        return
    try:
        import torch  # noqa: F401  (loading torch registers its lib dir)
        lib = Path(torch.__file__).parent / "lib"
        os.add_dll_directory(str(lib))
        os.environ["PATH"] = str(lib) + os.pathsep + os.environ["PATH"]
    except Exception:
        pass


def ensure_dirs() -> None:
    for d in (GEODATA, GEN_ASSETS, RENDERS, OUTPUT, MODELS):
        d.mkdir(parents=True, exist_ok=True)
