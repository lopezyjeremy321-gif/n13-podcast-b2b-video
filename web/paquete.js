// Calculadora de paquete mensual y de entrega nocturna. Misma lógica que podcast/paquete.py (los tests comparan con node).
// No envía nada a ningún servidor: el botón abre un correo con el resumen.
"use strict";
const N13 = {
  cotizar(c, episodios, shortsPorEp, esTodos, minutos, nicho) {
    const e = Math.max(1, Math.min(8, Math.trunc(Number(episodios) || 1)));
    const s = Math.max(2, Math.min(8, Math.trunc(Number(shortsPorEp) || 4)));
    const m = Math.max(15, Math.min(90, Math.trunc(Number(minutos) || 45)));
    if (!c.NICHOS.includes(nicho)) {
      return { plan: null, precio: null, a_medida: false, fuera_de_nicho: true, shorts: 0, shorts_es: 0, revisiones: 0 };
    }
    const plan = e <= 2 ? "dos" : "cuatro";
    const p = c.PLANES[plan];
    if (e > p.episodios) {
      return { plan, precio: null, a_medida: true, fuera_de_nicho: false, shorts: e * s, shorts_es: esTodos ? e * s : Math.min(e * s, p.shorts_es), revisiones: p.revisiones };
    }
    const shorts = e * s;
    const shortsEs = esTodos ? shorts : Math.min(shorts, p.shorts_es);
    const extraShorts = Math.max(0, shorts - p.shorts);
    const extraEs = Math.max(0, shortsEs - p.shorts_es);
    const largo = m > c.MIN_INCLUIDOS ? c.EXTRA_LARGO * e : 0;
    const precio = p.precio + c.SHORT_EXTRA * extraShorts + c.ES_EXTRA * extraEs + largo;
    return { plan, precio, a_medida: precio > c.TOPE, fuera_de_nicho: false, shorts, shorts_es: shortsEs, revisiones: p.revisiones };
  },
  _domingoN(anio, mes, n) {
    const primero = (new Date(Date.UTC(anio, mes - 1, 1)).getUTCDay() + 6) % 7; // lunes=0 … domingo=6
    return 1 + ((6 - primero) % 7) + 7 * (n - 1);
  },
  horarioVeranoEt(anio, mes, dia) {
    const x = Date.UTC(anio, mes - 1, dia);
    return Date.UTC(anio, 2, N13._domingoN(anio, 3, 2)) <= x && x < Date.UTC(anio, 10, N13._domingoN(anio, 11, 1));
  },
  entrega(c, fecha, hora) {
    const [a, me, di] = fecha.split("-").map(Number);
    const [h, mi] = hora.split(":").map(Number);
    const d = new Date(Date.UTC(a, me - 1, di));
    const dow = (d.getUTCDay() + 6) % 7; // lunes=0
    const dias = dow === 4 ? 3 : dow === 5 ? 2 : 1;
    const sig = new Date(d.getTime() + dias * 86400000);
    const y = sig.getUTCFullYear(), mm = sig.getUTCMonth() + 1, dd = sig.getUTCDate();
    const rd = N13.horarioVeranoEt(y, mm, dd) ? 0 : 1;
    const dos = (n) => String(n).padStart(2, "0");
    return { fecha: `${y}-${dos(mm)}-${dos(dd)}`, hora_et: `${dos(c.HORA_ENTREGA)}:00`, hora_rd: `${dos(c.HORA_ENTREGA + rd)}:00`, minutos: dias * 1440 + c.HORA_ENTREGA * 60 - (h * 60 + mi) };
  },
};
if (typeof module !== "undefined") module.exports = N13;

if (typeof document !== "undefined") {
  const f = document.getElementById("paquete");
  if (f) {
    const c = JSON.parse(document.getElementById("datos-paquete").textContent);
    const lang = document.documentElement.lang === "es" ? "es" : "en";
    const T = c.textos;
    const fmt = (x) => "US$" + x.toLocaleString(lang === "es" ? "es-ES" : "en-US", { useGrouping: "always" });
    const fFecha = (iso) => new Date(iso + "T12:00:00Z").toLocaleDateString(lang === "es" ? "es-ES" : "en-US", { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" });
    const $ = (id) => document.getElementById(id);
    const leer = () => {
      const d = new FormData(f);
      return {
        q: N13.cotizar(c, d.get("episodios"), d.get("shorts"), d.get("es_todos") === "si", d.get("minutos"), d.get("nicho")),
        e: d.get("fecha") && d.get("hora") ? N13.entrega(c, d.get("fecha"), d.get("hora")) : null,
      };
    };
    const pintar = () => {
      const { q, e } = leer();
      if (q.fuera_de_nicho) {
        $("p-plan").textContent = T.fuera;
        $("p-precio").textContent = "—";
        $("p-detalle").textContent = T.fuera_det;
      } else {
        $("p-plan").textContent = c.PLANES[q.plan].nombre[lang] + (q.a_medida ? " · " + T.medida : "");
        $("p-precio").textContent = q.precio === null ? T.medida_precio : fmt(q.precio) + T.mes;
        $("p-detalle").textContent = T.detalle.replace("{s}", q.shorts).replace("{es}", q.shorts_es).replace("{r}", q.revisiones);
      }
      if (e) {
        $("p-entrega").textContent = T.entrega.replace("{f}", fFecha(e.fecha)).replace("{et}", e.hora_et).replace("{rd}", e.hora_rd);
        $("p-margen").textContent = T.margen.replace("{h}", Math.floor(e.minutos / 60)).replace("{m}", String(e.minutos % 60).padStart(2, "0"));
      }
    };
    f.addEventListener("input", pintar);
    f.addEventListener("change", pintar);
    pintar();
    f.addEventListener("submit", (ev) => {
      ev.preventDefault();
      pintar();
      const lineas = [...f.querySelectorAll("[data-etiqueta]")].map((el) => `${el.dataset.etiqueta}: ${el.tagName === "SELECT" ? el.selectedOptions[0].textContent : el.type === "checkbox" ? (el.checked ? "✓" : "—") : el.value || "—"}`);
      lineas.push("", `${$("p-plan").textContent} · ${$("p-precio").textContent}`, $("p-detalle").textContent, $("p-entrega").textContent);
      const asunto = encodeURIComponent(T.asunto);
      window.location.href = `mailto:jeremy@jeiperdservices.com?subject=${asunto}&body=${encodeURIComponent(lineas.join("\n"))}`;
    });
  }
}
