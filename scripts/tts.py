"""Voz de Narbona: "Tomás" (es-AR-TomasNeural, voz neural de Microsoft vía edge-tts).

Uso suelto:  python tts.py "texto" salida.mp3 [--voz es-AR-ElenaNeural] [--rate +8%]
Devuelve (desde Python) la lista de palabras con su inicio y fin en segundos,
que es lo que usa tiktok_render.py para los subtítulos palabra a palabra.

Necesita: pip install edge-tts  (gratis, sin clave; sale a speech.platform.bing.com)
"""
import asyncio
import json
import sys

import os
import ssl

import edge_tts
import edge_tts.communicate as _ec

# Detrás de un proxy con CA propia (como el entorno de Claude), edge-tts usa su
# propio bundle (certifi) y falla. Si hay SSL_CERT_FILE, se usa ese y el proxy.
if os.environ.get("SSL_CERT_FILE"):
    _ec.SSL_CTX = ssl.create_default_context(cafile=os.environ["SSL_CERT_FILE"])
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

VOZ = "es-AR-TomasNeural"
RATE = "+8%"


async def _sintetizar(texto, salida, voz, rate, pitch):
    com = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=PROXY)
    palabras = []
    with open(salida, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                ini = ch["offset"] / 1e7
                palabras.append({"t": ch["text"], "ini": ini, "fin": ini + ch["duration"] / 1e7})
    return palabras


def voz(texto, salida, voz=VOZ, rate=RATE, pitch="+0Hz"):
    for intento in range(4):
        try:
            return asyncio.run(_sintetizar(texto, salida, voz, rate, pitch))
        except Exception as e:  # la API a veces corta; reintenta
            if intento == 3:
                raise
            print("tts reintento:", e, file=sys.stderr)


if __name__ == "__main__":
    args = sys.argv[1:]
    v, r = VOZ, RATE
    if "--voz" in args:
        i = args.index("--voz"); v = args[i + 1]; del args[i:i + 2]
    if "--rate" in args:
        i = args.index("--rate"); r = args[i + 1]; del args[i:i + 2]
    print(json.dumps(voz(args[0], args[1], v, r), ensure_ascii=False, indent=1))
