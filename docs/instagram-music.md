# Instagram music (owner, 30 Dec 2026)

**SWITCHED OFF, owner, 31 Dec 2026** ("ours"): every Reel is published with its own original score (`build/story/band.py`). `"enabled": false` in
`music.json`; turn it on again only if the owner asks. The rest of this page describes how it works when it is on.

Every automatic Reel carries a relevant, trending track from Instagram's own library, at no cost and with no daily work.

1. The build makes two files: the finished Reel with its own music (`media/`, as before) and `<reel>-clean.mp4` with voice and
   effects only (`encode()` in `build/studio/ibi_studio.py`). `build/schedule.py --clean FILE` puts the second one on the branch
   `music-free`, which holds only waiting Reels, and records its hash.
2. At the slot `publish.py` asks `trending_audio.py` for up to 4 tracks: Meta's trending list, two searches from the channel's taste,
   original sounds; scored on trend 35, relevance 30, emotion 20, performance 10, variety 5.
3. The track is attached by id to the clean copy, at volume 13 to 40 of 100, higher for quieter recordings (owner, 30 Dec: a little louder) so the Italian stays clear. Instagram plays its own
   licensed song; no song is ever saved here. Meta's copyright check is read before publishing.
4. Any trouble, and the finished Reel is published as before. Two tracks never play together. Music never stops a Reel.
5. `analytics/music-log.json` keeps one line per Reel (song, artist, volume, score); insights.yml adds the figures.

**Promotional captions:** a caption that sells something ("Book an intro session", "link in bio"; `promo_words` in `music.json`) never
gets a song Meta marks as not cleared for ads, which means most chart hits. Those Reels use Instagram's other library music.
**Off switch:** `"enabled": false` in `music.json`, or the repository variable `MUSIC_ENABLED` = `false`.
**Checks:** `python -m unittest discover -s tests` offline; publish.yml mode `music-selftest` live, publishing nothing.
**Limits:** the start point of a song cannot be chosen; Facebook and YouTube copies always keep the Reel's own music.
