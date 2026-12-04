import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "build"))
import daily_build  # noqa: E402

GOOD = {"caption": "Voiced by Pietro, a native speaker.", "beats": [
    {"kind": "hook", "sub": "Pietro, a native speaker", "vo": "Listen.", "pics": ["coffee"], "particles": "beans"},
    {"kind": "listen", "clip": "IBI-X", "pics": ["coffee"], "particles": "beans"},
    {"kind": "quiz", "vo": "Quick quiz.", "options": ["a", "b"], "option_icons": ["coffee", "plate"],
     "particles": "beans"},
    {"kind": "turn", "vo": "Your turn.", "particles": "beans"},
    {"kind": "cta", "vo": "Save it.", "particles": "beans"}]}


class Standard(unittest.TestCase):
    def test_good_passes(self):
        self.assertEqual(daily_build.lint_reel_standard(GOOD), [])

    def test_missing_pics_name_vo_and_italian_vo_fail(self):
        import copy
        bad = copy.deepcopy(GOOD)
        bad["caption"] = "x"
        del bad["beats"][1]["pics"]
        bad["beats"][3]["vo"] = "Say grazie"
        del bad["beats"][4]["vo"]
        p = "\n".join(daily_build.lint_reel_standard(bad))
        for s in ("Pietro", "no pics", "grazie", "no English narration"):
            self.assertIn(s, p)


    def test_hook_must_be_short_and_followed_by_voice(self):
        import copy
        bad = copy.deepcopy(GOOD)
        bad["beats"][0]["vo"] = "Here is a very long opening line that keeps talking before anything Italian is heard."
        del bad["beats"][1]["clip"]
        p = "\n".join(daily_build.lint_reel_standard(bad))
        self.assertIn("hook narration over", p)
        self.assertIn("beat after the hook", p)

    def test_captions_must_ask_for_a_comment(self):
        self.assertTrue(daily_build.lint_engagement("Save this.", "reel"))
        self.assertEqual(daily_build.lint_engagement("A or B? Write your answer in the comments.", "reel"), [])

    def test_slide_reel_lint(self):
        c = {"spec": {"slides": [{"kind": "cover", "title": "x"}]},
             "caption": "Swipe to slide 3. Write it in the comments.", "hook": {"title": "Sta or stai?", "hl": "sta"}}
        p = "\n".join(daily_build.lint_slide_reel(c))
        for s in ("hook.vo", "Book an intro session", "swiping"):
            self.assertIn(s, p)
        c["hook"]["vo"] = "Strangers or friends? Pick the right one."
        c["caption"] = "Which one? Write it in the comments. Book an intro session with Pietro: link in bio."
        self.assertEqual(daily_build.lint_slide_reel(c), [])

    def test_three_reels_a_day(self):
        hp = daily_build.house_plan("2026-12-05")
        self.assertTrue(hp["flag3"])
        self.assertFalse(hp["flag"] or hp["flag2"])


if __name__ == "__main__":
    unittest.main()
