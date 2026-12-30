"""Cover for WHERE, OR WHAT TIME? (30 Dec 2026): question headline, the starburst with its big 11 and the striped
rocket flying up, essentials inside the centred square. python3 fuochi_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fuochi_v1 as C
from ibi_studio import *  # noqa: F401,F403

f = C.Film()
img = f.bg.copy()
text(img, "Where, or", "serif_it", 116, NAVY, 540, 500, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "what time?", "serif_it", 132, EMPH, 540, 630, wght=640, shadow=(3, 5, 3, 0.08))
f.big.draw(img, 470, 1030, 1.4, 1.0)
f.right.draw(img, 860, 860, 1.2, 1.0)
text(img, "11", "black", 260, NAVY, 470, 1040, shadow=(5, 8, 4, 0.12))
text(img, "A che ora?", "serif_it", 70, EMPH, 470, 1200, wght=640)
for i in range(8):
    blit(img, f.spark, 860 + i * 10, 1300 + i * 32, sx=1.3 - i * 0.12, sy=1.3 - i * 0.12, alpha=1 - i / 8)
blit(img, f.rocket, 840, 1180, rot=10, sx=0.55, sy=0.55)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
