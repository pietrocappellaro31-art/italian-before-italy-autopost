"""Cover for PESCE O PESCHE? (29 Dec 2026): question headline naming both words (SC / SCH in colour), the fish and the
peaches, essentials inside the centred square. python3 pesce_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pesce_v1 as P
from ibi_studio import *  # noqa: F401,F403
from quanto_v1 import _split

f = P.Film()
img = f.bg.copy()
_split(img, [("pe", NAVY), ("sc", P.SH), ("e or pe", NAVY), ("sch", EMPH), ("e?", NAVY)], "serif_it", 122, 540, 560,
       1.0, 640)
text(img, "A fish, or peaches?", "bold", 60, EMPH, 540, 690)
blit(img, f.sh, 400, 1110, sx=0.95, sy=0.9)
blit(img, f.sh, 720, 1400, sx=0.85, sy=0.9)
blit(img, f.fish, 400, 985, rot=-7, sx=0.98, sy=0.98)
for (dx, dy, sc, _), spr in zip(P.PEACH_A, f.pch):
    blit(img, spr, 720 + dx * 0.8, 1265 + dy * 0.8, sx=sc * 0.8, sy=sc * 0.8)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
