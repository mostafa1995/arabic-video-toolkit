"""Speech segmentation and word timing from audio energy.

No heavy dependencies: reads WAV via the stdlib, or any media file via
ffmpeg if available. Word timing is proportional inside detected speech
segments (not phoneme forced alignment) - honest, fast, and good enough
for caption sync when the script is known.
"""
from __future__ import annotations
import math, struct, subprocess, wave

def read_wav(path: str) -> tuple[list[float], int]:
    with wave.open(path, "rb") as w:
        sr, n, ch, width = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    if width == 2:
        vals = struct.unpack(f"<{len(raw)//2}h", raw)
        scale = 32768.0
    elif width == 4:
        vals = struct.unpack(f"<{len(raw)//4}i", raw)
        scale = 2147483648.0
    else:
        raise ValueError(f"unsupported sample width {width}")
    if ch > 1:
        vals = [sum(vals[i:i+ch]) / ch for i in range(0, len(vals), ch)]
    return [v / scale for v in vals], sr

def read_media(path: str, sr: int = 16000) -> tuple[list[float], int]:
    """Decode any media file to mono float samples using ffmpeg."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(r.stdout) // 4
    return list(struct.unpack(f"<{n}f", r.stdout)), sr

def speech_segments(samples: list[float], sr: int, threshold: float = 0.02,
                    min_gap: float = 0.25, window: float = 0.02) -> list[tuple[float, float]]:
    win = max(1, int(sr * window))
    segs, start = [], None
    frames = len(samples) // win
    for i in range(frames):
        chunk = samples[i*win:(i+1)*win]
        rms = math.sqrt(sum(v*v for v in chunk) / win)
        if rms > threshold and start is None:
            start = i
        elif rms <= threshold and start is not None:
            if (i - start) * window >= 0.08:
                segs.append((start * window, i * window))
            start = None
    if start is not None:
        segs.append((start * window, frames * window))
    merged: list[tuple[float, float]] = []
    for a, b in segs:
        if merged and a - merged[-1][1] < min_gap:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged

def time_words(words: list[str], segments: list[tuple[float, float]]) -> list[dict]:
    """Distribute words over speech segments proportional to segment length."""
    if not words or not segments:
        return []
    total = sum(b - a for a, b in segments) or 1.0
    out, wi = [], 0
    for idx, (a, b) in enumerate(segments):
        if idx == len(segments) - 1:
            k = len(words) - wi
        else:
            k = max(0, round(len(words) * (b - a) / total))
            k = min(k, len(words) - wi)
        chunk = words[wi:wi+k]; wi += k
        if not chunk:
            continue
        step = (b - a) / len(chunk)
        for i, w in enumerate(chunk):
            out.append({"word": w, "start": round(a + i*step, 3),
                        "end": round(a + (i+1)*step, 3)})
    return out

def mix_check(narrator_db: float, music_db: float, integrated_lufs: float) -> dict:
    """Production gate: narrator >= ~25 dB above music, level near -16 LUFS."""
    gap = narrator_db - music_db
    return {"gap_db": round(gap, 1), "gap_ok": gap >= 25,
            "lufs": integrated_lufs, "lufs_ok": -17.5 <= integrated_lufs <= -14.5,
            "ok": gap >= 25 and -17.5 <= integrated_lufs <= -14.5}
