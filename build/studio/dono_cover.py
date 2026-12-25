"""Cover for NON DOVEVI! (25 Dec 2026): question headline plus the gift bag, essentials inside the centred square.
python3 dono_cover.py OUT.jpg"""
import math
import sys

import cv2
import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import dono_v1 as D
from ibi_studio import *  # noqa: F401,F403

f = D.Film()
img = f.bg.copy()
text(img, "A gift for you!", "serif_it", 136, EMPH, 540, 540, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "What do you say?", "bold", 70, NAVY, 540, 668)
rng = np.random.default_rng(7)
for i in range(30):
    a = rng.uniform(-math.pi, 0)
    r = rng.uniform(330, 470)
    x, y = 540 + math.cos(a) * r * 1.05, 1100 + math.sin(a) * r * 0.6
    if y < 760:
        continue
    blit(img, f.conf[int(rng.integers(0, 5))], x, y, rot=rng.uniform(0, 360), sx=1.1, sy=rng.uniform(0.4, 1.1))
t = 0.0
g = (540.0, 1180.0, 0.74, 0.0, 1.0)
cx, cy, s, rot, sy = g
blit(img, f.shadow, cx + 10, cy + D.BH / 2 * s + 14 * s, sx=s, sy=s)
f.draw_rope(img, f.rope_b, (f.gx[0] + f.gx[1]) / 2, 8, g, -4, 0.93)
blit(img, f.inside, *f.at(D.BW / 2, 6, g), sx=s, sy=s)
th = f.tissue.shape[0]
blit(img, f.tissue, *f.at(D.BW / 2, 22 - th / 2 * 1.3, g), sx=s, sy=s * 1.3)
blit(img, f.body, cx, cy, sx=s, sy=s)
f.draw_rope(img, f.rope_f, (f.gx[0] + f.gx[1]) / 2, 30, g, 0, 1.0)
f.draw_tag(img, t, g, 0)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
