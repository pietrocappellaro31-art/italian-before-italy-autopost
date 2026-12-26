"""Cover for TI PIACE? (26 Dec 2026): question headline plus the knitted sweater with its heart, essentials inside the
centred square. python3 piace_cover.py OUT.jpg"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piace_v1 as P
from ibi_studio import *  # noqa: F401,F403

f = P.Film()
img = f.bg.copy()
text(img, "Ti piace?", "serif_it", 170, EMPH, 540, 585, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "How do you answer?", "bold", 66, NAVY, 540, 712)
px, py, s = 540, 820, 0.76
blit(img, f.sh, px - 20 * s, py + 770 * s, sx=s, sy=s)
blit(img, f.hanger, px + P.HOFF[0] * s, py + P.HOFF[1] * s, sx=s, sy=s)
blit(img, f.sB, px + P.SOFF[0] * s, py + P.SOFF[1] * s, sx=s, sy=s)
blit(img, f.peg, px, py)
for x, y, k, r in [(250, 860, 1, -14), (830, 900, 2, 12), (200, 1060, 0, 8), (880, 1110, 0, -10), (760, 800, 0, 6)]:
    blit(img, f.heart[k], x, y, rot=r)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
