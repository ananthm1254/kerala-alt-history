"""Narrate a whole video script paragraph by paragraph, with gaps for the title and chapter cards.

    python video/pipeline/narrate.py <slug> --backend kokoro|gemini [--speed 0.93] [--force] [--only 3,7]
    python video/pipeline/narrate.py <slug> --backend kokoro --check     # Whisper name check of the cached takes
    python video/pipeline/narrate.py <slug> --backend kokoro --words     # word times for beats and subtitles

Reads video/scripts/<slug>.md: the paragraphs after "# Narration" (HTML comments skipped) and the chapter markers
`<!-- CHAPTER <id>: <title> -->`. Each paragraph is synthesised on its own (Gemini: one API call with Whisper name
checks and retakes, tts.synth_gemini) and cached as KV_HOME/assets/generated/<slug>/voice_<backend>/pNN.wav with the
text's hash, so editing one paragraph re-voices only that one. Then it assembles:
    narration_<backend>.wav     paragraphs joined by PARA_GAP, with TITLE_GAP after the cold open and CARD_GAP before
                                each chapter (the cards are shown in those gaps; the picture's timing follows this file)
    narration_<backend>.json    per paragraph: chapter, start, end, text; per chapter: card start/end
    narration_<backend>.names.json  Gemini only: the name-check report per paragraph
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env, tts  # noqa: E402

PARA_GAP = 0.6    # s between paragraphs
TITLE_GAP = 7.0   # s after the cold open, for the title card
CARD_GAP = 4.0    # s before each chapter's first paragraph, for its chapter card


def parse(slug: str) -> list[dict]:
    md = (env.VIDEO / "scripts" / f"{slug}.md").read_text(encoding="utf-8")
    body = md.split("# Narration", 1)[1]
    paras, chapter = [], {"id": "0", "title": ""}
    for block in [b.strip() for b in body.split("\n\n") if b.strip()]:
        m = re.match(r"<!--\s*CHAPTER\s+(\S+):\s*(.*?)\s*-->", block)
        if m:
            chapter = {"id": m.group(1), "title": m.group(2)}
            continue
        if block.startswith("<!--"):
            continue
        paras.append({"n": len(paras) + 1, "chapter": chapter["id"], "chapter_title": chapter["title"],
                      "text": " ".join(block.split())})
    return paras


def check(slug: str, backend: str, paras: list[dict]) -> None:
    """Whisper each cached paragraph and report the lexicon names (respell and pronounce keys) not heard right.
    Writes narration_<backend>.names.json (for Gemini this replaces the per-take report with a final check)."""
    from pipeline import subtitles
    table = tts._respell_table()
    for word in tts.lexicon():  # Kokoro-only names get a plain check too
        table.setdefault(word, {"say": None, "heard_ok": []})
    vdir = env.GEN_ASSETS / slug / f"voice_{backend}"
    report, misses = {}, 0
    for p in paras:
        heard = " ".join(w[2] for w in subtitles.transcribe(vdir / f"p{p['n']:02d}.wav"))
        bad = []
        for name, v in table.items():
            if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", p["text"]):
                key = tts._norm(name.split()[-1])
                ok = set(v["heard_ok"]) | {key}
                import difflib
                if not any(w in ok or difflib.SequenceMatcher(None, w, key).ratio() >= 0.85
                           for w in (tts._norm(x) for x in heard.split())):
                    bad.append(name)
        misses += len(bad)
        report[p["n"]] = {"missed": bad, "heard": heard}
        if bad:
            print(f"p{p['n']:02d} missed {bad}: {heard[:150]}")
    subtitles._model = None
    out = env.GEN_ASSETS / slug / f"narration_{backend}.names.json"
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{misses} misses in {len(paras)} paragraphs -> {out}")


def words(slug: str, backend: str) -> Path:
    """Word times for the assembled narration: Whisper on each cached paragraph, aligned to the paragraph's
    script text (the script's spelling wins), offset by the paragraph's start in narration_<backend>.json.
    Writes narration_<backend>.words.json: [[start, end, word, paragraph], ...] in narration seconds."""
    from pipeline import subtitles
    out_dir = env.GEN_ASSETS / slug
    timing = json.loads((out_dir / f"narration_{backend}.json").read_text(encoding="utf-8"))
    vdir = out_dir / f"voice_{backend}"
    allw = []
    for p in timing["paragraphs"]:
        ws = subtitles.align(subtitles.transcribe(vdir / f"p{p['n']:02d}.wav"), p["text"])
        allw += [[round(a + p["start"], 3), round(b + p["start"], 3), w, p["n"]] for a, b, w in ws]
    subtitles._model = None
    out = out_dir / f"narration_{backend}.words.json"
    out.write_text(json.dumps(allw, ensure_ascii=False), encoding="utf-8")
    print(f"{len(allw)} words -> {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--backend", required=True, choices=["kokoro", "gemini"])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", help="comma-separated paragraph numbers to (re)voice")
    ap.add_argument("--speed", type=float, default=0.93, help="Kokoro speed (0.93: a measured documentary pace)")
    ap.add_argument("--check", action="store_true", help="only run the Whisper name check on cached takes")
    ap.add_argument("--words", action="store_true", help="only write word times (Whisper per paragraph)")
    a = ap.parse_args()
    paras = parse(a.slug)
    if a.check:
        env.add_cuda_dlls()
        return check(a.slug, a.backend, paras)
    if a.words:
        env.add_cuda_dlls()
        words(a.slug, a.backend)
        return
    out_dir = env.GEN_ASSETS / a.slug
    vdir = out_dir / f"voice_{a.backend}"
    vdir.mkdir(parents=True, exist_ok=True)
    only = {int(x) for x in a.only.split(",")} if a.only else None
    names = {}
    names_file = out_dir / f"narration_{a.backend}.names.json"
    if names_file.exists():
        names = {int(k): v for k, v in json.loads(names_file.read_text(encoding="utf-8")).items()}
    t0 = time.time()
    for p in paras:
        wav, meta = vdir / f"p{p['n']:02d}.wav", vdir / f"p{p['n']:02d}.json"
        key = p["text"] + (f"|speed={a.speed}" if a.backend == "kokoro" else "")
        h = hashlib.sha1(key.encode()).hexdigest()[:12]
        cached = wav.exists() and meta.exists() and json.loads(meta.read_text())["hash"] == h
        if (cached and not a.force and not (only and p["n"] in only)) or (only and p["n"] not in only):
            continue
        t1 = time.time()
        if a.backend == "kokoro":
            dur = tts.synth_kokoro(p["text"], wav, speed=a.speed)
        else:
            dur = tts.synth_gemini(p["text"], wav)
            rep = json.loads(wav.with_suffix(".names.json").read_text(encoding="utf-8"))
            names[p["n"]] = rep[0] if rep else {}
            names_file.write_text(json.dumps(names, indent=1, ensure_ascii=False), encoding="utf-8")
        meta.write_text(json.dumps({"hash": h, "seconds": round(dur, 2)}))
        print(f"p{p['n']:02d} {dur:6.1f}s audio in {time.time() - t1:5.1f}s  {p['text'][:60]}", flush=True)

    # assemble
    sr = tts.SR
    pieces, timing, t, chapters, last_ch = [], [], 0.0, [], None
    for p in paras:
        wav = vdir / f"p{p['n']:02d}.wav"
        if not wav.exists():
            raise SystemExit(f"missing {wav}; run without --only first")
        if p["chapter"] != last_ch:
            if last_ch is not None:  # a card gap before every chapter but the cold open
                gap = TITLE_GAP if last_ch == "0" else CARD_GAP
                if last_ch == "0":
                    chapters.append({"id": "title", "start": round(t, 3), "end": round(t + gap, 3)})
                    pieces.append(np.zeros(int(gap * sr), np.float32))
                    t += gap
                    gap = CARD_GAP
                chapters.append({"id": p["chapter"], "title": p["chapter_title"], "start": round(t, 3),
                                 "end": round(t + gap, 3)})
                pieces.append(np.zeros(int(gap * sr), np.float32))
                t += gap
            last_ch = p["chapter"]
        elif pieces:
            pieces.append(np.zeros(int(PARA_GAP * sr), np.float32))
            t += PARA_GAP
        x, fs = sf.read(wav, dtype="float32")
        assert fs == sr
        pieces.append(x)
        timing.append({"n": p["n"], "chapter": p["chapter"], "start": round(t, 3), "end": round(t + len(x) / sr, 3),
                       "text": p["text"]})
        t += len(x) / sr
    full = np.concatenate(pieces)
    peak = float(np.abs(full).max())
    full = full * (10 ** (-8 / 20) / peak)  # narration peaks at -8 dBFS (STYLE.md, Output)
    out = out_dir / f"narration_{a.backend}.wav"
    sf.write(out, full, sr)
    (out_dir / f"narration_{a.backend}.json").write_text(json.dumps(
        {"slug": a.slug, "backend": a.backend, "speed": a.speed if a.backend == "kokoro" else None, "seconds": round(t, 2), "chapters": chapters, "paragraphs": timing},
        indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{out}: {t / 60:.2f} min ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
