import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = "/tmp/claude-0/-home-user-me/fbb62d1d-88c2-5a9b-a348-a19bc6d9f0de/scratchpad/hanuka/"
rgb = np.asarray(Image.open(D + "in/lamp.png").convert("RGB")).astype(np.float32)
alpha = np.asarray(Image.open(D + "cut_lamp.png").convert("RGBA"))[..., 3].astype(np.float32) / 255
H, W = alpha.shape

keep = Image.new("L", (W, H), 0); d = ImageDraw.Draw(keep)
d.rectangle([360, 52, 800, 809], fill=255); d.rectangle([360, 788, 554, 812], fill=0)
P_low = [(740,795),(787,795),(785,830),(785,880),(800,915),(818,960),(840,1000),(858,1035),(885,1000),(925,940),
         (960,880),(990,820),(1000,790),(1005,752),(1050,752),(1050,790),(1035,840),(1005,900),(970,960),(935,1020),
         (905,1075),(900,1110),(903,1160),(903,1205),(950,1172),(1005,1130),(1022,1124),(1042,1135),(1036,1156),
         (975,1198),(930,1240),(915,1262),(950,1266),(978,1285),(983,1330),(979,1400),(962,1430),(900,1437),
         (830,1430),(788,1406),(784,1340),(797,1301),(845,1286),(868,1278),(866,1255),(860,1215),(852,1160),
         (845,1115),(835,1090),(815,1050),(795,1005),(780,960),(770,920),(760,880),(754,860),(752,840),(745,800)]
d.polygon(P_low, fill=255)
keep = np.asarray(keep.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
a = alpha * keep

# shorten the lampshade: drop a band of whole grid periods, joined along a minimum-error seam
cx0, cx1 = 556, 709
ybot = 812
o = 10
def seam_cost(ya, band):
    yb = ya + band
    A = rgb[ya-o:ya+o, cx0:cx1]; B = rgb[yb-o:yb+o, cx0:cx1]
    E = ((A - B) ** 2).sum(axis=2)
    R, C = E.shape
    M = E.copy(); back = np.zeros((R, C), int)
    for c in range(1, C):
        for r in range(R):
            lo, hi = max(0, r-1), min(R, r+2)
            k = np.argmin(M[lo:hi, c-1]) + lo
            M[r, c] = E[r, c] + M[k, c-1]; back[r, c] = k
    r = int(np.argmin(M[:, -1])); path = [r]
    for c in range(C-1, 0, -1):
        r = back[r, c]; path.append(r)
    path = path[::-1]
    return M[:, -1].min() / C, path
best = None
for band in (98, 112, 126):
    for ya in range(520, 640, 2):
        cost, path = seam_cost(ya, band)
        if best is None or cost < best[0]: best = (cost, ya, band, path)
cost, ya, band, path = best
yb = ya + band
print("band", ya, yb, band, round(cost, 1))
rgb2 = rgb.copy(); a2 = a.copy()
n = ybot - yb
for i, c in enumerate(range(cx0, cx1)):
    s = path[i]  # rows above ya-o+s come from the top part; from there on, from the bottom part
    t0 = ya - o + s
    src0 = yb - o + s
    m = ybot - src0
    rgb2[t0:t0+m, c] = rgb[src0:ybot, c]; a2[t0:t0+m, c] = a[src0:ybot, c]
    a2[t0+m:ybot+2, c] = 0
# soft edge at the column borders so the move doesn't leave hard lines
out = np.dstack([rgb2, a2*255]).clip(0, 255).astype(np.uint8)
img = Image.fromarray(out, "RGBA")
bb = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
img = img.crop(bb)
img.save(D + "lamp_final.png")
print("bbox", bb, img.size)
bg = Image.new("RGBA", img.size, (233, 226, 210, 255)); bg.alpha_composite(img)
bg.convert("RGB").save(D + "lamp_final_prev.jpg", quality=88)
