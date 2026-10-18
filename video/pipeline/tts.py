"""Narration: Kokoro-82M (local, GPU, Apache-2.0) or Gemini TTS (API, needs GEMINI_API_KEY).

    python video/pipeline/tts.py --text "..." --out narration.wav [--voice bm_george] [--speed 1.0]
    python video/pipeline/tts.py --backend gemini --voice Charon --text "..." --out narration.wav

Kokoro: names are respelled from video/style/lexicon.yaml (misaki syntax [Thrissur](/tɹˈɪʃuːɹ/)).
Gemini: delivery is steered by a short "Say ...:" prefix (GEMINI_STYLE) and names are respelled in the spoken text
from the lexicon's `respell:` table (plain-English spellings such as "Lanwah"); it can't take IPA. Gemini output varies a little from
call to call, so keep the wav you approve rather than regenerating it.
Check every new name with the Whisper round trip in subtitles.py.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

SR = 24000
VOICE = "bm_george"  # Kokoro British male; alternatives: bm_fable, bm_lewis, am_michael, bf_emma
# 2.5 Flash TTS follows a "Say ...:" style direction; 3.8 Flash TTS reads any direction aloud (and rejects
# systemInstruction), so use it only with style="" (tested 2026-10-18).
GEMINI_MODEL = "gemini-2.5-flash-preview-tts"
GEMINI_VOICE = "Charon"
GEMINI_STYLE = "Say as a calm, measured British documentary narrator, unhurried"
_pipe = None


def _lex() -> dict:
    p = env.VIDEO / "style" / "lexicon.yaml"
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.exists() else {}


def lexicon() -> dict[str, str]:
    return _lex().get("pronounce", {})


def apply_lexicon(text: str) -> str:
    for word, ipa in sorted(lexicon().items(), key=lambda kv: -len(kv[0])):
        text = re.sub(rf"(?<![\w\[]){re.escape(word)}(?![\w\]])", f"[{word}](/{ipa}/)", text)
    return text


def _write(wav: np.ndarray, out: Path) -> float:
    import soundfile as sf
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, wav, SR)
    return len(wav) / SR


def synth_kokoro(text: str, out: Path, voice: str = VOICE, speed: float = 1.0, pause_s: float = 0.25) -> float:
    global _pipe
    from kokoro import KPipeline
    if _pipe is None:
        _pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M", device="cuda")
    gap = np.zeros(int(pause_s * SR), dtype=np.float32)
    parts = []
    for _, _, audio in _pipe(apply_lexicon(text), voice=voice, speed=speed, split_pattern=r"\n+"):
        parts += [audio.numpy().astype(np.float32), gap]
    return _write(np.concatenate(parts[:-1]) if parts else np.zeros(SR, np.float32), out)


def gemini_key() -> str:
    """GEMINI_API_KEY from the environment, else from the Windows user environment (set after the app started)."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                key = winreg.QueryValueEx(k, "GEMINI_API_KEY")[0]
        except OSError:
            key = None
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return key


def synth_gemini(text: str, out: Path, voice: str = GEMINI_VOICE, style: str = GEMINI_STYLE,
                 model: str = GEMINI_MODEL, pause_s: float = 0.25) -> float:
    """One API call per paragraph (keeps requests short); 24 kHz 16-bit PCM back, joined with pauses.
    The TTS models take no system instruction, so delivery is a short "Say ...:" prefix (only 2.5 obeys it; 3.8 reads
    it aloud), and names are respelled inside the spoken text from the lexicon's `respell:` table."""
    gap = np.zeros(int(pause_s * SR), dtype=np.float32)
    parts = []
    for para in [p.strip() for p in text.split("\n") if p.strip()]:
        for word, sp in sorted(_lex().get("respell", {}).items(), key=lambda kv: -len(kv[0])):
            para = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", sp, para)
        body = {"contents": [{"parts": [{"text": f"{style}: {para}" if style else para}]}],
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": gemini_key()})
        for attempt in range(3):
            try:
                resp = json.loads(urllib.request.urlopen(req, timeout=120).read())
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 2:  # free-tier rate limit: back off
                    time.sleep(30)
                    continue
                raise RuntimeError(f"Gemini TTS HTTP {e.code}: {e.read()[:300]!r}") from None
        inline = next(p["inlineData"] for p in resp["candidates"][0]["content"]["parts"] if "inlineData" in p)
        pcm = np.frombuffer(base64.b64decode(inline["data"]), dtype="<i2").astype(np.float32) / 32768
        parts += [pcm, gap]
    return _write(np.concatenate(parts[:-1]), out)


def synth(text: str, out: Path, voice: str | None = None, speed: float = 1.0, backend: str = "kokoro") -> float:
    """Write a 24 kHz mono wav; returns its duration in seconds."""
    if backend == "gemini":
        return synth_gemini(text, out, voice or GEMINI_VOICE)
    return synth_kokoro(text, out, voice or VOICE, speed)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--backend", default="kokoro", choices=["kokoro", "gemini"])
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    print(f"{synth(a.text, a.out, a.voice, a.speed, a.backend):.2f}s -> {a.out}")
