import sys, math, numpy as np, cv2
sys.path.insert(0, '.')
import natale_v1 as N
from ibi_studio import *
f = N.Film()
img = f.bg.copy()
text(img, "Buon Natale!", "serif_it", 176, EMPH, 540, 545, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "Your reply?", "bold", 76, NAVY, 540, 680)
s, cy = 0.88, 1240
blit(img, f.shadow, 550, cy + N.BODY_H / 2 * s + 18 * s, sx=s, sy=s)
blit(img, f.body, 540, cy, sx=s, sy=s)
f.draw_lid(img, 0.0, 540, cy, s, 0, 1)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
