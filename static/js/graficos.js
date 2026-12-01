// Gráficos SVG hechos a mano: se dibujan al ancho real del contenedor,
// se animan al aparecer y muestran detalles al pasar el cursor.
import { fmt, esc, mostrarTip, ocultarTip, debounce } from "./ui.js";

const montados = new Set();
window.addEventListener("resize", debounce(() => {
  for (const g of [...montados]) {
    if (!document.body.contains(g.el)) { montados.delete(g); continue; }
    g.dibujar(false);
  }
}, 160));

function montar(el, dibujar) {
  el.classList.add("grafico");
  const g = { el, dibujar: (animar = true) => { dibujar(el.clientWidth || 600); if (animar) reanimar(el); } };
  montados.add(g);
  g.dibujar(false);
  return g;
}
export function reanimar(el) {
  if (!el.classList.contains("in")) return;
  el.classList.remove("in"); void el.offsetWidth; el.classList.add("in");
}

function escala(max) {
  if (max <= 0) return { max: 1, pasos: [0, 1] };
  const bruto = max / 4, mag = 10 ** Math.floor(Math.log10(bruto));
  const paso = [1, 2, 5, 10].map((m) => m * mag).find((m) => m >= bruto);
  const tope = Math.ceil(max / paso) * paso;
  const pasos = []; for (let v = 0; v <= tope + 1e-9; v += paso) pasos.push(v);
  return { max: tope, pasos };
}
const barraV = (x, y, w, h, r = 4) => {
  if (h <= 0) return "";
  r = Math.min(r, w / 2, h);
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
};

/** Barras verticales. datos: [{etiqueta, valor, tip?, resaltar?}] */
export function barras(el, datos, o = {}) {
  const { alto = 280, formato = (v) => fmt(v), color = "var(--ac)", etiquetas = "todas", unidad = "" } = o;
  return montar(el, (W) => {
    const m = { t: 26, r: 6, b: 34, l: 40 };
    const iw = W - m.l - m.r, ih = alto - m.t - m.b;
    const e = escala(o.max ?? Math.max(...datos.map((d) => d.valor)));
    const banda = iw / datos.length, ancho = Math.max(4, Math.min(64, banda * 0.62));
    const maxV = Math.max(...datos.map((d) => d.valor));
    const cada = Math.ceil(datos.length / Math.max(1, Math.floor(iw / 64)));
    let s = `<svg viewBox="0 0 ${W} ${alto}" role="img" aria-label="${esc(o.titulo || "Gráfico de barras")}"><g class="rejilla">`;
    for (const v of e.pasos) {
      const y = m.t + ih - (v / e.max) * ih;
      s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}"/><text class="eje" x="${m.l - 8}" y="${y + 4}" text-anchor="end">${formato(v)}</text>`;
    }
    s += "</g>";
    datos.forEach((d, i) => {
      const h = (d.valor / e.max) * ih, x = m.l + i * banda + (banda - ancho) / 2, y = m.t + ih - h;
      const tip = d.tip || `<b>${esc(d.etiqueta)}</b><br>${formato(d.valor)}${unidad ? " " + unidad : ""}`;
      s += `<path class="barra-g v" style="fill:${d.color || color};transition-delay:${(i * 0.04).toFixed(2)}s" d="${barraV(x, y, ancho, h)}" data-tip="${esc(tip)}"/>`;
      const mostrar = etiquetas === "todas" ? datos.length <= 12 : etiquetas === "max" ? d.valor === maxV : false;
      if (mostrar || d.resaltar) s += `<text class="valor" x="${x + ancho / 2}" y="${y - 8}" text-anchor="middle">${formato(d.valor)}</text>`;
      if (i % cada === 0) s += `<text class="eje" x="${x + ancho / 2}" y="${alto - 10}" text-anchor="middle">${esc(d.etiqueta)}</text>`;
    });
    el.innerHTML = s + "</svg>";
  });
}

/** Barras agrupadas con leyenda. series: [{nombre, valores, color}] */
export function agrupadas(el, categorias, series, o = {}) {
  const { alto = 280, formato = (v) => fmt(v) } = o;
  return montar(el, (W) => {
    const m = { t: 22, r: 6, b: 34, l: 34 };
    const iw = W - m.l - m.r, ih = alto - m.t - m.b;
    const e = escala(Math.max(...series.flatMap((s) => s.valores)));
    const banda = iw / categorias.length, grupo = Math.min(banda * 0.74, 64 * series.length);
    const ancho = grupo / series.length - 3;
    let s = `<div class="leyenda">${series.map((x) => `<span><i class="sw" style="background:${x.color}"></i>${esc(x.nombre)}</span>`).join("")}</div>`;
    s += `<svg viewBox="0 0 ${W} ${alto}" role="img" aria-label="${esc(o.titulo || "Barras agrupadas")}"><g class="rejilla">`;
    for (const v of e.pasos) {
      const y = m.t + ih - (v / e.max) * ih;
      s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}"/><text class="eje" x="${m.l - 8}" y="${y + 4}" text-anchor="end">${formato(v)}</text>`;
    }
    s += "</g>";
    categorias.forEach((c, i) => {
      const x0 = m.l + i * banda + (banda - grupo) / 2;
      series.forEach((se, j) => {
        const v = se.valores[i], h = (v / e.max) * ih, x = x0 + j * (ancho + 3), y = m.t + ih - h;
        s += `<path class="barra-g v" style="fill:${se.color};transition-delay:${((i * series.length + j) * 0.05).toFixed(2)}s" d="${barraV(x, y, ancho, h)}" data-tip="<b>${esc(se.nombre)}</b> · ${esc(c)}<br>${formato(v)}"/>`;
        if (v > 0) s += `<text class="valor" x="${x + ancho / 2}" y="${y - 7}" text-anchor="middle">${formato(v)}</text>`;
      });
      s += `<text class="eje" x="${m.l + i * banda + banda / 2}" y="${alto - 10}" text-anchor="middle">${esc(c)}</text>`;
    });
    el.innerHTML = s + "</svg>";
  });
}

/** Barras horizontales en HTML (las etiquetas largas se leen bien). */
export function barrasH(el, datos, o = {}) {
  const { formato = (v) => fmt(v), color = "var(--ac)", max } = o;
  const tope = max ?? Math.max(...datos.map((d) => d.valor), 1);
  el.classList.add("grafico", "hbarras");
  el.innerHTML = datos.map((d, i) => `
    <div class="hfila" data-tip="${esc(d.tip || `<b>${esc(d.etiqueta)}</b><br>${formato(d.valor)}`)}">
      <div class="hcab"><span class="hetq">${d.icono ? `<span class="hico">${d.icono}</span>` : ""}${esc(d.etiqueta)}</span><b class="num">${formato(d.valor)}</b></div>
      <div class="hpista">${d.fondo !== undefined ? `<span class="hfondo" style="width:${(100 * d.fondo / tope).toFixed(2)}%"></span>` : ""}<span class="hrelleno" style="width:${(100 * d.valor / tope).toFixed(2)}%;background:${d.color || color};transition-delay:${(i * 0.06).toFixed(2)}s"></span></div>
    </div>`).join("");
  return el;
}

/** Líneas con área opcional, guía y tooltip. series: [{nombre, valores, color, area}] */
export function lineas(el, x, series, o = {}) {
  const { alto = 290, formato = (v) => fmt(v), formatoX = (v) => v, yMax, yMin = 0, ticksX = 6, unidad = "", leyenda = series.length > 1 } = o;
  return montar(el, (W) => {
    const m = { t: 18, r: 14, b: 34, l: 46 };
    const iw = W - m.l - m.r, ih = alto - m.t - m.b;
    const e = escala(yMax ?? Math.max(...series.flatMap((s) => s.valores)));
    const sx = (i) => m.l + (x.length > 1 ? (i / (x.length - 1)) * iw : iw / 2);
    const sy = (v) => m.t + ih - ((v - yMin) / (e.max - yMin)) * ih;
    let s = leyenda ? `<div class="leyenda">${series.map((z) => `<span><i class="sw" style="background:${z.color}"></i>${esc(z.nombre)}</span>`).join("")}</div>` : "";
    s += `<svg viewBox="0 0 ${W} ${alto}" role="img" aria-label="${esc(o.titulo || "Gráfico de líneas")}">
      <defs>${series.map((z, k) => `<linearGradient id="ga-${k}-${el.id || "g"}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:${z.color};stop-opacity:.32"/><stop offset="1" style="stop-color:${z.color};stop-opacity:0"/></linearGradient>`).join("")}</defs><g class="rejilla">`;
    for (const v of e.pasos) {
      s += `<line x1="${m.l}" x2="${W - m.r}" y1="${sy(v)}" y2="${sy(v)}"/><text class="eje" x="${m.l - 8}" y="${sy(v) + 4}" text-anchor="end">${formato(v)}</text>`;
    }
    s += "</g>";
    const salto = Math.max(1, Math.round((x.length - 1) / ticksX));
    x.forEach((v, i) => { if (i % salto === 0 || i === x.length - 1) s += `<text class="eje" x="${sx(i)}" y="${alto - 10}" text-anchor="middle">${esc(formatoX(v))}</text>`; });
    series.forEach((z, k) => {
      const d = z.valores.map((v, i) => `${i ? "L" : "M"}${sx(i).toFixed(1)},${sy(v).toFixed(1)}`).join("");
      if (z.area) s += `<path class="area" d="${d}L${sx(z.valores.length - 1)},${sy(yMin)}L${sx(0)},${sy(yMin)}Z" fill="url(#ga-${k}-${el.id || "g"})"/>`;
      s += `<path class="trazo dibujar" d="${d}" style="stroke:${z.color}${z.punteada ? ";stroke-dasharray:6 6" : ""}"/>`;
    });
    s += `<line class="guia" x1="0" x2="0" y1="${m.t}" y2="${m.t + ih}"/>`;
    series.forEach((z) => { s += `<circle class="punto-guia" r="5.5" cx="0" cy="0" style="fill:var(--sup-solida);stroke:${z.color};stroke-width:3"/>`; });
    s += `<rect x="${m.l}" y="${m.t}" width="${iw}" height="${ih}" fill="transparent"/></svg>`;
    el.innerHTML = s;
    el.querySelectorAll(".trazo.dibujar").forEach((p) => { if (!p.style.strokeDasharray) p.style.setProperty("--len", p.getTotalLength()); else p.classList.remove("dibujar"); });
    const svg = el.querySelector("svg"), guia = el.querySelector(".guia"), puntos = el.querySelectorAll(".punto-guia");
    svg.onpointermove = (ev) => {
      const r = svg.getBoundingClientRect(), px = ((ev.clientX - r.left) / r.width) * W;
      const i = Math.max(0, Math.min(x.length - 1, Math.round(((px - m.l) / iw) * (x.length - 1))));
      guia.setAttribute("x1", sx(i)); guia.setAttribute("x2", sx(i));
      puntos.forEach((p, k) => { p.setAttribute("cx", sx(i)); p.setAttribute("cy", sy(series[k].valores[i])); });
      mostrarTip(`<b>${esc(formatoX(x[i]))}</b><br>${series.map((z) => `<span style="color:${z.color}">●</span> ${esc(z.nombre)}: <b>${formato(z.valores[i])}${unidad ? " " + unidad : ""}</b>`).join("<br>")}`, ev.clientX, ev.clientY);
    };
    svg.onpointerleave = ocultarTip;
  });
}

/** Mapa de calor semana × día. dias: [{fecha, dow (0=lun), semana, valor, tip}] */
export function calor(el, dias, o = {}) {
  const { color = "var(--ac)", max = Math.max(...dias.map((d) => d.valor)) } = o;
  const semanas = [...new Set(dias.map((d) => d.semana))].sort();
  const nombres = ["L", "M", "M", "J", "V", "S", "D"];
  return montar(el, (W) => {
    const m = { t: 6, l: 24, b: 30 };
    const celda = Math.min(44, (W - m.l) / semanas.length - 4), gap = 4;
    const alto = m.t + 7 * (celda + gap) + m.b;
    let s = `<svg viewBox="0 0 ${W} ${alto}" role="img" aria-label="Calendario de cortes">`;
    nombres.forEach((n, i) => { s += `<text class="eje" x="0" y="${m.t + i * (celda + gap) + celda / 2 + 4}">${n}</text>`; });
    dias.forEach((d) => {
      const c = semanas.indexOf(d.semana), x = m.l + c * (celda + gap), y = m.t + d.dow * (celda + gap);
      const op = (0.14 + 0.86 * (d.valor / max)).toFixed(2);
      s += `<rect class="celda" x="${x}" y="${y}" width="${celda}" height="${celda}" rx="${Math.min(8, celda / 4)}" style="fill:${color};fill-opacity:${op};transition-delay:${(c * 0.05 + d.dow * 0.02).toFixed(2)}s" data-tip="${esc(d.tip)}"/>`;
    });
    semanas.forEach((w, c) => {
      if (c % 2 === 0) {
        const [, mm, dd] = w.split("-").map(Number);
        s += `<text class="eje" x="${m.l + c * (celda + gap) + celda / 2}" y="${alto - 8}" text-anchor="middle">${dd}/${mm}</text>`;
      }
    });
    el.innerHTML = s + "</svg>";
  });
}

/** Anillo de progreso (0–100). */
export function anillo(pct, { grosor = 14, tam = 220, color = "var(--ac)" } = {}) {
  const r = (tam - grosor) / 2, c = 2 * Math.PI * r, p = Math.max(0, Math.min(100, pct));
  return `<svg viewBox="0 0 ${tam} ${tam}" class="anillo"><circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" fill="none" style="stroke:var(--sup-3)" stroke-width="${grosor}"/>
    <circle class="anillo-arco" cx="${tam / 2}" cy="${tam / 2}" r="${r}" fill="none" style="stroke:${color}" stroke-width="${grosor}" stroke-linecap="round"
      stroke-dasharray="${c}" stroke-dashoffset="${c}" data-final="${c * (1 - p / 100)}" transform="rotate(-90 ${tam / 2} ${tam / 2})"/></svg>`;
}
export function animarAnillos(raiz) {
  requestAnimationFrame(() => raiz.querySelectorAll(".anillo-arco").forEach((a) => { a.style.strokeDashoffset = a.dataset.final; }));
}
