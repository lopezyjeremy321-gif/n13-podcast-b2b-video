"""Fuente única de N13: planes del retainer, calculadora de paquete mensual y plazo de entrega nocturna.
web/paquete.js repite cotizar() y entrega() línea por línea; tests/test_n13.py compara ambas con node.

Precios [inferencia]: rango de la lista auditada (US$700–1.200/mes, solo B2B de tecnología, finanzas, legal y salud).
El plan de US$2.000 del prompt original queda fuera por la lista auditada. Jeremy debe aprobarlos."""
from __future__ import annotations

from datetime import date, datetime, timedelta

NICHOS = ("tecnologia", "finanzas", "legal", "salud")

PLANES = {
    "dos": {"precio": 700, "episodios": 2, "shorts": 8, "shorts_es": 4, "revisiones": 1,
            "nombre": {"en": "Up to 2 episodes", "es": "Hasta 2 episodios"}},
    "cuatro": {"precio": 1200, "episodios": 4, "shorts": 16, "shorts_es": 8, "revisiones": 2,
               "nombre": {"en": "Up to 4 episodes", "es": "Hasta 4 episodios"}},
}
MIN_INCLUIDOS = 60        # minutos por episodio incluidos
EXTRA_LARGO = 50          # US$ por episodio de más de 60 minutos (hasta 90)
SHORT_EXTRA = 30          # US$ por short adicional en inglés
ES_EXTRA = 15             # US$ por versión en español adicional (subtítulos ES revisados por nativo)
TOPE = 1200               # por encima, cotización a medida
HORA_ENTREGA = 8          # 8:00 a. m. hora del Este


def cotizar(episodios: int = 2, shorts_por_ep: int = 4, es_todos: bool = False, minutos: int = 45, nicho: str = "tecnologia") -> dict:
    """Elige el plan más bajo que cubre los episodios y suma extras. Misma lógica que web/paquete.js."""
    e = max(1, min(8, int(episodios or 1)))
    s = max(2, min(8, int(shorts_por_ep or 4)))
    m = max(15, min(90, int(minutos or 45)))
    if nicho not in NICHOS:
        return {"plan": None, "precio": None, "a_medida": False, "fuera_de_nicho": True, "shorts": 0, "shorts_es": 0, "revisiones": 0}
    plan = "dos" if e <= 2 else "cuatro"
    p = PLANES[plan]
    if e > p["episodios"]:
        return {"plan": plan, "precio": None, "a_medida": True, "fuera_de_nicho": False, "shorts": e * s, "shorts_es": e * s if es_todos else min(e * s, p["shorts_es"]), "revisiones": p["revisiones"]}
    shorts = e * s
    shorts_es = shorts if es_todos else min(shorts, p["shorts_es"])
    extra_shorts = max(0, shorts - p["shorts"])
    extra_es = max(0, shorts_es - p["shorts_es"])
    largo = EXTRA_LARGO * e if m > MIN_INCLUIDOS else 0
    precio = p["precio"] + SHORT_EXTRA * extra_shorts + ES_EXTRA * extra_es + largo
    return {"plan": plan, "precio": precio, "a_medida": precio > TOPE, "fuera_de_nicho": False, "shorts": shorts, "shorts_es": shorts_es, "revisiones": p["revisiones"]}


def _domingo_n(anio: int, mes: int, n: int) -> int:
    """Día del mes del n-ésimo domingo."""
    primero = date(anio, mes, 1).weekday()  # lunes=0 … domingo=6
    return 1 + (6 - primero) % 7 + 7 * (n - 1)


def horario_verano_et(d: date) -> bool:
    """Horario de verano de EE. UU. (Este): del 2.º domingo de marzo al 1.er domingo de noviembre (por fecha, sin hora)."""
    ini = date(d.year, 3, _domingo_n(d.year, 3, 2))
    fin = date(d.year, 11, _domingo_n(d.year, 11, 1))
    return ini <= d < fin


def entrega(fecha: str, hora: str) -> dict:
    """Episodio subido en `fecha` (AAAA-MM-DD) a `hora` (HH:MM), hora del Este. Entrega: 8:00 ET del día siguiente.
    Si llega viernes o sábado, se entrega el lunes a las 8:00 (domingo noche sí cuenta). RD (UTC-4, sin horario de verano)
    va 1 h por delante del Este en invierno e igual en verano. Misma lógica que web/paquete.js."""
    d = datetime.strptime(fecha, "%Y-%m-%d").date()
    h, mi = (int(x) for x in hora.split(":"))
    sig = d + timedelta(days=1)
    if d.weekday() == 4:      # viernes
        sig = d + timedelta(days=3)
    elif d.weekday() == 5:    # sábado
        sig = d + timedelta(days=2)
    minutos = (sig - d).days * 1440 + HORA_ENTREGA * 60 - (h * 60 + mi)
    rd = 0 if horario_verano_et(sig) else 1
    return {"fecha": sig.isoformat(), "hora_et": f"{HORA_ENTREGA:02d}:00", "hora_rd": f"{HORA_ENTREGA + rd:02d}:00", "minutos": minutos}
