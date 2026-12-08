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


if __name__ == "__main__":
    unittest.main()
