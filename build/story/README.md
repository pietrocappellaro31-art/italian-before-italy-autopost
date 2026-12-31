# Fox stories: the house format for every Reel

Owner decision, 30 Dec 2026, on the first Fox film: "Amazing. Make this the standard". It replaces the ivory-paper studio look
(`build/studio/`, Peperoni V16) and the motion engine for both daily Reels. The reference scores **98**; every Reel must score at least 80 next to it.

**Owner decision, 31 Dec 2026: every video is in 3D.** The story format below stays; the pictures are now real 3D: solid lit objects with
shadows, glossy and metal materials, perspective and a soft out-of-focus background, in bright colours. The owner's two examples (a glass of milk on a
bar, a ticket machine on a platform) are about solid, tactile objects: give each episode one hero object you could pick up. New reference and
worked example: `reference/IBI-fox-3d.mp4` = 98, `episodes/2027-01-01-overcharge-3d/`; second example `episodes/2026-12-31-nonno-3d/`.
Every new `episode.json` has `"look": "3d"`; `story.py` fails without it. The flat episodes stay only as history.

## The format
A bright 3D cartoon told by **the Fox**, a charming villain ("furbo come una volpe") who confesses the trick she plays on you, then lets
slip the Italian line that beats her.

1. **Hook, 0 to 2.5 s.** "If I wanted to [something that hurts you] in Italy, I wouldn't [the obvious way]." The whole hook is readable on
   the very first frame, words light up as she speaks, and the trick is already happening in the picture.
2. **"TOO OBVIOUS."** The obvious way gets crossed out, music stops for a beat.
3. **"I'd just..."** The tiny real thing: a question, a letter, a nod.
4. **The trap.** Pietro's clip is the thing you didn't catch. You react wrongly, the meter climbs, there is a visual joke in every shot.
5. **The confession.** Why it worked: the fact worth learning.
6. **"HOW TO BEAT ME."** One or two of Pietro's lines, big, with the English. The Fox panics, you win, the meter drops.
7. **Ending.** The lines to save on cards, the follow button, "Follow Italian Before Italy, for the lines I hope you never learn."
   and the credit "Italian: Pietro, a native speaker. English: AI voice."

Numbers: 25 to 36 s, 11 to 15 shots, a cut every 2 to 3 s, a new saturated background colour at every place, 1 to 4 clips from Pietro.
Vary the hook so two Reels never open alike: "If I wanted to...", "Three ways I...", "The word I love hearing from tourists", "I only need to
steal one letter". The Fox is the constant, the sentence is not. The two Reels of a day differ in place, trick, colours and tempo.

### Sound contrasts are the best subjects
Our own numbers say one-letter contrasts win (capello or cappello: reach 1067). They fit the Fox perfectly: she steals or
adds a letter, and the picture changes (a hat becomes a hair). The meter can be "YOUR ITALIAN" or "LETTERS STOLEN". Let the viewer hear the clip and
guess before the answer.

### Truth and taste
- Only the Fox is sly. Baristas, waiters, clerks and all Italians are honest and kind. Never "Italians always/never", never a scam presented as
  common, never a price or statistic we cannot support. Write "can", not "will". The hook must be paid off by the story.
- The Fox teaches tricks of *language*, never real crime technique. No danger, no weapons, no drugs, no romance, no politics.
- The example videos that inspired the format belong to someone else: never copy their characters, drawings, lines or music.
- Music is only our own (`band.py`): never paste in a known tune.
- Spoken Italian is only Pietro's recordings, exact manifest text on screen, no splicing. The Fox (Kokoro `af_heart`) speaks English
  only; `build/voice.py` refuses Italian words. The Fox never mouths Pietro's Italian; the figure who speaks does.
- Italian painted in the scene (LISTINO, IL CONTO) must be correct too.

## Drawing in 3D (`kit3d.js`, `sets3d.js`)
Same coordinates and the same figure options as the flat kit, so scripts read the same: pixels of the 1080x1920 frame, feet on the floor at
**y 1400**, plus `z` in px (+ is towards the viewer). Start from an existing shot and change it.
- `cam(x,y,zoom,()=>{...},{yaw,pitch,floor,still,dof})` draws one 3D view. Inside it, paint the far backdrop first (`bg`, `halo`, `beam`, `rays`), then a floor
  (`floor3(col,{tile})`), a place, figures and props. Never use flat `rr`, `ci`, `po`, `at` for things that stand in the scene: they become
  backdrop. After `cam` returns, `bubble`, `tag`, `stat`, `cross` lie on top. A second `cam(...,{still:true,pitch:-.05,floor:false})` puts solid type in front.
- Figures: `fox`, `you`, `bar_`/`barista`, `nonno3`, `ext(t,i,o,shirt,skin)`. Extra options in 3D: `z`, `turn` (radians), hands `[x,y,z]`, `shoe`. `hold:(L,R)=>` gives
  each hand as `{x,y,z,s}`: pass it to a prop. `sit:true` needs a chair behind. A closer shot needs z 60 to 110 for the figure in front.
- Type: `text3(txt,x,y,size,col,{z,turn,r,each})` for solid letters (hook headline, cover title, flying words), `tile3` for letter blocks.
- Props: `coin3 cup3 steam3 box3 card3 board3 bill3 confetti3 stage3 rosette3 jar3 net3 podium3 armchair3 parasol3 table chair lamp3 bulbs3 zzz3`.
- Places: `piazzaTeal` + `fountain3`, `town3(key,walls,shutters,z,roof,{h,tower})`, `barSet` + `counter` + `espresso3`, `terrace`, `salotto3`.
- New prop: `put('key',()=>grp(mesh(shape,material,{p,r,s}),...),x,y,{z,s,r,turn})`; the builder runs once and 1 unit = 100 px. New place: `set3('key',builder,true)`
  (true = soft background). Materials: `mat(col,{r,m,coat,glow,op})`, `chrome()`, `gold()`, `china()`, `glass()`. Shapes: `G.ball cyl cone half box lathe turn torus tube`.
- A flat picture on a solid object (labels, signs, books, calendars): `card3(key,x,y,w,h,(w,h)=>{...flat paint...},{d:thickness})`. The key must change when the picture changes.
- Faces: heads are big, so leave the bubble bottom above about y 620 and lower `cam` y (850 to 880) if it touches hair or ears. Look at bubble shots at full size.
- A film takes 6 to 10 minutes to render on 4 cores (run `all` in the background). Stills take a few seconds each.

## Safe zones (1080x1920)
Text y 270 to 1250, except the caption line (y 1345) and the handle or credit (y 1436 to 1455), all at least 65 px from the sides. Nothing important right of
x 950 between y 1000 and 1500. Meter y 262 to 312. Bubbles are centred near y 470 to 480, so keep faces below about y 640: lower the camera or the figures, do not shrink them.
Cover: rendered in 3D with `build/covers3d/` (read its README). Everything that matters inside y 420 to 1500, a question of two to four words plus the Fox.

## Build
```
bash build/setup_voice.sh && source ~/voice-tools/env.sh
C=<private repo>/audio/clips ; E=build/story/episodes/<date>-<slug> ; W=/tmp/<slug>      # W stays outside the repo
python3 build/story/story.py audio  $E $C $W          # prints the start and end of each line: write the shots against these
python3 build/story/story.py stills $E $C $W 0,1.5,3,5,7.5,10,13,16,19,22   # look, fix, repeat; at least one per shot
python3 build/story/story.py all    $E $C $W          # 6 to 10 minutes: reel.mp4, reel-clean.mp4, cover.jpg, sheet.jpg, cover-1x1.jpg
```
Run one `all` at a time. Then read `sheet.jpg`, the cover, `cover-1x1.jpg` and full-size stills of the hook, each Pietro line and the ending.

## episode.json
`title`, `lesson_groups`, `narration` {n1..}, `clips` {c1: clip id}, `order` [[key, silence before it in seconds]] (first at most 0.2; leave about
0.95 after the "too obvious" line, 0.6 after a clip people should repeat), `tail` 1.5,
`music` {`style`, `bpm`, `semitones` -4 to 4, `drums_from`, `stops` [[from, to]]}: the band in `band.py` plays an original score that follows the story.
Styles: `tiptoe` (sneaky swing, clarinet, about 116), `tarantella` (6/8 party, accordion, about 124), `spy` (60s twang guitar and organ, about 118), `mambo` (latin brass and
flute, about 120). The two Reels of a day never share a style, nor does a Reel repeat the last one in its slot; change bpm and semitones too. `stops` = the comic sting and silence of TOO OBVIOUS;
`drums_from` = the line where "HOW TO BEAT ME" starts, where the music turns bright. If the build prints that fluidsynth is missing, run `build/setup_voice.sh` again;
`sfx` [[name, time, gain]], names: boom whoosh pop tick ding coin kaching rewind swoop_up swoop_down lock_click chime reveal.
Times are `n2`, `n2+0.3`, `n2.end-0.1` or seconds. Put a whoosh 0.26 s before each sliding cut. If the narrator lacks a word, rephrase.

## shots.js
Plain functions `s1(t)...` that draw one frame at second `t`, plus `cover()` and `episode()`. Always time things with
`e('n3')` / `z('n3')` (start / end of a line), never with fixed seconds. `episode()` returns:
`shots` [[start, fn, transition]] (transitions: tail = the Fox's tail sweeps the screen, l and u = whip pans, zoom, iris, cut),
`caps` {n2: "words with *highlights"} (do not caption the hook when it is drawn as a headline), `capOpt`, `meter`, `blur`, `handleUntil`, `cover`.

From `kit.js` (timing, captions and bubbles are shared; for the 3D drawing functions see above): `cam(x,y,scale,fn)` camera, `bg(...colors)`, `beam`, `halo`, `rays`, `bokeh`, `floor`, `roofs`, `bulbs`; figures `fox(t,o)`,
`you(t,o)` (the tourist), `bar_`, `ext(t,i,o,dark,light)` passers-by, all built on `fig`, with feet at x,y, scale s, hands `lh`/`rh`
relative to the feet, `sit`, `walk`, `flip`, `tilt`, `rot`, `hat`, `camera`, `shades`, `halo`, `hold(leftHand,rightHand)` and face
`f:{wide,happy,sad,ang,open,sweat,lx,ly,m,brow}`; `bubble(t,{it,en,a,b,out,x,y,tx,ty,size})`, `tag`, `stat`, `cross`, `coin`, `bigcup`, `steam`, `timed`, `T`; easing `io eo ei pop seg lerp wob`;
`mouth('c1',t)` for lip sync. **Add at least one new 3D place or prop per episode to `sets3d.js`** (station platform, hotel desk, market stall, pharmacy, taxi, pizzeria, wardrobe...), so
the world grows and episodes stop sharing backgrounds. Never change what an existing function draws in a way that breaks earlier episodes.

## Score (reference = 98)
Hook 15 (would a stranger stop at frame 0 with the sound off?), story and joke 15, usefulness 15, Italian accuracy 15, drawing and colour 12, movement and pace 12,
voice and sound 6, readability 5, share and save 5. Common reasons to fail: a story without a turn, the same background twice, figures standing still, a
bubble over a face, empty lower half, flat drawings standing in a 3D scene, a hook that is a statement about language ("Here's how to say...").

## Ideas matched to the calendar (check clips and facts before using)
- Capello / cappello, nono / nonno, sono / sonno: "If I wanted to ruin your Italian, I'd steal one letter."
- Toasts: "If I wanted you to stay a tourist at midnight, I'd let you say nothing."
- "Non ho capito": "The most dangerous word for me is not a swear word."
- Station: "If I wanted you to miss your train, I wouldn't hide the station. I'd hide one word."
- Weather and cold: "Fa freddo or ho freddo? I love when you mix them up."
- Hotel, pizzeria, taxi, pharmacy, market: one question the tourist nods at, one line that fixes it.
