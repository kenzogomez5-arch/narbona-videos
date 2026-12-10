"""Piezas compartidas de las historias de Narbona (1080x1920).

Lo usan historias_nuevo_ingreso.py e historias_web_catalogo.py.
Estilo copiado de las historias de dic-2026 (narbona-videos/historias/diarias-1208):
fondo negro a marrón, cinta amarilla arriba, gancho en Anton blanco + amarillo,
textos en Poppins y el logo N chico abajo.
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "fonts")
LOGO = os.path.join(AQUI, "..", "logo", "narbona-logo-blanco-transparente.png")

W, H = 1080, 1920
AMARILLO = (255, 210, 31)
NARANJA = (255, 92, 26)
SALMON = (242, 160, 123)
BLANCO = (255, 255, 255)
OSCURO = (22, 16, 14)
CELDA = (34, 28, 26)


def fuente(nombre, tam):
    archivos = {
        "anton": "Anton-Regular.ttf",
        "poppins": "Poppins-Medium.ttf",
        "poppins-sb": "Poppins-SemiBold.ttf",
    }
    return ImageFont.truetype(os.path.join(FUENTES, archivos[nombre]), tam)


def fondo():
    """Degradé vertical: casi negro arriba, marrón hacia el precio y oscuro de nuevo abajo."""
    puntos = [(0.0, (16, 11, 10)), (0.35, (22, 14, 11)), (0.72, (60, 31, 15)), (1.0, (18, 12, 10))]
    col = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        for (t0, c0), (t1, c1) in zip(puntos, puntos[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0)
                col.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
                break
    return col.resize((W, H))


def cinta(img, texto):
    """Cinta amarilla levemente inclinada arriba de todo, con el texto repetido."""
    f = fuente("anton", 58)
    banda = Image.new("RGBA", (W + 200, 100), AMARILLO + (255,))
    d = ImageDraw.Draw(banda)
    rep = (texto.strip() + "  •  ") * 8
    d.text((-60, 50), rep, font=f, fill=OSCURO, anchor="lm")
    banda = banda.rotate(1.6, resample=Image.BICUBIC, expand=True)
    img.paste(banda, (-100, -22), banda)


def centrado(d, y, texto, f, color, ancho_max=W - 60):
    """Texto centrado; achica la fuente si no entra en el ancho."""
    while d.textlength(texto, font=f) > ancho_max and f.size > 20:
        f = ImageFont.truetype(f.path, f.size - 2)
    d.text((W // 2, y), texto, font=f, fill=color, anchor="mm")
    return f


def gancho(d, linea1, linea2, y1=242, y2=350, tam1=92, tam2=92):
    centrado(d, y1, linea1.upper(), fuente("anton", tam1), BLANCO)
    centrado(d, y2, linea2.upper(), fuente("anton", tam2), AMARILLO)


def foto_con_fondo(ruta, caja):
    """Foto entera en el centro y la misma foto ampliada y desenfocada atrás."""
    w, h = caja
    foto = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    atras = ImageOps.fit(foto, (w, h)).filter(ImageFilter.GaussianBlur(28))
    frente = foto.copy()
    frente.thumbnail((w, h), Image.LANCZOS)
    if frente.size[0] < w and frente.size[1] < h:  # foto chica: agrandar hasta el borde
        frente = ImageOps.contain(foto, (w, h), Image.LANCZOS)
    atras.paste(frente, ((w - frente.size[0]) // 2, (h - frente.size[1]) // 2))
    return atras


def foto_en_celda(ruta, caja, color=CELDA):
    """Foto entera sobre fondo oscuro (para la grilla de la web)."""
    w, h = caja
    foto = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    foto = ImageOps.contain(foto, (w, h), Image.LANCZOS)
    celda = Image.new("RGB", (w, h), color)
    celda.paste(foto, ((w - foto.size[0]) // 2, (h - foto.size[1]) // 2))
    return celda


def redondear(im, radio):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radio, fill=255)
    return m


def pegar_redondeada(img, im, pos, radio, borde=None, grosor=5):
    img.paste(im, pos, redondear(im, radio))
    if borde:
        x, y = pos
        ImageDraw.Draw(img).rounded_rectangle(
            (x, y, x + im.size[0] - 1, y + im.size[1] - 1), radio, outline=borde, width=grosor)


def logo(img, y_centro=1872, alto=52):
    marca = Image.open(LOGO).convert("RGBA")
    marca = marca.crop(marca.getbbox())
    marca.thumbnail((alto, alto), Image.LANCZOS)
    img.paste(marca, ((W - marca.size[0]) // 2, y_centro - marca.size[1] // 2), marca)


def pesos(n):
    return "$" + f"{int(round(n)):,}".replace(",", ".")
