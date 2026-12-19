import math, unittest
from arabic_video_toolkit import (visemes, timed_visemes, make_ass,
    phrase_cues, speech_segments, time_words, mix_check, hook_report)

class Visemes(unittest.TestCase):
    def test_bilabial_closure(self):
        shapes = [v.shape for v in visemes("بابا")]
        self.assertEqual(shapes[0], "CLOSED")
    def test_teeth_lip_and_tongue(self):
        self.assertEqual(visemes("في")[0].shape, "TEETH_LIP")
        self.assertEqual(visemes("ثم")[0].shape, "TONGUE_TEETH")
    def test_diacritic_refines_but_closure_wins(self):
        self.assertEqual(visemes("بُ")[0].shape, "CLOSED")
        self.assertEqual(visemes("كُ")[0].shape, "ROUNDED")
    def test_timed_covers_span(self):
        out = timed_visemes("السلام عليكم", 1.0, 3.0)
        self.assertAlmostEqual(out[0]["start"], 1.0)
        self.assertAlmostEqual(out[-1]["end"], 3.0, places=2)

class Captions(unittest.TestCase):
    def test_ass_document(self):
        ass = make_ass([{"start": 0.0, "end": 2.5, "text": "كان يا ما كان"}])
        self.assertIn("Dialogue: 0,0:00:00.00,0:00:02.50", ass)
        self.assertIn("Amiri", ass)
    def test_phrase_cues(self):
        words = [{"word": f"w{i}", "start": float(i), "end": float(i+1)} for i in range(13)]
        cues = phrase_cues(words, 6)
        self.assertEqual(len(cues), 3)
        self.assertEqual(cues[-1]["end"], 13.0)

class Audio(unittest.TestCase):
    def _tone(self, sr=16000):
        samples = [0.0]*(sr//2)
        samples += [0.5*math.sin(2*math.pi*220*i/sr) for i in range(sr)]
        samples += [0.0]*(sr//2)
        samples += [0.5*math.sin(2*math.pi*220*i/sr) for i in range(sr)]
        return samples, sr
    def test_segments(self):
        samples, sr = self._tone()
        segs = speech_segments(samples, sr)
        self.assertEqual(len(segs), 2)
        self.assertAlmostEqual(segs[0][0], 0.5, delta=0.1)
    def test_time_words_all_placed(self):
        out = time_words(["a", "b", "c", "d"], [(0.0, 1.0), (2.0, 3.0)])
        self.assertEqual([w["word"] for w in out], ["a", "b", "c", "d"])
        self.assertLessEqual(out[-1]["end"], 3.0)
    def test_mix_gate(self):
        self.assertTrue(mix_check(-16, -42, -16.2)["ok"])
        self.assertFalse(mix_check(-20, -30, -16.0)["ok"])

class Hook(unittest.TestCase):
    def test_report(self):
        r = hook_report([(0.2, 3.0), (4.0, 6.0)], title="x"*30)
        self.assertTrue(r["onset_ok"]); self.assertTrue(r["title_ok_20_40"])
        self.assertEqual(r["pauses_over_0_7s"], 1)

if __name__ == "__main__":
    unittest.main()
