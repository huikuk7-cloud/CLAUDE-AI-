#!/usr/bin/env python3
"""Upscale an image 4x with Real-ESRGAN (spandrel + torch CPU).
Usage: upscale.py in.png out.png [--model x4plus|anime]
Weights download once to ~/.cache/realesrgan/. For video: extract frames with ffmpeg, upscale, re-encode (slow on CPU)."""
import argparse, os, urllib.request, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
URLS = {"x4plus": "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",
        "anime": "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth"}
p = argparse.ArgumentParser(); p.add_argument("inp"); p.add_argument("out")
p.add_argument("--model", default="x4plus", choices=URLS); p.add_argument("--tile", type=int, default=256); a = p.parse_args()
cache = os.path.expanduser("~/.cache/realesrgan"); os.makedirs(cache, exist_ok=True)
w = os.path.join(cache, os.path.basename(URLS[a.model]))
if not os.path.exists(w): urllib.request.urlretrieve(URLS[a.model], w)
m = ModelLoader().load_from_file(w).eval(); s = m.scale
img = np.asarray(Image.open(a.inp).convert("RGB")).astype(np.float32) / 255
x = torch.from_numpy(img).permute(2, 0, 1)[None]
_, _, H, W = x.shape; out = torch.zeros(1, 3, H * s, W * s); t, pad = a.tile, 16
with torch.inference_mode():
    for y0 in range(0, H, t):
        for x0 in range(0, W, t):
            ya, xa = max(y0 - pad, 0), max(x0 - pad, 0)
            yb, xb = min(y0 + t + pad, H), min(x0 + t + pad, W)
            o = m(x[:, :, ya:yb, xa:xb])
            ty, tx = min(t, H - y0), min(t, W - x0)
            out[:, :, y0*s:(y0+ty)*s, x0*s:(x0+tx)*s] = o[:, :, (y0-ya)*s:(y0-ya+ty)*s, (x0-xa)*s:(x0-xa+tx)*s]
Image.fromarray((out[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8)).save(a.out)
print(f"Saved {a.out} ({W*s}x{H*s})")
