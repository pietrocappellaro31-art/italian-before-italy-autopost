from kit3d import *


def scene():
    stage("#0FA958", "#FFD21F", disc="#FF4FA3", rays="#3FD07A", glow="#D8FFE0")
    words("Still or", px(540, 565), width=6.6, side="#FF4FA3", rot=(-.10, 0, 0))
    words("sparkling?", px(540, 730), width=9.4, face="#FFE03A", side="#FF4FA3", rot=(-.10, 0, 0))
    fox(px(540, 1290, 1.2), 1.28, look=(0, -.3), lh=(-1.9, -.8, .5), rh=(1.9, -.8, .5), tail=1, tilt=0, elbow=(.9, .7))
    bottle(px(200, 1300, -1.6), .95, (0, 0, .12), cap="#1565FF", label="NATURALE")
    bottle(px(880, 1300, -1.6), .95, (0, 0, -.12), cap="#E8202A", label="FRIZZANTE", fizz=True)
    confetti(["#FFD91F", "#FF4FA3", "#FFFFFF", "#2F6BFF"], 22, 6, [(0, 430, 1080, 800), (100, 800, 1000, 1500)])
