import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = "/tmp/claude-0/-home-user-me/fbb62d1d-88c2-5a9b-a348-a19bc6d9f0de/scratchpad/hanuka/"
rgb = np.asarray(Image.open(D + "in/28.jpg").convert("RGB")).astype(np.float32)
a = np.asarray(Image.open(D + "cut_28.png").convert("RGBA"))[..., 3].astype(np.float32) / 255
H, W = a.shape
# far leg, traced by hand (the model dropped it)
leg = Image.new("L", (W, H), 0); d = ImageDraw.Draw(leg)
d.polygon([(569, 380), (718, 322), (717, 332), (713, 400), (703, 500), (699, 534), (569, 507)], fill=255)
leg = np.asarray(leg.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
a = np.maximum(a, leg)
# keep the model's outline along the seat's back edge (it follows the photo within ~1px up to x=640);
# past the back-right corner, trim the background smudge above the seat's far end edge
yy, xx = np.mgrid[0:H, 0:W]
end_y = 289 + (xx - 630) * (14 / 138)
a[(xx > 630) & (yy < end_y - 1)] = 0
a[:, 766:] = 0
# near leg floor contact: nothing below its bottom edge (162,820)->(366,941)
bot = 820 + (xx - 162) * (941 - 820) / (366 - 162)
a[(yy > bot + 2) & (xx > 140) & (xx < 380)] = 0
out = np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)
img = Image.fromarray(out, "RGBA")
bb = img.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
img = img.crop(bb); img.save(D + "bench_final.png"); print(bb, img.size)
bg = Image.new("RGBA", img.size, (233, 226, 210, 255)); bg.alpha_composite(img)
bg.convert("RGB").save(D + "bench_final_prev.jpg", quality=88)
