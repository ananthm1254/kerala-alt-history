"""Narration: Gemini TTS (the channel voice; API, needs GEMINI_API_KEY) or Kokoro-82M (local, GPU, Apache-2.0).

    python video/pipeline/tts.py --text "..." --out narration.wav                 # Gemini, Charon (default)
    python video/pipeline/tts.py --backend kokoro --text "..." --out narration.wav [--voice bm_george] [--speed 1.0]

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


def _respell_table() -> dict[str, dict]:
    """lexicon `respell:` entries, as {name: {"say": str | None, "heard_ok": [lowercase words]}}."""
    out = {}
    for name, v in (_lex().get("respell") or {}).items():
        v = v if isinstance(v, dict) else {"say": v}
        out[name] = {"say": v.get("say"), "heard_ok": [w.lower() for w in v.get("heard_ok", [])]}
    return out


def _norm(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower())


def name_check(script: str, heard: str) -> list[str]:
    """Names from the lexicon in `script` that Whisper did not hear acceptably in `heard`. A name passes if its last
    word is heard exactly, as a listed heard_ok spelling, or as a close match (difflib ratio >= 0.85)."""
    import difflib
    words = [_norm(w) for w in heard.split()]
    bad = []
    for name, v in _respell_table().items():
        if not re.search(rf"(?<!\w){re.escape(name)}(?!\w)", script):
            continue
        key = _norm(name.split()[-1])
        ok = set(v["heard_ok"]) | {key}
        if not any(w in ok or difflib.SequenceMatcher(None, w, key).ratio() >= 0.85 for w in words):
            bad.append(name)
    return bad


def _gemini_call(para: str, voice: str, style: str, model: str) -> np.ndarray:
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
    return np.frombuffer(base64.b64decode(inline["data"]), dtype="<i2").astype(np.float32) / 32768


def synth_gemini(text: str, out: Path, voice: str = GEMINI_VOICE, style: str = GEMINI_STYLE,
                 model: str = GEMINI_MODEL, pause_s: float = 0.25, max_takes: int = 3) -> float:
    """One API call per paragraph; 24 kHz 16-bit PCM back, joined with pauses.

    The TTS models take no system instruction, so delivery is a short "Say ...:" prefix (only 2.5 obeys it; 3.8 reads
    it aloud), and names are respelled inside the spoken text from the lexicon's `respell:` table. Gemini varies a lot
    between calls (the same text gave "Travancore" and "Travencourt"), so each paragraph is checked with Whisper and
    retaken, up to max_takes, until every lexicon name in it is heard correctly; the take with the fewest misses wins.
    A paragraph still failing is reported (printed, and in `<out>.names.json`) for a listen by ear.
    """
    import tempfile

    import soundfile as sf
    from pipeline import subtitles
    gap = np.zeros(int(pause_s * SR), dtype=np.float32)
    parts, report = [], []
    table = _respell_table()
    for para in [p.strip() for p in text.split("\n") if p.strip()]:
        spoken = para
        for name, v in sorted(table.items(), key=lambda kv: -len(kv[0])):
            if v["say"]:
                spoken = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", v["say"], spoken)
        needs_check = any(re.search(rf"(?<!\w){re.escape(n)}(?!\w)", para) for n in table)
        best, take = None, 0
        for take in range(1, max_takes + 1):
            pcm = _gemini_call(spoken, voice, style, model)
            if not needs_check:
                best = (0, pcm, [], "")
                break
            with tempfile.TemporaryDirectory() as td:
                f = Path(td) / "take.wav"
                sf.write(f, pcm, SR)
                heard = " ".join(w[2] for w in subtitles.transcribe(f))
            bad = name_check(para, heard)
            if best is None or len(bad) < best[0]:
                best = (len(bad), pcm, bad, heard)
            if not bad:
                break
        report.append({"paragraph": para[:80], "takes": take, "missed": best[2], "heard": best[3]})
        if best[2]:
            print(f"  [tts] still misheard after {take} takes: {best[2]} in {para[:60]!r}")
        parts += [best[1], gap]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".names.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return _write(np.concatenate(parts[:-1]), out)


DEFAULT_BACKEND = "gemini"  # channel voice: Gemini 2.5 Flash TTS, Charon, narrator style (user's choice 2026-10-18)


def synth(text: str, out: Path, voice: str | None = None, speed: float = 1.0, backend: str | None = None) -> float:
    """Write a 24 kHz mono wav; returns its duration in seconds."""
    if (backend or DEFAULT_BACKEND) == "gemini":
        return synth_gemini(text, out, voice or GEMINI_VOICE)
    return synth_kokoro(text, out, voice or VOICE, speed)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--backend", default=None, choices=["kokoro", "gemini"], help="default: gemini")
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    print(f"{synth(a.text, a.out, a.voice, a.speed, a.backend):.2f}s -> {a.out}")
