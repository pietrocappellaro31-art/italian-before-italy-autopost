"""Cover for QUEST'ANNO IMPARO L'ITALIANO! (27 Dec 2026): question headline plus the calendar on 1 GENNAIO 2027 with
its gold star, essentials inside the centred square. python3 propositi_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propositi_v1 as P
from ibi_studio import *  # noqa: F401,F403

f = P.Film()
img = f.bg.copy()
text(img, "Your 2027 resolution", "bold", 62, NAVY, 540, 500)
text(img, "in Italian?", "serif_it", 140, EMPH, 540, 615, wght=640, shadow=(3, 5, 3, 0.08))
cx, cy, s = 500, 1150, 0.7
pdx, pdy = P.A.PX - P.A.BW / 2, P.A.PY - P.A.BH / 2
blit(img, f.sh, cx, cy + (P.A.BH / 2 + 20) * s, sx=s, sy=s)
blit(img, f.board, cx, cy, sx=s, sy=s)
blit(img, f.new, cx + pdx * s, cy + pdy * s, sx=s, sy=s)
blit(img, f.star, cx + (pdx + 205) * s, cy + (pdy - 150) * s, rot=12, sx=s, sy=s)
blit(img, f.pshadow, 890, 885, rot=26, sx=0.42, sy=0.42)
blit(img, f.old, 878, 870, rot=26, sx=0.42, sy=0.42)
for k, (x, y, r) in enumerate([(250, 820, 30), (840, 760, -40), (210, 1150, 70), (300, 980, -20), (880, 1050, 15),
                               (770, 860, 50)]):
    blit(img, f.conf[k % 5], x, y, rot=r, sx=1.3, sy=1.3)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
