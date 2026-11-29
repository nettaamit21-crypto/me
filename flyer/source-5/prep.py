import numpy as np, cv2
from PIL import Image, ImageFilter
H = "/tmp/claude-0/-home-user-me/fbb62d1d-88c2-5a9b-a348-a19bc6d9f0de/scratchpad/hanuka/"
rng = np.random.default_rng(7)
W2, H2 = 2264, 3200
# --- linen background, matched to the green flyer (mean ~242,229,213, std ~3.6)
base = np.array([242.0, 229.5, 213.5])
mott = cv2.GaussianBlur(rng.normal(0, 1, (H2, W2)).astype(np.float32), (0, 0), 60); mott *= 3.2 / mott.std()
rows = cv2.GaussianBlur(rng.normal(0, 1, (H2, 1)).astype(np.float32), (1, 0), 1.2); rows = np.repeat(rows, W2, 1)
cols = cv2.GaussianBlur(rng.normal(0, 1, (1, W2)).astype(np.float32), (0, 1), 1.2); cols = np.repeat(cols, H2, 0)
thread = (rows / rows.std() + cols / cols.std()) * 1.3
fine = rng.normal(0, 1.4, (H2, W2)).astype(np.float32)
lum = mott + thread + fine
bg = base[None, None, :] + lum[..., None] * np.array([1.0, 1.0, 1.05])[None, None, :]
Image.fromarray(bg.clip(0, 255).astype(np.uint8)).save(H + "web/bg.png")
# --- olive branch from the green flyer
g = np.asarray(Image.open("/home/user/me/flyer/source-4/green_base_v3.png").convert("RGB")).astype(np.float32)
x0, y0, x1, y1 = 370, 0, 760, 165
crop = g[y0:y1, x0:x1]
bgc = np.median(np.concatenate([crop[:8].reshape(-1, 3), crop[-8:].reshape(-1, 3)]), axis=0)
dist = np.linalg.norm(crop - bgc, axis=2)
alpha = np.clip((dist - 10) / 70, 0, 1)
ink = np.array([96, 100, 72], np.float32)
a3 = alpha[..., None]
col = np.where(a3 > 0.02, (crop - bgc * (1 - a3)) / np.maximum(a3, 0.02), ink)
col = np.clip(col, 0, 255)
o = np.dstack([col, alpha * 255]).astype(np.uint8)
oi = Image.fromarray(o, "RGBA"); oi = oi.crop(oi.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
oi.save(H + "web/olive.png"); print("olive", oi.size, bgc)
# --- cutouts: replace fringe colors with the nearest solid color
def decontam(src, dst):
    im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
    a = im[..., 3] / 255
    solid = (a >= 0.97).astype(np.uint8)
    dt, lab = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(solid)
    idx = np.zeros(lab.max() + 1, int); idx[lab[ys, xs]] = np.arange(len(ys))
    near = idx[lab]
    fill = im[ys[near], xs[near], :3]
    edge = (a > 0) & (a < 0.97)
    out = im.copy(); out[edge, :3] = fill[edge]
    Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA").save(dst)
decontam(H + "lamp_final.png", H + "web/lamp.png")
decontam(H + "bench_final.png", H + "web/bench.png")
# --- toy cars, portrait crop for the arch
c = Image.open("/home/user/me/images/catalog/1א - קהל רחב - מכוניות עץ.jpg").convert("RGB")
w, h = c.size; cw = int(h * 0.78)
c.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).save(H + "web/cars.jpg", quality=93)
print("ok")
