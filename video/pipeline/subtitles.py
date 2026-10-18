"""Subtitles from narration audio with faster-whisper (CUDA), corrected against the script.

Whisper gives the timing; where its words align with the script, the script's spelling wins (names such as
Thrissur or Paliath Achan). Writes .srt (upload to YouTube as captions) and .ass (burned in by finalize.py).
Also prints a word-error check: a mismatch usually means Kokoro mispronounced a name, so fix the lexicon.

    python video/pipeline/subtitles.py --audio narration.wav --script script.txt --out subs [--offset 6.5]
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

PAL = yaml.safe_load((env.VIDEO / "style" / "palette.yaml").read_text(encoding="utf-8"))
MAX_CHARS = 42      # per line
MAX_CUE_S = 5.0
_model = None


def norm(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower())


def transcribe(audio: Path, model_size: str = "medium"):
    global _model
    env.add_cuda_dlls()
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel(model_size, device="cuda", compute_type="float16")
    segs, _ = _model.transcribe(str(audio), language="en", word_timestamps=True, vad_filter=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]


def align(words, script: str):
    """Replace Whisper's words by the script's where the sequences match; report the mismatch rate."""
    sw = script.split()
    a, b = [norm(w[2]) for w in words], [norm(x) for x in sw]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and (i2 - i1) == (j2 - j1)):
            out += [(words[i1 + k][0], words[i1 + k][1], sw[j1 + k]) for k in range(i2 - i1)]
        elif j2 > j1:
            # every script word is kept: spread the unmatched script words over the span Whisper heard there
            # (or a short slot at the boundary when Whisper heard nothing), weighted by length
            if i2 > i1:
                t0, t1 = words[i1][0], words[i2 - 1][1]
            else:
                t0 = out[-1][1] if out else (words[0][0] if words else 0.0)
                t1 = words[i1][0] if i1 < len(words) else t0 + 0.3 * (j2 - j1)
                t1 = max(t1, t0 + 0.05)
            lens = [len(x) + 1 for x in sw[j1:j2]]
            c = t0
            for x, n in zip(sw[j1:j2], lens):
                d = (t1 - t0) * n / sum(lens)
                out.append((round(c, 3), round(c + d, 3), x))
                c += d
        if tag != "equal":
            print(f"  whisper/script differ: {' '.join(w[2] for w in words[i1:i2])!r} vs {' '.join(sw[j1:j2])!r}")
    print(f"  match ratio {sm.ratio():.3f}")
    return out


def cues(words):
    cur, out = [], []
    for w in words:
        text = " ".join(x[2] for x in cur + [w])
        if cur and (len(text) > 2 * MAX_CHARS or w[1] - cur[0][0] > MAX_CUE_S):
            out.append(cur)
            cur = []
        cur.append(w)
        if w[2][-1:] in ".?!" :
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [(c[0][0], c[-1][1], wrap(" ".join(x[2] for x in c))) for c in out]


def wrap(text: str) -> str:
    if len(text) <= MAX_CHARS:
        return text
    words, best = text.split(), None
    for i in range(1, len(words)):  # most balanced split into two lines
        l1, l2 = " ".join(words[:i]), " ".join(words[i:])
        score = abs(len(l1) - len(l2))
        if best is None or score < best[0]:
            best = (score, l1 + "\n" + l2)
    return best[1]


def ts(t: float, ass: bool = False) -> str:
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h}:{m:02d}:{s:05.2f}" if ass else f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"


def write(cs, stem: Path, offset: float = 0.0, height: int = 1080):
    stem.parent.mkdir(parents=True, exist_ok=True)
    srt = "\n".join(f"{i}\n{ts(a + offset)} --> {ts(b + offset)}\n{t}\n" for i, (a, b, t) in enumerate(cs, 1))
    stem.with_suffix(".srt").write_text(srt, encoding="utf-8")
    ui = PAL["ui"]
    fs = round(height * 0.042)
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {height * 16 // 9}
PlayResY: {height}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{ui['sans_font']},{fs},&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,0,0,1,{fs * 0.07:.1f},{fs * 0.04:.1f},2,120,120,{round(height * 0.06)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    nl = "\\N"
    ass += "".join(f"Dialogue: 0,{ts(a + offset, True)},{ts(b + offset, True)},Sub,,0,0,0,,{t.replace(chr(10), nl)}\n"
                   for a, b, t in cs)
    stem.with_suffix(".ass").write_text(ass, encoding="utf-8")


def make(audio: Path, script: str, stem: Path, offset: float = 0.0, model_size: str = "medium"):
    words = align(transcribe(audio, model_size), script)
    cs = cues(words)
    write(cs, stem, offset)
    return cs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", type=Path, required=True)
    ap.add_argument("--script", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--offset", type=float, default=0.0, help="seconds the narration starts into the video")
    ap.add_argument("--model", default="medium")
    a = ap.parse_args()
    for c in make(a.audio, a.script.read_text(encoding="utf-8"), a.out, a.offset, a.model):
        print(c)
