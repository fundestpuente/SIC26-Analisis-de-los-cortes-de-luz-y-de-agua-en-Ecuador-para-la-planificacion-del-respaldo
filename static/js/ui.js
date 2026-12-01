// Utilidades compartidas de la interfaz: íconos, formato, API, animaciones.

const P = {
  rayo: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
  gota: '<path d="M12 2.5s-6.5 7.2-6.5 12a6.5 6.5 0 0 0 13 0C18.5 9.7 12 2.5 12 2.5z"/>',
  luna: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
  sol: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  pausa: '<path d="M9 5v14M15 5v14"/>',
  play: '<path d="M7 4.5v15l12-7.5z"/>',
  ayuda: '<circle cx="12" cy="12" r="9.5"/><path d="M9.5 9.2a2.6 2.6 0 0 1 5 .9c0 1.7-2.5 2.3-2.5 3.9"/><path d="M12 17h.01"/>',
  expandir: '<path d="M8 3H3v5M16 3h5v5M8 21H3v-5M16 21h5v-5"/>',
  flecha: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  atras: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
  check: '<path d="M5 12.5 10 17l9-10"/>',
  mas: '<path d="M12 5v14M5 12h14"/>',
  menos: '<path d="M5 12h14"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  casa: '<path d="M3 11 12 3l9 8"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
  bateria: '<rect x="2.5" y="7" width="17" height="10" rx="2.5"/><path d="M22 10.5v3M6 10.5v3M9.5 10.5v3"/>',
  grafico: '<path d="M3 20h18M6 16v-5M11 16V7M16 16v-8M21 16V4"/>',
  reloj: '<circle cx="12" cy="12" r="9.5"/><path d="M12 7v5l3.2 2"/>',
  alerta: '<path d="M10.3 3.8 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.8a2 2 0 0 0-3.4 0z"/><path d="M12 9.5v4M12 17h.01"/>',
  descargar: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
  subir: '<path d="M12 20V9M7 14l5-5 5 5M5 4h14"/>',
  usuarios: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18.5 20a6.5 6.5 0 0 0-3-5.5"/>',
  dinero: '<circle cx="12" cy="12" r="9.5"/><path d="M15 9a3 3 0 0 0-3-1.5c-1.7 0-3 .9-3 2.2 0 3 6 1.5 6 4.6 0 1.3-1.3 2.2-3 2.2A3.2 3.2 0 0 1 9 15M12 6v1.5M12 16.5V18"/>',
  calendario: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  chip: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
  escudo: '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="M9 12l2 2 4-4"/>',
  tanque: '<path d="M5 6c0-1.7 3.1-3 7-3s7 1.3 7 3v12c0 1.7-3.1 3-7 3s-7-1.3-7-3z"/><path d="M5 6c0 1.7 3.1 3 7 3s7-1.3 7-3M5 13c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
  pin: '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
  datos: '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
  codigo: '<path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 4l-4 16"/>',
  web: '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M2.5 9h19M6 6.5h.01M9 6.5h.01"/>',
  gasolina: '<path d="M4 21V5a2 2 0 0 1 2-2h7a2 2 0 0 1 2 2v16M3 21h13M15 9h2.5A1.5 1.5 0 0 1 19 10.5V17a1.5 1.5 0 0 0 3 0V8l-3-3"/><path d="M7 7h5v4H7z"/>',
  archivo: '<path d="M14 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
  basura: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  objetivo: '<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="1.5"/>',
  chispa: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
  externo: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  hoja: '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19c3-4 6-6 10-8"/>',
  ordenar: '<path d="M7 4v16M3 8l4-4 4 4M17 20V4M13 16l4 4 4-4"/>',
  encuesta: '<rect x="4" y="3" width="16" height="18" rx="2.5"/><path d="M8 8h8M8 12h8M8 16h5"/>',
  ruta: '<circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="5" r="2.5"/><path d="M8.5 19H16a3.5 3.5 0 0 0 0-7H8a3.5 3.5 0 0 1 0-7h7.5"/>',
};

export function icono(nombre, extra = "") {
  return `<i data-icono="${nombre}" ${extra}>${svgIcono(nombre)}</i>`;
}
export function svgIcono(nombre) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[nombre] || ""}</svg>`;
}
export function hidratarIconos(raiz = document) {
  raiz.querySelectorAll("i[data-icono]:empty").forEach((i) => { i.innerHTML = svgIcono(i.dataset.icono); });
}

// ---------- Formato ----------
const nf = {};
export function fmt(v, dec = 0) {
  if (v === null || v === undefined || Number.isNaN(v)) return "—";
  nf[dec] ||= new Intl.NumberFormat("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
  return nf[dec].format(v);
}
export const usd = (v, dec = 2) => `USD ${fmt(v, dec)}`;
const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
export function fecha(iso, conAnio = true) {
  const [a, m, d] = iso.split("-").map(Number);
  return `${d} ${MESES[m - 1]}${conAnio ? ` ${a}` : ""}`;
}
export function fechaPartes(iso) {
  const [a, m, d] = iso.split("-").map(Number);
  return { dia: d, mes: MESES[m - 1], anio: a };
}
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// ---------- Estado persistente ----------
const CLAVE = "wattplan";
export const estado = {
  datos: (() => { try { return JSON.parse(localStorage.getItem(CLAVE) || "{}"); } catch { return {}; } })(),
  get(k, def) { return this.datos[k] ?? def; },
  set(k, v) { this.datos[k] = v; try { localStorage.setItem(CLAVE, JSON.stringify(this.datos)); } catch { /* modo privado */ } },
};
export const movimiento = () => document.documentElement.dataset.movimiento !== "no";

// ---------- API (toda la lógica está en Python) ----------
const cache = new Map();
export async function api(ruta, cuerpo, { usarCache = !cuerpo } = {}) {
  const clave = ruta + (cuerpo ? JSON.stringify(cuerpo) : "");
  if (usarCache && cache.has(clave)) return cache.get(clave);
  const opciones = cuerpo instanceof FormData ? { method: "POST", body: cuerpo }
    : cuerpo ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo) } : {};
  const promesa = fetch(ruta, opciones).then(async (r) => {
    const j = await r.json();
    if (!r.ok) throw new Error(j.error || "Error del servidor");
    return j;
  });
  if (usarCache) { cache.set(clave, promesa); promesa.catch(() => cache.delete(clave)); }
  return promesa;
}

export function debounce(fn, ms = 220) {
  let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

// ---------- Animaciones ----------
export function contar(el, hasta, { dec = 0, dur = 1600, prefijo = "", sufijo = "" } = {}) {
  const desde = parseFloat(el.dataset.actual || "0");
  el.dataset.actual = hasta;
  if (!movimiento() || !Number.isFinite(hasta)) { el.textContent = prefijo + fmt(hasta, dec) + sufijo; return; }
  const t0 = performance.now();
  const paso = (t) => {
    const k = Math.min(1, (t - t0) / dur);
    const e = 1 - Math.pow(1 - k, 4);
    el.textContent = prefijo + fmt(desde + (hasta - desde) * e, dec) + sufijo;
    if (k < 1) requestAnimationFrame(paso);
  };
  requestAnimationFrame(paso);
}

let observador;
export function revelar(raiz = document) {
  observador ||= new IntersectionObserver((entradas) => {
    entradas.forEach((e) => {
      if (!e.isIntersecting) return;
      const el = e.target;
      el.classList.add("in");
      el.querySelectorAll("[data-contar]").forEach(arrancarContador);
      if (el.matches("[data-contar]")) arrancarContador(el);
      observador.unobserve(el);
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
  raiz.querySelectorAll(".revelar:not(.in), .grafico:not(.in), .kpi:not(.in)").forEach((el, i) => {
    if (el.classList.contains("revelar") && !el.style.getPropertyValue("--d")) el.style.setProperty("--d", `${Math.min(i % 6, 5) * 0.07}s`);
    observador.observe(el);
  });
}
function arrancarContador(el) {
  if (el.dataset.hecho) return;
  el.dataset.hecho = "1";
  contar(el, parseFloat(el.dataset.contar), { dec: +(el.dataset.dec || 0), prefijo: el.dataset.prefijo || "", sufijo: el.dataset.sufijo || "" });
}

// Luz que sigue al cursor dentro de las tarjetas
document.addEventListener("pointermove", (e) => {
  const card = e.target.closest?.(".card");
  if (!card) return;
  const r = card.getBoundingClientRect();
  card.style.setProperty("--mx", `${e.clientX - r.left}px`);
  card.style.setProperty("--my", `${e.clientY - r.top}px`);
}, { passive: true });

// ---------- Tooltip ----------
const tip = () => document.getElementById("tooltip");
export function mostrarTip(html, x, y) {
  const t = tip(); t.innerHTML = html; t.classList.add("on");
  const w = t.offsetWidth, h = t.offsetHeight;
  t.style.left = `${Math.min(window.innerWidth - w - 12, Math.max(12, x - w / 2))}px`;
  t.style.top = `${y - h - 14 < 8 ? y + 18 : y - h - 14}px`;
}
export function ocultarTip() { tip().classList.remove("on"); }
document.addEventListener("pointerover", (e) => {
  const el = e.target.closest?.("[data-tip]");
  if (!el) return;
  const mover = (ev) => mostrarTip(el.dataset.tip, ev.clientX, ev.clientY);
  mover(e);
  el.addEventListener("pointermove", mover);
  el.addEventListener("pointerleave", () => { ocultarTip(); el.removeEventListener("pointermove", mover); }, { once: true });
});

// ---------- Toast ----------
let tToast;
export function toast(texto, ic = "check") {
  const t = document.getElementById("toast");
  t.innerHTML = `${icono(ic)}<span>${esc(texto)}</span>`;
  t.classList.add("on");
  clearTimeout(tToast); tToast = setTimeout(() => t.classList.remove("on"), 2600);
}

// ---------- Controles ----------
/** Control segmentado con pulgar deslizante. opciones: [{valor, titulo, nota}] */
export function segmentado(opciones, actual, nombre) {
  return `<div class="segmentado" role="group" aria-label="${esc(nombre)}" data-seg="${esc(nombre)}">
    <span class="seg-pulgar" aria-hidden="true"></span>
    ${opciones.map((o) => `<button type="button" data-valor="${esc(o.valor)}" aria-pressed="${String(o.valor) === String(actual)}">${esc(o.titulo)}${o.nota ? `<small>${esc(o.nota)}</small>` : ""}</button>`).join("")}
  </div>`;
}
export function moverPulgares(raiz = document) {
  raiz.querySelectorAll(".segmentado").forEach((s) => {
    const b = s.querySelector('button[aria-pressed="true"]');
    const p = s.querySelector(".seg-pulgar");
    if (!p) return;
    if (!b) { p.style.width = "0"; return; }
    p.style.left = `${b.offsetLeft}px`; p.style.width = `${b.offsetWidth}px`;
  });
}
export function alSegmentar(raiz, nombre, fn) {
  const s = raiz.querySelector(`[data-seg="${nombre}"]`);
  s?.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-valor]");
    if (!b) return;
    s.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    moverPulgares(s.parentElement);
    fn(b.dataset.valor);
  });
}
export function pintarRango(input) {
  const p = ((input.value - input.min) / (input.max - input.min)) * 100;
  input.style.setProperty("--p", `${p}%`);
}
export function prepararRangos(raiz = document) {
  raiz.querySelectorAll('input[type="range"]').forEach((r) => { pintarRango(r); r.addEventListener("input", () => pintarRango(r)); });
}

export async function descargarPdf(ruta, cuerpo, nombre, boton) {
  const original = boton?.innerHTML;
  if (boton) { boton.disabled = true; boton.innerHTML = `${icono("reloj")} Preparando PDF…`; }
  try {
    const r = await fetch(ruta, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo) });
    if (!r.ok) throw new Error("No se pudo generar el PDF");
    const url = URL.createObjectURL(await r.blob());
    const a = Object.assign(document.createElement("a"), { href: url, download: nombre });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    toast("Tu plan en PDF está listo", "descargar");
  } catch (e) { toast(e.message, "alerta"); }
  finally { if (boton) { boton.disabled = false; boton.innerHTML = original; } }
}

export function descargar(nombre, texto, tipo = "text/markdown") {
  const url = URL.createObjectURL(new Blob([texto], { type: `${tipo};charset=utf-8` }));
  const a = Object.assign(document.createElement("a"), { href: url, download: nombre });
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
