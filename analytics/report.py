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


def duration(post):
    """Seconds of the Reel's video file (for % watched), or None."""
    import subprocess
    try:
        f = ROOT / "media" / post["media"][0]
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                              "default=nw=1:nk=1", str(f)], capture_output=True, text=True, timeout=20).stdout
        return float(out)
    except Exception:
        return None


def watch(row):
    """(average seconds watched, % of the Reel watched) or (None, None)."""
    ms = row["m"].get("ig_reels_avg_watch_time")
    if not isinstance(ms, (int, float)) or not ms:
        return None, None
    sec = ms / 1000
    return sec, (100 * sec / row["dur"] if row.get("dur") else None)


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
    rows, prev, all_rows = [], [], []
    for pid, rec in data.get("posts", {}).items():
        post = by_id.get(pid)
        if not post:
            continue
        when = publish.utc(rec.get("published_utc") or rec["scheduled_utc"])
        row = {"id": pid, "type": "trial reel" if post.get("trial") else rec["type"], "m": rec.get("metrics", {}),
               "slot": slot(post),
               "title": first_line(post), "promo": rec.get("promo"), "when": when,
               "experiment": post.get("experiment"),
               "dur": duration(post) if rec["type"] == "reel" and (now - when <= timedelta(days=days)
                                                                   or post.get("experiment")) else None}
        if post.get("experiment"):
            all_rows.append(row)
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
    reels = [r for r in rows if r["type"] == "reel" and watch(r)[0]]
    summary["reels_watch"] = [{"id": r["id"], "title": r["title"], "slot": r["slot"], "seconds": round(r["dur"] or 0, 1),
                               "avg_watch_s": round(watch(r)[0], 1),
                               "pct_watched": round(watch(r)[1], 1) if watch(r)[1] is not None else None,
                               "skip_rate": r["m"].get("reels_skip_rate"), "reach": num(r["m"], "reach")}
                              for r in sorted(reels, key=lambda r: watch(r)[1] or 0, reverse=True)]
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
    if summary["reels_watch"]:
        ws = summary["reels_watch"]
        avg_s = sum(w["avg_watch_s"] for w in ws) / len(ws)
        pcts = [w["pct_watched"] for w in ws if w["pct_watched"] is not None]
        md += ["", "## Reel retention (average watch time; % of the Reel watched)",
               f"Average: {avg_s:.1f} s watched" + (f", {sum(pcts) / len(pcts):.0f}% of the Reel" if pcts else "")]
        for w in ws:
            md.append(f"- {w['avg_watch_s']:.1f} s of {w['seconds']:.0f} s"
                      + (f" ({w['pct_watched']:.0f}%)" if w["pct_watched"] is not None else "")
                      + (f" · skip rate {w['skip_rate']}%" if w.get("skip_rate") is not None else "")
                      + f" · reach {w['reach']} · {w['slot']} · {w['title'][:70]}")
    lab = {}
    for r in all_rows:                                  # design lab (owner 10 Dec 2026): whole history, by block
        if r.get("experiment"):
            lab.setdefault(r["experiment"], []).append(r)
    if lab:
        plan = json.loads((ROOT / "build" / "design_lab.json").read_text())
        label = {b["design"]: b["label"] for b in plan["blocks"]}
        md += ["", "## Design lab (trial Reels, non-followers only; all blocks so far)",
               "| Block | Design | Reels | Avg reach | Avg watch s | % watched | Shares | Saves |", "|---|---|---|---|---|---|---|---|"]
        summary["design_lab"] = {}
        for k in sorted(lab):
            rs = lab[k]
            reach = sum(num(r["m"], "reach") for r in rs) / len(rs)
            ws = [watch(r) for r in rs if watch(r)[0]]
            avg_w = sum(w[0] for w in ws) / len(ws) if ws else None
            pcts = [w[1] for w in ws if w[1] is not None]
            pct = sum(pcts) / len(pcts) if pcts else None
            sh = sum(num(r["m"], "shares") for r in rs)
            sv = sum(num(r["m"], "saved") for r in rs)
            summary["design_lab"][k] = {"label": label.get(k, ""), "reels": len(rs), "avg_reach": round(reach, 1),
                                        "avg_watch_s": round(avg_w, 1) if avg_w else None,
                                        "pct_watched": round(pct, 1) if pct else None, "shares": sh, "saves": sv}
            md.append(f"| {k} | {label.get(k, '')} | {len(rs)} | {reach:.0f} | "
                      f"{avg_w:.1f}" if avg_w else f"| {k} | {label.get(k, '')} | {len(rs)} | {reach:.0f} | -")
            md[-1] += f" | {pct:.0f}%" if pct else " | -"
            md[-1] += f" | {sh} | {sv} |"
    md += ["", "## Weakest"] + [f"- {r['title']} · score {100 * score(r['m']):.1f}% · reach {num(r['m'], 'reach')}"
                                for r in bottom]
    (ROOT / "analytics" / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
