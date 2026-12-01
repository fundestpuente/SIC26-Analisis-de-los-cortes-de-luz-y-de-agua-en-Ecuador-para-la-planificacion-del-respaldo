// Sección Agua: inicio, tu reserva y los cortes de agua 2024–2026.
import { api, icono, fmt, esc, fecha, fechaPartes, estado, debounce, revelar, contar, segmentado, alSegmentar,
  moverPulgares, prepararRangos, toast, hidratarIconos, descargarPdf } from "./ui.js";
import * as C from "./componentes.js";
import * as G from "./graficos.js";

const COLOR_CAUSA = { "Apagón": "var(--serie-1)", "Sequía": "var(--serie-2)", "Operación o daños": "var(--serie-3)" };
const grupoCausa = (c) => (["Apagón", "Sequía"].includes(c) ? c : "Operación o daños");

function pintarActualizacion(cont, html, primera) {
  const previos = {};
  cont.querySelectorAll("[data-k]").forEach((e) => { previos[e.dataset.k] = e.dataset.actual; });
  cont.innerHTML = html; hidratarIconos(cont);
  if (primera) { revelar(cont); return; }
  cont.querySelectorAll(".revelar, .kpi, .grafico").forEach((e) => e.classList.add("in"));
  cont.querySelectorAll("[data-contar]").forEach((e) => {
    e.dataset.hecho = "1";
    if (previos[e.dataset.k] !== undefined) e.dataset.actual = previos[e.dataset.k];
    contar(e, parseFloat(e.dataset.contar), { dec: +(e.dataset.dec || 0), prefijo: e.dataset.prefijo || "", dur: 900 });
  });
}

function diagramaBombeo() {
  return `<div class="diagrama-bombeo" id="bombeo"><svg viewBox="0 0 560 220" role="img" aria-label="La energía mueve la bomba que lleva el agua a la casa">
    <path class="tubo" d="M92 110 H228"/><path class="flujo-luz" d="M92 110 H228"/>
    <path class="tubo" d="M332 110 H400 Q420 110 420 90 V70 H470"/><path class="flujo-agua" d="M332 110 H400 Q420 110 420 90 V70 H470"/>
    <circle class="nodo" cx="60" cy="110" r="42"/><path d="M66 82 48 114h14l-6 26 22-34H64z" style="fill:var(--luz)"/>
    <rect class="nodo" x="228" y="66" width="104" height="88" rx="20"/>
    <circle cx="280" cy="110" r="24" style="fill:none;stroke:var(--agua)" stroke-width="3"/>
    <g class="gira" style="animation-duration:2.4s"><path d="M280 92v36M262 110h36M267 97l26 26M293 97l-26 26" style="stroke:var(--agua)" stroke-width="3" stroke-linecap="round"/></g>
    <path class="nodo" d="M470 40 L512 14 L554 40 V120 H470Z"/><rect x="500" y="84" width="24" height="36" rx="3" style="fill:var(--sup-3)"/>
    <path d="M512 50s-9 10-9 16a9 9 0 0 0 18 0c0-6-9-16-9-16z" style="fill:var(--agua)"/>
    <text x="60" y="180" text-anchor="middle">Electricidad</text><text x="280" y="180" text-anchor="middle">Bomba</text><text x="512" y="150" text-anchor="middle">Tu casa</text>
    <g class="corte-marca" opacity="0"><circle cx="160" cy="110" r="16" style="fill:var(--alerta)"/><path d="M153 103l14 14M167 103l-14 14" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>
  </svg></div>`;
}

// ================================================================== INICIO
export async function inicio(v) {
  const [d, ej] = await Promise.all([api("/api/agua/inicio"), api("/api/agua/reserva", { personas: 4, dias: 3, nivel: "basico", guardado: 0 }, { usarCache: true })]);
  const ev = d.cortes.slice().reverse();
  v.innerHTML = `
  <section class="heroe">
    <div class="revelar">
      <span class="eyebrow"><span class="punto"></span>Sección Agua · Ecuador 2024–2026</span>
      <h1>Que el próximo corte no te deje <em>sin agua</em>.</h1>
      <p class="heroe-texto">Calcula cuántos litros y bidones guardar para tu familia, con las normas de la OMS.</p>
      <div class="heroe-cta">
        <a class="btn primario" href="#/agua/reserva">Calcular mi reserva ${icono("flecha", 'class="flecha"')}</a>
        <a class="btn fantasma" href="#/agua/cortes">${icono("pin")} Ver los cortes de agua</a>
      </div>
      <div class="chips">
        <span class="chip-check">${icono("check")} Normas OMS</span>
        <span class="chip-check">${icono("check")} 1 minuto</span>
        <span class="chip-check">${icono("check")} Datos con fuente</span>
      </div>
    </div>
    <div class="ilustracion revelar" style="--d:.15s">
      ${C.ilustracionTanque(90, ej.litros_totales, `para ${ej.personas} personas y ${fmt(ej.dias)} días`)}
      <div class="flotante f1"><b class="num">${ej.bidones} bidones</b>de 20 litros</div>
      <div class="flotante f2"><b class="num">${fmt(ej.litros_persona_dia)} L</b>por persona al día (OMS)</div>
    </div>
  </section>

  <div class="bloque">${C.ticker(ev.map((e) => ({ fecha: fecha(e.fecha), titulo: e.titulo, lugar: e.ciudad, urgente: e.causa === "Apagón" })))}</div>

  <section class="bloque">
    ${C.seccion("Lo que vivieron las ciudades")}
    <div class="grid">${d.cifras.map((k, i) => C.kpi({ k: k.clave, ic: ["usuarios", "pin", "gota", "objetivo"][i], etiqueta: k.etiqueta, valor: k.valor, unidad: k.unidad, nota: esc(k.nota), fuente: k.fuente })).join("")}</div>
  </section>

  <section class="bloque grid">
    <article class="card c-7 revelar"><div class="card-cab"><div><h3 class="card-titulo">Sin luz no hay bombeo</h3></div>
      <button class="btn chico" id="simular">${icono("rayo")} Simular un apagón</button></div>${diagramaBombeo()}</article>
    <article class="card c-5 revelar acento" style="--d:.08s"><span class="kicker">Por qué está aquí</span>
      <p style="font:700 23px/1.3 var(--f-titulo);margin-top:14px">De los <em style="color:var(--ac);font-style:normal">${d.resumen.eventos}</em> cortes de agua que documentamos, <em style="color:var(--ac);font-style:normal">${d.resumen.por_causa["Apagón"]}</em> fueron por apagones.</p>
      <p style="color:var(--tinta-2);margin-top:12px">Por eso WattPlan junta luz y agua.</p>
      <a class="enlace-flecha" href="#/agua/cortes">Ver los ${d.resumen.eventos} cortes ${icono("flecha")}</a></article>
  </section>

  <section class="bloque">
    ${C.seccion("Así funciona")}
    <div class="grid">
      <div class="c-6">${C.pasoCard({ n: 1, ic: "tanque", titulo: "Tu reserva de agua", texto: "Cuántos son y cuántos días: te decimos litros y bidones.", href: "#/agua/reserva", cta: "Calcular mi reserva" })}</div>
      <div class="c-6">${C.pasoCard({ n: 2, ic: "pin", titulo: "Aprende de los cortes", texto: "Los cortes de agua 2024–2026 por ciudad y causa.", href: "#/agua/cortes", cta: "Ver la historia" })}</div>
    </div>
  </section>

  <section class="bloque">
    <a class="card interactiva cruce revelar" href="#/luz" style="text-decoration:none">
      <span class="cruce-icono" style="color:var(--luz)">${icono("rayo")}</span>
      <div><span class="kicker" style="color:var(--luz)">Sección Luz</span><h3 style="font-size:24px;margin-top:8px">¿Tienes bomba de agua? Inclúyela en tu plan de luz ${icono("flecha")}</h3></div>
    </a>
  </section>`;
  C.animarNiveles(v);
  const diag = v.querySelector("#bombeo"), btn = v.querySelector("#simular");
  btn.addEventListener("click", () => {
    const cortado = diag.classList.toggle("cortado");
    diag.querySelector(".corte-marca").setAttribute("opacity", cortado ? "1" : "0");
    btn.innerHTML = cortado ? `${icono("rayo")} Volver la luz` : `${icono("rayo")} Simular un apagón`;
    if (cortado) toast("Sin electricidad la bomba se detiene y el agua no llega", "alerta");
  });
}

// ================================================================== TU RESERVA
export async function reserva(v) {
  const p = Object.assign({ personas: 4, dias: 3, nivel: "basico", guardado: 200, otra: false }, estado.get("agua", {}));
  const guardar = () => estado.set("agua", p);
  v.innerHTML = `
  ${C.cabecera({ kicker: "Agua · Paso 1 de 2", titulo: "Tu reserva de agua", texto: "Tres preguntas y sabrás cuánta agua guardar.", paso: 1, total: 2 })}
  <div id="controles"></div>
  <div id="resultados" class="bloque"></div>`;
  const ctrl = v.querySelector("#controles"), res = v.querySelector("#resultados");
  let datos = null, primera = true;

  const durs = [{ valor: 0.5, titulo: "12 horas" }, { valor: 1, titulo: "1 día" }, { valor: 3, titulo: "3 días" }, { valor: 7, titulo: "1 semana" }, { valor: "otra", titulo: "Otra" }];
  function pintarControles(niveles) {
    ctrl.innerHTML = `<div class="grid">
      <article class="card c-4 revelar" style="align-items:center;text-align:center;justify-content:center">
        <span class="etiqueta">1 · ¿Cuántas personas viven en casa?</span>
        <div class="contador grande" style="margin-top:10px"><button data-p="-1" aria-label="Una persona menos">${icono("menos")}</button><output class="num" id="personas">${p.personas}</output><button data-p="1" aria-label="Una persona más">${icono("mas")}</button></div>
        <div class="fila" id="caritas" style="gap:4px;justify-content:center;margin-top:16px;color:var(--ac)"></div>
      </article>
      <article class="card c-8 revelar" style="--d:.06s">
        <span class="etiqueta">2 · ¿Cuánto tiempo podrías estar sin agua?</span>${segmentado(durs, p.otra ? "otra" : p.dias, "dias")}
        <div class="control" id="otra-dias" ${p.otra ? "" : "hidden"}><div class="rango-cab"><span class="etiqueta">Días sin agua</span><span class="rango-valor num" id="dias-val">${p.dias} días</span></div><input type="range" min="1" max="15" step="1" value="${Math.max(1, Math.round(p.dias))}" id="dias"></div>
        <span class="etiqueta" style="margin-top:22px">3 · ¿Con qué nivel quieres vivir esos días?</span>
        <div class="niveles" id="niveles">${niveles.map((n) => `<button class="nivel-card" data-nivel="${n.id}" aria-pressed="${n.id === p.nivel}"><b class="num">${fmt(n.litros_persona_dia)}<small> L</small></b><span>${esc(n.nombre)}</span><small>${esc(n.fuente)}</small></button>`).join("")}</div>
      </article>
    </div>`;
    hidratarIconos(ctrl); revelar(ctrl); prepararRangos(ctrl);
    requestAnimationFrame(() => moverPulgares(ctrl));
    pintarCaritas();
    ctrl.querySelectorAll("[data-p]").forEach((b) => b.addEventListener("click", () => {
      p.personas = Math.max(1, Math.min(30, p.personas + +b.dataset.p));
      ctrl.querySelector("#personas").textContent = p.personas; pintarCaritas(); guardar(); calcular();
    }));
    alSegmentar(ctrl, "dias", (val) => {
      p.otra = val === "otra"; if (!p.otra) p.dias = +val; else p.dias = +ctrl.querySelector("#dias").value;
      ctrl.querySelector("#otra-dias").hidden = !p.otra; guardar(); calcular();
    });
    ctrl.querySelector("#dias").addEventListener("input", (e) => { p.dias = +e.target.value; ctrl.querySelector("#dias-val").textContent = `${p.dias} días`; guardar(); calcular(); });
    ctrl.querySelector("#niveles").addEventListener("click", (e) => {
      const b = e.target.closest("[data-nivel]"); if (!b) return;
      p.nivel = b.dataset.nivel; ctrl.querySelectorAll(".nivel-card").forEach((x) => x.setAttribute("aria-pressed", String(x === b))); guardar(); calcular();
    });
  }
  function pintarCaritas() {
    const n = Math.min(p.personas, 12);
    ctrl.querySelector("#caritas").innerHTML = Array.from({ length: n }, (_, i) => `<span style="animation:aparecer .4s ${i * 0.04}s both;opacity:0;transform:scale(.6);display:inline-flex">${icono("usuarios")}</span>`).join("") + (p.personas > 12 ? `<small>+${p.personas - 12}</small>` : "");
  }

  const calcular = debounce(async () => {
    datos = await api("/api/agua/reserva", { personas: p.personas, dias: p.dias, nivel: p.nivel, guardado: p.guardado });
    if (!ctrl.innerHTML) pintarControles(datos.niveles);
    pintarResultados();
  }, 150);

  function pintarResultados() {
    const d = datos;
    const dur = d.dias < 1 ? `${fmt(d.dias * 24)} horas` : `${fmt(d.dias, d.dias % 1 ? 1 : 0)} ${d.dias === 1 ? "día" : "días"}`;
    const maxB = 60, mostrados = Math.min(d.bidones, maxB);
    const filas = d.prioridad.dinamica.filas, filasV = Object.fromEntries(d.prioridad.voraz.filas.map((f) => [f.uso, f.dias_cubiertos]));
    const diasPlan = Math.ceil(d.dias);
    pintarActualizacion(res, `<div class="grid">
      ${C.respuesta(`Para <em>${d.personas} ${d.personas === 1 ? "persona" : "personas"}</em> durante <em>${dur}</em> guarda unos <em>${fmt(d.litros_totales)} litros</em>: eso son <em>${d.bidones} bidones de 20 L</em> (o ${fmt(d.metros_cubicos, 2)} m³ en un tanque).`)}
      <article class="card c-5 revelar acento" style="align-items:center;text-align:center">
        <span class="kicker">Tu nivel frente a lo habitual</span>
        <div style="margin-top:14px;width:100%">${C.tanqueVertical(d.pct_habitual)}</div>
        <b style="font:800 40px/1 var(--f-titulo);margin-top:12px" class="num"><span data-k="pct" data-contar="${d.pct_habitual}">0</span>%</b>
        <p style="color:var(--tinta-2);margin-top:8px">${fmt(d.litros_persona_dia)} L de los ~${fmt(d.habitual)} L diarios habituales</p>
      </article>
      <article class="card c-7 revelar" style="--d:.06s">
        <div class="grid" style="gap:14px">
          <div class="c-4 mantener"><div class="kpi-etiqueta">Litros</div><div class="kpi-valor"><span class="num" data-k="l" data-contar="${d.litros_totales}">0</span><small>L</small></div></div>
          <div class="c-4 mantener"><div class="kpi-etiqueta">Bidones de 20 L</div><div class="kpi-valor"><span class="num" data-k="bd" data-contar="${d.bidones}">0</span></div></div>
          <div class="c-4 mantener"><div class="kpi-etiqueta">Al día</div><div class="kpi-valor"><span class="num" data-k="ld" data-contar="${d.litros_diarios}">0</span><small>L</small></div></div>
        </div>
        <div class="bidones" style="margin-top:24px">${Array.from({ length: mostrados }, (_, i) => `<span class="bidon" style="animation-delay:${(i * 0.025).toFixed(3)}s">${C.bidon()}</span>`).join("")}</div>
        ${d.bidones > maxB ? `<p class="fuente-link">Y ${d.bidones - maxB} bidones más.</p>` : ""}
        <p class="fuente-link card-pie">Con ${fmt(d.margen * 100)} % de margen · <a href="${esc(d.fuente_nivel_url)}" target="_blank" rel="noopener">${esc(d.fuente_nivel)}</a></p>
      </article>
    </div>

    <section class="bloque grid">
      <article class="card c-6 revelar"><div class="card-cab"><div><h3 class="card-titulo">¿En qué se usa cada litro?</h3><p class="card-sub">Por persona al día</p></div></div>
        <div class="leyenda"><span><i class="sw" style="background:var(--ac)"></i>Cubierto con tu nivel</span><span><i class="sw" style="background:color-mix(in srgb,var(--ac) 24%,transparent)"></i>Lo que haría falta</span></div>
        <div id="g-reparto"></div></article>
      <article class="card c-6 revelar" style="--d:.06s"><div class="card-cab"><div><h3 class="card-titulo">Ya tengo agua guardada</h3></div></div>
        <div class="rango-cab"><span class="etiqueta">Litros que ya tienes</span><span class="rango-valor num" id="g-val">${fmt(d.guardado)} L</span></div>
        <input type="range" min="0" max="3000" step="20" value="${Math.min(3000, d.guardado)}" id="guardado">
        <div class="kpi-valor" style="margin-top:12px"><span class="num" data-k="alc" data-contar="${d.dias_alcanza}" data-dec="1">0</span><small>días te alcanza</small></div>
        <div id="g-tanque" style="margin-top:12px"></div></article>
    </section>

    <section class="bloque">${C.seccion("Si no alcanza, ¿qué va primero?", `Con ${fmt(d.guardado)} L guardados.`)}
      <div class="tabla-envoltura revelar"><table class="tabla"><thead><tr><th>Uso</th><th>Prioridad</th><th class="der">L por persona</th><th class="der">Días · dinámica</th><th class="der">Días · voraz</th></tr></thead><tbody>
      ${d.usos.map((u) => { const dp = (filas.find((f) => f.uso === u.nombre) || {}).dias_cubiertos || 0, gr = filasV[u.nombre] || 0;
        return `<tr><td><b>${u.icono} ${esc(u.nombre)}</b></td><td><span class="insignia-txt ${u.prioridad === "Esencial" ? "ac" : ""}">${u.prioridad}</span></td><td class="der">${fmt(u.litros, 1)}</td><td class="der"><b>${dp} de ${diasPlan}</b></td><td class="der">${gr} de ${diasPlan}</td></tr>`; }).join("")}
      </tbody></table></div>

    </section>

    <section class="bloque">
      <div class="card acento revelar descarga"><div><span class="kicker">Tu plan, listo para imprimir</span><h3 style="font-size:24px;margin-top:8px">Llévalo en PDF</h3><p style="color:var(--tinta-2);margin-top:6px">Cuánta agua guardar, cómo repartirla y cómo almacenarla, en una hoja.</p></div>
        <button class="btn primario" id="descargar">${icono("descargar")} Descargar PDF</button></div>
      ${C.plegable("Comparar los niveles con su fuente", `<div class="tabla-envoltura"><table class="tabla"><thead><tr><th>Nivel</th><th class="der">L/persona/día</th><th class="der">Tu familia</th><th>Fuente</th></tr></thead><tbody>
      ${d.niveles.map((n) => `<tr ${n.id === d.nivel ? 'style="background:var(--ac-suave)"' : ""}><td><b>${esc(n.nombre)}</b><br><span style="font-size:13px">${esc(n.descripcion)}</span></td><td class="der">${fmt(n.litros_persona_dia)}</td><td class="der"><b>${fmt(n.litros_persona_dia * d.personas * d.dias * (1 + d.margen))} L</b></td><td><a href="${esc(n.fuente_url)}" target="_blank" rel="noopener">${esc(n.fuente)}</a></td></tr>`).join("")}
      </tbody></table></div>`)}
      <a class="card interactiva revelar cruce" href="#/agua/cortes" style="text-decoration:none;margin-top:var(--gap)"><span class="cruce-icono" style="color:var(--ac)">${icono("pin")}</span><div><span class="kicker">Siguiente · Paso 2</span><h3 style="font-size:24px;margin-top:8px">Aprende de los cortes de agua ${icono("flecha")}</h3></div></a>
    </section>`, primera);

    G.barrasH(res.querySelector("#g-reparto"), d.reparto.map((r) => ({ etiqueta: r.uso, icono: r.icono, valor: r.cubierto, fondo: r.necesario, tip: `<b>${esc(r.uso)}</b><br>${fmt(r.cubierto, 1)} de ${fmt(r.necesario, 1)} L (${fmt(r.porcentaje)} %)` })), { formato: (x) => `${fmt(x, 1)} L`, color: "var(--grad)", max: Math.max(...d.reparto.map((r) => r.necesario)) });
    if (d.tanque.length > 1) G.lineas(res.querySelector("#g-tanque"), d.tanque.map((t) => t.dia), [{ nombre: "Agua en el tanque", valores: d.tanque.map((t) => t.litros), color: "var(--ac)", area: true }], { alto: 210, formato: (x) => `${fmt(x)} L`, formatoX: (x) => `día ${fmt(x, 1)}`, ticksX: 5, titulo: "Nivel del tanque" });
    else res.querySelector("#g-tanque").innerHTML = `<p style="color:var(--tinta-3)">Mueve el control para simular tu tanque.</p>`;
    prepararRangos(res); C.animarNiveles(res);
    const g = res.querySelector("#guardado");
    g.addEventListener("input", () => { p.guardado = +g.value; res.querySelector("#g-val").textContent = `${fmt(p.guardado)} L`; guardar(); calcular(); });
    res.querySelector("#descargar").addEventListener("click", (ev) => descargarPdf("/api/agua/plan.pdf", { personas: p.personas, dias: p.dias, nivel: p.nivel, guardado: p.guardado }, "plan_de_agua_wattplan.pdf", ev.currentTarget));
    if (!primera) res.querySelectorAll(".grafico").forEach((x) => { x.classList.add("in"); G.reanimar(x); });
    revelar(res);
    primera = false;
  }
  calcular();
}

// ================================================================== CORTES DE AGUA
export async function cortes(v) {
  const d = await api("/api/agua/cortes");
  const r = d.resumen;
  let ciudad = "Todas";
  v.innerHTML = `
  ${C.cabecera({ kicker: "Agua · Paso 2 de 2", titulo: "Los cortes de agua 2024–2026", texto: "Más de la mitad empezó con un apagón.", paso: 2, total: 2 })}
  <div class="grid">
    ${C.kpi({ k: "e", ic: "gota", etiqueta: "Cortes documentados", valor: r.eventos, nota: "Abril 2024 – noviembre 2026" })}
    ${C.kpi({ k: "c", ic: "pin", etiqueta: "Ciudades", valor: r.ciudades, nota: "De la Sierra y la Costa" })}
    ${C.kpi({ k: "a", ic: "rayo", etiqueta: "Por apagones", valor: r.por_apagon_pct, unidad: "%", nota: `${r.por_causa["Apagón"]} de ${r.eventos} cortes` })}
    ${C.kpi({ k: "y", ic: "calendario", etiqueta: "Cortes en 2026", valor: r.por_anio["2026"] || 0, nota: `${r.por_anio["2024"] || 0} en 2024` })}
  </div>
  <section class="bloque grid">
    <article class="card c-7 revelar"><div class="card-cab"><div><h3 class="card-titulo">Cortes por año y causa</h3></div></div><div id="g-anio"></div></article>
    <article class="card c-5 revelar" style="--d:.06s"><div class="card-cab"><div><h3 class="card-titulo">¿Por qué se cortó?</h3></div></div><div id="g-causa"></div></article>
  </section>
  <section class="bloque">${C.seccion("Línea de tiempo", "", `<div class="fila" id="filtro" style="gap:8px">${["Todas", ...d.ciudades].map((c) => `<button class="toggle-chip" data-c="${esc(c)}" aria-pressed="${c === "Todas"}">${esc(c)}</button>`).join("")}</div>`)}
    <div class="grid" id="eventos"></div></section>`;

  const pintarEventos = () => {
    const lista = d.cortes.filter((e) => ciudad === "Todas" || e.ciudad.split(" y ").includes(ciudad));
    const cont = v.querySelector("#eventos");
    cont.innerHTML = lista.map((e, i) => { const f = fechaPartes(e.fecha); const g = grupoCausa(e.causa);
      return `<article class="evento c-6 revelar" style="--d:${(i % 4) * 0.05}s">
        <div class="evento-fecha"><b>${f.dia}</b><span>${f.mes} ${f.anio}</span></div>
        <div><div class="fila" style="gap:8px"><span class="insignia-txt" style="color:${COLOR_CAUSA[g]};border-color:currentColor">${esc(e.causa)}</span><span class="insignia-txt">${icono("pin")} ${esc(e.ciudad)}</span></div>
          <h3 style="font-size:18px;margin-top:10px">${esc(e.titulo)}</h3><p class="recorte" style="color:var(--tinta-2);font-size:14.5px;margin-top:6px">${esc(e.detalle)}</p>
          ${e.personas_afectadas ? `<p style="margin-top:6px"><b class="num">${fmt(e.personas_afectadas)}</b> <span style="color:var(--tinta-3)">personas afectadas</span></p>` : ""}
          <a class="lt-fuente" href="${esc(e.fuente_url)}" target="_blank" rel="noopener">Ver fuente ${icono("externo")}</a></div>
      </article>`; }).join("");
    hidratarIconos(cont); revelar(cont);
  };
  v.querySelector("#filtro").addEventListener("click", (e) => {
    const b = e.target.closest("[data-c]"); if (!b) return;
    ciudad = b.dataset.c; v.querySelectorAll("#filtro [data-c]").forEach((x) => x.setAttribute("aria-pressed", String(x === b))); pintarEventos();
  });
  pintarEventos();
  G.agrupadas(v.querySelector("#g-anio"), d.matriz.anios.map(String), d.matriz.causas.map((c, j) => ({ nombre: c, color: COLOR_CAUSA[c], valores: d.matriz.valores.map((fila) => fila[j]) })), { alto: 270, titulo: "Cortes por año y causa" });
  G.barrasH(v.querySelector("#g-causa"), Object.entries(r.por_causa).map(([k, n]) => ({ etiqueta: k, valor: n, color: COLOR_CAUSA[grupoCausa(k)] })), { formato: (x) => `${fmt(x)} cortes` });
}
