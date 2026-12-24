import sys, cv2, numpy as np, glob
out=[]
R=np.array([0,0,255],np.float32)
for fn in sorted(glob.glob(sys.argv[1]+'/s-*.jpg')):
    im=cv2.imread(fn).astype(np.float32); ov=im.copy()
    ov[:250]=ov[:250]*0.5+R*0.5                 # Reels header
    ov[1500:]=ov[1500:]*0.5+R*0.5               # username, caption, audio
    ov[1000:1500,950:]=ov[1000:1500,950:]*0.5+R*0.5   # like / comment / share rail
    ov[:, :60]=ov[:, :60]*0.6+R*0.4; ov[:, 1020:]=ov[:, 1020:]*0.6+R*0.4
    cv2.line(ov,(0,1250),(1080,1250),(0,160,255),3)     # strict text line (Meta ads guidance: text above)
    out.append(cv2.resize(ov.astype(np.uint8),(270,480)))
cv2.imwrite(sys.argv[2],np.hstack(out))
