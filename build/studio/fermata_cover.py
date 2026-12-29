"""Cover for BUS STOP OR TICKET? (29 Dec 2026): question headline naming both words, the FERMATA sign on its pole and
the BIGLIETTO, essentials inside the centred square. python3 fermata_cover.py OUT.jpg"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fermata_v1 as Fm
from ibi_studio import *  # noqa: F401,F403
from quanto_v1 import _split

f = Fm.Film()
img = f.bg.copy()
_split(img, [("fermata", NAVY), (" or ", Fm.GREY), ("biglietto", EMPH), ("?", NAVY)], "serif_it", 104, 540, 545, 1.0, 640)
text(img, "Bus stop, or ticket?", "bold", 60, EMPH, 540, 665)
blit(img, f.sh, 340, 1392, sx=0.7, sy=0.8)
blit(img, f.pole, 340, 1310, sx=0.9, sy=0.9)
blit(img, f.sign, 340, 1040, rot=-3, sx=0.9, sy=0.9)
blit(img, f.sh, 790, 1400, sx=0.6, sy=0.8)
blit(img, f.tick, 790, 1180, rot=-10, sx=0.62, sy=0.62)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
