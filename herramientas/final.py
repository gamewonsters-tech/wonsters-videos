#!/usr/bin/env python3
"""Final animado de 2 s (1080x1920, 30 fps) con audio: logo que rebota, mascota del juego, ¡JUEGA GRATIS!,
botón verde de Google Play del propio juego y la web. Salida: mp4 listo para concatenar.
Uso: python3 final.py --proj /home/claude/Wonsters --out final_wonsters.mp4"""
import argparse, math, os, random, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
ap = argparse.ArgumentParser(); ap.add_argument("--proj", default="/home/claude/Wonsters"); ap.add_argument("--out", required=True)
a = ap.parse_args(); A = lambda p: os.path.join(a.proj, p)
W, H, FPS, N = 1080, 1920, 30, 60
FONT = A("fonts/LilitaOne-Regular.ttf")
ease = lambda t: 1 - (1 - t) ** 3
def pop(t, t0, d=0.35):  # escala con rebote: 0 -> 1.12 -> 1
    if t < t0: return 0.0
    x = min(1, (t - t0) / d)
    return 1 + 0.12 * math.sin(math.pi * x) * (1 - x) * 2.2 if x < 1 else 1.0 if x >= 1 else 0
def popc(t, t0, d=0.35):
    if t < t0: return 0.0
    x = min(1.0, (t - t0) / d)
    return ease(x) * (1 + 0.15 * math.sin(math.pi * x))

bg = Image.open(A("art/bg/menu.jpg")).convert("RGB")
k = max(W / bg.width, H / bg.height); bg = bg.resize((math.ceil(bg.width * k), math.ceil(bg.height * k)), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(3))
bg = ImageEnhance.Brightness(bg).enhance(0.8).convert("RGBA")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for y in range(H):
    v = 0.55 * (1 - y / 700) ** 1.4 if y < 700 else 0.75 * ((y - 1150) / 770) ** 1.2 if y > 1150 else 0
    d.line([(0, y), (W, y)], fill=(12, 4, 30, int(255 * max(0, v))))
bg = Image.alpha_composite(bg, sh)
# rayos de luz detrás de la mascota
rays = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays); cx, cy = W // 2, 930
for n in range(16):
    ang = n * math.pi / 8; w = 0.08
    dr.polygon([(cx, cy), (cx + math.cos(ang - w) * 1500, cy + math.sin(ang - w) * 1500), (cx + math.cos(ang + w) * 1500, cy + math.sin(ang + w) * 1500)], fill=(255, 210, 120, 28))
rays = rays.filter(ImageFilter.GaussianBlur(12))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
for r in range(520, 0, -8):
    dg.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=(255, 190, 90, int(140 * (1 - r / 520) ** 1.7)))
glow = glow.filter(ImageFilter.GaussianBlur(25))

logo = Image.open(A("art/ui/logo_epico.png")).convert("RGBA"); logo = logo.resize((760, int(logo.height * 760 / logo.width)), Image.LANCZOS)
masc = Image.open(A("art/ui/menu_wonster.png")).convert("RGBA"); masc = masc.crop(masc.getbbox())
masc = masc.resize((820, int(masc.height * 820 / masc.width)), Image.LANCZOS)

def text_img(txt, size, c_top, c_bot, stroke=(45, 8, 0)):
    f = ImageFont.truetype(FONT, size); tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = int(tmp.textlength(txt, font=f)); sw = max(6, size // 11); w, h = tw + 4 * sw + 20, int(size * 1.35) + 4 * sw
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((2 * sw + 10, sw), txt, font=f, fill=255)
    s = Image.new("L", (w, h), 0); ImageDraw.Draw(s).text((2 * sw + 10, sw), txt, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (w, h), (0, 0, 0, 170)), (0, 8), s.filter(ImageFilter.GaussianBlur(8)))
    out.paste(Image.new("RGBA", (w, h), stroke + (255,)), (0, 0), s)
    g = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(g); bb = m.getbbox()
    for y in range(h):
        t = min(1, max(0, (y - bb[1]) / max(1, bb[3] - bb[1]))); gd.line([(0, y), (w, y)], fill=tuple(int(c_top[i] * (1 - t) + c_bot[i] * t) for i in range(3)) + (255,))
    out.paste(g, (0, 0), m); return out
juega = text_img("¡JUEGA GRATIS!", 124, (255, 246, 190), (255, 196, 40))
web = text_img("wonsters.pages.dev", 66, (200, 245, 255), (110, 215, 255), stroke=(10, 20, 60))
# botón verde del juego estirado en 3 trozos (sin deformar las esquinas)
b = Image.open(A("art/ui/btn_verde.png")).convert("RGBA"); bw, bh = 600, int(182 * 600 / 280 * 0.55)
bs = b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS); e = bs.width // 3
btn = Image.new("RGBA", (bw, bh)); btn.alpha_composite(bs.crop((0, 0, e, bh)), (0, 0)); btn.alpha_composite(bs.crop((bs.width - e, 0, bs.width, bh)), (bw - e, 0))
btn.alpha_composite(bs.crop((e, 0, bs.width - e, bh)).resize((bw - 2 * e, bh)), (e, 0))
db = ImageDraw.Draw(btn); f = ImageFont.truetype(FONT, 74); lab = "Google Play"; tw = db.textlength(lab, font=f)
x0 = (bw - tw - 70) / 2; ty = bh * 0.44 - 44
db.polygon([(x0, ty + 18), (x0, ty + 78), (x0 + 50, ty + 48)], fill=(255, 255, 255), outline=(20, 70, 30), width=4)
db.text((x0 + 70, ty), lab, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(20, 80, 30))

random.seed(3); stars = [(random.uniform(60, W - 60), random.uniform(300, 1500), random.uniform(0, 6.28), random.uniform(3, 7)) for _ in range(45)]
def put(img, im, cx, cy, s, alpha=1.0):
    if s <= 0.01: return
    im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if alpha < 1: im2.putalpha(im2.split()[3].point(lambda v: int(v * alpha)))
    img.alpha_composite(im2, (int(cx - im2.width / 2), int(cy - im2.height / 2)))
tmp = tempfile.mkdtemp()
for i in range(N):
    t = i / FPS; img = bg.copy()
    rr = rays.rotate(t * 12, center=(cx, cy)); img = Image.alpha_composite(img, rr); img = Image.alpha_composite(img, glow)
    # mascota: sube y aparece
    x = ease(min(1, t / 0.45)); put(img, masc, cx, 960 + (1 - x) * 160, 0.85 + 0.15 * x + 0.015 * math.sin(t * 6), x)
    put(img, logo, cx, 420, popc(t, 0.0, 0.4))
    put(img, juega, cx, 1335, popc(t, 0.35, 0.35))
    put(img, btn, cx, 1500, popc(t, 0.55, 0.35) * (1 + (0.04 * math.sin((t - 0.9) * 9) if t > 0.9 else 0)))
    put(img, web, cx, 1640, popc(t, 0.7, 0.3))
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sp)
    for (sx, sy, ph, r) in stars:
        v = max(0, math.sin(t * 7 + ph)); rr_ = r * v
        if rr_ > 0.5:
            ds.polygon([(sx, sy - rr_ * 3), (sx + rr_ * 0.6, sy), (sx, sy + rr_ * 3), (sx - rr_ * 0.6, sy)], fill=(255, 250, 220, int(230 * v)))
            ds.polygon([(sx - rr_ * 3, sy), (sx, sy + rr_ * 0.6), (sx + rr_ * 3, sy), (sx, sy - rr_ * 0.6)], fill=(255, 250, 220, int(230 * v)))
    img = Image.alpha_composite(img, sp)
    img.convert("RGB").save(f"{tmp}/f{i:03d}.png")
au = A("audio")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/f%03d.png", "-i", f"{au}/menu.mp3", "-i", f"{au}/moneda.wav", "-i", f"{au}/victoria.wav",
    "-filter_complex", "[1:a]atrim=0:2,volume=0.5,afade=t=in:d=0.1,afade=t=out:st=1.6:d=0.4[m];[2:a]adelay=350|350[c];[3:a]volume=0.8[v];[m][c][v]amix=inputs=3:normalize=0:duration=first,aresample=44100[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-t", "2", a.out], check=True)
print("ok", a.out)
