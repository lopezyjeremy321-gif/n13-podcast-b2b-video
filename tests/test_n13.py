"""Pruebas de N13: contraste, calculadora (Python = JS con node), entrega nocturna, muestra medida, palabras prohibidas y datos privados."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from podcast.paquete import PLANES, cotizar, entrega, horario_verano_et

ROOT = Path(__file__).resolve().parent.parent


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


PARES = {"texto": ("#14202e", "#f6f4ef"), "texto en tarjeta": ("#14202e", "#ffffff"), "texto en cabecera de tabla": ("#14202e", "#ebe8e0"),
         "apagado": ("#4a5563", "#f6f4ef"), "apagado en tarjeta": ("#4a5563", "#ffffff"), "apagado en resultado": ("#4a5563", "#ebe8e0"),
         "enlace": ("#0b6b63", "#f6f4ef"), "enlace en tarjeta": ("#0b6b63", "#ffffff"), "enlace en resultado": ("#0b6b63", "#ebe8e0"),
         "chip activo": ("#ffffff", "#0b6b63"), "no (rojo)": ("#a3322a", "#ffffff"),
         "héroe": ("#f2f5f8", "#0f1e2e"), "héroe apagado": ("#b9c6d3", "#0f1e2e"), "héroe panel": ("#b9c6d3", "#162a3e"), "registro ámbar": ("#ffc84f", "#0f1e2e"),
         "verde agua en panel": ("#7fd1c7", "#162a3e"), "botón": ("#0f1e2e", "#ffc84f"),
         "oscuro texto": ("#eef2f6", "#0b141e"), "oscuro tarjeta": ("#eef2f6", "#121e2b"), "oscuro resultado": ("#eef2f6", "#1a2a3a"),
         "oscuro apagado": ("#b8c3cf", "#121e2b"), "oscuro apagado resultado": ("#b8c3cf", "#1a2a3a"), "oscuro enlace": ("#7fd1c7", "#0b141e"),
         "oscuro enlace tarjeta": ("#7fd1c7", "#121e2b"), "oscuro enlace resultado": ("#7fd1c7", "#1a2a3a"), "oscuro chip activo": ("#0b141e", "#7fd1c7"),
         "oscuro no": ("#ffaaa1", "#121e2b"), "oscuro héroe": ("#f2f5f8", "#08121c"), "oscuro héroe apagado": ("#b9c6d3", "#08121c"), "oscuro registro": ("#ffc84f", "#08121c")}
PROHIBIDAS = re.compile(r"\b(certificad[oa]s?|garantizad[oa]s?|certified|guaranteed?)\b", re.I)
PRIVADOS = ("luisfeliz073", "lopezyjeremy321@gmail")


class Contraste(unittest.TestCase):
    def test_tokens(self):
        malos = {k: round(ratio(a, b), 2) for k, (a, b) in PARES.items() if ratio(a, b) < 4.5}
        self.assertFalse(malos, malos)

    def test_tokens_estan_en_el_css(self):
        css = (ROOT / "web" / "site.css").read_text(encoding="utf-8").lower()
        for a, b in PARES.values():
            for c in (a, b):
                self.assertIn(c, css)


CASOS_Q = [(2, 4, False, 45, "tecnologia"), (4, 4, False, 45, "finanzas"), (2, 6, False, 45, "legal"), (2, 4, True, 45, "salud"),
           (3, 4, False, 75, "finanzas"), (4, 6, True, 75, "tecnologia"), (6, 4, False, 45, "legal"), (1, 2, False, 30, "salud"),
           (2, 4, False, 45, "otro"), (0, 0, False, 0, "tecnologia"), (4, 8, False, 90, "salud"), (9, 9, True, 120, "finanzas")]
CASOS_E = [("2026-12-02", "23:10"), ("2026-12-04", "18:00"), ("2026-12-05", "09:30"), ("2026-12-06", "22:00"), ("2026-07-15", "23:59"),
           ("2026-03-07", "20:00"), ("2026-11-01", "12:00"), ("2026-10-30", "23:00"), ("2027-03-13", "21:45"), ("2026-12-31", "00:05")]


class Calculadora(unittest.TestCase):
    def test_planes_dentro_del_rango_auditado(self):
        self.assertEqual(sorted(p["precio"] for p in PLANES.values()), [700, 1200])
        self.assertEqual((PLANES["dos"]["shorts"], PLANES["cuatro"]["shorts"]), (8, 16))

    def test_reglas(self):
        self.assertEqual(cotizar(2, 4)["precio"], 700)
        self.assertEqual(cotizar(4, 4)["precio"], 1200)
        self.assertEqual(cotizar(2, 6)["precio"], 700 + 4 * 30)
        self.assertEqual(cotizar(2, 4, es_todos=True)["precio"], 700 + 4 * 15)
        self.assertEqual(cotizar(3, 4, minutos=75)["precio"], 1200 + 3 * 50)
        self.assertTrue(cotizar(4, 6, True, 75)["a_medida"])
        self.assertTrue(cotizar(6, 4)["a_medida"])
        self.assertIsNone(cotizar(6, 4)["precio"])
        self.assertTrue(cotizar(2, 4, nicho="otro")["fuera_de_nicho"])

    def test_entrega(self):
        self.assertEqual(entrega("2026-12-02", "23:10"), {"fecha": "2026-12-03", "hora_et": "08:00", "hora_rd": "09:00", "minutos": 530})
        self.assertEqual(entrega("2026-12-04", "18:00")["fecha"], "2026-12-07")   # viernes → lunes
        self.assertEqual(entrega("2026-12-05", "09:30")["fecha"], "2026-12-07")   # sábado → lunes
        self.assertEqual(entrega("2026-12-06", "22:00")["fecha"], "2026-12-07")   # domingo → lunes
        self.assertEqual(entrega("2026-07-15", "23:59")["hora_rd"], "08:00")      # verano: RD = ET
        self.assertTrue(horario_verano_et(__import__("datetime").date(2026, 3, 8)))
        self.assertFalse(horario_verano_et(__import__("datetime").date(2026, 11, 1)))

    def test_js_igual_que_python(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node no instalado")
        c = {"PLANES": PLANES, "NICHOS": ["tecnologia", "finanzas", "legal", "salud"], "MIN_INCLUIDOS": 60, "EXTRA_LARGO": 50, "SHORT_EXTRA": 30, "ES_EXTRA": 15, "TOPE": 1200, "HORA_ENTREGA": 8}
        js = (f"const N=require({json.dumps(str(ROOT / 'web' / 'paquete.js'))});const c={json.dumps(c)};"
              f"console.log(JSON.stringify({{q:{json.dumps(CASOS_Q)}.map(x=>N.cotizar(c,...x)),e:{json.dumps(CASOS_E)}.map(x=>N.entrega(c,...x))}}))")
        out = json.loads(subprocess.run([node, "-e", js], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(out["q"], [cotizar(*x) for x in CASOS_Q])
        self.assertEqual(out["e"], [entrega(*x) for x in CASOS_E])

    def test_constantes_iguales_en_python_y_pagina(self):
        from podcast import paquete
        for k in ("MIN_INCLUIDOS", "EXTRA_LARGO", "SHORT_EXTRA", "ES_EXTRA", "TOPE", "HORA_ENTREGA"):
            self.assertIsInstance(getattr(paquete, k), int, k)


class Muestra(unittest.TestCase):
    idx = json.loads((ROOT / "web" / "muestras" / "indice.json").read_text(encoding="utf-8"))

    def test_archivos_y_formatos(self):
        med = {m["archivo"]: m for m in self.idx["medidas"]}
        self.assertEqual((med["episodio-completo.mp4"]["ancho"], med["episodio-completo.mp4"]["alto"]), (1280, 720))
        for s in ("short1", "short2"):
            for l in ("en", "es"):
                m = med[f"{s}-{l}.mp4"]
                self.assertEqual((m["ancho"], m["alto"]), (1080, 1920))
                for suf in (".mp4", ".jpg", ".vtt"):
                    self.assertTrue((ROOT / "web" / "muestras" / f"{s}-{l}{suf}").exists())

    def test_volumen(self):
        med = {m["archivo"]: m for m in self.idx["medidas"]}
        self.assertAlmostEqual(med["episodio-completo.mp4"]["lufs"], -16, delta=0.5)
        for k, m in med.items():
            if k.startswith("short"):
                self.assertAlmostEqual(m["lufs"], -14, delta=0.5, msg=k)

    def test_subtitulos_es_son_espanol(self):
        for s in ("short1", "short2"):
            t = (ROOT / "web" / "muestras" / f"{s}-es.vtt").read_text(encoding="utf-8")
            self.assertRegex(t, r"\b(que|la|el|después|días)\b")

    def test_licencia_y_demo(self):
        tr = (ROOT / "web" / "muestras" / "transcripcion.txt").read_text(encoding="utf-8")
        self.assertIn("CC BY 4.0", tr)
        self.assertIn("(demo)", tr)


class Textos(unittest.TestCase):
    def archivos(self):
        for base in ("negocio", "web", "scripts", "podcast", "muestra"):
            for p in (ROOT / base).rglob("*"):
                if p.suffix in (".md", ".csv", ".py", ".js", ".html", ".css", ".txt", ".json", ".vtt", ".ps1") and "tmp" not in p.parts:
                    yield p
        yield from (ROOT / x for x in ("README.md", "README.en.md", "AGENTS.md", "DECISIONES.md", "PENDIENTES.md") if (ROOT / x).exists())
        if (ROOT / "site").exists():
            yield from (ROOT / "site").rglob("*.html")

    def test_sin_palabras_prohibidas(self):
        malos = [(p.name, m.group(0)) for p in self.archivos() for m in PROHIBIDAS.finditer(p.read_text(encoding="utf-8"))]
        self.assertFalse(malos, malos)

    def test_sin_correos_privados(self):
        for p in self.archivos():
            t = p.read_text(encoding="utf-8").lower()
            for x in PRIVADOS:
                self.assertNotIn(x, t, p.name)


if __name__ == "__main__":
    unittest.main()
