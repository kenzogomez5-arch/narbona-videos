"""Arma un TikTok/Reel de Narbona (1080x1920, 30 fps) desde un guion JSON.

Uso:  python scripts/tiktok_render.py guiones/2026-12-14-algo.json [--clips CARPETA] [--out SALIDA.mp4]

Formato visual (copiado de videos/2026-12-tiktok-d10.mp4):
- Clip real de la zapatilla en la caja, cortes de ~1 s.
- Gancho arriba en Anton blanco (última línea en amarillo) sobre franja oscura.
- Chip amarillo con el tema ("TALLE CORRECTO", "PARTE 1/3"): abajo a la izquierda
  mientras está el gancho y después arriba a la izquierda.
- Subtítulos de 2-3 palabras al centro, Anton, palabras clave en amarillo.
- "NARBONA" naranja abajo.
- Cierre en fondo oscuro: "GUARDALO" amarillo, "y seguinos", pastilla naranja.
- Voz "Tomás" (es-AR-TomasNeural) con tts.py; subtítulos sincronizados palabra a palabra.

Guion (JSON):
{
  "salida": "videos/2026-12-14-cual-te-sirve.mp4",
  "chip": "CUÁL TE SIRVE",
  "gancho": ["¿ASFALTO", "O CERRO?"],
  "voz": "es-AR-TomasNeural", "rate": "+8%",
  "corte": 1.1,
  "segmentos": [
    {"texto": "Si corrés en *asfalto*...", "clips": ["clifton10.mov@0.5", "clifton10.mov@4"]},
    {"texto": "...", "clips": [...], "grande": "$185.000", "chip": "PRECIO"}
  ],
  "cierre": {"titulo": "GUARDALO", "sub": "y seguinos", "pastilla": "para no perderte la próxima", "dur": 2.2},
  "musica": "opcional.mp3"
}
Las palabras entre *asteriscos* salen en amarillo (los asteriscos no se leen).
"clips" son archivos de la carpeta --clips (por defecto ./clips) con @segundo de inicio;
el segmento los va rotando en cortes de "corte" segundos, avanzando dentro de cada clip.

Necesita ffmpeg (con libass), Pillow y edge-tts.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import tts  # noqa: E402

FUENTES = os.path.join(AQUI, "fonts")
W, H, FPS = 1080, 1920, 30
AMARILLO = (255, 210, 31)
NARANJA = (255, 92, 26)
OSCURO = (14, 14, 16)
PAUSA = 0.12  # silencio entre segmentos


def ass_color(rgb):
    r, g, b = rgb
    return "&H00%02X%02X%02X" % (b, g, r)


AM, NA, BL = ass_color(AMARILLO), ass_color(NARANJA), "&H00FFFFFF"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit("falló: " + " ".join(cmd[:6]))
    return r.stdout


def dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9$.]", "", s).strip(".")


def t_ass(t):
    t = max(0, t)
    return "%d:%02d:%02d.%02d" % (t // 3600, (t % 3600) // 60, int(t % 60), int(round((t % 1) * 100)) % 100)


def esc(s):
    return s.replace("{", "(").replace("}", ")").replace("\\", "/")


# ---------- voz ----------

def marcar_pausas(ws, texto):
    """La voz devuelve las palabras sin puntuación: la busco en el texto para cortar los subtítulos ahí."""
    pos = 0
    for w in ws:
        i = texto.find(w["t"], pos)
        if i < 0:
            continue
        pos = i + len(w["t"])
        resto = texto[pos:pos + 2]
        w["pausa"] = bool(re.match(r"\s*[.,!?;:…]", resto)) or bool(re.match(r"[.,!?;:…]", resto))
        if resto[:1] in ".,!?;:…":
            pos += 1

def sintetizar(guion, tmp):
    """Una pista de voz por segmento; devuelve palabras con tiempo absoluto y bordes de segmentos."""
    voz, rate = guion.get("voz", tts.VOZ), guion.get("rate", tts.RATE)
    t0, palabras, bordes, partes = 0.0, [], [], []
    for i, seg in enumerate(guion["segmentos"]):
        claves = {norm(w) for w in re.findall(r"\*([^*]+)\*", seg["texto"]) for w in w.split()}
        limpio = seg["texto"].replace("*", "")
        mp3 = os.path.join(tmp, "voz%02d.mp3" % i)
        ws = tts.voz(limpio, mp3, voz, rate)
        marcar_pausas(ws, limpio)
        d = dur(mp3)
        for w in ws:
            palabras.append({**w, "ini": w["ini"] + t0, "fin": w["fin"] + t0, "clave": norm(w["t"]) in claves, "seg": i})
        bordes.append((t0, t0 + d))
        partes.append(mp3)
        t0 += d + PAUSA
    # una sola pista con las pausas
    wav = os.path.join(tmp, "voz.wav")
    filtros, entradas = [], []
    for i, p in enumerate(partes):
        entradas += ["-i", p]
        filtros.append("[%d:a]aresample=48000,apad=pad_dur=%.3f[a%d]" % (i, PAUSA, i))
    filtros.append("".join("[a%d]" % i for i in range(len(partes))) + "concat=n=%d:v=0:a=1[o]" % len(partes))
    run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[o]", "-ac", "2", wav])
    return palabras, bordes, wav, t0


# ---------- video ----------

def cortes(seg, ini, fin, clips_dir, largo):
    """Lista de (archivo, desde, duración) para cubrir [ini, fin)."""
    fuentes = []
    for c in seg["clips"]:
        f, _, s = c.partition("@")
        path = os.path.join(clips_dir, f)
        fuentes.append([path, float(s or 0), dur(path)])
    out, t, k = [], ini, 0
    while t < fin - 0.05:
        d = min(largo, fin - t)
        if fin - (t + d) < 0.45:  # no dejar un corte final muy corto
            d = fin - t
        src = fuentes[k % len(fuentes)]
        if src[1] + d > src[2] - 0.1:
            src[1] = 0.2
        out.append((src[0], src[1], d))
        src[1] += d + 0.3
        t += d
        k += 1
    return out


def render_cortes(lista, tmp):
    archivos = []
    for i, (src, ss, d) in enumerate(lista):
        o = os.path.join(tmp, "c%03d.mp4" % i)
        zoom = 1.0 if i % 2 == 0 else 1.06
        vf = ("scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=%d"
              % (int(W * zoom), int(H * zoom), W, H, FPS))
        run(["ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % ss, "-i", src, "-t", "%.3f" % d, "-an",
             "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", o])
        archivos.append(o)
    return archivos


def fuente(nombre, tam):
    return ImageFont.truetype(os.path.join(FUENTES, nombre), tam)


def placa_cierre(c, path):
    img = Image.new("RGB", (W, H), OSCURO)
    d = ImageDraw.Draw(img)
    for y in range(H):  # leve degradé
        k = abs(y - H * 0.45) / H
        d.line([(0, y), (W, y)], fill=(int(30 - 18 * k), int(26 - 16 * k), int(26 - 16 * k)))
    d.text((W / 2, 690), c.get("titulo", "GUARDALO"), font=fuente("Anton-Regular.ttf", 190), fill=AMARILLO, anchor="mm")
    d.text((W / 2, 850), c.get("sub", "y seguinos"), font=fuente("Poppins-SemiBold.ttf", 62), fill=(255, 255, 255), anchor="mm")
    if c.get("pastilla"):
        f = fuente("Poppins-SemiBold.ttf", 46)
        tw = d.textlength(c["pastilla"], font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 40, 940, W / 2 + tw / 2 + 40, 1030], radius=30, fill=NARANJA)
        d.text((W / 2, 985), c["pastilla"], font=f, fill=OSCURO, anchor="mm")
    d.text((W / 2, 1480), "NARBONA", font=fuente("Anton-Regular.ttf", 110), fill=NARANJA, anchor="mm")
    img.save(path)


# ---------- textos (ASS) ----------

def grupos(palabras):
    gs, cur = [], []
    for w in palabras:
        cur.append(w)
        txt = " ".join(x["t"] for x in cur)
        if len(cur) >= 3 or len(txt) >= 12 or w.get("pausa"):
            gs.append(cur)
            cur = []
    if cur:
        gs.append(cur)
    return gs


def escribir_ass(guion, palabras, bordes, largo, path):
    gancho = guion.get("gancho", [])
    fin_gancho = guion.get("gancho_dur", max(2.4, bordes[0][1] if bordes else 2.4))
    est = [
        # nombre, fuente, tam, color, borde, sombra, alineación, margen_v
        ("Sub", "Anton", 190, BL, 9, 3, 5, 0),
        ("Gancho", "Anton", 215, BL, 4, 0, 8, 0),
        ("Chip", "Poppins SemiBold", 66, "&H00101010", 0, 0, 7, 0),
        ("Marca", "Anton", 105, NA, 4, 0, 2, 60),
        ("Grande", "Anton", 420, AM, 12, 4, 5, 0),
    ]
    lin = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % W, "PlayResY: %d" % H, "WrapStyle: 2", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
           "MarginR, MarginV, Encoding"]
    for n, f, s, c, b, sh, al, mv in est:
        bs, back, outl = (3, AM.replace("&H00", "&H00"), AM) if n == "Chip" else (1, "&H80000000", "&H00000000")
        lin.append("Style: %s,%s,%d,%s,%s,%s,%s,0,0,0,0,100,100,0,0,%d,%d,%d,%d,40,40,%d,1"
                   % (n, f, s, c, c, outl, back, bs, b if n != "Chip" else 10, sh, al, mv))
    lin += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ev = lambda capa, a, b, st, txt: lin.append("Dialogue: %d,%s,%s,%s,,0,0,0,,%s" % (capa, t_ass(a), t_ass(b), st, txt))

    # gancho arriba (la franja oscura la pone ffmpeg con drawbox)
    if gancho:
        partes = ["{\\fs%d}%s" % (min(215, int(215 * 12 / max(len(l), 1))), esc(l)) for l in gancho]
        partes[-1] = "{\\c%s}%s" % (AM, partes[-1])
        ev(2, 0, fin_gancho, "Gancho", "{\\pos(540,120)}" + "\\N".join(partes))
    # chip: abajo a la izquierda con el gancho, después arriba
    chips = []
    for i, seg in enumerate(guion["segmentos"]):
        ch = seg.get("chip", guion.get("chip"))
        a, b = bordes[i][0], (bordes[i + 1][0] if i + 1 < len(bordes) else largo)
        chips.append((a, b, ch))
    for a, b, ch in chips:
        if not ch:
            continue
        if a < fin_gancho:
            ev(3, a, min(b, fin_gancho), "Chip", "{\\pos(50,1560)}" + esc(ch))
        if b > fin_gancho:
            ev(3, max(a, fin_gancho), b, "Chip", "{\\pos(50,80)}" + esc(ch))
    ev(1, 0, largo, "Marca", "NARBONA")

    # subtítulos o texto grande
    grandes = {i: s["grande"] for i, s in enumerate(guion["segmentos"]) if s.get("grande")}
    for i, txt in grandes.items():
        b = bordes[i + 1][0] if i + 1 < len(bordes) else largo
        ev(4, bordes[i][0] + 0.15, b, "Grande", "{\\fad(80,0)\\fscx70\\fscy70\\t(0,180,\\fscx100\\fscy100)}" + esc(txt))
    gs = grupos([w for w in palabras if w["seg"] not in grandes])
    for k, g in enumerate(gs):
        a = g[0]["ini"]
        sig = gs[k + 1][0]["ini"] if k + 1 < len(gs) else largo
        b = sig if sig - g[-1]["fin"] < 0.6 else g[-1]["fin"] + 0.25
        txt = " ".join(("{\\c%s}%s{\\c%s}" % (AM, esc(w["t"].upper()), BL)) if w["clave"] else esc(w["t"].upper()) for w in g)
        n = len(" ".join(w["t"] for w in g))
        fs = min(190, int(190 * 13 / max(n, 1)))
        ev(5, a, b, "Sub", "{\\pos(540,1230)\\fs%d\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}" % fs + txt)
    open(path, "w", encoding="utf-8").write("\n".join(lin) + "\n")
    return fin_gancho


# ---------- todo junto ----------

def main():
    args = sys.argv[1:]
    clips_dir, salida = "clips", None
    if "--clips" in args:
        i = args.index("--clips"); clips_dir = args[i + 1]; del args[i:i + 2]
    if "--out" in args:
        i = args.index("--out"); salida = args[i + 1]; del args[i:i + 2]
    guion = json.load(open(args[0], encoding="utf-8"))
    salida = salida or guion["salida"]
    tmp = tempfile.mkdtemp(prefix="tiktok_")

    palabras, bordes, voz_wav, largo_voz = sintetizar(guion, tmp)
    largo = largo_voz + 0.35
    lista = []
    for i, seg in enumerate(guion["segmentos"]):
        a = bordes[i][0]
        b = bordes[i + 1][0] if i + 1 < len(bordes) else largo
        lista += cortes(seg, a, b, clips_dir, seg.get("corte", guion.get("corte", 1.1)))
    archivos = render_cortes(lista, tmp)
    lst = os.path.join(tmp, "lista.txt")
    open(lst, "w").write("".join("file '%s'\n" % a for a in archivos))
    cuerpo = os.path.join(tmp, "cuerpo.mp4")
    ass = os.path.join(tmp, "textos.ass")
    fin_gancho = escribir_ass(guion, palabras, bordes, largo, ass)
    vf = ("drawbox=x=0:y=0:w=iw:h=%d:color=black@0.55:t=fill:enable='lt(t,%.2f)',"
          "subtitles=%s:fontsdir=%s" % (150 + 235 * len(guion.get("gancho", [])), fin_gancho, ass, FUENTES))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-t", "%.3f" % largo, "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), cuerpo])

    c = guion.get("cierre", {})
    png = os.path.join(tmp, "cierre.png")
    placa_cierre(c, png)
    dc = c.get("dur", 2.2)
    cierre = os.path.join(tmp, "cierre.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", png, "-t", "%.2f" % dc, "-vf",
         "fps=%d,format=yuv420p,fade=in:st=0:d=0.15" % FPS, "-c:v", "libx264", "-preset", "medium", "-crf", "19", cierre])
    open(lst, "w").write("file '%s'\nfile '%s'\n" % (cuerpo, cierre))
    video = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

    total = largo + dc
    entradas = ["-i", video, "-i", voz_wav]
    mezcla = "[1:a]apad,atrim=0:%.3f,loudnorm=I=-14:TP=-1.5:LRA=11[v]" % total
    if guion.get("musica"):
        entradas += ["-stream_loop", "-1", "-i", guion["musica"]]
        mezcla = ("[1:a]apad,atrim=0:%.3f[vz];[2:a]atrim=0:%.3f,volume=0.13,afade=out:st=%.2f:d=1[m];"
                  "[vz][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[v]"
                  % (total, total, total - 1))
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", mezcla, "-map", "0:v", "-map", "[v]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", salida])
    print("listo:", salida, "%.1f s" % total)


if __name__ == "__main__":
    main()
