import json
import pathlib
import re
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "build"))
import voice  # noqa: E402

TIME = re.compile(r"(?:([nc]\d+)(?:\.end)?(?:[+-][\d.]+)?|[\d.]+)$")


class StoryEpisodes(unittest.TestCase):
    def test_every_episode(self):
        files = sorted((REPO / "build/story/episodes").glob("*/episode.json"))
        self.assertTrue(files)
        for f in files:
            with self.subTest(f.parent.name):
                cfg = json.loads(f.read_text(encoding="utf-8"))
                keys = set(cfg["narration"]) | set(cfg["clips"])
                self.assertEqual(sorted(k for k, _ in cfg["order"]), sorted(keys))
                self.assertLessEqual(cfg["order"][0][1], .2, "the hook starts at once")
                for line in cfg["narration"].values():
                    voice.check_english(line)
                for clip in cfg["clips"].values():
                    self.assertRegex(clip, r"^IBI-W\d\d-\d\d\d(-slow)?$")
                for t in [x[1] for x in cfg["sfx"]] + [t for stop in cfg["music"].get("stops", []) for t in stop]:
                    m = TIME.match(t)
                    self.assertTrue(m and (m[1] is None or m[1] in keys), t)
                js = (f.parent / "shots.js").read_text(encoding="utf-8")
                self.assertIn("function episode()", js)
                self.assertIn("function cover()", js)


if __name__ == "__main__":
    unittest.main()
