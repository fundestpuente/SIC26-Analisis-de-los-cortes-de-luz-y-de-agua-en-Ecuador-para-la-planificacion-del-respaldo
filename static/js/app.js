// WattPlan · enrutador, barra superior, tema, movimiento y recorrido guiado.
import { estado, hidratarIconos, revelar, icono, svgIcono, moverPulgares, toast, esc } from "./ui.js";
import { fondo } from "./fondo.js";
import { esqueleto } from "./componentes.js";
import * as luz from "./luz.js";
import * as agua from "./agua.js";
import { proyecto } from "./proyecto.js";
import { ecuador } from "./datos.js";

const raiz = document.documentElement;
const vista = document.getElementById("vista");
const subnav = document.getElementById("subnav");

const RUTAS = {
  "/luz": { dominio: "luz", fn: luz.inicio, titulo: "Luz" },
  "/luz/hogar": { dominio: "luz", fn: luz.hogar, titulo: "Tu hogar" },
  "/luz/plan": { dominio: "luz", fn: luz.plan, titulo: "Tu plan para el corte" },
  "/luz/cortes": { dominio: "luz", fn: luz.cortes, titulo: "Cortes de luz" },
  "/agua": { dominio: "agua", fn: agua.inicio, titulo: "Agua" },
  "/agua/reserva": { dominio: "agua", fn: agua.reserva, titulo: "Tu reserva de agua" },
  "/agua/cortes": { dominio: "agua", fn: agua.cortes, titulo: "Cortes de agua" },
  "/ecuador": { dominio: null, fn: ecuador, titulo: "Ecuador en datos" },
  "/proyecto": { dominio: null, fn: proyecto, titulo: "El proyecto" },
};
const MENU = {
  luz: [["/luz", "Inicio"], ["/luz/hogar", "Tu hogar", 1], ["/luz/plan", "Tu plan", 2], ["/luz/cortes", "Los cortes", 3]],
  agua: [["/agua", "Inicio"], ["/agua/reserva", "Tu reserva", 1], ["/agua/cortes", "Los cortes", 2]],
};
const EQUIVALE = { "/luz": "/agua", "/agua": "/luz", "/luz/hogar": "/agua/reserva", "/luz/plan": "/agua/reserva", "/agua/reserva": "/luz/hogar", "/luz/cortes": "/agua/cortes", "/agua/cortes": "/luz/cortes" };
const SUB = { luz: "Luz · prepárate para el apagón", agua: "Agua · prepárate para el corte" };

// ---------------------------------------------------------------- dominio, tema y movimiento
function ponerDominio(d) {
  if (raiz.dataset.dominio === d && document.querySelector(".interruptor-op[aria-selected='true']")?.dataset.ir === d) return;
  raiz.dataset.dominio = d;
  estado.set("dominio", d);
  document.querySelectorAll(".interruptor-op").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.ir === d)));
  document.getElementById("marca-sub").textContent = SUB[d];
  fondo.dominio(d);
}
function ponerTema(t) {
  raiz.dataset.tema = t; estado.set("tema", t);
  const b = document.getElementById("btn-tema");
  b.innerHTML = icono(t === "oscuro" ? "sol" : "luna");
  b.title = t === "oscuro" ? "Cambiar a modo claro" : "Cambiar a modo oscuro";
  document.querySelector('meta[name="theme-color"]').content = t === "oscuro" ? "#0A0F1E" : "#F3F6FB";
  fondo.sincronizar();
}
function ponerMovimiento(m) {
  raiz.dataset.movimiento = m; estado.set("movimiento", m);
  const b = document.getElementById("btn-movimiento");
  b.innerHTML = icono(m === "si" ? "pausa" : "play");
  b.title = m === "si" ? "Pausar animaciones" : "Reanudar animaciones";
  b.setAttribute("aria-pressed", String(m === "no"));
  fondo.sincronizar();
}

// ---------------------------------------------------------------- subnavegación
function pintarSubnav(ruta, d) {
  const items = MENU[d];
  subnav.innerHTML = items.map(([href, t, n]) => `<a href="#${href}" class="${href === ruta ? "activo" : ""}">${n ? `<span class="paso-n">${n}</span>` : icono(d === "luz" ? "rayo" : "gota")}${t}</a>`).join("")
    + `<span class="sep"></span><a href="#/ecuador" class="${ruta === "/ecuador" ? "activo" : ""}">${icono("datos")}Ecuador en datos</a><a href="#/proyecto" class="${ruta === "/proyecto" ? "activo" : ""}">${icono("usuarios")}Proyecto</a><span class="subnav-ind"></span>`;
  requestAnimationFrame(moverIndicador);
}
function moverIndicador() {
  const a = subnav.querySelector("a.activo"), ind = subnav.querySelector(".subnav-ind");
  if (!a || !ind) return;
  ind.style.left = `${a.offsetLeft + 14}px`; ind.style.width = `${a.offsetWidth - 28}px`;
  if (subnav.scrollWidth > subnav.clientWidth) a.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
}
window.addEventListener("resize", () => { moverIndicador(); moverPulgares(); });

// ---------------------------------------------------------------- enrutador
let actual = null, turno = 0;
async function navegar() {
  let ruta = (location.hash || "").replace(/^#/, "") || "/";
  if (ruta === "/") ruta = `/${estado.get("dominio", raiz.dataset.dominio || "luz")}`;
  const r = RUTAS[ruta] || RUTAS["/luz"];
  if (!RUTAS[ruta]) ruta = "/luz";
  const d = r.dominio || raiz.dataset.dominio || "luz";
  ponerDominio(d);
  pintarSubnav(ruta, d);
  document.title = `${r.titulo} · WattPlan`;
  const mio = ++turno;
  if (actual) { vista.classList.add("saliendo"); await new Promise((ok) => setTimeout(ok, 160)); }
  if (mio !== turno) return;
  vista.classList.remove("saliendo");
  vista.innerHTML = esqueleto();
  window.scrollTo({ top: 0, behavior: actual ? "instant" : "auto" });
  actual = ruta;
  try {
    await r.fn(vista);
    if (mio !== turno) return;
    hidratarIconos(vista); revelar(vista);
    requestAnimationFrame(() => moverPulgares(vista));
  } catch (err) {
    console.error(err);
    vista.innerHTML = `<div class="card vacio"><span class="paso-icono">${icono("alerta")}</span><h3>No pudimos cargar esta página</h3><p style="margin-top:10px">¿Está corriendo el servidor de Python? Ejecuta <b>python app.py</b> y recarga.</p></div>`;
  }
  if (!estado.get("tour") && ruta === "/luz") setTimeout(() => tour.abrir(), 900);
}
window.addEventListener("hashchange", navegar);

// ---------------------------------------------------------------- recorrido guiado
const PASOS = [
  { sel: null, titulo: "Bienvenido a WattPlan", texto: "Una app hecha en Python para preparar tu casa ante los cortes de luz y de agua. Te mostramos cómo funciona en 4 pasos." },
  { sel: ".interruptor", titulo: "Luz o Agua", texto: "Cambia de sección aquí. Cambian los colores, el fondo animado y las herramientas." },
  { sel: "#subnav", titulo: "Pasos cortos", texto: "Cada sección se recorre en pocos pasos. Puedes saltar a cualquiera cuando quieras." },
  { sel: ".heroe-cta .btn.primario", titulo: "Empieza aquí", texto: "Registra tu casa y en menos de 5 minutos tendrás tu plan, con datos oficiales de Ecuador." },
  { sel: ".acciones", titulo: "A tu gusto", texto: "Modo claro u oscuro, pausar animaciones, repetir este recorrido o pantalla completa para presentar." },
];
const tour = {
  i: 0,
  abrir() { this.i = 0; document.getElementById("tour").hidden = false; this.pintar(); },
  cerrar() { document.getElementById("tour").hidden = true; estado.set("tour", true); },
  pintar() {
    const p = PASOS[this.i], hueco = document.getElementById("tour-hueco"), caja = document.getElementById("tour-caja");
    const el = p.sel && document.querySelector(p.sel);
    caja.innerHTML = `<span class="kicker">Paso ${this.i + 1} de ${PASOS.length}</span><h3 id="tour-titulo">${esc(p.titulo)}</h3><p>${esc(p.texto)}</p>
      <div class="tour-pie"><div class="tour-puntos">${PASOS.map((_, k) => `<span class="${k === this.i ? "on" : ""}"></span>`).join("")}</div>
      <div class="fila" style="gap:8px"><button class="btn chico fantasma" data-t="saltar">${this.i ? "Atrás" : "Saltar"}</button><button class="btn chico primario" data-t="sig">${this.i === PASOS.length - 1 ? "¡Empezar!" : "Siguiente"} ${icono("flecha")}</button></div></div>`;
    if (el) {
      const r = el.getBoundingClientRect(), pad = 8;
      Object.assign(hueco.style, { left: `${r.left - pad}px`, top: `${r.top - pad}px`, width: `${r.width + pad * 2}px`, height: `${r.height + pad * 2}px`, opacity: 1 });
      const cw = caja.offsetWidth || 380;
      const abajo = r.bottom + 20 + 220 < window.innerHeight;
      caja.style.left = `${Math.min(window.innerWidth - cw - 16, Math.max(16, r.left + r.width / 2 - cw / 2))}px`;
      caja.style.top = `${abajo ? r.bottom + 20 : Math.max(16, r.top - 20 - caja.offsetHeight)}px`;
    } else {
      Object.assign(hueco.style, { left: "50%", top: "50%", width: "0px", height: "0px", opacity: 1 });
      caja.style.left = `${(window.innerWidth - (caja.offsetWidth || 380)) / 2}px`;
      caja.style.top = `${window.innerHeight / 2 - (caja.offsetHeight || 200) / 2}px`;
    }
    caja.querySelector("[data-t='sig']").focus({ preventScroll: true });
  },
};
document.getElementById("tour").addEventListener("click", (e) => {
  const b = e.target.closest("[data-t]"); if (!b) return;
  if (b.dataset.t === "sig") { if (tour.i === PASOS.length - 1) { tour.cerrar(); location.hash = raiz.dataset.dominio === "agua" ? "#/agua/reserva" : "#/luz/hogar"; } else { tour.i++; tour.pintar(); } }
  else if (tour.i === 0) tour.cerrar(); else { tour.i--; tour.pintar(); }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !document.getElementById("tour").hidden) tour.cerrar(); });
window.addEventListener("resize", () => { if (!document.getElementById("tour").hidden) tour.pintar(); });

// ---------------------------------------------------------------- arranque
document.querySelectorAll(".interruptor-op").forEach((b) => b.addEventListener("click", () => {
  const d = b.dataset.ir;
  if (d === raiz.dataset.dominio && actual !== "/proyecto") return;
  const destino = actual === "/proyecto" ? "/proyecto" : EQUIVALE[actual] || `/${d}`;
  if (actual === "/proyecto") { ponerDominio(d); pintarSubnav("/proyecto", d); return; }
  location.hash = `#${destino.startsWith(`/${d}`) ? destino : `/${d}`}`;
}));
document.getElementById("btn-tema").addEventListener("click", () => ponerTema(raiz.dataset.tema === "oscuro" ? "claro" : "oscuro"));
document.getElementById("btn-movimiento").addEventListener("click", () => {
  const m = raiz.dataset.movimiento === "no" ? "si" : "no"; ponerMovimiento(m);
  toast(m === "si" ? "Animaciones activadas" : "Animaciones en pausa", m === "si" ? "play" : "pausa");
});
document.getElementById("btn-tour").addEventListener("click", () => { if (!location.hash.match(/^#\/(luz|agua)$/)) location.hash = `#/${raiz.dataset.dominio}`; setTimeout(() => tour.abrir(), 500); });
document.getElementById("btn-presentar").addEventListener("click", () => {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.();
});
document.addEventListener("fullscreenchange", () => {
  const b = document.getElementById("btn-presentar"); b.setAttribute("aria-pressed", String(!!document.fullscreenElement));
});
document.addEventListener("click", (e) => {
  const a = e.target.closest("a[data-cambia]"); if (a) ponerDominio(a.dataset.cambia);
});

hidratarIconos();
fondo.iniciar();
ponerTema(raiz.dataset.tema || "oscuro");
ponerMovimiento(raiz.dataset.movimiento || "si");
navegar();
