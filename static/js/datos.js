// Ecuador en datos: lo que encontró el análisis (datos/limpios) y el buscador de cantón.
import { api, icono, fmt, esc, revelar, hidratarIconos, estado, toast } from "./ui.js";
import * as C from "./componentes.js";
import * as G from "./graficos.js";

const NIVEL = { "Crítico (<50 %)": "var(--alerta)", "Bajo (50-75 %)": "#F59E0B", "Medio (75-90 %)": "var(--agua-2)", "Alto (≥90 %)": "var(--agua)" };
const nivelDe = (p) => (p < 50 ? "Crítico (<50 %)" : p < 75 ? "Bajo (50-75 %)" : p < 90 ? "Medio (75-90 %)" : "Alto (≥90 %)");
const corto = (s) => s.split(" (")[0];

export async function ecuador(v) {
  const d = await api("/api/ecuador");
  const k = d.kpis, f = d.flujo;
  const provincias = [...new Set(d.lista_cantones.map((c) => c.provincia))];

  v.innerHTML = `
  ${C.cabecera({ kicker: "Análisis · datos oficiales limpiados con pandas", titulo: "Ecuador en datos", texto: "Qué pasó con la luz y el agua, y dónde golpea más." })}
  <div class="grid">
    ${C.kpi({ k: "h", ic: "rayo", etiqueta: "Horas de corte al día", valor: k.max_horas_dia_2024, unidad: "h", nota: "Máximo de 2024 · BCE" })}
    ${C.kpi({ k: "p", ic: "grafico", etiqueta: "Energía que se pierde", valor: k.perdidas_pct, dec: 1, unidad: "%", nota: "Distribuidoras 2025 · ARCONEL" })}
    ${C.kpi({ k: "s", ic: "gota", etiqueta: "Hogares sin agua por red", valor: k.hogares_sin_red, nota: `${fmt(100 - k.red_publica_pct, 1)} % del país · INEC 2022` })}
    ${C.kpi({ k: "c", ic: "pin", etiqueta: "Cantones en nivel crítico", valor: k.cantones_criticos, nota: `Menos del 50 % con red, de ${k.cantones}` })}
  </div>

  <section class="bloque">${C.seccion("Cómo viajan los datos", "Del archivo que encontró el equipo a la pantalla de tu casa.")}
    <div class="tubo revelar">
      ${[["archivo", f.archivos_crudos, "archivos crudos", "CENACE, ARCONEL, INEC, BCE"], ["chip", f.tablas_limpias, "tablas limpias", "analisis/limpieza.py"], ["grafico", f.figuras, "figuras", "analisis/exploracion.py"], ["codigo", "API", "Flask", "JSON y PDF"], ["casa", "Plan", "para tu hogar", "Luz y agua"]]
        .map(([ic, n, t, s], i) => `<div class="tubo-paso" style="--d:${i * 0.08}s"><span class="kpi-icono">${icono(ic)}</span><b class="num">${esc(n)}</b><span>${t}</span><small>${s}</small></div>`).join('<span class="tubo-flecha" aria-hidden="true"></span>')}
    </div></section>

  <section class="bloque">${C.seccion("Busca tu cantón", "221 cantones del Censo 2022, cruzados con racionamientos de agua y cortes de luz.")}
    <div class="grid">
      <article class="card c-4 revelar"><label class="etiqueta" for="sel-prov">Provincia</label>
        <select class="campo" id="sel-prov" style="margin:8px 0 16px">${provincias.map((p) => `<option>${esc(p)}</option>`).join("")}</select>
        <label class="etiqueta" for="sel-can">Cantón</label><select class="campo" id="sel-can" style="margin-top:8px"></select>
        <p style="color:var(--tinta-3);font-size:13.5px;margin-top:16px">Los días de reserva sugeridos suben donde hay menos red pública o hubo racionamiento en 2024.</p></article>
      <div class="c-8" id="ficha"></div>
    </div></section>

  <section class="bloque grid">
    <article class="card c-7 revelar"><div class="card-cab"><div><h3 class="card-titulo">¿A qué hora se iba la luz?</h3><p class="card-sub">Megavatios desconectados en un día de seguimiento del CENACE (2024)</p></div></div><div id="g-curva"></div>
      <p class="nota-grafico">Más cortes entre las ${d.horas_pico[0]}h y las ${d.horas_pico.at(-1) + 1}h: carga tu batería antes de la tarde.</p></article>
    <article class="card c-5 revelar" style="--d:.06s"><div class="card-cab"><div><h3 class="card-titulo">Horas de corte al día en 2024</h3><p class="card-sub">BCE, Apuntes de Economía 77</p></div></div><div id="g-eventos"></div></article>
  </section>

  <section class="bloque grid">
    <article class="card c-6 revelar"><div class="card-cab"><div><h3 class="card-titulo">Las 12 provincias con menos agua por red</h3><p class="card-sub">% de hogares · INEC Censo 2022 · nacional ${fmt(k.red_publica_pct, 1)} %</p></div></div><div id="g-prov"></div></article>
    <article class="card c-6 revelar" style="--d:.06s"><div class="card-cab"><div><h3 class="card-titulo">Racionamiento de agua en 2024</h3><p class="card-sub">Horas sin agua al mes (de 720) · INEC, GAD municipales</p></div></div><div id="g-racion"></div></article>
  </section>

  <section class="bloque grid">
    <article class="card c-6 revelar"><div class="card-cab"><div><h3 class="card-titulo">Dónde se pierde más energía</h3><p class="card-sub">% de la energía disponible en 2025 · ARCONEL</p></div></div><div id="g-perd"></div></article>
    <article class="card c-6 revelar" style="--d:.06s"><div class="card-cab"><div><h3 class="card-titulo">Dónde hubo más desconexiones en 2025</h3><p class="card-sub">Por mantenimientos · CENACE</p></div></div><div id="g-desc"></div></article>
  </section>

  <section class="bloque grid">
    <article class="card c-12 revelar"><div class="card-cab"><div><h3 class="card-titulo">Programación dinámica contra algoritmo voraz</h3><p class="card-sub">Batería de ${fmt(d.mochila.capacidad_wh)} Wh útiles y un corte de ${d.mochila.horas_corte} horas, con los aparatos del equipo</p></div></div>
      <div class="grid" style="margin-top:6px">${[["Programación dinámica", d.mochila.programacion_dinamica, "ok"], ["Voraz", d.mochila.voraz, ""]].map(([t, m, cl]) => `
        <div class="c-6 mochila-col"><div class="fila" style="justify-content:space-between"><b>${t}</b><span class="insignia-txt ${cl}">${fmt(m.valor)} puntos · ${fmt(m.wh)} Wh</span></div>
        <ul class="lista-chips">${m.aparatos.map((a) => `<li>${esc(a)}</li>`).join("")}</ul></div>`).join("")}</div>
      <p class="nota-grafico">La programación dinámica revisa todas las combinaciones y logra más utilidad con la misma batería.</p></article>
  </section>

  <section class="bloque">${C.plegable(`Ver la bitácora de limpieza (${d.reporte.length} tablas)`, `<div class="tabla-envoltura"><table class="tabla"><thead><tr><th>Tabla limpia</th><th>Desde</th><th>Filas</th><th>Qué se hizo</th></tr></thead><tbody>
    ${d.reporte.map((r) => `<tr><td><b>${esc(r.tabla_limpia)}</b></td><td>${esc(r.archivo_crudo)}</td><td class="num">${fmt(r.filas_entrada)} → ${fmt(r.filas_salida)}</td><td style="font-size:13.5px">${esc(r.acciones).replaceAll(" | ", "<br>")}</td></tr>`).join("")}
    </tbody></table></div>`)}</section>`;

  // ---------------------------------------------------------------- gráficos
  G.lineas(v.querySelector("#g-curva"), d.curva_horaria.map((c) => `${String(c.hora).padStart(2, "0")}h`), [
    { nombre: "Desconectada (real)", valores: d.curva_horaria.map((c) => c.carga_desconectada_mw), color: "var(--luz)", area: true },
    { nombre: "Programada", valores: d.curva_horaria.map((c) => c.programada_pmse_mw), color: "var(--tinta-3)", punteada: true },
  ], { unidad: "MW", ticksX: 8, titulo: "Carga desconectada por hora" });
  G.barrasH(v.querySelector("#g-eventos"), d.eventos_2024.map((e) => ({ etiqueta: new Date(e.fecha + "T12:00").toLocaleDateString("es-EC", { day: "numeric", month: "short" }), valor: e.horas_corte_dia, tip: `<b>${esc(e.fecha)}</b><br>${esc(e.descripcion)}`, color: e.horas_corte_dia >= 10 ? "var(--alerta)" : "var(--luz)" })), { formato: (x) => `${fmt(x)} h`, max: 14 });
  G.barrasH(v.querySelector("#g-prov"), d.provincias.slice(0, 12).map((p) => ({ etiqueta: p.provincia, valor: p.red_pct, color: NIVEL[nivelDe(p.red_pct)], tip: `<b>${esc(p.provincia)}</b><br>${fmt(p.red_pct, 1)} % con red · ${fmt(p.hogares - p.con_red)} hogares sin red<br>${p.criticos} cantones críticos` })), { formato: (x) => `${fmt(x, 0)} %`, max: 100 });
  G.barrasH(v.querySelector("#g-racion"), d.racionamiento.slice(0, 12).map((r) => ({ etiqueta: `${r.canton} · ${r.provincia}`, valor: r.horas_sin_servicio_mes, color: "var(--agua)", tip: `<b>${esc(r.canton)}</b><br>${fmt(r.horas_servicio_dia, 1)} h/día con agua, ${fmt(r.dias_racionamiento_mes, 1)} días al mes<br>${fmt(r.pct_tiempo_con_servicio)} % del tiempo con agua` })), { formato: (x) => `${fmt(x)} h`, max: 720 });
  G.barrasH(v.querySelector("#g-perd"), d.perdidas_2025.slice(0, 8).map((p) => ({ etiqueta: p.empresa, valor: p.pct, color: p.pct >= 20 ? "var(--alerta)" : "var(--luz)" })), { formato: (x) => `${fmt(x, 1)} %` });
  G.barrasH(v.querySelector("#g-desc"), d.desconexion_2025.slice(0, 8).map((p) => ({ etiqueta: p.empresa, valor: p.horas_desconexion, color: "var(--luz)" })), { formato: (x) => `${fmt(x)} h` });

  // ---------------------------------------------------------------- buscador de cantón
  const selP = v.querySelector("#sel-prov"), selC = v.querySelector("#sel-can"), ficha = v.querySelector("#ficha");
  const guardado = estado.get("canton", { provincia: "Manabí", canton: "Manta" });
  const llenarCantones = (prov, elegido) => {
    selC.innerHTML = d.lista_cantones.filter((c) => c.provincia === prov).map((c) => `<option ${c.canton === elegido ? "selected" : ""}>${esc(c.canton)}</option>`).join("");
  };
  const pintarFicha = async () => {
    const c = await api(`/api/ecuador/canton?provincia=${encodeURIComponent(selP.value)}&canton=${encodeURIComponent(selC.value)}`);
    estado.set("canton", { provincia: c.provincia, canton: c.canton });
    const r = c.racionamiento_2024;
    ficha.innerHTML = `<article class="card ficha-canton revelar">
      <div class="fila" style="justify-content:space-between;align-items:flex-start">
        <div><span class="insignia-txt">${icono("pin")} ${esc(c.provincia)} · ${esc(c.region)}</span><h3 style="font-size:28px;margin-top:10px">${esc(c.canton)}</h3>
        <p style="color:var(--tinta-3);margin-top:4px">${fmt(c.total_hogares)} hogares · ${esc(c.empresa_distribuidora)}</p></div>
        <span class="insignia-txt" style="color:${NIVEL[c.nivel_acceso]};border-color:currentColor">Acceso ${esc(c.nivel_acceso.toLowerCase())}</span></div>
      <div class="ficha-datos">
        <div><b class="num">${fmt(c.red_publica_pct, 1)} %</b><span>con agua por red pública</span></div>
        <div><b class="num">${fmt(c.hogares_sin_red)}</b><span>hogares sin red</span></div>
        <div><b class="num">#${c.puesto_nacional}</b><span>de 221 en acceso al agua</span></div>
        <div><b class="num">${r ? fmt(r.pct_tiempo_con_servicio) + " %" : "—"}</b><span>${r ? "del tiempo con agua (racionamiento 2024)" : "sin racionamiento reportado en 2024"}</span></div>
        <div><b class="num">${c.perdidas_empresa_pct != null ? fmt(c.perdidas_empresa_pct, 1) + " %" : "—"}</b><span>energía perdida por su distribuidora</span></div>
        <div><b class="num">${c.horas_desconexion_empresa_2025 != null ? fmt(c.horas_desconexion_empresa_2025) + " h" : "—"}</b><span>desconexiones de su distribuidora (2025)</span></div>
      </div>
      <div class="ficha-pie"><p>Te sugerimos guardar agua para <b>${c.dias_reserva_sugeridos} días</b>.</p>
        <a class="btn primario" href="#/agua/reserva" id="ir-reserva">${icono("gota")} Calcular mi reserva</a></div>
    </article>`;
    hidratarIconos(ficha); revelar(ficha);
    ficha.querySelector("#ir-reserva").addEventListener("click", () => {
      const a = estado.get("agua", {});
      estado.set("agua", { ...a, dias: c.dias_reserva_sugeridos, otra: ![0.5, 1, 3, 7].includes(c.dias_reserva_sugeridos) });
      toast(`Reserva para ${c.dias_reserva_sugeridos} días, como sugiere ${c.canton}`, "gota");
    });
  };
  selP.value = guardado.provincia;
  llenarCantones(selP.value, guardado.canton);
  selP.addEventListener("change", () => { llenarCantones(selP.value); pintarFicha(); });
  selC.addEventListener("change", pintarFicha);
  await pintarFicha();
}
