import json
import pathlib
import sys
import unittest
from datetime import date, timedelta

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "build" / "promo"))
import promo  # noqa: E402

STORIES = json.loads((REPO / "build" / "promo" / "stories.json").read_text(encoding="utf-8"))


def entry(day, pid, kind="story", is_promo=True):
    return {"id": f"{day}-{pid}", "type": kind, "promo": is_promo, "status": "approved", "scheduled_utc": f"{day}T17:30:00Z"}


class Promo(unittest.TestCase):
    def test_every_card_is_ready_and_follows_the_copy_rules(self):
        for key, s in STORIES.items():
            self.assertTrue((REPO / "build" / "promo" / "ready" / f"{key}.jpg").is_file(), key)
            text = " ".join([s["tag"], s["title"], s["sub"], s["cta"]])
            self.assertNotRegex(text, r"[$€—]|\b[Ff]ree\b|fluent")
            self.assertIn("link in bio", s["cta"])

    def test_rotation_shows_every_card_before_repeating(self):
        posts, day, seen = [], date(2027, 1, 1), []
        for _ in range(len(STORIES)):
            key = promo.pick(STORIES, posts, day)
            seen.append(key)
            posts.append(entry(day, f"s-promo-{key}"))
            day += timedelta(days=1)
        self.assertEqual(len(set(seen)), len(STORIES))
        products = [STORIES[k]["product"] for k in seen]
        self.assertTrue(all(len(set(products[i:i + 3])) == 3 for i in range(len(products) - 2)))

    def test_one_a_day_and_never_the_carousel_product(self):
        day = date(2027, 1, 1)
        first = promo.pick(STORIES, [], day)
        carousel = entry(day, f"c-{STORIES[first]['product']}", "carousel", False)
        self.assertNotEqual(STORIES[promo.pick(STORIES, [carousel], day)]["product"], STORIES[first]["product"])
        self.assertIsNone(promo.pick(STORIES, [entry(day, f"s-promo-{first}")], day))


if __name__ == "__main__":
    unittest.main()
