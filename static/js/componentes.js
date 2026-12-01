// Piezas reutilizables de las páginas.
import { icono, esc, fmt } from "./ui.js";

export function cabecera({ kicker, titulo, texto, paso, total }) {
  const pasos = total ? `<div class="pasos" aria-label="Paso ${paso} de ${total}">${Array.from({ length: total }, (_, i) => `<span class="${i < paso ? "on" : ""}"></span>`).join("")}</div>` : "";
  return `<header class="cabecera revelar">
    <div><span class="kicker">${esc(kicker)}</span><h1>${titulo}</h1>${texto ? `<p>${texto}</p>` : ""}</div>${pasos}
  </header>`;
}

export function seccion(titulo, texto = "", extra = "") {
  return `<div class="seccion-titulo revelar"><div><h2>${titulo}</h2>${texto ? `<p>${texto}</p>` : ""}</div>${extra}</div>`;
}

export function kpi({ k, ic, etiqueta, valor, dec = 0, unidad = "", nota = "", fuente = "", clase = "c-3", prefijo = "" }) {
  return `<article class="card kpi revelar ${clase}">
    <div class="kpi-etiqueta"><span class="kpi-icono">${icono(ic)}</span>${esc(etiqueta)}</div>
    <div class="kpi-valor"><span class="num" data-k="${k || etiqueta}" data-contar="${valor}" data-dec="${dec}" data-prefijo="${esc(prefijo)}">${prefijo}0</span>${unidad ? `<small>${esc(unidad)}</small>` : ""}</div>
    <div class="kpi-nota">${nota}${fuente ? `${nota ? " · " : ""}<a href="${esc(fuente)}" target="_blank" rel="noopener">fuente</a>` : ""}</div>
    <span class="linea-progreso" aria-hidden="true"></span>
  </article>`;
}

export function respuesta(html, kicker = "Tu respuesta", clase = "c-12") {
  return `<div class="respuesta revelar ${clase}"><span class="kicker">${esc(kicker)}</span><p>${html}</p></div>`;
}

export function plegable(titulo, contenido) {
  return `<details class="plegable revelar"><summary><span>${esc(titulo)}</span>${icono("mas")}</summary><div class="plegable-cuerpo">${contenido}</div></details>`;
}

export function fuente(texto, url) {
  return `<p class="fuente-link">Fuente: <a href="${esc(url)}" target="_blank" rel="noopener">${esc(texto)}</a></p>`;
}

export function pasoCard({ n, ic, titulo, texto, href, cta }) {
  return `<a class="card interactiva paso-card revelar" href="${href}">
    <span class="paso-num" aria-hidden="true">0${n}</span>
    <span class="paso-icono">${icono(ic)}</span>
    <h3>${esc(titulo)}</h3><p>${esc(texto)}</p>
    <span class="enlace-flecha">${esc(cta)} ${icono("flecha", 'class="flecha"')}</span>
  </a>`;
}

export function ticker(items) {
  const uno = items.map((e) => `<span class="ticker-item"><span class="fecha-pill ${e.urgente ? "urgente" : ""}">${esc(e.fecha)}</span><b>${esc(e.titulo)}</b>${e.lugar ? `<span>${esc(e.lugar)}</span>` : ""}</span>`).join("");
  return `<div class="ticker revelar" aria-label="Últimos cortes"><div class="ticker-pista">${uno}${uno}</div></div>`;
}

export function vacio({ ic, titulo, texto, href, cta }) {
  return `<div class="card vacio c-12"><span class="paso-icono">${icono(ic)}</span><h3>${esc(titulo)}</h3><p style="margin:10px auto 22px;max-width:460px">${esc(texto)}</p>
    ${href ? `<a class="btn primario" href="${href}">${esc(cta)} ${icono("flecha", 'class="flecha"')}</a>` : ""}</div>`;
}

export function esqueleto(n = 4) {
  return `<div class="grid">${Array.from({ length: n }, () => '<div class="esqueleto c-3"></div>').join("")}<div class="esqueleto c-8" style="min-height:320px"></div><div class="esqueleto c-4" style="min-height:320px"></div></div>`;
}

// Trazo de ola periódica: su mitad es un número entero de periodos para que el bucle no salte.
function ola(x0, periodos, periodo, amp, dy = 0, fondo = 260) {
  const medio = periodo / 2;
  let d = `M${x0},${dy} Q${x0 + medio / 2},${dy - amp} ${x0 + medio},${dy}`;
  for (let i = 2; i <= periodos * 2; i++) d += ` T${x0 + i * medio},${dy}`;
  return `${d} L${x0 + periodos * periodo},${fondo} L${x0},${fondo}Z`;
}

// ---------------- Ilustraciones del héroe ----------------
/** Batería con líquido animado. pct 0-100. */
export function ilustracionBateria(pct, leyenda = "batería al final del corte") {
  const y0 = 303, alto = 196;
  return `<svg class="principal" viewBox="0 0 400 400" aria-hidden="true">
    <defs>
      <radialGradient id="hb-brillo"><stop offset="0" style="stop-color:var(--ac);stop-opacity:.45"/><stop offset="1" style="stop-color:var(--ac);stop-opacity:0"/></radialGradient>
      <linearGradient id="hb-liq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--ac)"/><stop offset="1" style="stop-color:var(--ac-2)"/></linearGradient>
      <clipPath id="hb-clip"><rect x="142" y="107" width="116" height="196" rx="20"/></clipPath>
    </defs>
    <circle cx="200" cy="205" r="170" fill="url(#hb-brillo)" style="animation:respirar 6s ease-in-out infinite;transform-origin:200px 205px"/>
    <circle class="gira" cx="200" cy="205" r="182" fill="none" style="stroke:var(--linea-2)" stroke-width="1.5" stroke-dasharray="3 9"/>
    <circle class="gira inversa" cx="200" cy="205" r="150" fill="none" style="stroke:var(--ac)" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="40 18 4 18"/>
    <g class="gira" style="animation-duration:14s"><circle cx="200" cy="23" r="6" style="fill:var(--ac)"/><circle cx="200" cy="23" r="12" style="fill:var(--ac)" opacity=".2"/></g>
    <g class="gira inversa" style="animation-duration:22s"><circle cx="350" cy="205" r="4" style="fill:var(--ac-2)"/></g>
    <rect x="175" y="78" width="50" height="22" rx="7" style="fill:var(--sup-3);stroke:var(--linea-2)" stroke-width="2"/>
    <rect x="130" y="95" width="140" height="220" rx="30" style="fill:var(--sup-solida);stroke:var(--linea-2)" stroke-width="2.5"/>
    <g clip-path="url(#hb-clip)">
      <rect x="142" y="107" width="116" height="196" style="fill:var(--sup-2)"/>
      <g class="nivel" data-nivel="${y0 - (alto * pct) / 100}" style="transform:translateY(${y0}px)">
        <path class="ola" style="fill:url(#hb-liq);transform-box:fill-box" d="${ola(26, 4, 116, 12, 0, 230)}"/>
        <path class="ola lenta" style="fill:var(--ac);transform-box:fill-box" opacity=".5" d="${ola(26, 4, 116, 8, 4, 230)}"/>
      </g>
    </g>
    <path class="pulso-rayo" d="M212 140 172 212h30l-10 52 44-76h-32z" style="fill:var(--tinta)" opacity=".92"/>
    <text x="200" y="352" text-anchor="middle" style="font:800 30px var(--f-titulo);fill:var(--tinta)"><tspan data-contar="${pct}" data-sufijo="%">0%</tspan></text>
    <text x="200" y="375" text-anchor="middle" style="font:600 13px var(--f-texto);fill:var(--tinta-3)">${esc(leyenda)}</text>
    <g class="chispa"><path d="M88 120l4 10 10 4-10 4-4 10-4-10-10-4 10-4z" style="fill:var(--ac)"/></g>
    <g class="chispa" style="animation-delay:-1s"><path d="M318 290l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" style="fill:var(--ac-2)"/></g>
  </svg>`;
}

/** Tanque de agua con olas y gotas. pct 0-100. */
export function ilustracionTanque(pct, litros, leyenda) {
  const y0 = 330, alto = 210;
  return `<svg class="principal" viewBox="0 0 400 400" aria-hidden="true">
    <defs>
      <radialGradient id="ht-brillo"><stop offset="0" style="stop-color:var(--ac);stop-opacity:.4"/><stop offset="1" style="stop-color:var(--ac);stop-opacity:0"/></radialGradient>
      <linearGradient id="ht-liq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--ac)"/><stop offset="1" style="stop-color:var(--ac-2)"/></linearGradient>
      <clipPath id="ht-clip"><path d="M112 120 Q112 108 124 108 H276 Q288 108 288 120 V318 Q288 340 266 340 H134 Q112 340 112 318Z"/></clipPath>
    </defs>
    <circle cx="200" cy="215" r="175" fill="url(#ht-brillo)" style="animation:respirar 7s ease-in-out infinite;transform-origin:200px 215px"/>
    <circle class="gira" cx="200" cy="215" r="184" fill="none" style="stroke:var(--linea-2)" stroke-width="1.5" stroke-dasharray="3 9"/>
    <path d="M200 30 V62 Q200 72 210 72 H246" fill="none" style="stroke:var(--tinta-3)" stroke-width="9" stroke-linecap="round"/>
    <rect x="186" y="18" width="28" height="16" rx="5" style="fill:var(--sup-3)"/>
    <g style="transform:translate(246px,74px)"><path class="gota-cae" d="M0 0c0 0-7 8-7 13a7 7 0 0 0 14 0C7 8 0 0 0 0z" style="fill:var(--ac)"/></g>
    <g style="transform:translate(246px,74px)"><path class="gota-cae" style="animation-delay:-1.3s;fill:var(--ac)" d="M0 0c0 0-5 6-5 10a5 5 0 0 0 10 0C5 6 0 0 0 0z"/></g>
    <path d="M112 120 Q112 108 124 108 H276 Q288 108 288 120 V318 Q288 340 266 340 H134 Q112 340 112 318Z" style="fill:var(--sup-solida);stroke:var(--linea-2)" stroke-width="2.5"/>
    <g clip-path="url(#ht-clip)">
      <rect x="112" y="108" width="176" height="232" style="fill:var(--sup-2)"/>
      <g class="nivel" data-nivel="${y0 - (alto * pct) / 100}" style="transform:translateY(${y0}px)">
        <path class="ola" style="fill:url(#ht-liq);transform-box:fill-box" d="${ola(0, 8, 88, 11, 0, 260)}"/>
        <path class="ola lenta" style="fill:var(--ac);transform-box:fill-box" opacity=".45" d="${ola(0, 8, 88, 8, 5, 260)}"/>
      </g>
      <circle class="burbuja" cx="160" cy="300" r="4" style="fill:none;stroke:#fff;stroke-opacity:.5;animation:gota-cae 3s linear infinite reverse"/>
      <circle class="burbuja" cx="236" cy="320" r="3" style="fill:none;stroke:#fff;stroke-opacity:.5;animation:gota-cae 3.6s -1s linear infinite reverse"/>
    </g>
    ${[0.25, 0.5, 0.75].map((f) => `<line x1="276" x2="288" y1="${y0 - alto * f}" y2="${y0 - alto * f}" style="stroke:var(--tinta-3)" stroke-width="2"/>`).join("")}
    <text x="200" y="374" text-anchor="middle" style="font:800 30px var(--f-titulo);fill:var(--tinta)"><tspan data-contar="${litros}" data-sufijo=" L">0 L</tspan></text>
    <text x="200" y="394" text-anchor="middle" style="font:600 13px var(--f-texto);fill:var(--tinta-3)">${esc(leyenda)}</text>
  </svg>`;
}

export function animarNiveles(raiz) {
  setTimeout(() => raiz.querySelectorAll(".nivel[data-nivel]").forEach((g) => { g.style.transform = `translateY(${g.dataset.nivel}px)`; }), 250);
}

/** Batería vertical pequeña para resultados. */
export function bateriaVertical(pct) {
  const p = Math.max(0, Math.min(100, pct)), y = 30 + 180 * (1 - p / 100);
  return `<svg class="bateria-viz" viewBox="0 0 140 230" aria-hidden="true">
    <defs><clipPath id="bv-clip"><rect x="22" y="30" width="96" height="180" rx="16"/></clipPath>
      <linearGradient id="bv-liq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--ac)"/><stop offset="1" style="stop-color:var(--ac-2)"/></linearGradient></defs>
    <rect x="50" y="4" width="40" height="16" rx="5" style="fill:var(--sup-3)"/>
    <rect x="12" y="18" width="116" height="204" rx="24" style="fill:var(--sup-solida);stroke:var(--linea-2)" stroke-width="2.5"/>
    <g clip-path="url(#bv-clip)"><rect x="22" y="30" width="96" height="180" style="fill:var(--sup-2)"/>
      <g class="nivel" data-nivel="${y}" style="transform:translateY(212px)"><path class="ola" style="fill:url(#bv-liq);transform-box:fill-box" d="${ola(0, 6, 48, 7, 0, 200)}"/></g></g>
  </svg>`;
}

export function tanqueVertical(pct) {
  const p = Math.max(0, Math.min(100, pct)), y = 40 + 200 * (1 - p / 100);
  return `<svg class="tanque-viz" viewBox="0 0 240 270" aria-hidden="true">
    <defs><clipPath id="tv-clip"><path d="M24 48 Q24 36 36 36 H184 Q196 36 196 48 V226 Q196 246 176 246 H44 Q24 246 24 226Z"/></clipPath>
      <linearGradient id="tv-liq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--ac)"/><stop offset="1" style="stop-color:var(--ac-2)"/></linearGradient></defs>
    <path d="M24 48 Q24 36 36 36 H184 Q196 36 196 48 V226 Q196 246 176 246 H44 Q24 246 24 226Z" style="fill:var(--sup-solida);stroke:var(--linea-2)" stroke-width="2.5"/>
    <g clip-path="url(#tv-clip)"><rect x="24" y="36" width="172" height="210" style="fill:var(--sup-2)"/>
      <g class="nivel" data-nivel="${y}" style="transform:translateY(246px)">
        <path class="ola" style="fill:url(#tv-liq);transform-box:fill-box" d="${ola(0, 6, 80, 9, 0, 240)}"/>
        <path class="ola lenta" style="fill:var(--ac);transform-box:fill-box" opacity=".45" d="${ola(0, 6, 80, 6, 4, 240)}"/>
      </g></g>
    ${[0.25, 0.5, 0.75, 1].map((f) => `<line x1="184" x2="196" y1="${40 + 200 * (1 - f)}" y2="${40 + 200 * (1 - f)}" style="stroke:var(--tinta-3)" stroke-width="2"/><text x="204" y="${44 + 200 * (1 - f)}" style="font:600 10px var(--f-texto);fill:var(--tinta-3)">${f * 100}%</text>`).join("")}
  </svg>`;
}

export function bidon() {
  return `<svg viewBox="0 0 24 30" aria-hidden="true"><rect x="8" y="1" width="8" height="4" rx="1.5" fill="currentColor" opacity=".6"/><path d="M5 7h14a2 2 0 0 1 2 2v17a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V9a2 2 0 0 1 2-2z" fill="currentColor" opacity=".2" stroke="currentColor" stroke-width="1.5"/><path d="M3.8 16h16.4v10a2.5 2.5 0 0 1-2.5 2.5H6.3A2.5 2.5 0 0 1 3.8 26z" fill="currentColor" opacity=".85"/></svg>`;
}

export const pct = (v) => `${fmt(v, 0)} %`;
