"""Historia que lleva a la WEB de Narbona (1080x1920 JPG): grilla de 6 fotos + llamado.

Uso:
    python3 -I historias_web_catalogo.py paquete.json carpeta_salida/

paquete.json es una lista; cada historia lleva:
    {
      "archivo": "1-1715-web-talle",
      "titulo": ["¿No encontrás", "tu talle?"],
      "bajada": "Filtrá por tu talle y mirá todo lo que te entra",
      "fotos": ["a.jpg", "b.jpg", ...],                    # 6 fotos (de 1 a 6 sirve)
      "pie": "+100 modelos originales · fotos y videos reales",
      "llamado": "boton",   # "boton": TOCÁ ACÁ PARA VERLOS (va con sticker de link encima)
                            # "bio":   pastilla narbona.pages.dev + "Link en la bio"
      "texto_boton": "TOCÁ ACÁ PARA VERLOS",               # opcional
      "cinta": "TIENDA ONLINE • NARBONA.PAGES.DEV"         # opcional
    }
Variantes de tema sugeridas: talle, recién llegadas, envíos a todo el país, pago seguro, categorías.
"""
import json
import os
import sys

from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from historias_comun import (AMARILLO, BLANCO, OSCURO, W, centrado, cinta, fondo, foto_en_celda,
                             fuente, gancho, logo, pegar_redondeada)

COLS = (54, 557)
FILAS = (501, 857, 1213)
CELDA = (470, 328)


def historia(h):
    img = fondo()
    cinta(img, h.get("cinta", "TIENDA ONLINE • NARBONA.PAGES.DEV"))
    d = ImageDraw.Draw(img)
    gancho(d, *h["titulo"], y1=242, y2=368, tam1=92, tam2=118)
    centrado(d, 454, h.get("bajada", ""), fuente("poppins-sb", 36), BLANCO)

    for i, ruta in enumerate(h["fotos"][:6]):
        x, y = COLS[i % 2], FILAS[i // 2]
        pegar_redondeada(img, foto_en_celda(ruta, CELDA), (x, y), 22)

    d = ImageDraw.Draw(img)
    centrado(d, 1614, h.get("pie", "+100 modelos originales · fotos y videos reales"),
             fuente("poppins-sb", 36), BLANCO)

    if h.get("llamado", "boton") == "bio":
        d.rounded_rectangle((151, 1655, 929, 1784), 65, fill=AMARILLO)
        centrado(d, 1716, "narbona.pages.dev", fuente("anton", 80), OSCURO, ancho_max=720)
        centrado(d, 1814, "Link en la bio", fuente("poppins-sb", 30), BLANCO)
    else:
        d.rounded_rectangle((190, 1663, 890, 1788), 40, outline=AMARILLO, width=5)
        centrado(d, 1724, h.get("texto_boton", "TOCÁ ACÁ PARA VERLOS"), fuente("anton", 54), AMARILLO,
                 ancho_max=640)
    logo(img)
    return img


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    paquete = json.load(open(sys.argv[1], encoding="utf-8"))
    os.makedirs(sys.argv[2], exist_ok=True)
    for h in paquete:
        ruta = os.path.join(sys.argv[2], h["archivo"] + ".jpg")
        historia(h).save(ruta, quality=92)
        print(ruta)


if __name__ == "__main__":
    main()
