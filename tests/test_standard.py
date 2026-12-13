import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "build"))
import daily_build  # noqa: E402

GOOD = {"caption": "Voiced by Pietro, a native speaker.", "beats": [
    {"kind": "hook", "sub": "Pietro, a native speaker", "clip": "IBI-X", "pics": ["coffee"], "particles": "beans"},
    {"kind": "quiz", "clip": "IBI-X", "vo": "Quick quiz.", "options": ["a", "b"], "option_icons": ["coffee", "plate"],
     "particles": "beans"},
    {"kind": "listen", "clip": "IBI-X", "pics": ["coffee"], "particles": "beans"},
    {"kind": "turn", "vo": "Your turn.", "particles": "beans"},
    {"kind": "cta", "vo": "Save it.", "particles": "beans"}]}


class Standard(unittest.TestCase):
    def test_good_passes(self):
        self.assertEqual(daily_build.lint_reel_standard(GOOD), [])

    def test_missing_pics_name_vo_and_italian_vo_fail(self):
        import copy
        bad = copy.deepcopy(GOOD)
        bad["caption"] = "x"
        del bad["beats"][2]["pics"]
        bad["beats"][3]["vo"] = "Say grazie"
        del bad["beats"][4]["vo"]
        p = "\n".join(daily_build.lint_reel_standard(bad))
        for s in ("Pietro", "no pics", "grazie", "no English narration"):
            self.assertIn(s, p)


    def test_cold_open_then_quiz(self):
        import copy
        bad = copy.deepcopy(GOOD)
        bad["beats"][0]["vo"] = "Welcome to a lesson."
        del bad["beats"][0]["clip"]
        bad["beats"][1], bad["beats"][2] = bad["beats"][2], bad["beats"][1]
        p = "\n".join(daily_build.lint_reel_standard(bad))
        for s in ("no narration on the hook", "cold open: the hook must play", "must be a quiz"):
            self.assertIn(s, p)

    def test_captions_must_ask_for_a_comment(self):
        self.assertTrue(daily_build.lint_engagement("Save this.", "reel"))
        self.assertIn("share", " ".join(daily_build.lint_engagement("A or B? Write it in the comments.", "reel")))
        self.assertEqual(daily_build.lint_engagement(
            "A or B? Write your answer in the comments. Send this to the friend you're going to Italy with.", "reel"), [])
        self.assertEqual(daily_build.lint_engagement("A or B? Write it in the comments.", "carousel"), [])

    def test_slide_reel_lint(self):
        c = {"spec": {"slides": [{"kind": "cover", "title": "x"}]},
             "caption": "Swipe to slide 3. Write it in the comments.", "hook": {"title": "Sta or stai?", "hl": "sta"}}
        p = "\n".join(daily_build.lint_slide_reel(c))
        for s in ("hook.vo", "Book an intro session", "swiping"):
            self.assertIn(s, p)
        c["hook"]["vo"] = "Strangers or friends? Pick the right one."
        c["caption"] = "Which one? Write it in the comments. Book an intro session with Pietro: link in bio."
        self.assertEqual(daily_build.lint_slide_reel(c), [])
        c["caption"] += " Send this to a friend."
        self.assertEqual(daily_build.lint_slide_reel(c), [])

    def test_three_reels_a_day(self):
        hp = daily_build.house_plan("2026-12-05")
        self.assertTrue(hp["flag3"])
        self.assertFalse(hp["flag"] or hp["flag2"])


MOTION = {"series": "quiz", "beats": [
    {"say": "Polite or casual? Listen first.", "show": "x", "visual": {"type": "listen", "clip": "IBI-A", "text": "Come sta?", "en": "x"}},
    {"say": "Which one is for a friend?", "show": "x", "visual": {"type": "quiz", "options": ["Come sta?", "Come stai?"],
                                                                     "answer": 1, "clip": "IBI-B"}},
    {"say": "Book an intro session with Pietro. Link in bio.", "show": "x", "visual": {"type": "stamp"}}]}


class MotionStandard(unittest.TestCase):
    def test_good_motion_passes(self):
        self.assertEqual(daily_build.lint_motion(MOTION, {"IBI-A", "IBI-B"}, {"IBI-A": "Come sta?", "IBI-B": "Come stai?"}), [])

    def test_motion_rules(self):
        import copy
        bad = copy.deepcopy(MOTION)
        bad["beats"][0]["say"] = "This is a very long hook that keeps going on"
        bad["beats"][0]["visual"]["text"] = "Come sta"
        bad["beats"][2]["say"] = "Follow me."
        bad["beats"].insert(2, {"say": "Three.", "show": "x", "visual": {"type": "list", "items": ["a", "b", "c"]}})
        p = "\n".join(daily_build.lint_motion(bad, {"IBI-A"}, {"IBI-A": "Come sta?", "IBI-B": "Come stai?"}))
        for s in ("at most 7 words", "exactly 'Come sta?'", "Book an intro session", "outside this Reel's lesson",
                  "narrate its items"):
            self.assertIn(s, p)


if __name__ == "__main__":
    unittest.main()
