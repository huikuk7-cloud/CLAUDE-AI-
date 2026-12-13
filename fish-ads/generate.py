import json, re, os, math
import os, shutil, colorsys
THEME = int(os.environ.get("THEME", "1"))
P = f"/home/user/CLAUDE-AI-/fish-ads/v{THEME}"
SRC = "/home/user/CLAUDE-AI-/fish-dominate-ad"
THEMES = {
 1: dict(name="neon", O="#0a0a24", bg="#140a33", bg2="#0f1c44", bg3="#1a0f40", dirty="#2b1f12", style="neon",
         open=("polygon(0% 0%, 0% 0%, -25% 100%, -25% 100%)", "polygon(0% 0%, 125% 0%, 100% 100%, -25% 100%)"),
         slit="inset(46% 16% 46% 16% round 18px)", slit_to="inset(0% 0% 0% 0% round 0px)", ticker=False),
 2: dict(name="pop", O="#000000", bg="#1e90ff", bg2="#2f7dff", bg3="#1a85f0", dirty="#8a6a1f", style="pop",
         open=("circle(0% at 50% 52%)", "circle(80% at 50% 52%)"),
         slit="circle(9% at 50% 52%)", slit_to="circle(80% at 50% 52%)", ticker=False),
 3: dict(name="scrapbook", O="#4a3320", bg="#f4e7c5", bg2="#efe0b5", bg3="#f1e2bd", dirty="#d3bd7e", style="sticker",
         open=("inset(44% 34% 44% 34% round 70px)", "inset(0% 0% 0% 0% round 0px)"),
         slit="inset(46% 16% 46% 16% round 60px)", slit_to="inset(0% 0% 0% 0% round 0px)", ticker=False),
 4: dict(name="sunshine", O="#0d3b66", bg="#7fdcff", bg2="#6fd2fb", bg3="#86e0ff", dirty="#c9b97a", style="card",
         open=("inset(44% 34% 44% 34% round 120px)", "inset(0% 0% 0% 0% round 0px)"),
         slit="inset(46% 16% 46% 16% round 90px)", slit_to="inset(0% 0% 0% 0% round 0px)", ticker=False),
 5: dict(name="news", O="#05070f", bg="#0c1226", bg2="#101a3a", bg3="#0e1630", dirty="#2a1214", style="news",
         open=("inset(0% 100% 0% 0%)", "inset(0% 0% 0% 0%)"),
         slit="inset(40% 0% 40% 0%)", slit_to="inset(0% 0% 0% 0%)", ticker=True),
}
T = THEMES[THEME]
O = T["O"]
for d in ("compositions", "assets/lib", "assets/audio"): os.makedirs(f"{P}/{d}", exist_ok=True)
shutil.copy(f"{SRC}/assets/lib/gsap.min.js", f"{P}/assets/lib/"); shutil.copy("/home/user/CLAUDE-AI-/fish-dominate-ad/assets/lib/h.js", f"{P}/assets/lib/h.js")
shutil.copy(f"{SRC}/assets/fish.png", f"{P}/assets/fish.png"); shutil.copy(f"{SRC}/hyperframes.json", f"{P}/hyperframes.json")
shutil.copy(f"/home/user/CLAUDE-AI-/fish-ads/_audio/voice_v{THEME}.wav", f"{P}/assets/audio/voice_tiktok.wav")
open(f"{P}/meta.json", "w").write(json.dumps({"id": f"ikan-v{THEME}-{T['name']}", "name": f"Ikan Dominate v{THEME} {T['name']}"}))

def _hex(c): c = c.lstrip("#"); c = c if len(c) == 6 else "".join(ch*2 for ch in c); return tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4))
def lum(c): r, g, b = _hex(c); return 0.299*r + 0.587*g + 0.114*b
def neon(c):
    r, g, b = _hex(c); h, l, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, max(l, .62), 1.0 if sat > .15 else 0)
    return "#%02x%02x%02x" % (int(r*255), int(g*255), int(b*255))
SW = 7
W = json.load(open(SRC + "/words.json")); del W[118]  # whisper heard an extra "yang"
SCRIPT = ("Hoi, berhenti. Berhenti tuang. Tiap minggu kau curah air sampai macam air terjun. Dua baldi masuk, aku dah pening. "
 "Tapi air ni tetap berbau. Penat betul aku tahan. Cuba tengok bawah tu. Sisa makanan dengan najis aku terperap dalam pasir. "
 "Air baru tukar, dua hari dah keruh balik. Kau angkat baldi sampai sakit pinggang. Tapi langsung tak selesai. Letak baldi tu. "
 "Pakai Dominate, bakteria pekat buatan makmal. Setitik untuk 100 liter. Seminggu sekali je. Dia duduk dalam pasir, makan habis semua kotoran tu. "
 "Hah, nampak tak? Ammonia turun, nitrat turun, air jernih tahan lama. Tak payah kerap salin air lagi. Warna merah aku naik balik, kau pun boleh rehat. "
 "Huh, harga aku bukan murah macam kacang. Bil air kau pun berjalan. Benda ni setitik untuk 100 liter seminggu. Sebotol tahan lama. Memang jimat. "
 "Tekan bakul kuning. Jangan tunggu lama.").split()
print("script tokens", len(SCRIPT), "whisper", len(W))
assert len(SCRIPT) == len(W)
WORDS = [(SCRIPT[i], W[i][1], W[i][2]) for i in range(len(W))]
DUR = 54.0

# ---------- props (each returns a positioned inline <svg>) ----------
def svg(id, x, y, w, h, vb, inner, cls="clip-no"):
    return (f'<svg id="{id}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:visible" '
            f'viewBox="{vb}" fill="none" stroke-linejoin="round" stroke-linecap="round">{inner}</svg>')

def st(sw=SW): return f'stroke="{O}" stroke-width="{sw}"'

def bucket(id, x, y, w, color="#8fd3ff"):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<path d="M30 60 L170 60 L152 175 Q150 186 140 186 L60 186 Q50 186 48 175 Z" fill="{color}" {st()}/>'
      f'<path d="M38 100 L162 100" stroke="#4aa3e8" stroke-width="12"/>'
      f'<ellipse cx="100" cy="60" rx="70" ry="13" fill="#d9f2ff" {st()}/>'
      f'<path d="M34 62 Q100 -34 166 62" {st()} />')

def poop(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<path d="M100 22 Q124 24 120 52 Q154 54 152 86 Q188 92 186 134 Q184 180 100 180 Q16 180 14 134 Q12 92 48 86 Q46 54 80 52 Q76 24 100 22Z" fill="#8b5a2b" {st()}/>'
      f'<path d="M62 100 Q80 90 92 100" stroke="#b07a42" stroke-width="9"/>'
      f'<circle cx="74" cy="128" r="14" fill="#fff" {st(5)}/><circle cx="126" cy="128" r="14" fill="#fff" {st(5)}/>'
      f'<circle cx="77" cy="130" r="7" fill="{O}"/><circle cx="123" cy="130" r="7" fill="{O}"/>'
      f'<path d="M80 154 Q100 170 120 154" {st(5)}/>')

def pellets(id, x, y, w):
    dots = [(40,100,"#e8a33d"),(90,70,"#7cc24a"),(140,110,"#e8a33d"),(70,150,"#d9622b"),(120,160,"#7cc24a"),(160,60,"#d9622b"),(30,40,"#7cc24a")]
    inner = "".join(f'<circle cx="{a}" cy="{b}" r="20" fill="{c}" {st(5)}/>' for a,b,c in dots)
    return svg(id, x, y, w, w, "0 0 200 200", inner)

def stink(id, x, y, w, color="#7fd13b"):
    p = "".join(f'<path d="M{20+i*55} 180 q-20 -30 0 -60 q20 -30 0 -60 q-14 -20 0 -40" stroke="{color}" stroke-width="12"/>' for i in range(3))
    return svg(id, x, y, w, w, "0 0 200 200", p)

def stopsign(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<polygon points="62,8 138,8 192,62 192,138 138,192 62,192 8,138 8,62" fill="#e53935" {st(8)}/>'
      f'<polygon points="70,24 130,24 176,70 176,130 130,176 70,176 24,130 24,70" fill="none" stroke="#fff" stroke-width="6"/>'
      f'<text x="100" y="118" text-anchor="middle" font-family="Archivo Black" font-size="52" fill="#fff" stroke="{O}" stroke-width="2">STOP</text>')

def spiral(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      '<path d="M100 100 m0 0 q8 -8 16 0 q10 14 -4 26 q-22 14 -40 -6 q-18 -30 10 -52 q38 -22 66 10 q26 44 -14 78" stroke="#ffd54f" stroke-width="12"/>')

def sweat(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M100 20 Q150 100 140 140 Q130 186 100 186 Q70 186 60 140 Q50 100 100 20Z" fill="#8fd3ff" {st(6)}/><path d="M80 130 Q82 150 96 156" stroke="#fff" stroke-width="8"/>')

def bottle(id, x, y, w):
    h = w * 1.5
    return svg(id, x, y, w, h, "0 0 200 300",
      f'<path d="M92 4 Q100 -10 108 4 L112 40 L88 40 Z" fill="#222" {st(5)}/>'
      f'<rect x="76" y="40" width="48" height="26" rx="6" fill="#ffd21f" {st(6)}/>'
      f'<path d="M62 72 Q62 66 76 66 L124 66 Q138 66 138 72 L172 120 L172 270 Q172 292 150 292 L50 292 Q28 292 28 270 L28 120 Z" fill="#2e9e4f" {st(7)}/>'
      f'<rect x="38" y="150" width="124" height="110" rx="10" fill="#fff8dc" {st(5)}/>'
      f'<text x="100" y="188" text-anchor="middle" font-family="Archivo Black" font-size="21" fill="{O}">DOMINATE</text>'
      f'<text x="100" y="212" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="12" fill="#2e7d32">BAKTERIA PEKAT</text>'
      f'<circle cx="74" cy="238" r="8" fill="#7cc24a"/><circle cx="100" cy="242" r="8" fill="#7cc24a"/><circle cx="126" cy="238" r="8" fill="#7cc24a"/>'
      f'<path d="M50 90 L50 130" stroke="#8ef2ac" stroke-width="9"/>')

def drop(id, x, y, w, color="#7fe0ff"):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M100 16 Q158 100 148 134 Q140 184 100 184 Q60 184 52 134 Q42 100 100 16Z" fill="{color}" {st(7)}/><path d="M78 130 Q80 156 98 162" stroke="#fff" stroke-width="9"/>')

def bacteria(id, x, y, w, color="#7cc24a"):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<rect x="20" y="52" width="160" height="96" rx="48" fill="{color}" {st()}/>'
      f'<circle cx="74" cy="96" r="13" fill="#fff" {st(5)}/><circle cx="126" cy="96" r="13" fill="#fff" {st(5)}/>'
      f'<circle cx="77" cy="98" r="6" fill="{O}"/><circle cx="123" cy="98" r="6" fill="{O}"/>'
      f'<path d="M78 120 Q100 142 122 120 Z" fill="#7a1f2e" {st(5)}/>'
      f'<path d="M50 52 L38 28 M150 52 L162 28" {st(6)}/>')

def calendar(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<rect x="20" y="30" width="160" height="150" rx="16" fill="#fff" {st()}/>'
      f'<path d="M20 46 Q20 30 36 30 L164 30 Q180 30 180 46 L180 78 L20 78 Z" fill="#e53935" {st()}/>'
      f'<path d="M64 14 L64 44 M136 14 L136 44" {st(9)}/>'
      f'<text x="100" y="150" text-anchor="middle" font-family="Archivo Black" font-size="62" fill="{O}">1×</text>'
      f'<text x="100" y="68" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="24" fill="#fff">MINGGU</text>')

def person(id, x, y, w):
    def limb(d, c): return f'<path d="{d}" stroke="{O}" stroke-width="22"/><path d="{d}" stroke="{c}" stroke-width="10"/>'
    return svg(id, x, y, w, w, "0 0 200 220",
      limb("M120 120 L108 196", "#ffd54f") + limb("M120 120 L156 196", "#ffd54f") +
      limb("M82 74 L126 122", "#ffd54f") + limb("M96 96 L66 150", "#f2b88c") +
      f'<circle cx="68" cy="52" r="24" fill="#f2b88c" {st(6)}/><path d="M56 56 Q66 64 78 54" {st(5)}/>'
      f'<g transform="translate(18 138) scale(.42)"><path d="M30 60 L170 60 L152 175 Q150 186 140 186 L60 186 Q50 186 48 175 Z" fill="#8fd3ff" {st(14)}/><path d="M34 62 Q100 -34 166 62" {st(14)}/></g>'
      f'<path d="M150 70 L136 90 L152 92 L138 114" stroke="#e53935" stroke-width="9"/><path d="M170 96 L186 88 M172 112 L190 114" stroke="#e53935" stroke-width="8"/>')

def xmark(id, x, y, w, color="#e53935"):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M30 30 L170 170 M170 30 L30 170" stroke="{O}" stroke-width="40"/><path d="M30 30 L170 170 M170 30 L30 170" stroke="{color}" stroke-width="26"/>')

def sparkle(id, x, y, w, color="#fff3a0"):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M100 8 Q108 92 192 100 Q108 108 100 192 Q92 108 8 100 Q92 92 100 8Z" fill="{color}" {st(6)}/>')

def peanut(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<ellipse cx="68" cy="116" rx="50" ry="44" stroke="{O}" stroke-width="16" fill="{O}"/><ellipse cx="132" cy="84" rx="54" ry="44" stroke="{O}" stroke-width="16" fill="{O}" transform="rotate(-24 132 84)"/>'
      f'<ellipse cx="68" cy="116" rx="50" ry="44" fill="#e0b46a"/><ellipse cx="132" cy="84" rx="54" ry="44" fill="#e0b46a" transform="rotate(-24 132 84)"/>'
      f'<path d="M96 78 Q108 100 96 130" stroke="#b98a3e" stroke-width="7"/>'
      f'<circle cx="56" cy="108" r="4" fill="#b98a3e"/><circle cx="78" cy="132" r="4" fill="#b98a3e"/><circle cx="130" cy="72" r="4" fill="#b98a3e"/><circle cx="152" cy="94" r="4" fill="#b98a3e"/>')

def coin(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200", f'<circle cx="100" cy="100" r="82" fill="#ffd21f" {st()}/><circle cx="100" cy="100" r="60" fill="none" stroke="#e0a800" stroke-width="8"/><text x="100" y="118" text-anchor="middle" font-family="Archivo Black" font-size="48" fill="#b57e00">RM</text>')

def bill(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<path d="M40 14 L160 14 L160 186 L140 174 L120 186 L100 174 L80 186 L60 174 L40 186 Z" fill="#fff" {st()}/>'
      f'<text x="100" y="52" text-anchor="middle" font-family="Archivo Black" font-size="22" fill="{O}">BIL AIR</text>'
      f'<path d="M58 70 L142 70 M58 94 L142 94 M58 118 L110 118" stroke="#9aa3c7" stroke-width="8"/>'
      f'<path d="M64 160 L100 130 L120 148 L146 120" stroke="#e53935" stroke-width="11"/><path d="M130 118 L148 118 L148 136" stroke="#e53935" stroke-width="11"/>')

def mug(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<path d="M34 70 L150 70 L142 160 Q140 176 124 176 L60 176 Q44 176 42 160 Z" fill="#fff" {st()}/>'
      f'<path d="M150 90 Q184 90 180 120 Q176 146 144 144" {st(9)}/>'
      f'<path d="M62 20 q-14 14 0 28 M92 14 q-14 14 0 28 M122 20 q-14 14 0 28" stroke="#cfd6ff" stroke-width="9"/>')

def basket(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200",
      f'<path d="M50 80 Q100 -10 150 80" {st(10)}/>'
      f'<path d="M14 80 L186 80 L164 176 Q161 186 150 186 L50 186 Q39 186 36 176 Z" fill="#ffd21f" {st(8)}/>'
      f'<path d="M70 96 L76 176 M100 96 L100 176 M130 96 L124 176 M24 122 L176 122 M30 150 L170 150" stroke="#c99a00" stroke-width="7"/>')

def arrow_down(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M70 10 L130 10 L130 90 L170 90 L100 190 L30 90 L70 90 Z" fill="#fff" {st(8)}/>')

FONT = {"neon": "Outfit", "pop": "Archivo Black", "sticker": "Nunito", "card": "Outfit", "news": "Oswald"}
WEIGHT = {"neon": 800, "pop": 400, "sticker": 900, "card": 800, "news": 700}
def boxcss(bg, fg, rot):
    sty = T["style"]
    if sty == "neon":
        nc = neon(bg)
        return f"background:#0a0820;color:{nc};border:5px solid {nc};border-radius:20px;box-shadow:0 0 18px {nc},inset 0 0 14px {nc}55;text-shadow:0 0 10px {nc};rotate:{rot}deg;"
    if sty == "pop":
        return f"background:{bg};color:{fg};border:9px solid #000;border-radius:6px;box-shadow:12px 12px 0 #000;transform:skewX(-6deg);rotate:{rot*1.5}deg;"
    if sty == "sticker":
        fg2 = "#3a2a1a" if lum(bg) > .5 else "#ffffff"
        return f"background:{bg};color:{fg2};border:10px solid #fff;border-radius:20px;box-shadow:0 7px 0 rgba(60,40,20,.25),0 0 0 2px rgba(74,51,32,.4);rotate:{rot}deg;position:relative;"
    if sty == "card":
        return f"background:#fff;color:#0d3b66;border-left:18px solid {bg};border-radius:26px;box-shadow:0 12px 26px rgba(8,70,130,.32);rotate:{rot*0.4}deg;"
    return f"background:{bg};color:{fg};border-left:16px solid #ff2d2d;border-radius:2px;box-shadow:0 7px 0 rgba(0,0,0,.5);text-transform:uppercase;letter-spacing:.05em;"
TAPE = '<div style="position:absolute;left:50%;top:-30px;width:96px;height:28px;margin-left:-48px;background:rgba(255,214,90,.88);rotate:-4deg"></div>'

def chip(id, text, x, y, w, size=64, fg="#14163a", bg="#ffd21f", rot=0):
    sty = T["style"]; sz = int(size * (1.1 if sty == "news" else 1.0))
    tape = TAPE if sty == "sticker" else ""
    return (f'<div id="{id}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px">'
            f'<div style="text-align:center;font-family:\'{FONT[sty]}\';font-weight:{WEIGHT[sty]};font-size:{sz}px;line-height:1.05;padding:12px 10px 6px;white-space:nowrap;{boxcss(bg, fg, rot)}">{tape}{text}</div></div>')

def stat(id, big, small, x, y, w, bg="#ffd21f", fg="#14163a", bigsize=96, smallsize=30, rot=0):
    sty = T["style"]; tape = TAPE if sty == "sticker" else ""
    return (f'<div id="{id}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px"><div style="text-align:center;padding:8px 14px 12px;white-space:nowrap;{boxcss(bg, fg, rot)}">{tape}'
            f'<div style="font-family:\'{FONT[sty]}\';font-weight:{WEIGHT[sty]};font-size:{bigsize}px;line-height:1.0">{big}</div>'
            f'<div style="font-family:Poppins;font-weight:800;font-size:{smallsize}px;line-height:1.1;letter-spacing:.02em">{small}</div></div></div>')

def tick(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200", f'<circle cx="100" cy="100" r="86" fill="#2fbf5b" {st()}/><path d="M56 104 L90 136 L146 70" stroke="#fff" stroke-width="22"/>')

def arrow_right(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M10 70 L110 70 L110 30 L190 100 L110 170 L110 130 L10 130 Z" fill="#ffd21f" {st(8)}/>')

def arrow_dn_green(id, x, y, w):
    return svg(id, x, y, w, w, "0 0 200 200", f'<path d="M70 10 L130 10 L130 90 L170 90 L100 190 L30 90 L70 90 Z" fill="#2fbf5b" {st(8)}/>')


YEL = "#feba0c"; INK = "#111"
def _spiral(cx, cy, r, turns=2.4):
    pts = []
    n = 40
    for k in range(n + 1):
        th = turns * 2 * math.pi * k / n
        rr = r * k / n
        pts.append(f"{cx + rr * math.cos(th):.1f},{cy + rr * math.sin(th):.1f}")
    return '<polyline points="' + " ".join(pts) + f'" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>'

def _patches():
    return (f'<ellipse cx="87" cy="157" rx="27" ry="15" fill="{YEL}"/><ellipse cx="226" cy="175" rx="27" ry="17" fill="{YEL}"/>'
            f'<ellipse cx="120" cy="327" rx="57" ry="43" fill="{YEL}"/>')
def _blush(c="#ff5a4a"):
    return f'<ellipse cx="33" cy="285" rx="20" ry="15" fill="{c}" opacity=".9"/><ellipse cx="221" cy="322" rx="26" ry="16" fill="{c}" opacity=".9"/>'
def _lids(kind):
    if kind == "angry":
        return (f'<polygon points="30,150 115,150 115,226 30,185" fill="{YEL}"/><polygon points="158,150 262,150 262,198 158,232" fill="{YEL}"/>'
                f'<path d="M28 184 L113 227 M156 233 L262 196" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>')
    if kind == "sad":
        return (f'<polygon points="30,150 115,150 115,190 30,222" fill="{YEL}"/><polygon points="158,150 262,150 262,246 158,214" fill="{YEL}"/>'
                f'<path d="M28 222 L112 190 M156 214 L262 246" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M42 176 L102 150 M166 172 L240 196" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>')
    if kind == "tired":
        return (f'<polygon points="30,150 115,150 115,236 30,236" fill="{YEL}"/><polygon points="158,150 262,150 262,258 158,258" fill="{YEL}"/>'
                f'<path d="M28 236 L113 236 M156 258 L262 258" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M44 292 Q70 300 98 292 M178 316 Q208 326 238 316" stroke="#c98a00" stroke-width="6" fill="none" stroke-linecap="round"/>')
def face_groups(id):
    g = {}
    g["shout"] = (_patches() + _blush() + _lids("angry") +
        f'<ellipse cx="120" cy="333" rx="42" ry="35" fill="#6b0f1a" stroke="{INK}" stroke-width="9"/>'
        f'<path d="M86 313 L154 313 L148 327 L92 327 Z" fill="#fff"/><ellipse cx="120" cy="352" rx="24" ry="12" fill="#f06a82"/>')
    g["angry"] = (_patches() + _blush() + _lids("angry") +
        f'<path d="M88 348 Q120 310 152 348" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>'
        f'<path d="M104 332 L110 342 L118 330 L126 342 L134 332" stroke="#fff" stroke-width="5" fill="none" stroke-linejoin="round"/>')
    g["tired"] = (_patches() + _lids("tired") +
        f'<path d="M92 342 Q106 332 120 342 T148 342" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round"/>')
    g["sad"] = (_patches() + _lids("sad") +
        f'<path d="M92 350 Q122 316 152 350" stroke="{INK}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    g["cry"] = (_patches() + _lids("sad") +
        f'<path d="M88 352 Q120 312 152 352" stroke="{INK}" stroke-width="9" fill="none" stroke-linecap="round"/>'
        f'<path id="{id}-t1" d="M62 282 Q74 304 62 318 Q50 304 62 282Z" fill="#7fe0ff" stroke="{INK}" stroke-width="4"/>'
        f'<path id="{id}-t2" d="M204 306 Q216 328 204 342 Q192 328 204 306Z" fill="#7fe0ff" stroke="{INK}" stroke-width="4"/>')
    g["dizzy"] = (_patches() +
        f'<ellipse cx="70" cy="236" rx="36" ry="46" fill="#fff" stroke="{INK}" stroke-width="7"/><ellipse cx="207" cy="256" rx="42" ry="50" fill="#fff" stroke="{INK}" stroke-width="7"/>'
        + _spiral(70, 236, 26) + _spiral(207, 256, 32) +
        f'<ellipse cx="120" cy="338" rx="15" ry="20" fill="#6b0f1a" stroke="{INK}" stroke-width="7"/>')
    return g

def fish(id, x=310, y=800, w=460, flip=False):
    h = int(w * 485 / 594)
    groups = "".join(f'<g id="{id}-e-{k}" style="opacity:0;visibility:hidden">{v}</g>' for k, v in face_groups(id).items())
    mask = "-webkit-mask-image:url(assets/fish.png);mask-image:url(assets/fish.png);-webkit-mask-size:100% 100%;mask-size:100% 100%;"
    mark = (f'<svg id="{id}-mk" viewBox="0 0 594 485" style="position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;opacity:0;visibility:hidden" fill="none" stroke-linecap="round">'
            f'<g transform="translate(250 30) scale(1.3)"><path d="M0 20 Q22 20 22 0 M44 0 Q44 22 66 22 M66 44 Q44 44 44 66 M22 66 Q22 44 0 44" stroke="#e53935" stroke-width="11"/></g></svg>')
    return (f'<div id="{id}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<img src="assets/fish.png" style="position:absolute;left:0;top:0;width:100%;height:100%" />'
            f'<svg viewBox="0 0 594 485" style="position:absolute;left:0;top:0;width:100%;height:100%;{mask}" fill="none" stroke-linejoin="round">{groups}</svg>'
            f'{mark}</div>')

# expression schedule (absolute seconds); happy = original face
EXPR = [(0.0, "shout"), (2.3, "angry"), (6.7, "dizzy"), (7.5, "angry"), (9.1, "tired"), (11.0, "sad"), (18.3, "cry"),
        (20.1, "angry"), (23.0, "happy"), (41.7, "angry"), (44.2, "sad"), (45.8, "happy")]
EXN = ["shout", "angry", "dizzy", "tired", "sad", "cry"]
def expr_js(n, a, end):
    cur = "happy"
    for t, e in EXPR:
        if t <= a + 1e-6: cur = e
    out = []
    def setx(t, name):
        for e in EXN:
            out.append(f'tl.set("#s{n}-fish-e-{e}", {{autoAlpha:{1 if e == name else 0}}}, {max(t,0):.2f});')
        out.append(f'tl.set("#s{n}-fish-mk", {{autoAlpha:{1 if name in ("angry","shout") else 0}}}, {max(t,0):.2f});')
        if name in ("angry", "shout"):
            out.append(f'tl.fromTo("#s{n}-fish-mk", {{scale:.4, transformOrigin:"60% 20%"}}, {{scale:1, duration:.25, ease:"back.out(3)", transformOrigin:"60% 20%"}}, {max(t,0):.2f});')
    setx(0, cur)
    for t, e in EXPR:
        if a + 1e-6 < t < end: setx(round(t - a, 2), e)
    # tears fall while crying
    for t, e in EXPR:
        pass
    if any(e == "cry" and a - 1 < t < end for t, e in EXPR) or cur == "cry":
        st_ = max(0, round(18.3 - a, 2)); en = min(round(end - a, 2), round(20.1 - a, 2))
        if en > st_:
            for k in ("t1", "t2"):
                out.append(f'tl.fromTo("#s{n}-fish-{k}", {{y:0, autoAlpha:1}}, {{y:46, autoAlpha:0, duration:.7, ease:"power1.in", repeat:{max(0,int((en-st_)/0.8))}, repeatDelay:.1}}, {st_});')
    return "\n      ".join(out)

# ---------- scene scaffold ----------
DECOR = ('<div style="position:absolute;left:0;right:0;top:1290px;bottom:0;background:linear-gradient(rgba(0,0,0,0),rgba(6,10,40,.45))"></div>'
  '<svg style="position:absolute;left:0;top:1560px;width:1080px;height:360px;overflow:visible" viewBox="0 0 1080 360" fill="none" stroke-linejoin="round" stroke-linecap="round">'
  '<path d="M0 120 Q90 70 190 110 Q300 160 400 100 Q520 40 640 110 Q760 170 880 100 Q980 60 1080 110 L1080 360 L0 360Z" fill="#d8b377" stroke="#14163a" stroke-width="8"/>'
  '<path d="M60 150 q8 -10 18 0 M300 190 q8 -10 18 0 M560 160 q8 -10 18 0 M820 200 q8 -10 18 0 M980 150 q8 -10 18 0" stroke="#b58f55" stroke-width="7"/>'
  '<circle cx="220" cy="240" r="16" fill="#c79f62" stroke="#14163a" stroke-width="5"/><circle cx="700" cy="260" r="20" fill="#c79f62" stroke="#14163a" stroke-width="5"/><circle cx="470" cy="290" r="14" fill="#c79f62" stroke="#14163a" stroke-width="5"/>'
  '<path d="M80 130 Q50 60 90 0 Q120 -50 90 -110" stroke="#14163a" stroke-width="30"/><path d="M80 130 Q50 60 90 0 Q120 -50 90 -110" stroke="#46c26b" stroke-width="16"/>'
  '<path d="M130 120 Q160 50 130 -20" stroke="#14163a" stroke-width="30"/><path d="M130 120 Q160 50 130 -20" stroke="#2fa55a" stroke-width="16"/>'
  '<path d="M980 120 Q1010 40 970 -30 Q950 -80 975 -130" stroke="#14163a" stroke-width="30"/><path d="M980 120 Q1010 40 970 -30 Q950 -80 975 -130" stroke="#46c26b" stroke-width="16"/>'
  '</svg>'
  '<svg style="position:absolute;left:0;top:1300px;width:1080px;height:300px" viewBox="0 0 1080 300" fill="none">'
  '<circle cx="200" cy="260" r="16" stroke="#cfeeff" stroke-width="6"/><circle cx="250" cy="200" r="10" stroke="#cfeeff" stroke-width="5"/><circle cx="860" cy="240" r="18" stroke="#cfeeff" stroke-width="6"/><circle cx="800" cy="150" r="10" stroke="#cfeeff" stroke-width="5"/><circle cx="540" cy="270" r="12" stroke="#cfeeff" stroke-width="5"/></svg>')

def words_in(a, b):
    return [round(s, 2) for _, s, e in WORDS if a - 0.02 <= s < b]

SEA = DECOR
def decor_html(n):
    sty = T["style"]
    if sty == "neon":
        xs = "".join(f'<line x1="540" y1="0" x2="{x}" y2="520" />' for x in range(-500, 1600, 150))
        hs = "".join(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" />' for y in (0, 18, 46, 92, 160, 250, 372, 520))
        return ('<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 54%,rgba(0,220,255,.30),rgba(0,0,0,0) 52%),radial-gradient(circle at 85% 12%,rgba(255,60,200,.28),rgba(0,0,0,0) 40%),radial-gradient(circle at 10% 72%,rgba(120,60,255,.25),rgba(0,0,0,0) 45%)"></div>'
                f'<svg style="position:absolute;left:0;top:1400px;width:1080px;height:520px" viewBox="0 0 1080 520" fill="none" stroke="#26e6ff" stroke-width="3" opacity=".6">{xs}{hs}</svg>'
                '<div style="position:absolute;left:0;right:0;top:1396px;height:8px;background:linear-gradient(90deg,#ff3cc8,#26e6ff);box-shadow:0 0 24px #ff3cc8"></div>')
    if sty == "pop":
        return ('<div style="position:absolute;inset:0;background:repeating-conic-gradient(from 0deg at 50% 52%,rgba(255,255,255,.17) 0deg 7deg,rgba(255,255,255,0) 7deg 14deg)"></div>'
                '<div style="position:absolute;inset:0;background-image:radial-gradient(circle,rgba(0,0,0,.20) 3.5px,transparent 4px);background-size:28px 28px"></div>'
                '<svg style="position:absolute;left:0;top:1560px;width:1080px;height:360px" viewBox="0 0 1080 360"><polygon points="0,120 90,60 180,120 270,60 360,120 450,60 540,120 630,60 720,120 810,60 900,120 990,60 1080,120 1080,360 0,360" fill="#ffd21f" stroke="#000" stroke-width="10" stroke-linejoin="round"/></svg>')
    if sty == "sticker":
        dood = ('<svg style="position:absolute;left:0;top:1520px;width:1080px;height:400px" viewBox="0 0 1080 400" fill="none" stroke="#4a3320" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity=".85">'
                '<path d="M60 120 q40 -40 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0"/>'
                '<path d="M180 250 l14 -34 l14 34 l-36 -22 l44 0 z" fill="#ffd21f"/><path d="M820 260 l12 -30 l12 30 l-32 -19 l40 0 z" fill="#ff8a8a"/>'
                '<circle cx="520" cy="270" r="26" fill="#9fe3ff"/><circle cx="600" cy="320" r="14" fill="#9fe3ff"/><circle cx="440" cy="330" r="10" fill="#9fe3ff"/>'
                '<path d="M900 200 q30 -60 60 0 q-30 40 -60 0z" fill="#ffb74d"/></svg>')
        tapes = ('<div style="position:absolute;left:-30px;top:272px;width:200px;height:44px;background:rgba(255,138,138,.75);rotate:-36deg"></div>'
                 '<div style="position:absolute;right:-40px;top:268px;width:200px;height:44px;background:rgba(120,210,200,.75);rotate:34deg"></div>')
        return ('<div style="position:absolute;inset:0;background:repeating-linear-gradient(to bottom,transparent 0 53px,rgba(120,160,220,.40) 53px 55px)"></div>'
                '<div style="position:absolute;left:96px;top:0;width:3px;height:1920px;background:rgba(229,115,115,.65)"></div>' + dood + tapes)
    if sty == "card":
        sea = SEA.replace("#d8b377", "#f6e0aa").replace("rgba(6,10,40,.45)", "rgba(0,90,160,.30)").replace("#b58f55", "#e3c57f").replace("#c79f62", "#ecd08c")
        return ('<div style="position:absolute;inset:0;background:repeating-conic-gradient(from -40deg at 50% -4%,rgba(255,255,255,.30) 0deg 7deg,rgba(255,255,255,0) 7deg 14deg)"></div>'
                '<div style="position:absolute;inset:0;background:linear-gradient(rgba(255,255,255,.22),rgba(0,110,190,.30))"></div>'
                '<div style="position:absolute;left:760px;top:300px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle,rgba(255,244,160,.9),rgba(255,244,160,0) 68%)"></div>' + sea)
    # news
    return ('<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 50%,rgba(0,0,0,0) 40%,rgba(0,0,0,.55) 100%)"></div>'
            '<div style="position:absolute;inset:0;background-image:linear-gradient(rgba(80,120,255,.10) 1px,transparent 1px),linear-gradient(90deg,rgba(80,120,255,.10) 1px,transparent 1px);background-size:90px 90px"></div>'
            '<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.04) 0 2px,transparent 2px 4px)"></div>')

HEAD = {1: "BERHENTI TUANG AIR", 2: "2 BALDI · TETAP BERBAU", 3: "NAJIS + SISA TERPERAP DALAM PASIR", 4: "AIR BARU · 2 HARI KERUH BALIK",
        5: "DOMINATE · SETITIK / 100 L", 6: "BAKTERIA MAKAN HABIS KOTORAN", 7: "AMMONIA ↓ NITRAT ↓ AIR JERNIH", 8: "WARNA MERAH IKAN NAIK BALIK", 9: "SEBOTOL TAHAN LAMA · JIMAT"}
TAG = {1: "AMARAN", 2: "AMARAN", 3: "AMARAN", 4: "AMARAN", 5: "SOLUSI", 6: "SOLUSI", 7: "SOLUSI", 8: "HASIL", 9: "PROMO"}
def extra_html(n):
    if not T["ticker"]: return ""
    return (f'<div id="s{n}-tk" style="position:absolute;left:0;top:1236px;width:1080px;height:96px;display:flex;align-items:stretch;box-shadow:0 8px 0 rgba(0,0,0,.4)">'
            f'<div style="background:#ff2d2d;color:#fff;font:700 40px/96px Oswald;padding:0 24px;letter-spacing:.08em">{TAG[n]}</div>'
            f'<div style="flex:1;background:#fff;color:#0b1020;font:700 42px/96px Oswald;padding:0 24px;white-space:nowrap;overflow:hidden;text-transform:uppercase">{HEAD[n]}</div></div>'
            f'<div id="s{n}-tk2" style="position:absolute;left:0;top:1340px;width:1080px;height:46px;background:#ffd21f;color:#000;font:700 26px/46px Oswald;white-space:nowrap;overflow:hidden;text-align:center;box-sizing:border-box;letter-spacing:.08em">▶ TEKAN BAKUL KUNING ▶ TEKAN BAKUL KUNING ▶</div>')
def extra_js(n):
    if not T["ticker"]: return ""
    return (f'tl.fromTo("#s{n}-tk", {{x:-1080}}, {{x:0, duration:.4, ease:"power3.out"}}, .2); tl.fromTo("#s{n}-tk2", {{x:1080}}, {{x:0, duration:.4, ease:"power3.out"}}, .3);')

def scene(n, a, b, bg, body_html, js, opener=0.5, from_clip=None, origin="540px 930px", overlap=0.45):
    # scene n shows [a, b + overlap); local time = t - a
    L = lambda t: round(t - a, 3)
    dur = round(b - a + overlap, 3)
    talk = [L(t) for t in words_in(a, b)]
    html = f'''<template id="s{n}-template">
  <style>
    #root {{ position:absolute; inset:0; }}
    #s{n}-win {{ position:absolute; inset:0; overflow:hidden; background:{bg}; }}
    #s{n}-cam {{ position:absolute; inset:0; transform-origin:{origin}; }}
  </style>
  <div id="root" data-composition-id="s{n}" data-width="1080" data-height="1920" data-duration="{dur}">
    <div id="s{n}-win">
      <div id="s{n}-bgx" style="position:absolute;inset:0;background:{bg}"></div>
      {decor_html(n)}
      <div id="s{n}-cam">
{body_html}
      </div>
      {extra_html(n)}
    </div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const L = (t) => +(t - {a}).toFixed(3);
      {"H.open(tl, '#s%d-win', 0, %s, %s, %s);" % (n, opener, json.dumps(from_clip or T["open"][0]), json.dumps(T["open"][1])) if opener else ""}
      {extra_js(n)}
      H.talk(tl, "#s{n}-fish", {json.dumps(talk)});
      {expr_js(n, a, a + dur)}
{js}
      window.__timelines["s{n}"] = tl;
    }})();
  </script>
</template>
'''
    open(f"{P}/compositions/s{n}.html", "w").write(html.replace("#14163a", O))
    return (n, a, dur)

NAVY = T["bg"]; MURK = T["dirty"]; BG2 = T["bg2"]; BG3 = T["bg3"]
scenes = []

# ===== S1 hook: slit -> window opens; STOP + bucket pouring waterfall =====
body = (stopsign("s1-stop", 90, 330, 300) + bucket("s1-bucket", 560, 300, 330) +
  svg("s1-fall", 470, 470, 330, 300, "0 0 330 300",
      "".join(f'<path d="M{40+i*55} 0 L{40+i*55} 300" stroke="#9fe3ff" stroke-width="{26-i%3*5}" stroke-dasharray="70 40" />' for i in range(5))) +
  svg("s1-splash", 360, 650, 360, 120, "0 0 360 120", '<path d="M20 110 Q60 20 100 110 M120 110 Q170 -10 220 110 M240 110 Q290 30 340 110" stroke="#cfeeff" stroke-width="14"/>') +
  fish("s1-fish") +
  chip("s1-k1", "BERHENTI TUANG!", 90, 620, 900, 80, "#fff", "#e53935", -3) +
  chip("s1-k2", "MACAM AIR TERJUN", 140, 340, 800, 58, "#14163a", "#9fe3ff", 2))
js = '''
      H.pop(tl, "#s1-stop", L(0.5)); H.hide(tl, "#s1-stop", L(2.1));
      H.fade(tl, "#s1-k1", L(2.2), 0.2); tl.fromTo("#s1-k1", {autoAlpha:0, scale:.4}, {autoAlpha:1, scale:1, duration:.3, ease:"back.out(2.4)", transformOrigin:"50% 50%"}, L(1.05));
      tl.fromTo("#s1-bucket", {y:-260, rotation:0, autoAlpha:0}, {y:0, autoAlpha:1, duration:.5, ease:"power3.out"}, L(1.3));
      tl.to("#s1-bucket", {rotation:-38, duration:.4, ease:"power2.inOut", transformOrigin:"20% 60%"}, L(1.7));
      tl.fromTo("#s1-fall", {autoAlpha:0, scaleY:0}, {autoAlpha:1, scaleY:1, duration:.3, ease:"power2.out", transformOrigin:"50% 0%"}, L(1.8));
      tl.fromTo("#s1-fall path", {strokeDashoffset:0}, {strokeDashoffset:-220, duration:2.8, ease:"none", stagger:.05}, L(1.8));
      tl.fromTo("#s1-splash", {autoAlpha:0, scale:.3}, {autoAlpha:1, scale:1, duration:.3, ease:"back.out(2)", transformOrigin:"50% 100%"}, L(2.0));
      tl.fromTo("#s1-k2", {autoAlpha:0, scale:.4}, {autoAlpha:1, scale:1, duration:.32, ease:"back.out(2.4)", transformOrigin:"50% 50%"}, L(4.3));
      tl.fromTo("#s1-cam", {scale:1}, {scale:1.14, duration:.25, ease:"power2.out"}, L(1.0));
      tl.to("#s1-cam", {scale:1, duration:.6, ease:"power2.inOut"}, L(1.9));
      tl.to("#s1-cam", {scale:1.12, duration:2.4, ease:"power1.inOut"}, L(2.4));
'''
scenes.append(scene(1, 0.0, 5.2, NAVY, body, js, opener=0, ))  # opener handled in-file (slit hold)
# patch S1: custom slit hold then grow (reference motif)
t = open(f"{P}/compositions/s1.html").read()
t = t.replace("const L = (t) => +(t - 0.0).toFixed(3);",
 "const L = (t) => +(t - 0).toFixed(3);\n      tl.fromTo('#s1-win', {clipPath:'%s'}, {clipPath:'%s', duration:1.0, ease:'none'}, 0);\n      tl.to('#s1-win', {clipPath:'%s', duration:1.25, ease:'power3.inOut'}, 1.0);" % (T["slit"], T["slit"], T["slit_to"]))
open(f"{P}/compositions/s1.html", "w").write(t.replace("#14163a", O))

# ===== S2 two buckets, dizzy, stink, tired =====
body = (bucket("s2-b1", 70, 380, 270) + bucket("s2-b2", 260, 350, 300, "#ffb74d") +
  stat("s2-k1", "2×", "BALDI / MINGGU", 600, 350, 390, "#ffd21f", "#14163a", 120, 30, 3) +
  stink("s2-st1", 130, 420, 260) + stink("s2-st2", 700, 430, 260) +
  chip("s2-k2", "BERBAU", 340, 360, 400, 80, "#14163a", "#7fd13b", -3) +
  spiral("s2-sp1", 330, 560, 150) + spiral("s2-sp2", 600, 560, 150) +
  fish("s2-fish") + sweat("s2-sw", 720, 700, 110) +
  chip("s2-k3", "PENAT...", 300, 330, 480, 80, "#fff", "#5a4fcf", 2))
js = '''
      tl.fromTo("#s2-b1", {x:-400, autoAlpha:0}, {x:0, autoAlpha:1, duration:.4, ease:"power3.out"}, L(5.3));
      tl.fromTo("#s2-b2", {x:400, autoAlpha:0}, {x:0, autoAlpha:1, duration:.4, ease:"power3.out"}, L(5.6));
      H.pop(tl, "#s2-k1", L(5.6));
      H.hide(tl, "#s2-b1", L(6.6)); H.hide(tl, "#s2-b2", L(6.6)); H.hide(tl, "#s2-k1", L(6.6));
      H.pop(tl, "#s2-sp1", L(6.76)); H.pop(tl, "#s2-sp2", L(6.9));
      tl.fromTo("#s2-sp1", {rotation:0}, {rotation:720, duration:.9, ease:"none", transformOrigin:"50% 50%"}, L(6.76));
      tl.fromTo("#s2-sp2", {rotation:0}, {rotation:-720, duration:.9, ease:"none", transformOrigin:"50% 50%"}, L(6.9));
      H.hide(tl, "#s2-sp1", L(7.5)); H.hide(tl, "#s2-sp2", L(7.5));
      tl.to("#s2-fish", {rotation:6, duration:.12, yoyo:true, repeat:5, ease:"sine.inOut", transformOrigin:"50% 80%"}, L(6.8));
      tl.to("#s2-bgx", {backgroundColor:"@MURK@", duration:.8, ease:"power1.inOut"}, L(7.5));
      tl.fromTo("#s2-st1", {y:60, autoAlpha:0}, {y:-30, autoAlpha:1, duration:.7, ease:"power2.out"}, L(8.52));
      tl.fromTo("#s2-st2", {y:60, autoAlpha:0}, {y:-30, autoAlpha:1, duration:.7, ease:"power2.out"}, L(8.6));
      H.pop(tl, "#s2-k2", L(8.5)); H.hide(tl, "#s2-k2", L(9.5)); H.hide(tl, "#s2-st1", L(9.5)); H.hide(tl, "#s2-st2", L(9.5));
      H.pop(tl, "#s2-k3", L(9.3));
      tl.to("#s2-fish", {y:34, rotation:-7, duration:.6, ease:"power2.out"}, L(9.5));
      H.pop(tl, "#s2-sw", L(10.0)); tl.to("#s2-sw", {y:60, duration:.9, ease:"power1.in"}, L(10.1));
      tl.fromTo("#s2-cam", {scale:1}, {scale:1.22, duration:.5, ease:"power2.out"}, L(6.6));
      tl.to("#s2-cam", {scale:1, duration:.6, ease:"power2.inOut"}, L(7.7));
      tl.to("#s2-cam", {scale:1.1, duration:1.4, ease:"power1.inOut"}, L(9.3));
'''.replace('@MURK@', MURK)
scenes.append(scene(2, 5.2, 11.0, NAVY, body, js))

# ===== S3 zoom-out reveal: sand cross-section with food + poop =====
sand = ('<div id="s3-panel" style="position:absolute;left:70px;top:560px;width:940px;height:600px;border:9px solid #14163a;border-radius:28px;overflow:hidden;background:#3b78c9">'
        '<div style="position:absolute;left:0;right:0;top:0;height:200px;background:#4b8fe0"></div>'
        '<div id="s3-sand" style="position:absolute;left:0;right:0;bottom:0;height:300px;background:#d8b377;border-top:8px solid #14163a"></div></div>')
body = (sand + fish("s3-fish", 600, 250, 380) + pellets("s3-food", 100, 880, 250) + poop("s3-poop", 730, 880, 250) +
  stink("s3-st", 760, 620, 200) +
  chip("s3-l1", "SISA MAKANAN", 90, 620, 520, 52, "#14163a", "#ffd21f", -3) +
  chip("s3-l2", "NAJIS", 700, 620, 280, 56, "#fff", "#8b5a2b", 3) +
  chip("s3-l3", "PASIR", 400, 940, 280, 52, "#14163a", "#f0c986", 0))
js = '''
      tl.fromTo("#s3-cam", {scale:2.4}, {scale:1, duration:1.5, ease:"power3.inOut"}, L(11.04));
      tl.fromTo("#s3-panel", {autoAlpha:0, y:80}, {autoAlpha:1, y:0, duration:.6, ease:"power3.out"}, L(11.5));
      H.pop(tl, "#s3-food", L(12.36)); H.pop(tl, "#s3-l1", L(12.4));
      tl.fromTo("#s3-food", {y:-120}, {y:0, duration:.5, ease:"bounce.out"}, L(12.36));
      H.hide(tl, "#s3-l1", L(13.5));
      H.pop(tl, "#s3-poop", L(13.68)); H.pop(tl, "#s3-l2", L(13.7));
      tl.fromTo("#s3-poop", {y:-160}, {y:0, duration:.55, ease:"bounce.out"}, L(13.68));
      tl.fromTo("#s3-st", {y:40, autoAlpha:0}, {y:-20, autoAlpha:1, duration:.7}, L(14.3));
      H.hide(tl, "#s3-l2", L(14.9));
      H.pop(tl, "#s3-l3", L(15.36));
      tl.fromTo("#s3-sand", {backgroundColor:"#d8b377"}, {backgroundColor:"#f0c986", duration:.3, yoyo:true, repeat:3}, L(15.36));
'''
scenes.append(scene(3, 11.0, 16.0, MURK, body, js, origin="790px 440px"))

# ===== S4 water gets cloudy in 2 days + sore back =====
tank = ('<div id="s4-tank" style="position:absolute;left:150px;top:320px;width:780px;height:300px;border:9px solid #14163a;border-radius:24px;overflow:hidden;background:#9fe3ff">'
        '<div id="s4-water" style="position:absolute;inset:0;background:#3fb7e8"></div>'
        '<div style="position:absolute;left:0;right:0;bottom:0;height:60px;background:#d8b377;border-top:7px solid #14163a"></div></div>')
body = (tank + chip("s4-k1", "AIR BARU", 300, 640, 480, 60, "#14163a", "#9fe3ff", -2) +
  stat("s4-k2", "2 HARI", "DAH KERUH BALIK", 250, 630, 580, "#8a6b2b", "#fff", 70, 28, 2) +
  person("s4-pr", 280, 270, 440) + chip("s4-k3", "SAKIT PINGGANG", 150, 650, 780, 60, "#fff", "#e53935", -2) +
  xmark("s4-x", 680, 330, 240) + chip("s4-k4", "TAK SELESAI", 280, 650, 520, 64, "#fff", "#e53935", 3) +
  fish("s4-fish"))
js = '''
      tl.fromTo("#s4-tank", {y:-120, autoAlpha:0}, {y:0, autoAlpha:1, duration:.5, ease:"power3.out"}, L(16.05));
      H.pop(tl, "#s4-k1", L(16.3)); H.hide(tl, "#s4-k1", L(17.0));
      H.pop(tl, "#s4-k2", L(17.06));
      tl.to("#s4-water", {backgroundColor:"#7a6a2a", duration:.9, ease:"power1.in"}, L(17.1));
      tl.to("#s4-tank", {x:6, duration:.06, yoyo:true, repeat:5}, L(17.7));
      tl.to("#s4-tank", {x:-900, autoAlpha:0, duration:.45, ease:"power3.in"}, L(18.25)); H.hide(tl, "#s4-k2", L(18.25));
      tl.fromTo("#s4-pr", {x:900, autoAlpha:0}, {x:0, autoAlpha:1, duration:.5, ease:"power3.out"}, L(18.4));
      tl.to("#s4-pr", {rotation:-4, duration:.25, yoyo:true, repeat:3, transformOrigin:"50% 100%"}, L(18.9));
      H.pop(tl, "#s4-k3", L(19.26));
      H.hide(tl, "#s4-k3", L(20.05));
      H.pop(tl, "#s4-x", L(20.3)); H.pop(tl, "#s4-k4", L(20.5));
      tl.fromTo("#s4-cam", {scale:1}, {scale:1.12, duration:.5, ease:"power2.out"}, L(17.5));
      tl.to("#s4-cam", {scale:1, duration:.6, ease:"power2.inOut"}, L(18.4));
      tl.to("#s4-cam", {scale:1.16, duration:1.4, ease:"power1.in"}, L(20.1));
'''
scenes.append(scene(4, 16.0, 21.8, NAVY, body, js))

# ===== S5 put bucket away -> Dominate bottle, one drop per 100L, weekly =====
body = (bucket("s5-bk", 380, 330, 320) + xmark("s5-x", 420, 370, 240) +
  bottle("s5-bt", 100, 300, 230) +
  drop("s5-dr", 175, 690, 80) +
  bacteria("s5-ba1", 380, 470, 130) + bacteria("s5-ba2", 560, 420, 120, "#9be25a") + bacteria("s5-ba3", 470, 600, 110) +
  chip("s5-k1", "BAKTERIA PEKAT", 370, 330, 560, 44, "#14163a", "#7fd13b", 3) +
  stat("s5-k2", "100 L", "CUKUP SETITIK SAHAJA", 360, 320, 600, "#ffd21f", "#14163a", 84, 28, -2) +
  calendar("s5-cal", 700, 520, 250) +
  fish("s5-fish") + chip("s5-k0", "PAKAI DOMINATE", 360, 380, 620, 48, "#14163a", "#ffd21f", -2))
js = '''
      tl.fromTo("#s5-bk", {y:-240, autoAlpha:0}, {y:0, autoAlpha:1, duration:.4, ease:"bounce.out"}, L(21.9));
      H.pop(tl, "#s5-x", L(22.3));
      tl.to("#s5-bk", {x:900, rotation:240, autoAlpha:0, duration:.5, ease:"power2.in"}, L(22.6));
      tl.to("#s5-x", {x:900, autoAlpha:0, duration:.5, ease:"power2.in"}, L(22.6));
      H.pop(tl, "#s5-k0", L(23.0)); H.hide(tl, "#s5-k0", L(24.0));
      tl.fromTo("#s5-bt", {y:500, autoAlpha:0}, {y:0, autoAlpha:1, duration:.55, ease:"back.out(1.8)"}, L(23.05));
      tl.to("#s5-bt", {rotation:-6, duration:.35, yoyo:true, repeat:1, transformOrigin:"50% 100%"}, L(23.7));
      H.pop(tl, "#s5-ba1", L(24.1)); H.pop(tl, "#s5-ba2", L(24.5)); H.pop(tl, "#s5-ba3", L(24.9));
      tl.to("#s5-ba1", {y:-24, duration:.4, yoyo:true, repeat:3, ease:"sine.inOut"}, L(24.5));
      tl.to("#s5-ba2", {y:-24, duration:.4, yoyo:true, repeat:3, ease:"sine.inOut"}, L(24.7));
      tl.to("#s5-ba3", {y:-24, duration:.4, yoyo:true, repeat:3, ease:"sine.inOut"}, L(24.9));
      H.pop(tl, "#s5-k1", L(25.0));
      H.hide(tl, "#s5-k1", L(26.0)); H.hide(tl, "#s5-ba1", L(26.0)); H.hide(tl, "#s5-ba2", L(26.0)); H.hide(tl, "#s5-ba3", L(26.0));
      tl.to("#s5-bt", {rotation:180, duration:.35, ease:"power2.inOut", transformOrigin:"50% 50%"}, L(25.85));
      tl.fromTo("#s5-dr", {y:-30, autoAlpha:0}, {y:70, autoAlpha:1, duration:.6, ease:"power2.in"}, L(26.12));
      H.hide(tl, "#s5-dr", L(26.8), .15);
      tl.to("#s5-bt", {rotation:0, duration:.35, ease:"power2.inOut", transformOrigin:"50% 50%"}, L(26.9));
      H.pop(tl, "#s5-k2", L(26.86));
      H.pop(tl, "#s5-cal", L(27.84));
      tl.to("#s5-cal", {rotation:6, duration:.2, yoyo:true, repeat:3, transformOrigin:"50% 50%"}, L(28.0));
      tl.fromTo("#s5-cam", {scale:1}, {scale:1.15, duration:.5, ease:"power2.out"}, L(23.0));
      tl.to("#s5-cam", {scale:1, duration:.6, ease:"power2.inOut"}, L(24.4));
      tl.to("#s5-cam", {scale:1.12, duration:.6, ease:"power2.out"}, L(26.86));
      tl.to("#s5-cam", {scale:1, duration:.6, ease:"power2.inOut"}, L(28.0));
'''
scenes.append(scene(5, 21.8, 28.4, BG2, body, js))

# ===== S6 zoom into sand: bacteria eat the waste =====
sand6 = ('<div id="s6-panel" style="position:absolute;left:70px;top:490px;width:940px;height:330px;border:9px solid #14163a;border-radius:28px;overflow:hidden;background:#3b78c9">'
         '<div id="s6-sand" style="position:absolute;left:0;right:0;bottom:0;height:220px;background:#d8b377;border-top:8px solid #14163a"></div></div>')
body = (sand6 + pellets("s6-food", 110, 590, 190) + poop("s6-poop", 400, 560, 200) + poop("s6-poop2", 700, 600, 170) +
  bacteria("s6-b1", 230, 620, 150) + bacteria("s6-b2", 520, 640, 150, "#9be25a") + bacteria("s6-b3", 780, 650, 130) +
  sparkle("s6-sp1", 230, 520, 100) + sparkle("s6-sp2", 620, 520, 110) + sparkle("s6-sp3", 820, 540, 90) +
  poop("s6-n1", 110, 320, 110) + arrow_right("s6-a1", 330, 345, 70) + bacteria("s6-n2", 470, 315, 130) + arrow_right("s6-a2", 690, 345, 70) + sparkle("s6-n3", 830, 320, 120, "#9fe3ff") +
  '<div id="s6-lb" style="position:absolute;left:60px;top:430px;width:960px;display:flex;justify-content:space-around;font-family:Archivo Black;font-size:30px;color:#fff;-webkit-text-stroke:2px #14163a"><span>KOTORAN</span><span>BAKTERIA</span><span>BERSIH</span></div>' +
  fish("s6-fish"))
js = '''
      tl.fromTo("#s6-cam", {scale:1}, {scale:1.12, duration:3.4, ease:"power1.inOut"}, L(28.4));
      tl.fromTo("#s6-panel", {autoAlpha:0, y:60}, {autoAlpha:1, y:0, duration:.4, ease:"power3.out"}, L(28.45));
      H.pop(tl, "#s6-food", L(28.5)); H.pop(tl, "#s6-poop", L(28.55)); H.pop(tl, "#s6-poop2", L(28.6));
      tl.fromTo("#s6-b1", {y:-300, autoAlpha:0}, {y:0, autoAlpha:1, duration:.5, ease:"bounce.out"}, L(29.12));
      tl.fromTo("#s6-b2", {y:-300, autoAlpha:0}, {y:0, autoAlpha:1, duration:.5, ease:"bounce.out"}, L(29.3));
      tl.fromTo("#s6-b3", {y:-300, autoAlpha:0}, {y:0, autoAlpha:1, duration:.5, ease:"bounce.out"}, L(29.45));
      H.pop(tl, "#s6-n1", L(29.0)); H.pop(tl, "#s6-lb", L(29.0)); H.pop(tl, "#s6-a1", L(29.6)); H.pop(tl, "#s6-n2", L(29.9)); H.pop(tl, "#s6-a2", L(30.6)); H.pop(tl, "#s6-n3", L(31.0));
      tl.to("#s6-b1", {x:150, duration:.5, ease:"power2.inOut"}, L(30.08));
      tl.to("#s6-b2", {x:-80, duration:.5, ease:"power2.inOut"}, L(30.2));
      [["#s6-b1",30.08],["#s6-b2",30.2],["#s6-b3",30.4]].forEach(([s,t])=>tl.to(s,{scaleX:1.18,scaleY:.86,duration:.14,yoyo:true,repeat:7,transformOrigin:"50% 100%"},L(t)+.4));
      tl.to("#s6-poop", {scale:.1, autoAlpha:0, duration:1.0, ease:"power2.in", transformOrigin:"50% 100%"}, L(30.4));
      tl.to("#s6-poop2", {scale:.1, autoAlpha:0, duration:1.0, ease:"power2.in", transformOrigin:"50% 100%"}, L(30.9));
      tl.to("#s6-food", {scale:.1, autoAlpha:0, duration:.9, ease:"power2.in", transformOrigin:"50% 100%"}, L(30.6));
      H.pop(tl, "#s6-sp1", L(31.7)); H.pop(tl, "#s6-sp2", L(31.8)); H.pop(tl, "#s6-sp3", L(31.9));
'''
scenes.append(scene(6, 28.4, 32.1, NAVY, body, js, origin="540px 600px"))

# ===== S7 gauges fall, water turns clear, no more water changes =====
def gauge(id, x, label, color):
    return (f'<div style="position:absolute;left:{x}px;top:400px;width:180px;height:320px;border:9px solid {O};border-radius:24px;background:#0f1a4d;overflow:hidden">'
            f'<div id="{id}" style="position:absolute;left:0;right:0;bottom:0;height:92%;background:{color}"></div></div>'
            f'<div style="position:absolute;left:{x-40}px;top:735px;width:260px;text-align:center;font-family:\'Archivo Black\';font-size:30px;color:#fff;-webkit-text-stroke:2px {O};">{label}</div>')
tank7 = ('<div id="s7-tank" style="position:absolute;left:520px;top:400px;width:480px;height:320px;border:9px solid #14163a;border-radius:24px;overflow:hidden;background:#9fe3ff">'
         '<div id="s7-water" style="position:absolute;inset:0;background:#7a6a2a"></div>'
         '<div style="position:absolute;left:0;right:0;bottom:0;height:56px;background:#d8b377;border-top:7px solid #14163a"></div></div>')
body = ('<div id="s7-gg" style="position:absolute;inset:0">' + gauge("s7-g1", 110, "AMMONIA", "#ef5350") + gauge("s7-g2", 320, "NITRAT", "#ffa726") + tank7 +
  arrow_dn_green("s7-ar1", 155, 300, 90) + arrow_dn_green("s7-ar2", 365, 300, 90) + sparkle("s7-sp1", 540, 420, 110) + sparkle("s7-sp2", 880, 470, 90) + sparkle("s7-sp3", 760, 580, 100) + '</div>' +
  chip("s7-k1", "AIR JERNIH TAHAN LAMA", 90, 325, 900, 46, "#14163a", "#9fe3ff", -2) +
  bucket("s7-bk", 380, 340, 320) + xmark("s7-x", 420, 380, 240) +
  chip("s7-k2", "TAK PAYAH SALIN AIR", 120, 660, 840, 52, "#fff", "#e53935", 2) +
  fish("s7-fish"))
js = '''
      tl.fromTo("#s7-g1", {height:"92%"}, {height:"12%", duration:1.0, ease:"power2.inOut"}, L(33.52));
      tl.fromTo("#s7-g2", {height:"92%"}, {height:"14%", duration:1.0, ease:"power2.inOut"}, L(34.62));
      tl.to("#s7-water", {backgroundColor:"#3fb7e8", duration:1.4, ease:"power1.inOut"}, L(35.68));
      H.pop(tl, "#s7-ar1", L(34.3)); H.pop(tl, "#s7-ar2", L(35.3)); H.pop(tl, "#s7-sp1", L(36.0)); H.pop(tl, "#s7-sp2", L(36.15)); H.pop(tl, "#s7-sp3", L(36.3));
      H.pop(tl, "#s7-k1", L(36.4)); H.fade(tl, "#s7-k1", L(37.0), .15);
      tl.to("#s7-ar1", {autoAlpha:0, duration:.2}, L(36.4)); tl.to("#s7-ar2", {autoAlpha:0, duration:.2}, L(36.4));
      tl.to("#s7-gg", {autoAlpha:0, scale:.8, duration:.25, ease:"power2.in", transformOrigin:"50% 40%"}, L(37.0));
      tl.fromTo("#s7-bk", {y:-200, autoAlpha:0}, {y:0, autoAlpha:1, duration:.4, ease:"bounce.out"}, L(37.15));
      H.pop(tl, "#s7-x", L(37.5)); H.pop(tl, "#s7-k2", L(37.62));
      tl.fromTo("#s7-cam", {scale:1}, {scale:1.14, duration:.4, ease:"power2.out"}, L(32.2));
      tl.to("#s7-cam", {scale:1, duration:.8, ease:"power2.inOut"}, L(33.4));
      tl.to("#s7-cam", {scale:1.12, duration:.5, ease:"power2.out"}, L(37.1));
'''
scenes.append(scene(7, 32.1, 38.8, NAVY, body, js))

# ===== S8 colour comes back, rest, peanut price, water bill =====
body = ('<div id="s8-glow" style="position:absolute;left:190px;top:700px;width:700px;height:620px;border-radius:50%;background:radial-gradient(circle,#ff9a3c 0%,rgba(255,154,60,0) 70%)"></div>' +
  fish("s8-fish") + sparkle("s8-sp1", 230, 700, 110, "#ffe082") + sparkle("s8-sp2", 760, 690, 120, "#ffe082") + sparkle("s8-sp3", 640, 960, 90, "#ffe082") +
  chip("s8-k1", "MERAH NAIK BALIK!", 100, 330, 880, 62, "#fff", "#e53935", -2) +
  mug("s8-mug", 700, 360, 250) + chip("s8-k2", "BOLEH REHAT", 120, 400, 520, 60, "#14163a", "#9be25a", 2) +
  peanut("s8-pn", 330, 330, 320) + xmark("s8-x", 400, 390, 200) + chip("s8-k3", "BUKAN MURAH", 250, 640, 580, 56, "#14163a", "#ffd21f", -2) +
  bill("s8-bill", 340, 320, 360) + drop("s8-d1", 720, 400, 90) + chip("s8-k4", "BIL AIR NAIK", 260, 670, 560, 56, "#fff", "#e53935", 2))
js = '''
      tl.fromTo("#s8-glow", {autoAlpha:0, scale:.3}, {autoAlpha:1, scale:1, duration:.6, ease:"power2.out", transformOrigin:"50% 50%"}, L(38.82));
      tl.to("#s8-glow", {scale:1.12, duration:.5, yoyo:true, repeat:5, ease:"sine.inOut"}, L(39.5));
      H.pop(tl, "#s8-k1", L(39.0)); H.pop(tl, "#s8-sp1", L(39.2)); H.pop(tl, "#s8-sp2", L(39.4)); H.pop(tl, "#s8-sp3", L(39.7));
      tl.to("#s8-fish", {scale:1.08, duration:.4, ease:"back.out(2)", transformOrigin:"50% 90%"}, L(39.2));
      H.hide(tl, "#s8-k1", L(40.4));
      H.pop(tl, "#s8-mug", L(40.58)); H.pop(tl, "#s8-k2", L(40.9));
      H.hide(tl, "#s8-mug", L(41.6)); H.hide(tl, "#s8-k2", L(41.6));
      tl.fromTo("#s8-pn", {x:-500, autoAlpha:0}, {x:0, autoAlpha:1, duration:.4, ease:"power3.out"}, L(42.5));
      H.pop(tl, "#s8-x", L(43.28)); H.pop(tl, "#s8-k3", L(42.9));
      H.hide(tl, "#s8-pn", L(44.15)); H.hide(tl, "#s8-x", L(44.15)); H.hide(tl, "#s8-k3", L(44.15));
      H.pop(tl, "#s8-bill", L(44.28)); H.pop(tl, "#s8-k4", L(44.8));
      tl.fromTo("#s8-d1", {y:-40, autoAlpha:0}, {y:150, autoAlpha:1, duration:.6, ease:"power2.in", repeat:3}, L(44.9));
      tl.fromTo("#s8-cam", {scale:1}, {scale:1.15, duration:.4, ease:"power2.out"}, L(38.82));
      tl.to("#s8-cam", {scale:1, duration:.7, ease:"power2.inOut"}, L(40.4));
      tl.to("#s8-cam", {scale:1.1, duration:2.6, ease:"power1.inOut"}, L(42.5));
'''
scenes.append(scene(8, 38.8, 45.8, BG3, body, js))

# ===== S9 one drop per week, one bottle lasts, save money, tap the yellow basket =====
body = (bottle("s9-bt", 120, 310, 250) + drop("s9-dr", 208, 700, 80) + calendar("s9-cal", 600, 360, 240) +
  chip("s9-k1", "1 TITIK / 100 L / MINGGU", 90, 640, 900, 44, "#14163a", "#ffd21f", -2) +
  coin("s9-c1", 600, 320, 170) + coin("s9-c2", 760, 360, 160) + coin("s9-c3", 680, 450, 150) +
  chip("s9-k2", "SEBOTOL TAHAN LAMA", 410, 330, 600, 40, "#fff", "#2e9e4f", 2) +
  '<div id="s9-ck" style="position:absolute;left:400px;top:440px;width:600px;font-family:Poppins;font-weight:800;font-size:34px;color:#fff;line-height:1.1">'
  + "".join(f'<div id="s9-ck{i}" style="position:absolute;left:0;top:{i*72}px;white-space:nowrap;padding-left:76px;-webkit-text-stroke:6px #14163a;paint-order:stroke fill">{t}</div>' for i,t in enumerate(["Setitik / 100 L","Seminggu sekali","Tak payah salin air","Air jernih tahan lama"])) + '</div>' +
  "".join(tick(f"s9-t{i}", 400, 430+i*72, 62) for i in range(4)) +
  chip("s9-k3", "JIMAT!", 590, 640, 400, 90, "#14163a", "#ffd21f", 4) +
  basket("s9-bs", 360, 390, 360) +
  chip("s9-k4", "TEKAN BAKUL KUNING", 90, 320, 900, 58, "#14163a", "#ffd21f", -2) +
  fish("s9-fish"))
js = '''
      tl.fromTo("#s9-bt", {y:400, autoAlpha:0}, {y:0, autoAlpha:1, duration:.5, ease:"back.out(1.8)"}, L(45.9));
      tl.fromTo("#s9-cal", {scale:0, autoAlpha:0}, {scale:1, autoAlpha:1, duration:.4, ease:"back.out(2)", transformOrigin:"50% 50%"}, L(46.2));
      tl.to("#s9-bt", {rotation:180, duration:.3, ease:"power2.inOut", transformOrigin:"50% 50%"}, L(46.2));
      tl.fromTo("#s9-dr", {y:-30, autoAlpha:0}, {y:60, autoAlpha:1, duration:.6, ease:"power2.in"}, L(46.5)); H.hide(tl, "#s9-dr", L(47.1), .15);
      tl.to("#s9-bt", {rotation:360, duration:.3, ease:"power2.inOut", transformOrigin:"50% 50%"}, L(47.1));
      H.pop(tl, "#s9-k1", L(47.3)); H.hide(tl, "#s9-k1", L(48.8));
      H.hide(tl, "#s9-cal", L(48.8));
      H.pop(tl, "#s9-k2", L(48.96)); tl.fromTo("#s9-ck", {autoAlpha:1}, {autoAlpha:1, duration:.01}, L(48.9)); tl.to("#s9-bt", {scale:1.12, duration:.4, yoyo:true, repeat:1, transformOrigin:"50% 100%"}, L(49.5));
      H.hide(tl, "#s9-k2", L(50.7));
      [49.1,49.6,50.1,50.6].forEach((t,i)=>{ H.pop(tl, "#s9-t"+i, L(t)); tl.fromTo("#s9-ck"+i, {autoAlpha:0, x:-30}, {autoAlpha:1, x:0, duration:.3, ease:"power3.out"}, L(t)); H.hide(tl, "#s9-t"+i, L(50.8)); tl.to("#s9-ck"+i, {autoAlpha:0, duration:.2}, L(50.8)); });
      H.pop(tl, "#s9-c1", L(50.3)); H.pop(tl, "#s9-c2", L(50.5)); H.pop(tl, "#s9-c3", L(50.7)); H.pop(tl, "#s9-k3", L(50.86));
      ["#s9-bt","#s9-c1","#s9-c2","#s9-c3","#s9-k3"].forEach(s=>tl.to(s,{autoAlpha:0,scale:.7,duration:.25,transformOrigin:"50% 50%"},L(51.6)));
      tl.fromTo("#s9-bs", {y:-300, autoAlpha:0}, {y:0, autoAlpha:1, duration:.55, ease:"bounce.out"}, L(51.76));
      tl.to("#s9-bs", {y:-24, duration:.32, yoyo:true, repeat:5, ease:"sine.inOut"}, L(52.4));
      H.pop(tl, "#s9-k4", L(52.0));
      tl.fromTo("#s9-cam", {scale:1}, {scale:1.12, duration:.4, ease:"power2.out"}, L(46.4));
      tl.to("#s9-cam", {scale:1, duration:.6, ease:"power2.inOut"}, L(47.4));
      tl.to("#s9-cam", {scale:1.1, duration:.5, ease:"power2.out"}, L(51.76));
      tl.to("#s9-cam", {scale:1.0, duration:.5, ease:"power2.inOut"}, L(53.0));
'''
scenes.append(scene(9, 45.8, 54.0, NAVY, body, js, overlap=0))

# ---------- captions composition ----------
ph = []
cur = []
for w, s, e in WORDS:
    cur.append((w, s, e))
    if re.search(r"[.,!?]$", w) or len(cur) >= 4 or sum(len(x[0]) + 1 for x in cur) >= 17:
        ph.append(cur); cur = []
if cur: ph.append(cur)
cap_html = ""; cap_js = ""
for i, g in enumerate(ph):
    a = g[0][1]; b = (ph[i + 1][0][1] if i + 1 < len(ph) else DUR)
    b = min(b, g[-1][2] + 0.6)
    spans = " ".join(f'<span id="c{i}w{j}" class="cw">{w}</span>' for j, (w, s, e) in enumerate(g))
    cap_html += f'<div id="c{i}" class="cg">{spans}</div>\n'
    cap_js += f'tl.set("#c{i}", {{autoAlpha:1}}, {a:.2f}); tl.set("#c{i}", {{autoAlpha:0}}, {b:.2f});\n'
chap = [("MASALAH",0,11.0),("PUNCA",11.0,21.8),("PENYELESAIAN",21.8,32.1),("HASIL",32.1,45.8),("JIMAT",45.8,54.0)]
BAR_HTML = '<div id="pg" style="position:absolute;left:70px;top:262px;width:940px;height:12px;display:flex;gap:8px">' + "".join(f'<div style="flex:{e-b};height:12px;border-radius:8px;background:rgba(255,255,255,.28);border:3px solid #14163a;overflow:hidden"><i id="pgf{k}" style="display:block;height:100%;width:100%;background:#ffd21f"></i></div>' for k,(n,b,e) in enumerate(chap)) + '</div>\n'
cap = f'''<template id="caps-template">
  <style>
    #root {{ position:absolute; inset:0; }}
    .cg {{ position:absolute; left:60px; width:960px; top:1436px; text-align:center; opacity:0; visibility:hidden; font-family:'Poppins'; font-weight:600; font-size:50px; line-height:1.15; white-space:pre; }}
    .cw {{ display:inline-block; margin:0 .1em; color:#fff; -webkit-text-stroke:6px #000; paint-order:stroke fill; text-shadow:0 2px 6px rgba(0,0,0,.6); }}
  </style>
  <div id="root" data-composition-id="caps" data-width="1080" data-height="1920" data-duration="{DUR}">
{cap_html}  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
{cap_js}      window.__timelines["caps"] = tl;
    }})();
  </script>
</template>
'''
open(P + "/compositions/caps.html", "w").write(cap)

# ---------- index ----------
hosts = ""
for n, a, dur in scenes:
    hosts += (f'      <div id="s{n}" class="scene" data-composition-id="s{n}" data-composition-src="compositions/s{n}.html" '
              f'data-start="{a}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{n}"></div>\n')
index = f'''<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Ikan — Dominate 9:16</title>
    <script src="assets/lib/gsap.min.js"></script>
    <script src="assets/lib/h.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:{T['bg']}; }}
      #main {{ position:relative; width:1080px; height:1920px; }}
      .scene {{ position:absolute; inset:0; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="30">
{hosts}      <div id="caps" class="scene" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:50"></div>
      <audio id="voice" src="assets/audio/voice_tiktok.wav" data-start="0" data-duration="53.92" data-track-index="3"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
open(P + "/index.html", "w").write(index)
print("ok", [(n, a, d) for n, a, d in scenes], len(ph), "caption phrases")
