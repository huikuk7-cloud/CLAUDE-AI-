from PIL import Image, ImageDraw, ImageFilter
im = Image.open('face.webp').convert('RGBA'); W, H = im.size
S = 4
ov = Image.new('RGBA', (W*S, H*S), (0,0,0,0)); d = ImageDraw.Draw(ov)
def P(pts): return [(x*S, y*S) for x, y in pts]
def lens(cx, flip):
    # wayfarer-ish lens: flat top, rounded bottom, slightly tilted outer edge
    pts = []
    import math
    w, h = 76, 58
    for a in range(0, 181, 6):  # bottom curve
        t = math.radians(a)
        pts.append((cx + w*math.cos(t), 416 + h*math.sin(t)))
    top = [(cx - w - 4, 392), (cx + w + 2, 390)]
    if flip: top = [(cx - w - 2, 390), (cx + w + 4, 392)]
    return [top[1]] + pts[::-1][::-1] + [top[0]] if False else [top[0], top[1]] + [(cx + w, 416)] + pts + [(cx - w, 416)]
L = lens(340, False); R = lens(506, True)
for poly in (L, R):
    d.polygon(P(poly), fill=(12, 12, 16, 255), outline=(0, 0, 0, 255))
d.line(P([(262, 393), (584, 393)]), fill=(8, 8, 10, 255), width=14*S)        # thick top bar
d.line(P([(412, 404), (434, 404)]), fill=(8, 8, 10, 255), width=8*S)          # bridge
d.line(P([(264, 397), (230, 405)]), fill=(8, 8, 10, 255), width=9*S)          # temples
d.line(P([(582, 397), (620, 405)]), fill=(8, 8, 10, 255), width=9*S)
ov = ov.resize((W, H), Image.LANCZOS)
# glossy reflections
gl = Image.new('RGBA', (W, H), (0,0,0,0)); g = ImageDraw.Draw(gl)
for cx in (340, 506):
    g.polygon([(cx-50, 402), (cx-28, 402), (cx-58, 462), (cx-74, 456)], fill=(255,255,255,70))
    g.polygon([(cx-16, 402), (cx-6, 402), (cx-36, 468), (cx-44, 464)], fill=(255,255,255,40))
gl = gl.filter(ImageFilter.GaussianBlur(1.5))
# soft shadow under glasses on the face
sh = ov.split()[3].point(lambda v: int(v*0.45)).filter(ImageFilter.GaussianBlur(6))
shadow = Image.new('RGBA', (W, H), (0,0,0,0)); shadow.putalpha(sh)
out = Image.alpha_composite(im, Image.fromarray(__import__('numpy').roll(__import__('numpy').asarray(shadow), 6, axis=0)))
out = Image.alpha_composite(out, ov); out = Image.alpha_composite(out, gl)
out.convert('RGB').save('face_shades.png')
