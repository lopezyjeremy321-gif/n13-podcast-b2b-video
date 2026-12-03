"""Genera site/: /podcast-to-video/ (EN, también en /) y /es/podcast-a-video/ (ES, también en /es/). Retainer mensual para
podcasts B2B de tecnología, finanzas, legal y salud: video completo + shorts en inglés y su versión en español, con entrega
nocturna. Cabecera con la envolvente REAL del episodio de muestra y los dos momentos que se convirtieron en shorts.
Uso: python scripts/muestra.py && python scripts/build_site.py"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from podcast.paquete import ES_EXTRA, EXTRA_LARGO, HORA_ENTREGA, MIN_INCLUIDOS, NICHOS, PLANES, SHORT_EXTRA, TOPE  # noqa: E402

SITE = ROOT / "site"
URL = "https://n13-podcast-b2b-video.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/n13-podcast-b2b-video"
P01 = "https://p01-clips-verticales-demo.vercel.app"
MAIL = "jeremy@jeiperdservices.com"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
M = ROOT / "web" / "muestras"
IDX = json.loads((M / "indice.json").read_text(encoding="utf-8"))
DOCS = [("FLUJO-OPERATIVO.md", "Night workflow (intake → review → delivery)", "Flujo nocturno (entrada → revisión → entrega)"),
        ("GUIA-ESTILO-CLIENTE.md", "Per-client style guide (template)", "Guía de estilo por cliente (plantilla)"),
        ("CONTRATO.md", "Monthly agreement (EN/ES, draft)", "Contrato mensual (ES/EN, borrador)"),
        ("INFORME-MENSUAL.md", "Monthly metrics report (template)", "Informe mensual de métricas (plantilla)")]


def mmss(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


T = {
    "en": {"path": "/podcast-to-video/", "other": "/es/podcast-a-video/", "ol": "Español",
           "title": "B2B podcast to video and bilingual shorts, delivered overnight · Jeremy López",
           "desc": "Monthly retainer for B2B podcasts in tech, finance, legal and health: full episode video, vertical shorts reviewed by a person, and Spanish versions of the shorts. Upload by midnight Eastern, files ready by 8:00 a.m. Eastern.",
           "skip": "Skip to content", "tag": "N13 · B2B podcasts", "reg": f"Upload by 11:59 p.m. ET → files ready by {HORA_ENTREGA}:00 a.m. ET",
           "h1": "Your B2B podcast becomes a full video and bilingual shorts while you sleep.",
           "hero": "For podcasts in software, finance, legal and health that want to reach Spanish-speaking buyers too. An automated pipeline does the heavy lifting; I review every short myself, throw out the weak ones, and a native Spanish speaker (me) writes the Spanish version. You wake up to files that are ready to post.",
           "cta": "Watch the sample", "cta2": "Ask for a free sample episode",
           "fig_h": "Sample episode, measured", "fig_cap": "Envelope of the {d} demo episode (synthetic voices, fictional people), measured from the audio file. The two highlighted moments became the shorts below. Pipeline time on a shared desktop PC: {t} s for voice, transcript, alignment and 5 renders.",
           "para_h": "Who it is for", "para": [("Yes", "B2B shows in software/SaaS, finance, legal and health in the US, with regular episodes and no shorts (or shorts nobody reviews)."),
                                                 ("Yes", "Teams that want to reach Hispanic buyers, clients or patients without hiring a second editor."),
                                                 ("No", "Entertainment, gaming or general creators; paid-per-view clipping; US$10/hour editing.")],
           "antes_h": "Before and after", "antes": "Before: the raw audio file you upload", "despues": "After: full episode video (16:9, captions, −16 LUFS)",
           "shorts_h": "Shorts, in English and Spanish", "shorts_p": "Each short is 1080×1920 with word-by-word captions in English, and a Spanish version with Spanish subtitles reviewed by a native speaker. Choose a short and a language.",
           "trans": "Transcript (TXT)", "dl": "Files of this short", "f": {"mp4": "Video (MP4, 1080×1920)", "vtt": "Captions (WebVTT)", "jpg": "Cover (JPG)"},
           "noche_h": "The night shift", "noche": [("Before 11:59 p.m. ET", "You drop the episode in your shared folder. An automatic notice opens the job."),
                                                    ("Overnight", "Pipeline: transcript with word timings, moment candidates, captions, licensed B-roll with credits, loudness."),
                                                    ("Human review", "I watch every candidate short and discard the weak ones. Captions are checked against your glossary and banned topics."),
                                                    (f"By {HORA_ENTREGA}:00 a.m. ET", "Full video, shorts, Spanish versions, titles and covers land in your delivery folder."),
                                                    ("Your approval", "You approve or ask for changes; included revision rounds per plan.")],
           "noche_nota": "Committed window, not a promise of the impossible: episodes uploaded Friday or Saturday are delivered Monday 8:00 a.m. If I miss the window, that episode is credited 10% on the next invoice.",
           "planes_h": "Plans (monthly)", "col": ["Plan", "Episodes", "Shorts (EN)", "Spanish versions", "Revision rounds", "Price"],
           "extras": f"Extras: short in English US${SHORT_EXTRA} · Spanish version US${ES_EXTRA} · episode longer than {MIN_INCLUIDOS} min (up to 90) US${EXTRA_LARGO}. More than 4 episodes or over US${TOPE:,}: custom quote.",
           "calc_h": "Build your package", "calc_p": "Your numbers, the plan that fits and when the files land. Nothing is sent until you press the button (it opens an email).",
           "l_nicho": "Your podcast's industry", "nichos": {"tecnologia": "Software / SaaS / tech", "finanzas": "Finance / fintech", "legal": "Legal", "salud": "Health / healthtech", "otro": "Other"},
           "l_ep": "Episodes per month", "l_sh": "Shorts per episode", "l_min": "Average episode length (minutes)", "l_es": "Spanish version of every short",
           "l_fecha": "Upload date (Eastern)", "l_hora": "Upload time (Eastern)", "r_plan": "Plan", "r_precio": "Monthly price", "r_entrega": "Delivery",
           "btn": "Email me this package", "res_h": "Result",
           "textos": {"mes": "/month", "medida": "custom", "medida_precio": "Custom quote", "fuera": "Outside my niche",
                      "fuera_det": "I only take B2B podcasts in tech, finance, legal and health, so I can know the vocabulary.",
                      "detalle": "{s} shorts in English · {es} in Spanish · {r} revision round(s) per episode",
                      "entrega": "Ready by {et} ET on {f} ({rd} in Santo Domingo)", "margen": "Production window: {h} h {m} min", "asunto": "B2B podcast package"},
           "calidad_h": "Quality you can check", "calidad": [
               "Captions use your words: in the sample, the speech-to-text got {d} of {n} words wrong; the captions show the script text with the machine's timing.",
               "Loudness measured on every file: full video {l1} LUFS, shorts {l2} LUFS (targets −16 and −14).",
               "Automatic clip tools leave a lot of waste (a market estimate puts it near 40% of automatic clips thrown away). Every short I deliver was watched by a person first.",
               "Spanish versions written and reviewed by a native Spanish speaker, using your glossary (product names and regulated terms stay as you want them).",
               "B-roll only with a license that allows it, with credits in the delivery notes. Your episodes are never used to train models."],
           "prueba_h": "Technical proof", "prueba": "P01: one 56-minute public-domain NASA video → 10 vertical clips 1080×1920 with word-by-word captions, licensed B-roll and loudness −14 ±0.5 LUFS in 10 of 10. Same engine, with its limits written down.",
           "prueba_a": "See the P01 case study", "docs_h": "Documents", "muestra_h": "Free sample",
           "muestra": "Send one recent episode. I return the full video and 2 shorts (English + Spanish) within 2 business days, no payment and no commitment.",
           "foot": "Jeremy López · Jeiperd Solutions · Santo Domingo, Dominican Republic (UTC−4)",
           "credito": "Sample: “Close the Books (demo)”, script and synthetic audio by Jeremy López, CC BY 4.0; fictional people; voices: Microsoft David and Zira (Windows). Prices are proposals."},
    "es": {"path": "/es/podcast-a-video/", "other": "/podcast-to-video/", "ol": "English",
           "title": "Podcast B2B a video y shorts bilingües con entrega nocturna · Jeremy López",
           "desc": "Retainer mensual para podcasts B2B de tecnología, finanzas, legal y salud: video del episodio completo, shorts verticales revisados por una persona y versión en español de los shorts. Suba el episodio antes de medianoche (hora del Este) y a las 8:00 a. m. está listo.",
           "skip": "Saltar al contenido", "tag": "N13 · Podcasts B2B", "reg": f"Suba antes de las 11:59 p. m. ET → listo a las {HORA_ENTREGA}:00 a. m. ET",
           "h1": "Su podcast B2B se convierte en video completo y shorts bilingües mientras usted duerme.",
           "hero": "Para podcasts de software, finanzas, legal y salud que también quieren llegar al público hispano. Un pipeline automático hace el trabajo pesado; yo reviso cada short, descarto los flojos y, como hispanohablante nativo, escribo la versión en español. Usted amanece con archivos listos para publicar.",
           "cta": "Vea la muestra", "cta2": "Pida un episodio de muestra gratis",
           "fig_h": "Episodio de muestra, medido", "fig_cap": "Envolvente del episodio de demostración de {d} (voces sintéticas, personas ficticias), medida sobre el archivo de audio. Los dos momentos resaltados son los shorts de abajo. Tiempo del pipeline en una PC de escritorio compartida: {t} s para voz, transcripción, alineación y 5 renders.",
           "para_h": "Para quién es", "para": [("Sí", "Programas B2B de software/SaaS, finanzas, legal y salud en EE. UU., con episodios regulares y sin shorts (o con shorts que nadie revisa)."),
                                               ("Sí", "Equipos que quieren llegar a compradores, clientes o pacientes hispanos sin contratar un segundo editor."),
                                               ("No", "Entretenimiento, videojuegos o creadores generales; clipping pagado por vistas; edición a US$10 la hora.")],
           "antes_h": "Antes y después", "antes": "Antes: el audio tal como usted lo sube", "despues": "Después: video del episodio completo (16:9, subtítulos, −16 LUFS)",
           "shorts_h": "Shorts, en inglés y en español", "shorts_p": "Cada short es 1080×1920 con subtítulos palabra a palabra en inglés, y una versión en español con subtítulos revisados por un nativo. Elija short e idioma.",
           "trans": "Transcripción (TXT)", "dl": "Archivos de este short", "f": {"mp4": "Video (MP4, 1080×1920)", "vtt": "Subtítulos (WebVTT)", "jpg": "Portada (JPG)"},
           "noche_h": "El turno de noche", "noche": [("Antes de las 11:59 p. m. ET", "Usted deja el episodio en su carpeta compartida. Un aviso automático abre el trabajo."),
                                                       ("De madrugada", "Pipeline: transcripción con tiempos por palabra, candidatos de momentos, subtítulos, B-roll con licencia y créditos, volumen."),
                                                       ("Revisión humana", "Veo cada short candidato y descarto los flojos. Los subtítulos se comprueban con su glosario y sus temas prohibidos."),
                                                       (f"A las {HORA_ENTREGA}:00 a. m. ET", "Video completo, shorts, versiones en español, títulos y portadas en su carpeta de entrega."),
                                                       ("Su aprobación", "Aprueba o pide cambios; rondas de revisión incluidas según el plan.")],
           "noche_nota": "Plazo comprometido, no una promesa imposible: lo que llega viernes o sábado se entrega el lunes a las 8:00 a. m. Si no cumplo el plazo, ese episodio lleva un 10 % de crédito en la siguiente factura.",
           "planes_h": "Planes (mensuales)", "col": ["Plan", "Episodios", "Shorts (EN)", "Versiones en español", "Rondas de revisión", "Precio"],
           "extras": f"Extras: short en inglés US${SHORT_EXTRA} · versión en español US${ES_EXTRA} · episodio de más de {MIN_INCLUIDOS} min (hasta 90) US${EXTRA_LARGO}. Más de 4 episodios o más de US${TOPE:,}".replace(",", ".") + ": cotización a medida.",
           "calc_h": "Arme su paquete", "calc_p": "Sus números, el plan que le corresponde y cuándo llegan los archivos. No se envía nada hasta que pulse el botón (abre un correo).",
           "l_nicho": "Sector de su podcast", "nichos": {"tecnologia": "Software / SaaS / tecnología", "finanzas": "Finanzas / fintech", "legal": "Legal", "salud": "Salud / healthtech", "otro": "Otro"},
           "l_ep": "Episodios al mes", "l_sh": "Shorts por episodio", "l_min": "Duración media del episodio (minutos)", "l_es": "Versión en español de todos los shorts",
           "l_fecha": "Fecha de subida (hora del Este)", "l_hora": "Hora de subida (hora del Este)", "r_plan": "Plan", "r_precio": "Precio mensual", "r_entrega": "Entrega",
           "btn": "Envíeme este paquete por correo", "res_h": "Resultado",
           "textos": {"mes": "/mes", "medida": "a medida", "medida_precio": "Cotización a medida", "fuera": "Fuera de mi nicho",
                      "fuera_det": "Solo acepto podcasts B2B de tecnología, finanzas, legal y salud, para dominar el vocabulario.",
                      "detalle": "{s} shorts en inglés · {es} en español · {r} ronda(s) de revisión por episodio",
                      "entrega": "Listo a las {et} ET del {f} ({rd} en Santo Domingo)", "margen": "Ventana de producción: {h} h {m} min", "asunto": "Paquete de podcast B2B"},
           "calidad_h": "Calidad que se puede comprobar", "calidad": [
               "Los subtítulos usan sus palabras: en la muestra, la transcripción automática falló {d} de {n} palabras; los subtítulos muestran el texto del guion con los tiempos de la máquina.",
               "Volumen medido en cada archivo: video completo {l1} LUFS, shorts {l2} LUFS (objetivos −16 y −14).",
               "Las herramientas automáticas de clips dejan mucho desperdicio (una estimación de mercado habla de cerca del 40 % de clips automáticos descartados). Cada short que entrego lo vio antes una persona.",
               "Versiones en español escritas y revisadas por un hispanohablante nativo, con su glosario (nombres de producto y términos regulados como usted los quiere).",
               "B-roll solo con licencia que lo permita y con créditos en las notas de entrega. Sus episodios nunca se usan para entrenar modelos."],
           "prueba_h": "Prueba técnica", "prueba": "P01: un video de NASA de dominio público de 56 minutos → 10 clips verticales 1080×1920 con subtítulos palabra a palabra, B-roll con licencia y volumen −14 ±0,5 LUFS en 10 de 10. El mismo motor, con sus límites por escrito.",
           "prueba_a": "Vea el caso P01", "docs_h": "Documentos", "muestra_h": "Muestra gratis",
           "muestra": "Envíe un episodio reciente. Le devuelvo el video completo y 2 shorts (inglés + español) en 2 días hábiles, sin pago y sin compromiso.",
           "foot": "Jeremy López · Jeiperd Solutions · Santo Domingo, República Dominicana (UTC−4)",
           "credito": "Muestra: «Close the Books (demo)», guion y audio sintético de Jeremy López, CC BY 4.0; personas ficticias; voces: Microsoft David y Zira (Windows). Los precios son propuestas."},
}


def cabecera_svg(t) -> str:
    """Envolvente real (240 ventanas RMS) con los dos tramos de los shorts resaltados. Solo atributos SVG (la CSP prohíbe estilos en línea)."""
    env, dur = IDX["envolvente"], IDX["duracion_episodio"]
    W, H, n = 1000, 120, len(IDX["envolvente"])
    top = max(env) or 1
    paso = W / n
    tramos = [(s["inicio"], s["fin"], s["id"]) for s in IDX["shorts"]]
    barras = []
    for i, v in enumerate(env):
        t0 = (i + 0.5) * dur / n
        cls = "on" if any(a <= t0 <= b for a, b, _ in tramos) else "off"
        h = max(2, v / top * (H - 10))
        barras.append(f'<rect class="{cls}" x="{i * paso:.1f}" y="{(H - h) / 2:.1f}" width="{paso * 0.62:.2f}" height="{h:.1f}" rx="1"/>')
    marcas = "".join(f'<text class="eje" x="{a / dur * W:.0f}" y="{H + 20}">{"Short 1" if sid == "short1" else "Short 2"} · {mmss(a)}–{mmss(b)}</text>' for a, b, sid in tramos)
    fin = f'<text class="eje fin" x="{W}" y="{H + 20}">{mmss(dur)}</text><text class="eje" x="0" y="{H + 20}">0:00</text>'
    return (f'<svg class="onda" viewBox="0 0 1000 {H + 28}" role="img" aria-labelledby="onda-t"><title id="onda-t">{E(t["fig_h"])}</title>'
            f'{"".join(barras)}{fin}{marcas}</svg>')


def head(lang, t):
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t["title"])}</title><meta name="description" content="{E(t["desc"])}"><link rel="canonical" href="{URL}{t["path"]}">
<link rel="alternate" hreflang="en" href="{URL}/podcast-to-video/"><link rel="alternate" hreflang="es" href="{URL}/es/podcast-a-video/"><meta property="og:title" content="{E(t["title"])}"><meta property="og:description" content="{E(t["desc"])}">
<meta property="og:image" content="{URL}/og.png"><meta name="theme-color" content="#0f1e2e"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/Gabarito-700.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/site.css">"""


def page(lang: str) -> str:
    t, es = T[lang], lang == "es"
    med = {m["archivo"]: m for m in IDX["medidas"]}
    tiempo = round(sum(IDX["tiempos_s"].values()))
    num = (lambda x: f"{x:.1f}".replace(".", ",").replace("-", "−")) if es else (lambda x: f"{x:.1f}".replace("-", "−"))
    lufs_sh = sorted({med[f"short{i}-{l}.mp4"]["lufs"] for i in (1, 2) for l in ("en", "es")})
    l2 = num(lufs_sh[0]) if len(lufs_sh) == 1 else f"{num(lufs_sh[0])} {'a' if es else 'to'} {num(lufs_sh[-1])}"
    calidad = [x.format(d=IDX["asr"]["palabras_distintas"], n=IDX["asr"]["palabras_guion"], l1=num(med["episodio-completo.mp4"]["lufs"]), l2=l2) for x in t["calidad"]]
    para = "".join(f'<li class="{"si" if k in ("Yes", "Sí") else "no"}"><strong>{E(k)}.</strong> {E(v)}</li>' for k, v in t["para"])
    noche = "".join(f'<li><span class="hora">{E(a)}</span><p>{E(b)}</p></li>' for a, b in t["noche"])
    fmt = (lambda x: f"US${x:,}".replace(",", ".")) if es else (lambda x: f"US${x:,}")
    filas = "".join(f'<tr><th scope="row">{E(p["nombre"][lang])}</th><td>{p["episodios"]}</td><td>{p["shorts"]}</td><td>{p["shorts_es"]}</td><td>{p["revisiones"]}</td><td class="precio">{fmt(p["precio"])}{t["textos"]["mes"]}</td></tr>' for p in PLANES.values())
    cols = "".join(f'<th scope="col">{E(c)}</th>' for c in t["col"])
    nichos = "".join(f'<option value="{k}">{E(v)}</option>' for k, v in t["nichos"].items())
    datos = {"PLANES": PLANES, "NICHOS": list(NICHOS), "MIN_INCLUIDOS": MIN_INCLUIDOS, "EXTRA_LARGO": EXTRA_LARGO, "SHORT_EXTRA": SHORT_EXTRA, "ES_EXTRA": ES_EXTRA,
             "TOPE": TOPE, "HORA_ENTREGA": HORA_ENTREGA, "textos": t["textos"]}
    shorts = {s["id"]: s for s in IDX["shorts"]}
    opciones = "".join(f'<button type="button" data-clip="{sid}" aria-pressed="{"true" if sid == "short1" else "false"}">Short {sid[-1]} · {E(s["titulo"][lang])}</button>' for sid, s in shorts.items())
    idiomas = "".join(f'<button type="button" data-lang="{l}" aria-pressed="{"true" if l == lang else "false"}">{"English" if l == "en" else "Español"}</button>' for l in ("en", "es"))
    base = f"/muestras/short1-{lang}"
    archivos = "".join(f'<li><a data-ext="{k}" href="{base}.{k}">{E(v)}</a></li>' for k, v in t["f"].items())
    textos_sel = {"en": "English captions" if not es else "Subtítulos en inglés", "es": "Spanish subtitles" if not es else "Subtítulos en español"}
    docs = "".join(f'<li><a href="/docs/{f}">{E(es_n if es else en_n)}</a></li>' for f, en_n, es_n in DOCS)
    cap = t["fig_cap"].format(d=mmss(IDX["duracion_episodio"]), t=tiempo)
    asunto = "Muestra%20gratis%20de%20podcast" if es else "Free%20podcast%20sample"
    sel_et = lambda name, lab, inner: f'<label for="{name}">{E(lab)}</label>{inner}'
    form = f"""<form id="paquete" class="calc" novalidate><div class="campos">
<div class="campo">{sel_et("nicho", t["l_nicho"], f'<select id="nicho" name="nicho" data-etiqueta="{E(t["l_nicho"])}">{nichos}</select>')}</div>
<div class="campo">{sel_et("episodios", t["l_ep"], f'<input id="episodios" name="episodios" type="number" min="1" max="8" value="2" inputmode="numeric" data-etiqueta="{E(t["l_ep"])}">')}</div>
<div class="campo">{sel_et("shorts", t["l_sh"], f'<input id="shorts" name="shorts" type="number" min="2" max="8" value="4" inputmode="numeric" data-etiqueta="{E(t["l_sh"])}">')}</div>
<div class="campo">{sel_et("minutos", t["l_min"], f'<input id="minutos" name="minutos" type="number" min="15" max="90" step="5" value="45" inputmode="numeric" data-etiqueta="{E(t["l_min"])}">')}</div>
<div class="campo check"><input id="es_todos" name="es_todos" type="checkbox" value="si" data-etiqueta="{E(t["l_es"])}"><label for="es_todos">{E(t["l_es"])}</label></div>
<div class="campo">{sel_et("fecha", t["l_fecha"], f'<input id="fecha" name="fecha" type="date" value="2026-12-03" data-etiqueta="{E(t["l_fecha"])}">')}</div>
<div class="campo">{sel_et("hora", t["l_hora"], f'<input id="hora" name="hora" type="time" value="23:10" data-etiqueta="{E(t["l_hora"])}">')}</div>
</div><div class="resultado" aria-live="polite"><h3>{t["res_h"]}</h3><dl><div><dt>{t["r_plan"]}</dt><dd id="p-plan">—</dd></div><div><dt>{t["r_precio"]}</dt><dd id="p-precio" class="grande">—</dd></div></dl>
<p id="p-detalle"></p><p><strong>{t["r_entrega"]}:</strong> <span id="p-entrega"></span><br><span id="p-margen" class="apagado"></span></p>
<button type="submit" class="cta">{t["btn"]}</button></div></form>"""
    return head(lang, t) + f"""</head><body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><div class="bar"><span class="tag">{t["tag"]}</span><a href="{t["other"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="hero"><p class="registro">{E(t["reg"])}</p><h1>{E(t["h1"])}</h1><p>{E(t["hero"])}</p>
<p class="acciones"><a class="cta" href="#muestra">{t["cta"]}</a><a class="cta sec" href="mailto:{MAIL}?subject={asunto}">{t["cta2"]}</a></p>
<figure class="onda-fig"><figcaption class="onda-t">{E(t["fig_h"])} · {E(IDX["podcast"])}</figcaption>{cabecera_svg(t)}<figcaption>{E(cap)}</figcaption></figure></div></header>
<main id="main" class="wrap">
<section aria-labelledby="h-para"><h2 id="h-para">{t["para_h"]}</h2><ul class="para">{para}</ul></section>
<section id="muestra" aria-labelledby="h-antes"><h2 id="h-antes">{t["antes_h"]}</h2>
<div class="antes-despues"><figure class="antes"><figcaption>{E(t["antes"])}</figcaption><audio controls preload="none" src="/muestras/episodio-original.mp3"></audio>
<p><a href="/muestras/transcripcion.txt">{t["trans"]}</a></p></figure>
<figure class="despues"><figcaption>{E(t["despues"])}</figcaption><video controls preload="none" playsinline width="1280" height="720" poster="/muestras/episodio-completo.jpg" src="/muestras/episodio-completo.mp4"><track kind="captions" src="/muestras/episodio-completo.vtt" srclang="en" label="English"></video></figure></div>
<h3 class="sub">{t["shorts_h"]}</h3><p class="lead">{E(t["shorts_p"])}</p>
<div class="reproductor" data-textos="{E(json.dumps(textos_sel, ensure_ascii=False))}"><div class="controles"><div class="sel" role="group" aria-label="Short">{opciones}</div><div class="sel" role="group" aria-label="{"Idioma" if es else "Language"}">{idiomas}</div>
<p id="short-estado" class="sr" aria-live="polite"></p><h4>{t["dl"]}</h4><ul class="archivos">{archivos}</ul></div>
<video id="short" class="vertical" controls preload="metadata" playsinline width="1080" height="1920" poster="{base}.jpg" src="{base}.mp4"><track kind="captions" src="{base}.vtt" srclang="{lang}" label="{textos_sel[lang]}"></video></div></section>
<section aria-labelledby="h-noche"><h2 id="h-noche">{t["noche_h"]}</h2><ol class="noche">{noche}</ol><p class="lead">{E(t["noche_nota"])}</p></section>
<section aria-labelledby="h-planes"><h2 id="h-planes">{t["planes_h"]}</h2><div class="tabla"><table><thead><tr>{cols}</tr></thead><tbody>{filas}</tbody></table></div><p class="apagado">{E(t["extras"])}</p></section>
<section aria-labelledby="h-calc"><h2 id="h-calc">{t["calc_h"]}</h2><p class="lead">{E(t["calc_p"])}</p>{form}
<script type="application/json" id="datos-paquete">{json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")}</script></section>
<section aria-labelledby="h-cal"><h2 id="h-cal">{t["calidad_h"]}</h2><ul class="note">{"".join(f"<li>{E(x)}</li>" for x in calidad)}</ul></section>
<section aria-labelledby="h-prueba"><h2 id="h-prueba">{t["prueba_h"]}</h2><p class="lead">{E(t["prueba"])}</p><p><a href="{P01}">{t["prueba_a"]}</a></p></section>
<section aria-labelledby="h-muestra"><h2 id="h-muestra">{t["muestra_h"]}</h2><p class="lead">{E(t["muestra"])}</p><p class="acciones"><a class="cta" href="mailto:{MAIL}?subject={asunto}">{t["cta2"]}</a> <a href="{CAL}">{"Llamada de 15 min" if es else "15-minute call"}</a></p></section>
<section aria-labelledby="h-docs"><h2 id="h-docs">{t["docs_h"]}</h2><ul>{docs}</ul></section>
</main><footer class="wrap"><p>{t["foot"]} · <a href="{REPO}">GitHub</a></p><p class="credito">{E(t["credito"])}</p></footer>
<script src="/paquete.js"></script><script src="/muestras.js"></script></body></html>"""


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    for d in ("es/podcast-a-video", "podcast-to-video", "docs"):
        (SITE / d).mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    shutil.copytree(M, SITE / "muestras", ignore=shutil.ignore_patterns("indice.json"))
    for f in ("site.css", "paquete.js", "muestras.js", "favicon.svg", "vercel.json"):
        shutil.copy(ROOT / "web" / f, SITE / f)
    for f, *_ in DOCS:
        shutil.copy(ROOT / "negocio" / f, SITE / "docs" / f)
    if (ROOT / "web" / "og.png").exists():
        shutil.copy(ROOT / "web" / "og.png", SITE / "og.png")
    for lang, rutas in (("en", ("", "podcast-to-video")), ("es", ("es", "es/podcast-a-video"))):
        for r in rutas:
            (SITE / r / "index.html").write_text(page(lang), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{URL}{p}</loc></url>" for p in ("/podcast-to-video/", "/es/podcast-a-video/")) + "</urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos")


if __name__ == "__main__":
    main()
    import creem  # enlaces de pago de Creem (negocio/creem-links.json)
    print("enlaces de Creem en", creem.inyectar(ROOT), "páginas")
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
