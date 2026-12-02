"""Verificación de N13: axe (WCAG 2.2 AA + buenas prácticas) en EN y ES, claro y oscuro; móvil 390 px sin scroll horizontal;
calculadora usada de verdad (comparada con podcast/paquete.py); selector de shorts (short 2 en español carga y cambia pistas y
descargas); antes/después servidos; cabecera con la envolvente real. Puerto 4660. Salida: verificacion/sitio.json y resultados.json"""
import functools
import io
import json
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from podcast.paquete import cotizar, entrega  # noqa: E402

TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
PAGINAS = ("/podcast-to-video/", "/es/podcast-a-video/")
PUERTO = 4660


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        return "text/javascript" if str(path).endswith(".js") else super().guess_type(path)

    def send_head(self):
        rng = self.headers.get("Range")
        path = Path(self.translate_path(self.path))
        if not rng or not path.is_file():
            return super().send_head()
        datos = path.read_bytes()
        a, _, b = rng.replace("bytes=", "").partition("-")
        a, b = int(a or 0), int(b) if b else len(datos) - 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {a}-{b}/{len(datos)}")
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        return io.BytesIO(datos[a:b + 1])


def main():
    s = ThreadingHTTPServer(("127.0.0.1", PUERTO), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PUERTO}"
    idx = json.loads((ROOT / "web" / "muestras" / "indice.json").read_text(encoding="utf-8"))
    out = {"axe": {}}
    axe = Axe()
    shots = ROOT / "docs" / "capturas"
    shots.mkdir(parents=True, exist_ok=True)
    errores = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for scheme in ("light", "dark"):
            ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            for path in PAGINAS:
                pg.goto(base + path)
                v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
                out["axe"][f"{path} {scheme}"] = [{"id": x["id"], "n": len(x["nodes"]), "target": x["nodes"][0]["target"]} for x in v]
            pg.goto(base + PAGINAS[0])
            pg.screenshot(path=str(shots / f"pagina-{'oscuro' if scheme == 'dark' else 'claro'}.png"), full_page=(scheme == "light"))
            if scheme == "light":
                pg.screenshot(path=str(ROOT / "web" / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
            ctx.close()

        ctx = b.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errores.append(str(e)))
        pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
        pg.goto(base + PAGINAS[0])
        cab = pg.evaluate("({on: document.querySelectorAll('.onda rect.on').length, off: document.querySelectorAll('.onda rect.off').length})")
        # Calculadora: 3 episodios de 75 min, finanzas, versión ES de todos, subida viernes 4 dic 18:00 ET
        pg.select_option("#nicho", "finanzas")
        pg.fill("#episodios", "3")
        pg.fill("#minutos", "75")
        pg.check("#es_todos")
        pg.fill("#fecha", "2026-12-04")
        pg.fill("#hora", "18:00")
        pg.dispatch_event("#paquete", "input")
        calc = pg.evaluate("({plan: document.getElementById('p-plan').textContent, precio: document.getElementById('p-precio').textContent, detalle: document.getElementById('p-detalle').textContent, entrega: document.getElementById('p-entrega').textContent, margen: document.getElementById('p-margen').textContent})")
        py_q, py_e = cotizar(3, 4, True, 75, "finanzas"), entrega("2026-12-04", "18:00")
        pg.locator("#paquete").scroll_into_view_if_needed()
        pg.screenshot(path=str(shots / "calculadora.png"))
        pg.select_option("#nicho", "otro")
        fuera = pg.evaluate("document.getElementById('p-plan').textContent")
        # Shorts: short 2 en español
        pg.click('[data-clip="short2"]')
        pg.click('[data-lang="es"]')
        pg.wait_for_function("(() => { const v = document.getElementById('short'); return v.src.endsWith('short2-es.mp4') && v.readyState >= 1; })()", timeout=15000)
        sel = pg.evaluate("""(() => { const v = document.getElementById('short');
            return {src: v.src.split('/').pop(), duracion: Math.round(v.duration * 10) / 10, pistas: [...v.querySelectorAll('track')].map(t => t.getAttribute('src').split('/').pop()),
                    enlaces: [...document.querySelectorAll('[data-ext]')].map(a => a.getAttribute('href').split('/').pop())}; })()""")
        pg.locator(".reproductor").scroll_into_view_if_needed()
        pg.screenshot(path=str(shots / "shorts.png"))
        archivos = {}
        for f in ["/docs/" + x for x in ("FLUJO-OPERATIVO.md", "GUIA-ESTILO-CLIENTE.md", "CONTRATO.md", "INFORME-MENSUAL.md")] + \
                 ["/muestras/" + x for x in ("episodio-original.mp3", "episodio-completo.mp4", "episodio-completo.vtt", "transcripcion.txt")] + ["/muestras/" + x for x in sel["enlaces"]]:
            r = pg.request.get(base + f)
            archivos[f] = r.status == 200 and len(r.body()) > 200
        ctx.close()
        m = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
        pg = m.new_page()
        for path in PAGINAS:
            pg.goto(base + path)
            out[f"movil_sin_scroll_horizontal {path}"] = pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        pg.goto(base + PAGINAS[1])
        pg.screenshot(path=str(shots / "movil-oscuro.png"))
        b.close()
    s.shutdown()
    out.update({"cabecera": cab, "calculadora": calc, "fuera_de_nicho": fuera, "selector": sel, "archivos": archivos, "errores_js": errores})
    out["axe_total"] = sum(sum(x["n"] for x in v) for v in out["axe"].values())
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    pruebas = subprocess.run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"], cwd=ROOT, capture_output=True, text=True)
    n = re.search(r"Ran (\d+) tests", pruebas.stderr)
    corto2 = next(x for x in idx["shorts"] if x["id"] == "short2")
    on_esperadas = sum(1 for i in range(len(idx["envolvente"])) if any(x["inicio"] <= (i + 0.5) * idx["duracion_episodio"] / len(idx["envolvente"]) <= x["fin"] for x in idx["shorts"]))
    res = {"fecha": "2026-12-02", "muestra": {k: idx[k] for k in ("podcast", "episodio", "duracion_episodio", "shorts", "asr", "tiempos_s", "medidas")},
           "cabecera": cab, "calculadora_navegador": calc, "calculadora_python": {"cotizar": py_q, "entrega": py_e}, "selector": sel,
           "axe_violaciones_total": out["axe_total"], "paginas_x_modos": len(out["axe"]), "errores_js": len(errores),
           "movil_sin_scroll_horizontal": all(v for k, v in out.items() if k.startswith("movil_")),
           "pruebas": {"ejecutadas": int(n.group(1)) if n else 0, "ok": pruebas.returncode == 0, "saltadas": pruebas.stderr.count("skipped")}}
    res["criterios"] = {
        "cabecera_con_datos_reales": cab["on"] + cab["off"] == len(idx["envolvente"]) and cab["on"] == on_esperadas,
        "calculadora_igual_que_python": calc["precio"] == f"US${py_q['precio']:,}/month" and "Up to 4 episodes" in calc["plan"] and ("custom" in calc["plan"]) == py_q["a_medida"]
        and f"{py_q['shorts']} shorts in English · {py_q['shorts_es']} in Spanish" in calc["detalle"] and "December 7" in calc["entrega"] and py_e["hora_rd"] in calc["entrega"]
        and calc["margen"] == f"Production window: {py_e['minutos'] // 60} h {py_e['minutos'] % 60:02d} min",
        "fuera_de_nicho_detectado": fuera == "Outside my niche",
        "selector_cambia_short_e_idioma": sel["src"] == "short2-es.mp4" and abs(sel["duracion"] - round(corto2["fin"] - corto2["inicio"], 1)) <= 0.3 and sel["pistas"] == ["short2-es.vtt"],
        "descargas_del_short_elegido": sorted(sel["enlaces"]) == sorted(["short2-es.mp4", "short2-es.vtt", "short2-es.jpg"]),
        "archivos_servidos": all(archivos.values()),
        "volumen_en_objetivo": all(abs(m["lufs"] - (-16 if m["archivo"].startswith("episodio") else -14)) <= 0.5 for m in idx["medidas"]),
        "axe_0": out["axe_total"] == 0, "movil_ok": res["movil_sin_scroll_horizontal"], "sin_errores_js": not errores, "pruebas_ok": res["pruebas"]["ok"],
    }
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res["criterios"], ensure_ascii=False, indent=1))
    print(json.dumps({"calc": calc, "py": py_q, "sel": sel}, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out["axe"].items() if v}, ensure_ascii=False))


if __name__ == "__main__":
    main()
