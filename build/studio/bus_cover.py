"""Cover for QUESTO AUTOBUS VA IN CENTRO? (28 Dec 2026): question headline plus the red bus with CENTRO on its display,
essentials inside the centred square. python3 bus_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bus_v1 as B
from ibi_studio import *  # noqa: F401,F403

f = B.Film()
img = f.bg.copy()
text(img, "Is this your bus?", "serif_it", 128, EMPH, 540, 520, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "Ask it in Italian", "bold", 60, NAVY, 540, 640)
cx, cy, s = 540, 1090, 0.86
blit(img, f.sh, cx, cy + (B.A.BH / 2 - 20) * s, sx=s, sy=s)
blit(img, f.body, cx, cy, sx=s, sy=s)


def at(px, py):
    return cx + (px - B.A.BW / 2) * s, cy + (py - B.A.BH / 2) * s


blit(img, B.A.display(B.Q, "CENTRO", 1.0), *at((B.A.DISP[0] + B.A.DISP[2]) / 2, (B.A.DISP[1] + B.A.DISP[3]) / 2), sx=s, sy=s)
blit(img, f.wiper, *at(*B.A.PIVOT), rot=78, sx=s, sy=s)
for lx, ly in B.A.LIGHTS:
    blit(img, f.glow, *at(lx, ly), sx=s * 0.8, sy=s * 0.8, alpha=0.8)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
