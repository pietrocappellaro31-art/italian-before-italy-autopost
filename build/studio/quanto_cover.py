"""Cover for QUANTO CI VUOLE? (27 Dec 2026): question headline plus the taxi timer with its red half hour, essentials
inside the centred square. python3 quanto_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quanto_v1 as Q
from ibi_studio import *  # noqa: F401,F403

f = Q.Film()
img = f.bg.copy()
text(img, "Taxi in Italy:", "bold", 66, NAVY, 540, 500)
text(img, "how long?", "serif_it", 150, EMPH, 540, 612, wght=640, shadow=(3, 5, 3, 0.08))
cx, cy, s = 540, 1180, 0.8
blit(img, f.sh, cx, cy + (Q.A.R_OUT + 34) * s, sx=s, sy=s)
blit(img, f.glow, cx, cy - (Q.A.CY - 70) * s, sx=s, sy=s)
blit(img, f.sign[1], cx, cy - (Q.A.CY - 70) * s, sx=s, sy=s)
blit(img, f.body, cx + Q.SOFF[0] * s, cy + Q.SOFF[1] * s, sx=s, sy=s)
blit(img, f.wedge(30), cx + Q.SOFF[0] * s, cy + Q.SOFF[1] * s, sx=s, sy=s)
blit(img, f.dial, cx + Q.SOFF[0] * s, cy + Q.SOFF[1] * s, sx=s, sy=s)
blit(img, f.needle, cx, cy, rot=180, sx=s, sy=s)
blit(img, f.cap, cx, cy, sx=s, sy=s)
blit(img, f.nums, cx + Q.SOFF[0] * s, cy + Q.SOFF[1] * s, sx=s, sy=s)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
