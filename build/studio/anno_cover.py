"""Cover for BUON ANNO: ONE N OR TWO? (30 Dec 2026): question headline, the word with its red double N, and the
ringing alarm clock at midnight in a spray of confetti, essentials inside the centred square.
python3 anno_cover.py OUT.jpg"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anno_v1 as C
import clock_art as A
from ibi_studio import *  # noqa: F401,F403

f = C.Film()
img = f.bg.copy()
text(img, "One N or two?", "serif_it", 120, EMPH, 540, 520, wght=640, shadow=(3, 5, 3, 0.08))
C._line(img, [("Buon a", NAVY), ("nn", EMPH), ("o", NAVY)], "serif_it", 150, 540, 670, 1.0, 620)
cx, cy, s = 540, 1130, 0.62
blit(img, f.shadow, cx, cy + (A.R_OUT + 135) * s, sx=s, sy=s)
blit(img, f.glow, cx, cy, sx=s * 2, sy=s * 2, alpha=0.7)
for sg in (-1, 1):
    a = math.radians(-90 + sg * 40)
    bx, by = A.R_OUT * 1.02 * math.cos(a) * s, (A.R_OUT * 1.02 * math.sin(a) - 30) * s
    blit(img, f.bell, cx + bx, cy + by, rot=sg * 46, sx=s, sy=s)
    blit(img, f.ring, cx + bx + sg * 150 * s, cy + by - 110 * s, rot=(0 if sg > 0 else 180) - sg * 30, sx=s, sy=s)
blit(img, f.ham, cx, cy + (-A.R_OUT + 10) * s - 40 * s, rot=20, sx=s, sy=s)
blit(img, f.body, cx + C.SOFF[0] * s, cy + C.SOFF[1] * s, sx=s, sy=s)
blit(img, f.dial, cx + C.SOFF[0] * s, cy + C.SOFF[1] * s, sx=s, sy=s)
blit(img, f.hh, cx, cy, rot=360, sx=s, sy=s)
blit(img, f.mh, cx, cy, rot=0, sx=s, sy=s)
blit(img, f.sh_, cx, cy, rot=8, sx=s, sy=s)
blit(img, f.cap, cx, cy, sx=s, sy=s)
rng = np.random.default_rng(5)
for i in range(46):
    ang = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(270, 470)
    x, y = cx + r * math.cos(ang), cy - 40 + r * math.sin(ang) * 0.8
    if 740 < y < 1460 and 0 < x < 1080:
        blit(img, f.conf[i % 5], x, y, rot=rng.uniform(0, 360), sx=1.2, sy=rng.uniform(0.4, 1.2))
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
