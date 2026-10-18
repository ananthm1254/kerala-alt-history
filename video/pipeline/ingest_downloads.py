"""File one NEW Gemini download from ~/Downloads into a video's images, with its .json record (prompts.py --ingest).

    python video/pipeline/ingest_downloads.py <slug> <image-id> <gemini-chat-id> [--wait 180]
        [--note "reference: fort-cochin-daniell, https://commons.wikimedia.org/..."]

Run it right after clicking "Download full-sized image". It waits for a candidate: a Gemini_Generated_*.png, or a
finished *.tmp (the desktop app's built-in browser sometimes leaves completed downloads unrenamed while its save
prompt is open). A candidate must be a complete 2752x1536 PNG whose checksum has not been filed before; repeat
copies of an already-filed image (same picture downloaded twice) are moved to images/_archive/dupes. The image is
filed as KV_HOME/assets/generated/<slug>/images/<id>_gemini.png with the prompt from prompts/<id>.txt; the 16:9 crop
is made later by the build script.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import time
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env, prompts  # noqa: E402

DL = Path.home() / "Downloads"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main(slug: str, iid: str, chat: str, wait_s: float, note: str = "") -> int:
    G = env.GEN_ASSETS / slug
    imgs = G / "images"
    ledger = imgs / "_ingested_md5.txt"
    dupes = imgs / "_archive" / "dupes"
    dupes.mkdir(parents=True, exist_ok=True)
    seen = set(ledger.read_text().split()) if ledger.exists() else set()
    seen |= {md5(p) for p in imgs.glob("*_gemini.png")}
    t0 = time.time()
    while time.time() - t0 < wait_s:
        cands = sorted([p for p in DL.iterdir() if p.is_file() and (
            (p.name.startswith("Gemini_Generated") and p.suffix == ".png") or p.suffix == ".tmp")],
            key=lambda p: p.stat().st_mtime, reverse=True)
        for p in cands:
            try:
                if time.time() - p.stat().st_mtime < 2:  # still being written
                    continue
                with Image.open(p) as im:
                    im.load()
                    if im.format != "PNG" or im.size != (2752, 1536):
                        continue
            except Exception:
                continue
            h = md5(p)
            if h in seen:
                shutil.move(str(p), dupes / f"{h[:8]}_{p.name}")
                continue
            src = p if p.suffix == ".png" else p.rename(p.with_name(f"Gemini_Generated_{iid}_from_tmp.png"))
            out = imgs / f"{iid}_gemini.png"
            prompts.ingest(src, out, (G / "prompts" / f"{iid}.txt").read_text(encoding="utf-8"),
                           f"Gemini app, Flash, thinking High (chat {chat})", note)
            with open(ledger, "a") as f:
                f.write(h + "\n")
            print(f"filed {iid} from {p.name} -> {out}")
            return 0
        time.sleep(3)
    print(f"no new download for {iid} after {wait_s:.0f} s")
    return 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("image_id")
    ap.add_argument("chat_id")
    ap.add_argument("--wait", type=float, default=180)
    ap.add_argument("--note", default="", help="e.g. the reference picture the painting was modelled on")
    a = ap.parse_args()
    sys.exit(main(a.slug, a.image_id, a.chat_id, a.wait, a.note))
