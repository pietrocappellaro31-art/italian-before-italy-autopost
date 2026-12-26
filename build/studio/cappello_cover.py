"""Cover for CAPELLO O CAPPELLO? (26 Dec 2026): question headline, the two words, and the hat over the hair, essentials
inside the centred square. python3 cappello_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cappello_v1 as C
from ibi_studio import *  # noqa: F401,F403

f = C.Film()
img = f.bg.copy()
text(img, "A hair or a hat?", "serif_it", 132, EMPH, 540, 560, wght=640, shadow=(3, 5, 3, 0.08))


def word(s, x, y, px):
    fo = font("serif_it", px, 600)
    x0 = x - fo.getlength(s) / 2
    for i, ch in enumerate(s):
        wq = fo.getlength(s[:i + 1]) - fo.getlength(s[:i])
        text(img, ch, "serif_it", px, EMPH if ch == "p" else NAVY, x0 + wq / 2, y, wght=600)
        x0 += wq


word("capello", 290, 700, 96)
text(img, "or", "semi", 52, (96, 96, 120), 540, 702)
word("cappello", 800, 700, 96)
floor = 1350
blit(img, f.sh, 540, floor + 16, sx=1.1, sy=1.1)
hh = f.hair.shape[0]
blit(img, f.hair, 660, floor - (270 - hh / 2) * 1.2, sx=1.2, sy=1.2)
blit(img, f.hat, 440, 1010, rot=-14, sx=1.05, sy=1.05)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
