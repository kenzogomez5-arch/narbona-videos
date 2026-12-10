"""Historia de NUEVO INGRESO de Narbona (1080x1920 JPG).

Uso:
    python3 -I historias_nuevo_ingreso.py paquete.json carpeta_salida/

paquete.json es una lista; cada historia lleva:
    {
      "archivo": "3-1830-asics-kayano32-negra",      # nombre sin .jpg
      "gancho": ["¿El pie se te va", "para adentro?"], # molestia del cliente, sin reclamos médicos
      "foto": "ruta/a/la/foto.jpg",                   # foto real (portada de ML o 2ª de la web)
      "modelo": "Asics Gel-Kayano 32",
      "categoria": "Running · Hombre",
      "beneficio": "Estabilidad para pisada pronadora · distancias largas",
      "precio": 200000,                               # precio de oferta de la web (contado)
      "talle": "Talle AR 42,5 · US 10 · 28 cm · último par",
      "cinta": "ORIGINAL • NUEVO INGRESO",            # opcional
      "sello": "RECIÉN LLEGADA",                      # opcional; "" para sacarlo
      "cuotas": 3,                                    # opcional (tarjeta = precio +20%)
      "recargo_tarjeta": 0.20                         # opcional
    }
Reglas: nunca mezclar nuevas y usadas en la misma pieza; precio $20.000 solo para el lote de usadas del Drive.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from historias_comun import (AMARILLO, BLANCO, NARANJA, OSCURO, SALMON, W, centrado, cinta, fondo,
                             foto_con_fondo, fuente, gancho, logo, pegar_redondeada, pesos)

MARCO = (52, 415, 1028, 1244)  # x0, y0, x1, y1 de la foto


def sello(img, texto, centro=(946, 1140), radio=106):
    if not texto:
        return
    lado = radio * 2 + 20
    capa = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.ellipse((10, 10, lado - 10, lado - 10), fill=NARANJA)
    palabras = texto.upper().split()
    lineas = [" ".join(palabras[: len(palabras) // 2 or 1]), " ".join(palabras[len(palabras) // 2 or 1:])]
    lineas = [l for l in lineas if l]
    f = fuente("anton", 46 if len(lineas) > 1 else 52)
    alto = 52
    y0 = lado / 2 - alto * (len(lineas) - 1) / 2
    for i, l in enumerate(lineas):
        d.text((lado / 2, y0 + i * alto), l, font=f, fill=BLANCO, anchor="mm")
    capa = capa.rotate(-12, resample=Image.BICUBIC)
    img.paste(capa, (centro[0] - lado // 2, centro[1] - lado // 2), capa)


def pastilla(img, y, texto):
    d = ImageDraw.Draw(img)
    f = fuente("poppins-sb", 38)
    ancho = d.textlength(texto, font=f) + 70
    x0 = (W - ancho) / 2
    d.rounded_rectangle((x0, y - 36, x0 + ancho, y + 36), 36, fill=BLANCO)
    d.text((W / 2, y + 2), texto, font=f, fill=OSCURO, anchor="mm")


def historia(h):
    img = fondo()
    cinta(img, h.get("cinta", "ORIGINAL • NUEVO INGRESO"))
    d = ImageDraw.Draw(img)
    gancho(d, *h["gancho"])

    x0, y0, x1, y1 = MARCO
    pegar_redondeada(img, foto_con_fondo(h["foto"], (x1 - x0, y1 - y0)), (x0, y0), 30, borde=AMARILLO)
    sello(img, h.get("sello", "RECIÉN LLEGADA"))

    d = ImageDraw.Draw(img)
    centrado(d, 1344, h["modelo"].upper(), fuente("anton", 96), BLANCO)
    centrado(d, 1410, h["categoria"], fuente("poppins-sb", 36), BLANCO)
    centrado(d, 1462, h["beneficio"], fuente("poppins", 34), SALMON)

    precio = h["precio"]
    centrado(d, 1606, pesos(precio), fuente("anton", 150), AMARILLO)
    cuotas = h.get("cuotas", 3)
    tarjeta = precio * (1 + h.get("recargo_tarjeta", 0.20))
    centrado(d, 1700, f"contado o transferencia  ·  o {pesos(tarjeta)} en {cuotas} cuotas sin interés",
             fuente("poppins-sb", 28), BLANCO)
    pastilla(img, 1780, h["talle"])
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
