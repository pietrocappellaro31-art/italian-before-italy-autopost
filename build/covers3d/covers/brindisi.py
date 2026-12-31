from kit3d import *


def scene():
    stage("#2A2BE8", "#0B1A8C", disc="#FF4FA3", rays="#4A4DFF", glow="#9FC4FF")
    words("Brindisi?", px(540, 592), width=9.0, side="#FF3D8B", rot=(-.10, 0, 0))
    words("toast or city?", px(540, 748), width=8.6, face="#FFD91F", side="#FF7A00", rot=(-.10, 0, 0))
    fox(px(400, 1290, 1.2), 1.30, look=(.7, .1), lh=(-1.75, -1.0, .75), rh=(1.55, -.9, -.2), tail=-1, tilt=.06, elbow=(.9, .6))
    flute(px(165, 1130, -.5), 1.15, (0, -.16, 0))
    # road sign
    g = group(px(800, 1190, -.6), (0, .05, -.16)); pole = mat("#D9DEE8", .3, .4, .6)
    cone(pole, (0, .22, -1.3), .13, .13, 5.4, parent=g)
    plate(mat(WHITE, .35, .3), [(-2.0, -.78), (1.55, -.78), (2.25, 0), (1.55, .78), (-2.0, .78)], .2, (0, 0, 0), parent=g)
    plate(mat("#0E57D8", .35, .3), [(-1.86, -.64), (1.48, -.64), (2.05, 0), (1.48, .64), (-1.86, .64)], .1, (0, -.06, 0), parent=g, bevel=.03)
    words("BRINDISI", (-.08, -.12, -.24), width=2.95, face=WHITE, side=WHITE, back=None, depth=.08, parent=g)
    confetti(["#FFD91F", "#FF4FA3", "#23D5C8", "#FFFFFF", "#FF7A00"], 30, 5, [(0, 430, 1080, 770), (150, 780, 1010, 1500)])
