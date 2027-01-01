from kit3d import *


def scene():
    stage("#FF6A00", "#0FA89E", disc="#1FD6C8", rays="#FF8F2E", glow="#FFE0A0")
    words("Didn't", px(540, 565), width=6.4, side="#0FA89E", rot=(-.10, 0, 0))
    words("catch that?", px(540, 730), width=9.2, face="#FFE03A", side="#FF3D8B", rot=(-.10, 0, 0))
    fox(px(600, 1290, 1.2), 1.30, look=(-.6, -.2), lh=(-1.6, -1.0, .6), rh=(1.9, -.7, .5), tail=1, tilt=-.05, elbow=(.9, .7))
    bell(px(230, 1490, -1.8), 1.15, (.12, 0, .2))
    croissant(px(870, 1060, -1.0), .95, (.2, -.3, .25))
    croissant(px(150, 1040, -.6), .7, (.1, .4, -.35))
    confetti(["#FFD91F", "#FF3D8B", "#1FD6C8", "#FFFFFF", "#2F6BFF"], 24, 7, [(0, 430, 1080, 770), (150, 780, 1010, 1500)])
