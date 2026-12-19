"""Calm, readable Arabic captions as ASS subtitles.

Lessons baked in (learned in production):
- libass shapes Arabic via presentation forms (U+FE70-U+FEFF); variable
  fonts such as Cairo/Almarai lack many of them and render tofu boxes.
  Use a static font with full coverage (e.g. Amiri) and point ffmpeg's
  `fontsdir` at it explicitly.
- For long stories, phrase captions beat word-by-word popping, which
  viewers find distracting. Word mode is available for lyric/Short style.
"""
from __future__ import annotations

def _ts(seconds: float) -> str:
    h = int(seconds // 3600); m = int(seconds % 3600 // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"

_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Default,{font},{size},&H00FFFFFF,&H00000000,&H64000000,-1,3,1,2,60,60,{margin_v}

[Events]
Format: Layer, Start, End, Style, Text
"""

def chunk_phrases(words: list[str], max_words: int = 6) -> list[str]:
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]

def make_ass(cues: list[dict], width: int = 1280, height: int = 720,
             font: str = "Amiri", size: int = 54, margin_v: int = 60) -> str:
    """cues: [{'start': float, 'end': float, 'text': str}] -> ASS document."""
    lines = [_HEADER.format(w=width, h=height, font=font, size=size, margin_v=margin_v)]
    for c in cues:
        text = c["text"].replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{_ts(c['start'])},{_ts(c['end'])},Default,{text}")
    return "\n".join(lines) + "\n"

def phrase_cues(timed_words: list[dict], max_words: int = 6) -> list[dict]:
    """Group word timings [{'word','start','end'}] into phrase cues."""
    cues = []
    for i in range(0, len(timed_words), max_words):
        group = timed_words[i:i + max_words]
        cues.append({"start": group[0]["start"], "end": group[-1]["end"],
                     "text": " ".join(w["word"] for w in group)})
    return cues
