"""Narration with Kokoro-82M (Apache-2.0) on the GPU.

    python video/pipeline/tts.py --text "..." --out narration.wav [--voice bm_george] [--speed 1.0]

Names are respelled for pronunciation from video/style/lexicon.yaml before synthesis
(Kokoro/misaki syntax: [Thrissur](/tɹˈɪʃʊɹ/)). Check every new name by ear or with the Whisper round trip in
subtitles.py, and add it to the lexicon.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

SR = 24000
VOICE = "bm_george"  # British male; alternatives: bm_fable, bm_lewis, am_michael, bf_emma
_pipe = None


def lexicon() -> dict[str, str]:
    p = env.VIDEO / "style" / "lexicon.yaml"
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("pronounce", {}) if p.exists() else {}


def apply_lexicon(text: str) -> str:
    for word, ipa in sorted(lexicon().items(), key=lambda kv: -len(kv[0])):
        text = re.sub(rf"(?<![\w\[]){re.escape(word)}(?![\w\]])", f"[{word}](/{ipa}/)", text)
    return text


def synth(text: str, out: Path, voice: str = VOICE, speed: float = 1.0, pause_s: float = 0.25) -> float:
    """Write a 24 kHz mono wav; returns its duration in seconds."""
    global _pipe
    import soundfile as sf
    from kokoro import KPipeline
    if _pipe is None:
        _pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M", device="cuda")
    gap = np.zeros(int(pause_s * SR), dtype=np.float32)
    parts = []
    for _, _, audio in _pipe(apply_lexicon(text), voice=voice, speed=speed, split_pattern=r"\n+"):
        parts += [audio.numpy().astype(np.float32), gap]
    wav = np.concatenate(parts[:-1]) if parts else np.zeros(SR, np.float32)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, wav, SR)
    return len(wav) / SR


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--voice", default=VOICE)
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    print(f"{synth(a.text, a.out, a.voice, a.speed):.2f}s -> {a.out}")
