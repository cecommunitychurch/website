import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
DUSK = len(sys.argv) > 3 and sys.argv[3] == 'dusk'
raw = cv2.imread(src)
im = raw.astype(np.float32)/255.0
H, W = im.shape[:2]
hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32)
Lraw = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY).astype(np.float32)
rows = np.arange(H)[:, None] * np.ones((1, W))
cols = np.ones((H, 1)) * np.arange(W)[None, :]
# undo the white wash, then day-for-night: darken, cool, desaturate
im = np.clip((im - 0.42)/0.58, 0, 1)
grey = im.mean(axis=2, keepdims=True)
im = 0.45*im + 0.55*grey
night = np.array([0.78, 0.62, 0.52] if DUSK else [0.42, 0.26, 0.20], np.float32)   # BGR multiplier: blue-heavy
im = im * night
if DUSK:
    # rainbow would still show through a lighter sky: drop colour above the rooftops
    skyband = np.clip((470 - rows)/60, 0, 1).astype(np.float32)[...,None]
    im = im*(1-skyband) + im.mean(axis=2, keepdims=True)*skyband
    # cool the stone walls down so the roof snow reads brighter
    im = im*0.86
# sky: ink gradient over everything above the roofline
yy = np.linspace(0, 1, H)[:, None]
a = np.clip(1.0 - (yy - 0.30)/0.32, 0, 1)**1.6 * (0.80 if DUSK else 0.88)
top = np.array([0x5e,0x3e,0x26] if DUSK else [0x14,0x0f,0x0d],np.float32)/255  # dusk #263e5e / night #0d0f14 (BGR)
hor = np.array([0xb8,0x9c,0x86] if DUSK else [0x3a,0x2a,0x22],np.float32)/255  # dusk #869cb8 / night #222a3a
sky = top*(1-yy[...,None]) + hor*yy[...,None]
im = im*(1-a[...,None]) + sky*a[...,None]
# snow on roofs: grey, unsaturated pixels in the roof band
roof = ((hsv[...,1] < 28) & (hsv[...,2] < 178) & (hsv[...,2] > 90) & (rows > 395) & (rows < 595) & (cols < 960)).astype(np.float32)
roof[395:505, 282:320] = 0
roof[530:570, 912:960] = 0
roof = cv2.morphologyEx(roof, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
roof = cv2.GaussianBlur(roof, (0,0), 1.2)
tex = (Lraw/255.0)[...,None]
snow = np.array([0.97,0.93,0.90] if DUSK else [0.80,0.72,0.66],np.float32) * (0.62 + 0.38*tex)
roof_w = roof*(0.85 if DUSK else 0.72)
# frost on the grass, fading in towards the bottom
frost = np.clip((rows - 665)/120, 0, 1).astype(np.float32) * 0.6
frost = frost * (0.75 + 0.25*np.random.default_rng(3).random((H,W)).astype(np.float32))
fcol = np.array([0.78,0.70,0.64] if DUSK else [0.55,0.47,0.42],np.float32) * (0.6 + 0.4*tex)
# light the windows
glow = np.zeros((H, W), np.float32)
wins = [(88,507,118,544),(160,510,195,543),(226,512,252,545),(0,592,17,655),
        (143,601,188,658),(210,601,243,655),
        (482,483,494,498),(568,487,578,505),(626,492,636,510),
        (573,546,588,574),(607,547,615,572),(630,548,645,575),
        (565,607,590,627),(625,607,650,627),
        (714,557,728,580),(742,559,750,580),(760,560,770,580),
        (714,606,728,622),(815,563,822,580),(876,571,885,586),(905,571,911,585)]
fill = np.zeros((H, W), np.float32)
for i,(x0,y0,x1,y1) in enumerate(wins):
    k = 0.75 + 0.25*((i*37) % 7)/6           # vary brightness a little
    fill[y0:y1, x0:x1] = np.maximum(fill[y0:y1, x0:x1], k)
glow = cv2.GaussianBlur(fill, (0,0), 9)*1.4 + cv2.GaussianBlur(fill, (0,0), 28)*0.9
candle = np.array([0x6a,0xc4,0xe9],np.float32)/255  # #e9c46a
warm = np.array([0x8c,0xd9,0xff],np.float32)/255
glass = np.clip((205 - Lraw)/35, 0, 1)
fill = fill * glass
im = im*(1-frost[...,None]) + fcol*frost[...,None]
im = im*(1-roof_w[...,None]) + snow*roof_w[...,None]
im = im*(1-fill[...,None]*0.9) + warm*fill[...,None]*0.9
im = im + candle*glow[...,None]*0.55
# streetlamps
for (x,y,r) in [(322,526,60),(905,547,40),(995,557,36)]:
    g = np.zeros((H,W),np.float32); cv2.circle(g,(x,y),3,1.0,-1)
    g = cv2.GaussianBlur(g,(0,0),r/3)*r*0.9 + cv2.GaussianBlur(g,(0,0),3)*6
    im = im + candle*np.clip(g,0,1.2)[...,None]*0.6
# soft vignette
xx = np.linspace(-1,1,W)[None,:]; y2 = np.linspace(-1,1,H)[:,None]
v = 1 - (0.18 if DUSK else 0.35)*np.clip((xx**2 + y2**2)/2, 0, 1)
im *= v[...,None]
cv2.imwrite(out, np.clip(im*255,0,255).astype(np.uint8))
