"""
Cross-post published Instagram Reels to the Facebook Page (Reels) and to YouTube Shorts
(owner request 30 Nov 2026: same content, more reach). Runs in GitHub Actions after each publish run.

State lives in crosspost.json (never touches posts.json): per post and platform the remote id or the last error.
A platform runs only when switched on in crosspost.json AND its credentials exist:
  facebook  IG_ACCESS_TOKEN (system user token, also needs pages_manage_posts) + crosspost.json facebook_enabled
  youtube   YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (GitHub secrets) + crosspost.json youtube_enabled
Only Reels published on Instagram in the last MAX_AGE_HOURS are cross-posted, at most 3 attempts each.
Never prints tokens. Usage: python build/crosspost.py [--dry]
"""

import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import publish  # noqa: E402

STATE = ROOT / "crosspost.json"
PAGE_ID = os.environ.get("FB_PAGE_ID") or "1483374324858852"      # Italian Before Italy Page
MAX_AGE_HOURS = 48
MAX_TRIES = 3
AI_NOTE = "Italian: Pietro, a native speaker (original recording). English narration: AI voice."


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"facebook_enabled": False, "youtube_enabled": False, "posts": {}}


def save_state(state, message):
    STATE.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    if os.environ.get("STATE_PUSH") != "1":
        return
    subprocess.run(["git", "add", "crosspost.json"], cwd=ROOT, capture_output=True)
    subprocess.run(["git", "commit", "-q", "-m", f"crosspost: {message}"], cwd=ROOT, capture_output=True)
    for _ in range(4):
        if subprocess.run(["git", "push", "-q"], cwd=ROOT, capture_output=True).returncode == 0:
            return
        subprocess.run(["git", "pull", "--rebase", "-q"], cwd=ROOT, capture_output=True)
        time.sleep(4)
    publish.warn("could not push crosspost state")


def due(manifest, state, platform, now):
    out = []
    for post in manifest["posts"]:
        if post["type"] != "reel" or post.get("status") != "published":
            continue
        when = publish.utc(post.get("published_at_utc") or post["scheduled_utc"])
        if now - when > timedelta(hours=MAX_AGE_HOURS):
            continue
        rec = state["posts"].get(post["id"], {}).get(platform, {})
        if rec.get("id") or rec.get("tries", 0) >= MAX_TRIES:
            continue
        out.append(post)
    return out


BOOKING_URL = ""      # set from crosspost.json "booking_url": "link in bio" means nothing on YouTube/Facebook


def caption_parts(post):
    cap = publish.read_caption(post)
    if BOOKING_URL:
        cap = cap.replace("Book an intro session with Pietro: link in bio.",
                          f"Book an intro session with Pietro: {BOOKING_URL}")
    first = cap.split("\n", 1)[0].strip()
    return cap, first


# ---------------- Facebook Page Reels ----------------
def fb_publish(manifest, post):
    page = publish.call_graph(PAGE_ID, {"fields": "access_token"})
    page_token = page.get("access_token")
    if not page_token:
        raise RuntimeError("no Page access token: the system user needs the Page asset and pages_manage_posts")
    root = publish.graph_root()

    def post_form(url, fields, headers=None):
        req = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode(), method="POST",
                                     headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raise RuntimeError(publish.redact(e.read().decode(errors="replace"))[:400]) from None

    start = post_form(f"{root}/{PAGE_ID}/video_reels", {"upload_phase": "start", "access_token": page_token})
    vid = start["video_id"]
    video_url = publish.media_url(manifest, post["media"][0])
    version = root.rsplit("/", 1)[-1]
    req = urllib.request.Request(f"https://rupload.facebook.com/video-upload/{version}/{vid}", method="POST",
                                 headers={"Authorization": f"OAuth {page_token}", "file_url": video_url})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(publish.redact(e.read().decode(errors="replace"))[:400]) from None
    cap, _ = caption_parts(post)
    post_form(f"{root}/{PAGE_ID}/video_reels", {"upload_phase": "finish", "video_id": vid,
                                                "video_state": "PUBLISHED", "description": cap,
                                                "access_token": page_token})
    return vid


# ---------------- YouTube Shorts ----------------
def yt_token():
    data = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"],
                                   "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["YT_REFRESH_TOKEN"],
                                   "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data),
                                    timeout=60) as r:
            return json.loads(r.read())["access_token"]
    except urllib.error.HTTPError as e:
        raise RuntimeError("YouTube token refresh failed: " + publish.redact(e.read().decode(errors="replace"))[:300]) from None


def yt_metadata(post):
    cap, first = caption_parts(post)
    title = first if len(first) <= 90 else first[:87].rsplit(" ", 1)[0] + "..."
    body = cap.replace(" #", "\n#").strip() + "\n\n" + AI_NOTE + "\n#Shorts"
    tags = [t.lstrip("#") for t in cap.split() if t.startswith("#")][:10] + ["learn italian", "italian lessons"]
    return {"snippet": {"title": title + " #Shorts", "description": body[:4900], "tags": tags, "categoryId": "27",
                        "defaultLanguage": "en", "defaultAudioLanguage": "it"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}


def yt_publish(manifest, post):
    token = yt_token()
    path = ROOT / "media" / post["media"][0]
    meta = json.dumps(yt_metadata(post)).encode()
    init = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", data=meta,
        method="POST", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                                "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(path.stat().st_size)})
    try:
        with urllib.request.urlopen(init, timeout=60) as r:
            upload_url = r.headers["Location"]
        put = urllib.request.Request(upload_url, data=path.read_bytes(), method="PUT",
                                     headers={"Content-Type": "video/mp4"})
        with urllib.request.urlopen(put, timeout=600) as r:
            return json.loads(r.read())["id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError("YouTube upload failed: " + publish.redact(e.read().decode(errors="replace"))[:400]) from None


PLATFORMS = {
    "facebook": (fb_publish, lambda: bool(os.environ.get("IG_ACCESS_TOKEN"))),
    "youtube": (yt_publish, lambda: all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET",
                                                                     "YT_REFRESH_TOKEN"))),
}


def main(argv):
    dry = "--dry" in argv
    manifest = publish.load_manifest()
    state = load_state()
    global BOOKING_URL
    BOOKING_URL = state.get("booking_url", "")
    now = datetime.now(timezone.utc)
    for platform, (fn, has_creds) in PLATFORMS.items():
        if not state.get(f"{platform}_enabled"):
            print(f"{platform}: switched off in crosspost.json")
            continue
        if not has_creds():
            print(f"{platform}: credentials missing, skipping")
            continue
        for post in due(manifest, state, platform, now):
            if dry:
                print(f"{platform}: would cross-post {post['id']}")
                continue
            rec = state["posts"].setdefault(post["id"], {}).setdefault(platform, {})
            rec["tries"] = rec.get("tries", 0) + 1
            try:
                rec["id"] = fn(manifest, post)
                rec["at"] = publish.now_iso()
                rec.pop("error", None)
                print(f"{platform}: published {post['id']} -> {rec['id']}")
                save_state(state, f"{platform} {post['id']}")
            except (RuntimeError, publish.StopRun, TimeoutError, KeyError) as error:
                rec["error"] = publish.redact(str(error))[:400]
                print(f"{platform}: FAILED {post['id']}: {rec['error']}")
                save_state(state, f"{platform} error {post['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
