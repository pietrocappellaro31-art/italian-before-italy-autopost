from kit3d import *


def scene():
    stage("#FF2E7E", "#7A1BE0", disc="#FFC21A", rays="#FF5C9A", glow="#FFB0E0")
    words("Overcharged", px(540, 565), width=9.7, side="#FF7A00", rot=(-.10, 0, 0))
    words("in Italy?", px(540, 730), width=6.6, face="#FFE03A", side="#FF7A00", rot=(-.10, 0, 0))
    fox(px(560, 1270, 1.5), 1.35, look=(-.5, -.7), lh=(-1.25, -1.5, -.55), rh=(1.9, -.9, .55), tail=1, tilt=-.07, elbow=(1, .8))
    cup(px(400, 1395, -1.9), 1.28)
    for x, y, d, r, a, b in ((180, 1010, -.5, .62, .5, .3), (95, 1215, .2, .50, -.5, -.2), (300, 895, .3, .48, -.3, .5), (815, 1150, -1.2, .66, .35, -.2), (955, 985, .4, .52, -.6, .3), (890, 1455, -2.2, .60, .4, .9)):
        coin(px(x, y, d), r, (b, 0, a))
