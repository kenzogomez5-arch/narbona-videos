"""Escenas en dibujo plano (estilo historieta) para los TikTok de "historia".

Uso:  python scripts/escenas_dibujo.py CARPETA_SALIDA          (historia Hoka trucha)
      python scripts/escenas_dibujo.py cerro CARPETA_SALIDA    (historia primera carrera en el cerro)
Genera PNG 1080x1920 y los pasa a clips .mp4 de 8 s con un zoom lento,
para usarlos como "clips" en tiktok_render.py (ver guiones/*-historia-*.json).
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
AQUI = os.path.dirname(os.path.abspath(__file__))
F_ANTON = os.path.join(AQUI, "fonts", "Anton-Regular.ttf")
F_POP = os.path.join(AQUI, "fonts", "Poppins-SemiBold.ttf")

PIEL = (236, 188, 150)
PELO = (52, 36, 30)
REMERA = (240, 120, 40)
PANTALON = (40, 60, 110)
NEGRO = (25, 25, 30)
BLANCO = (255, 255, 255)


def fuente(path, tam):
    return ImageFont.truetype(path, tam)


def cielo(d, arriba=(120, 190, 245), abajo=(200, 232, 255)):
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(arriba[i] + (abajo[i] - arriba[i]) * k) for i in range(3)))


def nube(d, x, y, s=1.0):
    for dx, dy, r in ((0, 0, 60), (70, -25, 75), (150, 0, 60), (75, 20, 60)):
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=BLANCO)


def living(d):
    d.rectangle([0, 0, W, H], fill=(250, 226, 190))
    d.rectangle([0, 1250, W, H], fill=(190, 140, 95))
    d.rectangle([120, 260, 520, 640], fill=(140, 200, 240), outline=BLANCO, width=18)  # ventana
    nube(d, 200, 400, 0.6)
    d.rounded_rectangle([60, 1000, 1020, 1330], 60, fill=(90, 130, 170))  # sillón
    d.rounded_rectangle([60, 880, 1020, 1060], 60, fill=(110, 150, 190))
    d.rounded_rectangle([250, 1380, 830, 1460], 20, fill=(150, 100, 60))  # mesa


def persona(d, cx, base, cara="feliz", brazo_arriba=False, escala=1.0, celular=False):
    s = escala
    def S(v):
        return v * s
    # piernas
    d.rounded_rectangle([cx - S(110), base - S(420), cx - S(15), base], S(40), fill=PANTALON)
    d.rounded_rectangle([cx + S(15), base - S(420), cx + S(110), base], S(40), fill=PANTALON)
    d.ellipse([cx - S(140), base - S(40), cx - S(5), base + S(30)], fill=NEGRO)
    d.ellipse([cx + S(5), base - S(40), cx + S(140), base + S(30)], fill=NEGRO)
    # torso
    top = base - S(820)
    d.rounded_rectangle([cx - S(170), top, cx + S(170), base - S(380)], S(80), fill=REMERA)
    # brazos
    if brazo_arriba:
        d.line([(cx + S(150), top + S(80)), (cx + S(300), top - S(150))], fill=REMERA, width=int(S(70)))
        d.ellipse([cx + S(260), top - S(210), cx + S(350), top - S(120)], fill=PIEL)
    else:
        d.line([(cx + S(155), top + S(80)), (cx + S(220), top + S(360))], fill=REMERA, width=int(S(70)))
        d.ellipse([cx + S(180), top + S(330), cx + S(270), top + S(420)], fill=PIEL)
    if celular:
        d.line([(cx - S(155), top + S(80)), (cx - S(60), top + S(260))], fill=REMERA, width=int(S(70)))
        d.rounded_rectangle([cx - S(120), top + S(150), cx - S(20), top + S(320)], S(14), fill=NEGRO)
        d.ellipse([cx - S(100), top + S(230), cx - S(20), top + S(310)], fill=PIEL)
    else:
        d.line([(cx - S(155), top + S(80)), (cx - S(220), top + S(360))], fill=REMERA, width=int(S(70)))
        d.ellipse([cx - S(270), top + S(330), cx - S(180), top + S(420)], fill=PIEL)
    # cabeza
    hy = top - S(250)
    d.ellipse([cx - S(190), hy - S(190), cx + S(190), hy + S(200)], fill=PIEL)
    d.chord([cx - S(195), hy - S(200), cx + S(195), hy + S(120)], 180, 360, fill=PELO)
    d.ellipse([cx - S(225), hy - S(10), cx - S(165), hy + S(70)], fill=PIEL)
    d.ellipse([cx + S(165), hy - S(10), cx + S(225), hy + S(70)], fill=PIEL)
    ey = hy + S(40)
    if cara == "enojado":
        d.line([(cx - S(120), ey - S(70)), (cx - S(30), ey - S(35))], fill=NEGRO, width=int(S(16)))
        d.line([(cx + S(120), ey - S(70)), (cx + S(30), ey - S(35))], fill=NEGRO, width=int(S(16)))
    for ex in (cx - S(75), cx + S(75)):
        if cara == "plata":
            d.text((ex, ey), "$", font=fuente(F_ANTON, int(S(110))), fill=(40, 170, 60), anchor="mm")
        else:
            d.ellipse([ex - S(32), ey - S(38), ex + S(32), ey + S(38)], fill=BLANCO)
            d.ellipse([ex - S(16), ey - S(16), ex + S(16), ey + S(20)], fill=NEGRO)
    my = hy + S(135)
    if cara in ("feliz", "plata"):
        d.chord([cx - S(80), my - S(50), cx + S(80), my + S(50)], 0, 180, fill=(150, 40, 40))
    elif cara == "sorpresa":
        d.ellipse([cx - S(35), my - S(30), cx + S(35), my + S(50)], fill=(150, 40, 40))
    else:
        d.chord([cx - S(80), my, cx + S(80), my + S(90)], 180, 360, fill=(150, 40, 40))
    return hy


def billetes(d, x, y, n=7):
    for i in range(n):
        dx, dy = (i % 4) * 95, -(i // 4) * 40
        d.rounded_rectangle([x + dx, y + dy, x + dx + 170, y + dy + 75], 10, fill=(110, 190, 110), outline=(40, 120, 50), width=5)
        d.ellipse([x + dx + 65, y + dy + 18, x + dx + 105, y + dy + 58], outline=(40, 120, 50), width=5)


def zapatilla(d, x, y, s=1.0, trucha=False, marca=None):
    def S(v):
        return v * s
    capellada = (235, 235, 240) if not trucha else (225, 220, 200)
    d.rounded_rectangle([x, y + S(110), x + S(620), y + S(230)], S(60), fill=(245, 200, 120))  # suela
    d.pieslice([x + S(40), y - S(120), x + S(560), y + S(330)], 180, 360, fill=capellada)
    d.rectangle([x + S(40), y + S(100), x + S(600), y + S(120)], fill=capellada)
    if trucha:
        # suela despegada en la punta
        d.polygon([(x + S(420), y + S(170)), (x + S(640), y + S(150)), (x + S(650), y + S(260)), (x + S(420), y + S(235))], fill=(245, 200, 120))
        d.polygon([(x + S(430), y + S(120)), (x + S(610), y + S(110)), (x + S(640), y + S(150)), (x + S(430), y + S(165))], fill=(60, 40, 30))
        d.text((x + S(300), y + S(10)), "HOKKA", font=fuente(F_ANTON, int(S(95))), fill=(70, 90, 200), anchor="mm")
    else:
        d.text((x + S(300), y + S(10)), marca or "HOKA", font=fuente(F_ANTON, int(S(95))), fill=(30, 70, 160), anchor="mm")


def celular_grande(img, lineas):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, 230, 910, 1650], 80, fill=NEGRO)
    d.rounded_rectangle([200, 290, 880, 1600], 50, fill=(242, 242, 247))
    return d


def esc_plata(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    living(d)
    persona(d, 540, 1400, cara="plata", brazo_arriba=True)
    billetes(d, 290, 1330)
    d.text((540, 1600), "$200.000", font=fuente(F_ANTON, 160), fill=(40, 150, 60), anchor="mm", stroke_width=10, stroke_fill=BLANCO)
    img.save(path)


def esc_publicacion(path):
    img = Image.new("RGB", (W, H)); cielo(ImageDraw.Draw(img), (255, 220, 170), (250, 240, 225))
    d = celular_grande(img, [])
    d.rectangle([200, 290, 880, 410], fill=(24, 119, 242))
    d.text((540, 352), "Marketplace", font=fuente(F_POP, 52), fill=BLANCO, anchor="mm")
    d.rounded_rectangle([250, 460, 830, 1000], 30, fill=(225, 225, 230))
    zapatilla(d, 285, 680, 0.82, trucha=True)
    d.text((250, 1050), "$90.000", font=fuente(F_ANTON, 120), fill=NEGRO)
    d.text((250, 1200), "Hoka originales 100%", font=fuente(F_POP, 50), fill=(60, 60, 70))
    d.text((250, 1270), "nuevas, todos los talles", font=fuente(F_POP, 42), fill=(110, 110, 120))
    d.rounded_rectangle([250, 1400, 830, 1510], 30, fill=(24, 119, 242))
    d.text((540, 1455), "Enviar mensaje", font=fuente(F_POP, 46), fill=BLANCO, anchor="mm")
    img.save(path)


def burbuja(d, y, texto, mio):
    f = fuente(F_POP, 50)
    w = d.textlength(texto, font=f) + 70
    if mio:
        x1 = 860; x0 = x1 - w; col, tc = (24, 119, 242), BLANCO
    else:
        x0 = 220; x1 = x0 + w; col, tc = (225, 225, 232), NEGRO
    d.rounded_rectangle([x0, y, x1, y + 110], 50, fill=col)
    d.text((x0 + 35, y + 55), texto, font=f, fill=tc, anchor="lm")


def esc_chat(path):
    img = Image.new("RGB", (W, H)); cielo(ImageDraw.Draw(img), (255, 220, 170), (250, 240, 225))
    d = celular_grande(img, [])
    d.rectangle([200, 290, 880, 420], fill=BLANCO)
    d.ellipse([230, 315, 310, 395], fill=(180, 180, 190))
    d.text((335, 355), "Vendedor", font=fuente(F_POP, 48), fill=NEGRO, anchor="lm")
    burbuja(d, 560, "¿Siguen disponibles?", True)
    burbuja(d, 720, "Sí amigo", False)
    burbuja(d, 870, "Pasame el 50%", False)
    burbuja(d, 1000, "de anticipo 🙏".replace(" 🙏", ""), False)
    burbuja(d, 1180, "Dale, te transfiero", True)
    img.save(path)


def esc_caja(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(245, 225, 200)); d.rectangle([0, 1300, W, H], fill=(170, 120, 80))
    d.rectangle([90, 250, 560, 1300], fill=(150, 90, 50)); d.ellipse([480, 760, 520, 800], fill=(240, 200, 80))  # puerta
    persona(d, 760, 1720, cara="sorpresa", escala=0.85)
    d.polygon([(130, 1350), (620, 1350), (660, 1700), (90, 1700)], fill=(196, 150, 100))  # caja
    d.text((375, 1520), "HOKKA", font=fuente(F_ANTON, 130), fill=(60, 60, 60), anchor="mm")
    d.text((375, 1630), "made in ???", font=fuente(F_POP, 40), fill=(80, 60, 40), anchor="mm")
    img.save(path)


def esc_suela(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(250, 235, 215))
    d.rectangle([0, 1250, W, H], fill=(200, 160, 120))
    zapatilla(d, 130, 900, 1.25, trucha=True)
    for x, y in ((180, 700), (880, 760)):
        d.line([(x - 40, y - 40), (x + 40, y + 40)], fill=(220, 50, 40), width=18)
        d.line([(x - 40, y + 40), (x + 40, y - 40)], fill=(220, 50, 40), width=18)
    img.save(path)


def esc_enojado(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(230 - y // 30, 80, 60))
    hy = persona(d, 540, 2500, cara="enojado", escala=1.6)
    d.text((540, 300), "-$90.000", font=fuente(F_ANTON, 200), fill=BLANCO, anchor="mm", stroke_width=10, stroke_fill=(120, 20, 20))
    img.save(path)


def a_clip(png, mp4, segs=8):
    n = segs * 30
    vf = ("scale=1296:2304,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          ":d=%d:s=%dx%d:fps=30,format=yuv420p" % (n, W, H))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", png, "-t", str(segs), "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", mp4], check=True)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "clips"
    os.makedirs(out, exist_ok=True)
    for nombre, fn in (("dib-plata", esc_plata), ("dib-publicacion", esc_publicacion), ("dib-chat", esc_chat),
                       ("dib-caja", esc_caja), ("dib-suela", esc_suela), ("dib-enojado", esc_enojado)):
        png = os.path.join(out, nombre + ".png")
        fn(png)
        a_clip(png, os.path.join(out, nombre + ".mp4"))
        print("ok", nombre)


if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] != "cerro"):
    main()


# --- Historia "primera carrera en el cerro" ---

def cerro_fondo(d, arriba=(120, 190, 245)):
    cielo(d, arriba, (220, 238, 255))
    nube(d, 120, 260, 0.7); nube(d, 700, 380, 0.5)
    d.polygon([(-100, 1300), (300, 600), (700, 1300)], fill=(110, 140, 90))
    d.polygon([(300, 1300), (760, 480), (1250, 1300)], fill=(90, 120, 75))
    d.polygon([(690, 600), (760, 480), (830, 600)], fill=BLANCO)
    d.rectangle([0, 1280, W, H], fill=(170, 125, 80))


def piedras(d, n=9, y0=1350):
    import random
    r = random.Random(4)
    for _ in range(n):
        x, y, s = r.randint(0, W), r.randint(y0, H - 100), r.randint(40, 110)
        d.ellipse([x, y, x + s * 1.5, y + s], fill=(120, 110, 100), outline=(80, 70, 65), width=6)


def esc_largada(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    cerro_fondo(d)
    d.rectangle([60, 560, 90, 1400], fill=(60, 60, 60)); d.rectangle([990, 560, 1020, 1400], fill=(60, 60, 60))
    d.rectangle([60, 540, 1020, 670], fill=(230, 60, 50))
    d.text((540, 605), "LARGADA 10K TRAIL", font=fuente(F_ANTON, 90), fill=BLANCO, anchor="mm")
    persona(d, 540, 1780, cara="feliz", brazo_arriba=True, escala=0.85)
    d.rectangle([450, 1150, 630, 1270], fill=BLANCO, outline=NEGRO, width=5)
    d.text((540, 1210), "127", font=fuente(F_ANTON, 80), fill=NEGRO, anchor="mm")
    img.save(path)


def esc_lindas(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(255, 235 - y // 25, 200))
    zapatilla(d, 230, 1050, 1.0, marca="GYM")
    for x, y in ((200, 820), (880, 900), (520, 700), (900, 1300)):
        d.polygon([(x, y - 50), (x + 14, y - 14), (x + 50, y), (x + 14, y + 14), (x, y + 50), (x - 14, y + 14), (x - 50, y), (x - 14, y - 14)], fill=(255, 210, 0))
    d.text((540, 1500), "las del gym", font=fuente(F_POP, 70), fill=(90, 60, 40), anchor="mm")
    img.save(path)


def esc_patina(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    cielo(d)
    d.polygon([(0, 700), (W, 1350), (W, H), (0, H)], fill=(170, 125, 80))  # bajada
    piedras(d, 12, 1250)
    # persona inclinada: dibujar en otra imagen y rotar
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
    persona(pd, 540, 1750, cara="sorpresa", brazo_arriba=True, escala=0.8)
    p = p.rotate(28, center=(540, 1300))
    img.paste(p, (0, -120), p)
    for i in range(4):
        d.line([(160 + i * 50, 1380 + i * 30), (60 + i * 50, 1420 + i * 30)], fill=(120, 90, 60), width=12)
    d.text((540, 450), "¡¡AAAH!!", font=fuente(F_ANTON, 150), fill=BLANCO, anchor="mm", stroke_width=10, stroke_fill=(200, 60, 40))
    img.save(path)


def esc_llegada(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    cerro_fondo(d, (200, 150, 160))
    d.rectangle([60, 560, 90, 1400], fill=(60, 60, 60)); d.rectangle([990, 560, 1020, 1400], fill=(60, 60, 60))
    d.rectangle([60, 540, 1020, 670], fill=(70, 70, 80))
    d.text((540, 605), "LLEGADA", font=fuente(F_ANTON, 100), fill=BLANCO, anchor="mm")
    persona(d, 540, 1780, cara="triste", escala=0.85)
    for x, y in ((380, 1650), (620, 1700), (700, 1600)):
        d.ellipse([x, y, x + 90, y + 50], fill=(110, 80, 50))
    d.text((540, 420), "puesto 98 de 98", font=fuente(F_POP, 70), fill=BLANCO, anchor="mm")
    img.save(path)


def esc_suelas(path):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(245, 240, 230))
    d.line([(540, 300), (540, 1650)], fill=(200, 200, 200), width=8)
    d.text((280, 420), "ASFALTO", font=fuente(F_ANTON, 100), fill=(60, 60, 70), anchor="mm")
    d.text((800, 420), "CERRO", font=fuente(F_ANTON, 100), fill=(70, 110, 60), anchor="mm")
    # suela lisa
    d.rounded_rectangle([150, 1150, 410, 1650], 120, fill=(70, 70, 75))
    for y in range(1200, 1620, 70):
        d.line([(190, y), (370, y)], fill=(95, 95, 100), width=10)
    # suela con tacos
    d.rounded_rectangle([670, 1150, 930, 1650], 120, fill=(60, 60, 60))
    for y in range(1190, 1620, 75):
        for x in (700, 770, 840):
            d.polygon([(x, y), (x + 50, y + 15), (x + 40, y + 55), (x - 5, y + 45)], fill=(240, 120, 40))
    img.save(path)


def main_cerro():
    out = sys.argv[2] if len(sys.argv) > 2 else "clips"
    os.makedirs(out, exist_ok=True)
    for nombre, fn in (("cer-largada", esc_largada), ("cer-lindas", esc_lindas), ("cer-patina", esc_patina),
                       ("cer-llegada", esc_llegada), ("cer-suelas", esc_suelas)):
        png = os.path.join(out, nombre + ".png")
        fn(png)
        a_clip(png, os.path.join(out, nombre + ".mp4"))
        print("ok", nombre)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "cerro":
    main_cerro()
