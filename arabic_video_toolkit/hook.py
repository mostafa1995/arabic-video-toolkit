"""Hook checks for Shorts, from measured channel analytics.

Findings encoded: speech should start almost immediately, a reversal
around second 6 helps, titles of 20-40 characters perform best, and
long dead pauses kill retention.
"""
from __future__ import annotations

def hook_report(segments: list[tuple[float, float]], title: str = "",
                duration: float | None = None) -> dict:
    onset = segments[0][0] if segments else None
    pauses = [round(segments[i][0] - segments[i-1][1], 2)
              for i in range(1, len(segments))]
    return {
        "speech_onset_s": onset,
        "onset_ok": onset is not None and onset <= 1.0,
        "title_chars": len(title),
        "title_ok_20_40": 20 <= len(title) <= 40,
        "pauses_over_0_7s": sum(1 for p in pauses if p > 0.7),
        "duration_s": duration,
    }
