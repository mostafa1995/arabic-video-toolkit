"""Arabic grapheme -> viseme (mouth shape) mapping for 2D lip-sync.

Shapes: REST, CLOSED (ب م), TEETH_LIP (ف), TONGUE_TEETH (ث ذ ظ),
ROUNDED (و ؤ), SPREAD (ي ئ), OPEN (ا آ ه ح ع غ خ), MID (everything else).
Diacritics (harakat) refine the shape: damma rounds, kasra spreads,
fatha opens, sukun rests.
"""
from __future__ import annotations
from dataclasses import dataclass

REST, CLOSED, TEETH_LIP, TONGUE_TEETH = "REST", "CLOSED", "TEETH_LIP", "TONGUE_TEETH"
ROUNDED, SPREAD, OPEN, MID = "ROUNDED", "SPREAD", "OPEN", "MID"

_BASE = {}
for ch in "بم": _BASE[ch] = CLOSED
for ch in "ف": _BASE[ch] = TEETH_LIP
for ch in "ثذظ": _BASE[ch] = TONGUE_TEETH
for ch in "وؤ": _BASE[ch] = ROUNDED
for ch in "يئى": _BASE[ch] = SPREAD
for ch in "اآأإهحعغخ": _BASE[ch] = OPEN
_DIACRITIC = {"\u064f": ROUNDED, "\u064c": ROUNDED, "\u0650": SPREAD,
              "\u064d": SPREAD, "\u064e": OPEN, "\u064b": OPEN, "\u0652": REST}
_SHADDA = "\u0651"

@dataclass(frozen=True)
class Viseme:
    char: str
    shape: str
    weight: float = 1.0  # relative duration; long vowels/shadda weigh more

def visemes(text: str) -> list[Viseme]:
    """Convert Arabic text to a viseme sequence (spaces -> REST)."""
    out: list[Viseme] = []
    for ch in text:
        if ch.isspace():
            if out and out[-1].shape != REST:
                out.append(Viseme(" ", REST, 0.6))
        elif ch in _DIACRITIC:
            if out:  # diacritic refines previous letter, closure wins for ب/م
                prev = out[-1]
                if prev.shape != CLOSED:
                    out[-1] = Viseme(prev.char, _DIACRITIC[ch], prev.weight)
        elif ch == _SHADDA:
            if out:
                p = out[-1]; out[-1] = Viseme(p.char, p.shape, p.weight * 1.6)
        elif "\u0600" <= ch <= "\u06ff":
            w = 1.8 if ch in "اوي" else 1.0  # long vowels held longer
            out.append(Viseme(ch, _BASE.get(ch, MID), w))
    return out

def timed_visemes(text: str, start: float, end: float) -> list[dict]:
    """Distribute visemes over [start, end] seconds proportional to weight."""
    seq = visemes(text)
    if not seq or end <= start:
        return []
    total = sum(v.weight for v in seq)
    t, out = start, []
    for v in seq:
        dur = (end - start) * v.weight / total
        out.append({"char": v.char, "shape": v.shape,
                    "start": round(t, 3), "end": round(t + dur, 3)})
        t += dur
    return out
