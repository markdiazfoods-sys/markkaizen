#!/usr/bin/env python3
"""Pieza viral 02 - "Ember x Frost" (lore OC de rivales), TikTok 9:16.

Formato inspirado en las ediciones "lore / OC" de TikTok: dos rivales de colegio
en siluetas planas, cortes al beat y palabras gigantes con degradado.
Personajes, música (sintetizada aquí) y textos son originales.

Uso:  python3 render.py [salida.mp4]
Necesita: Pillow, numpy, ffmpeg en PATH.
"""
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "rivales_ember_x_frost_9x16.mp4"

W, H, FPS = 720, 1280, 30
K = 2                       # supersampling: se dibuja a 1440x2560
BPM = 120
BEAT = 60 / BPM             # 0.5 s
DUR = 25.0
NFR = int(DUR * FPS)
SR = 44100
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
IMPACTS = [8, 16, 32, 44]   # beats con golpe fuerte (flash + temblor)

EMBER_HAIR = (255, 92, 54)
EMBER_ACC = (255, 196, 60)
FROST_HAIR = (214, 232, 255)
FROST_ACC = (70, 180, 255)
SUIT = (14, 14, 20)
SKIN = (246, 246, 250)


# ---------------------------------------------------------------- audio
def synth_audio(path):
    n = int((DUR + 0.5) * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    rng = np.random.default_rng(7)

    def add(sig, t, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i >= n:
            return
        sig = sig[: n - i] * gain
        L[i:i + len(sig)] += sig * (1 - max(pan, 0))
        R[i:i + len(sig)] += sig * (1 + min(pan, 0))

    def env(d, k):
        t = np.arange(int(d * SR)) / SR
        return t, np.exp(-t * k)

    t, e = env(0.45, 9)
    kick = np.sin(2 * np.pi * (45 * t + 90 / 18 * (1 - np.exp(-t * 18)))) * e
    t, e = env(0.25, 18)
    snare = (rng.standard_normal(len(t)) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.5) * e
    t, e = env(0.05, 80)
    hat = np.diff(np.concatenate([[0], rng.standard_normal(len(t))])) * e * 0.35
    t, e = env(2.5, 1.6)
    crash = np.diff(np.concatenate([[0], rng.standard_normal(len(t))])) * e * 0.5
    t, e = env(1.6, 2.2)
    boom = (np.sin(2 * np.pi * (38 * t + 60 * (1 - np.exp(-t * 6)) / 6)) + rng.standard_normal(len(t)) * 0.15 * np.exp(-t * 10)) * e

    roots = [55.0, 43.65, 65.41, 49.0]          # Am F C G
    A4, C5, D5, E5, G5, A5 = 440, 523.25, 587.33, 659.25, 783.99, 880
    lead = [A5, None, E5, None, G5, E5, None, D5, E5, None, C5, None, D5, None, A4, None]

    def bass_note(f, d=0.24):
        t = np.arange(int(d * SR)) / SR
        saw = 2 * ((t * f) % 1) - 1
        sig = np.tanh(saw * 1.5 + np.sin(2 * np.pi * f * t))
        return sig * np.exp(-t * 6) * np.minimum(1, t * 400)

    def pluck(f, d=0.22):
        t = np.arange(int(d * SR)) / SR
        sq = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * 2 * t) * 0.3
        return sq * np.exp(-t * 14) * np.minimum(1, t * 600)

    total_beats = 46
    for b in range(total_beats):
        tb = b * BEAT
        breakdown = 40 <= b < 44
        if b < 44 and not breakdown:
            add(kick, tb, 1.0)
        if b >= 8 and b % 2 == 1 and b < 44 and not breakdown:
            add(snare, tb, 0.55, 0.05)
        if b < 44:
            for h in range(2):
                add(hat, tb + h * BEAT / 2, 0.5 if h else 0.3, -0.3)
        if b < 44:
            root = roots[(b // 4) % 4]
            for h in range(2):
                add(bass_note(root * (2 if h else 1)), tb + h * BEAT / 2, 0.42)
        if 4 <= b < 44:
            for h in range(2):
                step = ((b % 8) * 2 + h)
                f = lead[step]
                if f:
                    g = 0.16 if not breakdown else 0.22
                    add(pluck(f), tb + h * BEAT / 2, g, -0.4)
                    add(pluck(f), tb + h * BEAT / 2 + 0.19, g * 0.45, 0.5)   # eco
    # redoble + subida antes del golpe del beat 32
    for i in range(16):
        add(snare, 28 * BEAT + i * BEAT / 4, 0.18 + 0.03 * i, 0.05)
    t = np.arange(int(4 * BEAT * SR)) / SR
    riser = rng.standard_normal(len(t)) * (t / t[-1]) ** 2 * 0.25
    riser = np.convolve(riser, np.ones(6) / 6, mode="same")
    add(riser, 28 * BEAT, 1.0)
    for b in IMPACTS:
        add(crash, b * BEAT, 0.7, 0.2)
        add(boom, b * BEAT, 0.9 if b in (32, 44) else 0.5)
    # final: acorde largo
    t = np.arange(int(3 * SR)) / SR
    chord = sum(np.sin(2 * np.pi * f * t) for f in (220, 261.63, 329.63, 440)) * np.exp(-t * 1.3) * 0.12
    add(chord, 44 * BEAT, 1.0)

    # sidechain suave con el bombo
    duck = np.ones(n)
    for b in range(44):
        if 40 <= b < 44:
            continue
        i = int(b * BEAT * SR)
        d = int(0.18 * SR)
        duck[i:i + d] *= np.linspace(0.55, 1, d)[: max(0, min(d, n - i))]
    L *= duck
    R *= duck
    mx = max(np.abs(L).max(), np.abs(R).max())
    L, R = np.tanh(L / mx * 1.3) * 0.9, np.tanh(R / mx * 1.3) * 0.9
    data = (np.stack([L, R], 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


# ---------------------------------------------------------------- dibujo
class D:
    """ImageDraw con coordenadas en espacio 720x1280 (escala K)."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def s(self, pts):
        return [(x * K, y * K) for x, y in pts]

    def rect(self, x0, y0, x1, y1, fill, r=0):
        if r:
            self.d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=fill)
        else:
            self.d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=fill)

    def poly(self, pts, fill):
        self.d.polygon(self.s(pts), fill=fill)

    def line(self, pts, fill, w):
        self.d.line(self.s(pts), fill=fill, width=int(w * K), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.circle(x, y, w / 2, fill)

    def circle(self, x, y, r, fill):
        self.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=fill)


def vgrad(top, bot):
    t = np.linspace(0, 1, H * K)[:, None, None]
    a = np.array(top, float)[None, None, :]
    b = np.array(bot, float)[None, None, :]
    arr = np.broadcast_to(a + (b - a) * t, (H * K, W * K, 3)).astype(np.uint8)
    return Image.fromarray(arr.copy(), "RGB")


_BG = {}


def bg(name, top, bot):
    if name not in _BG:
        _BG[name] = vgrad(top, bot)
    return _BG[name].copy()


def glow(img, x0, y0, x1, y1, color, rad=60, alpha=120):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(rad * K / 2))
    img.paste(layer, (0, 0), layer)


def limb(x, y, a1, a2, l1, l2, dirn):
    r1, r2 = math.radians(a1), math.radians(a2)
    ex, ey = x + math.sin(r1) * l1 * dirn, y + math.cos(r1) * l1
    hx, hy = ex + math.sin(r2) * l2 * dirn, ey + math.cos(r2) * l2
    return [(x, y), (ex, ey), (hx, hy)]


POSES = {
    "stand": dict(near=(8, 4), far=(-8, -4), legs=0),
    "hip": dict(near=(55, -60), far=(-8, -4), legs=0),        # mano en la cadera
    "point": dict(near=(95, 92), far=(-10, -4), legs=0),       # señala al frente
    "write": dict(near=(150, 175), far=(-6, -2), legs=0),      # escribe en la pizarra
    "push": dict(near=(70, 150), far=(-5, -2), legs=0),
    "cross": dict(near=(60, 160), far=(40, 175), legs=0),      # brazos cruzados
}


def character(dr, x, y, s, kind, pose="stand", dirn=1, walk=None, sit=False, arm_override=None):
    p = POSES[pose]
    lw = 17 * s
    hip = (x, y - (95 if sit else 140) * s)
    sh = (x, y - (190 if sit else 235) * s)
    acc = EMBER_ACC if kind == "ember" else FROST_ACC
    hair = EMBER_HAIR if kind == "ember" else FROST_HAIR
    # piernas
    if sit:
        for off in (-6, 6):
            k = (hip[0] + 55 * s * dirn + off * s, hip[1] + 4 * s)
            dr.line([(hip[0] + off * s, hip[1]), k, (k[0] + 4 * s * dirn, y)], SUIT, lw)
    else:
        sw = 0 if walk is None else math.sin(walk) * 26
        for sgn in (1, -1):
            pts = limb(hip[0], hip[1], sgn * sw, sgn * sw * 0.6 - (abs(sw) * 0.3 if sgn > 0 else 0), 70 * s, 72 * s, dirn)
            dr.line(pts, SUIT, lw)
            dr.line([pts[-1], (pts[-1][0] + 14 * s * dirn, pts[-1][1])], SUIT, lw * 0.8)
    # brazo trasero
    far = arm_override.get("far", p["far"]) if arm_override else p["far"]
    pts = limb(sh[0] - 4 * s * dirn, sh[1] + 8 * s, far[0], far[1], 52 * s, 50 * s, dirn)
    dr.line(pts, (8, 8, 12), lw * 0.85)
    dr.circle(*pts[-1], 8 * s, (220, 220, 228))
    # pelo largo (detrás)
    hx, hy = x + 2 * s * dirn, y - (240 if sit else 285) * s
    if kind == "ember":
        dr.poly([(hx - 30 * s * dirn, hy - 10 * s), (hx + 24 * s * dirn, hy - 22 * s), (hx + 10 * s * dirn, hy + 30 * s),
                 (hx - 34 * s * dirn, hy + 95 * s), (hx - 46 * s * dirn, hy + 40 * s)], hair)
    # torso
    dr.poly([(sh[0] - 22 * s, sh[1]), (sh[0] + 22 * s, sh[1]), (hip[0] + 17 * s, hip[1] + 6 * s), (hip[0] - 17 * s, hip[1] + 6 * s)], SUIT)
    dr.line([(sh[0] + 5 * s * dirn, sh[1] + 6 * s), (hip[0] + 4 * s * dirn, hip[1])], acc, 3 * s)
    # cuello y cabeza
    dr.line([(sh[0], sh[1] - 4 * s), (hx, hy + 20 * s)], SKIN, 9 * s)
    dr.circle(hx, hy, 27 * s, SKIN)
    if kind == "ember":
        dr.poly([(hx - 28 * s, hy - 4 * s), (hx - 20 * s, hy - 24 * s), (hx + 4 * s, hy - 31 * s), (hx + 26 * s, hy - 16 * s),
                 (hx + 28 * s * dirn * 0 + 18 * s * dirn, hy + 2 * s), (hx + 2 * s * dirn, hy - 12 * s)], hair)
    else:
        spikes = [(-30, -2), (-24, -30), (-12, -18), (-4, -42), (6, -22), (18, -36), (22, -14), (34, -20), (28, 0), (0, -12)]
        dr.poly([(hx + a * s * dirn, hy + b * s) for a, b in spikes], hair)
        # brazalete
        dr.line([(sh[0] - 18 * s * dirn, sh[1] + 30 * s), (sh[0] - 6 * s * dirn, sh[1] + 34 * s)], FROST_ACC, 9 * s)
    # brazo delantero
    near = arm_override.get("near", p["near"]) if arm_override else p["near"]
    pts = limb(sh[0] + 6 * s * dirn, sh[1] + 8 * s, near[0], near[1], 52 * s, 50 * s, dirn)
    dr.line(pts, (24, 24, 32), lw * 0.85)
    dr.circle(*pts[-1], 8.5 * s, SKIN)
    return pts[-1]


# ---------------------------------------------------------------- texto
_TXT = {}
STYLES = {
    "gold": ((255, 246, 190), (255, 140, 20), (40, 18, 0)),
    "ice": ((255, 255, 255), (60, 150, 255), (0, 16, 48)),
    "fire": ((255, 230, 160), (255, 60, 40), (50, 6, 0)),
    "white": ((255, 255, 255), (190, 196, 210), (10, 10, 16)),
}


def word_layer(text, size, style):
    key = (text, size, style)
    if key in _TXT:
        return _TXT[key]
    f = ImageFont.truetype(FONT, int(size * K))
    top, bot, stroke = STYLES[style]
    sw = max(3, int(size * K * 0.06))
    x0, y0, x1, y1 = f.getbbox(text, stroke_width=sw)
    w, h = x1 - x0 + 40, y1 - y0 + 40
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((20 - x0, 20 - y0), text, font=f, fill=255)
    smask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(smask).text((20 - x0, 20 - y0), text, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    t = np.linspace(0, 1, h)[:, None, None]
    a, b = np.array(top, float), np.array(bot, float)
    tt = np.clip((t - 0.25) * 1.6, 0, 1)
    grad = (a + (b - a) * tt) * np.ones((1, w, 1))
    band = np.exp(-((t - 0.5) * 18) ** 2) * 60      # brillo metálico
    grad = np.clip(grad + band, 0, 255).astype(np.uint8)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow.putalpha(smask.filter(ImageFilter.GaussianBlur(10)))
    out.alpha_composite(shadow, (0, 8))
    out.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (w, h), stroke).split(), smask)))
    out.alpha_composite(Image.merge("RGBA", (*Image.fromarray(grad, "RGB").split(), mask)))
    _TXT[key] = out
    return out


def put_word(img, text, x, y, size, style, age, rot=0):
    """Palabra con 'pop' (escala de 1.5 a 1.0 en ~0.15 s)."""
    if age < 0:
        return
    lay = word_layer(text, size, style)
    sc = 1 + 0.5 * math.exp(-age * 16)
    a = min(1, age * 14)
    w, h = int(lay.width * sc), int(lay.height * sc)
    lay = lay.resize((w, h), Image.BILINEAR)
    if rot:
        lay = lay.rotate(rot, expand=True, resample=Image.BILINEAR)
    if a < 1:
        lay = lay.copy()
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (int(x * K - lay.width / 2), int(y * K - lay.height / 2)), lay)


# ---------------------------------------------------------------- escenarios
def windows_wall(dr, img, x0, y0, cols, rows, cw, ch, gap, lit, seed):
    rng = np.random.default_rng(seed)
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * (cw + gap), y0 + r * (ch + gap)
            on = rng.random() < lit
            col = (255, 214, 140) if on else (34, 44, 60)
            dr.rect(x, y, x + cw, y + ch, col)
            if on:
                dr.rect(x, y + ch * 0.55, x + cw, y + ch, (230, 170, 90))


def classroom(img, dr, tint=(40, 70, 70), lights=(150, 200, 190)):
    # pared, ventanal y suelo
    for i in range(3):
        x = 60 + i * 210
        dr.rect(x, 210, x + 180, 640, (28, 40, 44))
        dr.rect(x + 8, 218, x + 172, 632, lights)
        dr.rect(x + 86, 218, x + 94, 632, (28, 40, 44))
        dr.rect(x + 8, 420, x + 172, 428, (28, 40, 44))
    glow(img, 60, 210, 660, 640, lights, 90, 70)
    dr.rect(0, 930, 720, 1280, (16, 20, 22))
    dr.rect(0, 926, 720, 934, (60, 70, 72))


def desk(dr, x, y, w=260):
    dr.rect(x - w / 2, y, x + w / 2, y + 18, (92, 62, 40))
    dr.rect(x - w / 2 + 10, y + 18, x - w / 2 + 22, y + 150, (60, 60, 66))
    dr.rect(x + w / 2 - 22, y + 18, x + w / 2 - 10, y + 150, (60, 60, 66))


def chair(dr, x, y, dirn):
    dr.rect(x - 34, y, x + 34, y + 12, (80, 54, 36))
    dr.rect(x - 34 * dirn - 6, y - 110, x - 34 * dirn + 6, y + 120, (60, 60, 66))
    dr.rect(x + 28 * dirn - 4, y + 12, x + 28 * dirn + 4, y + 120, (60, 60, 66))


def lockers(dr, x0, x1, y0, y1, col=(58, 78, 88)):
    n = int((x1 - x0) // 70)
    for i in range(n):
        x = x0 + i * 70
        dr.rect(x + 3, y0, x + 67, y1, col)
        for j in range(4):
            dr.rect(x + 18, y0 + 20 + j * 9, x + 52, y0 + 24 + j * 9, (30, 40, 46))
        dr.rect(x + 52, y0 + (y1 - y0) / 2, x + 58, y0 + (y1 - y0) / 2 + 24, (190, 200, 206))


def paper(img, cx, cy, ang, score, name, accent):
    pw, ph = 330, 430
    lay = Image.new("RGBA", (pw * K, ph * K), (0, 0, 0, 0))
    d = D(lay)
    d.rect(0, 0, pw, ph, (246, 242, 230))
    f = ImageFont.truetype(FONT, 22 * K)
    d.d.text((22 * K, 18 * K), name, font=f, fill=(40, 40, 50))
    for i in range(11):
        y = 70 + i * 30
        d.rect(24, y, 24 + (220 if i % 3 else 170), y + 4, (170, 170, 180))
        d.line([(270, y - 6), (280, y + 4), (300, y - 14)], (200, 40, 40), 4)
    d.d.ellipse([90 * K, 150 * K, 240 * K, 270 * K], outline=(210, 30, 30), width=6 * K)
    fs = ImageFont.truetype(FONT, 64 * K)
    tw = d.d.textlength(score, font=fs)
    d.d.text((165 * K - tw / 2, 168 * K), score, font=fs, fill=(210, 30, 30))
    f2 = ImageFont.truetype(FONT, 22 * K)
    d.d.text((150 * K, 238 * K), "/100", font=f2, fill=(210, 30, 30))
    d.rect(0, 0, pw, 8, accent)
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.putalpha(lay.getchannel("A").point(lambda v: v // 2).filter(ImageFilter.GaussianBlur(14)))
    img.paste(sh, (int(cx * K - lay.width / 2 + 16), int(cy * K - lay.height / 2 + 22)), sh)
    img.paste(lay, (int(cx * K - lay.width / 2), int(cy * K - lay.height / 2)), lay)


def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


# ---------------------------------------------------------------- escenas
def scene(t):
    b = t / BEAT
    def age(beat):
        return t - beat * BEAT

    if b < 4:                                     # 1. fachada nocturna
        img = bg("night", (10, 14, 34), (40, 36, 58))
        dr = D(img)
        dr.circle(560, 150, 46, (250, 244, 220))
        glow(img, 500, 90, 620, 210, (255, 240, 200), 60, 90)
        dr.rect(60, 300, 660, 1000, (52, 58, 78))
        windows_wall(dr, img, 90, 400, 7, 7, 54, 60, 28, 0.35, 3)
        dr.rect(300, 260, 420, 300, (52, 58, 78))
        dr.rect(290, 250, 430, 310, (52, 58, 78))
        dr.circle(360, 330, 34, (236, 236, 240))
        dr.line([(360, 330), (360, 306)], (30, 30, 40), 4)
        dr.line([(360, 330), (378, 338)], (30, 30, 40), 4)
        dr.rect(0, 1000, 720, 1280, (14, 14, 22))
        glow(img, 200, 900, 520, 1040, (255, 220, 160), 80, 90)
        z = 1 + 0.05 * b / 4
        character(dr, 240, 1150, 1.25 * z, "ember", "hip", 1)
        character(dr, 470, 1150, 1.25 * z, "frost", "stand", -1)
        put_word(img, "DOS", 360, 560, 150, "white", age(0))
        if b >= 2:
            img2 = img
            put_word(img2, "RIVALES", 360, 720, 120, "fire", age(2))
        return img
    if b < 8:                                     # 2. pantalla dividida
        img = bg("split", (20, 24, 36), (20, 24, 36))
        dr = D(img)
        dr.rect(0, 0, 720, 636, (36, 26, 20))
        dr.rect(110, 90, 610, 600, (255, 196, 110))
        glow(img, 110, 90, 610, 600, (255, 170, 80), 80, 110)
        character(dr, 360 - 30 * ease(age(4) * 2), 640, 1.55, "ember", "hip", 1)
        dr.rect(0, 644, 720, 1280, (14, 22, 40))
        dr.rect(110, 700, 610, 1220, (80, 150, 255))
        glow(img, 110, 700, 610, 1220, (60, 130, 255), 80, 110)
        character(dr, 360 + 30 * ease(age(6) * 2), 1250, 1.55, "frost", "cross", -1)
        dr.rect(0, 636, 720, 644, (0, 0, 0))
        put_word(img, "ELLA", 360, 560, 110, "gold", age(4))
        put_word(img, "ÉL", 360, 1160, 130, "ice", age(6))
        return img
    if b < 12:                                    # 3. pasillo con taquillas
        img = bg("hall", (30, 52, 58), (14, 22, 26))
        dr = D(img)
        lockers(dr, 0, 720, 560, 980)
        dr.rect(0, 980, 720, 1280, (18, 24, 28))
        glow(img, 0, 300, 720, 600, (150, 220, 220), 120, 50)
        walk = t * 9
        e = ease(age(8) / 1.5)
        character(dr, 120 + 120 * e, 1120, 1.4, "ember", "stand", 1, walk=walk if e < 1 else None)
        character(dr, 600 - 120 * e, 1120, 1.4, "frost", "stand", -1, walk=walk + 1 if e < 1 else None)
        put_word(img, "UNA", 360, 300, 120, "white", age(8))
        if b >= 10:
            put_word(img, "CORONA", 360, 440, 130, "gold", age(10))
        return img
    if b < 16:                                    # 4. pizarra
        img = bg("board", (30, 44, 40), (16, 22, 20))
        dr = D(img)
        dr.rect(40, 330, 680, 860, (60, 44, 30))
        dr.rect(56, 346, 664, 844, (34, 74, 58))
        dr.rect(358, 346, 362, 844, (220, 230, 220))
        rng = np.random.default_rng(11)
        prog = ease(age(12) / 1.8)
        for side, x0 in ((0, 76), (1, 380)):
            for i in range(int(9 * prog)):
                y = 390 + i * 48
                ln = rng.uniform(120, 250)
                dr.line([(x0, y), (x0 + ln * min(1, prog * 2), y + rng.uniform(-6, 6))], (230, 240, 230), 4)
        f = ImageFont.truetype(FONT, 22 * K)
        dr.d.text((80 * K, 352 * K), "EMBER", font=f, fill=(255, 190, 150))
        dr.d.text((384 * K, 352 * K), "FROST", font=f, fill=(180, 220, 255))
        dr.rect(0, 1000, 720, 1280, (18, 20, 20))
        character(dr, 190, 1140, 1.3, "ember", "write", 1)
        character(dr, 520, 1140, 1.3, "frost", "write", 1)
        put_word(img, "¿QUIÉN", 360, 180, 110, "white", age(12))
        if b >= 14:
            put_word(img, "GANA?", 360, 1210, 130, "fire", age(14))
        return img
    if b < 20:                                    # 5. ajedrez
        img = bg("class", (38, 58, 56), (14, 20, 22))
        dr = D(img)
        classroom(img, dr)
        chair(dr, 170, 900, 1)
        chair(dr, 550, 900, -1)
        character(dr, 180, 1020, 1.25, "ember", "push", 1, sit=True)
        character(dr, 540, 1020, 1.25, "frost", "cross", -1, sit=True)
        desk(dr, 360, 830, 300)
        board = [(300, 780, 1), (340, 790, 0), (400, 776, 1), (430, 790, 0)]
        mv = ease(age(16) / 0.4) * 40
        for i, (x, y, white) in enumerate(board):
            col = (240, 240, 244) if white else (20, 20, 24)
            xx = x + (mv if i == 0 else 0)
            dr.rect(xx - 10, y + 20, xx + 10, y + 50, col)
            dr.circle(xx, y + 14, 11, col)
        put_word(img, "JAQUE", 360, 330, 150, "ice", age(16))
        if b >= 18:
            put_word(img, "MATE", 360, 500, 150, "fire", age(18))
        return img
    if b < 24:                                    # 6. exámenes 99 vs 100
        img = bg("wood", (120, 82, 52), (70, 44, 26))
        dr = D(img)
        e1 = ease(age(20) / 0.35)
        paper(img, -200 + 430 * e1, 640, 6, "99", "EMBER", EMBER_HAIR)
        if b >= 22:
            e2 = ease(age(22) / 0.35)
            paper(img, 920 - 480 * e2, 800, -8, "100", "FROST", FROST_ACC)
        put_word(img, "CASI", 360, 230, 150, "gold", age(20))
        if b >= 22:
            put_word(img, "PERFECTO", 360, 1150, 110, "ice", age(22))
        return img
    if b < 28:                                    # 7. arruga el examen
        img = bg("wood2", (110, 74, 46), (60, 38, 22))
        dr = D(img)
        e = ease(age(24) / 1.2)
        dr.line([(-40, 200), (330 - 20 * e, 620)], (20, 20, 26), 70)
        rng = np.random.default_rng(5)
        rad = 150 - 70 * e
        pts = []
        for i in range(14):
            a = i / 14 * 2 * math.pi
            rr = rad * (1 + rng.uniform(-0.35, 0.35) * e)
            pts.append((380 + math.cos(a) * rr, 700 + math.sin(a) * rr))
        dr.poly(pts, (240, 236, 222))
        for i in range(6):
            a = rng.uniform(0, 6.28)
            dr.line([(380, 700), (380 + math.cos(a) * rad * 0.8, 700 + math.sin(a) * rad * 0.8)], (200, 196, 184), 3)
        dr.circle(370 - 10 * e, 650, 62, SKIN)
        put_word(img, "OTRA", 360, 260, 150, "fire", age(24))
        if b >= 26:
            put_word(img, "VEZ", 360, 1100, 170, "fire", age(26), rot=-4)
        return img
    if b < 32:                                    # 8. pulso
        img = bg("class2", (30, 40, 40), (10, 14, 16))
        dr = D(img)
        classroom(img, dr, lights=(200, 220, 160))
        chair(dr, 150, 900, 1)
        chair(dr, 570, 900, -1)
        sway = math.sin(t * 30) * 4 * (b - 28) / 4
        character(dr, 170, 1020, 1.25, "ember", "stand", 1, sit=True, arm_override={"near": (115, 175 + sway)})
        character(dr, 550, 1020, 1.25, "frost", "stand", -1, sit=True, arm_override={"near": (115, 175 - sway)})
        desk(dr, 360, 830, 300)
        dr.circle(360 + sway, 790, 18, SKIN)
        put_word(img, "FUERZA", 360, 300, 140, "gold", age(28))
        if b >= 30:
            put_word(img, "x2", 360, 450, 150, "ice", age(30))
        return img
    if b < 36:                                    # 9. impacto
        img = bg("impact", (20, 20, 40), (6, 6, 12))
        dr = D(img)
        rng = np.random.default_rng(int(b * 2))
        for i in range(40):
            a = rng.uniform(0, 2 * math.pi)
            r0 = rng.uniform(140, 260)
            dr.line([(360 + math.cos(a) * r0, 780 + math.sin(a) * r0),
                     (360 + math.cos(a) * 900, 780 + math.sin(a) * 900)],
                    (255, 220, 160, 140) if i % 2 else (140, 200, 255, 140), 3)
        glow(img, 280, 700, 440, 860, (255, 240, 220), 60, 220)
        e = ease(age(32) / 0.5)
        character(dr, 200 + 40 * e, 1200, 1.45, "ember", "point", 1)
        character(dr, 520 - 40 * e, 1200, 1.45, "frost", "point", -1)
        put_word(img, "TÚ", 360, 330, 260, "fire", age(32))
        if b >= 34:
            put_word(img, "YO", 360, 560, 230, "ice", age(34))
        return img
    if b < 40:                                    # 10. se aleja
        img = bg("hall2", (20, 34, 46), (8, 12, 18))
        dr = D(img)
        lockers(dr, 0, 720, 560, 980, (40, 58, 70))
        dr.rect(0, 980, 720, 1280, (12, 16, 20))
        glow(img, 0, 300, 720, 600, (120, 170, 220), 120, 40)
        e = ease(age(36) / 2.0)
        character(dr, 250 + 250 * e, 1140, 1.3, "ember", "stand", 1, walk=t * 9)
        character(dr, 150, 1140, 1.4, "frost", "hip", 1)
        put_word(img, "NUNCA", 360, 300, 150, "white", age(36))
        if b >= 38:
            put_word(img, "PIERDE", 360, 450, 140, "gold", age(38))
        return img
    if b < 44:                                    # 11. azotea
        img = bg("roof", (10, 12, 34), (46, 30, 64))
        dr = D(img)
        dr.circle(360, 360, 120, (252, 246, 226))
        glow(img, 220, 220, 500, 500, (255, 240, 210), 90, 90)
        rng = np.random.default_rng(2)
        x = 0
        while x < 720:
            w = rng.uniform(50, 110)
            h = rng.uniform(150, 380)
            dr.rect(x, 1000 - h, x + w, 1000, (20, 22, 44))
            for wy in range(int(1000 - h + 20), 990, 34):
                for wx in range(int(x + 10), int(x + w - 10), 22):
                    if rng.random() < 0.3:
                        dr.rect(wx, wy, wx + 8, wy + 12, (255, 210, 130))
            x += w + 4
        for i in range(0, 720, 24):
            dr.line([(i, 900), (i, 1050)], (90, 100, 130, 160), 2)
        dr.rect(0, 900, 720, 906, (110, 120, 150))
        dr.rect(0, 1050, 720, 1280, (16, 14, 26))
        character(dr, 250, 1180, 1.3, "ember", "hip", 1)
        character(dr, 470, 1180, 1.3, "frost", "cross", -1)
        put_word(img, "SIN", 360, 620, 130, "white", age(40))
        if b >= 42:
            put_word(img, "RENDIRSE", 360, 770, 115, "fire", age(42))
        return img
    # 12. título final
    img = bg("title", (8, 8, 14), (24, 16, 30))
    dr = D(img)
    glow(img, 100, 700, 330, 1100, EMBER_HAIR, 120, 90)
    glow(img, 390, 700, 620, 1100, FROST_ACC, 120, 90)
    character(dr, 300, 1150, 1.35, "ember", "cross", -1)
    character(dr, 420, 1150, 1.35, "frost", "cross", 1)
    put_word(img, "EMBER", 360, 300, 140, "fire", age(44))
    put_word(img, "×", 360, 410, 90, "white", age(44.5))
    put_word(img, "FROST", 360, 520, 140, "ice", age(45))
    if b >= 46:
        put_word(img, "parte 1 · sigue para la 2", 360, 1230, 34, "white", age(46))
    return img


# ---------------------------------------------------------------- post
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)).clip(0.35, 1)[..., None]


def post(img, t, fi):
    b = t / BEAT
    since = (b % 1) * BEAT
    hit = min((t - i * BEAT for i in IMPACTS if t >= i * BEAT), default=99)
    z = 1 + 0.025 * math.exp(-since * 10) + 0.09 * math.exp(-hit * 7)
    shake = 14 * math.exp(-hit * 8)
    rng = np.random.default_rng(fi)
    dx, dy = rng.uniform(-shake, shake), rng.uniform(-shake, shake)
    cw, ch = W * K / z, H * K / z
    cx, cy = W * K / 2 + dx * K, H * K / 2 + dy * K
    frame = img.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    a = np.asarray(frame).astype(np.float32)
    ab = int(10 * math.exp(-hit * 6)) + 1
    a[..., 0] = np.roll(a[..., 0], ab, 1)
    a[..., 2] = np.roll(a[..., 2], -ab, 1)
    a *= VIG
    flash = math.exp(-hit * 9) * 0.8
    a = a * (1 - flash) + 255 * flash
    if t > DUR - 0.6:
        a *= max(0, (DUR - t) / 0.6)
    return np.clip(a, 0, 255).astype(np.uint8)


def main():
    wav = HERE / "_audio.wav"
    synth_audio(wav)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NFR):
        t = fi / FPS
        p.stdin.write(post(scene(t), t, fi).tobytes())
        if fi % 75 == 0:
            print(f"frame {fi}/{NFR}", flush=True)
    p.stdin.close()
    p.wait()
    wav.unlink()
    print("OK", OUT)


if __name__ == "__main__":
    main()
