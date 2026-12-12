import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
src, out = sys.argv[1], sys.argv[2]
out_girl = sys.argv[3] if len(sys.argv) > 3 else None
img = Image.open(src).convert('RGB'); W,H = img.size
a = np.array(img).astype(float)
R,G,B = a[...,0],a[...,1],a[...,2]
def poly(pts, blur=0):
    m = Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(pts, fill=255)
    if blur: m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.array(m)/255.
# --- hair: dark, desaturated pixels inside hair regions
hairc = ((R<115) & (G > R*0.28)).astype(float)
hairimg = Image.fromarray((hairc*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(9))
hair = np.array(hairimg)/255.
loose = poly([(560,165),(600,135),(575,250),(560,320),(553,345),(552,590),(430,600),(370,560),(390,430),(460,330),(520,250)], 6)
right = poly([(750,200),(772,205),(790,280),(785,360),(765,370),(752,300)], 6)
top = poly([(560,140),(620,95),(720,100),(770,180),(735,200),(640,170),(590,200)], 5)
yy = np.arange(H)[:,None]*np.ones((1,W)); xx = np.ones((H,1))*np.arange(W)[None,:]
# amplitude grows towards tips (lower / further left)
gl = np.clip((yy-200)/330,0,1)**1.2 * (0.55+0.45*np.clip((560-xx)/160,0,1))
gr = np.clip((yy-210)/150,0,1)*0.3
hw = np.clip(hair*(loose*gl + right*gr + top*0.06),0,1)
# --- girl silhouette (for depth parallax + rain exclusion)
girl = poly([(600,128),(700,120),(785,170),(800,330),(785,430),(795,560),(805,756),(520,756),(545,600),(430,600),(370,560),(400,420),(470,320),(540,230),(560,160)])
leftzone = poly([(300,400),(552,300),(552,700),(300,700)])
sky = ((R>120) & (G<R*0.35)).astype(float)
girlm = np.clip(girl*(1-sky*0.95),0,1)
girlm = girlm*(1-leftzone) + girlm*leftzone*hairc
girlm = np.array(Image.fromarray((girlm*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(3)))/255.
# --- outside (glass) region
glass = poly([(222,175),(1344,0),(1344,600),(1100,585),(800,575),(222,560)], 3)
outside = np.clip(glass*(1-girlm),0,1)
# depth for parallax: smooth silhouette (sharp depth edges would tear the image)
depth = poly([(600,128),(700,120),(785,170),(800,330),(785,430),(795,560),(805,756),(520,756),(545,600),(480,560),(470,420),(540,230),(560,160)])
depth = np.array(Image.fromarray((depth*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)))/255.
m = np.stack([hw,outside,depth],-1)
Image.fromarray((m*255).astype(np.uint8)).save(out)

# sharp girl matte (text goes behind her)
if out_girl:
    gm = np.clip(girl*(1-sky), 0, 1)
    gm = gm*(1-leftzone) + gm*leftzone*hairc
    # solid core (jacket stripes / red ribbon are sky-coloured but belong to her)
    core = poly([(562,365),(745,365),(772,450),(782,756),(562,756)])
    gm = np.maximum(gm, core)
    # fill enclosed holes: anything not connected to the border is her
    from PIL import ImageDraw as _D
    b = Image.fromarray(((gm > .5)*255).astype(np.uint8)).copy()
    _D.floodfill(b, (0, 0), 128)
    bb = np.array(b)
    gm = np.where(bb == 0, 1., gm)
    gimg = Image.fromarray((gm*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    gimg.save(out_girl)
