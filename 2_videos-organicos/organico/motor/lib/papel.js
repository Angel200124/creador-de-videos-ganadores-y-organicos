// Papel, trazos que se dibujan solos, surcos y lápices para las escenas de escribir y dibujar.
import { lienzo, azar, lim, mezcla } from './nucleo.js';
/** Hoja con fibra y sombra suave. */
export function hoja(w, h, { base = [250, 246, 236], renglon = 0, semilla = 3 } = {}) {
  const c = lienzo(w, h), x = c.getContext('2d'), r = azar(semilla), d = x.createImageData(w, h); const g = new Float32Array((w >> 2) * (h >> 2)); for (let i = 0; i < g.length; i++) g[i] = r();
  for (let i = 0, p = 0; p < w * h; p++, i += 4) { const X = p % w, Y = (p / w) | 0, m = g[((Y >> 2) % (h >> 2)) * (w >> 2) + ((X >> 2) % (w >> 2))], n = (r() - .5) * 9 + (m - .5) * 7; d.data[i] = base[0] + n; d.data[i + 1] = base[1] + n; d.data[i + 2] = base[2] + n; d.data[i + 3] = 255; }
  x.putImageData(d, 0, 0); if (renglon) { x.strokeStyle = 'rgba(90,150,210,.32)'; x.lineWidth = 3; for (let y = renglon; y < h; y += renglon) { x.beginPath(); x.moveTo(0, y); x.lineTo(w, y); x.stroke(); } } return c;
}
/** De puntos sueltos a curva suave con longitudes. trazos = [[[x,y],...], ...] ; recto:true = líneas rectas. */
export function trazar(trazos, recto = false) {
  const T = trazos.map(P => { const o = []; if (recto || P.length < 3) { for (let i = 0; i < P.length - 1; i++) for (let k = 0; k < 24; k++) o.push([mezcla(P[i][0], P[i + 1][0], k / 24), mezcla(P[i][1], P[i + 1][1], k / 24)]); }
    else { const cer = P[0][0] === P.at(-1)[0] && P[0][1] === P.at(-1)[1], g = i => cer ? P[(i + P.length - 1) % (P.length - 1)] : P[lim(i, 0, P.length - 1)]; for (let i = 0; i < P.length - 1; i++) for (let k = 0; k < 16; k++) { const t = k / 16, [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)]; o.push([0, 1].map(q => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t))); } }
    o.push(P.at(-1)); let s = 0; const L = o.map((p, i) => i ? s += Math.hypot(p[0] - o[i - 1][0], p[1] - o[i - 1][1]) : 0); return { p: o, L, s }; });
  return { T, total: T.reduce((a, t) => a + t.s, 0) };
}
/** Dibuja la fracción k y devuelve la punta [x,y]. */
export function pinta(x, D, k, { color = '#2B3FA8', ancho = 16, alfa = 1, guion, temblor = 0, desde = 0 } = {}) {
  let q = lim(k) * D.total, punta = D.T[0].p[0]; const ini = desde * D.total; let ac = 0; x.save(); x.globalAlpha *= alfa; x.strokeStyle = color; x.lineWidth = ancho; x.lineCap = x.lineJoin = 'round'; if (guion) x.setLineDash(guion);
  for (const t of D.T) { if (q <= 0) break; x.beginPath(); let on = false; for (let i = 0; i < t.p.length; i++) { if (t.L[i] > q) break; if (ac + t.L[i] < ini) continue; const e = temblor ? [Math.sin(i * 1.9 + t.s) * temblor, Math.cos(i * 1.3) * temblor] : [0, 0]; punta = t.p[i]; on ? x.lineTo(punta[0] + e[0], punta[1] + e[1]) : x.moveTo(punta[0] + e[0], punta[1] + e[1]); on = true; } x.stroke(); q -= t.s; ac += t.s; }
  x.restore(); return punta;
}
/** Canal hundido en el papel, con luz desde `ang`. */
export function surco(x, D, ancho, ang = -2.3, f = 1) {
  const c = Math.cos(ang), s = Math.sin(ang), o = ancho * .13; x.save();
  x.translate(-c * o, -s * o); pinta(x, D, 1, { color: `rgba(255,255,255,${.95 * f})`, ancho }); x.translate(c * o * 2, s * o * 2); pinta(x, D, 1, { color: `rgba(96,84,70,${.5 * f})`, ancho }); x.translate(-c * o, -s * o); pinta(x, D, 1, { color: '#ECE7DC', ancho: ancho * .86 }); x.restore();
}
/** Lápiz o esfero con la punta en (X,Y). */
export function lapiz(x, X, Y, { ang = -.95, e = 1, cuerpo = ['#F7B52B', '#FFD468', '#D98A12'], punta = '#3A3A44', madera = '#F0CFA0', agarre } = {}) {
  x.save(); x.translate(X, Y); x.rotate(ang); x.scale(e, e);
  x.save(); x.filter = 'blur(16px)'; x.fillStyle = 'rgba(40,28,14,.34)'; x.rotate(.16); x.beginPath(); x.roundRect(30, 2, 900, 62, 26); x.fill(); x.restore();
  const tubo = (a, b, r, [m, l, o]) => { const g = x.createLinearGradient(0, -r, 0, r); g.addColorStop(0, m); g.addColorStop(.28, l); g.addColorStop(.6, m); g.addColorStop(1, o); x.fillStyle = g; x.beginPath(); x.roundRect(a, -r, b - a, r * 2, 6); x.fill(); };
  tubo(108, 1100, 40, cuerpo); x.fillStyle = madera; x.beginPath(); x.moveTo(22, -8); x.lineTo(112, -40); x.quadraticCurveTo(122, -20, 112, -13); x.quadraticCurveTo(124, 0, 112, 13); x.quadraticCurveTo(122, 24, 112, 40); x.lineTo(22, 8); x.fill();
  x.fillStyle = punta; x.beginPath(); x.moveTo(0, 0); x.lineTo(36, -13); x.lineTo(36, 13); x.fill(); if (agarre) { tubo(150, 330, 56, agarre); tubo(190, 214, 64, agarre); tubo(262, 286, 64, agarre); } x.restore();
}
