"""Build image prompts from the house styles in video/style/image_prompts.yaml, and file downloaded images.

    python video/pipeline/prompts.py --example smoke_test_title                 # print a full prompt
    python video/pipeline/prompts.py --style period_oil --subject "Subject: ..." [--year 1790] [--avoid horses]
    python video/pipeline/prompts.py --ingest <Downloads/file.png> --out <assets/.../name.png> --prompt-file p.txt \
        --model "Gemini app, Flash, thinking High"

Gemini (the app at gemini.google.com, driven in the built-in browser) is the main illustration source; SD 1.5 via
imagegen.py is the offline fallback. The same prompt text works for both, though SD 1.5 follows it loosely.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

CFG = yaml.safe_load((env.VIDEO / "style" / "image_prompts.yaml").read_text(encoding="utf-8"))


def build(subject: str, style: str = "period_oil", painted_year: int | None = None,
          extra_avoid: list[str] | None = None) -> str:
    st = CFG["styles"][style]
    vals = dict(st.get("defaults", {}))
    if painted_year:
        vals["painted_year"] = painted_year
    vals["extra_avoid"] = "".join(f", {a}" for a in (extra_avoid or [])) or vals.get("extra_avoid", "")
    parts = [st["frame"], subject.strip(), st["figures"], st["technique"], st["palette"], st["ageing"], st["avoid"]]
    return " ".join(p.format(**vals).strip() for p in parts)


def example(name: str) -> str:
    ex = CFG["examples"][name]
    avoid = [a.strip() for a in ex.get("extra_avoid", "").split(",") if a.strip()]
    return build(ex["subject"], ex["style"], ex.get("painted_year"), avoid)


def ingest(src: Path, out: Path, prompt: str, model: str, note: str = "") -> Path:
    """Move a downloaded image into the assets and write its .json prompt record."""
    from PIL import Image
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), out)
    with Image.open(out) as im:
        size = list(im.size)
    out.with_suffix(".json").write_text(json.dumps({
        "prompt": prompt, "model": model, "original_filename": src.name, "seed": None, "size": size,
        "downloaded": dt.date.today().isoformat(), "note": note}, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--example")
    ap.add_argument("--style", default="period_oil")
    ap.add_argument("--subject")
    ap.add_argument("--year", type=int)
    ap.add_argument("--avoid", nargs="*", default=[])
    ap.add_argument("--ingest", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--prompt-file", type=Path)
    ap.add_argument("--model", default="Gemini app")
    a = ap.parse_args()
    if a.ingest:
        print(ingest(a.ingest, a.out, a.prompt_file.read_text(encoding="utf-8"), a.model))
    elif a.example:
        print(example(a.example))
    else:
        print(build(a.subject, a.style, a.year, a.avoid))
