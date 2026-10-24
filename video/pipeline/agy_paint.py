"""Generate paintings headless with the Antigravity CLI (agy, Gemini image model) and file them like Gemini downloads.

    python video/pipeline/agy_paint.py <slug> <id> [<id> ...]     # prompts/<id>.txt -> images/<id>_gemini.png
    python video/pipeline/agy_paint.py <slug> --missing            # every prompt that has no image yet
        [--force] [--ref <picture>] [--no-ref] [--model gemini-3.8-flash-high] [--timeout 600]

Main illustration backend since 2026-10-21 (user decision); the browser method (Gemini app + ingest_downloads.py) is
the fallback, and SD 1.5 (imagegen.py) the offline one. agy's image tool takes a prompt, an aspect ratio, a name and
optional reference pictures (ImagePaths), and returns 1376x768; the image is upscaled 2x (Lanczos) to the browser
size, 2752x1536, so the build scripts' 16:9 crop works unchanged. agy's image sub-agent tends to paraphrase prompts,
so it is told to pass the prompt verbatim, and the prompt it actually sent is recorded in the .json next to the image.

References: a picture listed in `<slug>/references/references.yaml` with `used_by: <id>` is passed automatically
(or give one with `--ref`, for a single id), with REF_LINE put before the prompt unless the prompt already starts
with "Use the attached".
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env, prompts  # noqa: E402

AGY = Path(os.environ.get("LOCALAPPDATA", "")) / "agy" / "bin" / "agy.exe"
BRAIN = Path.home() / ".gemini" / "antigravity-cli" / "brain"
TARGET = (2752, 1536)  # the Gemini app's download size, which the build scripts' CROP expects
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}
REF_LINE = ("Use the attached picture only as the reference for the shape and setting of the place; leave out "
            "everything modern (railings, cars, wires, signs, modern people); keep the painting style below.")


def ask(prompt: str, iid: str, ref: Path | None) -> str:
    refs = f", ImagePaths [\"{ref}\"] (the reference picture)" if ref else ""
    return (f"Call your image generation tool exactly once, with AspectRatio 16:9, ImageName {iid}{refs}, and the "
            f"Prompt below copied character for character. Do not shorten, rephrase, summarise or add to it. If "
            f"an image sub-agent does the generating, tell it in so many words: this Prompt is final and was written "
            f"by the art director; pass it to generate_image exactly as given, do not write your own prompt, do not "
            f"describe the reference picture in words. Do nothing else: no files, no commands, no second image. "
            f"Reply only 'done'.\n\nPROMPT:\n{prompt}")


def find_ref(G: Path, iid: str) -> tuple[Path, dict] | None:
    y = G / "references" / "references.yaml"
    if not y.exists():
        return None
    for r in (yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("references", []):
        used = r.get("used_by") or []
        if iid in ([used] if isinstance(used, str) else used):
            return G / "references" / r["file"], r
    return None


def sent_prompt(since: float, iid: str) -> str | None:
    """The Prompt of the latest generate_image call for this ImageName in any agy transcript written since `since`
    (other agy sessions may be painting at the same time)."""
    best = None
    for t in BRAIN.glob("*/.system_generated/logs/transcript.jsonl"):
        if t.stat().st_mtime < since:
            continue
        for line in t.read_text(encoding="utf-8", errors="replace").splitlines():
            if '"generate_image"' not in line:
                continue
            try:
                calls = json.loads(line).get("tool_calls") or []
            except json.JSONDecodeError:
                continue
            for c in calls:
                args = c.get("args") or {} if c.get("name") == "generate_image" else {}
                p = args.get("Prompt")
                if p and iid in args.get("ImageName", ""):  # args are JSON-encoded strings
                    best = json.loads(p) if p.startswith('"') else p
    return best


def new_images(since: float, iid: str) -> list[Path]:
    """agy names its files <ImageName with _ for ->_<timestamp>.<ext>."""
    stem = iid.replace("-", "_").replace(".", "_").lower()
    return sorted((p for p in BRAIN.glob("*/*") if p.suffix.lower() in IMG_EXT and p.stat().st_mtime >= since
                   and p.stem.lower().replace("-", "_").startswith(stem)), key=lambda p: p.stat().st_mtime)


def paint(slug: str, iid: str, model: str, timeout: int, force: bool, ref_arg: Path | None, use_refs: bool) -> bool:
    G = env.GEN_ASSETS / slug
    prompt = (G / "prompts" / f"{iid}.txt").read_text(encoding="utf-8").strip()
    out = G / "images" / f"{iid}_gemini.png"
    if out.exists():
        if not force:
            print(f"{iid}: already has {out.name}; skipped (--force to redo)")
            return True
        arch = G / "images" / "_archive"
        arch.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        for p in (out, out.with_suffix(".json"), G / "images" / f"{iid}.png"):  # the old crop too, so it is remade
            if p.exists():
                shutil.move(str(p), arch / f"{p.stem}.{stamp}{p.suffix}")
    found = (ref_arg.resolve(), {"file": str(ref_arg)}) if ref_arg else (find_ref(G, iid) if use_refs else None)
    ref, meta = found if found else (None, {})
    if ref and not ref.exists():
        print(f"{iid}: reference {ref} not found")
        return False
    if ref and not prompt.startswith("Use the attached"):
        prompt = f"{REF_LINE}\n{prompt}"
    work = env.KV_HOME / "agy_paint" / slug
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time() - 1
    r = subprocess.run([str(AGY), "-p", ask(prompt, iid, ref), "--model", model, "--output-format", "json",
                        "--print-timeout", f"{timeout}s", "--dangerously-skip-permissions"],
                       cwd=work, capture_output=True, text=True, encoding="utf-8")
    imgs = new_images(t0, iid)
    if not imgs:
        print(f"{iid}: no image produced (exit {r.returncode}) {r.stderr.strip()[-400:]}")
        return False
    raw = imgs[-1]
    used = sent_prompt(t0, iid)
    with Image.open(raw) as im:
        src_size = im.size
        up = im.convert("RGB").resize(TARGET, Image.LANCZOS)
    tmp = work / f"{iid}_agy.png"
    up.save(tmp)
    note = (f"agy CLI image tool, {src_size[0]}x{src_size[1]} upscaled 2x (Lanczos) to {TARGET[0]}x{TARGET[1]}; "
            f"raw kept at {raw}")
    if ref:
        note += f"; reference: {meta.get('id', ref.stem)}, {meta.get('source', ref)}"
    if used and used.strip() != prompt:
        note += f"; agy CHANGED the prompt, sent: {used}"
    prompts.ingest(tmp, out, prompt, f"agy CLI ({model}, Gemini image tool)", note)
    flag = "" if not used else (" (prompt verbatim)" if used.strip() == prompt else " (PROMPT CHANGED: see .json)")
    print(f"{iid}: filed {out}  from {src_size[0]}x{src_size[1]} in {time.time() - t0:.0f} s"
          f"{' with reference ' + ref.name if ref else ''}{flag}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--missing", action="store_true", help="every prompts/<id>.txt without images/<id>_gemini.png")
    ap.add_argument("--force", action="store_true", help="redo existing images (old ones archived)")
    ap.add_argument("--ref", type=Path, help="reference picture for a single id (overrides references.yaml)")
    ap.add_argument("--no-ref", action="store_true", help="ignore references.yaml")
    ap.add_argument("--model", default="gemini-3.8-flash-high")
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    G = env.GEN_ASSETS / a.slug
    ids = list(a.ids)
    if a.missing:
        ids += [p.stem for p in sorted((G / "prompts").glob("*.txt"))
                if not p.stem.startswith("_") and not (G / "images" / f"{p.stem}_gemini.png").exists()]
    if not ids:
        print("nothing to paint")
        return 0
    if a.ref and len(ids) != 1:
        sys.exit("--ref takes exactly one id")
    failed = [i for i in ids if not paint(a.slug, i, a.model, a.timeout, a.force, a.ref, not a.no_ref)]
    if failed:
        print("failed: " + " ".join(failed) + "  (fallback: Gemini app in the browser + ingest_downloads.py)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
