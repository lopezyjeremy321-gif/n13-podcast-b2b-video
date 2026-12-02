# DECISIONES · N13

| Fecha | Decisión | Por qué |
|---|---|---|
| 2026-12-02 | **Ajuste de la lista auditada:** solo podcasts B2B de tecnología, finanzas, legal y salud; precio US$700–1.200/mes. Se quita el plan de US$2.000 del prompt. | `LISTA-40-AUDITADA.md` (N13 «AJUSTADO») manda sobre el prompt. La calculadora marca «fuera de mi nicho» cualquier otro sector y «a medida» lo que pase de US$1.200. |
| 2026-12-02 | Planes: Hasta 2 episodios US$700 (8 shorts EN, 4 versiones ES, 1 ronda) y Hasta 4 episodios US$1.200 (16 shorts, 8 ES, 2 rondas). Extras: short EN US$30, versión ES US$15, episodio de 60–90 min US$50. **[inferencia]** | Los dos planes y sus shorts vienen del prompt; las versiones ES incluidas (la mitad), las rondas y los extras son propuesta mía. **Jeremy debe aprobarlo.** |
| 2026-12-02 | La «entrega nocturna» que el prompt promete sin condiciones → «plazo comprometido» con crédito del 10 % del episodio si se incumple; viernes y sábado se entregan el lunes. **[inferencia]** | Las reglas prohíben prometer resultados con esa palabra. Un crédito concreto es más creíble que una promesa. Jeremy debe aprobar el 10 % y el fin de semana. |
| 2026-12-02 | Muestra con **audio sintético propio** (guion mío, voces Microsoft David/Zira locales, personas ficticias, CC BY 4.0) en lugar de una charla de terceros. | La tarea pide material propio, con licencia abierta o sintético. Así no hay dudas de derechos y el tema (cierre contable) es del nicho finanzas. |
| 2026-12-02 | No se ejecutó el motor de `viralclip-pro` ni se tocó P01; la prueba técnica es el caso P01 publicado y un pipeline pequeño propio (ffmpeg + faster-whisper) en este repo. | Instrucción explícita: es trabajo en marcha de Jeremy, solo lectura. El motor usa puertos, GPU y su `.env`. |
| 2026-12-02 | ASR con el intérprete de `pp05-doblaje-en-es/.venv` (faster-whisper 1.2.1, modelo small ya en caché, MIT) sin modificar ese entorno; el audio se decodifica con ffmpeg y se pasa como arreglo porque su PyAV no acepta el argumento que usa `decode_audio`. | Evita descargar otro modelo y crear otro entorno pesado. |
| 2026-12-02 | Subtítulos = texto del guion con los tiempos del ASR (alineación con `difflib`); se publica cuántas palabras difería el ASR (6 de 276). | Es lo que hace la revisión humana en un trabajo real (corregir contra glosario); medirlo es honesto. |
| 2026-12-02 | Cadena de audio: paso alto, compresor, ganancia + limitador a −2 dBFS y loudnorm en dos pasadas. Objetivos −16 LUFS (episodio) y −14 LUFS (shorts). | La voz sintética tiene picos altos: sin limitador, loudnorm lineal se quedaba en −16,6/−17,4 en los shorts. |
| 2026-12-02 | Versión ES de los shorts = subtítulos en español sobre el audio original (no doblaje). | Es lo más barato y fiel para B2B; el doblaje (PP05) queda como extra futuro. |
| 2026-12-02 | Fuentes: Gabarito 500/700, Rethink Sans 400/700, Spline Sans Mono 400 (OFL-1.1, Fontsource 5.3.0 vía jsDelivr; TTF de Gabarito de google/fonts para quemar subtítulos). | Combinación no usada en los otros proyectos. |
| 2026-12-02 | Cita de mercado «~40 % de clips automáticos descartados» presentada como estimación de mercado, sin nombrar al competidor. | Viene del prompt marcada [competidor], sin URL abierta por mí. |
| 2026-12-02 | Pagos del retainer por Creem, no por Whop; Whop no se toca (ver `negocio/WHOP-ALINEACION.md`). | Prohibido modificar Whop sin aprobación; evitar que el cliente B2B vea el precio de US$79. |

## 2026-12-02 · Precios aprobados y Creem

- **Precios aprobados por delegación**: Jeremy delegó la aprobación en el chat el 2026-12-02 («sé tú el juez»). Se aprueban los precios ya publicados; se revisan tras el primer cliente real con horas medidas.
- Productos creados en Creem (merchant of record, tienda Jeiperd, modo live, categoría fiscal «Digital goods or service»). Solo productos de precio fijo; lo que es «desde» o a medida sigue por presupuesto.
- La página muestra una sección «Contratar / Buy» generada por `scripts/creem.py` a partir de `negocio/creem-links.json`.

| Producto | Precio | Enlace de pago |
|---|---|---|
| Podcast to video · up to 2 episodes | US$700/mes | https://www.creem.io/payment/prod_a4uNGKItbHCbc9lwkcjjt |
| Podcast to video · up to 4 episodes | US$1,200/mes | https://www.creem.io/payment/prod_7cqCjUVnUULku4ygZn6xSS |

