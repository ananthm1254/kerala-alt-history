# Launch the ComfyUI GUI in low-VRAM mode (RTX 3050 Ti, 4 GB) at http://127.0.0.1:8188
# The build scripts start ComfyUI on their own through pipeline/imagegen.py; this is for experimenting by hand.
$kv = if ($env:KV_HOME) { $env:KV_HOME } else { Join-Path $env:USERPROFILE 'kerala-video' }
Set-Location (Join-Path $kv 'tools\ComfyUI')
& (Join-Path $kv '.venv-comfy\Scripts\python.exe') main.py --lowvram --listen 127.0.0.1 --port 8188 --preview-method auto
