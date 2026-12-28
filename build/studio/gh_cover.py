"""Cover for SPAGHETTI: HARD G OR SOFT G? (28 Dec 2026): question headline, the word with its red GH, and the plate of
spaghetti with mushrooms, essentials inside the centred square. python3 gh_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh_v1 as G
import pasta_art as P
from ibi_studio import *  # noqa: F401,F403
from quanto_v1 import _split

f = G.Film()
img = f.bg.copy()
text(img, "Hard G or soft G?", "serif_it", 120, EMPH, 540, 510, wght=640, shadow=(3, 5, 3, 0.08))
_split(img, [("spa", NAVY), ("gh", EMPH), ("etti", NAVY)], "serif_it", 104, 540, 640, 1.0, 620)
cx, cy, s = 540, 1135, 0.86
blit(img, f.psh, cx, cy, sx=s, sy=s)
blit(img, f.plate, cx, cy, sx=s, sy=s)
blit(img, f.nest, cx, cy, sx=s, sy=s)
for mx, my, mr in G.MUSH:
    blit(img, f.mush, cx + mx * s, cy + my * s, rot=mr, sx=s, sy=s)
blit(img, P.steam(1.0), cx, cy - 260 * s, sx=s, sy=0.8 * s, alpha=0.8)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
