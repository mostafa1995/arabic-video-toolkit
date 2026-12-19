"""Demo: visemes + captions + mix gate, no audio file needed."""
from arabic_video_toolkit import timed_visemes, make_ass, phrase_cues, mix_check

for v in timed_visemes("السَّلَامُ عَلَيْكُمْ يَا أَهْلَ الْبَصْرَةِ", 0, 2.4):
    print(v)

words = [{"word": w, "start": i * 0.4, "end": (i + 1) * 0.4}
         for i, w in enumerate("كان يا ما كان في قديم الزمان".split())]
print(make_ass(phrase_cues(words)))
print(mix_check(-16, -42, -16.2))
