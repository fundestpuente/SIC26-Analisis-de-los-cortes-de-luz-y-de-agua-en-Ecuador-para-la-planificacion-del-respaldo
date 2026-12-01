// Página del proyecto: equipo, temas del curso, arquitectura, encuesta (solo respuestas reales) y fuentes.
import { api, icono, fmt, esc, revelar, hidratarIconos, toast } from "./ui.js";
import * as C from "./componentes.js";
import * as G from "./graficos.js";

export async function proyecto(v) {
  const d = await api("/api/proyecto");
  v.innerHTML = `
  ${C.cabecera({ kicker: "El proyecto", titulo: "Nuestro equipo", texto: "Samsung Innovation Campus · Módulo de Python" })}
  <div class="equipo-grid">${d.equipo.map((m, i) => `<article class="card miembro interactiva revelar" style="--d:${i * 0.06}s"><span class="avatar">${esc(m.iniciales)}</span><h3>${esc(m.nombre)}</h3></article>`).join("")}</div>

  <section class="bloque grid">
    <article class="card c-7 revelar"><div class="card-cab"><div><h3 class="card-titulo">Los temas del curso, aplicados</h3></div></div>
      <div class="tabla-envoltura"><table class="tabla"><thead><tr><th>Cap.</th><th>Tema</th><th>En WattPlan</th></tr></thead><tbody>
      ${d.temas.map((t) => `<tr><td><span class="insignia-txt ac">${t.capitulo}</span></td><td><b>${esc(t.tema)}</b></td><td>${esc(t.uso)}</td></tr>`).join("")}</tbody></table></div></article>
    <article class="card c-5 revelar" style="--d:.06s"><div class="card-cab"><div><h3 class="card-titulo">Cómo viajan los datos</h3><p class="card-sub">Todo el cálculo ocurre en Python</p></div></div>
      <div class="flujo">
        <div class="flujo-nodo"><span class="kpi-icono">${icono("datos")}</span><div><b>Datos oficiales</b><span>10 archivos CSV con su fuente</span></div></div><div class="flujo-conector"></div>
        <div class="flujo-nodo"><span class="kpi-icono">${icono("chip")}</span><div><b>wattplan_core</b><span>Clases, algoritmos y pandas</span></div></div><div class="flujo-conector"></div>
        <div class="flujo-nodo"><span class="kpi-icono">${icono("codigo")}</span><div><b>API con Flask</b><span>Respuestas en JSON y PDF</span></div></div><div class="flujo-conector"></div>
        <div class="flujo-nodo"><span class="kpi-icono">${icono("web")}</span><div><b>Tu navegador</b><span>Solo dibuja los resultados</span></div></div>
      </div></article>
  </section>

  <section class="bloque">${C.seccion("Encuesta a hogares", "Solo respuestas reales de Google Forms.", `<a class="btn chico fantasma" href="/api/encuesta/plantilla.csv">${icono("descargar")} Plantilla CSV</a>`)}
    <div id="encuesta"></div></section>

  <section class="bloque">${C.plegable(`Ver las ${d.fuentes.length} fuentes de la aplicación`, `<div class="tabla-envoltura"><table class="tabla"><thead><tr><th>Sección</th><th>Dato</th><th>Enlace</th></tr></thead><tbody>
    ${d.fuentes.map((f) => `<tr><td><span class="insignia-txt" style="color:var(--${f.seccion === "Agua" ? "agua" : "luz"})">${f.seccion}</span></td><td>${esc(f.dato)}</td><td><a href="${esc(f.url)}" target="_blank" rel="noopener">Abrir ${icono("externo")}</a></td></tr>`).join("")}
    </tbody></table></div>`)}</section>`;

  const cont = v.querySelector("#encuesta");
  const zonaSubir = (clase = "c-12") => `<label class="subir ${clase} revelar" id="subir">${icono("subir")}<b>Sube las respuestas (CSV)</b><span style="font-size:13.5px">Exportadas de Google Forms</span><input type="file" accept=".csv" hidden id="archivo"></label>`;

  const pintar = (e) => {
    if (!e.hay_datos) {
      cont.innerHTML = `<div class="grid"><div class="card vacio c-8 revelar"><span class="paso-icono">${icono("encuesta")}</span><h3>Aún no hay respuestas</h3>
        <p style="margin:10px auto 0;max-width:440px">Cuando la encuesta esté cerrada, sube el CSV aquí o guárdalo como <b>datos/app/encuesta_respuestas.csv</b>.</p></div>${zonaSubir("c-4")}</div>`;
    } else {
      const s = e.resumen;
      const bloques = [["aparato_prioritario", "Lo más difícil de apagar"], ["tipo_respaldo", "Respaldo que tienen"], ["presupuesto", "Cuánto invertirían"]].filter(([k]) => e.conteos[k]);
      cont.innerHTML = `<div class="grid">
        ${C.kpi({ k: "r", ic: "encuesta", etiqueta: "Respuestas", valor: s.respuestas })}
        ${C.kpi({ k: "cr", ic: "bateria", etiqueta: "Tienen respaldo", valor: s.pct_con_respaldo ?? 0, unidad: "%" })}
        ${C.kpi({ k: "pp", ic: "dinero", etiqueta: "Pérdida promedio", valor: s.perdida_promedio ?? 0, prefijo: "$" })}
        ${C.kpi({ k: "u", ic: "objetivo", etiqueta: "Utilidad (1 a 5)", valor: s.utilidad_promedio ?? 0, dec: 1 })}
        ${bloques.map(([k, t]) => `<article class="card c-4 revelar"><h3 class="card-titulo" style="margin-bottom:16px">${t}</h3><div data-g="${k}"></div></article>`).join("")}
        ${zonaSubir()}</div>`;
      bloques.forEach(([k]) => G.barrasH(cont.querySelector(`[data-g="${k}"]`), e.conteos[k].map((x) => ({ etiqueta: x.etiqueta, valor: x.valor })), { formato: (x) => fmt(x), color: "var(--grad)" }));
    }
    hidratarIconos(cont); revelar(cont);
    const zona = cont.querySelector("#subir"), inp = cont.querySelector("#archivo");
    inp.addEventListener("change", () => inp.files[0] && subir(inp.files[0]));
    ["dragenter", "dragover"].forEach((t) => zona.addEventListener(t, (ev) => { ev.preventDefault(); zona.classList.add("sobre"); }));
    ["dragleave", "drop"].forEach((t) => zona.addEventListener(t, (ev) => { ev.preventDefault(); zona.classList.remove("sobre"); }));
    zona.addEventListener("drop", (ev) => ev.dataTransfer.files[0] && subir(ev.dataTransfer.files[0]));
  };
  const subir = async (archivo) => {
    try {
      const fd = new FormData(); fd.append("archivo", archivo);
      const e = await api("/api/encuesta", fd, { usarCache: false });
      pintar(e);
      toast(e.faltan?.length ? `Faltan ${e.faltan.length} preguntas en el archivo` : "Respuestas analizadas con pandas", e.faltan?.length ? "alerta" : "check");
    } catch (err) { toast(err.message, "alerta"); }
  };
  pintar(await api("/api/encuesta", new FormData(), { usarCache: false }));
}
