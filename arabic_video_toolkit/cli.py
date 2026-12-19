"""CLI: avt captions|visemes|hook"""
from __future__ import annotations
import argparse, json, sys
from . import captions, audio, hook
from .visemes import timed_visemes

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="avt", description="Arabic Video Toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("captions", help="script + audio -> ASS captions")
    c.add_argument("media"); c.add_argument("script")
    c.add_argument("--out", default="captions.ass")
    c.add_argument("--words-per-cue", type=int, default=6)
    c.add_argument("--font", default="Amiri"); c.add_argument("--size", type=int, default=54)

    v = sub.add_parser("visemes", help="Arabic text -> timed visemes JSON")
    v.add_argument("text"); v.add_argument("--start", type=float, default=0.0)
    v.add_argument("--end", type=float, default=2.0)

    h = sub.add_parser("hook", help="hook report for a Short")
    h.add_argument("media"); h.add_argument("--title", default="")

    a = p.parse_args(argv)
    if a.cmd == "captions":
        samples, sr = audio.read_media(a.media)
        segs = audio.speech_segments(samples, sr)
        words = open(a.script, encoding="utf-8").read().split()
        cues = captions.phrase_cues(audio.time_words(words, segs), a.words_per_cue)
        open(a.out, "w", encoding="utf-8").write(
            captions.make_ass(cues, font=a.font, size=a.size))
        print(f"{len(cues)} cues -> {a.out}")
    elif a.cmd == "visemes":
        print(json.dumps(timed_visemes(a.text, a.start, a.end), ensure_ascii=False, indent=1))
    elif a.cmd == "hook":
        samples, sr = audio.read_media(a.media)
        segs = audio.speech_segments(samples, sr)
        print(json.dumps(hook.hook_report(segs, a.title, len(samples)/sr), ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
