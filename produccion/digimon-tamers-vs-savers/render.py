#!/usr/bin/env python3
"""Digimon Tamers vs Savers · TikTok 9:16 (1080x1920, 30 fps, 20 s). Animación procedural, sin IA.
Uso: python3 render.py [salida.mp4]   Requiere: numpy, Pillow, ffmpeg."""
import math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "digimon_tamers-vs-savers_tiktok_9x16.mp4")
W, H, FPS, DUR = 1080, 1920, 30, 20
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F = lambda s: ImageFont.truetype(BOLD, s)
TAM, SAV = (230, 40, 60), (255, 150, 20)     # rojo Tamers / naranja Savers
CY = (60, 200, 255)
clamp = lambda x: max(0.0, min(1.0, x))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 4
def mix(c, k): return tuple(int(v * k) for v in c)

def bg(t):
    img = Image.new("RGB", (W, H), (8, 8, 20)); d = ImageDraw.Draw(img)
    for y in range(0, H, 8):
        k = y / H; d.rectangle([0, y, W, y + 8], fill=(int(10 + 40 * k), int(8 + 14 * k), int(30 + 40 * (1 - k))))
    rnd = random.Random(7)
    for _ in range(70):  # líneas de velocidad
        a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(250, 600) + (t * 900) % 400; r1 = r0 + rnd.uniform(200, 600)
        cx, cy = W / 2, H * 0.48
        d.line([cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1], fill=(70, 70, 120), width=rnd.randint(2, 6))
    return img

def silhouette(d, cx, cy, s, col, flip, kind):
    """Silueta genérica de criatura (polígonos), tintada por equipo."""
    f = -1 if flip else 1
    P = lambda pts: [(cx + f * x * s, cy + y * s) for x, y in pts]
    body = [(-60, 40), (-40, -40), (10, -70), (50, -40), (70, 0), (60, 60), (10, 80), (-50, 80)]
    d.polygon(P(body), fill=col)
    d.polygon(P([(50, -40), (110, -55), (120, -20), (70, 0)]), fill=col)           # cabeza
    d.polygon(P([(-60, 40), (-130, 70), (-60, 70)]), fill=col)                      # cola
    if kind == 0: d.polygon(P([(90, -55), (110, -110), (115, -50)]), fill=col)      # cuerno
    if kind == 1: d.polygon(P([(70, -45), (60, -130), (95, -52)]), fill=col); d.polygon(P([(100, -52), (130, -125), (115, -40)]), fill=col)  # orejas
    if kind == 2: d.polygon(P([(-60, 40), (-150, -30), (-120, 60)]), fill=col)      # cola larga
    d.ellipse([cx + f * 88 * s - 7 * s, cy - 40 * s - 7 * s, cx + f * 88 * s + 7 * s, cy - 40 * s + 7 * s], fill=(255, 255, 255))

def beam(img, x0, x1, y, col, t):
    glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    for i, w in enumerate((70, 44, 22, 10)):
        c = tuple(min(255, int(v * (0.35 + 0.22 * i) + 40 * i)) for v in col)
        g.rounded_rectangle([min(x0, x1), y - w * (1 + 0.08 * math.sin(t * 40)), max(x0, x1), y + w * (1 + 0.08 * math.sin(t * 40))], radius=w, fill=c)
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    from PIL import ImageChops
    return ImageChops.add(img, glow)

def txt(d, text, y, size, col, cx=W // 2, a=1.0, dy=0):
    f = F(size); w = d.textlength(text, font=f)
    d.text((cx - w / 2 + 5, y + dy + 5), text, font=f, fill=(0, 0, 0))
    d.text((cx - w / 2, y + dy), text, font=f, fill=mix(col, a))

def frame(i):
    t = i / FPS; img = bg(t)
    sh = 0
    if 8.0 <= t < 15: sh = int(14 * math.sin(t * 90) * clamp(1 - (t - 8) / 7 + 0.3))
    d = ImageDraw.Draw(img)
    if t < 3.2:
        a = ease(t / 0.5); txt(d, "TAMERS", 520, 200, TAM, a=a, dy=(1 - a) * -200)
        txt(d, "VS", 780, 150, (255, 255, 255), a=ease((t - 0.6) / 0.5))
        txt(d, "SAVERS", 980, 200, SAV, a=ease((t - 1.0) / 0.5), dy=(1 - ease((t - 1.0) / 0.5)) * 200)
        txt(d, "¿QUIÉN GANARÍA?", 1380, 72, (255, 255, 255), a=ease((t - 1.8) / 0.4))
    elif t < 8.0:
        k = ease((t - 3.2) / 0.7)
        txt(d, "TEAM TAMERS", 200, 100, TAM, a=k, dy=(1 - k) * -80)
        for n, (name, kind) in enumerate((("Guilmon", 0), ("Terriermon", 1), ("Renamon", 2))):
            kk = ease((t - 3.6 - n * 0.6) / 0.6); x = -300 + (300 + 250 + n * 40) * kk
            silhouette(d, x, 520 + n * 330, 2.2, mix(TAM, 0.9), False, kind); txt(d, name, 610 + n * 330, 56, (255, 255, 255), cx=int(x + 40), a=kk)
        txt(d, "TEAM SAVERS", 1400, 90, SAV, a=ease((t - 5.4) / 0.6))
        for n, (name, kind) in enumerate((("Agumon", 0), ("Gaomon", 1), ("Lalamon", 2))):
            kk = ease((t - 5.6 - n * 0.4) / 0.5)
            x = W + 300 - (300 + 250 + n * 40) * kk
            silhouette(d, x, 1000 + n * 0, 1.0, mix(SAV, 0.9), True, kind) if False else None
        # Savers en fila inferior
        for n, (name, kind) in enumerate((("Agumon", 0), ("Gaomon", 1), ("Lalamon", 2))):
            kk = ease((t - 5.6 - n * 0.4) / 0.5); x = W + 250 - (W + 250 - (200 + n * 340)) * kk
            silhouette(d, x, 1700, 1.5, mix(SAV, 0.9), True, kind); txt(d, name, 1790, 44, (255, 255, 255), cx=int(x), a=kk)
    elif t < 15:
        p = (t - 8) / 7; lx, rx = 120 + 300 * ease(p * 3), W - 120 - 300 * ease(p * 3)
        mid = W / 2 + 120 * math.sin(t * 5)
        silhouette(d, 150, 900, 2.6, mix(TAM, 0.9), False, 0); silhouette(d, W - 150, 900, 2.6, mix(SAV, 0.9), True, 0)
        img = beam(img, 280, mid, 900, TAM, t); img = beam(img, mid, W - 280, 900, SAV, t); d = ImageDraw.Draw(img)
        r = 70 + 40 * math.sin(t * 30) + 25 * p
        d.ellipse([mid - r, 900 - r, mid + r, 900 + r], fill=(255, 255, 255))
        rr = ((t - 8) * 500) % 700; d.ellipse([mid - rr, 900 - rr, mid + rr, 900 + rr], outline=(255, 255, 255), width=6)
        rnd = random.Random(i)
        for _ in range(40):
            a = rnd.uniform(0, 6.28); r2 = rnd.uniform(60, 420); x = mid + math.cos(a) * r2; y = 900 + math.sin(a) * r2
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=rnd.choice((TAM, SAV, (255, 255, 255))))
        txt(d, "¡CHOQUE DE PODER!", 280, 92, (255, 255, 255), a=ease((t - 8.2) / 0.3))
        txt(d, "PYRO SPHERE  VS  PEPPER BREATH", 1300, 46, CY, a=ease((t - 9) / 0.4))
        if t > 14.5: img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), clamp((t - 14.5) / 0.5))
        d = ImageDraw.Draw(img)
    else:
        a = ease((t - 15) / 0.5)
        txt(d, "¿QUIÉN GANA?", 380, 130, (255, 255, 255), a=a)
        txt(d, "COMENTA", 700, 90, CY, a=ease((t - 15.6) / 0.4))
        txt(d, "TAMERS  🔴", 880, 120, TAM, a=ease((t - 16.1) / 0.4)) if False else txt(d, "TAMERS", 880, 140, TAM, a=ease((t - 16.1) / 0.4))
        txt(d, "o", 1060, 80, (255, 255, 255), a=ease((t - 16.4) / 0.4))
        txt(d, "SAVERS", 1150, 140, SAV, a=ease((t - 16.7) / 0.4))
        txt(d, "SÍGUEME PARA MÁS DIGIMON", 1600, 56, (255, 255, 255), a=ease((t - 17.5) / 0.5))
    if sh: img = img.transform((W, H), Image.AFFINE, (1, 0, sh, 0, 1, sh // 2))
    fade = clamp(t / 0.3) * clamp((DUR - t) / 0.3)
    return img if fade >= 1 else Image.blend(Image.new("RGB", (W, H)), img, fade)

p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "96k", OUT], stdin=subprocess.PIPE)
for i in range(FPS * DUR): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print("OK", OUT)
