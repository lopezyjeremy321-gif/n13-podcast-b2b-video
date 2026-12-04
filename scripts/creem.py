"""Añade la sección «Contratar / Buy» con los enlaces de pago de Creem a las páginas principales de un proyecto.

Lee <proyecto>/negocio/creem-links.json ([{"nombre", "precio", "tipo": "unico"|"mensual", "url"}]) y, en cada
site/**/index.html que tenga la cabecera de la página principal (class="hallmark"), inserta la sección antes de
<section id="contacto"…> o, si no existe, antes de </main>. Es idempotente (no duplica si ya está). Sin estilos ni
scripts en línea (la CSP los prohíbe): usa la clase .cta que ya tiene cada sitio.

Uso: python _creem_inyectar.py <ruta del proyecto>   (cada build_site.py lo llama al final)"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

E = html.escape
TXT = {
    "en": {"h": "Buy", "p": "Secure checkout by Creem (merchant of record: it handles tax and invoices). Items marked “50% deposit” are paid twice: when we start and on delivery. Anything quoted separately is paid with a link sent with your quote.",
           "mes": "/month", "pago": "Pay with Creem"},
    "es": {"h": "Contratar", "p": "Pago seguro con Creem (comercio registrado: se ocupa de impuestos y facturas). Lo marcado «50% deposit» se paga dos veces: al empezar y a la entrega. Lo que va con presupuesto a medida se paga con un enlace que va con su presupuesto.",
           "mes": "/mes", "pago": "Pagar con Creem"},
}


def seccion(lang: str, links: list[dict]) -> str:
    t = TXT[lang]
    fmt = (lambda n: f"{n:,}".replace(",", ".")) if lang == "es" else (lambda n: f"{n:,}")
    items = "".join(f'<li><a class="pago" href="{E(l["url"])}" rel="noopener">{E(l["nombre"])} · US${fmt(l["precio"])}{t["mes"] if l["tipo"] == "mensual" else ""}</a></li>' for l in links)
    return (f'<section id="comprar" aria-labelledby="h-comprar"><h2 id="h-comprar">{t["h"]}</h2><p>{E(t["p"])}</p>'
            f'<ul class="creem-pagos" aria-label="{t["pago"]}">{items}</ul></section>\n')


def inyectar(proyecto: Path) -> int:
    links = json.loads((proyecto / "negocio" / "creem-links.json").read_text(encoding="utf-8"))
    n = 0
    for f in (proyecto / "site").rglob("index.html"):
        h = f.read_text(encoding="utf-8")
        if 'class="hallmark"' not in h or 'id="comprar"' in h:
            continue
        m = re.search(r'<html lang="(\w+)"', h)
        lang = "es" if m and m.group(1).startswith("es") else "en"
        s = seccion(lang, links)
        i = h.find('<section id="contacto"')
        if i == -1:
            i = h.find("</main>")
        if i == -1:
            continue
        f.write_text(h[:i] + s + h[i:], encoding="utf-8")
        n += 1
    return n


if __name__ == "__main__":
    print("páginas con enlaces de Creem:", inyectar(Path(sys.argv[1]).resolve()))
