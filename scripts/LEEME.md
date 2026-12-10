# Cómo se arman los TikTok / Reels de Narbona

1. Bajar los clips del local (Dropbox `/Narbona clips/`) a una carpeta, por ejemplo `clips/` (no se suben al repo).
2. Escribir el guion en `guiones/AAAA-MM-DD-tema.json` (ver el formato arriba de `tiktok_render.py`). Palabras entre `*asteriscos*` salen en amarillo.
3. `pip install edge-tts pillow` y tener ffmpeg.
4. `python scripts/tiktok_render.py guiones/ARCHIVO.json --clips clips/`  → deja el mp4 en `videos/`.

- Voz: "Tomás" (`es-AR-TomasNeural`), +8 % de velocidad. Para voz de mujer: `"voz": "es-AR-ElenaNeural"` en el guion.
- Fuentes: Anton y Poppins en `scripts/fonts/`.
- Reglas de contenido: no mezclar nuevas con usadas, sin reclamos médicos, gancho por la molestia del cliente, cierre con "seguinos" o "comentá". Precios siempre sacados de narbona.pages.dev/api/catalogo el mismo día.
