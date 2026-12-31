from kit3d import *


def scene():
    stage("#00B3A4", "#0A7F86", disc="#C6F135", rays="#12CDBB", glow="#FFF6B0")
    words("Nonno", px(540, 592), width=7.4, side="#FF3D8B", rot=(-.10, 0, 0))
    words("or nono?", px(540, 748), width=7.2, face="#FFE03A", side="#FF7A00", rot=(-.10, 0, 0))
    person(px(300, 1300, .4), 1.32, cap="#2456C9", top="#7B3FF2", turn=.12)
    g = group(px(300, 1395, -1.25), (0, 0, .1), 1.35); gold = mat("#FFB800", .22, .5, .5)
    plate(mat(BLUE), [(-.42, -1.1), (-.12, -.85), (.12, -.85), (.42, -1.1), (.34, 0), (-.34, 0)], .08, parent=g)
    cone(gold, (0, -.06, 0), .66, .66, .2, (math.pi / 2, 0, 0), g, .05); words("9°", (.03, -.20, -.32), height=.68, face="#7A1230", side="#7A1230", back=None, depth=.10, thin=.028, parent=g)
    fox(px(760, 1310, 1.0), 1.12, look=(-.7, .3), lh=(-1.35, -1.0, .1), rh=(1.55, -.8, 1.55), tail=1, turn=-.12, tilt=.06, elbow=(1, .8))
    t = group(px(950, 1010, -.6), (0, .22, -.2))
    box(mat("#FF3D8B", .25, .6), (0, 0, 0), (1.75, .55, 1.75), parent=t, bevel=.18)
    words("N", (0, -.34, -.52), height=1.05, back=None, side="#FFD0E4", depth=.16, parent=t)
