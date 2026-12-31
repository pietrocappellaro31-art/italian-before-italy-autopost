"""Queue the sponsored Story of a day (18:30 New York time): one product or lesson from the website.

    python3 build/promo/promo.py 2027-01-02            # picks, copies the JPEG to media/, queues it
    python3 build/promo/promo.py 2027-01-02 --dry-run  # only says which one

The finished Stories are in build/promo/ready/ (made by render.js from stories.json). The pick is the one shown longest
ago whose product is not in a carousel or another promo Story of that day or of the two days before. Safe to repeat: a
day that already has its sponsored Story is left alone. "active": false in stories.json retires a Story.
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
AT = "18:30"


def eastern(post):
    when = datetime.fromisoformat(post["scheduled_utc"].replace("Z", "+00:00"))
    return when.astimezone(ZoneInfo("America/New_York")).date()


def pick(stories, posts, day):
    """Key of the Story to show on `day`, or None if the day already has one."""
    live = [p for p in posts if p["status"] not in ("missed", "rejected")]
    if any(p.get("promo") and eastern(p) == day for p in live):
        return None
    shown, busy = {}, set()
    for p in live:
        m = re.search(r"-s-promo-(.+)$", p["id"])
        if m and m[1] in stories:
            shown[m[1]] = max(shown.get(m[1], date.min), eastern(p))
            if abs((day - eastern(p)).days) <= 2:
                busy.add(stories[m[1]]["product"])
        if p["type"] == "carousel" and eastern(p) == day:
            busy |= {s["product"] for s in stories.values() if s["product"] in p["id"]}
    active = [k for k, s in stories.items() if s.get("active", True)]
    free = [k for k in active if stories[k]["product"] not in busy] or active
    return min(free, key=lambda k: shown.get(k, date.min))       # ties keep the order of stories.json


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("date")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    stories = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    posts = json.loads((REPO / "posts.json").read_text(encoding="utf-8"))["posts"]
    key = pick(stories, posts, date.fromisoformat(a.date))
    if not key:
        print(f"{a.date} already has its sponsored Story")
        return
    print(f"{a.date}: {key}")
    if a.dry_run:
        return
    name = f"{a.date}-s-promo-{key}"
    shutil.copy(HERE / "ready" / f"{key}.jpg", REPO / "media" / f"{name}.jpg")
    subprocess.run([sys.executable, str(REPO / "build" / "schedule.py"), "--type", "story", "--id", name, "--lesson", "IBI-PROMO",
                    "--date", a.date, "--approval", f"AUTO-{a.date}", "--ai-generated", "false", "--media", f"{name}.jpg",
                    "--at", AT, "--promo"], check=True)


if __name__ == "__main__":
    main()
