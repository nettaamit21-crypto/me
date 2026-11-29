import numpy as np, cv2
from PIL import Image
H = "/tmp/claude-0/-home-user-me/fbb62d1d-88c2-5a9b-a348-a19bc6d9f0de/scratchpad/hanuka/"
rng = np.random.default_rng(11)
g = np.asarray(Image.open("/home/user/me/flyer/source-4/green_base_v3.png").convert("RGB")).astype(np.float32)
# --- linen: random-phase synthesis from a clean patch of the green flyer's paper
patch = g[1010:1280, 965:1125]
mean = patch.reshape(-1, 3).mean(0)
lum = patch.mean(2) - patch.mean(2).mean()
lum = lum - cv2.GaussianBlur(lum, (0, 0), 12)          # keep the weave, drop the stains
ph, pw = lum.shape
win = np.outer(np.hanning(ph), np.hanning(pw))
amp = np.fft.fftshift(np.abs(np.fft.fft2(lum * win)))
OH, OW = 1600, 1132
fy = np.fft.fftshift(np.fft.fftfreq(OH))[:, None]; fx = np.fft.fftshift(np.fft.fftfreq(OW))[None, :]
iy = (fy * ph + ph // 2).astype(np.float32); ix = (fx * pw + pw // 2).astype(np.float32)
iy = np.broadcast_to(iy, (OH, OW)).copy(); ix = np.broadcast_to(ix, (OH, OW)).copy()
A = cv2.remap(amp.astype(np.float32), ix, iy, cv2.INTER_LINEAR)
phase = np.exp(2j * np.pi * rng.random((OH, OW)))
tex = np.real(np.fft.ifft2(np.fft.ifftshift(A * phase)))
tex = tex / tex.std() * lum.std()
stain = cv2.GaussianBlur(rng.normal(0, 1, (OH, OW)).astype(np.float32), (0, 0), 45); stain = stain / stain.std() * 1.6
L = tex + stain
bg = mean[None, None, :] + L[..., None]
bg = Image.fromarray(bg.clip(0, 255).astype(np.uint8)).resize((2264, 3200), Image.LANCZOS)
bg.save(H + "web/bg.png"); print("tex std", float(tex.std()), "mean", mean)
# --- olive branch, stricter matte
x0, y0, x1, y1 = 370, 0, 760, 165
crop = g[y0:y1, x0:x1]
bgc = np.median(np.concatenate([crop[:8].reshape(-1, 3), crop[-8:].reshape(-1, 3)]), axis=0)
dist = np.linalg.norm(crop - bgc, axis=2)
alpha = np.clip((dist - 20) / 55, 0, 1)
a3 = alpha[..., None]
col = np.where(a3 > 0.03, (crop - bgc * (1 - a3)) / np.maximum(a3, 0.03), 0)
o = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8)
oi = Image.fromarray(o, "RGBA"); oi = oi.crop(oi.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox())
oi.save(H + "web/olive.png"); print("olive", oi.size)
# --- toy-car convoy, from the original green flyer's photo
og = Image.open("/home/user/me/flyer/source-4/original-green.webp").convert("RGB")
og.crop((352, 560, 768, 1060)).save(H + "web/cars.jpg", quality=94)
print("ok")
