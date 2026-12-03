# Cut a portrait photo on a plain (blue / single-colour) background into stickers with a thick white outline.
# usage: python3 -I cut_sticker.py photo.jpg out_dir [--cx 430 --cy 415 --rx 245 --ry 385 --neck 790]
#   head.png  : head + neck only, rounded neck cut (the main presenter sticker)
#   bust.png  : whole person
# The ellipse (cx, cy, rx, ry) and neck line are in photo pixels: adjust them so the ellipse holds the
# head and hair and its bottom sits just under the chin. Background keying assumes a blue backdrop
# (B well above R). For another colour, change bg_score.
import sys, argparse
from PIL import Image, ImageFilter
import numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("photo"); ap.add_argument("out")
ap.add_argument("--cx", type=float, default=430); ap.add_argument("--cy", type=float, default=415)
ap.add_argument("--rx", type=float, default=245); ap.add_argument("--ry", type=float, default=385)
ap.add_argument("--neck", type=float, default=790)
a = ap.parse_args()
im = Image.open(a.photo).convert("RGB"); px = np.asarray(im).astype(float)
R, G, B = px[..., 0], px[..., 1], px[..., 2]
bg_score = np.clip(((B - R) - 60) / 40, 0, 1) * np.clip((B - 150) / 40, 0, 1)
fg = 1 - bg_score
H, W = fg.shape; yy, xx = np.mgrid[0:H, 0:W]
def sticker(mask, name, border=16):
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    pad = border * 3
    big = Image.new("L", (W + 2 * pad, H + 2 * pad), 0); big.paste(m, (pad, pad))
    out = big.filter(ImageFilter.MaxFilter(border * 2 + 1)).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.GaussianBlur(1))
    canvas = Image.new("RGBA", big.size, (0, 0, 0, 0))
    canvas.paste(Image.new("RGBA", big.size, (255, 255, 255, 255)), (0, 0), out)
    ph = Image.new("RGBA", big.size, (0, 0, 0, 0)); ph.paste(im.convert("RGBA"), (pad, pad)); ph.putalpha(big)
    canvas = Image.alpha_composite(canvas, ph)
    canvas = canvas.crop(canvas.getbbox()); canvas.save(f"{a.out}/{name}"); print(name, canvas.size)
e = ((xx - a.cx) / a.rx) ** 2 + ((yy - a.cy) / a.ry) ** 2 <= 1
sticker(fg * e * (yy < a.neck), "head.png")
sticker(fg, "bust.png", border=14)
