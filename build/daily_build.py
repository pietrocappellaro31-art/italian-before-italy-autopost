"""
Build and queue one day of posts (Reel + carousel + Story) from a day spec.

    python3 build/daily_build.py DAY_SPEC.json CLIPS_DIR [--manifest posts.json]

DAY_SPEC (written by the daily scheduled session in the private repo, specs/YYYY-MM-DD.json):
{
  "date": "2026-11-23",
  "reel":     {"id_slug": "bar-dialogue", "lesson": "IBI-L0003", "beats": [...reel beats...], "caption": "..."},
  "carousel": {"id_slug": "cafe-phrases", "lesson": "IBI-L0004", "spec": {...slides spec...}, "caption": "..."},
  "story":    {"id_slug": "quiz", "lesson": "IBI-L0005", "spec": {...story spec...}},
  "carousel2": {...same as carousel, a second, different lesson, plus "hook": {"title","hl","cover"?,"sub"?,"vo"},
                optional English "vo" on teaching/quiz/answer slides, and a Reel caption...},   # 15:10 ET
                -> rendered as a SLIDE REEL (owner 3 Dec 2026): hook, the slides in a frame, booking cta, original
                   music and English narration; no Italian audio, so it uses no recordings. "as_reel": false
                   keeps it a plain carousel.
  "reel2":     {...same as reel, from the calendar day's `second` lesson...}   # 19:05 ET
}
Owner decision 3 Dec 2026: 3 Reels (12:35 and 19:05 in Pietro's voice, 15:10 slide Reel) + 1 carousel + 1 Story a
day (+ booking Story Mon/Wed/Fri 18:30). Every Reel and carousel caption asks for a comment.
Any part may be omitted (a gate failed). Renders into media/, writes captions to build/captions/,
lints captions, queues each post at its slot (Story 07:30, Carousel 08:10 and 15:10, Reel 12:35 and 19:05 ET) and
validates the manifest. Nothing is published here: GitHub Actions publishes when the slot comes.
Exit code 0 = all requested posts queued.
"""

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent
BUILD = REPO / "build"
EM_DASH = "—"


def lint_caption(text):
    problems = []
    first = text.strip().splitlines()[0] if text.strip() else ""
    if not first:
        problems.append("empty caption")
    if len(first) > 125:
        problems.append(f"first line {len(first)} chars > 125")
    tags = re.findall(r"#\w+", text)
    if len(tags) > 5:
        problems.append(f"{len(tags)} hashtags > 5")
    if any(t.lower() in ("#fyp", "#viral", "#explore") for t in tags):
        problems.append("banned hashtag")
    if EM_DASH in text:
        problems.append("em dash")
    if "​" in text or "﻿" in text:
        problems.append("invisible characters")
    if len(text) > 2200:
        problems.append("caption > 2200 chars")
    return problems


EPOCH = "2026-11-22"
CYCLE = ["blue", "white", "cream"]          # grid colour rotation, post after post (owner 26 Nov 2026)
BEAT_MOODS = ["pop", "bounce", "lofi"]      # upbeat original music, rotated by day
BOOK_VO = "Book an intro session with Pietro. Link in bio."   # voice.py makes "Pietro" audible
BOOK_CAPTION = "Book an intro session with Pietro: link in bio."


SECOND_SLOTS = {"carousel2": "15:10", "reel2": "19:05"}


def house_plan(date):
    """Deterministic per-day choices. Grid order per day: carousel 08:10, Reel 12:35, carousel 15:10, Reel 19:05;
    colours rotate blue/white/cream across that order; every 3rd Reel ends with the booking CTA; Mon/Wed/Fri get
    the booking Story."""
    from datetime import date as D
    d = D.fromisoformat(date)
    o = (d - D.fromisoformat(EPOCH)).days
    g = 4 * o
    return {"carousel": CYCLE[g % 3], "reel": CYCLE[(g + 1) % 3], "carousel2": CYCLE[(g + 2) % 3],
            "reel2": CYCLE[(g + 3) % 3], "story": CYCLE[o % 3],
            "mood": BEAT_MOODS[(2 * o) % 3], "mood2": BEAT_MOODS[(2 * o + 1) % 3],
            "book": True, "book2": True,      # owner 28 Nov 20:46: every Reel ends with the booking invitation
            # Italian flag on every 3rd Reel cover: with 3 Reels a day it is the 15:10 slide Reel (owner 3 Dec 2026)
            "flag": False, "flag2": False, "flag3": True, "mood3": BEAT_MOODS[(2 * o + 2) % 3],
            "promo": d.weekday() in (0, 2, 4),
            "promo_variant": ((o // 7) * 3 + {0: 0, 2: 1, 4: 2}.get(d.weekday(), 0)) % 3}


def apply_house_plan(day):
    hp = house_plan(day["date"])
    for key in ("carousel", "carousel2"):
        if key in day and "spec" in day[key]:
            day[key]["spec"]["theme"] = hp[key]
            for sl in day[key]["spec"]["slides"]:          # cartoon Pietro is always on (owner 26-28 Nov)
                sl.pop("pietro", None)
    if "story" in day:
        day["story"]["spec"]["theme"] = hp["story"]
    for key, mood, book, flag in (("reel", "mood", "book", "flag"), ("reel2", "mood2", "book2", "flag2")):
        if key in day and "beats" in day[key]:            # motion Reels carry their own look (brand.json)
            beats = day[key]["beats"]
            beats[0]["theme"], beats[0]["mood"] = hp[key], hp[mood]
            beats[0]["flag"] = hp[flag]
            beats[0]["pietro"] = True                      # always on; outfit is his navy sweater by default
            for b in beats:
                b.pop("outfit", None)
            cta = beats[-1]
            if hp[book] and cta.get("kind") == "cta":
                cta["book"], cta["vo"] = True, BOOK_VO
            elif cta.get("kind") == "cta":
                cta.pop("book", None)
    return hp


def calendar_clips(clips_dir, date):
    """Allowed clips for (reel, reel2) on `date` from the private calendar's groups, or (None, None) if unknown."""
    cal = pathlib.Path(clips_dir).resolve().parent.parent / "plans" / "calendar.json"
    if not cal.is_file():
        return None, None
    c = json.loads(cal.read_text())
    day = next((d for d in c["days"] if d["date"] == date), None)
    if not day:
        return None, None

    def allowed(groups):
        return {cid for g in groups for cid in c["groups"].get(g, [])}
    return allowed(day.get("groups", [])), (allowed(day["second"]["groups"]) if day.get("second") else set())


def reel_clips(r):
    out = set()
    for b in r["beats"]:
        for cid in [b.get("clip")] + [o.get("clip") for o in b.get("pairs", []) if isinstance(o, dict)]:
            if cid:
                out.add(cid)
    return out


def earlier_reel_clips(clips_dir, date):
    """Clips used in Reels of days before `date` (from the private repo's specs/). Review Reels may use only these."""
    specs = pathlib.Path(clips_dir).resolve().parent.parent / "specs"
    used = set()
    for f in sorted(specs.glob("*.json")):
        if f.stem >= date:
            continue
        sp = json.loads(f.read_text())
        for key in ("reel", "reel2"):
            for b in sp.get(key, {}).get("beats", []):
                for c in [b.get("clip")] + [o.get("clip") for o in b.get("pairs", []) if isinstance(o, dict)]:
                    if c:
                        used.add(c)
    return used


def lint_graphics(day):
    """Carousel and Story graphics standard (owner 26 Nov 2026)."""
    sys.path.insert(0, str(BUILD))
    import icons
    problems = []
    for key in ("carousel", "carousel2"):
        if key not in day or "spec" not in day[key]:
            continue
        for i, sl in enumerate(day[key]["spec"]["slides"]):
            if sl["kind"] in ("cover", "phrase", "list", "compare") and not sl.get("pics"):
                problems.append(f"{key} slide {i + 1} ({sl['kind']}) has no pics")
            for nm in sl.get("pics", []):
                if nm not in icons.ICONS:
                    problems.append(f"{key} slide {i + 1}: unknown picture '{nm}'")
    if "story" in day:
        pic = day["story"]["spec"].get("pic")
        if not pic:
            problems.append("story has no pic")
        elif pic not in icons.ICONS:
            problems.append(f"story: unknown picture '{pic}'")
    return problems


def lint_reel_standard(r):
    """House standard for every Reel (owner decisions 22 Nov 2026). Returns a list of problems."""
    sys.path.insert(0, str(BUILD))
    import icons
    import voice
    beats, problems = r["beats"], []
    if not beats or beats[0]["kind"] != "hook" or beats[-1]["kind"] != "cta":
        problems.append("Reel must start with a hook and end with a cta")
    hook = beats[0] if beats else {}
    if "Pietro" not in (hook.get("sub", "") + hook.get("vo", "")):
        problems.append("hook must name the voice: 'Pietro, a native speaker' (in the hook sub)")
    # owner 7 Dec 2026: cold open (Pietro's Italian at second zero), then straight into a quiz
    if not hook.get("clip"):
        problems.append("cold open: the hook must play one of Pietro's clips from second zero (hook 'clip')")
    if len(beats) > 1 and beats[1]["kind"] != "quiz":
        problems.append("the beat after the hook must be a quiz (challenge first, then the answer and the meaning)")
    if "Pietro" not in r.get("caption", ""):
        problems.append("Reel caption must say it is voiced by Pietro, a native speaker")
    for i, b in enumerate(beats):
        if b["kind"] in ("hook", "listen", "meaning", "pair") and not b.get("pics") and not b.get("art"):
            problems.append(f"beat {i} ({b['kind']}) has no pics")
        for nm in b.get("pics", []) + b.get("option_icons", []):
            if nm not in icons.ICONS:
                problems.append(f"beat {i}: unknown picture '{nm}'")
        if b.get("option_icons") and len(b["option_icons"]) != len(b.get("options", [])):
            problems.append(f"beat {i}: option_icons must match options")
        if b["kind"] in ("quiz", "turn", "cta") and not b.get("vo"):
            problems.append(f"beat {i} ({b['kind']}) has no English narration (vo)")
        if b.get("vo"):
            try:
                voice.check_english(b["vo"])
            except voice.ItalianInNarration as e:
                problems.append(f"beat {i}: {e}")
        if not b.get("particles"):
            problems.append(f"beat {i} has no particles")
    if not any(b["kind"] == "quiz" for b in beats):
        problems.append("Reel needs at least one quiz")
    if len(hook.get("title", "")) > 60:
        problems.append("hook title over 60 characters: make it punchier")
    if hook.get("vo"):
        problems.append("cold open: no narration on the hook (the title and Pietro's voice do the work)")
    if beats and beats[-1].get("book") and BOOK_CAPTION.lower() not in r.get("caption", "").lower():
        problems.append(f"booking Reel: caption must include '{BOOK_CAPTION}'")
    return problems


COMMENT_WORDS = ("comment",)
# Owner 10 Dec 2026: 3 trial Reels a day (shown only to non-followers). Each is a copy of one of the day's Reels
# with a DIFFERENT HOOK, so the hooks are A/B tested. Spec: "trial": {"title" (<= 60), "hl", "cover"?} on reel,
# carousel2 and reel2. Nothing else to write; a missing "trial" just means no trial for that Reel.
TRIAL_SLOTS = {"reel": "08:35", "carousel2": "15:35", "reel2": "18:35"}
# Owner 10 Dec 2026: DESIGN LAB, one MORE trial Reel a day for 90 days (12 Dec 2026 to 11 Mar 2027): the 12:35
# lesson Reel in Pietro's voice re-rendered in the design of the current 3-day block (build/design_lab.json:
# palette, cartoon on/off, scene on/off, pace, title position; D01/D15/D30 = house design as control). Automatic,
# nothing to write in the spec. Adds to the regular posts and the 3 hook trials; replaces nothing.
DESIGN_LAB = BUILD / "design_lab.json"


def design_block(date):
    if not DESIGN_LAB.exists():
        return None
    for b in json.loads(DESIGN_LAB.read_text())["blocks"]:
        if b["from"] <= date <= b["to"]:
            return b
    return None
HOOK_VO_WORDS = 12
MAX_REEL_SECONDS = 24          # owner 7 Dec 2026: skip rate 60-80%, ~6 s watched; short quiz Reels, target 15-20 s
SHARE_LINE = "send this to"    # owner 7 Dec 2026: every Reel caption asks for a share
SLIDE_SECONDS = {"phrase": 3.0, "compare": 3.8, "quiz": 4.0, "answer": 2.8}


def lint_engagement(caption, kind):
    """Owner 3 Dec 2026: every Reel and carousel caption asks for a comment; 7 Dec: every Reel asks for a share."""
    problems = []
    if not any(w in caption.lower() for w in COMMENT_WORDS):
        problems.append(f"{kind} caption must ask for a comment (e.g. 'Write your answer in the comments: A or B?')")
    if kind.startswith("reel") or kind == "carousel2":
        if SHARE_LINE not in caption.lower():
            problems.append(f"{kind} caption must ask for a share (e.g. 'Send this to the friend you're going to Italy with.')")
    return problems


def slide_reel_beats(c, files, media, hp, date):
    """Beats for the 15:10 slide Reel: hook, each teaching/quiz/answer slide in a frame, booking cta."""
    spec, hook = c["spec"], c["hook"]
    slides = spec["slides"]
    beans = "beans" if scenes_food(spec) else "letters"
    cover = next((s for s in slides if s["kind"] == "cover"), {})
    beats = [{"kind": "hook", "series": spec["series"], "title": hook["title"], "hl": hook["hl"],
              "seconds": 1.8, "vo": hook["vo"], "pics": cover.get("pics", [])[:3], "particles": beans,
              "seed": int(date[-2:]), "theme": hp["carousel2"], "mood": hp["mood3"], "flag": hp["flag3"],
              "pietro": True}]
    for k in ("cover", "sub", "backdrop"):
        if hook.get(k) or (k == "backdrop" and spec.get("backdrop")):
            beats[0][k] = hook.get(k) or spec.get(k)
    for s, f in zip(slides, files):
        if s["kind"] in ("cover", "cta"):
            continue
        secs = SLIDE_SECONDS.get(s["kind"], 3.6)
        if s["kind"] == "list":
            secs = 2.6 + 0.8 * len(s.get("items", []))
        b = {"kind": "slide", "image": str(media / f), "slide_kind": s["kind"], "series": spec["series"],
             "seconds": secs, "particles": beans}
        if s.get("vo"):
            b["vo"] = s["vo"]
        beats.append(b)
    any_vo = any(b.get("vo") for b in beats)
    beats.append({"kind": "cta", "book": True, "vo": BOOK_VO, "seconds": 3.0, "particles": beans,
                  "credit": "English narration: AI voice" if any_vo else ""})
    return beats


def scenes_food(spec):
    text = " ".join(str(v) for s in spec["slides"] for v in s.values()).lower()
    return any(w in text for w in ("caff", "coffee", "cornetto", "bar ", "restaurant", "ristorante", "food", "menu"))


def lint_slide_reel(c):
    sys.path.insert(0, str(BUILD))
    import voice
    problems = []
    hook = c.get("hook") or {}
    for k in ("title", "hl", "vo"):
        if not hook.get(k):
            problems.append(f"carousel2 needs hook.{k} (it becomes the 15:10 slide Reel)")
    if len(hook.get("title", "")) > 60:
        problems.append("slide Reel hook title over 60 characters")
    if len(hook.get("vo", "").split()) > 8:
        problems.append("slide Reel hook narration over 8 words: get to the first slide fast")
    vos = [hook.get("vo", "")] + [s.get("vo", "") for s in c["spec"]["slides"]]
    for v in filter(None, vos):
        try:
            voice.check_english(v)
        except voice.ItalianInNarration as e:
            problems.append(f"slide Reel narration: {e}")
    cap = c.get("caption", "")
    if BOOK_CAPTION.lower() not in cap.lower():
        problems.append(f"slide Reel caption must include '{BOOK_CAPTION}'")
    if any(w in cap.lower() for w in ("swipe", "slide ")):
        problems.append("slide Reel caption must not talk about swiping or slides")
    return problems


def lint_trial(trial, original_title):
    problems = []
    if not trial.get("title") or not trial.get("hl"):
        problems.append("trial needs a title and hl")
    if len(trial.get("title", "")) > 60:
        problems.append("trial title over 60 characters")
    if trial.get("title", "").strip().lower() == (original_title or "").strip().lower():
        problems.append("trial hook must differ from the original hook (that is the test)")
    for w in trial.get("hl", "").split():
        if w.lower().strip("?!.,") not in trial.get("title", "").lower():
            problems.append(f"trial hl word '{w}' is not in its title")
    return problems


def build_trial(beats, trial, src_name, rkey, cap_text, clips, media, manifest, date, lesson, audio_kind, ai):
    """Render the same Reel with a different hook and queue it as a trial Reel."""
    import copy
    tb = copy.deepcopy(beats)
    tb[0]["title"], tb[0]["hl"] = trial["title"], trial["hl"]
    tb[0].pop("cover", None)
    if trial.get("cover"):
        tb[0]["cover"] = trial["cover"]
    name = src_name.replace(f"{date}-r3-", f"{date}-t3-").replace(f"{date}-r-", f"{date}-t{1 if rkey == 'reel' else 2}-")
    lines = cap_text.strip().split("\n")
    lines[0] = trial.get("line") or trial["title"]
    cap = REPO / "build" / "captions" / f"{name}.clean.txt"
    cap.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    problems = lint_caption(cap.read_text())
    if problems:
        raise SystemExit(f"caption lint ({name}): {problems}")
    with tempfile.TemporaryDirectory() as tmp:
        pathlib.Path(tmp, "beats.json").write_text(json.dumps(tb, ensure_ascii=False))
        run(["python3", BUILD / "reel_anim.py", pathlib.Path(tmp, "beats.json"), clips, pathlib.Path(tmp, "out")])
        shutil.copy(pathlib.Path(tmp, "out", "reel.mp4"), media / f"{name}.mp4")
        shutil.copy(pathlib.Path(tmp, "out", "cover.jpg"), media / f"{name}-cover.jpg")
    run(["python3", BUILD / "schedule.py", "--type", "reel", "--id", name, "--lesson", lesson, "--date", date,
         "--approval", f"AUTO-{date}", "--ai-generated", "true" if ai else "false", "--media", f"{name}.mp4",
         "--cover", f"{name}-cover.jpg", "--caption", str(cap.relative_to(REPO)), "--audio-kind", audio_kind,
         "--manifest", manifest, "--at", TRIAL_SLOTS[rkey], "--trial"])
    return name


def build_design_trial(r, block, src_name, clips, media, manifest, date):
    """Design lab: the same Reel (same hook, same voice) in this block's design, queued as a trial at 19:36."""
    import copy
    beats = copy.deepcopy(r["beats"])
    beats[0]["style"] = block["style"]
    beats[0]["seed"] = int(beats[0].get("seed", 1)) + 101          # fresh motion even for the control blocks
    name = src_name.replace(f"{date}-r-", f"{date}-t4-")
    cap = REPO / "build" / "captions" / f"{name}.clean.txt"
    cap.write_text(r["caption"].strip() + "\n", encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        pathlib.Path(tmp, "beats.json").write_text(json.dumps(beats, ensure_ascii=False))
        run(["python3", BUILD / "reel_anim.py", pathlib.Path(tmp, "beats.json"), clips, pathlib.Path(tmp, "out")])
        shutil.copy(pathlib.Path(tmp, "out", "reel.mp4"), media / f"{name}.mp4")
        shutil.copy(pathlib.Path(tmp, "out", "cover.jpg"), media / f"{name}-cover.jpg")
    slot = json.loads(DESIGN_LAB.read_text())["slot"]
    run(["python3", BUILD / "schedule.py", "--type", "reel", "--id", name, "--lesson", r["lesson"], "--date", date,
         "--approval", f"AUTO-{date}", "--ai-generated", "true" if any(b.get("vo") for b in beats) else "false",
         "--media", f"{name}.mp4", "--cover", f"{name}-cover.jpg", "--caption", str(cap.relative_to(REPO)),
         "--audio-kind", "native_recording", "--manifest", manifest, "--at", slot, "--trial",
         "--experiment", block["design"]])
    return name


# ------------------------------------------------------------------------------------------- motion standard
# Owner 13 Dec 2026 (23:35): the motion engine (build/motion/, brand.json) is THE standard for every Reel from
# now on: word-by-word captions in the channel's colours, living background, stage scenes (listen, quiz, chat,
# list, arrows, circles, cup, stamp), context sound effects, the "Follow for more" outro, -14 LUFS, captions file,
# automated QC. A Reel spec with "motion": {...} is rendered by it; the old cartoon renderer stays only for older
# specs. The 15:10 Reel is carousel2's "motion" script (narration only, no Italian audio).
MOTION = BUILD / "motion"
BOOK_LINE = "Book an intro session with Pietro."


def motion_clips(script):
    out = []
    for b in script["beats"]:
        v = b["visual"]
        if v.get("clip"):
            out.append((v["clip"], v.get("text")))
        for m in v.get("messages", []):
            out.append((m["clip"], m["text"]))
    return out


def lint_motion(script, allowed, manifest_texts, voice_ok=True):
    sys.path.insert(0, str(BUILD))
    import voice
    problems = []
    beats = script.get("beats") or []
    if len(beats) < 3:
        problems.append("motion: at least 3 beats (hook, body, booking)")
        return problems
    if len(beats[0]["say"].split()) > 7:
        problems.append("motion: the hook line is at most 7 words (one phrase that stops the scroll in 2 s)")
    if BOOK_LINE.lower() not in beats[-1]["say"].lower():
        problems.append(f"motion: the last beat must say '{BOOK_LINE} Link in bio.' (the engine adds 'Follow for more.')")
    for i, b in enumerate(beats):
        for key in ("say", "reveal_say"):
            line = b.get(key) if key == "say" else b["visual"].get(key)
            if line and voice_ok:
                try:
                    voice.check_english(line)
                    voice.check_speakable(line)
                except Exception as e:                  # the narrator speaks English only, and every word
                    problems.append(f"motion beat {i + 1} {key}: {e}")
        if b["visual"]["type"] == "list" and len(b["say"].split()) < 2 * len(b["visual"].get("items", [])):
            problems.append(f"motion beat {i + 1}: a list beat must narrate its items (about 2+ words per item), "
                            "or the list plays in silence (QC voice-gap limit 1.2 s)")
        if b["visual"]["type"] not in ("cup", "chat", "list", "arrows", "circles", "stamp", "listen", "quiz"):
            problems.append(f"motion beat {i + 1}: unknown scene {b['visual']['type']}")
    for cid, txt in motion_clips(script):
        if allowed is not None and cid not in allowed:
            problems.append(f"motion: clip {cid} is outside this Reel's lesson")
        if cid not in manifest_texts:
            problems.append(f"motion: unknown clip {cid}")
        elif txt is not None and txt != manifest_texts[cid]:
            problems.append(f"motion: on-screen text for {cid} must be exactly '{manifest_texts[cid]}'")
    return problems


def build_motion(script, name, caption, clips, media, manifest, date, lesson, at, audio_kind, trial=None, trial_at=None,
                 series_counter=None):
    """Render a Reel with the motion engine, check its QC, queue it (and its hook trial)."""
    import copy
    sys.path.insert(0, str(MOTION))
    import engine
    queued = []
    sp_state = MOTION / "series_state.json"                   # episode numbers per series, stable on rebuild
    st = json.loads(sp_state.read_text()) if sp_state.exists() else {"next": {}, "by_id": {}}
    ser = script.get("series", "cafe")
    if name not in st["by_id"]:
        st["by_id"][name] = st["next"].get(ser, 1)
        st["next"][ser] = st["by_id"][name] + 1
    script["episode"] = st["by_id"][name]
    if f"{date}-r3-" in name:
        script["flag"] = True                                   # Italian flag on the 15:10 Reel's cover
    if not os.environ.get("IBI_DRY_EPISODES"):
        sp_state.write_text(json.dumps(st, indent=1, sort_keys=True) + "\n")
    for b in script["beats"]:                                  # the passport stamp shows the post's year
        if b["visual"]["type"] == "stamp":
            b["visual"].setdefault("year", date[:4])
    jobs = [(script, name, at, False)]
    if trial:
        ts = copy.deepcopy(script)
        ts["beats"][0]["say"], ts["beats"][0]["show"] = trial["say"], trial.get("show", trial["say"])
        tname = name.replace(f"{date}-r3-", f"{date}-t3-").replace(f"{date}-r-", f"{date}-t{1 if at == '12:35' else 2}-")
        jobs.append((ts, tname, trial_at, True))
    for sc, nm, slot, is_trial in jobs:
        with tempfile.TemporaryDirectory() as tmp:
            sp = pathlib.Path(tmp, "script.json")
            sp.write_text(json.dumps(sc, ensure_ascii=False))
            qc = engine.render(str(sp), clips, str(pathlib.Path(tmp, "out")))
            if not qc["passed"]:
                bad = {k: v for k, v in qc["checks"].items() if not v["ok"]}
                raise SystemExit(f"motion QC failed for {nm}: {json.dumps(bad)}")
            shutil.copy(pathlib.Path(tmp, "out", "reel.mp4"), media / f"{nm}.mp4")
            shutil.copy(pathlib.Path(tmp, "out", "cover.jpg"), media / f"{nm}-cover.jpg")
            shutil.copy(pathlib.Path(tmp, "out", "captions.srt"), pathlib.Path("/tmp") / f"{nm}.srt")
        cap_text = caption
        if is_trial:
            lines = caption.strip().split("\n")
            lines[0] = trial.get("line") or trial["say"]
            cap_text = "\n".join(lines)
        cap = REPO / "build" / "captions" / f"{nm}.clean.txt"
        cap.write_text(cap_text.strip() + "\n", encoding="utf-8")
        run(["python3", BUILD / "schedule.py", "--type", "reel", "--id", nm, "--lesson", lesson, "--date", date,
             "--approval", f"AUTO-{date}", "--ai-generated", "true", "--media", f"{nm}.mp4", "--cover", f"{nm}-cover.jpg",
             "--caption", str(cap.relative_to(REPO)), "--audio-kind", audio_kind, "--manifest", manifest,
             "--at", slot] + (["--trial"] if is_trial else []))
        queued.append(nm)
    return queued


def manifest_texts(clips_dir):
    m = json.loads((pathlib.Path(clips_dir).resolve().parent / "clip-manifest.json").read_text())
    cl = m.get("clips", m)
    items = cl.items() if isinstance(cl, dict) else [(c["id"], c) for c in cl]
    return {k: v["text"] for k, v in items}


def run(cmd):
    out = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(f"FAILED: {' '.join(map(str, cmd))}\n{out.stdout[-800:]}\n{out.stderr[-800:]}")
    return out.stdout.strip()


def build_slide_reel(c, name, cap, clips, media, hp, date, manifest):
    """Render carousel2's slides, then the 15:10 slide Reel from them (no Italian audio, no recordings used)."""
    narrate = bool(os.environ.get("KOKORO_DIR") and os.environ.get("SHERPA_DIR"))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "spec.json").write_text(json.dumps(c["spec"], ensure_ascii=False))
        files = run(["python3", BUILD / "slides.py", "carousel", tmp / "spec.json", tmp, name]).split()
        beats = slide_reel_beats(c, files, tmp, hp, date)
        if not narrate:
            print("WARNING: English narrator not set up; building the slide Reel without narration")
            for b in beats:
                b.pop("vo", None)
            beats[-1]["credit"] = ""
        (tmp / "beats.json").write_text(json.dumps(beats, ensure_ascii=False))
        run(["python3", BUILD / "reel_anim.py", tmp / "beats.json", clips, tmp / "out"])
        shutil.copy(tmp / "out" / "reel.mp4", media / f"{name}.mp4")
        shutil.copy(tmp / "out" / "cover.jpg", media / f"{name}-cover.jpg")
        shutil.copy(tmp / "out" / "contact-sheet.jpg", pathlib.Path("/tmp") / f"{name}-sheet.jpg")
        trial_name = None
        if c.get("trial"):
            trial_name = "pending"
            trial_beats = beats
    probe = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration",
                 "-of", "compact=p=0", media / f"{name}.mp4"])
    if "h264" not in probe or "aac" not in probe or "width=1080" not in probe:
        raise SystemExit(f"bad slide reel encode: {probe}")
    run(["python3", BUILD / "schedule.py", "--type", "reel", "--id", name, "--lesson", c["lesson"], "--date", date,
         "--approval", f"AUTO-{date}", "--ai-generated", "true" if narrate else "false", "--media", f"{name}.mp4",
         "--cover", f"{name}-cover.jpg", "--caption", str(cap.relative_to(REPO)),
         "--audio-kind", "approved_non_teaching", "--manifest", manifest, "--at", SECOND_SLOTS["carousel2"]])
    if trial_name:
        # slide images live in a temp dir that is gone: re-render the slides for the trial
        with tempfile.TemporaryDirectory() as tmp2:
            tmp2 = pathlib.Path(tmp2)
            (tmp2 / "spec.json").write_text(json.dumps(c["spec"], ensure_ascii=False))
            files = run(["python3", BUILD / "slides.py", "carousel", tmp2 / "spec.json", tmp2, name]).split()
            beats = slide_reel_beats(c, files, tmp2, hp, date)
            if not narrate:
                for b in beats:
                    b.pop("vo", None)
                beats[-1]["credit"] = ""
            return build_trial(beats, c["trial"], name, "carousel2", cap.read_text(), clips, media, manifest, date,
                               c["lesson"], "approved_non_teaching", narrate)


def main(argv):
    spec_path, clips = pathlib.Path(argv[1]), pathlib.Path(argv[2]).resolve()
    manifest = argv[argv.index("--manifest") + 1] if "--manifest" in argv else str(REPO / "posts.json")
    day = json.loads(spec_path.read_text())
    date = day["date"]
    media, captions = REPO / "media", BUILD / "captions"
    media.mkdir(exist_ok=True)
    captions.mkdir(exist_ok=True)
    queued = []
    hp = apply_house_plan(day)
    gfx = lint_graphics(day)
    if gfx:
        raise SystemExit("Graphics standard not met:\n  " + "\n  ".join(gfx))
    print(f"house plan {date}: {hp}")

    if "story" in day:
        s = day["story"]
        name = f"{date}-s-{s['id_slug']}"
        with tempfile.TemporaryDirectory() as tmp:
            pathlib.Path(tmp, "spec.json").write_text(json.dumps(s["spec"], ensure_ascii=False))
            run(["python3", BUILD / "slides.py", "story", pathlib.Path(tmp, "spec.json"), media, name])
        run(["python3", BUILD / "schedule.py", "--type", "story", "--id", name, "--lesson", s["lesson"], "--date", date,
             "--approval", f"AUTO-{date}", "--ai-generated", "false", "--media", f"{name}.jpg", "--manifest", manifest])
        queued.append(name)

    for ckey in ("carousel", "carousel2"):
        if ckey not in day:
            continue
        c = day[ckey]
        if ckey == "carousel2" and c.get("motion"):
            std = lint_motion(c["motion"], set(), manifest_texts(clips)) + lint_caption(c["caption"]) \
                + lint_engagement(c["caption"], ckey)
            if BOOK_CAPTION.lower() not in c["caption"].lower():
                std.append(f"Reel caption must include '{BOOK_CAPTION}'")
            if std:
                raise SystemExit(f"15:10 motion Reel standard not met:\n  " + "\n  ".join(std))
            queued += build_motion(c["motion"], f"{date}-r3-{c['id_slug']}", c["caption"], clips, media, manifest,
                                   date, c["lesson"], SECOND_SLOTS["carousel2"], "approved_non_teaching",
                                   c.get("trial"), TRIAL_SLOTS["carousel2"])
            continue
        as_reel = ckey == "carousel2" and c.get("as_reel", True)
        name = f"{date}-{'r3' if as_reel else 'c'}-{c['id_slug']}"
        problems = lint_caption(c["caption"]) + lint_engagement(c["caption"], ckey)
        if as_reel:
            problems += lint_slide_reel(c)
        if problems:
            raise SystemExit(f"caption lint ({name}): {problems}")
        cap = captions / f"{name}.clean.txt"
        cap.write_text(c["caption"].strip() + "\n", encoding="utf-8")
        if as_reel:
            if c.get("trial"):
                tp = lint_trial(c["trial"], c["hook"]["title"])
                if tp:
                    raise SystemExit(f"trial ({ckey}): {tp}")
            t = build_slide_reel(c, name, cap, clips, media, hp, date, manifest)
            queued.append(name)
            if t:
                queued.append(t)
            continue
        with tempfile.TemporaryDirectory() as tmp:
            pathlib.Path(tmp, "spec.json").write_text(json.dumps(c["spec"], ensure_ascii=False))
            files = run(["python3", BUILD / "slides.py", "carousel", pathlib.Path(tmp, "spec.json"), media, name]).split()
        run(["python3", BUILD / "schedule.py", "--type", "carousel", "--id", name, "--lesson", c["lesson"], "--date", date,
             "--approval", f"AUTO-{date}", "--ai-generated", "false", "--media", *files,
             "--caption", str(cap.relative_to(REPO)), "--manifest", manifest]
            + (["--at", SECOND_SLOTS[ckey]] if ckey in SECOND_SLOTS else []))
        queued.append(name)

    for rkey in ("reel", "reel2"):
        if rkey not in day:
            continue
        r = day[rkey]
        if r.get("motion"):
            name = f"{date}-r-{r['id_slug']}"
            allowed = calendar_clips(clips, date)[0 if rkey == "reel" else 1]
            std = lint_motion(r["motion"], allowed, manifest_texts(clips)) + lint_caption(r["caption"]) \
                + lint_engagement(r["caption"], rkey)
            if BOOK_CAPTION.lower() not in r["caption"].lower():
                std.append(f"Reel caption must include '{BOOK_CAPTION}'")
            if r.get("trial") and not r["trial"].get("say"):
                std.append("trial on a motion Reel needs a new hook line: {\"say\", \"show\"}")
            if std:
                raise SystemExit(f"Reel standard not met ({rkey}):\n  " + "\n  ".join(std))
            queued += build_motion(r["motion"], name, r["caption"], clips, media, manifest, date, r["lesson"],
                                   SECOND_SLOTS.get(rkey, "12:35"), "native_recording", r.get("trial"),
                                   TRIAL_SLOTS[rkey])
            continue
        std = lint_reel_standard(r) + lint_engagement(r.get("caption", ""), rkey)
        allowed = calendar_clips(clips, date)[0 if rkey == "reel" else 1]
        if allowed is not None:                            # each Reel uses only its calendar lesson's clips
            outside = sorted(reel_clips(r) - allowed)
            if outside:
                std.append(f"{rkey} uses clips outside its calendar lesson: {outside}")
        if r.get("trial"):
            std += [f"trial: {x}" for x in lint_trial(r["trial"], r["beats"][0].get("title"))]
        if std:
            raise SystemExit(f"Reel standard not met ({rkey}):\n  " + "\n  ".join(std))
        if any(b.get("vo") for b in r["beats"]) and not (os.environ.get("KOKORO_DIR") and os.environ.get("SHERPA_DIR")):
            print("WARNING: English narrator not set up; building this Reel without narration")
            for b in r["beats"]:
                b.pop("vo", None)
        name = f"{date}-r-{r['id_slug']}"
        problems = lint_caption(r["caption"])
        if problems:
            raise SystemExit(f"caption lint ({name}): {problems}")
        cap = captions / f"{name}.clean.txt"
        cap.write_text(r["caption"].strip() + "\n", encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            pathlib.Path(tmp, "beats.json").write_text(json.dumps(r["beats"], ensure_ascii=False))
            run(["python3", BUILD / "reel_anim.py", pathlib.Path(tmp, "beats.json"), clips, pathlib.Path(tmp, "out")])
            shutil.copy(pathlib.Path(tmp, "out", "reel.mp4"), media / f"{name}.mp4")
            shutil.copy(pathlib.Path(tmp, "out", "cover.jpg"), media / f"{name}-cover.jpg")
        probe = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration",
                     "-of", "compact=p=0", media / f"{name}.mp4"])
        if "h264" not in probe or "aac" not in probe or "width=1080" not in probe:
            raise SystemExit(f"bad reel encode: {probe}")
        secs = float(re.search(r"duration=([\d.]+)", probe).group(1))
        if secs > MAX_REEL_SECONDS:
            for f in (media / f"{name}.mp4", media / f"{name}-cover.jpg"):
                f.unlink(missing_ok=True)
            raise SystemExit(f"{rkey} is {secs:.1f}s > {MAX_REEL_SECONDS}s: drop a beat or shorten holds and rebuild")
        run(["python3", BUILD / "schedule.py", "--type", "reel", "--id", name, "--lesson", r["lesson"], "--date", date,
             "--approval", f"AUTO-{date}", "--ai-generated",
             "true" if any(b.get("vo") for b in r["beats"]) else "false", "--media", f"{name}.mp4",
             "--cover", f"{name}-cover.jpg", "--caption", str(cap.relative_to(REPO)),
             "--audio-kind", "native_recording", "--manifest", manifest]
            + (["--at", SECOND_SLOTS[rkey]] if rkey in SECOND_SLOTS else []))
        queued.append(name)
        if r.get("trial"):
            queued.append(build_trial(r["beats"], r["trial"], name, rkey, r["caption"], clips, media, manifest, date,
                                      r["lesson"], "native_recording", any(b.get("vo") for b in r["beats"])))
        paused = json.loads(pathlib.Path(manifest).read_text()).get("trials_paused")
        block = design_block(date) if rkey == "reel" and not paused else None
        if block:
            queued.append(build_design_trial(r, block, name, clips, media, manifest, date))

    if hp["promo"] and day.get("promo", True):
        name = f"{date}-s-book"
        with tempfile.TemporaryDirectory() as tmp:
            gift = "2026-12-05" <= date <= "2026-12-24"        # owner 4 Dec 2026: Christmas gift cards
            pathlib.Path(tmp, "spec.json").write_text(json.dumps({"variant": hp["promo_variant"], "pietro": True,
                                                                 "gift": gift}))
            run(["python3", BUILD / "slides.py", "promo", pathlib.Path(tmp, "spec.json"), media, name])
        run(["python3", BUILD / "schedule.py", "--type", "story", "--id", name, "--lesson", "IBI-BOOK", "--date", date,
             "--approval", f"AUTO-{date}", "--ai-generated", "false", "--media", f"{name}.jpg", "--at", "18:30",
             "--promo", "--manifest", manifest])
        queued.append(name)

    sys.path.insert(0, str(REPO))
    import publish
    problems = publish.validate_manifest(json.loads(pathlib.Path(manifest).read_text()))
    if problems:
        raise SystemExit(f"manifest invalid after queueing: {problems}")
    print("queued:", ", ".join(queued))


if __name__ == "__main__":
    main(sys.argv)
