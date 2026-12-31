import copy
import json
import pathlib
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "build" / "carousel"))
import carousel  # noqa: E402

PRODUCTS = json.loads((REPO / "build/carousel/products.json").read_text(encoding="utf-8"))
DECK = REPO / "build/carousel/decks/2027-01-02-double-letters-sound-book.json"


class Carousel(unittest.TestCase):
    def setUp(self):
        self.deck, self.pid = json.loads(DECK.read_text(encoding="utf-8")), carousel.post_id(DECK)
        self.cap = (REPO / "build/captions" / f"{self.pid}.clean.txt").read_text(encoding="utf-8")

    def problems(self, deck=None, cap=None):
        return " ".join(carousel.lint(deck or self.deck, self.pid, cap or self.cap, PRODUCTS))

    def test_all_decks_pass(self):
        for f in sorted(DECK.parent.glob("*.json")):
            pid = carousel.post_id(f)
            cap = (REPO / "build/captions" / f"{pid}.clean.txt").read_text(encoding="utf-8")
            self.assertEqual(carousel.lint(json.loads(f.read_text(encoding="utf-8")), pid, cap, PRODUCTS), [], f.name)

    def test_product_last_and_once(self):
        d = copy.deepcopy(self.deck)
        d["slides"].insert(2, d["slides"][-1])
        self.assertIn("only product slide", self.problems(d))

    def test_no_prices(self):
        self.assertIn("no prices", self.problems(cap=self.cap + "\nOnly $7"))

    def test_caption_rules(self):
        self.assertIn("5 hashtags", self.problems(cap=self.cap.replace("#speakitalian", "#viral")))


if __name__ == "__main__":
    unittest.main()
