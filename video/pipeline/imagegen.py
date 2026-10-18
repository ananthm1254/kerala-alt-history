"""Generate illustrations with ComfyUI (separate venv, low-VRAM mode) through its HTTP API.

    python video/pipeline/imagegen.py --prompt "..." --out <png> [--model sd15|sdxl] [--seed 1757]

Starts ComfyUI if it is not already listening on 127.0.0.1:8188 and leaves it running unless --stop.
Workflows are built here in API format; the GUI (launch_comfyui.ps1) is for experimenting.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

HOST = "http://127.0.0.1:8188"

MODELS = {
    # name: (checkpoint file, base width, base height, hires scale, steps, cfg, sampler, scheduler)
    "sd15": ("v1-5-pruned-emaonly.safetensors", 912, 512, 1.5, 28, 7.0, "dpmpp_2m", "karras"),
    "sdxl": ("sd_xl_base_1.0.safetensors", 1344, 768, 1.0, 30, 6.5, "dpmpp_2m", "karras"),
}
NEGATIVE = ("text, watermark, signature, logo, modern clothing, cars, buildings with glass, blurry, lowres, "
            "jpeg artifacts, deformed, extra limbs, bad anatomy, cropped")


def up() -> bool:
    try:
        urllib.request.urlopen(HOST + "/system_stats", timeout=2)
        return True
    except Exception:
        return False


def start_server(timeout: float = 240) -> subprocess.Popen | None:
    if up():
        return None
    log = open(env.KV_HOME / "comfyui.log", "w")
    p = subprocess.Popen([str(env.COMFY_PYTHON), "main.py", "--lowvram", "--listen", "127.0.0.1", "--port", "8188",
                          "--disable-auto-launch", "--preview-method", "none"],
                         cwd=env.COMFYUI, stdout=log, stderr=subprocess.STDOUT)
    t = time.time()
    while time.time() - t < timeout:
        if up():
            return p
        if p.poll() is not None:
            raise RuntimeError(f"ComfyUI exited; see {env.KV_HOME / 'comfyui.log'}")
        time.sleep(2)
    raise TimeoutError("ComfyUI did not start")


def workflow(prompt: str, model: str, seed: int, negative: str = NEGATIVE) -> dict:
    ckpt, w, h, scale, steps, cfg, sampler, sched = MODELS[model]
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                                                    "latent_image": ["4", 0], "seed": seed, "steps": steps,
                                                    "cfg": cfg, "sampler_name": sampler, "scheduler": sched,
                                                    "denoise": 1.0}},
    }
    last = "5"
    if scale > 1:  # hires fix: upscale the latent and re-sample at partial denoise
        wf["6"] = {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["5", 0], "upscale_method": "bislerp",
                                                               "scale_by": scale}}
        wf["7"] = {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                                                        "latent_image": ["6", 0], "seed": seed + 1, "steps": 20,
                                                        "cfg": cfg, "sampler_name": sampler, "scheduler": sched,
                                                        "denoise": 0.5}}
        last = "7"
    wf["8"] = {"class_type": "VAEDecodeTiled", "inputs": {"samples": [last, 0], "vae": ["1", 2], "tile_size": 512,
                                                          "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}}
    wf["9"] = {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "kv"}}
    return wf


def generate(prompt: str, out: Path, model: str = "sd15", seed: int = 1757, negative: str = NEGATIVE) -> Path:
    cid = str(uuid.uuid4())
    body = json.dumps({"prompt": workflow(prompt, model, seed, negative), "client_id": cid}).encode()
    req = urllib.request.Request(HOST + "/prompt", body, {"Content-Type": "application/json"})
    pid = json.loads(urllib.request.urlopen(req).read())["prompt_id"]
    while True:
        hist = json.loads(urllib.request.urlopen(f"{HOST}/history/{pid}").read())
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st, indent=1)[:2000])
            if st.get("completed"):
                break
        time.sleep(1)
    img = hist[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(urllib.request.urlopen(f"{HOST}/view?{q}").read())
    out.with_suffix(".json").write_text(json.dumps({"prompt": prompt, "negative": negative, "model": model,
                                                    "checkpoint": MODELS[model][0], "seed": seed}, indent=2))
    return out


def free() -> None:
    """Ask a running ComfyUI to unload its models (frees VRAM for TTS/Whisper without stopping the server)."""
    if up():
        req = urllib.request.Request(HOST + "/free", json.dumps({"unload_models": True, "free_memory": True}).encode(),
                                     {"Content-Type": "application/json"})
        urllib.request.urlopen(req)


def stop_server(p: subprocess.Popen | None) -> None:
    """Stop ComfyUI if this process started it; otherwise just unload its models."""
    if p is None:
        free()
        return
    p.terminate()
    p.wait(30)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--model", default="sd15", choices=MODELS)
    ap.add_argument("--seed", type=int, default=1757)
    ap.add_argument("--stop", action="store_true", help="stop ComfyUI afterwards if this call started it")
    a = ap.parse_args()
    proc = start_server()
    print(generate(a.prompt, a.out, a.model, a.seed))
    if a.stop:
        stop_server(proc)
