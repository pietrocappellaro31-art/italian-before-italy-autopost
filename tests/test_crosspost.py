import pathlib
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "build"))
import crosspost  # noqa: E402

NOW = datetime(2026, 12, 1, 20, 0, tzinfo=timezone.utc)


def post(pid, kind="reel", status="published", when="2026-12-01T17:35:00Z"):
    return {"id": pid, "type": kind, "status": status, "scheduled_utc": when, "published_at_utc": when}


class Due(unittest.TestCase):
    def test_only_recent_published_reels_not_done(self):
        m = {"posts": [post("r1"), post("c1", "carousel"), post("r2", status="approved"),
                       post("r3", when="2026-11-25T17:35:00Z"), post("r4"), post("r5")]}
        st = {"posts": {"r4": {"youtube": {"id": "abc"}}, "r5": {"youtube": {"tries": 3, "error": "x"}}}}
        self.assertEqual([p["id"] for p in crosspost.due(m, st, "youtube", NOW)], ["r1"])
        self.assertEqual([p["id"] for p in crosspost.due(m, st, "facebook", NOW)], ["r1", "r4", "r5"])


if __name__ == "__main__":
    unittest.main()
