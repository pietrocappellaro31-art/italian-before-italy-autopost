import sys, numpy as np, cv2
sys.path.insert(0, '.')
import panettone_v1 as N
from ibi_studio import *
f = N.Film()
img = f.bg.copy()
text(img, "Christmas lunch in Italy:", "bold", 54, NAVY, 540, 500)
text(img, "I'm full!", "serif_it", 170, EMPH, 540, 625, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "Can you say it in Italian?", "semi", 50, NAVY, 540, 740)
gx, gy, s = 540.0, 1185.0, 0.8
blit(img, f.shadow, gx - 20 * s, gy + 215 * s, sx=s, sy=s)
blit(img, f.pan, gx - 150 * s, gy - 70 * s, sx=s, sy=s)
px, py = gx + 110 * s, gy + 150 * s
blit(img, f.plate, px, py, sx=s, sy=s)
blit(img, f.sl1, px, py - 70 * s, rot=-6, sx=s * 0.78, sy=s * 0.78)
blit(img, f.sl2, px + 18 * s, py - 150 * s, rot=9, sx=s * 0.74, sy=s * 0.74)
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
