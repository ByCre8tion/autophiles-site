#!/usr/bin/env python3
"""Global film pass: applies one grain, one halation, one grade and one softness to the whole frame
so a placed product and its scene share a single negative. Usage: filmpass.py in.png out.jpg [strength 0..1]"""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
im = Image.open(src).convert('RGB')
W, H = im.size
rng = np.random.default_rng(7)

# 1 unify sharpness: a hair of blur, then mild unsharp so nothing is cleaner than anything else
im = im.filter(ImageFilter.GaussianBlur(0.6 * k))
im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=int(35 * k), threshold=3))

# 2 halation: warm bloom from the highlights
a = np.asarray(im).astype(np.float32) / 255.0
lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
hi = np.clip((lum - 0.72) / 0.28, 0, 1) ** 1.5
hi_img = Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(W, H) * 0.012))
hb = np.asarray(hi_img).astype(np.float32) / 255.0
a = a + np.stack([hb * 0.22, hb * 0.12, hb * 0.04], -1) * k

# 3 grade: lifted blacks, cyan shadows, amber highlights, gentle S
def curve(x, lift, gain):
    return np.clip(lift + x * (gain - lift), 0, 1)
shadow = np.clip(1 - lum, 0, 1)[..., None]
a = curve(a, 0.035 * k, 0.985)
a[..., 0] += -0.012 * k * shadow[..., 0] + 0.018 * k * (1 - shadow[..., 0])
a[..., 2] += 0.016 * k * shadow[..., 0] - 0.014 * k * (1 - shadow[..., 0])
a = np.clip(a, 0, 1)
a = a + (a - 0.5) * 0.06 * k  # contrast
a = np.clip(a, 0, 1)
# slight desaturation toward Kodak Gold
g = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
a = a * (1 - 0.10 * k) + g[..., None] * (0.10 * k)

# 4 vignette and uneven exposure
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = 1 - 0.18 * k * np.clip(r - 0.45, 0, 1) ** 1.6
a = a * vig[..., None]

# 5 grain: luma dominant, a little chroma, finer in highlights
gl = rng.normal(0, 1, (H, W)).astype(np.float32)
gc = rng.normal(0, 1, (H, W, 3)).astype(np.float32)
amt = (0.028 + 0.03 * (1 - lum)) * k
a = a + gl[..., None] * amt[..., None] + gc * amt[..., None] * 0.25
a = np.clip(a, 0, 1)
out = Image.fromarray((a * 255).astype(np.uint8))

# 6 tiny chromatic aberration at the edges
rch, gch, bch = out.split()
rch = rch.transform(out.size, Image.AFFINE, (1.0015, 0, -0.00075 * W, 0, 1.0015, -0.00075 * H), Image.BICUBIC)
bch = bch.transform(out.size, Image.AFFINE, (0.9985, 0, 0.00075 * W, 0, 0.9985, 0.00075 * H), Image.BICUBIC)
out = Image.merge('RGB', (rch, gch, bch))
out.save(dst, quality=94)
print('wrote', dst, out.size)
