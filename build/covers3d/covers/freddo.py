from kit3d import *


def scene():
    stage("#12A4FF", "#FF3D8B", disc="#FF3B3B", rays="#4FC3FF", glow="#CFEFFF")
    words("I am", px(540, 600), width=5.0, side="#FF3B3B", rot=(-.10, 0, 0))
    words("cold?", px(540, 760), width=6.4, face="#FFE03A", side="#FF3B3B", rot=(-.10, 0, 0))
    fox(px(620, 1325, 1.2), 1.28, look=(-.6, -.2), lh=(-1.7, -1.0, .6), rh=(1.9, -.7, .5), tail=1, tilt=-.05, elbow=(.9, .7))
    nut_bag(px(250, 1330, -1.6), 1.05, (.1, 0, .22))
    confetti(["#FFFFFF"], 34, 11, [(0, 430, 1080, 800), (140, 800, 1000, 1500)], y=(300, 1550))
