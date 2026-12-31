# Italian Before Italy: autonomous operating configuration (V1.0, owner constitution 23 Dec 2026)

This file is the durable copy of the owner's operating constitution in the public repo. Nothing secret is here.
The detailed build runbook (clips, calendar, specs) lives in the private repo `Italianbeforeitaly/italian-before-italy-private`.
Where the runbook and this file disagree on schedule or formats, this file wins.

## Output, every day, seven days a week
- Exactly **2 Reels** (12:35 and 19:05 America/New_York) and **1 Story** (07:30). Nothing else: no carousels,
  no slide Reels, no trial Reels, no booking Stories. Enforced by `publish.py` through the `caps` block in
  `posts.json` (2 Reels, 1 Story, 0 carousels, 3 a day, 21 a week, no exemptions).
- OWNER, 31 Dec 2026 ("introduce stories sponsorizing lessons and products from my website"): one **sponsored Story** a day at 18:30
  on top of the above, its own allowance (`promo_per_day` 1 in `caps`). Queue it with `python3 build/promo/promo.py <date>`, which
  rotates the finished bright 3D cards in `build/promo/ready/`. It replaces "no booking Stories" above. Guide: `build/promo/README.md`.
- OWNER, 31 Dec 2026 ("we want carousels reintroduced with value and sponsor to our products - the ones we are selling on the website +
  lessons"): one **product carousel** on **Tuesday, Thursday and Saturday at 08:10**: a mini lesson worth saving, then one product from the
  website on the last slide. Bright 3D look, built and queued with `build/carousel/carousel.py`; read `build/carousel/README.md` first. It replaces "no
  carousels" above (`caps`: carousel 1, 4 a day, 31 a week). The old `build/slides.py carousel` look is retired. A missed or weak one is skipped, never caught up.
- Every Reel has its own designed cover (`cover_url` in the Graph API call), master 1080x1920, essential text and
  artwork inside the centred 1080x1440 (3:4 grid) and 1080x1080 (square) regions. Check both crops before queueing.
- The daily Story is self-contained (`"self_contained": true` in the Story spec: question, options and the answer
  with a one-line why on the same card). API Stories cannot carry polls or quiz stickers; none are simulated.
- If nothing qualifies, publish nothing for that slot. Never catch up a missed slot with extra posts.

## Instagram music (owner, 30 Dec 2026)
**SWITCHED OFF, owner, 31 Dec 2026** ("ours"): Reels keep their own original score. Keep `"enabled": false` in `music.json` unless the owner asks. The clean copy is still made.
Build every Reel with its own music. `build/story/story.py all` also writes `reel-clean.mp4` (voice and effects only); so does `encode()` in
the older `build/studio/ibi_studio.py`. Queue with `python3 build/schedule.py ... --clean WORK_DIR/reel-clean.mp4`: it pushes that copy to the branch
`music-free`, and at publishing Instagram's own trending track goes on it. Do not put the clean copy in `media/`. If the finished
Reel's sound was changed after `encode()` (e.g. `fix_loud.py`), run the same step on the clean copy. If anything about the music
fails, the finished Reel posts with its own music. Facebook and YouTube always get the finished Reel. Guide and off switch:
`docs/instagram-music.md`.

## Quality
- OWNER RULE 30 Dec 2026 ("Amazing. Make this the standard"): both daily Reels are **Fox stories**, bright cartoon stories told by a
  sly fox who confesses the trick she plays on tourists and lets slip the Italian line that beats her. Reference:
  `reference/IBI-fox-3d.mp4` = **98**. Everything about the format, the kit, the safe zones and the scoring is in
  **`build/story/README.md`**; read it before building. Worked example: `build/story/episodes/01-overcharge/`.
- OWNER RULE 31 Dec 2026: **every video is in real 3D** (solid lit objects, shadows, depth, bright colours), drawn with `build/story/kit3d.js`.
  No new flat cartoon Reels.
- This replaces the ivory-paper studio look (Peperoni V16, `build/studio/`) and the motion engine. The studio kit stays only as the emergency
  fallback: if a Fox story cannot be finished at 80 in time, a studio Reel at 80 or more fills the slot. The plain motion-engine look
  (about 65) is never published.
- OWNER RULE 24 Dec 2026, still in force: two Reels EVERY day, each 80/100 or more. No Story-only day, no Reel below 80.
- Length 25 to 36 s. Original drawings only; the videos that inspired the format belong to others, so never copy their characters or lines.
- OWNER REQUEST 31 Dec 2026 ("better covers for the reels - more colorful"): the cover is a bright 3D scene made with `build/covers3d/`. Read
  `build/covers3d/README.md` and render it after the film; it replaces the flat `cover()` image. Overcharged is ready: scene `overcharged`.
- Cover: its own designed image (a two to four word question plus the Fox), everything essential inside the centred 1:1
  square, so it also survives the 3:4 grid crop. Covers are scored on curiosity 20, thumbnail readability 20, artwork 15, colour and
  composition 15, grid fit 15, brand 10, follow potential 5; minimum 80.
- Target 90+/100, minimum 80/100 on the rubric in `build/story/README.md`, scored conservatively on the rendered media.
- Hard gates regardless of score: incorrect Italian or translation, pronunciation errors, misleading cultural
  claims, unauthorised voice, unreadable or cropped essentials, corrupted media, missing audio, unlicensed assets,
  placeholders, wrong dimensions, misleading cover, duplicate publication, wrong account.
- Creative reference: `reference/IBI-fox-3d.mp4` (source in `build/story/episodes/2027-01-01-overcharge-3d/`). Before 30 Dec 2026: `reference/IBI-peperoni-v16.mp4`.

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
