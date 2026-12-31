# 3D Reel covers

Owner request, 31 Dec 2026: "we also need better covers for the reels - more colorful". Every Reel cover is a bright 3D toy scene rendered
with Blender (Python module, Cycles on the CPU, no paid service). This replaces the flat `cover()` drawing of an episode as the published cover.

## Build
```
python3 -m venv --system-site-packages /tmp/bv && /tmp/bv/bin/pip install -q bpy      # once per machine, about 430 MB (bpy 5.3.1, Python 3.13)
/tmp/bv/bin/python build/covers3d/cover3d.py NAME /tmp/x.jpg --draft                  # about 15 s: look, fix, repeat
/tmp/bv/bin/python build/covers3d/cover3d.py NAME WORK_DIR/cover.jpg                  # about 75 s: the final 1080x1920 file
```
Run it after `story.py all`, so that it overwrites that WORK_DIR/cover.jpg, then queue as usual. Render one at a time.
A scene is `covers/NAME.py` with a function `scene()`; copy the closest one: `overcharged` (cup, coins), `brindisi` (glass, road sign),
`nonno` (a person, a letter tile). If the module cannot be installed, use the episode's own `cover()`; never skip the Reel for its cover.

## Design rules
- **Colour:** one saturated wall with lighter rays, a big disc in a contrasting colour behind the Fox, a third colour on the floor. Never cream, grey or
  pastel walls. Do not repeat the wall colour of any of the last three covers. Used so far: pink with yellow, blue with pink, teal with lime.
  Free to use: orange with turquoise, violet with yellow, red with sky blue, green with pink.
- **Title:** a question of two to four words on two lines, first line white, second line yellow, always with the dark backing. Line centres near y 592
  and 748 (smaller first line: 565 and 730). Widths 6.4 to 9.7. It must read at 120 px wide.
- **Story in one look:** the Fox plus ONE or TWO big props that show the question. No small props, no small text.
- **Fox:** always `fox()`, sly, never redrawn. Her head tops out below the title (chest near y 1270 to 1310, scale 1.1 to 1.35).
  People made with `person()` are kind and happy. New props go into `kit3d.py` as functions.
- **Crops:** everything that matters inside y 420 to 1500 and x 40 to 1040, so it survives the 3:4 grid and the 1:1 square.
- **Truth:** the cover asks what the Reel really answers, and any Italian on it is correct.
- Check the final file at full size, cropped to 3:4, and at 120 px wide next to the last three covers. Score it on the cover rubric in `OPERATING.md`.
