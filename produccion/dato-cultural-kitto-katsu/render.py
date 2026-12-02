#!/usr/bin/env python3
"""Dato cultural · Kitto Katsu (Japon) · TikTok 9:16, 1080x1920, 30 fps, 21 s. Dibujos animados.
Uso: python3 render.py [salida.mp4] [voz.mp3 opcional]. Requiere numpy, Pillow, ffmpeg."""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "dato_cultural_kitto-katsu_9x16.mp4")
VOZ = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS, DUR = 1080, 1920, 30, 21
FD = os.path.join(ROOT, "docs", "fuente", "fuentes")
SORA = lambda s: ImageFont.truetype(os.path.join(FD, "Sora-recorte.ttf"), max(8, int(s)))
JP = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", max(8, int(s)))
SKIN, HAIR, NAVY, RED, GOLD, INK = (255, 213, 170), (35, 30, 45), (40, 60, 120), (225, 35, 45), (240, 190, 90), (30, 25, 40)

def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0., min(1., t)); c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
SC = [(0, 3.5), (3.5, 8.5), (8.5, 14), (14, 19), (19, 21)]
BGS = [(255, 200, 60), (60, 70, 140), (225, 45, 55), (255, 170, 90), (30, 30, 50)]

def text(d, xy, s, f, fill=(255, 255, 255), stroke=INK, sw=10, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)

def pop(t0, t, dur=0.45): return back((t - t0) / dur) if t >= t0 else 0.0

def stars(d, t, cx, cy, n=8, r=330):
    for i in range(n):
        a = i / n * 6.283 + t * 1.2; rr = r + 25 * math.sin(t * 5 + i)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a); s = 26 + 8 * math.sin(t * 7 + i * 2)
        pts = [(x + s * (1 if k % 2 == 0 else .4) * math.cos(k * math.pi / 4), y + s * (1 if k % 2 == 0 else .4) * math.sin(k * math.pi / 4)) for k in range(8)]
        d.polygon(pts, fill=(255, 245, 140), outline=INK)

def bar(d, cx, cy, ang, scale=1.0):
    """Barrita de chocolate generica (envoltorio rojo, 4 dedos de oblea)."""
    scale = max(scale, 0.05); w, h = 520 * scale, 190 * scale
    img = Image.new("RGBA", (int(w + 40), int(h + 40)), (0, 0, 0, 0)); g = ImageDraw.Draw(img)
    g.rounded_rectangle((20, 20, w + 20, h + 20), 26, fill=RED, outline=INK, width=8)
    g.rounded_rectangle((20 + w * .08, 20 + h * .18, 20 + w * .92, 20 + h * .82), 18, fill=(255, 255, 255), outline=INK, width=5)
    g.text((20 + w / 2, 20 + h / 2), "きっと勝つ", font=JP(int(70 * scale)), fill=RED, anchor="mm")
    img = img.rotate(ang, expand=True, resample=Image.BICUBIC)
    return img, (int(cx - img.width / 2), int(cy - img.height / 2))

def student(d, cx, cy, t, mood, hold=None):
    bob = 10 * math.sin(t * 4)
    cy += bob
    d.rounded_rectangle((cx - 190, cy + 170, cx + 190, cy + 560), 70, fill=NAVY, outline=INK, width=8)       # cuerpo
    d.polygon([(cx - 55, cy + 170), (cx + 55, cy + 170), (cx, cy + 260)], fill=(255, 255, 255), outline=INK)   # camisa
    d.ellipse((cx - 190, cy - 190, cx + 190, cy + 190), fill=SKIN, outline=INK, width=8)                    # cabeza
    d.pieslice((cx - 200, cy - 215, cx + 200, cy + 60), 180, 360, fill=HAIR, outline=INK, width=8)          # pelo
    for ex in (-80, 80):
        blink = (t * 1.1) % 3 < 0.12
        if mood == "happy" or blink:
            d.arc((cx + ex - 38, cy - 35, cx + ex + 38, cy + 35), 200, 340, fill=INK, width=10)
        else:
            d.ellipse((cx + ex - 30, cy - 40, cx + ex + 30, cy + 30), fill="white", outline=INK, width=6)
            ox = 6 * math.sin(t * 2) if mood == "worry" else 0
            d.ellipse((cx + ex - 12 + ox, cy - 22, cx + ex + 12 + ox, cy + 8), fill=INK)
    if mood == "worry":
        d.line((cx - 120, cy - 85, cx - 45, cy - 62), fill=INK, width=9); d.line((cx + 120, cy - 85, cx + 45, cy - 62), fill=INK, width=9)
        d.arc((cx - 55, cy + 80, cx + 55, cy + 150), 200, 340, fill=INK, width=10)
        for k in range(3):                                         # gotas de sudor
            p = (t * 1.3 + k / 3) % 1; x = cx + 215 + 18 * k; y = cy - 120 + p * 260
            d.ellipse((x - 14, y - 22, x + 14, y + 16), fill=(120, 200, 255), outline=INK, width=4)
    elif mood == "happy":
        d.chord((cx - 85, cy + 55, cx + 85, cy + 170), 0, 180, fill=(190, 60, 70), outline=INK, width=8)
        for ex in (-125, 125): d.ellipse((cx + ex - 35, cy + 35, cx + ex + 35, cy + 85), fill=(255, 150, 150))
    else:
        d.chord((cx - 70, cy + 70, cx + 70, cy + 150), 0, 180, fill=(190, 60, 70), outline=INK, width=8)
    return cx, cy

def frame(i):
    t = i / FPS
    k = next(n for n, (a, b) in enumerate(SC) if a <= t < b); a, b = SC[k]; lt = t - a
    bg = BGS[k]; im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    for n in range(14):                                                    # rayas de fondo suaves
        x = (n * 170 + t * 40) % (W + 340) - 170
        d.polygon([(x, 0), (x + 90, 0), (x - 300 + 90, H), (x - 300, H)], fill=tuple(min(255, c + 14) for c in bg))
    sw = (a + 0.0) and 1
    if k == 0:
        d.ellipse((W / 2 - 330, 1180 - 330, W / 2 + 330, 1180 + 330), fill=(255, 225, 120), outline=INK, width=8)
        s = ease(lt / 0.6); img, pos = bar(d, W / 2, 1180 + 30 * math.sin(t * 5), 12 * math.sin(t * 3), 1.0 * s + 1e-3); im.paste(img, pos, img)
        for n, ch in enumerate("???"):
            text(d, (250 + n * 290, 760 + 40 * math.sin(t * 4 + n)), ch, SORA(190), (255, 255, 255))
        for n, line in enumerate(["¿POR QUÉ EN JAPÓN", "REGALAN CHOCOLATES", "ANTES DE UN EXAMEN?"]):
            sc = pop(0.25 + n * 0.35, lt); f = SORA(max(10, int(86 * sc)))
            text(d, (W / 2, 250 + n * 130), line, f, (255, 255, 255) if n < 2 else (255, 240, 120))
    elif k == 1:
        d.rectangle((0, 1450, W, H), fill=(95, 60, 40))                     # escritorio
        student(d, W / 2, 800, t, "worry")
        d.rectangle((W / 2 - 280, 1330, W / 2 + 280, 1520), fill="white", outline=INK, width=8)
        for n in range(4): d.line((W / 2 - 230, 1375 + n * 38, W / 2 + 230 - (n % 2) * 90, 1375 + n * 38), fill=(120, 120, 140), width=8)
        text(d, (W / 2 + 230, 1360), "?", SORA(110), (255, 90, 90))
        sc = pop(0.2, lt); text(d, (W / 2, 330), "EXAMEN", SORA(max(10, int(150 * sc))), (255, 255, 255))
        sc = pop(0.9, lt); text(d, (W / 2, 480), "MAÑANA…", SORA(max(10, int(120 * sc))), (255, 220, 90))
    elif k == 2:
        stars(d, t, W / 2, 1000, 10, 380)
        s = ease(lt / 0.5); img, pos = bar(d, W / 2, 1000 + 20 * math.sin(t * 4), 8 * math.sin(t * 2.5), 1.35 * s + 1e-3); im.paste(img, pos, img)
        sc = pop(0.2, lt); text(d, (W / 2, 330), "KITTO KATSU", SORA(max(10, int(120 * sc))), (255, 255, 255))
        sc = pop(1.2, lt); text(d, (W / 2, 470), "= ¡SEGURO GANARÁS!", SORA(max(10, int(74 * sc))), (255, 235, 120))
        sc = pop(2.8, lt); text(d, (W / 2, 1450), "¡SUENA COMO", SORA(max(10, int(86 * sc))), (255, 255, 255))
        sc = pop(3.3, lt); text(d, (W / 2, 1580), "“KIT KAT”!", SORA(max(10, int(150 * sc))), (255, 240, 120))
    elif k == 3:
        stars(d, t, W / 2, 900, 12, 420)
        cx, cy = student(d, W / 2, 900, t, "happy")
        img, pos = bar(d, cx + 230, cy + 420, -25 + 6 * math.sin(t * 5), 0.8); im.paste(img, pos, img)
        sc = pop(0.2, lt); text(d, (W / 2, 330), "¡AMULETO DE", SORA(max(10, int(100 * sc))), (255, 255, 255))
        sc = pop(0.6, lt); text(d, (W / 2, 460), "BUENA SUERTE!", SORA(max(10, int(110 * sc))), (255, 240, 120))
        sc = pop(1.6, lt); text(d, (W / 2, 1640), "¿LO REGALARÍAS?", SORA(max(10, int(86 * sc))), (255, 255, 255))
    else:
        sc = pop(0.1, lt); text(d, (W / 2, 780), "DATO", SORA(max(10, int(190 * sc))), (255, 255, 255))
        sc = pop(0.3, lt); text(d, (W / 2, 960), "CURIOSO", SORA(max(10, int(190 * sc))), (255, 220, 90))
        sc = pop(0.6, lt); text(d, (W / 2, 1180), "JAPÓN", SORA(max(10, int(90 * sc))), (255, 255, 255))
        sc = pop(1.0, lt); text(d, (W / 2, 1450), "¡SÍGUEME PARA MÁS!", SORA(max(10, int(70 * sc))), (255, 255, 255))
    f = min(1., t / 0.2, (DUR - t) / 0.3)
    if f < 1: im = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), im, max(0., f))
    return im

def audio(path):
    sr = 44100; n = DUR * sr; tt = np.arange(n) / sr; x = np.zeros(n)
    notes = [261.63, 293.66, 329.63, 392.0, 440.0]; seq = [0, 2, 4, 2, 3, 1, 2, 0]
    for b in range(int(DUR / 0.375) + 1):
        s = int(b * 0.375 * sr); L = int(0.3 * sr); e = min(n, s + L)
        if s >= n: break
        f = notes[seq[b % 8]] * (0.5 if b % 8 == 0 else 1); tl = np.arange(e - s) / sr
        x[s:e] += 0.07 * np.sin(2 * np.pi * f * tl) * np.exp(-tl * 9)
    for a, _ in SC:                                                         # pop de cada escena
        s = int(a * sr); L = int(.25 * sr); e = min(n, s + L); tl = np.arange(e - s) / sr
        if s < n: x[s:e] += 0.2 * np.sin(2 * np.pi * (500 + 1800 * tl) * tl) * np.exp(-tl * 14)
    for a in (11.3,):                                                       # ding de "Kit Kat"
        s = int(a * sr); tl = np.arange(int(.8 * sr)) / sr; x[s:s + len(tl)] += 0.18 * np.sin(2 * np.pi * 1318 * tl) * np.exp(-tl * 5)
    x *= np.minimum(1, np.minimum(tt / .3, (DUR - tt) / .8)); x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32000).astype("<i2").tobytes())

wav = os.path.join(HERE, "_musica.wav"); audio(wav)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav]
if VOZ: cmd += ["-i", VOZ, "-filter_complex", "[1:a]volume=0.35[m];[2:a]volume=1.4[v];[m][v]amix=inputs=2:duration=first[a]", "-map", "0:v", "-map", "[a]"]
else: cmd += ["-map", "0:v", "-map", "1:a"]
cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", str(DUR), "-movflags", "+faststart", OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(DUR * FPS): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); os.remove(wav); print("OK", OUT)
