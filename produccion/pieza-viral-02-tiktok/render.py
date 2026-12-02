#!/usr/bin/env python3
"""MARK KAIZEN · Pieza viral 02 · TikTok 9:16 (1080x1920, 30 fps, 20 s).
Nicho: IA + productividad para emprendedores. Reutiliza helpers de la pieza 01.
Uso: python3 render.py [salida.mp4]   Requiere: Pillow, ffmpeg."""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "mark_kaizen_pieza-viral-02_tiktok_9x16.mp4")
sys.argv = sys.argv[:1]  # el modulo 01 lee argv al importar
sys.path.insert(0, os.path.join(HERE, "..", "pieza-viral-01-tiktok"))
import render as p1
from render import (W, H, BG, WHITE, ORANGE, SORA, INTER, JP, ease, clamp, text_c, fit_font,
                    paste_sym, caption, flash, light, draw_line, step, sym)
from PIL import Image, ImageDraw
FPS, DUR = 30, 20

def frame(t):
    img = Image.new("RGB", (W, H), BG); light(img); d = ImageDraw.Draw(img)
    if t < 2:                                   # HOOK
        paste_sym(img, 280, W // 2, 400, ease(t / 0.4))
        a = ease((t - 0.1) / 0.3)
        text_c(d, 740, "TU IA TRABAJA", fit_font(d, "TU IA TRABAJA", SORA, 940, 120), WHITE, a, dy=(1 - a) * 50)
        a = ease((t - 0.35) / 0.3)
        text_c(d, 900, "COMO BECARIO", fit_font(d, "COMO BECARIO", SORA, 940, 150), ORANGE, a, dy=(1 - a) * 50)
        caption(d, t, 0.2, 2.0, "Tu IA te da respuestas flojas por una razón.")
        flash(img, t, 0.3)
    elif t < 5:                                 # ERROR + bucle
        lt = t - 2; a = ease(lt / 0.3)
        text_c(d, 700, "EL ERROR:", SORA(130), WHITE, a, dy=(1 - a) * 40)
        a = ease((lt - 0.3) / 0.3)
        text_c(d, 880, "SIN CONTEXTO", fit_font(d, "SIN CONTEXTO", SORA, 940, 140), ORANGE, a, dy=(1 - a) * 40)
        draw_line(d, 200, 880, 1090, (lt - 0.7) / 0.8)
        caption(d, t, 2.0, 5.0, "Le pides sin decirle quién eres ni para quién. Al final te dejo la fórmula.")
    elif t < 8:
        step(img, d, t, 5, 1, "DILE SU ROL"); d = ImageDraw.Draw(img)
        caption(d, t, 5.0, 8.0, "Uno. Dile quién es: eres copywriter senior.")
    elif t < 11:
        step(img, d, t, 8, 2, "DILE PARA QUIÉN"); d = ImageDraw.Draw(img)
        caption(d, t, 8.0, 11.0, "Dos. Dile para quién escribe: dueños de negocio.")
    elif t < 14:
        step(img, d, t, 11, 3, "DILE EL FORMATO"); d = ImageDraw.Draw(img)
        caption(d, t, 11.0, 14.0, "Tres. Dile el formato exacto: tres líneas.")
    elif t < 17:                                # ANTES / DESPUES
        lt = t - 14
        a = ease(lt / 0.3)
        text_c(d, 380, "ANTES", SORA(80), (150, 150, 150), a, dy=(1 - a) * 30)
        text_c(d, 500, "hazme un post", fit_font(d, "hazme un post", INTER, 900, 84), WHITE, a)
        a = ease((lt - 0.9) / 0.35)
        text_c(d, 760, "DESPUÉS", SORA(80), ORANGE, a, dy=(1 - a) * 30)
        text_c(d, 880, "Eres copywriter.", INTER(64), WHITE, a)
        text_c(d, 970, "Para dueños de negocio.", INTER(64), WHITE, a)
        text_c(d, 1060, "3 líneas.", INTER(64), WHITE, a)
        caption(d, t, 14.0, 17.0, "Mismo pedido. Cambia todo el resultado.")
        flash(img, t, 14.95, 0.15)
    else:                                       # CIERRE
        lt = t - 17
        paste_sym(img, 340, W // 2, 430, ease(lt / 0.4))
        text_c(d, 700, "MEJORA. PRUEBA.", fit_font(d, "MEJORA. PRUEBA.", SORA, 940, 92), WHITE, ease((lt - 0.2) / 0.3))
        k = ease((lt - 0.5) / 0.4); bw, bh, by = 760, 150, 900
        sw, sh = int(bw * k), int(bh * k)
        if sw > 4:
            d.rounded_rectangle((W // 2 - sw // 2, by + (bh - sh) // 2, W // 2 + sw // 2, by + (bh + sh) // 2), radius=36, fill=ORANGE)
            if k > 0.85: text_c(d, by + 34, "COMENTA: PROMPT", SORA(64), BG)
        caption(d, t, 17.0, 20.0, "Comenta PROMPT y te mando mi plantilla gratis.")
        flash(img, t, 17.55, 0.15)
    if 5 <= t < 17: paste_sym(img, 110, W - 130, 160, 0.8)
    return img

def audio_expr():
    parts = [f"0.30*sin(2*PI*55*(t-{t0}))*exp(-6*(t-{t0}))*gte(t,{t0})*lt(t,{t0}+1)" for t0 in (0, 5, 8, 11, 14, 17.5)]
    return "aevalsrc='" + "+".join(parts) + f"':s=44100:d={DUR}"

def main():
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", audio_expr(), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(FPS * DUR): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT)

if __name__ == "__main__": main()
