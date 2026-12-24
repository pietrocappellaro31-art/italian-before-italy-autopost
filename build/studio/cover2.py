import sys, math, numpy as np, cv2
sys.path.insert(0, '.')
import natale_v3 as N
from ibi_studio import *
f = N.Film()
img = f.bg.copy()
text(img, "Buon Natale!", "serif_it", 168, EMPH, 540, 560, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "What's your reply?", "bold", 66, NAVY, 540, 690)
s, cy = 0.86, 1215
rng = np.random.default_rng(31)
for i in range(26):                                   # a little confetti around the gift
    a = rng.uniform(-math.pi, 0)
    r = rng.uniform(330, 470)
    x, y = 540 + math.cos(a) * r * 1.1, cy - 80 + math.sin(a) * r * 0.75
    if 460 < y < 760 and 120 < x < 960:
        continue
    blit(img, f.conf[int(rng.integers(0, 5))], x, y, rot=rng.uniform(0, 360), sx=1.1, sy=rng.uniform(0.4, 1.1))
for dx, dy, sc in [(-330, -170, 0.8), (345, -120, 0.65), (-370, 120, 0.5), (360, 140, 0.75)]:
    blit(img, f.star, 540 + dx, cy + dy, sx=sc, sy=sc)
blit(img, f.shadow, 550, cy + N.BODY_H / 2 * s + 18 * s, sx=s, sy=s)
blit(img, f.body, 540, cy, sx=s, sy=s)
f.draw_lid(img, 0.0, 540, cy, s, 0, 1)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
