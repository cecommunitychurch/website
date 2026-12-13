import sys, cv2, numpy as np
def lin(c):
    c = c/255.0
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def L(rgb): r,g,b = lin(np.asarray(rgb,np.float64)).T; return 0.2126*r+0.7152*g+0.0722*b
def ratio(a,b): hi,lo = max(a,b),min(a,b); return (hi+0.05)/(lo+0.05)
def hexrgb(h): return [int(h[i:i+2],16) for i in (1,3,5)]
def check(label, bgfile, box, fg, darktext=False):
    im = cv2.imread(bgfile)[...,::-1].reshape(-1,3) if False else cv2.imread(bgfile)[box[1]:box[3], box[0]:box[2], ::-1].reshape(-1,3)
    lum = L(im)
    worst = np.percentile(lum, 5 if darktext else 95)   # dark text: worry about the darkest bg; light text: the lightest
    med = np.median(lum)
    f = L(hexrgb(fg)) if isinstance(fg,str) else L(fg)
    print(f"{label:44s} worst {ratio(f,worst):5.1f}:1   typical {ratio(f,med):5.1f}:1")
check("Original: black 'Welcome' on washed photo", 'clean.png', (250,150,1190,580), '#111111', True)
# original logo grey: sample the darker logo pixels
o = cv2.imread(sys.argv[1])[700:790,1005:1415,::-1].reshape(-1,3); lum=L(o); grey = o[lum < np.percentile(lum,8)].mean(axis=0)
print("  original logo grey ≈ #%02x%02x%02x" % tuple(int(x) for x in grey))
check("Original: grey logo on grass", 'clean.png', (1005,700,1415,790), grey, True)
check("Dark: cream 'Welcome'", 'bg-dark.png', (230,150,1260,370), '#f3ead6')
check("Dark: gold 'Happy Christmas'", 'bg-dark.png', (570,400,900,450), '#e9c46a')
check("Dark: cream logo", 'bg-dark.png', (1020,690,1400,750), '#f3ead6')
check("Light: cream 'Welcome'", 'bg-dusk.png', (230,150,1260,370), '#f3ead6')
check("Light: gold 'Happy Christmas'", 'bg-dusk.png', (530,395,940,455), '#f6dc96')
check("Light: cream logo", 'bg-dusk.png', (1020,690,1400,750), '#f3ead6')
check("General: ink 'Welcome'", 'bg-general.png', (230,140,1260,370), '#111111', True)
check("General: ink logo wordmark", 'bg-general.png', (1020,690,1400,750), '#111111', True)
