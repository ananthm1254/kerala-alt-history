#!/usr/bin/env bash
# Rebuild the video toolchain in KV_HOME (Git Bash on Windows). No admin rights; nothing system-wide.
# Downloads about 12 GB (PyTorch twice from the uv cache, SD 1.5, Whisper, Kokoro, geodata). Re-runnable.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
KV="${KV_HOME:-$HOME/kerala-video}"
export UV_PYTHON_INSTALL_DIR="$KV/python" UV_CACHE_DIR="$KV/uv-cache"
mkdir -p "$KV/tools" "$KV/downloads"
cd "$KV/downloads"

# uv (standalone) and Python 3.11
[ -x "$KV/tools/uv/uv.exe" ] || { curl -sSL -o uv.zip https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip
  mkdir -p "$KV/tools/uv" && unzip -oq uv.zip -d "$KV/tools/uv"; }
UV="$KV/tools/uv/uv.exe"
"$UV" python install 3.11

# ffmpeg with NVENC + libass (BtbN GPL build; pick the newest nX.Y release zip if 8.1 is gone)
[ -x "$KV/tools/ffmpeg/bin/ffmpeg.exe" ] || { curl -sSL -o ffmpeg.zip https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n8.1-latest-win64-gpl-8.1.zip
  unzip -oq ffmpeg.zip -d "$KV/tools/" && mv "$KV"/tools/ffmpeg-n8.1* "$KV/tools/ffmpeg"; }

# main env
[ -d "$KV/.venv" ] || "$UV" venv --python 3.11 "$KV/.venv"
"$UV" pip install --python "$KV/.venv/Scripts/python.exe" -r "$REPO/video/requirements-torch.txt"
"$UV" pip install --python "$KV/.venv/Scripts/python.exe" -r "$REPO/video/requirements.txt"

# ComfyUI in its own env
[ -d "$KV/tools/ComfyUI" ] || git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git "$KV/tools/ComfyUI"
[ -d "$KV/.venv-comfy" ] || "$UV" venv --python 3.11 "$KV/.venv-comfy"
"$UV" pip install --python "$KV/.venv-comfy/Scripts/python.exe" -r "$REPO/video/requirements-torch.txt"
"$UV" pip install --python "$KV/.venv-comfy/Scripts/python.exe" -r "$KV/tools/ComfyUI/requirements.txt"

# SD 1.5 checkpoint (CreativeML OpenRAIL-M), 4.27 GB
CK="$KV/tools/ComfyUI/models/checkpoints/v1-5-pruned-emaonly.safetensors"
[ -f "$CK" ] || curl -sSL -C - -o "$CK" https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5/resolve/main/v1-5-pruned-emaonly.safetensors
echo "6ce0161689b3853acaa03779ec93eafe75a02f4ced659bee03f50797806fa2fa *$CK" | sha256sum -c -

# geodata + fonts; Kokoro and Whisper weights download on first use (into KV_HOME/models/hf)
"$KV/.venv/Scripts/python.exe" "$REPO/video/pipeline/fetch_assets.py"
"$KV/.venv/Scripts/python.exe" "$REPO/video/check_setup.py" --deep
