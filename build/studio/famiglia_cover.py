"""Cover for QUESTO O QUESTA? (25 Dec 2026): question headline plus the gilded frame, inside the centred square.
python3 famiglia_cover.py OUT.jpg"""
import sys

import cv2
import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import famiglia_v1 as M
from ibi_studio import *  # noqa: F401,F403

f = M.Film()
img = f.bg.copy()
text(img, "Questo or questa?", "serif_it", 118, EMPH, 540, 530, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "Him or her? Hear the ending.", "bold", 62, NAVY, 540, 645)
s, cx, cy = 0.86, 540, 1150
nail = (540, cy - 345)
blit(img, f.sh, cx + 18, cy + 22, sx=s, sy=s)
m = np.zeros((H, W), np.uint8)
eyes = [(cx + side * 150 * s, cy + (-M.FH / 2 + 70) * s) for side in (-1, 1)]
for ex, ey in eyes:
    cv2.line(m, (int(nail[0] * 4), int(nail[1] * 4)), (int(ex * 4), int(ey * 4)), 255, 10, cv2.LINE_AA, 2)
mf = m.astype(np.float32)[..., None] / 255 * 0.9
img[:] = img * (1 - mf) + np.array((120, 104, 84), np.float32) * mf
blit(img, f.fA, cx, cy, sx=s, sy=s)
for ex, ey in eyes:
    blit(img, f.eye, ex, ey, sx=s, sy=s)
blit(img, f.nail, *nail)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
