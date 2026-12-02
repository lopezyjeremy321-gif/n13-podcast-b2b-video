"""Muestra de N13 con material propio: un episodio de podcast B2B SINTÉTICO (guion propio, voces locales de Windows, personas
ficticias) convertido en lo que entrega el retainer: video completo 16:9 con subtítulos, 2 shorts verticales 1080×1920 con
subtítulos palabra a palabra en inglés y su versión con subtítulos en español, WebVTT, transcripción y miniaturas.

Etapas (cada una se cronometra; los tiempos van a web/muestras/indice.json):
 1 voz       SAPI (Microsoft David / Zira) por línea → WAV
 2 montaje   une las líneas con 0,4 s de pausa y anota dónde empieza cada una
 3 asr       faster-whisper small con tiempos por palabra (intérprete de pp05, solo lectura)
 4 alinear   cruza palabras del ASR con el guion: los subtítulos usan el texto correcto con los tiempos del ASR y se cuentan las diferencias
 5 render    video completo (−16 LUFS), shorts EN y ES (−14 LUFS), en dos pasadas de loudnorm
 6 medir     LUFS, duración, resolución y peso de cada archivo con ffmpeg/ffprobe

Uso: python scripts/muestra.py   (necesita ffmpeg, PowerShell y ../pp05-doblaje-en-es/.venv con faster-whisper)"""
from __future__ import annotations

import difflib
import json
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
M = ROOT / "muestra"
TMP = M / "tmp"
DEST = ROOT / "web" / "muestras"
PY_ASR = ROOT.parent / "pp05-doblaje-en-es" / ".venv" / "Scripts" / "python.exe"
PAUSA = 0.4
ACENTO_ASS = "&H4FC8FF&"   # #FFC84F en BGR
BLANCO = "&HFFFFFF&"


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"{cmd[:3]}… falló:\n{r.stderr[-2000:]}")
    return r


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def t_ass(s: float) -> str:
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def t_vtt(s: float) -> str:
    return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:06.3f}"


def wav_dur(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


# ---------- 1-2 · voz y montaje ----------
def voz_y_montaje(g: dict) -> list[dict]:
    lista = [{"texto": l["en"], "voz": g["voces"][l["q"]], "salida": str(TMP / f"linea{i:02d}.wav")} for i, l in enumerate(g["lineas"])]
    (TMP / "lista.json").write_text(json.dumps(lista, ensure_ascii=False), encoding="utf-8")
    sh(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "scripts" / "voz_sapi.ps1"), "-Lista", str(TMP / "lista.json")])
    lineas, t, frames, params = [], 0.0, [], None
    for i, l in enumerate(g["lineas"]):
        with wave.open(lista[i]["salida"]) as w:
            params = w.getparams()
            datos = w.readframes(w.getnframes())
            d = w.getnframes() / w.getframerate()
        lineas.append({**l, "i": i, "a": round(t, 3), "b": round(t + d, 3)})
        frames.append(datos + b"\x00\x00" * int(PAUSA * params.framerate))
        t += d + PAUSA
    with wave.open(str(TMP / "episodio.wav"), "wb") as w:
        w.setparams(params)
        w.writeframes(b"".join(frames))
    return lineas


# ---------- 4 · alineación guion ↔ ASR ----------
def alinear(lineas: list[dict], asr: list[dict]) -> tuple[list[dict], int]:
    """Palabras del guion con tiempos del ASR. Las que el ASR no reconoció igual toman tiempos interpolados dentro de su línea."""
    guion = [{"w": w, "linea": l["i"]} for l in lineas for w in l["en"].split()]
    sm = difflib.SequenceMatcher(a=[norm(x["w"]) for x in guion], b=[norm(x["w"]) for x in asr], autojunk=False)
    distintas = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                guion[i1 + k]["a"], guion[i1 + k]["b"] = asr[j1 + k]["a"], asr[j1 + k]["b"]
        else:
            distintas += max(i2 - i1, j2 - j1)
            if tag == "replace" and (i2 - i1) == (j2 - j1):
                for k in range(i2 - i1):
                    guion[i1 + k]["a"], guion[i1 + k]["b"] = asr[j1 + k]["a"], asr[j1 + k]["b"]
    # interpolar huecos dentro de cada línea y recortar a sus límites
    for l in lineas:
        ws = [w for w in guion if w["linea"] == l["i"]]
        k = 0
        while k < len(ws):
            if "a" in ws[k]:
                k += 1
                continue
            fin = k
            while fin < len(ws) and "a" not in ws[fin]:
                fin += 1
            prev = ws[k - 1]["b"] if k else l["a"]
            nxt = ws[fin]["a"] if fin < len(ws) else l["b"]
            paso = max(0.05, (nxt - prev) / (fin - k))
            for j in range(k, fin):
                ws[j]["a"], ws[j]["b"] = prev + paso * (j - k), prev + paso * (j - k + 1)
            k = fin
        for w in ws:
            w["a"] = max(l["a"], min(w["a"], l["b"]))
            w["b"] = max(w["a"] + 0.05, min(w["b"], l["b"] + 0.3))
    return guion, distintas


def trozos(palabras: list[dict], n: int) -> list[list[dict]]:
    """Agrupa en trozos de hasta n palabras sin cruzar líneas ni puntos finales."""
    out, cur = [], []
    for w in palabras:
        if cur and (len(cur) >= n or w["linea"] != cur[-1]["linea"]):
            out.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w["w"]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def trozos_es(linea: dict, n: int = 6) -> list[tuple[float, float, str]]:
    """Subtítulos en español de una línea: trozos de hasta n palabras, tiempo repartido por caracteres dentro de la línea."""
    ws = linea["es"].split()
    grupos, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= n or re.search(r"[.?!,]$", w) and len(cur) >= 3:
            grupos.append(" ".join(cur))
            cur = []
    if cur:
        grupos.append(" ".join(cur))
    total = sum(len(x) for x in grupos)
    t, out = linea["a"], []
    for x in grupos:
        d = (linea["b"] - linea["a"]) * len(x) / total
        out.append((t, t + d, x))
        t += d
    return out


# ---------- 5 · render ----------
CADENA = "highpass=f=80,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=6dB,alimiter=limit=0.7:level=false"


def loudnorm(src: Path, dst: Path, objetivo: float, a: float | None = None, b: float | None = None):
    """Cadena de voz (paso alto, compresor, limitador) y loudnorm en dos pasadas medidas sobre la señal ya procesada."""
    corte = ["-ss", f"{a:.3f}", "-to", f"{b:.3f}"] if a is not None else []
    pre = TMP / (dst.stem + "-pre.wav")
    sh(["ffmpeg", "-y", "-v", "error", *corte, "-i", str(src), "-af", CADENA + ",aresample=48000", "-ac", "1", str(TMP / "c.wav")])
    # ganancia gruesa hasta el objetivo y limitador a −2 dBFS: la voz sintética tiene picos altos y sin esto loudnorm lineal no llega
    i0 = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(TMP / "c.wav"), "-af", "ebur128", "-f", "null", "-"]).stderr)[-1])
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(TMP / "c.wav"), "-af", f"volume={objetivo - i0:.2f}dB,alimiter=limit=0.79:attack=3:release=50:level=false", str(pre)])
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af", f"loudnorm=I={objetivo}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    f = (f"loudnorm=I={objetivo}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
         f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", f, "-ac", "1", str(dst)])


def ass_cabecera(w: int, h: int, estilos: list[str]) -> str:
    return ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            % (w, h) + "\n".join(estilos) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")


def ev(a, b, estilo, texto, capa=0):
    return f"Dialogue: {capa},{t_ass(a)},{t_ass(b)},{estilo},,0,0,0,,{texto}\n"


def render(fondo_wav: Path, ass: Path, out: Path, w: int, h: int, onda: tuple[int, int, int, int], crf: int):
    ox, oy, ow, oh = onda
    filtro = (f"[1:a]showwaves=s={ow}x{oh}:mode=cline:colors=0xFFC84F:rate=30:scale=lin:n=40[o];"
              f"[0:v][o]overlay={ox}:{oy}:shortest=1,subtitles={ass.name}:fontsdir=../fuentes[v]")
    sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x0F1E2E:s={w}x{h}:r=30", "-i", fondo_wav.name, "-filter_complex", filtro,
        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-shortest", str(out)], cwd=TMP)


def vtt(cues: list[tuple[float, float, str]]) -> str:
    return "WEBVTT\n\n" + "\n".join(f"{i}\n{t_vtt(a)} --> {t_vtt(b)}\n{x}\n" for i, (a, b, x) in enumerate(cues, 1))


def completo(g, lineas, palabras, dur):
    est = ["Style: Cap,Gabarito,42,&HFFFFFF&,&HFFFFFF&,&H2E1E0F&,&H802E1E0F&,0,0,0,0,100,100,0,0,1,3,0,2,80,80,70,1",
           "Style: Tit,Gabarito,30,&HC7D17F&,&HFFFFFF&,&H2E1E0F&,&H00000000&,0,0,0,0,100,100,1,0,1,0,0,7,80,80,60,1",
           "Style: Epi,Gabarito,46,&HFFFFFF&,&HFFFFFF&,&H2E1E0F&,&H00000000&,1,0,0,0,100,100,0,0,1,0,0,7,80,80,104,1",
           "Style: Q,Gabarito,34,&H4FC8FF&,&HFFFFFF&,&H2E1E0F&,&H00000000&,1,0,0,0,100,100,0,0,1,0,0,9,80,80,60,1"]
    s = ass_cabecera(1280, 720, est)
    s += ev(0, dur, "Tit", g["podcast"].upper()) + ev(0, dur, "Epi", g["episodio"].split(" · ")[1])
    for l in lineas:
        s += ev(l["a"], l["b"] + PAUSA, "Q", l["q"] + " (demo)")
    cues = []
    for tr in trozos(palabras, 7):
        a, b = tr[0]["a"], tr[-1]["b"]
        cues.append((a, b, " ".join(x["w"] for x in tr)))
    for i, (a, b, x) in enumerate(cues):
        fin = min(cues[i + 1][0], b + 0.6) if i + 1 < len(cues) else b + 0.6
        s += ev(a, fin, "Cap", x)
    (TMP / "completo.ass").write_text(s, encoding="utf-8")
    loudnorm(TMP / "episodio.wav", TMP / "completo.wav", -16)
    render(TMP / "completo.wav", TMP / "completo.ass", DEST / "episodio-completo.mp4", 1280, 720, (80, 250, 1120, 260), 32)
    (DEST / "episodio-completo.vtt").write_text(vtt(cues), encoding="utf-8")
    sh(["ffmpeg", "-y", "-v", "error", "-ss", "20", "-i", str(DEST / "episodio-completo.mp4"), "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "5", str(DEST / "episodio-completo.jpg")])
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(TMP / "episodio.wav"), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", str(DEST / "episodio-original.mp3")])
    (DEST / "transcripcion.txt").write_text(f"{g['podcast']} · {g['episodio']}\n{g['licencia']}\n\n"
                                            + "\n".join(f"[{t_vtt(l['a'])[3:8]}] {l['q']} (demo): {l['en']}" for l in lineas) + "\n", encoding="utf-8")


def short(g, sh_, lineas, palabras, lang):
    ls = [lineas[i] for i in sh_["lineas"]]
    a0, b0 = max(0, ls[0]["a"] - 0.25), ls[-1]["b"] + 0.5
    dur = b0 - a0
    est = ["Style: Cap,Gabarito,88,&HFFFFFF&,&HFFFFFF&,&H2E1E0F&,&H00000000&,1,0,0,0,100,100,0,0,1,6,0,5,70,70,0,1",
           "Style: Hook,Gabarito,74,&H2E1E0F&,&HFFFFFF&,&H4FC8FF&,&H4FC8FF&,1,0,0,0,100,100,0,0,3,22,0,8,90,90,230,1",
           "Style: Pod,Gabarito,40,&HC7D17F&,&HFFFFFF&,&H2E1E0F&,&H00000000&,0,0,0,0,100,100,1,0,1,0,0,8,90,90,120,1",
           "Style: Q,Gabarito,52,&H4FC8FF&,&HFFFFFF&,&H2E1E0F&,&H00000000&,1,0,0,0,100,100,0,0,1,0,0,2,90,90,330,1",
           "Style: Nota,Gabarito,34,&HC7D17F&,&HFFFFFF&,&H2E1E0F&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,2,90,90,120,1"]
    s = ass_cabecera(1080, 1920, est)
    s += ev(0, dur, "Pod", g["podcast"].upper()) + ev(0, dur, "Hook", sh_["titulo"][lang])
    nota = "Synthetic demo audio · fictional people" if lang == "en" else "Audio sintético de demostración · personas ficticias"
    s += ev(0, dur, "Nota", nota)
    for l in ls:
        s += ev(l["a"] - a0, l["b"] - a0 + PAUSA, "Q", l["q"] + " (demo)")
    cues = []
    if lang == "en":
        ws = [w for w in palabras if w["linea"] in sh_["lineas"]]
        grupos = trozos(ws, 3)
        for gi, tr in enumerate(grupos):
            sig = grupos[gi + 1][0]["a"] if gi + 1 < len(grupos) else 1e9
            for k, w in enumerate(tr):
                fin = tr[k + 1]["a"] if k + 1 < len(tr) else min(w["b"] + 0.15, sig)
                txt = " ".join((f"{{\\c{ACENTO_ASS}}}{x['w']}{{\\c{BLANCO}}}" if j == k else x["w"]) for j, x in enumerate(tr))
                s += ev(w["a"] - a0, fin - a0, "Cap", txt)
            cues.append((tr[0]["a"] - a0, min(tr[-1]["b"] + 0.15, sig) - a0," ".join(x["w"] for x in tr)))
    else:
        for l in ls:
            for a, b, x in trozos_es(l):
                s += ev(a - a0, b - a0, "Cap", x)
                cues.append((a - a0, b - a0, x))
    base = f"{sh_['id']}-{lang}"
    (TMP / f"{base}.ass").write_text(s, encoding="utf-8")
    if not (TMP / f"{sh_['id']}.wav").exists():
        loudnorm(TMP / "episodio.wav", TMP / f"{sh_['id']}.wav", -14, a0, b0)
    render(TMP / f"{sh_['id']}.wav", TMP / f"{base}.ass", DEST / f"{base}.mp4", 1080, 1920, (60, 1230, 960, 300), 32)
    (DEST / f"{base}.vtt").write_text(vtt(cues), encoding="utf-8")
    sh(["ffmpeg", "-y", "-v", "error", "-ss", "2.5", "-i", str(DEST / f"{base}.mp4"), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "5", str(DEST / f"{base}.jpg")])
    return {"inicio": round(a0, 2), "fin": round(b0, 2)}


# ---------- 6 · medir ----------
def medir(p: Path) -> dict:
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128", "-f", "null", "-"]).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", str(p)]).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    return {"archivo": p.name, "lufs": lufs, "duracion": round(float(j["format"]["duration"]), 2), "ancho": v.get("width"), "alto": v.get("height"), "kb": round(p.stat().st_size / 1024)}


def main():
    g = json.loads((M / "guion.json").read_text(encoding="utf-8"))
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)
    DEST.mkdir(parents=True, exist_ok=True)
    tiempos = {}
    t = time.perf_counter()
    lineas = voz_y_montaje(g)
    tiempos["voz_y_montaje"] = round(time.perf_counter() - t, 1)
    t = time.perf_counter()
    sh([str(PY_ASR), "-I", str(ROOT / "scripts" / "asr_palabras.py"), str(TMP / "episodio.wav"), str(TMP / "asr.json")])
    asr = json.loads((TMP / "asr.json").read_text(encoding="utf-8"))
    tiempos["asr"] = round(time.perf_counter() - t, 1)
    t = time.perf_counter()
    palabras, distintas = alinear(lineas, asr["palabras"])
    tiempos["alinear"] = round(time.perf_counter() - t, 2)
    dur = wav_dur(TMP / "episodio.wav")
    t = time.perf_counter()
    completo(g, lineas, palabras, dur)
    tiempos["render_completo"] = round(time.perf_counter() - t, 1)
    t = time.perf_counter()
    cortes = {}
    for s_ in g["shorts"]:
        for lang in ("en", "es"):
            cortes[s_["id"]] = short(g, s_, lineas, palabras, lang)
    tiempos["render_shorts"] = round(time.perf_counter() - t, 1)
    # envolvente real del episodio (para la cabecera): RMS en 240 ventanas
    with wave.open(str(TMP / "episodio.wav")) as w:
        import array
        x = array.array("h", w.readframes(w.getnframes()))
    n = 240
    paso = len(x) // n
    env = [round((sum(v * v for v in x[i * paso:(i + 1) * paso:20]) / max(1, len(range(0, paso, 20)))) ** 0.5 / 32768, 4) for i in range(n)]
    medidas = [medir(DEST / f) for f in ["episodio-completo.mp4"] + [f"{s_['id']}-{l}.mp4" for s_ in g["shorts"] for l in ("en", "es")]]
    indice = {"podcast": g["podcast"], "episodio": g["episodio"], "licencia": g["licencia"], "duracion_episodio": round(dur, 2),
              "lineas": [{k: l[k] for k in ("i", "q", "a", "b")} for l in lineas],
              "shorts": [{"id": s_["id"], "titulo": s_["titulo"], "lineas": s_["lineas"], **cortes[s_["id"]]} for s_ in g["shorts"]],
              "asr": {"modelo": asr["modelo"], "palabras_guion": len(palabras), "palabras_asr": len(asr["palabras"]), "palabras_distintas": distintas,
                      "precision_aprox": round(1 - distintas / len(palabras), 3)},
              "tiempos_s": tiempos, "envolvente": env, "medidas": medidas}
    (DEST / "indice.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in indice.items() if k not in ("envolvente", "lineas")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
