"""
Trending Audio Engine: picks a track from Instagram's own audio library for a Reel that is about to be published.

One self-contained file, the same in every channel's repository. What differs per channel is music.json (taste, volumes,
weights, switch). Standard library only; numpy and ffmpeg are used to listen to the candidates when they are available.

What it uses, and nothing else:
  GET /ig_audio?audio_type=music|original_sound&user_id=..[&search_query=..]   Meta's list; no query = what is trending
  GET /{ig-audio-id}?user_id=..                                                one track, checked again before use
Tracks are attached by id (audio_configuration on POST /{ig-user-id}/media), so Instagram plays its own licensed copy.
No song is ever saved, edited into a file or committed. Meta's temporary preview link (download_url) is streamed through
ffmpeg once to measure tempo, energy, brightness and loudness; only those numbers are kept.

The API gives an ORDER for trending audio, no play counts. So "trend" here is the position in Meta's list plus how many of
our own recent daily snapshots the track was in. Nothing else is claimed about popularity.

choose() never raises (except for errors the caller marks as fatal, such as an account block): any trouble returns an
empty list and the publisher carries on as it did before this file existed.

    python3 trending_audio.py --explain "caption text"      rank the cached list offline, for a look at the scoring
"""

import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timedelta, timezone

VERSION = "1.5"
HERE = os.path.dirname(os.path.abspath(__file__))

DEFAULTS = {
    "enabled": True,
    "category": "general",
    "languages": ["en"],
    "default_profile": "voiceover",
    # starting weights (owner, 30 Dec 2026); a metric with no data gives its share to the others
    "weights": {"trend": 35, "relevance": 30, "emotion": 20, "performance": 10, "variety": 5},
    # music volume, 1 to 100 (Meta's scale). The exact figure inside the range comes from the track's measured loudness.
    "volumes": {"voiceover": [8, 15], "dialogue": [8, 15], "tutorial": [5, 12], "text": [30, 60], "cinematic": [40, 80]},
    "voice_gap_db": 14,              # how far under the narration the music should sit
    "usual_lufs": {"cinematic": -17, "soft": -11, "classic": -12, "other": -9},   # our estimate, for songs without a preview to measure
    "video_volume": 100,
    "search_terms": [],
    "affinity": [],                  # words in a title that suit this channel
    "moods": {},                     # caption word -> search terms for that subject
    "target": {"tempo": [80, 130], "energy": 0.5, "brightness": 0.4},
    "original_sounds": True,
    "artists": {},                   # additions to ARTISTS, by kind
    "likes": {},                     # how well each kind of artist suits the channel, 0 to 1
    "trend_pages": 2,                # Meta gives 25 tracks a page
    "min_score": 45,                 # a trending track under this waits behind the licensed music that does fit
    "favourites": [],                # songs the owner asked for: {"title", "artist" (optional), "search" (optional)}
    "favourites_hours": 72,          # how often Instagram's licensed library is searched for them
    "blocked_words": [],
    "promo_words": [],               # a caption with one of these sells something: no song Meta marks "not ads eligible"
    "blocked_artists": [],
    "blocked_ids": [],
    "repeat_days": 7,
    "cache_hours": 6,
    "searches_per_run": 2,
    "listen_to": 8,
    "candidates": 4,
    "log": "music-log.json",
    "cache": "music-cache.json",
}

# Category presets: a new channel can start from one of these with {"category": "..."} and override any line.
PRESETS = {
    "finance": {
        "likes": dict(dark=.95, hiphop=.85, cinematic=.9, electronic=.8, classic=.6, rnb=.6, pop=.5, soft=.25, italian=.3),
        "search_terms": ["luxury", "money", "cinematic tension", "power", "dark piano"],
        "affinity": "money cash rich gold paid million billion bank boss power win winner success king queen empire work hustle "
                    "dream wall street business diamond luxury suit wolf crown price".split(),
        "target": {"tempo": [85, 130], "energy": 0.55, "brightness": 0.4}},
    "ai_technology": {
        "likes": dict(electronic=1., dark=.8, cinematic=.8, hiphop=.6, pop=.5, rnb=.4, classic=.4, soft=.2, italian=.2),
        "search_terms": ["futuristic", "electronic", "synthwave", "cinematic technology"],
        "affinity": "future robot machine digital cyber neon electric system code android computer technologic synth space".split(),
        "target": {"tempo": [100, 140], "energy": 0.65, "brightness": 0.55}},
    "psychology": {
        "likes": dict(dark=1., cinematic=.95, soft=.55, electronic=.6, hiphop=.55, rnb=.5, classic=.5, pop=.35, italian=.2),
        "search_terms": ["dark cinematic", "mysterious", "suspense", "dark ambient", "revenge"],
        "affinity": "mind control secret lies liar power dark shadow game games mirror mask villain revenge silence truth "
                    "obsession sweater dangerous head thoughts".split(),
        "target": {"tempo": [70, 115], "energy": 0.45, "brightness": 0.3}},
    "self_improvement": {
        "likes": dict(cinematic=1., dark=.7, hiphop=.8, electronic=.7, classic=.7, soft=.5, pop=.5, rnb=.4, italian=.2),
        "search_terms": ["motivational", "cinematic build", "inspirational instrumental", "epic"],
        "affinity": "rise strong stronger fight freedom free warrior believe unstoppable champion change alive hero power "
                    "discipline mountain survivor".split(),
        "target": {"tempo": [80, 130], "energy": 0.6, "brightness": 0.4}},
    "cybersecurity": {
        "likes": dict(dark=1., cinematic=.9, electronic=.85, hiphop=.5, classic=.3, pop=.3, rnb=.3, soft=.2, italian=.1),
        "search_terms": ["suspense", "documentary tension", "dark electronic", "investigation"],
        "affinity": "danger hacker watching trap alert stranger shadow secret dark code system lies alarm".split(),
        "target": {"tempo": [80, 125], "energy": 0.5, "brightness": 0.35}},
    "making_money_ai": {
        "likes": dict(hiphop=.95, electronic=.95, pop=.7, dark=.6, cinematic=.6, classic=.6, rnb=.5, soft=.2, italian=.2),
        "search_terms": ["upbeat electronic", "entrepreneur", "motivational beat", "energetic"],
        "affinity": "money cash rich paid boss hustle win million success work future grind".split(),
        "target": {"tempo": [105, 145], "energy": 0.7, "brightness": 0.5}},
    "dating": {
        "likes": dict(rnb=1., soft=.85, dark=.7, classic=.7, pop=.65, electronic=.5, cinematic=.5, hiphop=.4, italian=.5),
        "search_terms": ["romantic", "golden hour", "slow r&b", "late night"],
        "affinity": "love lover heart kiss girl boy her you eyes night sunset golden dance crush date baby feelings honey "
                    "tonight close beautiful".split(),
        "target": {"tempo": [70, 115], "energy": 0.4, "brightness": 0.35}},
    "italian": {
        "likes": dict(italian=1., classic=.75, pop=.7, soft=.6, electronic=.5, rnb=.5, cinematic=.5, hiphop=.3, dark=.25),
        "languages": ["en", "it"],
        "search_terms": ["italian", "dolce vita", "italia", "mandolin"],
        "affinity": "italia italian italiano amore roma napoli vita dolce bella ciao sole mare estate volare notte cuore "
                    "caffe gelato vespa sunday sun summer".split(),
        "target": {"tempo": [90, 130], "energy": 0.5, "brightness": 0.5}},
    "general": {"search_terms": ["trending instrumental", "cinematic"], "affinity": []},
}

# Chart songs come without a preview link, so nobody can measure them. For those, this hand-written guide says what kind of
# music an artist is known for. It is an editorial judgement, used for mood and to recognise a famous name; it says
# nothing about how popular a song is, and an artist who is not in it is simply unknown (no bonus, no penalty).
# Add to it per channel in music.json: "artists": {"dark": ["name"]}.
ARTISTS = {
    "cinematic": "hans zimmer|alan silvestri|ludwig goransson|ludwig göransson|john williams|ennio morricone|howard shore|max richter|"
                 "ramin djawadi|junkie xl|two steps from hell|audiomachine|trent reznor|atticus ross|michael giacchino|nicholas britell|"
                 "lorne balfe|kara talve|thomas bergersen|cliff martinez|johann johannsson|hildur guðnadóttir|daniel pemberton",
    "dark": "the weeknd|billie eilish|lorde|massive attack|portishead|depeche mode|banks|the neighbourhood|chase atlantic|bring me the horizon|"
            "artemas|mareux|isabel larosa|travis scott|don toliver|metro boomin|kordhell|playboi carti|ghostemane|nine inch nails|"
            "radiohead|fka twigs|tame impala|deftones|woodkid|hidden citizens|the xx|moby|kavinsky|justice",
    "hiphop": "drake|kendrick lamar|jay-z|kanye west|ye|eminem|50 cent|dr. dre|snoop dogg|j. cole|future|21 savage|lil baby|gunna|cardi b|"
              "nicki minaj|megan thee stallion|doja cat|latto|asap rocky|a$ap rocky|tyler, the creator|central cee|dave|pop smoke|"
              "lil wayne|rick ross|nas|the notorious b.i.g.|2pac|mobb deep|post malone|jack harlow|big sean|migos|offset|quavo|glorilla|yfn lucci",
    "electronic": "daft punk|fred again..|calvin harris|deadmau5|avicii|swedish house mafia|kygo|odesza|disclosure|the chemical brothers|"
                  "m83|empire of the sun|porter robinson|skrillex|martin garrix|david guetta|tiësto|tiesto|peggy gou|john summit|fisher|"
                  "kaytranada|flume|rüfüs du sol|rufus du sol|gesaffelstein|anyma|artbat|bicep|jamie xx|eric prydz|boards of canada",
    "rnb": "sza|frank ocean|blond|blonded|brent faiyaz|summer walker|usher|giveon|daniel caesar|h.e.r.|kehlani|partynextdoor|bryson tiller|"
           "leon thomas|jhené aiko|jhene aiko|steve lacy|miguel|alicia keys|beyoncé|beyonce|rihanna|olivia dean|raye|sade|marvin gaye|al green",
    "pop": "taylor swift|harry styles|dua lipa|sabrina carpenter|olivia rodrigo|ariana grande|justin bieber|justin timberlake|bruno mars|"
           "lady gaga|katy perry|miley cyrus|charli xcx|chappell roan|tate mcrae|ed sheeran|p!nk|gwen stefani|britney spears|madonna|"
           "michael jackson|abba|maroon 5|onerepublic|imagine dragons|benson boone|alex warren|teddy swims|gracie abrams|shakira|rosé|troye sivan",
    "soft": "lana del rey|adele|cigarettes after sex|mazzy star|phoebe bridgers|bon iver|hozier|novo amor|james arthur|lewis capaldi|"
            "birdy|sam smith|coldplay|keane|the fray|djo|men i trust|laufey|norah jones|jeff buckley|radical face|zac brown band",
    "classic": "queen|fleetwood mac|the rolling stones|the beatles|pink floyd|led zeppelin|david bowie|eagles|earth, wind & fire|bee gees|"
               "tears for fears|the police|eurythmics|frank sinatra|dean martin|elvis presley|stevie wonder|nina simone|etta james|"
               "the 5th dimension|a-ha|toto|journey|ac/dc|nirvana|u2|simple minds|phil collins",
    "italian": "laura pausini|eros ramazzotti|andrea bocelli|måneskin|maneskin|domenico modugno|lucio dalla|lucio battisti|mina|"
               "adriano celentano|renato carosone|jovanotti|mahmood|annalisa|elodie|marco mengoni|paolo conte|pino daniele|ricchi e poveri|"
               "toto cutugno|umberto tozzi|raffaella carrà|achille lauro|tiziano ferro|zucchero|olly|lucio corsi|geolier|blanco|gigi d'agostino",
}

EXPLICIT = ("shit", "fuck", "bitch", "nigg", "pussy", "dick", "sex", "cocaine", "drug", "kill", "suicide", "whore", "slut",
            "murder", "porn", "hoe", "hoes", "gun", "guns", "rape", "nazi")
UNSUITABLE = ("vocals only", "acapella", "a cappella", "acappella", "karaoke", "nursery", "lullaby", "prayer", "worship",
              "national anthem", "patria", "asmr", "white noise", "sound effect", "skit", "interlude")
SEASONS = {  # word in a title -> the (month, day) window in which it makes sense
    ("christmas", "xmas", "santa", "jingle", "navidad", "natale", "gingerbread", "mistletoe", "reindeer", "sleigh", "noel"):
        ((12, 1), (12, 25)),
    ("new year", "new years", "auld lang", "capodanno", "año nuevo", "ready for 20"): ((12, 28), (1, 2)),
    ("halloween",): ((10, 15), (10, 31)),
    ("valentine",): ((2, 5), (2, 14)),
}
FOREIGN = {"es", "de", "la", "el", "los", "las", "que", "mi", "por", "con", "una", "un", "te", "en", "se", "meu", "eu", "voce",
           "não", "je", "le", "les", "ka", "ke", "ki", "hai", "dil", "ye", "tera", "mera", "yo", "tu", "del", "ya", "viene", "di",
           "il", "che", "non", "sei"}
ITALIAN = {"il", "la", "che", "di", "non", "un", "una", "mi", "ti", "amore", "sei", "del", "della", "con", "per", "e", "vita",
           "sole", "mare", "notte", "cuore", "italia", "ciao", "le", "se", "lo"}
MUSICAL = ("instrumental", "beat", "remix", "piano", "phonk", "slowed", "guitar", "orchestra", "synth", "violin", "lofi", "theme")


def now_utc():
    return datetime.now(timezone.utc)


def words(text):
    return re.findall(r"[^\W\d_]+", (text or "").lower())


def has_word(text, term):
    """A whole-word match for short words, a prefix match for the longer ones ('nigg' has to catch its forms)."""
    if " " in term:
        return term in text
    return any(w == term or (len(term) >= 4 and w.startswith(term)) for w in words(text))


def load_config(path=None):
    """DEFAULTS, then the category preset, then the channel's own music.json."""
    path = path or os.path.join(HERE, "music.json")
    own = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            own = json.load(handle)
    cfg = json.loads(json.dumps(DEFAULTS))
    for layer in (PRESETS.get(own.get("category", "general"), {}), own):
        for key, value in layer.items():
            if isinstance(value, dict) and isinstance(cfg.get(key), dict):
                cfg[key] = {**cfg[key], **value}
            else:
                cfg[key] = value
    return cfg


def switched_on(cfg):
    """MUSIC_ENABLED (a repository variable, true/false) wins over "enabled" in music.json."""
    env = os.environ.get("MUSIC_ENABLED", "").strip().lower()
    return env == "true" if env in ("true", "false") else cfg.get("enabled") is True


def read_json(path, empty):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return empty


def write_json(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=1, ensure_ascii=False)
        handle.write("\n")
    os.replace(path + ".tmp", path)


# ---------------------------------------------------------------- listening
def ensure_tools():
    """ffmpeg and numpy, installed once in a CI run that is really about to publish. Free, and never fatal."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        try:
            import numpy  # noqa: F401
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "numpy"], capture_output=True, timeout=120)
        if not shutil.which("ffmpeg"):
            subprocess.run("sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg", shell=True, capture_output=True,
                           timeout=240)
    try:
        import importlib
        importlib.invalidate_caches()
        import numpy  # noqa: F401
        return bool(shutil.which("ffmpeg"))
    except ImportError:
        return False


def listen(source, seconds=60):
    """Measured features of the first `seconds` of a sound (a link or a file), streamed, nothing kept: integrated loudness,
    tempo, energy, brightness (0 to 1), and how much it grows from its first to its last third (dB)."""
    import numpy as np
    sr = 22050
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-t", str(seconds), "-i", source, "-map", "0:a:0",
                        "-af", "ebur128", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, timeout=90)
    err = r.stderr.decode(errors="replace")
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
    if r.returncode or len(x) < 3 * sr or "Integrated loudness" not in err:
        raise RuntimeError("could not be measured")
    lufs = float(re.search(r"I:\s*(-?[\d.]+|-inf)", err[err.rindex("Integrated loudness"):]).group(1).replace("-inf", "-70"))
    n, hop = 1024, 512
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    spec = np.abs(np.fft.rfft(frames, axis=1))
    freq = np.fft.rfftfreq(n, 1 / sr)
    power = spec.sum(1) + 1e-9
    centroid = float(np.median((spec * freq).sum(1) / power))
    flux = np.maximum(0, np.diff(np.log1p(20 * spec), axis=0)).sum(1)
    flux = flux - np.convolve(flux, np.ones(43) / 43, mode="same")
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    rate = sr / hop
    lags = np.arange(int(rate * 60 / 180), min(int(rate * 60 / 60), len(ac) - 1))
    prior = np.exp(-0.5 * (np.log2(60 * rate / lags / 110) / 0.9) ** 2)
    tempo = float(60 * rate / lags[int(np.argmax(ac[lags] * prior))])
    pulse = float(np.clip(ac[lags].max() / (ac[0] + 1e-9), 0, 1))
    rms = np.sqrt((frames ** 2).mean(1)) + 1e-6
    third = max(1, len(rms) // 3)
    grow = float(20 * np.log10(np.mean(rms[-third:]) / np.mean(rms[:third])))
    energy = float(np.clip((lufs + 26) / 18, 0, 1) * .6 + pulse * .4)
    return dict(lufs=round(lufs, 1), tempo=round(tempo), energy=round(energy, 2),
                brightness=round(float(np.clip(centroid / 5000, 0, 1)), 2), grow_db=round(grow, 1), seconds=round(len(x) / sr))


# ---------------------------------------------------------------- the engine
class Engine:
    def __init__(self, call, ig_user_id, cfg=None, fatal=lambda error: False, log=print, listener=None, root=HERE, now=None):
        """call(path, params) is the channel's own Graph API GET. fatal(error) says which errors must stop the run."""
        self.call, self.user, self.fatal, self.say = call, ig_user_id, fatal, log
        self.cfg = cfg or load_config()
        self.listener = listener
        self.now = now or now_utc()
        self.cache_path = os.path.join(root, self.cfg["cache"])
        self.log_path = os.path.join(root, self.cfg["log"])
        self.cache = read_json(self.cache_path, {})
        for key in ("lists", "trend_days", "features"):
            self.cache.setdefault(key, {})
        self.log = read_json(self.log_path, {"reels": []})
        self.links = {}

    # -------------------------------------------------------- retrieval
    def fetch(self, audio_type, query=None):
        """One list from Meta, reused for cache_hours. A cached list has no preview links (they are signed and expire)."""
        key = f"{audio_type}|{query or ''}"
        hit = self.cache["lists"].get(key)
        if hit and self.now - datetime.fromisoformat(hit["at"]) < timedelta(hours=self.cfg["cache_hours"]):
            return hit["tracks"]
        params = {"audio_type": audio_type, "user_id": self.user}
        if query:
            params["search_query"] = query
        res = self.call("ig_audio", params)
        items = list(res.get("data") or res.get("audio") or [])
        for _ in range(self.cfg["trend_pages"] - 1 if audio_type == "music" and not query else 0):
            after = ((res.get("paging") or {}).get("cursors") or {}).get("after")
            if not after:
                break
            try:
                res = self.call("ig_audio", dict(params, after=after))
            except Exception as error:           # the first page is enough
                if self.fatal(error):
                    raise
                break
            seen = {str(x.get("audio_id") or x.get("id")) for x in items}
            more = [x for x in res.get("data") or res.get("audio") or [] if str(x.get("audio_id") or x.get("id")) not in seen]
            items += more
            if not more:
                break
        tracks = []
        for pos, x in enumerate(items):
            tid = str(x.get("audio_id") or x.get("id") or "")
            if not tid:
                continue
            if x.get("download_url"):
                self.links[tid] = x["download_url"]
            tracks.append(dict(audio_id=tid, title=x.get("title") or "", artist=x.get("display_artist") or x.get("ig_username") or "",
                               type=audio_type, duration_ms=x.get("duration_in_ms") or 0, ads=x.get("is_ads_eligible"),
                               rank=pos + 1, of=len(items)))
        self.cache["lists"][key] = dict(at=self.now.isoformat(timespec="seconds"), tracks=tracks)
        if audio_type == "music" and not query:
            self.cache["trend_days"][self.now.date().isoformat()] = [t["audio_id"] for t in tracks]
        return tracks

    def search_terms(self, text):
        """The subject's own terms first, then the channel's, turning with the day so the choice stays fresh."""
        mine = [q for word, qs in self.cfg["moods"].items() if has_word(text, word) for q in qs]
        base = self.cfg["search_terms"]
        if base:
            k = self.now.timetuple().tm_yday * 2 + self.now.hour // 12
            base = base[k % len(base):] + base[:k % len(base)]
        return list(dict.fromkeys(mine + base))[:self.cfg["searches_per_run"]]

    def gather(self, text, profile):
        """Trending music, then searches, then original sounds. One failed list never loses the others."""
        jobs = [("music", None)] + [("music", q) for q in self.search_terms(text)]
        if self.cfg["original_sounds"]:
            jobs.append(("original_sound", None))
        pool, errors = {}, []
        for audio_type, query in jobs:
            try:
                for t in self.fetch(audio_type, query):
                    old = pool.setdefault(t["audio_id"], dict(t, trending=False, query=None))
                    if query is None and audio_type == "music":
                        old.update(trending=True, trend_rank=t["rank"], trend_of=t["of"])
                    elif query:
                        old.update(query=query)
            except Exception as error:
                if self.fatal(error):
                    raise
                errors.append(f"{audio_type} {query or 'trending'}: {str(error)[:160]}")
        for e in errors:
            self.say(f"  music: list not available ({e})")
        return list(pool.values())

    def favourites(self):
        """The owner's own songs, where Instagram's licensed music has them. Copies uploaded by other users as "original
        sounds" are never used: whoever uploaded them does not own the song, and Instagram can mute the Reel. The one
        exception is an entry with "account": the artist's own Instagram account, which the owner has approved."""
        wanted = self.cfg["favourites"]
        if not wanted:
            return []
        plain = lambda x: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()).strip()
        key = json.dumps(wanted, sort_keys=True)
        hit = self.cache.get("favourites") or {}
        if hit.get("for") == key and self.now - datetime.fromisoformat(hit["at"]) < timedelta(hours=self.cfg["favourites_hours"]):
            return [dict(t) for t in hit["tracks"]]
        found, complete = [], True
        for w in wanted:
            try:
                items = self.fetch("original_sound" if w.get("account") else "music", w.get("search") or f"{w['title']} {w.get('artist', '')}".strip())
            except Exception as error:
                if self.fatal(error):
                    raise
                complete = False
                continue
            title, artist = plain(w["title"]), plain(w.get("artist", ""))
            if w.get("account"):                 # the longest cut of it, and only from exactly that account
                own = [t for t in items if t["artist"].lower() == w["account"].lower() and (plain(t["title"]) + " ").startswith(title + " ")]
                found += [dict(t, approved=True) for t in sorted(own, key=lambda t: -t["duration_ms"])[:1]]
                continue
            found += [t for t in items if (plain(t["title"]) + " ").startswith(title + " ") and artist in plain(t["artist"])
                      and t["audio_id"] not in [f["audio_id"] for f in found]]
        self.say(f"  music: {len(found)} of the owner's {len(wanted)} songs available from Instagram")
        if complete:
            self.cache["favourites"] = {"for": key, "at": self.now.isoformat(timespec="seconds"), "tracks": found}
        return [dict(t) for t in found]

    # -------------------------------------------------------- eligibility
    def refusal(self, t, post, profile, seconds):
        """Why a track may not be used, or None."""
        name = f"{t['title']} {t['artist']}".lower()
        cfg = self.cfg
        if t["audio_id"] in map(str, cfg["blocked_ids"]):
            return "blocked id"
        if any(has_word(name, w) for w in EXPLICIT + tuple(cfg["blocked_words"])):
            return "explicit or blocked word"
        if any(a.lower() in t["artist"].lower() for a in cfg["blocked_artists"]):
            return "blocked artist"
        if any(w in name for w in UNSUITABLE):
            return "not background music"
        for terms, (start, end) in SEASONS.items():
            if any(w in name for w in terms):
                d = (self.now.month, self.now.day)
                if not (start <= d <= end if start <= end else d >= start or d <= end):
                    return "out of season"
        if post.get("commercial") and t.get("ads") is not True:
            return "not cleared for commercial content"
        if t.get("ads") is False and any(w.lower() in (post.get("text") or "").lower() for w in cfg["promo_words"]):
            return "not cleared for a promotional caption"
        if seconds and t["duration_ms"] and t["duration_ms"] < seconds * 1000:
            return "shorter than the Reel"
        if t["type"] == "original_sound" and not t.get("approved") and re.match(r"(original|audio|sonido|son|som)\s*(original\w*|audio|sound)\b", t["title"].strip().lower()):
            return "unnamed original sound"
        if t["type"] == "original_sound" and not t.get("approved") and re.search(r"\b(remix|mashup|sped up|speed up|slowed|reverb|bootleg|cover|edit|instrumental of)\b", name):
            return "an edit of someone else's song"
        if t["type"] == "original_sound" and not t.get("approved") and profile in ("voiceover", "dialogue", "tutorial") and not any(w in name for w in MUSICAL):
            return "may contain speech, which would fight the narration"
        used = self.uses(t["audio_id"])
        if used and (self.now - used[-1]).total_seconds() < cfg["repeat_days"] * 86400 and (self.track_ratio(t) or 0) < 1.3:
            return "used recently"
        return None

    # -------------------------------------------------------- history
    def uses(self, audio_id):
        return sorted(datetime.fromisoformat(r["published_utc"]) for r in self.log["reels"]
                      if r.get("audio_id") == audio_id and r.get("published_utc"))

    def matured(self):
        """Reels old enough (72 h) and seen enough for their reach to mean something."""
        return [r for r in self.log["reels"] if (r.get("metrics") or {}).get("reach") and
                (r["metrics"].get("hours_live") or 0) >= 72]

    def track_ratio(self, t):
        """Median reach of this track's Reels (or its artist's) against the channel's median. None without data."""
        done = self.matured()
        if len(done) < 5:
            return None
        median = lambda v: sorted(v)[len(v) // 2]
        base = median([r["metrics"]["reach"] for r in done]) or 1
        same = [r["metrics"]["reach"] for r in done if r.get("audio_id") == t["audio_id"]]
        same = same or [r["metrics"]["reach"] for r in done if r.get("artist") and r.get("artist") == t["artist"]]
        return median(same) / base if len(same) >= 2 else None

    def weights(self):
        """Performance counts for more as evidence grows: 10% up to 20 finished Reels, then up to 25%."""
        w = dict(self.cfg["weights"])
        n = len(self.matured())
        extra = min(15, max(0, n - 20) * .5)
        rest = sum(v for k, v in w.items() if k != "performance") or 1
        return {k: v + extra if k == "performance" else v * (1 - extra / rest) for k, v in w.items()}

    # -------------------------------------------------------- scoring
    def kind(self, artist):
        """What the artist is known for, from the editorial guide, or None. Every credited name is looked up."""
        names = [n.strip() for n in re.split(r",|&| feat\.? | x ", " " + artist.lower() + " ")] + [artist.lower().strip()]
        found = []
        for kind in ARTISTS:
            known = ARTISTS[kind].split("|") + [a.lower() for a in self.cfg["artists"].get(kind, [])]
            if any(n in known for n in names if n):
                found.append(kind)
        return max(found, key=lambda k: self.cfg["likes"].get(k, .5)) if found else None

    def metrics(self, t, text, features=None):
        cfg, m = self.cfg, {}
        # trend: the place in Meta's list (0 when it is not in it), and staying power in our own snapshots
        if t["trending"]:
            place = 1 - .6 * (t["trend_rank"] - 1) / max(1, t["trend_of"] - 1)
            days = [ids for d, ids in self.cache["trend_days"].items() if d != self.now.date().isoformat()][-7:]
            stay = sum(t["audio_id"] in ids for ids in days) / len(days) if len(days) >= 3 else None
            m["trend"] = place if stay is None else .8 * place + .2 * stay
        else:
            m["trend"] = 0.
        # relevance: what the title says, and whether it answered a search for this subject. .3 = no evidence either way
        title = words(t["title"])
        r = .3 + .25 * min(2, sum(w in cfg["affinity"] for w in set(title)))
        r += .1 * min(2, len(set(w for w in title if len(w) > 4) & set(words(text))))
        kind = self.kind(t["artist"])
        if kind:
            r += .15                             # a name people recognise (editorial guide, not a statistic)
        if t.get("query"):
            r += .25 * (1 - .5 * (t["rank"] - 1) / max(1, t["of"]))
        if "instrumental" in t["title"].lower() or "score" in t["title"].lower():
            r += .1
        foreign = set(title) & FOREIGN or re.search(r"[^\x00-\u024f\u2010-\u2027]", t["title"])
        if "it" in cfg["languages"] and set(title) & ITALIAN:
            r += .3
        elif foreign and not (set(cfg["languages"]) - {"en"} and not foreign):
            r -= .25
        m["relevance"] = min(1., max(0., r))
        # emotion: measured sound against the channel's target; for a song nobody can listen to, what its artist is known
        # for; None when neither is known
        f = features or self.cache["features"].get(t["audio_id"])
        if f:
            lo, hi = cfg["target"]["tempo"]
            near = lambda x: 0 if lo <= x <= hi else min(abs(x - lo), abs(x - hi))
            off = min(near(f["tempo"]), near(f["tempo"] * 2), near(f["tempo"] / 2))      # half or double time feels the same
            m["emotion"] = (max(0, 1 - off / 40) + max(0, 1 - abs(f["energy"] - cfg["target"]["energy"]) / .5)
                            + max(0, 1 - abs(f["brightness"] - cfg["target"]["brightness"]) / .5)) / 3
        elif kind:
            m["emotion"] = cfg["likes"].get(kind, .5)
        else:
            m["emotion"] = None
        ratio = self.track_ratio(t)
        m["performance"] = None if ratio is None else min(1., max(0., .5 + .5 * math.log2(max(ratio, .01))))
        recent = [r_ for r_ in self.log["reels"][-10:] if r_.get("artist")]
        last = self.uses(t["audio_id"])
        m["variety"] = (0. if last and (self.now - last[-1]).days < 30 else
                        .4 if any(r_["artist"] == t["artist"] for r_ in recent) else 1.)
        return m

    def score(self, m):
        w = self.weights()
        have = {k: w[k] for k, v in m.items() if v is not None}
        return round(100 * sum(m[k] * w[k] for k in have) / (sum(have.values()) or 1), 1)

    def measure(self, t):
        """Listen to one candidate through Meta's preview link, once; the numbers are kept, never the sound."""
        if t["audio_id"] in self.cache["features"]:
            return self.cache["features"][t["audio_id"]]
        link = self.links.get(t["audio_id"])
        if not link:
            link = self.call(t["audio_id"], {"user_id": self.user}).get("download_url")
        if not link:
            return None
        f = (self.listener or listen)(link)
        self.cache["features"][t["audio_id"]] = f
        return f

    def volume(self, profile, features, voice_lufs, kind=None, louder=0):
        """Inside the profile's range: loud masters get less, quiet ones more. Meta documents a 1 to 100 scale and not its
        curve; it is read as linear amplitude here. A song nobody can measure is taken at the usual loudness of its kind: a film
        score is mastered far quieter than a pop song, so the same figure would leave it unheard (owner, 30 Dec 2026)."""
        lo, hi = self.cfg["volumes"].get(profile) or self.cfg["volumes"]["voiceover"]
        if not features and profile not in ("voiceover", "dialogue", "tutorial"):
            return round((lo + hi) / 2)
        loud = features["lufs"] if features else self.cfg["usual_lufs"].get(kind, self.cfg["usual_lufs"]["other"])
        gap = (self.cfg["voice_gap_db"] if profile in ("voiceover", "dialogue", "tutorial") else 4) - louder
        want = 100 * 10 ** (((voice_lufs if voice_lufs is not None else -14) - gap - loud) / 20)
        return int(min(hi, max(lo, round(want))))

    def choose(self, post):
        """Up to `candidates` tracks, best first, in the owner's fallback order: the best trending tracks, an original
        sound, then other licensed music from the searches. post: id, text, profile, seconds, voice_lufs, commercial."""
        if not switched_on(self.cfg):
            self.say("  music: switched off (music.json or MUSIC_ENABLED)")
            return []
        try:
            return self._choose(post)
        except Exception as error:
            if self.fatal(error):
                raise
            self.say(f"  music: engine stopped ({type(error).__name__}: {str(error)[:200]}); publishing without it")
            return []

    def _choose(self, post):
        cfg, text = self.cfg, post.get("text") or ""
        profile = post.get("profile") or cfg["default_profile"]
        pool, dropped = [], {}
        for t in self.gather(text, profile):
            why = self.refusal(t, post, profile, post.get("seconds"))
            if why:
                dropped[why] = dropped.get(why, 0) + 1
            else:
                pool.append(t)
        chosen = []                              # the owner's songs take every other Reel, trending songs the rest
        for t in self.favourites():
            if not self.refusal(t, post, profile, post.get("seconds")):
                known = next((p for p in pool if p["audio_id"] == t["audio_id"]), None)
                if not known:
                    pool.append(dict(t, trending=False, query=None))
                    known = pool[-1]
                known["favourite"] = True
                chosen.append(known)
        self.say(f"  music: {len(pool)} eligible tracks; left out: {dropped or 'none'}")
        for t in pool:
            t["metrics"] = self.metrics(t, text)
            t["score"] = self.score(t["metrics"])
        pool.sort(key=lambda t: -t["score"])
        can_listen = self.listener is not None or ensure_tools()
        groups = [[t for t in pool if t["trending"]][:cfg["listen_to"]],
                  [t for t in pool if t["type"] == "original_sound"][:2],
                  [t for t in pool if not t["trending"] and t["type"] == "music"][:3]]
        for t in sum(groups, []) + [t for t in chosen if not any(t is x for g in groups for x in g)]:
            f = None
            if can_listen:
                try:
                    f = self.measure(t)
                except Exception as error:
                    if self.fatal(error):
                        raise
                    self.say(f"  music: could not listen to {t['title'][:40]} ({str(error)[:80]})")
            t["features"] = f
            t["metrics"] = self.metrics(t, text, f)
            t["score"] = self.score(t["metrics"])
            t["volume"] = self.volume(profile, f, post.get("voice_lufs"), self.kind(t["artist"]), post.get("louder_db") or 0)
            t["profile"] = profile
        for g in groups:
            g.sort(key=lambda t: -t["score"])
        trending, sounds, licensed = groups
        fits = [t for t in trending if t["score"] >= cfg["min_score"]]
        trending = fits if fits or not (sounds or licensed) else []
        order = trending[:2] + sounds[:1] + licensed[:1]
        order += [t for t in trending[2:] + licensed[1:] if t not in order]
        last = [r for r in self.log["reels"] if r.get("music")][-1:]
        if chosen and not (last and last[0].get("favourite")):
            turn = sorted(chosen, key=lambda t: -t["score"])[:2]
            order = turn + [t for t in order if not any(t is x for x in turn)]
        order = order[:cfg["candidates"]]
        for t in order:
            shown = {k: (None if v is None else round(v, 2)) for k, v in t["metrics"].items()}
            self.say(f"  music: {t['score']:5.1f}  {t['title'][:48]} - {t['artist'][:32]}  volume {t['volume']}  {shown}")
        self.save_cache()
        return order

    def still_available(self, t):
        """Meta's own answer for this track and account, just before use."""
        res = self.call(t["audio_id"], {"user_id": self.user})
        return str(res.get("audio_id") or res.get("id") or "") == t["audio_id"]

    # -------------------------------------------------------- records
    def save_cache(self):
        keep = (self.now - timedelta(days=14)).date().isoformat()
        self.cache["trend_days"] = {d: v for d, v in sorted(self.cache["trend_days"].items()) if d >= keep}
        old = self.now - timedelta(days=2)
        self.cache["lists"] = {k: v for k, v in self.cache["lists"].items() if datetime.fromisoformat(v["at"]) > old}
        self.cache["features"] = dict(list(self.cache["features"].items())[-400:])
        write_json(self.cache_path, self.cache)

    def record(self, post_id, media_id, account, track=None, reason=None, copyright_check=None, extra=None):
        """One line per published Reel, with or without music, so the two can be compared later."""
        if any(r.get("media_id") == media_id for r in self.log["reels"]):
            return
        row = dict(account=account, post_id=post_id, media_id=media_id, category=self.cfg["category"],
                   published_utc=now_utc().isoformat(timespec="seconds"), music=bool(track))
        if track:
            row.update(title=track["title"], artist=track["artist"], audio_id=track["audio_id"], audio_type=track["type"],
                       trend_rank=track.get("trend_rank"), trend_of=track.get("trend_of"), search=track.get("query"),
                       favourite=bool(track.get("favourite")), volume=track["volume"], profile=track.get("profile"), score=track["score"],
                       score_parts={k: (None if v is None else round(v, 2)) for k, v in track["metrics"].items()},
                       sound=track.get("features"))
        if reason:
            row["reason"] = reason
        if copyright_check is not None:
            row["copyright_check"] = copyright_check
        row.update(extra or {})
        self.log["reels"].append(row)
        write_json(self.log_path, self.log)

    def update_metrics(self, rows):
        """rows: dicts with id plus whatever the channel's insights gave. Only real figures; a missing one stays missing."""
        names = {"views": "views", "reach": "reach", "likes": "likes", "comments": "comments", "shares": "shares",
                 "saved": "saves", "saves": "saves", "ig_reels_avg_watch_time": "avg_watch_ms",
                 "ig_reels_video_view_total_time": "total_watch_ms", "hours_live": "hours_live"}
        by_id = {str(r.get("id")): r for r in rows}
        n = 0
        for r in self.log["reels"]:
            got = by_id.get(str(r.get("media_id")))
            if got:
                fresh = {names[k]: v for k, v in got.items() if k in names and v is not None}
                if "hours_live" not in fresh:
                    fresh["hours_live"] = round((now_utc() - datetime.fromisoformat(r["published_utc"])).total_seconds() / 3600, 1)
                r["metrics"] = {**(r.get("metrics") or {}), **fresh, "read_utc": now_utc().isoformat(timespec="seconds")}
                n += 1
        if n:
            write_json(self.log_path, self.log)
        return n


def audio_configuration(track, cfg):
    return json.dumps({"audio_id": track["audio_id"], "audio_volume": int(track["volume"]), "video_volume": int(cfg["video_volume"])})


def copyright_result(call, container_id, tries=6, pause=10, sleep=time.sleep):
    """Meta's copyright check on an unpublished container: {'status','matches_found'} or None when it gives none."""
    res = None
    for i in range(tries):
        try:
            res = call(container_id, {"fields": "copyright_check_status"}).get("copyright_check_status")
        except Exception:
            return None
        if not res or res.get("status") not in ("in_progress", "not_started"):
            return res
        sleep(pause)
    return res


def attach(engine, post, create, ready, max_uploads=2):
    """Generic hook for a publisher: offers the chosen tracks one by one until a container is ready.

    create(audio_configuration) makes an unpublished container of the music-free copy and returns its id; ready(id)
    waits for it and raises on failure. Returns ({container_id, track, copyright_check}, None) or (None, reason).
    Never raises: on any trouble the caller publishes its usual file, and a real account problem shows up there."""
    reason, made = "no suitable track", 0
    try:
        for t in engine.choose(post):
            name = f"{t['title']} - {t['artist']}"
            try:
                if not engine.still_available(t):
                    reason = f"{name}: no longer available"
                    continue
                cid = create(audio_configuration(t, engine.cfg))
                made += 1
                ready(cid)
                check = copyright_result(engine.call, cid)
                if check and check.get("matches_found"):
                    reason = f"{name}: copyright match"
                    engine.say(f"  music: {reason}")
                else:
                    engine.say(f"  music: attached {name} at volume {t['volume']}; copyright check: {check}")
                    return dict(container_id=cid, track=t, copyright_check=check), None
            except Exception as error:
                reason = f"{name}: {str(error)[:200]}"
                engine.say(f"  music: {reason}")
                if engine.fatal(error):
                    break
            if made >= max_uploads:
                break
    except Exception as error:
        reason = f"{type(error).__name__}: {str(error)[:200]}"
    engine.say(f"  music: none attached ({reason})")
    return None, reason


def without_credit(caption):
    """The caption without the credit line of the track inside our own file, which this version does not carry."""
    return re.sub(r"(?m)^Music: .*\n?", "", caption)


if __name__ == "__main__":
    text_ = sys.argv[sys.argv.index("--explain") + 1] if "--explain" in sys.argv else ""

    def offline(path, params):
        raise RuntimeError("offline")
    e = Engine(offline, "0", listener=lambda link: None)
    e.cfg["cache_hours"] = 1e6
    e._choose({"text": text_})
