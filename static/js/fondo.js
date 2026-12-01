// Fondos animados en <canvas>: red eléctrica (Luz) y olas de tanque (Agua).
// Se mezclan suavemente al cambiar de sección y se detienen si se pausa el movimiento.

const lienzo = document.getElementById("fondo");
const ctx = lienzo.getContext("2d");
let W = 0, H = 0, DPR = 1;
let colores = {};
let mezcla = document.documentElement.dataset.dominio === "agua" ? 1 : 0;
let objetivo = mezcla;
let cables = [], pulsos = [], burbujas = [];
let raton = { x: 0.5, y: 0.5, sx: 0.5, sy: 0.5 };
let ultimo = performance.now(), tiempo = 0, corriendo = false, idFrame = 0;

const aleatorio = (a, b) => a + Math.random() * (b - a);
const hexA = (hex, a) => {
  const h = hex.replace("#", "");
  const n = parseInt(h.length === 3 ? h.split("").map((c) => c + c).join("") : h, 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

function leerColores() {
  const s = getComputedStyle(document.documentElement);
  const v = (n) => s.getPropertyValue(n).trim();
  colores = { luz: v("--luz"), luz2: v("--luz-2"), agua: v("--agua"), agua2: v("--agua-2"), oscuro: document.documentElement.dataset.tema === "oscuro" };
}

function medir() {
  DPR = Math.min(window.devicePixelRatio || 1, 1.6);
  W = window.innerWidth; H = window.innerHeight;
  lienzo.width = Math.round(W * DPR); lienzo.height = Math.round(H * DPR);
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  crearRed(); crearBurbujas();
}

// ---------------- Luz: cables en cuadrícula con pulsos de energía ----------------
function crearRed() {
  const paso = W < 760 ? 56 : 72;
  const cols = Math.ceil(W / paso) + 2, filas = Math.ceil(H / paso) + 2;
  const n = Math.round((cols * filas) / 9);
  cables = [];
  for (let i = 0; i < n; i++) {
    let x = Math.floor(aleatorio(-1, cols)) * paso, y = Math.floor(aleatorio(-1, filas)) * paso;
    const puntos = [[x, y]];
    let dir = Math.random() < 0.5 ? 0 : 1;
    const tramos = Math.floor(aleatorio(3, 8));
    for (let k = 0; k < tramos; k++) {
      const largo = Math.floor(aleatorio(1, 4)) * paso * (Math.random() < 0.5 ? -1 : 1);
      if (dir === 0) x += largo; else y += largo;
      puntos.push([x, y]);
      dir = 1 - dir;
    }
    const segs = []; let total = 0;
    for (let k = 1; k < puntos.length; k++) {
      const [ax, ay] = puntos[k - 1], [bx, by] = puntos[k];
      const l = Math.hypot(bx - ax, by - ay); segs.push({ ax, ay, bx, by, l, d0: total }); total += l;
    }
    cables.push({ puntos, segs, total, profundidad: aleatorio(0.4, 1) });
  }
  pulsos = cables.filter(() => Math.random() < 0.55).map((c) => nuevoPulso(c, true));
}
function nuevoPulso(cable, inicial = false) {
  return { cable, d: inicial ? aleatorio(0, cable.total) : -aleatorio(0, 400), v: aleatorio(70, 170), cola: aleatorio(50, 110) };
}
function puntoEn(cable, d) {
  d = Math.max(0, Math.min(cable.total, d));
  for (const s of cable.segs) {
    if (d <= s.d0 + s.l) { const t = s.l ? (d - s.d0) / s.l : 0; return [s.ax + (s.bx - s.ax) * t, s.ay + (s.by - s.ay) * t]; }
  }
  const u = cable.segs[cable.segs.length - 1]; return [u.bx, u.by];
}

function dibujarLuz(alfa, dt) {
  if (alfa <= 0.01) return;
  const { luz, luz2, oscuro } = colores;
  const px = (raton.sx - 0.5) * 18, py = (raton.sy - 0.5) * 18;
  // Auroras
  aurora(W * (0.18 + 0.05 * Math.sin(tiempo * 0.00011)), H * 0.12, Math.max(W, H) * 0.55, hexA(luz, (oscuro ? 0.13 : 0.10) * alfa));
  aurora(W * (0.85 + 0.04 * Math.cos(tiempo * 0.00009)), H * 0.75, Math.max(W, H) * 0.5, hexA(luz2, (oscuro ? 0.08 : 0.06) * alfa));
  // Cables
  ctx.lineWidth = 1;
  for (const c of cables) {
    ctx.strokeStyle = hexA(luz, (oscuro ? 0.075 : 0.10) * alfa * c.profundidad);
    ctx.beginPath();
    c.puntos.forEach(([x, y], i) => (i ? ctx.lineTo(x + px * c.profundidad, y + py * c.profundidad) : ctx.moveTo(x + px * c.profundidad, y + py * c.profundidad)));
    ctx.stroke();
    // Nodos en las esquinas
    ctx.fillStyle = hexA(luz, (oscuro ? 0.22 : 0.25) * alfa * c.profundidad);
    for (const [x, y] of c.puntos) ctx.fillRect(x + px * c.profundidad - 1.5, y + py * c.profundidad - 1.5, 3, 3);
  }
  // Pulsos con estela
  ctx.globalCompositeOperation = oscuro ? "lighter" : "source-over";
  for (const p of pulsos) {
    p.d += p.v * dt;
    if (p.d - p.cola > p.cable.total) Object.assign(p, nuevoPulso(p.cable));
    if (p.d < 0) continue;
    const k = p.cable.profundidad;
    for (let j = 0; j < 14; j++) {
      const d = p.d - (j / 14) * p.cola;
      if (d < 0 || d > p.cable.total) continue;
      const [x, y] = puntoEn(p.cable, d);
      ctx.fillStyle = hexA(j < 2 ? "#FFFFFF" : luz, alfa * (1 - j / 14) * (j < 2 ? 0.7 : 0.55) * k);
      const r = (j < 2 ? 2.2 : 1.8) * (1 - j / 20);
      ctx.beginPath(); ctx.arc(x + px * k, y + py * k, r, 0, Math.PI * 2); ctx.fill();
    }
    if (p.d <= p.cable.total) {
      const [x, y] = puntoEn(p.cable, p.d);
      const g = ctx.createRadialGradient(x + px * k, y + py * k, 0, x + px * k, y + py * k, 16);
      g.addColorStop(0, hexA(luz, 0.35 * alfa * k)); g.addColorStop(1, hexA(luz, 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x + px * k, y + py * k, 16, 0, Math.PI * 2); ctx.fill();
    }
  }
  ctx.globalCompositeOperation = "source-over";
}

// ---------------- Agua: olas en capas y burbujas ----------------
function crearBurbujas() {
  const n = Math.round(W / 34);
  burbujas = Array.from({ length: n }, () => nuevaBurbuja(true));
}
function nuevaBurbuja(inicial = false) {
  return { x: aleatorio(0, W), y: inicial ? aleatorio(H * 0.45, H) : H + 20, r: aleatorio(1.5, 5.5), v: aleatorio(14, 42), fase: aleatorio(0, 6.28), amp: aleatorio(4, 14) };
}
const CAPAS = [
  { base: 0.58, amp: 22, largo: 900, vel: 0.00018, a: 0.05 },
  { base: 0.66, amp: 28, largo: 700, vel: -0.00026, a: 0.07 },
  { base: 0.74, amp: 18, largo: 520, vel: 0.00034, a: 0.09 },
  { base: 0.83, amp: 14, largo: 420, vel: -0.00042, a: 0.12 },
];
function dibujarAgua(alfa, dt) {
  if (alfa <= 0.01) return;
  const { agua, agua2, oscuro } = colores;
  aurora(W * (0.8 + 0.05 * Math.sin(tiempo * 0.0001)), H * 0.1, Math.max(W, H) * 0.55, hexA(agua, (oscuro ? 0.12 : 0.09) * alfa));
  aurora(W * (0.12 + 0.04 * Math.cos(tiempo * 0.00012)), H * 0.55, Math.max(W, H) * 0.5, hexA(agua2, (oscuro ? 0.09 : 0.06) * alfa));
  const py = (raton.sy - 0.5) * 14;
  CAPAS.forEach((c, i) => {
    const y0 = H * c.base + py * (i + 1) * 0.3;
    ctx.beginPath(); ctx.moveTo(0, H);
    for (let x = 0; x <= W + 10; x += 10) {
      const y = y0 + Math.sin((x / c.largo) * 6.283 + tiempo * c.vel * 6.283) * c.amp
        + Math.sin((x / (c.largo * 0.47)) * 6.283 - tiempo * c.vel * 4) * c.amp * 0.35;
      ctx.lineTo(x, y);
    }
    ctx.lineTo(W, H); ctx.closePath();
    const g = ctx.createLinearGradient(0, y0 - c.amp, 0, H);
    g.addColorStop(0, hexA(i % 2 ? agua2 : agua, c.a * alfa * (oscuro ? 1 : 0.9)));
    g.addColorStop(1, hexA(agua2, c.a * 0.4 * alfa));
    ctx.fillStyle = g; ctx.fill();
    // Brillo en la cresta
    ctx.strokeStyle = hexA(agua, (oscuro ? 0.18 : 0.22) * alfa * (i / CAPAS.length + 0.3));
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    for (let x = 0; x <= W + 10; x += 10) {
      const y = y0 + Math.sin((x / c.largo) * 6.283 + tiempo * c.vel * 6.283) * c.amp
        + Math.sin((x / (c.largo * 0.47)) * 6.283 - tiempo * c.vel * 4) * c.amp * 0.35;
      x ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
    ctx.stroke();
  });
  // Burbujas
  ctx.lineWidth = 1.2;
  for (const b of burbujas) {
    b.y -= b.v * dt; b.fase += dt * 1.6;
    if (b.y < H * 0.5 - b.r) Object.assign(b, nuevaBurbuja());
    const desvanecer = Math.min(1, (b.y - H * 0.5) / (H * 0.12));
    const x = b.x + Math.sin(b.fase) * b.amp;
    ctx.strokeStyle = hexA(agua, 0.4 * alfa * desvanecer);
    ctx.fillStyle = hexA(agua, 0.07 * alfa * desvanecer);
    ctx.beginPath(); ctx.arc(x, b.y, b.r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
}

function aurora(x, y, r, color) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, color); g.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

function cuadro(ahora) {
  const dt = Math.min(0.05, (ahora - ultimo) / 1000);
  ultimo = ahora; tiempo += dt * 1000;
  mezcla += (objetivo - mezcla) * Math.min(1, dt * 3.2);
  if (Math.abs(objetivo - mezcla) < 0.002) mezcla = objetivo;
  raton.sx += (raton.x - raton.sx) * Math.min(1, dt * 2);
  raton.sy += (raton.y - raton.sy) * Math.min(1, dt * 2);
  ctx.clearRect(0, 0, W, H);
  dibujarLuz(1 - mezcla, dt);
  dibujarAgua(mezcla, dt);
  if (corriendo) idFrame = requestAnimationFrame(cuadro);
}

function estaAnimando() { return document.documentElement.dataset.movimiento !== "no" && !document.hidden; }

export const fondo = {
  iniciar() {
    leerColores(); medir();
    window.addEventListener("resize", () => { medir(); if (!corriendo) cuadro(performance.now()); });
    window.addEventListener("pointermove", (e) => { raton.x = e.clientX / W; raton.y = e.clientY / H; }, { passive: true });
    document.addEventListener("visibilitychange", () => this.sincronizar());
    this.sincronizar();
  },
  sincronizar() {
    leerColores();
    if (estaAnimando()) {
      if (!corriendo) { corriendo = true; ultimo = performance.now(); idFrame = requestAnimationFrame(cuadro); }
    } else {
      corriendo = false; cancelAnimationFrame(idFrame);
      mezcla = objetivo; cuadro(performance.now());
    }
  },
  dominio(d) { objetivo = d === "agua" ? 1 : 0; this.sincronizar(); },
};
