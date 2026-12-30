"""
Queue one approved, final asset set into posts.json.

    python3 build/schedule.py --type carousel --id 2026-12-01-c-coffee --lesson IBI-L0001 \
        --date 2026-12-01 --approval IBI-BATCH-2026W49 --ai-generated false \
        --media 2026-12-01-c-01.jpg 2026-12-01-c-02.jpg \
        --caption build/captions/2026-12-01-c.clean.txt

    Reels add:  --audio-kind native_recording --cover 2026-12-01-r-cover.jpg
    Stories:    no --caption; optional --requires 2026-11-30-s-quiz

Rules enforced here (see docs/publishing-runbook.md):
  * the slot time comes from SLOTS_ET for the format; UTC is computed per date with zoneinfo (DST-safe)
  * every media file must already be in media/; its sha256 is recorded, as is the caption's
  * one entry per format per Eastern day; ids are never reused
  * a published or in-flight entry is never replaced
Use --manifest to point at a draft manifest while testing.
"""

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")
REPO = pathlib.Path(__file__).resolve().parent.parent
SLOTS_ET = {"story": time(7, 30), "carousel": time(8, 10), "reel": time(12, 35)}   # owner-approved hypotheses


def slot_utc(day, kind):
    local = datetime.combine(day, SLOTS_ET[kind], EASTERN)
    return local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def push_clean(manifest, name, path, branch="music-free"):
    """Puts the music-free copy on its own branch, which holds only the copies of Reels still waiting and has no history, so
    the repository does not grow by a second video per Reel."""
    git = lambda *c, **k: subprocess.run(["git", *c], cwd=REPO, check=True, capture_output=True, text=True, **k).stdout.strip()
    waiting = {p.get("video_clean") for p in manifest["posts"] if p["status"] in ("approved", "retryable_error")}
    rows = []
    if git("ls-remote", "origin", f"refs/heads/{branch}"):
        git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
        rows = [r for r in git("ls-tree", f"refs/remotes/origin/{branch}").splitlines() if r.split("\t")[1] in waiting - {name}]
    rows.append(f"100644 blob {git('hash-object', '-w', str(pathlib.Path(path).resolve()))}\t{name}")
    commit = git("commit-tree", git("mktree", input="\n".join(rows) + "\n"), "-m", "Music-free copies of the waiting Reels")
    git("push", "-q", "-f", "origin", f"{commit}:refs/heads/{branch}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True, choices=sorted(SLOTS_ET))
    ap.add_argument("--id", required=True)
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--date", required=True, help="Eastern calendar date, YYYY-MM-DD")
    ap.add_argument("--approval", required=True)
    ap.add_argument("--ai-generated", required=True, choices=("true", "false"))
    ap.add_argument("--media", nargs="+", required=True)
    ap.add_argument("--caption")
    ap.add_argument("--cover")
    ap.add_argument("--clean", help="path of the music-free copy the build made (<out>-clean.mp4); see docs/instagram-music.md")
    ap.add_argument("--audio-kind", default="none")
    ap.add_argument("--requires")
    ap.add_argument("--at", help="HH:MM Eastern, overrides the format's slot (owner-approved only)")
    ap.add_argument("--cap-exempt", help="reason, e.g. 'owner approved 2 Reels on 22 Nov in chat'")
    ap.add_argument("--promo", action="store_true", help="booking Story (owner decision 26 Nov: Mon/Wed/Fri 18:30)")
    ap.add_argument("--trial", action="store_true", help="trial Reel (owner 10 Dec 2026), shown only to non-followers")
    ap.add_argument("--experiment", help="design-lab block id, e.g. D07 (owner 10 Dec 2026)")
    ap.add_argument("--manifest", default=str(REPO / "posts.json"))
    a = ap.parse_args(argv)

    manifest_path = pathlib.Path(a.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    day = date.fromisoformat(a.date)
    if a.at:
        hh, mm = map(int, a.at.split(":"))
        scheduled = datetime.combine(day, time(hh, mm), EASTERN).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    else:
        scheduled = slot_utc(day, a.type)

    per_day = {"story": 1, "carousel": 2, "reel": 3}     # owner 3 Dec 2026: 3 Reels (one is the slide Reel)
    if a.promo and a.type != "story":
        sys.exit("--promo is only for Stories")
    same = []
    for post in manifest["posts"]:
        if post["id"] == a.id:
            sys.exit(f"id {a.id} already exists (status {post['status']}); ids are never reused")
        same_day = datetime.fromisoformat(post["scheduled_utc"].replace("Z", "+00:00")).astimezone(EASTERN).date()
        if (post["type"] == a.type and same_day == day and post["status"] not in ("missed", "rejected")
                and not post.get("cap_exempt") and bool(post.get("promo")) == a.promo
                and bool(post.get("trial")) == a.trial):
            same.append(post["id"])
    if a.trial and a.type != "reel":
        sys.exit("--trial is only for Reels")
    if not a.cap_exempt and len(same) >= (1 if a.promo else 4 if a.trial else per_day[a.type]):
        sys.exit(f"{a.type} already planned for {day}: {', '.join(same)}")

    hashes = {}
    for name in a.media + ([a.cover] if a.cover else []):
        path = REPO / "media" / name
        if not path.is_file() or path.stat().st_size == 0:
            sys.exit(f"missing or empty media/{name}")
        hashes[name] = sha(path)
    if a.type == "story" and a.caption:
        sys.exit("stories take no caption")
    if a.caption:
        cap = REPO / a.caption
        hashes["caption"] = hashlib.sha256(cap.read_text(encoding="utf-8").strip().encode()).hexdigest()

    clean = None
    if a.type == "reel":
        if a.clean:
            if not pathlib.Path(a.clean).is_file():
                sys.exit(f"missing {a.clean}")
            clean = a.media[0][:-4] + "-clean.mp4"
            hashes[clean] = sha(pathlib.Path(a.clean))
            push_clean(manifest, clean, a.clean)
        else:
            print("WARNING: no --clean file, so this Reel gets no Instagram music (docs/instagram-music.md)")

    entry = {
        "id": a.id, "lesson_id": a.lesson, "type": a.type, "scheduled_utc": scheduled,
        "media": a.media, "caption_file": a.caption, "cover": a.cover,
        "audio_kind": a.audio_kind if a.type == "reel" else "none",
        "ai_generated": a.ai_generated == "true", "approval_id": a.approval,
        "asset_hashes": hashes, "requires_published": a.requires,
        "cap_exempt": a.cap_exempt, "promo": a.promo, "trial": a.trial, "experiment": a.experiment, "status": "approved", "container_id": None, "published_id": None,
        "published_at_utc": None, "attempts": 0, "last_error": None,
    }
    if clean:
        entry["video_clean"] = clean
    manifest["posts"].append(entry)
    manifest["posts"].sort(key=lambda p: p["scheduled_utc"])
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"queued {a.id} for {day} = {scheduled}")


if __name__ == "__main__":
    main()
