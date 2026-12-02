# Night workflow / Flujo nocturno (N13)

Times are US Eastern (ET). Santo Domingo (AST, UTC−4) is 1 h ahead of ET in winter and the same in summer.
Las horas son del Este de EE. UU. (ET). Santo Domingo va 1 h por delante en invierno e igual en verano.

| # | When / Cuándo | What happens / Qué pasa | Who / Quién |
|---|---|---|---|
| 1 | Before 11:59 p.m. ET | Client drops the episode (video or audio, plus optional notes) in their shared intake folder `/<client>/entrada/AAAA-MM-DD/`. | Client |
| 2 | On upload | Automatic notice (folder watcher → message to Jeremy) opens a job with the deadline computed by `podcast/paquete.py · entrega()`. | Automatic |
| 3 | Overnight | Pipeline: transcript with word timings → moment candidates (2× the shorts in the plan) → captions with the client glossary → licensed B-roll with credits → loudness (full −16 LUFS, shorts −14 LUFS). | Pipeline (P01 engine) |
| 4 | Overnight | **Human review of every candidate short.** Discard: cut mid-idea, needs context, off-brand, banned topic, weak hook, caption errors. Keep only what is ready to post. | Jeremy |
| 5 | Overnight | Spanish versions: translation written/reviewed by a native speaker with the client glossary; regulated terms (legal, health, finance) kept as the client decides. | Jeremy |
| 6 | By 8:00 a.m. ET | Delivery folder `/<client>/entrega/AAAA-MM-DD/`: full video, shorts EN, shorts ES, `.vtt`/`.srt`, titles and covers, `creditos.txt`, `notas.md` (what was discarded and why). | Jeremy |
| 7 | Same day | Client approves or asks for changes in `notas.md` or by email. Included revision rounds per plan (1 or 2 per episode). | Client |
| 8 | Within 1 business day | Revisions delivered. | Jeremy |

## Reglas
- Lo que llega viernes o sábado se entrega el lunes a las 8:00 a. m. ET (el domingo por la noche sí cuenta como noche de trabajo).
- Si se incumple el plazo: crédito del 10 % de ese episodio en la siguiente factura **[inferencia — Jeremy debe aprobarlo]**.
- Nada se publica en las cuentas del cliente: entregamos archivos; el cliente publica (o da acceso aparte y por escrito).
- El material del cliente no se usa para entrenar modelos y se borra 30 días después de la entrega aprobada.
- Capacidad: máximo 3 episodios por noche entre todos los clientes. Si se llena, el siguiente cliente entra en lista de espera.

## Por qué se descartan shorts (lista para `notas.md`)
1. Empieza o termina a mitad de idea. 2. Necesita contexto del episodio. 3. Gancho débil en los primeros 3 s. 4. Tema prohibido en la guía de estilo. 5. Dato que el cliente debe verificar (cifras, nombres, normas). 6. Audio o encuadre malos.
