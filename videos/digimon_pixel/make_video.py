#!/usr/bin/env python3
"""Video 9:16 pixel-art estilo Tamagotchi / Game Boy.
Impmon -> Beelzemon Blast Mode, Guilmon -> Gallantmon Crimson Mode, batalla final.
Todo (sprites, efectos, musica chiptune) se genera con codigo. Requiere numpy, Pillow, ffmpeg."""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
from sprites import all_sprites

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, SCALE, FPS, DUR = 135, 240, 8, 15, 30.0
SPR = all_sprites()
SPA = {k: np.array(v) for k, v in SPR.items()}

# ------------------------------------------------------------------ fuente 3x5
_G = {
 'A': "###,#.#,###,#.#,#.#", 'B': "##.,#.#,##.,#.#,##.", 'C': "###,#..,#..,#..,###",
 'D': "##.,#.#,#.#,#.#,##.", 'E': "###,#..,##.,#..,###", 'F': "###,#..,##.,#..,#..",
 'G': "###,#..,#.#,#.#,###", 'H': "#.#,#.#,###,#.#,#.#", 'I': "###,.#.,.#.,.#.,###",
 'J': "..#,..#,..#,#.#,###", 'K': "#.#,#.#,##.,#.#,#.#", 'L': "#..,#..,#..,#..,###",
 'M': "#.#,###,###,#.#,#.#", 'N': "###,#.#,#.#,#.#,#.#", 'O': "###,#.#,#.#,#.#,###",
 'P': "###,#.#,###,#..,#..", 'Q': "###,#.#,#.#,###,..#", 'R': "###,#.#,##.,#.#,#.#",
 'S': "###,#..,###,..#,###", 'T': "###,.#.,.#.,.#.,.#.", 'U': "#.#,#.#,#.#,#.#,###",
 'V': "#.#,#.#,#.#,#.#,.#.", 'W': "#.#,#.#,###,###,#.#", 'X': "#.#,#.#,.#.,#.#,#.#",
 'Y': "#.#,#.#,.#.,.#.,.#.", 'Z': "###,..#,.#.,#..,###",
 '0': "###,#.#,#.#,#.#,###", '1': ".#.,##.,.#.,.#.,###", '2': "###,..#,###,#..,###",
 '3': "###,..#,###,..#,###", '4': "#.#,#.#,###,..#,..#", '5': "###,#..,###,..#,###",
 '6': "###,#..,###,#.#,###", '7': "###,..#,..#,..#,..#", '8': "###,#.#,###,#.#,###",
 '9': "###,#.#,###,..#,###", '!': ".#.,.#.,.#.,...,.#.", '.': "...,...,...,...,.#.",
 '-': "...,...,###,...,...", ':': "...,.#.,...,.#.,...", "'": ".#.,.#.,...,...,...",
 '?': "###,..#,.#.,...,.#.", '/': "..#,..#,.#.,#..,#..", '%': "#.#,..#,.#.,#..,#.#",
 '>': "#..,.#.,..#,.#.,#..", '+': "...,.#.,###,.#.,...", ',': "...,...,...,.#.,#..", ' ': "...,...,...,...,...",
}
FONT = {k: v.split(',') for k, v in _G.items()}


def tw(s, sc=1):
    return len(s) * 4 * sc - sc


def text(d, x, y, s, col=(255, 255, 255), sc=1, shadow=(20, 12, 40)):
    def run(ox, oy, c):
        cx = x + ox
        for ch in s.upper():
            g = FONT.get(ch)
            if g:
                for ry, row in enumerate(g):
                    for rx, v in enumerate(row):
                        if v == '#':
                            d.rectangle([cx + rx * sc, y + oy + ry * sc, cx + rx * sc + sc - 1, y + oy + ry * sc + sc - 1], fill=c)
            cx += 4 * sc
    if shadow:
        run(sc, sc, shadow)
    run(0, 0, col)


def ctext(d, y, s, col=(255, 255, 255), sc=1, **k):
    text(d, (W - tw(s, sc)) // 2, y, s, col, sc, **k)


# ------------------------------------------------------------------ utilidades de sprites
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def sil(arr, col=(255, 255, 255)):
    o = np.zeros_like(arr)
    m = arr[..., 3] > 0
    o[m] = (*col, 255)
    return o


def dmix(a, b, p):
    h, w = a.shape[:2]
    thr = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return np.where((thr < p)[..., None], b, a)


def evo_arr(old, new, u):
    """u 0..1 : parpadeo -> silueta blanca -> morph -> color nuevo."""
    wo, wn = sil(old), sil(new)
    if u < 0.25:
        return wo if int(u * 40) % 2 else old
    if u < 0.5:
        return dmix(old, wo, (u - 0.25) / 0.25)
    if u < 0.75:
        return dmix(wo, wn, (u - 0.5) / 0.25)
    return dmix(wn, new, (u - 0.75) / 0.25)


def blit(img, arr, x, y, flip=False, flash=0.0):
    a = arr[:, ::-1] if flip else arr
    if flash > 0:
        a = dmix(a, sil(a), min(1.0, flash))
    s = Image.fromarray(np.ascontiguousarray(a), "RGBA")
    img.paste(s, (int(x), int(y)), s)


# ------------------------------------------------------------------ fondo
random.seed(7)
STARS = [(random.randrange(W), random.randrange(10, 105), random.random()) for _ in range(40)]
GROUND_Y = 141


def background(img, t, theme):
    d = ImageDraw.Draw(img)
    sky = {"a": [(16, 14, 46), (36, 24, 80), (70, 34, 110)],
           "b": [(40, 10, 24), (84, 18, 36), (140, 36, 50)],
           "v": [(10, 18, 44), (40, 24, 80), (96, 30, 100)]}[theme]
    for i in range(12, GROUND_Y, 1):
        k = (i - 12) / (GROUND_Y - 12)
        c = sky[0] if k < .35 else (sky[1] if k < .7 else sky[2])
        d.line([(0, i), (W, i)], fill=c)
    for (sx, sy, ph) in STARS:
        if (int(t * 3 + ph * 8) % 4) != 0:
            d.point((sx, sy), fill=(255, 255, 220))
    # ciudad de pixeles
    random.seed(3)
    x = 0
    while x < W:
        bw, bh = random.randint(7, 14), random.randint(10, 34)
        d.rectangle([x, GROUND_Y - bh, x + bw - 1, GROUND_Y], fill=tuple(int(v * .55) for v in sky[2]))
        for wy in range(GROUND_Y - bh + 3, GROUND_Y - 2, 5):
            for wx in range(x + 2, x + bw - 2, 4):
                if random.random() < .5:
                    d.point((wx, wy), fill=(250, 220, 100))
        x += bw + 1
    # suelo con perspectiva
    d.rectangle([0, 172, W, 222], fill=(12, 9, 28))
    d.rectangle([0, GROUND_Y, W, 172], fill=(30, 20, 50))
    d.line([(0, GROUND_Y), (W, GROUND_Y)], fill=(130, 100, 220))
    for k in range(-6, 22):
        xb = k * 11 - int((t * 14) % 11)
        d.line([(xb, 172), (W // 2 + (xb - W // 2) * 0.35, GROUND_Y + 1)], fill=(70, 50, 120))
    for yy in (146, 152, 160):
        d.line([(0, yy), (W, yy)], fill=(70, 50, 120))


def shell(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 11], fill=(22, 18, 38))
    d.line([(0, 11), (W, 11)], fill=(120, 90, 200))
    text(d, 3, 3, "DIGI-PIXEL", (255, 210, 80))
    text(d, 94, 3, "HI 099999", (160, 200, 255))
    # caja de texto inferior (se dibuja aparte); consola abajo
    d.rectangle([0, 222, W, H], fill=(22, 18, 38))
    d.line([(0, 222), (W, 222)], fill=(120, 90, 200))
    # cruceta
    d.rectangle([14, 229, 22, 231], fill=(90, 80, 130)); d.rectangle([17, 226, 19, 234], fill=(90, 80, 130))
    # botones A/B
    d.ellipse([100, 228, 106, 234], fill=(210, 50, 80)); d.ellipse([111, 225, 117, 231], fill=(210, 50, 80))
    text(d, 101, 235, "B", (170, 170, 200), shadow=None); text(d, 112, 232, "A", (170, 170, 200), shadow=None)
    d.rectangle([44, 229, 52, 231], fill=(90, 80, 130)); d.rectangle([76, 229, 84, 231], fill=(90, 80, 130))
    text(d, 48, 234, "SELECT", (120, 120, 160), shadow=None); text(d, 66, 234, "START", (120, 120, 160), shadow=None)


def textbox(img, t, start, lines, speed=28):
    """Cuadro de dialogo tipo RPG; texto 'tipeado' desde `start`."""
    d = ImageDraw.Draw(img)
    d.rectangle([3, 174, 131, 217], fill=(20, 22, 70))
    d.rectangle([3, 174, 131, 217], outline=(255, 255, 255))
    d.rectangle([5, 176, 129, 215], outline=(110, 140, 255))
    n = max(0, int((t - start) * speed))
    for i, ln in enumerate(lines):
        if n <= 0:
            break
        text(d, 9, 181 + i * 13, ln[:n], (255, 255, 255))
        n -= len(ln)
    if int(t * 3) % 2 == 0 and n > 0:
        d.polygon([(121, 209), (125, 209), (123, 212)], fill=(255, 220, 80))


# ------------------------------------------------------------------ efectos
def flash_overlay(img, a):
    if a > 0:
        ov = Image.new("RGB", img.size, (255, 255, 255))
        img.paste(Image.blend(img, ov, min(1, a)))


def explosion(d, cx, cy, u):
    """u 0..1."""
    if not 0 <= u <= 1:
        return
    r = int(3 + u * 17)
    for rr, col in ((r, (255, 120, 30)), (int(r * .7), (255, 210, 60)), (int(r * .4), (255, 255, 230))):
        if u > .85 and rr == r:
            continue
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
    for k in range(10):
        ang = k * math.pi / 5 + u
        d.point((int(cx + math.cos(ang) * (r + 5 + u * 10)), int(cy + math.sin(ang) * (r + 5 + u * 10))), fill=(255, 240, 160))


def bullet(d, x, y, dirx):
    d.rectangle([x - 5 * dirx if dirx > 0 else x, y - 1, x if dirx > 0 else x + 5, y + 1], fill=(255, 150, 40))
    d.rectangle([x - 2 if dirx > 0 else x, y, x + (0 if dirx > 0 else 2), y], fill=(255, 255, 220))


def orb(d, cx, cy, r, c1, c2):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c1)
    d.ellipse([cx - r * .6, cy - r * .6, cx + r * .6, cy + r * .6], fill=c2)


def code_rain(d, cx, cy, u, rr=26):
    rnd = random.Random(int(u * 30))
    for i in range(34):
        x = cx - rr + rnd.randrange(rr * 2)
        y = cy - 30 + rnd.randrange(60)
        d.point((x, y), fill=(60, 255, 140) if rnd.random() < .7 else (200, 255, 220))
    for k in range(3):
        rad = int(((u * 2 + k / 3) % 1) * 34)
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(120, 240, 255))


# ------------------------------------------------------------------ guion
# (id, quien, ataque, t0, t_golpe, dano_hp, bando_objetivo)
def sfx_events():
    ev = [(0.0, "select"), (1.2, "select")]
    ev += [(4.0, "evolve"), (6.15, "flash"), (6.2, "reveal")]
    ev += [(7.25, "shot"), (7.45, "shot"), (8.0, "hit"), (8.05, "boom")]
    ev += [(11.5, "evolve"), (13.65, "flash"), (13.7, "reveal")]
    ev += [(14.8, "joust"), (15.3, "hit"), (15.35, "boom")]
    ev += [(17.0, "vs")]
    for t0, kind in [(18.5, "shot"), (20.4, "joust"), (22.3, "orb"), (24.2, "beam"), (26.0, "clash")]:
        ev.append((t0 + 0.25, kind))
    ev += [(19.3, "hit"), (21.2, "hit"), (23.1, "boom"), (25.0, "boom"), (26.9, "boom"), (28.6, "jingle")]
    return ev


BATTLE = [  # t0, lado, tipo, nombre, hp objetivo despues
    (18.5, "L", "bullets", "DOUBLE IMPACT", 72),
    (20.4, "R", "joust", "LIGHTNING JOUST", 68),
    (22.3, "L", "orb", "DEATH SLINGER", 40),
    (24.2, "R", "beam", "SHIELD OF THE JUST", 30),
    (26.0, "B", "clash", "FINAL CLASH", 10),
]


def hp_color(p):
    return (80, 230, 90) if p > 50 else ((250, 210, 50) if p > 25 else (240, 60, 60))


def draw_hp(d, x, y, w, pct, name, right=False):
    nx = x + w - tw(name) if right else x
    text(d, nx, y - 8, name, (255, 255, 255))
    d.rectangle([x - 1, y - 1, x + w, y + 5], fill=(20, 12, 40), outline=(255, 255, 255))
    fw = int(w * max(0, pct) / 100)
    if right:
        d.rectangle([x + w - fw, y, x + w - 1, y + 4], fill=hp_color(pct))
    else:
        d.rectangle([x, y, x + fw - 1, y + 4], fill=hp_color(pct))


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def hp_at(t, side):
    """HP (0..100) animado segun el guion de batalla."""
    hp, prev = 100, 100
    for t0, who, kind, nm, after in BATTLE:
        hit = t0 + 0.8 if kind != "clash" else t0 + 1.2
        tgt_sides = ["R"] if who == "L" else (["L"] if who == "R" else ["L", "R"])
        if side in tgt_sides:
            if t >= hit:
                u = ease((t - hit) / 0.5)
                # cada lado baja a su propio valor segun el ataque
                tval = after
                hp = hp + (tval - hp) * u if t < hit + 0.5 else tval
            else:
                break
    return hp


# ------------------------------------------------------------------ escenas
SHAKE = [0, 0]


def hero_x(): return 14


def scene_evolution(img, t, t0, old, new, name, sub, atk_name, atk_kind, hero_name_text):
    """Un 'capitulo': aparece, evoluciona, ataca al virus."""
    d = ImageDraw.Draw(img)
    lt = t - t0
    hx, hy = 16, 94
    vx, vy = 96, 116
    vir_alive = True
    sprite = None
    flash = 0.0
    dx = 0
    # fases
    if lt < 2.0:                      # idle
        sprite = SPA[old]
        hy += 1 if int(t * 4) % 2 else 0
        textbox(img, t, t0 + .2, [hero_name_text[0], hero_name_text[1]])
    elif lt < 4.2:                    # evolucion
        u = (lt - 2.0) / 2.2
        sprite = evo_arr(SPA[old], SPA[new], u)
        hx += random.Random(int(t * 30)).choice([-1, 0, 1]) if u < .25 else 0
        textbox(img, t, t0 + 2.0, [old.upper() + " DIGIVOLVES...", ">> " + name + "!"])
        code_rain(d, hx + 24, hy + 26, u)
        if .72 < u < .82:
            flash = (1 - abs(u - .77) / .05) * .9
    else:                             # nuevo ser + ataque
        sprite = SPA[new]
        hy += 1 if int(t * 4) % 2 else 0
        at = lt - 4.9
        if lt < 5.0:
            textbox(img, t, t0 + 4.2, [name + "!", sub])
        else:
            textbox(img, t, t0 + 5.0, ["ATTACK: " + atk_name + "!", "VIRUS TAKES DAMAGE!"])
        if atk_kind == "bullets":
            muzzle = (hx + 46, hy + 24)
            for k in range(2):
                bt = at - 0.12 * k
                if 0 <= bt < 0.5:
                    bx = muzzle[0] + (vx + 8 - muzzle[0]) * bt / 0.5
                    bullet(d, int(bx), muzzle[1] + 2 * k, 1)
                if 0 <= at < 0.2 + .12 * k and k == 0:
                    d.rectangle([muzzle[0], muzzle[1] - 2, muzzle[0] + 4, muzzle[1] + 3], fill=(255, 240, 150))
            hit_t = 0.5
        else:                          # joust
            if 0 <= at < .5:
                dx = int(ease(at / .5) * 46)
            elif .5 <= at < 1.0:
                dx = int((1 - ease((at - .5) / .5)) * 46)
            if 0 < at < 1.0:
                for k in range(6):
                    d.line([(hx - 4 + dx - k * 4, hy + 18 + k * 3), (hx + dx - 14 - k * 4, hy + 18 + k * 3)], fill=(255, 255, 255))
            hit_t = 0.5
        if at >= hit_t:
            if at < hit_t + 0.5:
                explosion(d, vx + 12, vy + 12, (at - hit_t) / .5)
            vir_alive = at < hit_t + 0.02
    if vir_alive:
        blit(img, SPA["virus"], vx, vy + (1 if int(t * 5) % 2 else 0))
    if sprite is not None:
        blit(img, sprite, hx + dx, hy)
    d = ImageDraw.Draw(img)
    if lt >= 4.2:
        banner(d, lt - 4.2, name, sub)
    flash_overlay(img, flash)


def banner(d, bt, name, sub):
    if bt < 1.6:
        col = (255, 220, 80) if int(bt * 8) % 2 else (255, 255, 255)
        a, _, b = name.partition(" ")
        ctext(d, 14, a, col, 2)
        if b:
            ctext(d, 25, b, col, 2)
        ctext(d, 38, sub, (140, 220, 255))


def draw_actor(img, name, x, y, flip, flash, dx):
    blit(img, SPA[name], x + dx, y, flip=flip, flash=flash)


def scene_versus(img, t):
    d = ImageDraw.Draw(img)
    lt = t - 17.0
    Lx0, Rx0, y0 = 6, 81, 94
    muzzleL = lambda dx: (Lx0 + 45 + dx, y0 + 25)
    # sprites
    bob = 1 if int(t * 4) % 2 else 0
    ldx = rdx = 0
    flashL = flashR = 0.0
    msg = ["VS!", "BEELZEMON  VS  GALLANTMON"]
    msg_t = 17.2
    drawn_fx = []
    for t0, who, kind, nm, after in BATTLE:
        at = t - t0
        if at < -0.1 or at > 2.0:
            continue
        if at >= 0:
            msg = [("BEELZEMON" if who == "L" else "GALLANTMON" if who == "R" else "BOTH") + " USES", nm + "!"]
            if who == "B":
                msg = ["BEELZEMON AND GALLANTMON", "CLASH! " + nm + "!"]
            msg_t = t0
        if kind == "bullets":
            for k in range(2):
                bt = at - 0.25 - 0.15 * k
                if 0 <= bt < 0.45:
                    bx = Lx0 + 46 + (Rx0 + 20 - Lx0 - 46) * bt / .45
                    bullet(d, int(bx), y0 + 25 + 2 * k, 1)
            if 0.8 <= at < 1.1:
                flashR = 1.0 if int(at * 20) % 2 else 0.2
                explosion(d, Rx0 + 24, y0 + 26, (at - .8) / .3)
        elif kind == "joust":
            if 0.2 <= at < 0.5:
                rdx = -int(ease((at - .2) / .3) * 54)
            elif 0.5 <= at < 1.0:
                rdx = -int((1 - ease((at - .5) / .5)) * 54)
            if 0.2 < at < 1.0:
                for k in range(6):
                    d.line([(Rx0 + 44 + rdx + k * 4, y0 + 16 + k * 3), (Rx0 + 54 + rdx + k * 4, y0 + 16 + k * 3)], fill=(255, 255, 255))
            if 0.5 <= at < 0.85:
                flashL = 1.0 if int(at * 20) % 2 else 0.2
                explosion(d, Lx0 + 24, y0 + 26, (at - .5) / .35)
        elif kind == "orb":
            if 0.3 <= at < 1.0:
                u = (at - .3) / .7
                cx = int(Lx0 + 46 + (Rx0 + 20 - Lx0 - 46) * u)
                r = int(3 + 6 * u)
                for k in range(5):
                    orb(d, cx - k * 4, y0 + 26, max(1, r - k), (120, 30, 160), (230, 80, 220))
                orb(d, cx, y0 + 26, r, (90, 20, 130), (255, 120, 240))
            if 1.0 <= at < 1.35:
                flashR = 1.0 if int(at * 20) % 2 else 0.2
                explosion(d, Rx0 + 24, y0 + 26, (at - 1.0) / .35)
        elif kind == "beam":
            if 0.4 <= at < 1.1:
                th = 3 + int(2 * math.sin(at * 30))
                d.rectangle([Lx0 + 20, y0 + 28 - th, Rx0 + 38, y0 + 28 + th], fill=(255, 90, 90))
                d.rectangle([Lx0 + 20, y0 + 28 - th // 2, Rx0 + 38, y0 + 28 + th // 2], fill=(255, 255, 255))
                d.rectangle([Rx0 + 40, y0 + 22, Rx0 + 42, y0 + 34], fill=(255, 200, 80))
            if 0.9 <= at < 1.2:
                flashL = 1.0 if int(at * 20) % 2 else 0.2
                explosion(d, Lx0 + 24, y0 + 26, (at - .9) / .3)
        elif kind == "clash":
            if 0.2 <= at < 1.2:
                u = (at - .2) / 1.0
                mid = W // 2
                d.rectangle([Lx0 + 46, y0 + 25 - 2, mid, y0 + 25 + 2], fill=(255, 190, 60))
                d.rectangle([mid, y0 + 25 - 2, Rx0 + 2, y0 + 25 + 2], fill=(255, 90, 90))
                orb(d, mid, y0 + 25, int(3 + 14 * u), (255, 150, 40), (255, 255, 210))
            if 1.2 <= at < 1.7:
                explosion(d, W // 2, y0 + 25, (at - 1.2) / .5)
                if at < 1.5:
                    flashL = flashR = 1.0 if int(at * 20) % 2 else 0.3
    # hp
    pl, pr = hp_at(t, "L"), hp_at(t, "R")
    draw_hp(d, 4, 28, 58, pl, "BEELZEMON")
    draw_hp(d, 73, 28, 58, pr, "GALLANTMON", right=True)
    text(d, 4, 36, "LV99", (255, 220, 120)); text(d, 111, 36, "LV99", (255, 220, 120))
    entrance = ease(lt / 1.0)
    lx = int(-50 + (Lx0 + 50) * entrance) if lt < 1.0 else Lx0
    rx = int(W - (W - Rx0) * entrance) if lt < 1.0 else Rx0
    blit(img, SPA["beelzemon"], lx + ldx, y0 + bob, flash=flashL)
    blit(img, SPA["gallantmon"], rx + rdx, y0 + bob, flip=True, flash=flashR)
    d = ImageDraw.Draw(img)
    # texto de dano
    for t0, who, kind, nm, after in BATTLE:
        hit = t0 + (0.8 if kind in ("bullets",) else 0.8 if kind == "joust" else 1.0 if kind == "orb" else 0.9 if kind == "beam" else 1.2)
        if 0 <= t - hit < 0.8:
            up = int((t - hit) * 14)
            dmg = {"bullets": "-28", "joust": "-32", "orb": "-32", "beam": "-38", "clash": "-20"}[kind]
            if who in ("L", "B"):
                text(d, Rx0 + 14, y0 + 6 - up, dmg, (255, 240, 100), 2)
            if who in ("R", "B"):
                text(d, Lx0 + 14, y0 + 6 - up, dmg, (255, 240, 100), 2)
    if lt < 1.3:
        ctext(d, 48, "VS", (255, 220, 80) if int(t * 8) % 2 else (255, 255, 255), 4)
    textbox(img, t, msg_t, msg)
    if 26.0 + 1.2 + 0.5 <= t < 28.5:
        textbox(img, t, 27.7, ["BOTH DIGIMON ARE EXHAUSTED.", "IT'S A DRAW!"])
    flash_t = 26.0 + 1.2
    if flash_t <= t < flash_t + .25:
        flash_overlay(img, 1 - (t - flash_t) / .25)


def scene_title(img, t):
    d = ImageDraw.Draw(img)
    ctext(d, 52, "DIGI-PIXEL", (255, 210, 80), 3)
    ctext(d, 76, "BATTLE", (255, 90, 110), 3)
    ctext(d, 100, "RETRO EDITION", (140, 220, 255), 1)
    bob = 1 if int(t * 4) % 2 else 0
    blit(img, SPA["impmon"], 12, 118 + bob)
    blit(img, SPA["guilmon"], 75, 118 + bob)
    if int(t * 2) % 2 == 0:
        ctext(d, 190, "PRESS START", (255, 255, 255), 1)
    ctext(d, 204, "FAN PIXEL ART", (130, 130, 180), 1)


def scene_end(img, t):
    d = ImageDraw.Draw(img)
    lt = t - 28.5
    ctext(d, 48, "TO BE", (255, 210, 80), 3)
    ctext(d, 72, "CONTINUED", (255, 90, 110), 2)
    blit(img, SPA["beelzemon"], 8, 100 + (1 if int(t * 4) % 2 else 0))
    blit(img, SPA["gallantmon"], 79, 100 + (1 if int(t * 4) % 2 else 0), flip=True)
    ctext(d, 166, "CONTINUE?", (255, 255, 255), 2)
    n = max(1, 3 - int(lt / 0.5))
    ctext(d, 186, str(n), (255, 220, 80), 3)


def render(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    if t < 2.0:
        background(img, t, "a"); scene_title(img, t)
    elif t < 9.5:
        background(img, t, "a")
        scene_evolution(img, t, 2.0, "impmon", "beelzemon", "BEELZEMON BLAST MODE", "THE DEMON LORD", "DOUBLE IMPACT", "bullets",
                        ["A WILD IMPMON APPEARS!", "WHAT WILL HE BECOME?"])
    elif t < 17.0:
        background(img, t, "b")
        scene_evolution(img, t, 9.5, "guilmon", "gallantmon", "GALLANTMON CRIMSON MODE", "THE CRIMSON KNIGHT", "LIGHTNING JOUST", "joust",
                        ["GUILMON IS READY!", "THE D-ARK BEGINS TO GLOW..."])
    elif t < 28.5:
        background(img, t, "v"); scene_versus(img, t)
    else:
        background(img, t, "v"); scene_end(img, t)
    shell(img, t)
    # fade entre escenas
    for tb in (2.0, 9.5, 17.0, 28.5):
        if tb - 0.001 <= t < tb + 0.2:
            flash_overlay(img, 0)  # sin fade en blanco; corte seco = estilo 8-bit
    return img


# ------------------------------------------------------------------ audio chiptune
SR = 22050


def tone(freq, dur, wave_="sq", vol=0.3, duty=0.5, slide=0.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = freq * (1 + slide * t / max(dur, 1e-3))
    ph = np.cumsum(f) / SR
    if wave_ == "sq":
        w = np.where((ph % 1) < duty, 1.0, -1.0)
    elif wave_ == "tri":
        w = 2 * np.abs(2 * (ph % 1) - 1) - 1
    else:
        w = np.random.RandomState(int(freq * 7) % 99991).uniform(-1, 1, n)
    env = np.minimum(1, np.arange(n) / (SR * .004)) * np.maximum(0, 1 - np.arange(n) / n) ** 1.2
    return w * env * vol


def mix(buf, t0, sig):
    i = int(t0 * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


def midi(n): return 440 * 2 ** ((n - 69) / 12)


def build_audio(path):
    n = int(DUR * SR)
    buf = np.zeros(n)
    bpm = 150
    step = 60 / bpm / 2
    lead = [69, 72, 76, 72, 69, 72, 76, 81, 79, 76, 72, 76, 79, 76, 72, 71]
    lead2 = [67, 71, 74, 71, 67, 71, 74, 79, 77, 74, 71, 74, 77, 74, 71, 69]
    bass = [45, 45, 52, 45, 45, 45, 52, 45, 43, 43, 50, 43, 43, 43, 50, 43]
    t = 0.0
    i = 0
    while t < DUR - 0.1:
        sec = "a" if t < 17 else "v"
        arp = lead if (i // 16) % 2 == 0 else lead2
        gain = 0.16 if sec == "a" else 0.20
        mix(buf, t, tone(midi(arp[i % 16]), step * .9, "sq", gain, 0.25))
        if i % 2 == 0:
            mix(buf, t, tone(midi(bass[(i // 2) % 16] - 12), step * 1.8, "tri", 0.30))
        if i % 4 == 2 or (sec == "v" and i % 2 == 1):
            mix(buf, t, tone(8000, 0.03, "n", 0.08))
        if i % 8 == 0:
            mix(buf, t, tone(110, 0.12, "tri", 0.35, slide=-.8))
        t += step
        i += 1
    for te, kind in sfx_events():
        if kind == "select":
            mix(buf, te, tone(880, .08, "sq", .25)); mix(buf, te + .08, tone(1320, .1, "sq", .25))
        elif kind == "evolve":
            for k in range(22):
                mix(buf, te + k * .1, tone(300 * 2 ** (k / 7), .1, "sq", .22, .5))
        elif kind == "flash":
            mix(buf, te, tone(3000, .5, "n", .35))
        elif kind == "reveal":
            for k, nn in enumerate([72, 76, 79, 84]):
                mix(buf, te + k * .09, tone(midi(nn), .25, "sq", .3, .25))
        elif kind in ("shot", "orb"):
            mix(buf, te, tone(1800, .12, "sq", .3, slide=-.85)); mix(buf, te, tone(2400, .06, "n", .2))
        elif kind in ("joust", "beam"):
            mix(buf, te, tone(400, .5, "sq", .28, .5, slide=2.5)); mix(buf, te, tone(900, .5, "n", .1))
        elif kind == "hit":
            mix(buf, te, tone(900, .12, "n", .45)); mix(buf, te, tone(180, .15, "sq", .3, slide=-.7))
        elif kind == "boom":
            mix(buf, te, tone(300, .5, "n", .5)); mix(buf, te, tone(80, .5, "tri", .5, slide=-.6))
        elif kind == "clash":
            mix(buf, te, tone(200, 1.0, "sq", .3, .5, slide=3)); mix(buf, te, tone(1500, 1.0, "n", .2))
        elif kind == "vs":
            for k, nn in enumerate([57, 57, 64, 69]):
                mix(buf, te + k * .15, tone(midi(nn), .25, "sq", .35, .5))
        elif kind == "jingle":
            for k, nn in enumerate([76, 74, 72, 67]):
                mix(buf, te + k * .22, tone(midi(nn), .3, "sq", .3, .25))
    buf *= 0.85 / max(1e-6, np.abs(buf).max())
    pcm = (buf * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


# ------------------------------------------------------------------ salida
def main():
    out = os.path.join(HERE, "digimon_pixel_9x16.mp4")
    wav = os.path.join(HERE, "_audio.wav")
    build_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * SCALE}x{H * SCALE}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-r", "30",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    scan = np.ones((H * SCALE, 1, 1)); scan[SCALE - 2::SCALE] = 0.86
    for f in range(int(DUR * FPS)):
        t = f / FPS
        small = render(t)
        big = np.array(small.resize((W * SCALE, H * SCALE), Image.NEAREST), dtype=np.float32) * scan
        p.stdin.write(big.astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    print("OK", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for ts in sys.argv[2:]:
            render(float(ts)).resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(HERE, f"_f_{ts}.png"))
    else:
        main()
