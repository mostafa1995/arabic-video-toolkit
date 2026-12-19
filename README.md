# Arabic Video Toolkit — أدوات الفيديو العربي

Small, dependency-free Python tools for Arabic narrated video production,
built and battle-tested while producing a daily Arabic wisdom-story channel:
calm readable captions, Arabic lip-sync visemes, speech timing, mix gates,
and Shorts hook checks.

أدوات بايثون صغيرة بدون اعتماديات لإنتاج الفيديو العربي المروي، وُلدت من
إنتاج يومي حقيقي لقناة قصص وحكم عربية: كابشن عربي هادئ ومقروء، أشكال فم
عربية لمزامنة الشفاه، توقيت كلمات من الصوت، فحص ميكس، وفحص خطاف الشورتات.

## Why / ليش؟

- **Captions that don't break.** libass shapes Arabic through presentation
  forms; variable fonts (Cairo, Almarai) lack many and render tofu boxes.
  This toolkit defaults to a static full-coverage font (Amiri) and calm
  phrase captions — word-by-word popping distracts viewers in long stories.
- **Arabic visemes.** ب/م full closure, ف teeth-to-lip, ث/ذ/ظ tongue-to-teeth,
  و rounding, ي spreading; harakat refine the shape, shadda lengthens it.
- **Honest timing.** Word timing is proportional inside energy-detected
  speech segments — not phoneme forced alignment, and it says so.
- **Mix gate.** Narrator ≈25 dB above music, overall ≈ −16 LUFS, checked
  numerically before publishing.
- **Hook checks.** Speech onset, dead pauses, 20–40 character titles —
  from measured Shorts analytics.

## Install / التثبيت

```bash
pip install -e .          # or just use the package folder directly
```

Python ≥ 3.10. `ffmpeg` on PATH is needed only to decode non-WAV media.

## Usage / الاستخدام

```bash
# script + narration audio -> ASS captions
avt captions narration.mp3 script.txt --out captions.ass

# Arabic text -> timed visemes (JSON)
avt visemes "السَّلَامُ عَلَيْكُمْ" --start 0 --end 1.6

# hook report for a Short
avt hook short.mp4 --title "انت تحكم بسرعة؟"
```

```python
from arabic_video_toolkit import timed_visemes, make_ass, mix_check
print(timed_visemes("بابا في البيت", 0, 2))
print(mix_check(narrator_db=-16, music_db=-42, integrated_lufs=-16.2))
```

Burn captions with ffmpeg, pointing at your font directory explicitly:

```bash
ffmpeg -i video.mp4 -vf "subtitles=captions.ass:fontsdir=/path/to/fonts" out.mp4
```

## Tests / الاختبارات

```bash
python -m unittest discover -s tests -v
```

## Licence / الترخيص

MIT — see [LICENSE](LICENSE). Original code written for this project;
no third-party code is bundled.
