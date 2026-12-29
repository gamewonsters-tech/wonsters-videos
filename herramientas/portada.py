#!/usr/bin/env python3
"""Portada vertical 1080x1920 para TikTok/Shorts/Reels, nítida y con todo dentro de la zona segura.
Zona segura (lo que se ve en la cuadrícula del perfil de TikTok, recorte 3:4): y 240..1680.
Además abajo a la izquierda va el contador de vistas (y>1560) y a la derecha los botones del feed (x>930, y 700..1500).
Por eso: título en y 300..700, Wonster en y 700..1350, subtítulo centrado en y 1380..1500. Nada importante fuera.

Uso:
  python3 portada.py --bg mundo_2.jpg --wonster exo19.png --t1 "¡ATAQUE" --t2 "DE FUEGO!" \
     --c1 ffd23d --c2 ff5a1a --glow ff6a00 --sub "¿Quién lo aguanta?" --out portada.png [--logo] [--proj /home/claude/Wonsters] [--scale 2]
--wonster puede ser un PNG del juego (art/wonsters/exoN.png, art/skins/img/sNN.png) o un PNG con fondo transparente
renderizado del juego. --scale 2 la saca a 2160x3840 (para hacer un zoom suave en ffmpeg sin tembleque).
"""
import argparse, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

ap = argparse.ArgumentParser()
ap.add_argument("--proj", default="/home/claude/Wonsters")
ap.add_argument("--bg", required=True); ap.add_argument("--wonster", required=True)
ap.add_argument("--t1", required=True); ap.add_argument("--t2", default="")
ap.add_argument("--c1", default="ffd23d"); ap.add_argument("--c2", default="ff7a1a")
ap.add_argument("--glow", default="ffb000"); ap.add_argument("--sub", default="")
ap.add_argument("--logo", action="store_true"); ap.add_argument("--flip", action="store_true")
ap.add_argument("--sparks", default="")  # color de chispas (vacío = color del glow)
ap.add_argument("--scale", type=int, default=1); ap.add_argument("--out", required=True)
a = ap.parse_args()
S = a.scale; W, H = 1080 * S, 1920 * S
P = lambda p: p if os.path.isabs(p) else os.path.join(a.proj, "art/bg" if p.endswith(".jpg") else "art/wonsters", p)
FONT = os.path.join(a.proj, "fonts/LilitaOne-Regular.ttf")
hexc = lambda h, al=255: tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (al,)
random.seed(7)

# 1) fondo del juego a pantalla completa, un poco desenfocado (profundidad) y con viñeta
bg = Image.open(P(a.bg)).convert("RGB")
k = max(W / bg.width, H / bg.height); bg = bg.resize((math.ceil(bg.width * k), math.ceil(bg.height * k)), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
bg = bg.filter(ImageFilter.GaussianBlur(5 * S)); bg = ImageEnhance.Color(bg).enhance(1.25)
img = bg.convert("RGBA")
vig = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vig)
for i in range(60):
    t = i / 60
    dv.ellipse([-W * 0.4 + t * W * 0.35, -H * 0.25 + t * H * 0.3, W * 1.4 - t * W * 0.35, H * 1.25 - t * H * 0.3], fill=int(200 * (1 - t)))
vig = vig.filter(ImageFilter.GaussianBlur(40 * S))
img = Image.composite(Image.new("RGBA", (W, H), (8, 2, 20, 255)), img, vig)
# franja oscura arriba para el título (degradado suave, no caja)
top = Image.new("L", (W, H), 0); dt = ImageDraw.Draw(top)
for y in range(0, int(760 * S)):
    dt.line([(0, y), (W, y)], fill=int(170 * (1 - y / (760 * S)) ** 1.3))
img = Image.composite(Image.new("RGBA", (W, H), (10, 0, 25, 255)), img, top)

# 2) resplandor y rayos detrás del Wonster
cx, cy = W // 2, int(1030 * S)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
g = hexc(a.glow)
for n in range(18):
    ang = n * (2 * math.pi / 18) + 0.1
    w = 0.07
    pts = [(cx, cy), (cx + math.cos(ang - w) * 1400 * S, cy + math.sin(ang - w) * 1400 * S), (cx + math.cos(ang + w) * 1400 * S, cy + math.sin(ang + w) * 1400 * S)]
    dg.polygon(pts, fill=g[:3] + (55,))
glow = glow.filter(ImageFilter.GaussianBlur(14 * S))
rad = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rad)
for r in range(560, 0, -8):
    dr.ellipse([cx - r * S, cy - r * 0.78 * S, cx + r * S, cy + r * 0.78 * S], fill=g[:3] + (int(150 * (1 - r / 560) ** 1.6),))
rad = rad.filter(ImageFilter.GaussianBlur(30 * S))
img = Image.alpha_composite(img, glow); img = Image.alpha_composite(img, rad)

# 3) el Wonster, grande, con sombra en el suelo y contorno de luz
wm = Image.open(P(a.wonster)).convert("RGBA")
bb = wm.getbbox(); wm = wm.crop(bb)
if a.flip: wm = wm.transpose(Image.FLIP_LEFT_RIGHT)
tw = int(980 * S); k = min(tw / wm.width, 620 * S / wm.height); wm = wm.resize((int(wm.width * k), int(wm.height * k)), Image.LANCZOS)
wm = wm.filter(ImageFilter.UnsharpMask(radius=2 * S, percent=60, threshold=2))
wx, wy = cx - wm.width // 2, int(1330 * S) - wm.height
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
ds.ellipse([cx - wm.width * 0.42, 1300 * S, cx + wm.width * 0.42, 1370 * S], fill=(0, 0, 0, 170))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18 * S)))
al = wm.split()[3]
rim = Image.new("RGBA", wm.size, g[:3] + (0,)); rim.putalpha(al.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10 * S)))
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(rim, (wx, wy), rim); lay.paste(rim, (wx, wy), rim)
lay.alpha_composite(wm, (wx, wy))
img = Image.alpha_composite(img, lay)

# 4) chispas
sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(sp)
sc = hexc(a.sparks or a.glow)
for _ in range(70):
    x = random.gauss(cx, 330 * S); y = random.gauss(cy - 60 * S, 260 * S); r = random.uniform(2, 7) * S
    dp.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 210, random.randint(140, 255)))
    dp.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=sc[:3] + (50,))
img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(1.2 * S)))

# 5) logo (opcional), pequeño y arriba del todo dentro de la zona segura
ty = 300 * S
if a.logo:
    lg = Image.open(os.path.join(a.proj, "art/ui/logo_epico.png")).convert("RGBA")
    lw = 520 * S; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    img.alpha_composite(lg, ((W - lw) // 2, 250 * S)); ty = 250 * S + lg.height - 10 * S

# 6) título: relleno en degradado, contorno grueso oscuro y sombra
def title(img, text, y, size, c_top, c_bot):
    f = ImageFont.truetype(FONT, size)
    d0 = ImageDraw.Draw(img); tw = d0.textlength(text, font=f)
    while tw > W - 80 * S:
        size -= 4 * S; f = ImageFont.truetype(FONT, size); tw = d0.textlength(text, font=f)
    x = (W - tw) / 2; stw = max(8 * S, size // 11)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((x, y), text, font=f, fill=255)
    st = Image.new("L", (W, H), 0); ImageDraw.Draw(st).text((x, y), text, font=f, fill=255, stroke_width=stw, stroke_fill=255)
    shd = st.filter(ImageFilter.GaussianBlur(10 * S))
    img.paste(Image.new("RGBA", (W, H), (0, 0, 0, 200)), (0, int(10 * S)), shd)
    img.paste(Image.new("RGBA", (W, H), (45, 8, 0, 255)), (0, 0), st)
    grad = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(grad)
    bb = m.getbbox() or (0, y, W, y + size)
    for yy in range(bb[1], bb[3] + 1):
        t = (yy - bb[1]) / max(1, bb[3] - bb[1]); col = tuple(int(c_top[i] * (1 - t) + c_bot[i] * t) for i in range(3))
        gd.line([(0, yy), (W, yy)], fill=col + (255,))
    img.paste(grad, (0, 0), m)
    hl = Image.new("L", (W, H), 0); ImageDraw.Draw(hl).text((x, y - 4 * S), text, font=f, fill=90)
    hl = ImageChops.multiply(hl, m.point(lambda v: 255 if v > 0 else 0).crop((0, 0, W, H)))
    return bb[3]
c1, c2 = hexc(a.c1), hexc(a.c2)
light = lambda c: tuple(min(255, int(v * 0.35 + 255 * 0.65)) for v in c[:3])
sz = (150 if a.logo else 175) * S
b = title(img, a.t1, ty, sz, light(c1), c1)
if a.t2:
    b = title(img, a.t2, b + 14 * S, sz, light(c2), c2)

# 7) subtítulo en una pastilla
if a.sub:
    f = ImageFont.truetype(FONT, 70 * S); d = ImageDraw.Draw(img)
    tw = d.textlength(a.sub, font=f); x = (W - tw) / 2; y = 1400 * S
    pill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dpl = ImageDraw.Draw(pill)
    dpl.rounded_rectangle([x - 44 * S, y - 14 * S, x + tw + 44 * S, y + 96 * S], 56 * S, fill=(15, 5, 35, 215), outline=g[:3] + (255,), width=5 * S)
    img = Image.alpha_composite(img, pill); d = ImageDraw.Draw(img)
    d.text((x, y), a.sub, font=f, fill=(255, 255, 255), stroke_width=4 * S, stroke_fill=(20, 0, 40))

img.convert("RGB").save(a.out, quality=95)
print("ok", a.out, img.size)
