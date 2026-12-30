# Italian Before Italy: autonomous operating configuration (V1.0, owner constitution 23 Dec 2026)

This file is the durable copy of the owner's operating constitution in the public repo. Nothing secret is here.
The detailed build runbook (clips, calendar, specs) lives in the private repo `Italianbeforeitaly/italian-before-italy-private`.
Where the runbook and this file disagree on schedule or formats, this file wins.

## Output, every day, seven days a week
- Exactly **2 Reels** (12:35 and 19:05 America/New_York) and **1 Story** (07:30). Nothing else: no carousels,
  no slide Reels, no trial Reels, no booking Stories. Enforced by `publish.py` through the `caps` block in
  `posts.json` (2 Reels, 1 Story, 0 carousels, 3 a day, 21 a week, no exemptions).
- Every Reel has its own designed cover (`cover_url` in the Graph API call), master 1080x1920, essential text and
  artwork inside the centred 1080x1440 (3:4 grid) and 1080x1080 (square) regions. Check both crops before queueing.
- The daily Story is self-contained (`"self_contained": true` in the Story spec: question, options and the answer
  with a one-line why on the same card). API Stories cannot carry polls or quiz stickers; none are simulated.
- If nothing qualifies, publish nothing for that slot. Never catch up a missed slot with extra posts.

## Instagram music (owner, 30 Dec 2026)
Build every Reel with its own music, exactly as before. `encode()` in `build/studio/ibi_studio.py` also writes `<reel>-clean.mp4` (voice
and effects only). Queue with `python3 build/schedule.py ... --clean OUT_DIR/<reel>-clean.mp4`: it pushes that copy to the branch
`music-free`, and at publishing Instagram's own trending track goes on it. Do not put the clean copy in `media/`. If the finished
Reel's sound was changed after `encode()` (e.g. `fix_loud.py`), run the same step on the clean copy. If anything about the music
fails, the finished Reel posts with its own music. Facebook and YouTube always get the finished Reel. Guide and off switch:
`docs/instagram-music.md`.

## Quality
- OWNER RULE 24 Dec 2026: two Reels EVERY day, each 80/100 or more, on a scale where the reference
  `reference/IBI-peperoni-v16.mp4` = 98. There is no Story-only day and no Reel below 80. The plain motion-engine look
  (cream background, small answer cards, empty lower half) scores about 65 and is never published.
  Every Reel is hand-built with the studio kit in `build/studio/` (worked examples: `peperoni_v16.py` with
  `peperoni_art.py`; `natale_v3.py` with `xmas_art.py`, about 86; `negozio_v1.py` with `shop_art.py`, about 83):
  one illustrated hero object and one transformation, action in the first half second, Pietro's clips for the
  Italian, big readable type, pronunciation, meaning, the travel-buddy ending, a seamless loop.
- Reels interface (safe zones, 1080x1920): keep all text between y 270 and y 1250 and 65 px from each side; art may
  reach y 1500; nothing important right of x 950 between y 1000 and 1500 (like/comment/share rail). Check every key
  frame with `build/studio/safe_zone.py`. Do not shrink the hero to fit: re-lay the frame so it stays large.
- Cover: its own designed image (a question headline plus the hero), everything essential inside the centred 1:1
  square, so it also survives the 3:4 grid crop.
- Target 90+/100, minimum 80/100 on the reel rubric (hook 12, educational usefulness 15, linguistic accuracy 15,
  artwork 12, animation 12, voice and sound 10, typography 8, efficiency 6, shareability 7, technical 3), scored
  conservatively on the rendered media. Covers: curiosity 20, thumbnail readability 20, artwork 15, colour and
  composition 15, grid fit 15, brand 10, follow potential 5; same thresholds.
- Hard gates regardless of score: incorrect Italian or translation, pronunciation errors, misleading cultural
  claims, unauthorised voice, unreadable or cropped essentials, corrupted media, missing audio, unlicensed assets,
  placeholders, wrong dimensions, misleading cover, duplicate publication, wrong account.
- Creative reference: `reference/IBI-peperoni-v16.mp4` (source in `build/studio/`, delivery ledger
  `build/studio/deliveries.json`).

## Voices (both, never a third)
- Voice A: Pietro's own approved recordings only (`audio/clips` in the private repo, exact text in
  `audio/clip-manifest.json`). There is no model of his voice and none may be made: no synthetic Italian, no
  cloning, no splicing words into new sentences.
- Voice B: the English narrator already in use (Kokoro `af_heart`, `build/voice.py`), English only, AI-labelled.
- When approved clips run out, Reels use Voice B with Italian on screen only, and the recording task asks Pietro
  for the next session.

## Founder contact
Emergency only, deduplicated, to pietrocappellaro31@gmail.com, for blockers a person must fix: expired Instagram
authorisation, lost repo access, account security, publishing permissions, an empty reserve with production down,
legal or spending questions. No routine reports.

## Status at activation (23 Dec 2026)
- Publisher (GitHub Actions `publish.yml`, own cron) and the Instagram token: working (insights ran 23 Dec).
- Nothing has been published since 15 Dec: every scheduled build task fails at repo setup because the private
  repo returns 404 to the session. Production of new posts needs that access restored.
