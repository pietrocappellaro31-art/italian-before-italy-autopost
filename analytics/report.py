"""
Weekly performance report from analytics/insights.json (+ posts.json for captions and slots).
Writes analytics/report.md (human) and analytics/summary.json (for the content-steering task).

    python analytics/report.py [--days 7]

Score used for ranking = (saves + shares) / reach: how much a post makes people keep or pass it on, which is
what grows a teaching account. Reach and follows are reported beside it.
"""

import json
import pathlib
import sys
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import publish  # noqa: E402

INS = ROOT / "analytics" / "insights.json"
EASTERN = publish.EASTERN if hasattr(publish, "EASTERN") else None


def first_line(post):
    try:
        return publish.read_caption(post).split("\n", 1)[0][:90]
    except Exception:
        return ""


def num(m, k):
    v = m.get(k)
    return v if isinstance(v, (int, float)) else 0


def score(m):
    reach = num(m, "reach")
    return (num(m, "saved") + num(m, "shares")) / reach if reach else 0.0


def slot(post):
    t = publish.utc(post["scheduled_utc"])
    if EASTERN:
        t = t.astimezone(EASTERN)
    return t.strftime("%H:%M")


def summarize(rows):
    if not rows:
        return {}
    keys = ("reach", "views", "saved", "shares", "likes", "comments", "follows", "profile_visits")
    avg = {k: round(sum(num(r["m"], k) for r in rows) / len(rows), 1) for k in keys}
    avg["score_pct"] = round(100 * sum(score(r["m"]) for r in rows) / len(rows), 2)
    avg["posts"] = len(rows)
    return avg


def main(argv):
    days = int(argv[argv.index("--days") + 1]) if "--days" in argv else 7
    if not INS.exists():
        print("no insights yet")
        return 0
    data = json.loads(INS.read_text())
    manifest = publish.load_manifest()
    by_id = {p["id"]: p for p in manifest["posts"]}
    now = datetime.now(timezone.utc)
    rows, prev = [], []
    for pid, rec in data.get("posts", {}).items():
        post = by_id.get(pid)
        if not post:
            continue
        when = publish.utc(rec.get("published_utc") or rec["scheduled_utc"])
        row = {"id": pid, "type": rec["type"], "m": rec.get("metrics", {}), "slot": slot(post),
               "title": first_line(post), "promo": rec.get("promo"), "when": when}
        if now - when <= timedelta(days=days):
            rows.append(row)
        elif now - when <= timedelta(days=2 * days):
            prev.append(row)
    fd = data.get("followers_daily", {})
    dates = sorted(fd)
    followers_now = fd[dates[-1]] if dates else None
    week_ago = (publish.eastern_day(now) - timedelta(days=days)).isoformat()
    base = [fd[d] for d in dates if d <= week_ago]
    gained = (followers_now - base[-1]) if (followers_now is not None and base) else None
    by_type = {t: summarize([r for r in rows if r["type"] == t and not r["promo"]]) for t in ("reel", "carousel", "story")}
    by_type_prev = {t: summarize([r for r in prev if r["type"] == t and not r["promo"]]) for t in ("reel", "carousel", "story")}
    slots = {}
    for r in rows:
        slots.setdefault(f"{r['type']} {r['slot']}", []).append(r)
    by_slot = {k: summarize(v) for k, v in sorted(slots.items())}
    feed = [r for r in rows if r["type"] in ("reel", "carousel")]
    top = sorted(feed, key=lambda r: score(r["m"]), reverse=True)[:5]
    top_reach = sorted(feed, key=lambda r: num(r["m"], "reach"), reverse=True)[:5]
    bottom = sorted(feed, key=lambda r: score(r["m"]))[:3]
    summary = {"generated_utc": publish.now_iso(), "days": days, "followers": followers_now,
               "followers_gained": gained, "by_type": by_type, "by_type_previous": by_type_prev,
               "by_slot": by_slot,
               "top_by_score": [{"id": r["id"], "title": r["title"], "score_pct": round(100 * score(r["m"]), 2),
                                 "reach": num(r["m"], "reach")} for r in top],
               "top_by_reach": [{"id": r["id"], "title": r["title"], "reach": num(r["m"], "reach")} for r in top_reach],
               "bottom_by_score": [{"id": r["id"], "title": r["title"], "score_pct": round(100 * score(r["m"]), 2),
                                    "reach": num(r["m"], "reach")} for r in bottom],
               "account_daily": {d: data.get("account_daily", {}).get(d) for d in dates[-days:]}}
    (ROOT / "analytics" / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")

    def fmt(s):
        if not s:
            return "no posts"
        return (f"{s['posts']} posts · reach {s['reach']:.0f} · views {s['views']:.0f} · saves {s['saved']:.1f} · "
                f"shares {s['shares']:.1f} · follows {s['follows']:.1f} · score {s['score_pct']}%")
    md = [f"# @italianbeforeitaly: last {days} days (generated {summary['generated_utc'][:16]} UTC)", "",
          f"Followers: **{followers_now}**" + (f" ({gained:+d} in {days} days)" if gained is not None else ""), "",
          "## By format (averages per post; previous period in brackets)"]
    for t in ("reel", "carousel", "story"):
        md.append(f"- **{t}**: {fmt(by_type[t])}  \n  (before: {fmt(by_type_prev[t])})")
    md += ["", "## By time slot (ET)"] + [f"- {k}: {fmt(v)}" for k, v in by_slot.items()]
    md += ["", "## Best posts (saves + shares per reach)"]
    md += [f"{i + 1}. {r['title']} · score {100 * score(r['m']):.1f}% · reach {num(r['m'], 'reach')}"
           for i, r in enumerate(top)]
    md += ["", "## Widest reach"] + [f"{i + 1}. {r['title']} · reach {num(r['m'], 'reach')}"
                                       for i, r in enumerate(top_reach)]
    md += ["", "## Weakest"] + [f"- {r['title']} · score {100 * score(r['m']):.1f}% · reach {num(r['m'], 'reach')}"
                                for r in bottom]
    (ROOT / "analytics" / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
