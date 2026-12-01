// Sección Luz: inicio, tu hogar, tu plan para el corte y los cortes de 2024.
import { api, icono, fmt, usd, esc, fecha, estado, debounce, revelar, contar, segmentado, alSegmentar, moverPulgares,
  prepararRangos, hidratarIconos, descargarPdf } from "./ui.js";
import * as C from "./componentes.js";
import * as G from "./graficos.js";

const PERFIL_INICIAL = "Familia de 4 personas";

// ------------------------------------------------------------------ estado del hogar
export async function hogarActual() {
  let h = estado.get("hogar");
  if (!h) {
    const cat = await api("/api/luz/catalogo");
    h = cat.perfiles[PERFIL_INICIAL].map((x) => ({ ...x }));
    estado.set("hogar", h);
  }
  return h;
}

// Actualiza resultados sin parpadeo: lo visible aparece de inmediato y las cifras cuentan desde su valor anterior.
function pintarActualizacion(cont, html, primera) {
  const previos = {};
  cont.querySelectorAll("[data-k]").forEach((e) => { previos[e.dataset.k] = e.dataset.actual; });
  cont.innerHTML = html;
  hidratarIconos(cont);
  if (primera) { revelar(cont); return; }
  cont.querySelectorAll(".revelar, .kpi, .grafico").forEach((e) => e.classList.add("in"));
  cont.querySelectorAll("[data-contar]").forEach((e) => {
    e.dataset.hecho = "1";
    if (previos[e.dataset.k] !== undefined) e.dataset.actual = previos[e.dataset.k];
    contar(e, parseFloat(e.dataset.contar), { dec: +(e.dataset.dec || 0), prefijo: e.dataset.prefijo || "", dur: 900 });
  });
}

// ================================================================== INICIO
export async function inicio(v) {
  const cat = await api("/api/luz/catalogo");
  const ejemplo = cat.perfiles[PERFIL_INICIAL];
  const [d, c, ej] = await Promise.all([api("/api/luz/inicio"), api("/api/luz/cortes"), api("/api/luz/plan", { items: ejemplo, horas: 8 }, { usarCache: true })]);
  const finEj = ej.simulacion.puntos.at(-1).bateria_pct;
  const ev = d.eventos.slice().reverse();
  const ultimo = ev[0];
  v.innerHTML = `
  <section class="heroe">
    <div class="revelar">
      <span class="eyebrow"><span class="punto"></span>Sección Luz · Ecuador 2024–2026</span>
      <h1>Que el próximo apagón no te tome <em>a oscuras</em>.</h1>
      <p class="heroe-texto">Calcula cuánta luz gastas, qué respaldo necesitas y qué conectar primero. Con datos oficiales de Ecuador.</p>
      <div class="heroe-cta">
        <a class="btn primario" href="#/luz/hogar">Empezar en 3 pasos ${icono("flecha", 'class="flecha"')}</a>
        <a class="btn fantasma" href="#/luz/cortes">${icono("calendario")} Ver los cortes de 2024</a>
      </div>
      <div class="chips">
        <span class="chip-check">${icono("check")} Gratis</span>
        <span class="chip-check">${icono("check")} 5 minutos</span>
        <span class="chip-check">${icono("check")} Datos con fuente</span>
      </div>
    </div>
    <div class="ilustracion revelar" style="--d:.15s">
      ${C.ilustracionBateria(Math.round(finEj), "le queda a una familia de 4 tras 8 h")}
      <div class="flotante f1"><b class="num">${fmt(ej.energia_wh)} Wh</b>lo esencial de una familia de 4</div>
      <div class="flotante f2"><b class="num">${fmt(ej.bateria_wh)} Wh</b>batería recomendada</div>
    </div>
  </section>

  <div class="bloque">${C.ticker(ev.map((e) => ({ fecha: fecha(e.fecha), titulo: e.titulo, urgente: ["Emergencia", "Alerta", "No programado"].includes(e.tipo) })))}</div>

  <section class="bloque">
    ${C.seccion("Lo que vivió Ecuador")}
    <div class="grid">${d.cifras.map((k, i) => C.kpi({ k: k.clave, ic: ["reloj", "alerta", "dinero", "rayo"][i], etiqueta: k.etiqueta, valor: k.valor, dec: k.decimales, unidad: k.unidad, nota: esc(k.nota), fuente: k.fuente })).join("")}</div>
  </section>

  <section class="bloque">
    <div class="alerta revelar">${icono("alerta")}<div><b>${fecha(ultimo.fecha)} · ${esc(ultimo.titulo)}.</b> ${esc(ultimo.detalle)} <a href="${esc(ultimo.fuente_url)}" target="_blank" rel="noopener">Ver fuente</a></div></div>
  </section>

  <section class="bloque">
    ${C.seccion("Así funciona")}
    <div class="grid">
      <div class="c-4">${C.pasoCard({ n: 1, ic: "casa", titulo: "Tu hogar", texto: "Marca tus aparatos y mira cuánta luz gastas y pagas.", href: "#/luz/hogar", cta: "Registrar mi casa" })}</div>
      <div class="c-4">${C.pasoCard({ n: 2, ic: "bateria", titulo: "Tu plan para el corte", texto: "Elige cuánto dura el corte y qué no puede apagarse.", href: "#/luz/plan", cta: "Armar mi plan" })}</div>
      <div class="c-4">${C.pasoCard({ n: 3, ic: "grafico", titulo: "Aprende de los cortes", texto: "Los 88 días de cortes de 2024 y las alertas de 2026.", href: "#/luz/cortes", cta: "Ver la historia" })}</div>
    </div>
  </section>

  <section class="bloque grid">
    <article class="card c-8 revelar">
      <div class="card-cab"><div><h3 class="card-titulo">Horas sin luz por mes · 2024</h3></div></div>
      <div id="g-meses"></div>
    </article>
    <article class="card c-4 revelar acento">
      <span class="kicker">Validación</span>
      <div class="medidor" style="margin:18px 0 6px">${G.anillo(Math.min(100, (691 / c.resumen.total_h) * 100))}
        <div class="medidor-centro"><div><b class="num" data-contar="${c.resumen.total_h}" data-dec="1">0</b><span>horas reconstruidas</span></div></div></div>
      <p style="color:var(--tinta-2)">Frente a <b style="color:var(--tinta)">691 h</b> reportadas: <b style="color:var(--ac)">${fmt(c.resumen.diferencia_pct, 1)} %</b> de diferencia.</p>
      <a class="enlace-flecha" href="#/luz/cortes">Ver el calendario ${icono("flecha")}</a>
    </article>
  </section>

  <section class="bloque">
    <a class="card interactiva cruce revelar" href="#/agua" data-cambia="agua" style="text-decoration:none">
      <span class="cruce-icono" style="color:var(--agua)">${icono("gota")}</span>
      <div><span class="kicker" style="color:var(--agua)">Sección Agua</span><h3 style="font-size:24px;margin-top:8px">Sin luz no hay bombeo: prepara también tu agua ${icono("flecha")}</h3></div>
    </a>
  </section>`;
  G.barras(v.querySelector("#g-meses"), c.por_mes.map((m) => ({ etiqueta: m.mes_nombre, valor: m.horas, tip: `<b>${m.mes_nombre}</b><br>${fmt(m.horas)} h en ${m.dias} días · máx. ${fmt(m.maximo)} h/día` })), { unidad: "h", alto: 270 });
  C.animarNiveles(v);
  G.animarAnillos(v);
}

// ================================================================== TU HOGAR
export async function hogar(v) {
  const [cat, items] = await Promise.all([api("/api/luz/catalogo"), hogarActual()]);
  const porId = Object.fromEntries(cat.aparatos.map((a) => [a.id, a]));
  let ambiente = estado.get("ambiente", "Cocina");

  v.innerHTML = `
  ${C.cabecera({ kicker: "Luz · Paso 1 de 3", titulo: "Tu hogar", texto: "Toca un cuarto y suma tus aparatos.", paso: 1, total: 3 })}
  <div class="card revelar" style="margin-bottom:var(--gap)">
    <div class="fila entre">
      <div><b>Empieza con un ejemplo</b></div>
      <div class="perfiles">${Object.keys(cat.perfiles).map((p) => `<button class="toggle-chip" data-perfil="${esc(p)}">${esc(p)}</button>`).join("")}
        <button class="toggle-chip" data-vaciar>${icono("basura")} Vaciar</button></div>
    </div>
  </div>
  <div class="grid">
    <article class="card c-5 revelar">
      <div class="card-cab"><div><h3 class="card-titulo">Recorre tu casa</h3></div></div>
      <div class="casa" id="casa"></div>
      ${C.fuente("Consumos por hora: tabla ENRE", cat.fuente_enre)}
    </article>
    <article class="card c-7 revelar" style="--d:.08s">
      <div class="card-cab"><div><h3 class="card-titulo" id="amb-titulo"></h3><p class="card-sub">Toca la prioridad para cambiarla</p></div></div>
      <div class="lista-aparatos" id="lista"></div>
    </article>
  </div>
  <div id="resultados" class="bloque"></div>`;

  const casa = v.querySelector("#casa"), lista = v.querySelector("#lista");
  const enCasa = () => Object.fromEntries(items.map((i) => [i.id, i]));
  const conteo = () => {
    const c = {}; for (const i of items) { const a = porId[i.id]; if (a) c[a.ambiente] = (c[a.ambiente] || 0) + i.cantidad; } return c;
  };
  const guardar = () => { estado.set("hogar", items); };

  function pintarCasa(pop) {
    const c = conteo();
    const cuartos = [
      ["Dormitorio", 70, 150, 180, 120], ["Baño", 250, 150, 140, 120], ["Patio y agua", 390, 150, 180, 120],
      ["Sala", 70, 270, 180, 120], ["Cocina", 250, 270, 140, 120], ["Lavandería", 390, 270, 180, 120]];
    const emoji = Object.fromEntries(cat.ambientes.map((a) => [a.nombre, a.icono]));
    casa.innerHTML = `<svg viewBox="20 20 600 390" role="group" aria-label="Plano de la casa">
      <rect class="chimenea" x="448" y="58" width="34" height="62" rx="4"/>
      <path class="techo" d="M48 150 L320 38 L592 150"/>
      ${cuartos.map(([n, x, y, w, h]) => `<g class="cuarto ${n === ambiente ? "activo" : ""} ${c[n] ? "encendido" : ""}" data-amb="${n}" tabindex="0" role="button" aria-label="${n}: ${c[n] || 0} aparatos">
        <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12"/>
        <ellipse class="brillo" cx="${x + w / 2}" cy="${y + h / 2}" rx="${w / 2.6}" ry="${h / 3}"/>
        <text class="emoji" x="${x + w / 2}" y="${y + h / 2 + 2}" text-anchor="middle">${emoji[n]}</text>
        <text class="nombre" x="${x + w / 2}" y="${y + h / 2 + 34}" text-anchor="middle">${n}</text>
        ${c[n] ? `<g class="insignia ${pop === n ? "pop" : ""}"><circle cx="${x + w - 20}" cy="${y + 20}" r="16"/><text x="${x + w - 20}" y="${y + 25}" text-anchor="middle">${c[n]}</text></g>` : ""}
      </g>`).join("")}
      <line class="suelo" x1="30" x2="610" y1="392" y2="392"/>
    </svg>`;
  }
  function pintarLista() {
    const ids = enCasa();
    const aparatos = cat.aparatos.filter((a) => a.ambiente === ambiente);
    const total = aparatos.reduce((s, a) => s + (ids[a.id]?.cantidad || 0), 0);
    v.querySelector("#amb-titulo").innerHTML = `${cat.ambientes.find((a) => a.nombre === ambiente).icono} ${esc(ambiente)} <span class="insignia-txt ${total ? "ac" : ""}" style="margin-left:8px;vertical-align:middle">${total} en tu casa</span>`;
    lista.innerHTML = aparatos.map((a) => {
      const it = ids[a.id], n = it?.cantidad || 0, prio = it?.prioridad || a.prioridad, horas = it?.horas_dia ?? a.horas_dia;
      return `<div class="aparato ${n ? "con" : ""}" data-id="${a.id}">
        <div><div class="aparato-nombre">${esc(a.nombre)}</div><div class="aparato-meta">${fmt(a.potencia_w)} W · gasta ${fmt(a.consumo_wh_hora)} Wh por hora</div></div>
        <div class="fila" style="gap:8px">
          <button class="prio" data-p="${prio}" title="Cambiar prioridad">${prio}</button>
          <label class="fila" style="gap:6px;font-size:13px;color:var(--tinta-3)"><input class="campo" type="number" min="0" max="24" step="0.5" value="${horas}" data-horas style="width:70px;padding:8px 10px" aria-label="Horas al día de ${esc(a.nombre)}">h/día</label>
        </div>
        <div class="contador" role="group" aria-label="Cantidad de ${esc(a.nombre)}"><button data-menos aria-label="Quitar uno">${icono("menos")}</button><output>${n}</output><button data-mas aria-label="Agregar uno">${icono("mas")}</button></div>
      </div>`;
    }).join("");
  }
  function cambiar(id, cambios) {
    let it = items.find((i) => i.id === id);
    if (!it) { it = { id, cantidad: 0 }; items.push(it); }
    Object.assign(it, cambios);
    if (it.cantidad <= 0) items.splice(items.indexOf(it), 1);
    guardar();
  }

  casa.addEventListener("click", (e) => {
    const g = e.target.closest(".cuarto"); if (!g) return;
    ambiente = g.dataset.amb; estado.set("ambiente", ambiente); pintarCasa(); pintarLista();
  });
  casa.addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && e.target.closest(".cuarto")) { e.preventDefault(); e.target.closest(".cuarto").dispatchEvent(new MouseEvent("click", { bubbles: true })); } });
  lista.addEventListener("click", (e) => {
    const fila = e.target.closest(".aparato"); if (!fila) return;
    const id = fila.dataset.id, a = porId[id], it = items.find((i) => i.id === id);
    if (e.target.closest("[data-mas]") || e.target.closest("[data-menos]")) {
      const n = Math.max(0, Math.min(99, (it?.cantidad || 0) + (e.target.closest("[data-mas]") ? 1 : -1)));
      cambiar(id, { cantidad: n, ...(it ? {} : { prioridad: fila.querySelector(".prio").dataset.p, horas_dia: parseFloat(fila.querySelector("[data-horas]").value) }) });
      pintarLista(); pintarCasa(a.ambiente); recalcular();
    } else if (e.target.closest(".prio")) {
      const orden = cat.prioridades, actual = it?.prioridad || a.prioridad;
      const sig = orden[(orden.indexOf(actual) + 1) % orden.length];
      const b = e.target.closest(".prio"); b.dataset.p = sig; b.textContent = sig;
      if (it) { cambiar(id, { prioridad: sig }); recalcular(); }
    }
  });
  lista.addEventListener("change", (e) => {
    if (!e.target.matches("[data-horas]")) return;
    const id = e.target.closest(".aparato").dataset.id, h = Math.max(0, Math.min(24, parseFloat(e.target.value) || 0));
    e.target.value = h;
    if (items.find((i) => i.id === id)) { cambiar(id, { horas_dia: h }); recalcular(); }
  });
  v.querySelector(".perfiles").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    items.splice(0, items.length);
    if (b.dataset.perfil) { cat.perfiles[b.dataset.perfil].forEach((x) => items.push({ ...x })); toast(`Perfil «${b.dataset.perfil}» cargado`); } else toast("Lista vacía: agrega tus aparatos", "basura");
    guardar(); pintarCasa(); pintarLista(); recalcular();
  });

  const res = v.querySelector("#resultados");
  let primera = true;
  const recalcular = debounce(async () => {
    const h = await api("/api/luz/hogar", { items });
    if (!h.aparatos) {
      pintarActualizacion(res, C.vacio({ ic: "casa", titulo: "Tu casa está vacía", texto: "Toca un cuarto y suma tus aparatos con el botón +, o carga un perfil de ejemplo." }), primera);
      primera = false; return;
    }
    const top = h.ranking[0];
    const vs = h.vs_promedio_pct;
    pintarActualizacion(res, `
      <div class="grid">
        ${C.respuesta(`Gastas unos <em>${fmt(h.kwh_mes)} kWh al mes</em>, cerca de <em>${usd(h.usd_mes)}</em>. Lo que más consume: <em>${esc(top.nombre.toLowerCase())}</em>.`, "Tu hogar en una frase")}
        ${C.kpi({ k: "kwh", ic: "rayo", etiqueta: "Consumo al mes", valor: h.kwh_mes, unidad: "kWh" })}
        ${C.kpi({ k: "usd", ic: "dinero", etiqueta: "Pagarías al mes", valor: h.usd_mes, dec: 2, prefijo: "$", fuente: h.fuente_tarifa })}
        ${C.kpi({ k: "vs", ic: "usuarios", etiqueta: "Frente al promedio", valor: vs, prefijo: vs >= 0 ? "+" : "", unidad: "%", nota: `Hogar promedio: ${fmt(h.promedio_pais)} kWh` })}
        ${C.kpi({ k: "bloque", ic: "grafico", etiqueta: "Bloque de tarifa", valor: h.bloque, unidad: `de ${h.bloques_total}` })}
        <article class="card c-7 revelar"><div class="card-cab"><div><h3 class="card-titulo">¿Qué gasta más?</h3><p class="card-sub">kWh al mes</p></div><span class="insignia-txt ac">${h.unidades} aparatos</span></div><div id="g-ranking"></div></article>
        <article class="card c-5 revelar" style="--d:.08s"><div class="card-cab"><div><h3 class="card-titulo">Por tipo de uso</h3><p class="card-sub">kWh al mes</p></div></div><div id="g-cat"></div></article>
        ${h.consejos.map((k, i) => `<article class="card c-${[12, 12, 6, 4, 3][Math.min(4, h.consejos.length)]} revelar consejo" style="--d:${i * 0.06}s"><span class="kpi-icono" style="font-size:18px">${k.icono}</span><h3 class="card-titulo" style="margin-top:14px">${esc(k.titulo)}</h3><p style="color:var(--tinta-2);font-size:14.5px;margin-top:6px">${esc(k.texto)}</p>${k.usd ? `<span class="insignia-txt ok" style="margin-top:auto;align-self:flex-start">Ahorras ${usd(k.usd)} al mes</span>` : ""}</article>`).join("")}
        <a class="card interactiva c-12 revelar cruce" href="#/luz/plan" style="text-decoration:none"><span class="cruce-icono" style="color:var(--ac)">${icono("bateria")}</span><div><span class="kicker">Siguiente · Paso 2</span><h3 style="font-size:24px;margin-top:8px">Arma tu plan para el próximo corte ${icono("flecha")}</h3></div></a>
      </div>`, primera);
    G.barrasH(res.querySelector("#g-ranking"), h.ranking.slice(0, 8).map((r) => ({ etiqueta: `${r.nombre}${r.cantidad > 1 ? ` ×${r.cantidad}` : ""}`, valor: r.kwh_mes, tip: `<b>${esc(r.nombre)}</b><br>${fmt(r.kwh_mes, 1)} kWh/mes · ${fmt(r.pct, 1)} % del total` })), { formato: (x) => `${fmt(x, 1)} kWh`, color: "var(--grad)" });
    G.barrasH(res.querySelector("#g-cat"), h.categorias.map((r) => ({ etiqueta: r.categoria, valor: r.kwh })), { formato: (x) => `${fmt(x, 1)} kWh`, color: "var(--grad)" });
    if (!primera) res.querySelectorAll(".grafico").forEach((g) => g.classList.add("in"));
    revelar(res);
    primera = false;
  }, 160);

  pintarCasa(); pintarLista(); recalcular();
}

// ================================================================== TU PLAN
export async function plan(v) {
  const items = await hogarActual();
  const p = Object.assign({ horas: 8, quimica: "Litio (LiFePO4)", hora_inicio: 18, capacidad_opt: 1000, mantener: null, bateria_id: null, precio_galon: null, otra: false }, estado.get("plan", {}));
  const guardar = () => estado.set("plan", p);

  v.innerHTML = `
  ${C.cabecera({ kicker: "Luz · Paso 2 de 3", titulo: "Tu plan para el corte", texto: "Dos preguntas y te decimos qué necesitas.", paso: 2, total: 3 })}
  <div id="controles"></div>
  <div id="resultados" class="bloque"></div>`;

  const ctrl = v.querySelector("#controles"), res = v.querySelector("#resultados");
  let datos = null, primera = true;

  function pintarControles() {
    const durs = [{ valor: 4, titulo: "4 horas", nota: "Mantenimiento 2026" }, { valor: 8, titulo: "8 horas", nota: "Promedio 2024" }, { valor: 14, titulo: "14 horas", nota: "Peor día 2024" }, { valor: "otra", titulo: "Otra", nota: "Tú decides" }];
    const actual = p.otra ? "otra" : p.horas;
    ctrl.innerHTML = `<div class="grid">
      <article class="card c-7 revelar">
        <div class="control"><span class="etiqueta">1 · ¿Cuánto dura el corte?</span>${segmentado(durs, actual, "duracion")}</div>
        <div class="control" id="otra-horas" ${p.otra ? "" : "hidden"}><div class="rango-cab"><span class="etiqueta">Horas de corte</span><span class="rango-valor num" id="horas-val">${p.horas} h</span></div><input type="range" min="1" max="24" step="1" value="${p.horas}" id="horas"></div>
        <div class="grid" style="margin-top:22px;gap:16px">
          <div class="c-6"><span class="etiqueta">Tipo de batería</span>${segmentado([{ valor: "Litio (LiFePO4)", titulo: "Litio", nota: "usa 80 %" }, { valor: "Plomo-ácido (AGM/gel)", titulo: "Plomo-ácido", nota: "usa 50 %" }], p.quimica, "quimica")}</div>
          <div class="c-6"><div class="rango-cab"><span class="etiqueta">El corte empieza a las</span><span class="rango-valor num" id="inicio-val">${String(p.hora_inicio).padStart(2, "0")}:00</span></div><input type="range" min="0" max="23" step="1" value="${p.hora_inicio}" id="inicio"></div>
        </div>
      </article>
      <article class="card c-5 revelar" style="--d:.08s">
        <div class="fila entre" style="margin-bottom:12px"><span class="etiqueta" style="margin:0">2 · ¿Qué no puede apagarse?</span>
          <div class="fila" style="gap:6px"><button class="btn chico fantasma" data-sel="esenciales">Esenciales</button><button class="btn chico fantasma" data-sel="todo">Todo</button></div></div>
        <div class="fila" id="mantener" style="gap:8px;max-height:236px;overflow:auto"></div>
        <p class="fuente-link" id="resumen-sel"></p>
      </article>
    </div>`;
    prepararRangos(ctrl); hidratarIconos(ctrl); revelar(ctrl);
    requestAnimationFrame(() => moverPulgares(ctrl));
    alSegmentar(ctrl, "duracion", (val) => {
      p.otra = val === "otra"; if (!p.otra) p.horas = +val;
      ctrl.querySelector("#otra-horas").hidden = !p.otra; guardar(); calcular();
    });
    alSegmentar(ctrl, "quimica", (val) => { p.quimica = val; guardar(); calcular(); });
    ctrl.querySelector("#horas").addEventListener("input", (e) => { p.horas = +e.target.value; ctrl.querySelector("#horas-val").textContent = `${p.horas} h`; guardar(); calcular(); });
    ctrl.querySelector("#inicio").addEventListener("input", (e) => { p.hora_inicio = +e.target.value; ctrl.querySelector("#inicio-val").textContent = `${String(p.hora_inicio).padStart(2, "0")}:00`; guardar(); calcular(); });
    ctrl.querySelector("#mantener").addEventListener("click", (e) => {
      const b = e.target.closest("[data-id]"); if (!b || !datos) return;
      const m = Object.fromEntries((datos.hogar || []).map((h) => [h.id, h.mantener]));
      const h = datos.hogar.find((x) => x.id === b.dataset.id);
      m[h.id] = m[h.id] ? 0 : h.cantidad;
      p.mantener = Object.entries(m).filter(([, n]) => n > 0).map(([id, cantidad]) => ({ id, cantidad }));
      b.setAttribute("aria-pressed", String(!!m[h.id])); guardar(); calcular();
    });
    ctrl.querySelectorAll("[data-sel]").forEach((b) => b.addEventListener("click", () => {
      if (!datos) return;
      p.mantener = b.dataset.sel === "todo" ? datos.hogar.map((h) => ({ id: h.id, cantidad: h.cantidad })) : null;
      guardar(); calcular();
    }));
  }
  function pintarSeleccion() {
    const cont = ctrl.querySelector("#mantener");
    cont.innerHTML = datos.hogar.map((h) => `<button class="toggle-chip" data-id="${h.id}" aria-pressed="${h.mantener > 0}"><span class="marca-check">${icono("check")}</span>${esc(h.nombre)}${h.cantidad > 1 ? ` <small>×${h.cantidad}</small>` : ""}</button>`).join("") || `<p style="color:var(--tinta-3)">Primero registra tus aparatos en <a href="#/luz/hogar">Tu hogar</a>.</p>`;
    const n = datos.hogar.filter((h) => h.mantener > 0).length;
    ctrl.querySelector("#resumen-sel").textContent = n ? `Mantienes ${n} de ${datos.hogar.length} tipos de aparatos encendidos.` : "Marca al menos un aparato.";
  }

  const cuerpo = () => ({ items, horas: p.horas, quimica: p.quimica, hora_inicio: p.hora_inicio, mantener: p.mantener, capacidad_opt: p.capacidad_opt, bateria_id: p.bateria_id, precio_galon: p.precio_galon });
  const calcular = debounce(async () => {
    datos = await api("/api/luz/plan", cuerpo());
    pintarSeleccion();
    if (!items.length) { pintarActualizacion(res, C.vacio({ ic: "casa", titulo: "Primero registra tu casa", texto: "Necesitamos saber qué aparatos tienes para calcular tu respaldo.", href: "#/luz/hogar", cta: "Ir a Tu hogar" }), primera); primera = false; return; }
    if (datos.vacio) { pintarActualizacion(res, C.vacio({ ic: "bateria", titulo: "Elige qué mantener encendido", texto: "Marca arriba los aparatos que no pueden apagarse durante el corte." }), primera); primera = false; return; }
    pintarResultados();
  }, 180);

  function recoCard(o, tipo) {
    if (!o) return `<article class="card c-6 revelar"><span class="kicker">${tipo === "Batería" ? "Opción silenciosa" : "Opción económica"}</span><p style="margin-top:12px;color:var(--tinta-2)">Ningún ${tipo === "Batería" ? "kit de baterías" : "generador"} del catálogo cubre esta carga. Prueba con menos aparatos o un corte más corto.</p></article>`;
    const bat = tipo === "Batería";
    const puntos = bat
      ? [`Dura unas ${fmt(o.autonomia_h, 1)} horas`, `${usd(o.costo_por_corte_usd)} de luz por recarga`, "Silenciosa y segura en casa"]
      : [`${fmt(o.litros_por_corte, 1)} L de gasolina por corte`, "Funciona mientras tenga gasolina", "Ruidoso: siempre afuera"];
    return `<article class="card c-6 revelar interactiva ${bat ? "acento" : ""}">
      <div class="fila entre"><span class="kicker">${bat ? "🔋 Opción silenciosa" : "⛽ Opción económica"}</span><span class="insignia-txt ${bat ? "ac" : ""}">${bat ? "Batería" : "Generador"}</span></div>
      <div class="reco-precio num">$<span data-k="p-${tipo}" data-contar="${o.precio_usd}">0</span></div>
      <div class="reco-nombre">${esc(o.equipo)}</div>
      <ul class="lista-check" style="margin-top:18px">${puntos.map((x) => `<li>${icono("check")}<span>${esc(x)}</span></li>`).join("")}</ul>
      <p class="fuente-link card-pie">Precio de referencia en Ecuador${o.capacidad_estimada ? " · capacidad estimada" : ""}</p>
    </article>`;
  }

  function pintarResultados() {
    const d = datos, sim = d.simulacion, opt = d.optimizador;
    const fin = sim.puntos[sim.puntos.length - 1].bateria_pct;
    const agot = sim.agotada_h;
    const relojAgot = agot !== null ? sim.puntos.find((x) => x.hora_corte >= agot)?.reloj : null;
    const dp = opt.dinamica, gr = opt.voraz;
    const gana = dp.valor > gr.valor + 1e-6 ? "dinamica" : gr.valor > dp.valor + 1e-6 ? "voraz" : "empate";
    const [cb, cg] = [d.costos.find((x) => x.tipo === "Batería"), d.costos.find((x) => x.tipo === "Generador")];
    let cruce = null;
    if (cb && cg) { const i = cb.serie.findIndex((v, k) => v <= cg.serie[k]); cruce = i >= 0 ? i : null; }
    const metodo = (m, clave) => `
      <div class="c-6 revelar"><div class="card plana ${gana === clave ? "acento" : ""}" style="height:100%">
        <div class="fila entre"><b style="font-size:17px">${esc(m.nombre)}</b>${gana === clave ? '<span class="insignia-txt ac">Mejor resultado</span>' : gana === "empate" ? '<span class="insignia-txt">Empate</span>' : ""}</div>
        <p style="color:var(--tinta-3);font-size:13.5px;margin-top:4px">${clave === "dinamica" ? "Garantiza la mejor combinación." : "Rápido, pero puede equivocarse."}</p>
        <div class="kpi-valor" style="margin-top:14px"><span class="num" data-k="v-${clave}" data-contar="${m.valor}" data-dec="1">0</span><small>puntos</small></div>
        <div class="barra-progreso" style="margin-top:14px"><span style="width:${Math.min(100, m.uso_pct)}%"></span></div>
        <p style="font-size:13px;color:var(--tinta-3);margin-top:8px">Usa ${fmt(m.energia_usada_wh)} de ${fmt(m.energia_disponible_wh)} Wh útiles</p>
        <div class="fila" style="gap:6px;margin-top:14px">${m.elegidos.map((e) => `<span class="insignia-txt ac">${icono("check")} ${esc(e.aparato)}${e.cantidad > 1 ? ` ×${e.cantidad}` : ""}</span>`).join("")}</div>

      </div></div>`;

    pintarActualizacion(res, `<div class="grid">
      ${C.respuesta(`Para <em>${fmt(d.horas)} horas</em> sin luz necesitas una batería de <em>${fmt(d.bateria_wh)} Wh</em> o un generador de <em>${fmt(d.inversor_w)} W</em>.`)}
      ${C.kpi({ k: "e", ic: "rayo", etiqueta: "Energía del corte", valor: d.energia_wh, unidad: "Wh", nota: `${d.mantenidos} aparatos encendidos`, clase: "c-4" })}
      ${C.kpi({ k: "b", ic: "bateria", etiqueta: "Batería recomendada", valor: d.bateria_wh, unidad: "Wh", nota: `${d.quimica.split(" ")[0]}, con margen`, clase: "c-4" })}
      ${C.kpi({ k: "i", ic: "chip", etiqueta: "Inversor o generador", valor: d.inversor_w, unidad: "W", nota: `Pico de arranque ${fmt(d.pico_arranque_w)} W`, clase: "c-4" })}
      ${recoCard(d.mejor_bateria, "Batería")}${recoCard(d.mejor_generador, "Generador")}
      <div class="alerta c-12 revelar">${icono("alerta")}<div><b>Seguridad:</b> nunca uses un generador dentro de casa ni cerca de ventanas. Su humo es mortal.</div></div>
    </div>

    <section class="bloque">${C.seccion("¿Cuánto me dura?")}
      <div class="grid">
        <article class="card c-8 revelar"><div class="fila" style="gap:8px;margin-bottom:16px" id="sel-bat">${sim.baterias.map((b) => `<button class="toggle-chip" data-bat="${b.id}" aria-pressed="${b.id === sim.bateria_id}">${esc(b.nombre.replace(/\s*\(.*\)/, ""))} <small>${fmt(b.capacidad_wh)} Wh</small></button>`).join("")}</div><div id="g-sim"></div></article>
        <article class="card c-4 revelar acento" style="align-items:center;text-align:center;justify-content:center">
          ${C.bateriaVertical(fin)}
          <b class="num" style="font:800 40px/1 var(--f-titulo);margin-top:14px"><span data-k="fin" data-contar="${fin}">0</span>%</b>
          <p style="color:var(--tinta-2);margin-top:8px">${agot === null ? `Queda batería al final del corte con <b>${esc(sim.bateria)}</b>.` : `Se agota a las <b>${relojAgot}</b>, a las ${fmt(agot, 1)} h del corte.`}</p>
        </article>
      </div></section>

    <section class="bloque">${C.seccion("¿Y si mi batería es pequeña?", "Dos algoritmos eligen qué conectar primero.",
      `<div style="min-width:280px"><div class="rango-cab"><span class="etiqueta">Batería disponible</span><span class="rango-valor num" id="cap-val">${fmt(opt.capacidad_wh)} Wh</span></div><input type="range" min="100" max="6000" step="50" value="${opt.capacidad_wh}" id="cap"></div>`)}
      <div class="grid">${metodo(dp, "dinamica")}${metodo(gr, "voraz")}</div></section>

    <section class="bloque">${C.seccion("¿Qué sale más barato?", `Precio + costo por corte, en los ${d.cortes_2024} días de cortes de 2024.`)}
      <div class="grid">
        <article class="card c-8 revelar"><div id="g-costo"></div></article>
        <article class="card c-4 revelar acento"><span class="kicker">Hallazgo</span>
          <p style="font:700 22px/1.3 var(--f-titulo);margin-top:14px">${cb && cg ? (cruce !== null ? `La batería empieza a salir más barata desde el corte número <em style="color:var(--ac);font-style:normal">${cruce}</em>.` : `En ${d.cortes_2024} cortes el generador sigue siendo más barato: <em style="color:var(--ac);font-style:normal">${usd(cg.serie.at(-1), 0)}</em> frente a ${usd(cb.serie.at(-1), 0)}.`) : "Elige aparatos que algún equipo pueda cubrir para comparar."}</p>
          <p style="color:var(--tinta-2);margin-top:12px">La batería no hace ruido ni humo. Tú decides.</p></article>
      </div></section>

    <section class="bloque">
      <div class="card acento revelar descarga"><div><span class="kicker">Tu plan, listo para imprimir</span><h3 style="font-size:24px;margin-top:8px">Llévalo en PDF</h3><p style="color:var(--tinta-2);margin-top:6px">Qué comprar, qué mantener encendido y qué hacer antes del corte, en una hoja.</p></div>
        <button class="btn primario" id="descargar">${icono("descargar")} Descargar PDF</button></div>
      ${C.plegable(`Ver los ${d.opciones.length} equipos evaluados`, `<div class="tabla-envoltura"><table class="tabla"><thead><tr><th>Equipo</th><th class="der">Precio ref.</th><th class="der">Por corte</th><th>Resultado</th></tr></thead><tbody>
      ${d.opciones.map((o) => `<tr><td><b>${esc(o.equipo)}</b></td><td class="der">${usd(o.precio_usd, 0)}</td><td class="der">${usd(o.costo_por_corte_usd)}</td><td><span class="insignia-txt ${o.cumple ? "ok" : "mal"}">${o.cumple ? "Cumple" : "No cumple"}</span> <span style="font-size:13px">${esc(o.motivo)}</span></td></tr>`).join("")}
      </tbody></table></div>`)}
      <a class="card interactiva revelar cruce" href="#/luz/cortes" style="text-decoration:none;margin-top:var(--gap)"><span class="cruce-icono" style="color:var(--ac)">${icono("calendario")}</span><div><span class="kicker">Siguiente · Paso 3</span><h3 style="font-size:24px;margin-top:8px">Aprende de los cortes de 2024 ${icono("flecha")}</h3></div></a>
    </section>`, primera);

    G.lineas(res.querySelector("#g-sim"), sim.puntos.map((x) => x.reloj), [{ nombre: "Batería", valores: sim.puntos.map((x) => x.bateria_pct), color: "var(--ac)", area: true }], { yMax: 100, formato: (x) => `${fmt(x)}%`, ticksX: 6, titulo: "Carga de la batería durante el corte" });
    if (d.costos.length) {
      const n = d.costos[0].serie.map((_, i) => i);
      G.lineas(res.querySelector("#g-costo"), n, d.costos.map((c, i) => ({ nombre: c.nombre.replace(/\s*\(.*\)/, ""), valores: c.serie, color: i ? "var(--serie-2)" : "var(--serie-1)" })), { formato: (x) => `$${fmt(x)}`, formatoX: (x) => `${x} cortes`, ticksX: 8, leyenda: true, titulo: "Costo acumulado" });
    }
    res.querySelector("#sel-bat").addEventListener("click", (e) => { const b = e.target.closest("[data-bat]"); if (!b) return; p.bateria_id = b.dataset.bat; guardar(); calcular(); });
    const cap = res.querySelector("#cap");
    cap.addEventListener("input", () => { res.querySelector("#cap-val").textContent = `${fmt(+cap.value)} Wh`; p.capacidad_opt = +cap.value; guardar(); calcular(); });
    res.querySelector("#descargar").addEventListener("click", (ev) => descargarPdf("/api/luz/plan.pdf", cuerpo(), "plan_de_luz_wattplan.pdf", ev.currentTarget));
    prepararRangos(res);
    C.animarNiveles(res);
    if (!primera) { res.querySelectorAll(".grafico").forEach((g) => { g.classList.add("in"); G.reanimar(g); }); }
    revelar(res);
    primera = false;
  }

  pintarControles();
  calcular();
}

// ================================================================== CORTES 2024
export async function cortes(v) {
  const d = await api("/api/luz/cortes");
  const r = d.resumen;
  v.innerHTML = `
  ${C.cabecera({ kicker: "Luz · Paso 3 de 3", titulo: "Los cortes de 2024 y 2026", texto: "88 días reconstruidos con 16 anuncios oficiales.", paso: 3, total: 3 })}
  <div class="grid">
    ${C.kpi({ k: "d", ic: "calendario", etiqueta: "Días con cortes", valor: r.dias, unidad: "días", nota: "23 sep – 19 dic 2024" })}
    ${C.kpi({ k: "t", ic: "reloj", etiqueta: "Horas sin luz", valor: r.total_h, dec: 1, unidad: "h", nota: `Como ${fmt(r.dias_completos_equivalentes, 1)} días completos` })}
    ${C.kpi({ k: "p", ic: "grafico", etiqueta: "Promedio por día", valor: r.promedio_h, dec: 1, unidad: "h", nota: "Horas al día" })}
    ${C.kpi({ k: "x", ic: "alerta", etiqueta: "Días de 10 h o más", valor: r.dias_10h_o_mas, unidad: "días", nota: `Máximo ${fmt(r.maximo_h)} h en un día` })}
  </div>

  <section class="bloque grid">
    <article class="card c-8 revelar"><div class="card-cab"><div><h3 class="card-titulo">Calendario de cortes</h3><p class="card-sub">Cada cuadro es un día</p></div></div><div id="g-calor"></div>
      <div class="fila" style="gap:10px;margin-top:14px;font-size:12.5px;color:var(--tinta-3)">Menos ${[0.15, 0.35, 0.55, 0.78, 1].map((o) => `<span style="width:16px;height:16px;border-radius:4px;background:var(--ac);opacity:${o}"></span>`).join("")} Más</div></article>
    <article class="card c-4 revelar acento"><span class="kicker">Validación</span>
      <div class="kpi-valor" style="margin-top:14px"><span class="num" data-contar="${r.diferencia_pct}" data-dec="1" data-prefijo="+">0</span><small>% de diferencia</small></div>
      <div id="g-valida" style="margin-top:22px"></div>
      ${C.fuente("El Universo · 691 horas sin luz", d.fuente_691)}</article>
  </section>

  <section class="bloque grid">
    <article class="card c-6 revelar"><div class="card-cab"><div><h3 class="card-titulo">Horas por semana</h3></div></div><div id="g-semana"></div></article>
    <article class="card c-6 revelar" style="--d:.08s"><div class="card-cab"><div><h3 class="card-titulo">¿Cuánto duraban?</h3><p class="card-sub">Días según horas de corte</p></div></div><div id="g-dist"></div></article>
  </section>

  <section class="bloque grid">
    <article class="card c-6 revelar"><div class="card-cab"><div><h3 class="card-titulo">Pérdidas por sector</h3><p class="card-sub">Millones de USD</p></div></div><div id="g-perdidas"></div>${C.fuente("BCE vía El Universo", d.perdidas[0].fuente_url)}</article>
    <article class="card c-6 revelar" style="--d:.08s"><div class="card-cab"><div><h3 class="card-titulo">2026: el riesgo volvió</h3></div></div>
      <ol class="linea-tiempo">${d.eventos_2026.slice().reverse().slice(0, 4).map((e) => `<li class="${["Emergencia", "Alerta", "No programado"].includes(e.tipo) ? "urgente" : ""}"><div class="lt-fecha">${fecha(e.fecha)} · ${esc(e.tipo)}</div><div class="lt-titulo">${esc(e.titulo)}</div><div class="lt-texto"><a class="lt-fuente" href="${esc(e.fuente_url)}" target="_blank" rel="noopener">Ver fuente</a></div></li>`).join("")}</ol></article>
  </section>

  <section class="bloque">${C.plegable("Ver los 16 anuncios oficiales con su fuente", `<div class="tabla-envoltura"><table class="tabla"><thead><tr><th>Periodo</th><th class="der">Horas/día</th><th>Qué pasó</th><th>Fuente</th></tr></thead><tbody>
    ${d.periodos.map((x) => `<tr><td style="white-space:nowrap"><b>${fecha(x.fecha_inicio, false)} – ${fecha(x.fecha_fin, false)}</b></td><td class="der">${x.horas_min === x.horas_max ? fmt(x.horas_min) : `${fmt(x.horas_min)}–${fmt(x.horas_max)}`}</td><td>${esc(x.descripcion)}</td><td><a href="${esc(x.fuente_url)}" target="_blank" rel="noopener">Ver ${icono("externo")}</a></td></tr>`).join("")}
    </tbody></table></div>`)}</section>`;

  G.calor(v.querySelector("#g-calor"), d.dias.map((x) => ({ ...x, valor: x.horas_estimadas, tip: `<b>${x.dia_semana} ${fecha(x.fecha)}</b><br>${fmt(x.horas_estimadas, 1)} h sin luz<br><span style="font-size:12px">${esc(x.descripcion)}</span>` })));
  G.barrasH(v.querySelector("#g-valida"), [{ etiqueta: "Nuestra reconstrucción", valor: r.total_h }, { etiqueta: "Reportado por la prensa", valor: r.reportado_h, color: "var(--tinta-3)" }], { formato: (x) => `${fmt(x, 1)} h`, color: "var(--grad)" });
  G.barras(v.querySelector("#g-semana"), d.por_semana.map((s) => ({ etiqueta: s.semana, valor: s.horas })), { unidad: "h", etiquetas: "max", alto: 260 });
  G.barras(v.querySelector("#g-dist"), d.distribucion.map((s) => ({ etiqueta: s.rango, valor: s.dias })), { unidad: "días", alto: 260 });
  G.barrasH(v.querySelector("#g-perdidas"), d.perdidas.map((s) => ({ etiqueta: s.sector, valor: s.perdida_millones_usd })), { formato: (x) => `$${fmt(x, 1)} M`, color: "var(--grad)" });
}
