"""Sprites pixel-art 48x48 dibujados con codigo (fan-art propio, sin assets oficiales).
Todos miran a la DERECHA. Se les agrega contorno negro de 1px automaticamente."""
import numpy as np
from PIL import Image, ImageDraw

OUTLINE = (18, 10, 26, 255)


def C(r, g, b):
    return (r, g, b, 255)


def new():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def outline(img):
    arr = np.array(img)
    m = arr[..., 3] > 0
    d = np.zeros_like(m)
    d[1:] |= m[:-1]
    d[:-1] |= m[1:]
    d[:, 1:] |= m[:, :-1]
    d[:, :-1] |= m[:, 1:]
    arr[d & ~m] = OUTLINE
    return Image.fromarray(arr, "RGBA")


# ---------------------------------------------------------------- IMPMON
def impmon():
    img, d = new()
    P, PD, PL = C(132, 68, 190), C(86, 42, 130), C(184, 128, 226)
    K, Y, W, R, PK = C(30, 22, 40), C(255, 224, 70), C(250, 250, 250), C(232, 60, 70), C(255, 130, 175)
    # cola
    d.polygon([(15, 40), (10, 38), (6, 33), (8, 31), (12, 35), (16, 36)], fill=PD)
    d.polygon([(5, 34), (3, 29), (9, 32)], fill=R)
    # piernas + botas
    d.rectangle([18, 40, 21, 44], fill=P)
    d.rectangle([26, 40, 29, 44], fill=P)
    d.rectangle([16, 44, 23, 46], fill=K)
    d.rectangle([25, 44, 33, 46], fill=K)
    # cuerpo
    d.ellipse([16, 29, 32, 43], fill=P)
    d.ellipse([20, 32, 29, 41], fill=PL)
    # brazo trasero y delantero (guante negro con amarillo)
    d.rectangle([12, 32, 16, 38], fill=PD)
    d.ellipse([10, 36, 16, 41], fill=K)
    d.rectangle([30, 31, 36, 35], fill=P)
    d.ellipse([35, 29, 41, 36], fill=K)
    d.rectangle([37, 31, 39, 33], fill=Y)
    # orejas grandes
    d.polygon([(17, 22), (5, 7), (22, 17)], fill=P)
    d.polygon([(31, 22), (43, 7), (26, 17)], fill=P)
    d.polygon([(17, 20), (9, 11), (20, 17)], fill=PK)
    d.polygon([(31, 20), (39, 11), (28, 17)], fill=PK)
    # cabeza
    d.ellipse([14, 16, 34, 33], fill=P)
    # mechon rojo
    d.polygon([(20, 18), (24, 8), (28, 18)], fill=R)
    d.polygon([(25, 17), (30, 11), (30, 19)], fill=R)
    # ojos
    d.ellipse([19, 21, 25, 27], fill=W)
    d.ellipse([27, 21, 33, 27], fill=W)
    d.rectangle([23, 22, 24, 26], fill=K)
    d.rectangle([31, 22, 32, 26], fill=K)
    # sonrisa con colmillos
    d.rectangle([20, 29, 31, 30], fill=K)
    d.point([(22, 31), (28, 31)], fill=W)
    return outline(img)


# ---------------------------------------------------------------- BEELZEMON BLAST MODE
def beelzemon():
    img, d = new()
    K, K2 = C(34, 30, 44), C(58, 52, 70)
    G, GD = C(255, 200, 60), C(190, 130, 30)
    WG, WGD = C(80, 40, 110), C(46, 22, 70)
    HR, SK, RD = C(226, 232, 248), C(214, 196, 190), C(255, 40, 70)
    # alas oscuras
    d.polygon([(19, 16), (7, 2), (2, 14), (5, 30), (14, 33), (19, 28)], fill=WG)
    d.polygon([(19, 20), (9, 12), (6, 28), (13, 31), (19, 27)], fill=WGD)
    d.line([(7, 2), (19, 16)], fill=G)
    d.line([(2, 14), (7, 2)], fill=G)
    # pelo largo plateado
    d.polygon([(23, 4), (15, 8), (11, 22), (14, 33), (19, 22), (21, 12)], fill=HR)
    # piernas
    d.rectangle([20, 32, 24, 44], fill=K)
    d.rectangle([27, 32, 31, 44], fill=K2)
    d.rectangle([18, 42, 26, 46], fill=K)
    d.rectangle([27, 42, 36, 46], fill=K2)
    d.rectangle([34, 43, 36, 46], fill=G)
    d.rectangle([24, 43, 26, 46], fill=G)
    # torso
    d.rectangle([19, 18, 32, 33], fill=K)
    d.polygon([(22, 19), (29, 19), (27, 31), (24, 31)], fill=G)
    d.rectangle([19, 31, 32, 33], fill=GD)
    # hombreras doradas
    d.ellipse([15, 16, 22, 23], fill=G)
    d.ellipse([29, 16, 36, 23], fill=G)
    # brazo + escopeta
    d.rectangle([32, 21, 37, 26], fill=K2)
    d.rectangle([35, 22, 44, 26], fill=K)
    d.rectangle([37, 20, 43, 21], fill=GD)
    d.rectangle([43, 23, 45, 25], fill=C(255, 120, 40))
    d.rectangle([35, 26, 38, 29], fill=K)
    # cabeza + visor rojo
    d.ellipse([20, 4, 32, 18], fill=SK)
    d.rectangle([20, 3, 31, 9], fill=HR)
    d.rectangle([24, 10, 32, 13], fill=RD)
    d.rectangle([24, 14, 31, 15], fill=K)
    d.polygon([(25, 3), (27, 0), (29, 3)], fill=HR)
    return outline(img)


# ---------------------------------------------------------------- GUILMON
def guilmon():
    img, d = new()
    R, RD, W = C(222, 56, 46), C(156, 32, 38), C(248, 238, 226)
    K, Y = C(26, 18, 30), C(255, 232, 60)
    # cola gruesa
    d.polygon([(17, 33), (9, 33), (2, 40), (7, 44), (13, 42), (19, 40)], fill=R)
    d.polygon([(2, 40), (7, 44), (3, 45)], fill=RD)
    # piernas y pies con garras
    d.rectangle([18, 36, 23, 43], fill=R)
    d.rectangle([26, 36, 31, 43], fill=R)
    d.rectangle([17, 43, 25, 46], fill=R)
    d.rectangle([26, 43, 35, 46], fill=R)
    d.point([(35, 44), (35, 46), (25, 45)], fill=W)
    # cuerpo + panza blanca
    d.ellipse([16, 21, 33, 40], fill=R)
    d.ellipse([23, 24, 33, 39], fill=W)
    d.polygon([(26, 28), (30, 28), (28, 33)], fill=K)
    # brazos
    d.rectangle([13, 27, 17, 33], fill=RD)
    d.rectangle([31, 26, 37, 31], fill=R)
    d.point([(38, 27), (38, 29), (38, 31)], fill=W)
    # cabeza (mas chica) + hocico
    d.ellipse([16, 5, 34, 22], fill=R)
    d.ellipse([28, 11, 42, 21], fill=R)
    d.rectangle([31, 19, 41, 20], fill=K)
    d.point([(39, 14), (40, 14)], fill=K)
    # cresta / orejas hacia atras
    d.polygon([(19, 8), (7, 4), (9, 11), (17, 14)], fill=RD)
    d.polygon([(22, 7), (21, 0), (27, 6)], fill=RD)
    # ojo amarillo con pupila + marcas negras
    d.ellipse([24, 9, 31, 15], fill=Y)
    d.rectangle([29, 10, 30, 14], fill=K)
    d.line([(20, 9), (22, 11)], fill=K)
    d.line([(20, 13), (22, 15)], fill=K)
    return outline(img)


# ---------------------------------------------------------------- GALLANTMON CRIMSON MODE
def gallantmon():
    img, d = new()
    RD, R, RL = C(120, 18, 38), C(214, 40, 52), C(255, 96, 90)
    W, WS = C(244, 244, 252), C(196, 200, 222)
    G, GD, K = C(255, 206, 70), C(196, 140, 34), C(30, 22, 36)
    # capa carmesi
    d.polygon([(19, 14), (4, 18), (0, 34), (5, 46), (19, 45), (23, 30)], fill=RD)
    d.polygon([(19, 20), (8, 24), (6, 38), (12, 44), (20, 42)], fill=C(150, 24, 46))
    # lanza detras del escudo
    d.rectangle([14, 21, 38, 23], fill=WS)
    d.polygon([(38, 19), (45, 22), (38, 25)], fill=W)
    d.rectangle([36, 21, 37, 23], fill=G)
    # piernas
    d.rectangle([20, 32, 24, 44], fill=R)
    d.rectangle([27, 32, 31, 44], fill=R)
    d.rectangle([18, 42, 26, 46], fill=W)
    d.rectangle([27, 42, 35, 46], fill=W)
    d.rectangle([19, 38, 25, 39], fill=G)
    d.rectangle([26, 38, 32, 39], fill=G)
    # torso
    d.rectangle([18, 17, 33, 34], fill=R)
    d.polygon([(21, 18), (30, 18), (28, 29), (23, 29)], fill=W)
    d.ellipse([24, 20, 27, 23], fill=G)
    d.rectangle([18, 32, 33, 34], fill=GD)
    # hombreras
    d.ellipse([13, 15, 22, 24], fill=W)
    d.ellipse([29, 15, 38, 24], fill=W)
    d.ellipse([15, 17, 20, 22], fill=R)
    # casco blanco con cuerno dorado y penacho rojo
    d.ellipse([19, 3, 31, 17], fill=W)
    d.polygon([(21, 5), (14, 0), (17, 11)], fill=R)
    d.polygon([(24, 4), (26, 0), (28, 4)], fill=G)
    d.rectangle([25, 9, 31, 11], fill=C(255, 60, 70))
    d.rectangle([24, 13, 30, 14], fill=K)
    # escudo Aegis (delante)
    d.polygon([(30, 22), (42, 22), (42, 33), (36, 40), (30, 33)], fill=G)
    d.polygon([(32, 24), (40, 24), (40, 32), (36, 37), (32, 32)], fill=W)
    d.ellipse([34, 27, 38, 31], fill=R)
    return outline(img)


# ---------------------------------------------------------------- VIRUS (objetivo de entrenamiento)
def virus():
    img = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    P, PD = C(110, 40, 140), C(66, 24, 92)
    d.ellipse([3, 6, 20, 22], fill=P)
    d.polygon([(5, 9), (3, 2), (9, 7)], fill=PD)
    d.polygon([(18, 9), (20, 2), (14, 7)], fill=PD)
    d.ellipse([7, 10, 16, 18], fill=C(250, 250, 250))
    d.ellipse([10, 12, 14, 17], fill=C(230, 30, 50))
    d.rectangle([6, 8, 17, 9], fill=PD)
    arr = np.array(img)
    m = arr[..., 3] > 0
    dd = np.zeros_like(m)
    dd[1:] |= m[:-1]; dd[:-1] |= m[1:]; dd[:, 1:] |= m[:, :-1]; dd[:, :-1] |= m[:, 1:]
    arr[dd & ~m] = OUTLINE
    return Image.fromarray(arr, "RGBA")


def all_sprites():
    return {"impmon": impmon(), "beelzemon": beelzemon(), "guilmon": guilmon(),
            "gallantmon": gallantmon(), "virus": virus()}


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    sp = all_sprites()
    sheet = Image.new("RGB", (48 * 4 + 8 * 5, 56), (40, 60, 80))
    for i, k in enumerate(["impmon", "beelzemon", "guilmon", "gallantmon"]):
        sheet.paste(sp[k], (8 + i * 56, 4), sp[k])
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(os.path.join(here, "sprites_preview.png"))
