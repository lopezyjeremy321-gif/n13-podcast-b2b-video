// Selector de shorts: short × idioma en un solo reproductor vertical, con su pista de subtítulos y sus descargas.
"use strict";
(function () {
  const v = document.getElementById("short");
  if (!v) return;
  const caja = v.closest(".reproductor");
  const textos = JSON.parse(caja.dataset.textos);
  const estado = document.getElementById("short-estado");
  let clip = "short1";
  let lang = (caja.querySelector('[data-lang][aria-pressed="true"]') || {}).dataset?.lang || "en";
  function cargar() {
    const sonando = !v.paused;
    const base = `/muestras/${clip}-${lang}`;
    [...v.querySelectorAll("track")].forEach((x) => x.remove());
    v.src = base + ".mp4";
    v.poster = base + ".jpg";
    const tr = document.createElement("track");
    tr.kind = "captions"; tr.src = base + ".vtt"; tr.srclang = lang; tr.label = textos[lang];
    v.appendChild(tr);
    caja.querySelectorAll("[data-ext]").forEach((a) => { a.href = base + "." + a.dataset.ext; });
    v.addEventListener("loadedmetadata", function una() {
      v.removeEventListener("loadedmetadata", una);
      if (sonando) v.play().catch(() => {});
    });
    v.load();
    estado.textContent = `${caja.querySelector(`[data-clip="${clip}"]`).textContent} · ${textos[lang]}`;
  }
  caja.querySelectorAll("[data-clip]").forEach((b) => b.addEventListener("click", () => {
    clip = b.dataset.clip;
    caja.querySelectorAll("[data-clip]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    cargar();
  }));
  caja.querySelectorAll("[data-lang]").forEach((b) => b.addEventListener("click", () => {
    lang = b.dataset.lang;
    caja.querySelectorAll("[data-lang]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    cargar();
  }));
})();
