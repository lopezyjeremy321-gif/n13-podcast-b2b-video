# AGENTS.md · N13 Podcast B2B a video + shorts bilingües

| Qué | Dónde / comando |
|---|---|
| Guion de la muestra (sintético, CC BY 4.0) | `muestra/guion.json` |
| Muestra: voz SAPI → ASR → alineación → renders → medidas | `python scripts/muestra.py` → `web/muestras/` (+ `indice.json`) |
| ASR | `scripts/asr_palabras.py`, ejecutado con `../pp05-doblaje-en-es/.venv/Scripts/python.exe -I` (solo lectura de ese entorno) |
| Planes, calculadora y plazo de entrega | `podcast/paquete.py` (fuente única) = `web/paquete.js` |
| Página | `python scripts/build_site.py` → `site/` (Vercel `n13-podcast-b2b-video`, Root Directory `site`) |
| Verificación (puerto 4660) | `python scripts/verify_site.py` → `verificacion/resultados.json` |
| Pruebas | `python -m unittest discover -s tests -t .` |
| Python con playwright/axe | `D:\ClaudeBrain\proyectos\n02-accesibilidad-ecommerce\.venv\Scripts\python.exe`, `PLAYWRIGHT_BROWSERS_PATH=D:/ClaudeBrain/cache/ms-playwright` |

## Reglas
- **Prohibido sin aprobación de Jeremy:** enviar mensajes, publicar en plataformas, tocar los productos de Whop, acceder a cuentas de clientes.
- No modificar ni detener `viralclip-pro` ni `P01` (trabajo en marcha de Jeremy): solo se citan como prueba.
- Solo material propio, con licencia abierta o sintético. El material de clientes va en `clientes/` (ignorado por git), no se usa para entrenar modelos y se borra a los 30 días.
- Nichos: solo B2B de tecnología, finanzas, legal y salud (lista auditada).
