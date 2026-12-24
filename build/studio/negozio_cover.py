import sys, math, numpy as np, cv2
sys.path.insert(0, '.')
import negozio_v1 as N
from ibi_studio import *
f = N.Film()
img = f.bg.copy()
text(img, "Open or closed?", "serif_it", 130, EMPH, 540, 540, wght=640, shadow=(3, 5, 3, 0.08))
text(img, "Christmas Eve in Italy", "bold", 58, NAVY, 540, 660)
g = (540.0, 1150.0, 0.8)
gx, gy, s = g
blit(img, f.shadow, gx, gy + (860 - N.WC[1]) * s + 10 * s, sx=s, sy=s)
blit(img, f.wall, *f.to_screen(380, 430, g), sx=s, sy=s)
hx, hy = f.to_screen(f.dx0, f.dy0 + f.dh / 2, g)
blit(img, f.door, hx + f.dw * s / 2, hy, sx=s, sy=s)
hookx, hooky = f.to_screen(f.dx0 + f.dw / 2, f.dy0 + f.glass[1] + 8, g)
f.draw_sign(img, 7.75 + 0.07, hookx, hooky, s, 1.0)
blit(img, f.awn, *f.to_screen(380, 25, g), sx=s, sy=s)
for i in range(11):
    blit(img, f.bulb, *f.to_screen(40 + i * 68, 112 + 14 * math.sin(i / 10 * math.pi), g), sx=s * 1.2, sy=s * 1.2, alpha=0.6 + 0.4 * (i % 2))
cv2.imwrite(sys.argv[1], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
