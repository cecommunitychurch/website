import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
v = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[...,2]
# script strokes are near-black with a soft anti-aliased edge; catch the edge, then grow a little
core = (v < 70).astype(np.uint8)*255
edge = ((v < 125) & (cv2.dilate(core, np.ones((9,9),np.uint8)) > 0)).astype(np.uint8)*255
mask = cv2.dilate(edge, np.ones((3,3),np.uint8), iterations=1)

res = cv2.inpaint(im, mask, 3, cv2.INPAINT_NS)
# wordmark sits on plain grass: clone grass from the left, same rows
y0,y1,x0,x1 = 690,805,990,1430
patch = res[y0:y1, x0-450:x1-450].copy()
m = np.full(patch.shape[:2], 255, np.uint8)
m[:4,:]=m[-4:,:]=0; m[:,:4]=m[:,-4:]=0
res = cv2.seamlessClone(patch, res, m, ((x0+x1)//2, (y0+y1)//2), cv2.NORMAL_CLONE)
for (y0,y1,x0,x1,dx,dy) in [(570,700,1170,1320,-170,0),
]:
    patch = res[y0+dy:y1+dy, x0+dx:x1+dx].copy()
    m = np.full(patch.shape[:2], 255, np.uint8); m[:4,:]=m[-4:,:]=0; m[:,:4]=m[:,-4:]=0
    res = cv2.seamlessClone(patch, res, m, ((x0+x1)//2,(y0+y1)//2), cv2.NORMAL_CLONE)
cv2.imwrite(out, res)
cv2.imwrite(out.replace('.png','_crop.png'), res[540:827, 900:1470])
