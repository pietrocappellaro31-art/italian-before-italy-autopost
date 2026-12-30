"""
Collect Instagram insights for @italianbeforeitaly (owner request 30 Nov 2026: weekly performance report that steers
the content). Runs in GitHub Actions (.github/workflows/insights.yml) where IG_ACCESS_TOKEN lives; never prints
the token. Read-only: it publishes nothing.

Writes analytics/insights.json:
  account          latest followers_count / follows_count / media_count
  followers_daily  {"YYYY-MM-DD": followers_count} one point per run (Eastern date)
  account_daily    {"YYYY-MM-DD": {reach, profile_views, accounts_engaged, follows_and_unfollows...}} when available
  posts            {post_id: {type, media_id, published_utc, scheduled_utc, lesson_id, metrics, fetched_utc}}

Posts published in the last REFRESH_DAYS are re-read every run (numbers keep growing for a few days); older ones
keep their last values. Stories can only be read while live (24 h), so the job runs daily.
Usage: python analytics/insights.py [--dry]     (--dry: no network, just reports which posts would be read)
"""

import json
import pathlib
import sys
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import publish  # noqa: E402  (reuses call_graph, identity check and redaction)

OUT = ROOT / "analytics" / "insights.json"
REFRESH_DAYS = 14
METRICS = {
    "reel": ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
             "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate", "follows",
             "profile_visits"],
    "carousel": ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions", "follows",
                 "profile_visits"],
    "story": ["views", "reach", "replies", "shares", "total_interactions", "follows", "profile_visits",
              "navigation"],
}
ACCOUNT_METRICS = ["reach", "profile_views", "accounts_engaged", "total_interactions", "follows_and_unfollows",
                   "website_clicks"]


def media_insights(media_id, kind):
    """Ask for all metrics; drop the ones the API rejects for this media and retry (max 6 rounds)."""
    wanted = list(METRICS[kind])
    for _ in range(6):
        if not wanted:
            return {}
        try:
            data = publish.call_graph(f"{media_id}/insights", {"metric": ",".join(wanted)})
        except RuntimeError as error:
            msg = str(error)
            bad = [m for m in wanted if m in msg]
            if not bad:
                publish.warn(f"insights for {media_id}: {msg[:200]}")
                return {}
            wanted = [m for m in wanted if m not in bad]
            continue
        out = {}
        for item in data.get("data", []):
            vals = item.get("values") or []
            if vals:
                out[item["name"]] = vals[0].get("value")
            elif "total_value" in item:
                out[item["name"]] = item["total_value"].get("value")
        return out
    return {}


def account_insights(ig_id):
    out = {}
    for metric in ACCOUNT_METRICS:            # one at a time: availability differs per account size and metric
        try:
            data = publish.call_graph(f"{ig_id}/insights", {"metric": metric, "period": "day",
                                                            "metric_type": "total_value"})
            for item in data.get("data", []):
                tv = item.get("total_value", {})
                if "breakdowns" in tv and tv["breakdowns"]:
                    out[metric] = {r["dimension_values"][0]: r["value"]
                                   for b in tv["breakdowns"] for r in b.get("results", [])}
                else:
                    out[metric] = tv.get("value")
        except RuntimeError:
            continue
    return out


def main(argv):
    dry = "--dry" in argv
    manifest = publish.load_manifest()
    store = json.loads(OUT.read_text()) if OUT.exists() else {"followers_daily": {}, "account_daily": {}, "posts": {}}
    now = datetime.now(timezone.utc)
    today = publish.eastern_day(now).isoformat()
    due = []
    for post in manifest["posts"]:
        if post.get("status") != "published" or not post.get("published_id"):
            continue
        when = publish.utc(post.get("published_at_utc") or post["scheduled_utc"])
        age = now - when
        known = store["posts"].get(post["id"])
        if post["type"] == "story" and age > timedelta(hours=24):
            continue                              # story insights can only be read while the Story is live
        if known and age > timedelta(days=REFRESH_DAYS):
            continue
        due.append(post)
    if dry:
        print(f"would read {len(due)} posts: {[p['id'] for p in due]}")
        return 0
    try:
        ig_id = publish.resolve_identity()
        acct = publish.call_graph(ig_id, {"fields": "followers_count,follows_count,media_count,username"})
        store["account"] = {k: acct.get(k) for k in ("username", "followers_count", "follows_count", "media_count")}
        store["followers_daily"][today] = acct.get("followers_count")
        store["account_daily"][today] = account_insights(ig_id)
        for post in due:
            kind = post["type"]
            metrics = media_insights(post["published_id"], kind)
            store["posts"][post["id"]] = {
                "type": kind, "media_id": post["published_id"], "lesson_id": post.get("lesson_id"),
                "scheduled_utc": post["scheduled_utc"], "published_utc": post.get("published_at_utc"),
                "promo": bool(post.get("promo")), "metrics": metrics, "fetched_utc": publish.now_iso()}
        store["updated_utc"] = publish.now_iso()
    except publish.StopRun as error:
        publish.warn(f"STOP: {error}")
        return 1
    OUT.write_text(json.dumps(store, indent=1, sort_keys=True) + "\n")
    try:                                         # the same figures beside each Reel's song in analytics/music-log.json
        publish.trending_audio.Engine(None, "", root=publish.HERE).update_metrics(
            [dict(p["metrics"], id=p["media_id"]) for p in store["posts"].values() if isinstance(p.get("metrics"), dict)])
    except Exception as error:
        print(f"music log not updated: {str(error)[:120]}")
    print(f"insights: account {store['account']}, {len(due)} posts refreshed, {len(store['posts'])} stored")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
