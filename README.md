# N13 · Retainer de podcast B2B a video + shorts bilingües con entrega nocturna

Negocio de Jeremy López que evoluciona **P01** (clips verticales con subtítulos palabra a palabra): un retainer mensual **solo para podcasts B2B de tecnología, finanzas, legal y salud** en EE. UU. Cada episodio se convierte en video completo, shorts verticales revisados por una persona y versión en español de los shorts. Sube antes de las 11:59 p. m. ET → listo a las 8:00 a. m. ET.

Página: https://n13-podcast-b2b-video.vercel.app/podcast-to-video/ · Español: https://n13-podcast-b2b-video.vercel.app/es/podcast-a-video/

## Qué hay
- **Cabecera con datos reales**: la envolvente del episodio de muestra (240 ventanas RMS medidas del archivo) con los dos tramos que se convirtieron en shorts.
- **Muestra propia** (`scripts/muestra.py`): episodio sintético «Close the Books (demo)» de 1:59 (guion propio, voces locales de Windows, personas ficticias, CC BY 4.0) → audio original (antes), video completo 1280×720 con subtítulos (después) y 2 shorts 1080×1920 en inglés (subtítulos palabra a palabra) y en español.
- **Calculadora de paquete** (`podcast/paquete.py` = `web/paquete.js`): sector, episodios, shorts, duración y versión ES → plan, precio mensual y la hora de entrega en ET y en Santo Domingo.
- **Kit de negocio** (`negocio/`): flujo nocturno, guía de estilo por cliente, contrato mensual (borrador), informe mensual de métricas, textos para Upwork/Contra/Fiverr, prospección con CAN-SPAM (borradores), CRM, métricas y recomendación sobre Whop.

## Resultados medidos (`verificacion/resultados.json`)
| Comprobación | Resultado |
|---|---|
| Transcripción (faster-whisper small, CPU) frente al guion | 6 de 276 palabras distintas; los subtítulos usan el texto del guion con los tiempos del ASR |
| Volumen | video completo −16,0 LUFS; shorts −14,2 y −14,3 LUFS |
| Formatos | video 1280×720 (118,8 s, 2,9 MB); 4 shorts 1080×1920 (19,8 s y 24,6 s, 0,6–0,7 MB) |
| Tiempo del pipeline en esta PC | 61 s (voz 0,8 · ASR 27,2 · render completo 10,3 · 4 shorts 22,4) |
| Calculadora en el navegador (3 episodios de 75 min, finanzas, ES en todos, subida viernes 18:00) | «Up to 4 episodes · custom», US$1.410, entrega lunes 7 dic 08:00 ET (09:00 RD) = Python |
| Accesibilidad (axe, EN/ES, claro y oscuro) | 0 violaciones |
| Móvil 390 px sin scroll horizontal | sí |
| Pruebas | 13/13 OK (incluye JS = Python con node) |

## Límites honestos
- La muestra es **audio sintético** de dos voces planas en plano fijo (audiograma), no un podcast real con cámara. La prueba con video real de varias personas es P01 (NASA, dominio público) con sus fallos de encuadre documentados.
- Los momentos de los shorts los elegí a mano (es el trabajo de revisión que se vende); el pipeline de muestra no propone candidatos.
- La muestra no incluye B-roll ni doblaje al español: la versión ES son subtítulos en español sobre el audio original.
- Precios y crédito por retraso son **propuestas** (ver `DECISIONES.md`).

## Reproducir
```
python scripts/muestra.py     # necesita ffmpeg, PowerShell y faster-whisper (ver AGENTS.md)
python scripts/build_site.py
python scripts/verify_site.py
python -m unittest discover -s tests -t .
```

Autor: Jeremy López · Jeiperd Solutions · Licencia MIT (código). Muestra: CC BY 4.0.
