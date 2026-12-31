// «No le diga / Mejor dígale». Formato aprendido del reel de Karla Zorola (4 M de vistas): respuestas tapadas que se destapan una a una.
// Estética de cuento de noche: foto arriba, tablero índigo abajo, stickers coral y menta que se despegan.
import { foto, clip, linea, golpe, agrupar, subtitulos, marca, redondo, resorte, paso, mezcla, lim, saleFuerte, suave, W, H } from '../lib/real.js';

const ALTO = 1010, CORAL = '#FF5A5F', MENTA = '#2FD6A3', NOCHE = '#1A1445', CREMA = '#FFF6E3';
const FILAS = [['«Ya duérmete»', '¿Cuento corto|o cuento largo?'], ['«Apaga eso ya»', 'Un dibujo más,|y apagamos'], ['«Tómate esto»', 'Ya toca su gomita|de la noche'], ['«Luego lo busco»', 'Guárdelo ahora']];
const Y0 = 1136, PASO = 128, ALTO_FILA = 116, COL = [[48, 400], [462, 570]];

/** sticker que tapa la respuesta: se despega girando cuando toca */
function tapa(x, X, Y, w, color, u, t, i) {
  if (u >= 1) return;
  const k = saleFuerte(u), late = 1 + .012 * Math.sin(t * 5 + i * 1.7);
  x.save(); x.translate(X + w / 2 + k * w * .55, Y + ALTO_FILA / 2 - k * 150); x.rotate(k * .5); x.scale(late * (1 - k * .25), late * (1 - k * .25)); x.globalAlpha = 1 - k * k;
  x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 10 + 30 * k; x.shadowOffsetY = 4 + 16 * k; x.fillStyle = color; redondo(x, -w / 2, -ALTO_FILA / 2, w, ALTO_FILA, 24); x.fill(); x.shadowColor = 'transparent';
  x.save(); x.clip(); x.fillStyle = 'rgba(255,255,255,.13)'; for (let q = -w; q < w; q += 62) { x.beginPath(); x.moveTo(q, 60); x.lineTo(q + 28, 60); x.lineTo(q + 88, -60); x.lineTo(q + 60, -60); x.fill(); } x.restore();
  x.fillStyle = '#fff'; x.font = '900 66px Gabarito'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('?', 0, 4); x.restore();
}

function texto(x, s, X, Y, w, tam, color, peso) {
  const r = s.split('|'); x.fillStyle = color; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `${peso} ${tam}px Gabarito`;
  r.forEach((q, i) => x.fillText(q, X + w / 2, Y + ALTO_FILA / 2 + 3 + (i - (r.length - 1) / 2) * tam * 1.02));
}

export async function crear(E) {
  const [salto, dibujo, juntas, frasco, portada] = await Promise.all(['salto-cama', 'dibujo', 'mama-hija', 'frasco', 'portada-v'].map(n => foto(n)));
  const caen = clip('caen', 96), S = agrupar(E.tiempos, { tam: 66, peso: 800, ancho: 900 }), { L, F, T } = E;
  const f = (img, o) => (x, u) => { x.fillStyle = NOCHE; x.fillRect(0, 0, W, H); img.pinta(x, { h: ALTO, w: W, ...o(u) }); };
  const video = (c, s0, o) => (x, u) => { x.fillStyle = NOCHE; x.fillRect(0, 0, W, H); x.save(); x.beginPath(); x.rect(0, 0, W, ALTO); x.clip(); x.translate(0, (ALTO - H) / 2); c.pinta(x, s0 + u, o(u)); x.restore(); };
  const corto = T('corto') - .1, largo = T('cuento', 2) - .1, sin = T('sin') - .1, etq = T('etiqueta') - .3, calma = T('calma') - .45, fin = L(10) - .12;
  const ini = L(1) - .12, tNada = T('nada') - .28, veces = Array.from({ length: 10 }, (_, i) => .1 + i * ((tNada - .35) / 10));
  const GLOBOS = [[330, 420, 86, -.06], [760, 560, 74, .07], [300, 720, 80, .05], [770, 860, 88, -.05], [340, 1010, 76, -.08], [740, 1150, 82, .06], [310, 1290, 86, .04], [780, 330, 70, .1], [540, 660, 104, -.04], [540, 960, 124, .03]];
  /** Los diez «¡Ya duérmete!» que se amontonan y se caen sin efecto. */
  function gritos(x, t) {
    const cae = Math.max(0, t - tNada); GLOBOS.forEach(([X, Y, tam, gi], i) => { const k = Math.min(1.12, resorte(t, veces[i], 3.8, .45)); if (t < veces[i] || k <= 0) return; const d = Math.max(0, cae - (i % 4) * .04); x.save(); x.translate(X + (i % 2 ? 60 : -60) * d, Y + 2600 * d * d); x.rotate(gi + (i % 2 ? 1 : -1) * d * 1.4); x.scale(k, k); x.font = `900 ${tam}px Gabarito`; const w = x.measureText('¡Ya duérmete!').width + 60, h = tam * 1.55; x.shadowColor = 'rgba(20,10,50,.45)'; x.shadowBlur = 26; x.shadowOffsetY = 12; x.fillStyle = i === 9 ? CORAL : '#fff'; x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, h * .42); x.moveTo(-w * .22, h * .45); x.lineTo(-w * .3, h * .95); x.lineTo(-w * .04, h * .45); x.fill(); x.shadowColor = 'transparent'; x.fillStyle = i === 9 ? '#fff' : NOCHE; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('¡Ya duérmete!', 0, 4); x.restore(); });
    const n = veces.filter((v) => t >= v).length, kc = 1 + .16 * Math.max(0, 1 - (t - veces[Math.max(0, n - 1)]) / .12); x.save(); x.translate(900, 215); x.scale(kc, kc); x.fillStyle = CORAL; x.beginPath(); x.arc(0, 0, 96, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 9; x.stroke(); x.fillStyle = '#fff'; x.font = '900 84px Gabarito'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('×' + Math.max(1, n), 0, 6); x.restore();
    subtitulos(x, S, t, { estilo: 'borde', linea: NOCHE, activo: '#FFD23F', y: 1480, oculta: l => l !== 0 });
  }
  const ed = linea([
    { a: 0, dibuja: (x, u, t) => { const j = Math.abs(Math.sin(t * 6.4)), [a, b] = golpe(t % .19, 5, .18); salto.pinta(x, { cx: .42 + a / 5000, cy: .36 + .035 * j + b / 5000, z: 1.28 + u * .06, dol: .05 * u }); } },
    { a: ini, entra: 'flash', dibuja: f(salto, u => ({ cx: .4, cy: .29, z: 1.75 + u * .16, px: -.02 + u * .025, dol: .04 + .03 * u })) },
    { a: L(2) - .12, entra: 'zoom', dibuja: f(salto, u => ({ cx: .43, cy: .82, z: 2.0 + u * .2, px: .02 - u * .02, dol: .04 * u })) },
    { a: largo, dibuja: f(salto, u => ({ cx: .67, cy: .42, z: 1.95 + u * .14, px: -.02 + u * .02, dol: .05 * u })) },
    { a: L(3) - .12, entra: 'barrido', dibuja: f(juntas, u => ({ cx: .38, cy: .42, z: 1.5 + u * .12, px: -.02 + u * .025, dol: .05 * u })) },
    { a: L(4) - .12, entra: 'barrido', dibuja: f(dibujo, u => ({ cx: .4, cy: .42, z: 1.3 + u * .14, px: .02 - u * .02, dol: .05 * u, luz: .82, tin: [.86, .9, 1.12] })) },
    { a: L(5) - .12, entra: 'zoom', dibuja: f(dibujo, u => ({ cx: .5, cy: .68, z: 1.8 + u * .16, px: -.02 + u * .02, dol: .04 * u, luz: .9, tin: [.92, .95, 1.06] })) },
    { a: L(6) - .12, entra: 'barrido', dibuja: f(juntas, u => ({ cx: .42, cy: .56, z: 2.5 + u * .2, px: -.015 + u * .02, dol: .04 * u })) },
    { a: L(7) - .12, entra: 'zoom', dibuja: f(juntas, u => ({ cx: mezcla(.62, .82, suave(lim(u / 1.6))), cy: .52, z: 1.9 + u * .22, px: .02 - u * .02, dol: .05 * u })) },
    { a: L(8) - .12, entra: 'barrido', dibuja: f(portada, u => ({ cx: .5, cy: .68, z: 1.12 + u * .12, px: -.02 + u * .025, dol: .06 * u })) },
    { a: sin, entra: 'zoom', dibuja: f(frasco, u => ({ cx: .5, cy: .7, z: 2.3 + u * .16, px: -.012 + u * .016, dol: .04 * u })) },
    { a: sin + .85, dibuja: video(caen, .3, u => ({ z: 1.05 + u * .1 })) },
    { a: etq, entra: 'zoom', dibuja: f(frasco, u => ({ cx: .5, cy: .5, z: 1.35 + u * .12, px: .015 - u * .02, dol: .05 * u })) },
    { a: calma, entra: 'zoom', dibuja: f(frasco, u => ({ cx: .47, cy: .43, z: 2.1 + u * .1, px: -.01 + u * .012, dol: .04 * u, con: 1.07 })) },
    { a: L(9) - .12, entra: 'barrido', dibuja: f(salto, u => ({ cx: .68, cy: .4, z: 1.9 + u * .16, px: .02 - u * .02, dol: .04 * u })) },
    { a: fin, entra: 'flash', dibuja: f(juntas, u => ({ cx: .55, cy: .45, z: 1.06 + u * .05, px: -.02 + u * .02, dol: .06 * u })) },
  ]);
  // cuándo se destapa cada celda: la mala y la buena, justo con la palabra
  const abre = [[T('duérmete') - .12, corto], [T('apaga') - .1, T('dibujo') - .15], [T('Tómate') - .1, T('gomita') - .3], [T('luego') - .1, T('guárdelo') - .1]];
  const activa = t => (t < L(4) - .12 ? 0 : t < L(6) - .12 ? 1 : t < L(9) - .12 ? 2 : 3);
  return {
    fondo: ed, vineta: 0,
    encima(x, t) {
      if (t < ini) { gritos(x, t); return; }
      const g = x.createLinearGradient(0, ALTO - 300, 0, ALTO); g.addColorStop(0, 'rgba(26,20,69,0)'); g.addColorStop(1, NOCHE); x.fillStyle = g; x.fillRect(0, ALTO - 300, W, 300); x.fillStyle = NOCHE; x.fillRect(0, ALTO - 1, W, H);
      for (let i = 0; i < 26; i++) { const X = (i * 397) % W, Y = ALTO + 40 + (i * 211) % 860; x.globalAlpha = .18 + .2 * Math.sin(t * 2 + i); x.fillStyle = CREMA; x.beginPath(); x.arc(X, Y, 2 + i % 3, 0, 7); x.fill(); } x.globalAlpha = 1;
      [['No le diga', CORAL, '✕'], ['Mejor dígale', MENTA, '✓']].forEach(([s, c, m], i) => { // encabezado siempre visible
        const [X, w] = COL[i], cy = Y0 - 62; x.font = '900 56px Gabarito'; const an = x.measureText(s).width + 74, X0 = X + (w - an) / 2; x.fillStyle = c; x.beginPath(); x.arc(X0 + 28, cy, 28, 0, 7); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '900 38px Gabarito'; x.fillText(m, X0 + 28, cy + 3); x.font = '900 56px Gabarito'; x.textAlign = 'left'; x.fillStyle = c; x.fillText(s, X0 + 74, cy + 3); });
      const act = activa(t);
      FILAS.forEach((fila, i) => {
        const Y = Y0 + i * PASO, vivo = i === act || t > fin + .8;
        fila.forEach((s, c) => { const [X, w] = COL[c], u = lim((t - abre[i][c]) / .38), k = Math.min(1.05, u > 0 ? resorte(t, abre[i][c] + .04, 3.2, .55) : 0);
          x.save(); x.globalAlpha = vivo ? 1 : .68; x.fillStyle = c ? (vivo ? '#E9FFF6' : '#C9E9DD') : 'rgba(255,255,255,.1)'; redondo(x, X, Y, w, ALTO_FILA, 24); x.fill();
          if (k > 0) { x.translate(X + w / 2, Y + ALTO_FILA / 2); x.scale(k, k); x.translate(-X - w / 2, -Y - ALTO_FILA / 2); texto(x, s, X, Y, w, c ? (s.includes('|') ? 50 : 60) : (i === 3 ? 45 : 52), c ? '#0E3B34' : '#FFC9CB', c ? 800 : 700); }
          if (!c && t > abre[i][1]) { const q = paso(t, abre[i][1], .3, saleFuerte); x.strokeStyle = CORAL; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); x.moveTo(X + 34, Y + ALTO_FILA / 2 + 8); x.lineTo(X + 34 + (w - 68) * q, Y + ALTO_FILA / 2 - 2); x.stroke(); }
          x.restore(); });
      });
      FILAS.forEach((_, i) => COL.forEach(([X, w], c) => tapa(x, X, Y0 + i * PASO, w, c ? MENTA : CORAL, lim((t - abre[i][c]) / .38), t, i + c * 3)));
      subtitulos(x, S, t, { estilo: 'borde', linea: NOCHE, activo: '#FFD23F', y: 900, oculta: l => ![3, 8].includes(l) });
      if (t > fin) { const k = Math.min(1.08, resorte(t, T('guárdelo'), 3, .5)), l = paso(t, T('guárdelo') + .2, .3, suave); if (k > 0) { x.save(); x.translate(900, 250); x.rotate(.08); x.scale(k * 1.25, k * 1.25); const P = new Path2D('M-70 -100 h140 a18 18 0 0 1 18 18 v196 l-88 -62 l-88 62 v-196 a18 18 0 0 1 18 -18 z'); x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 34; x.fillStyle = '#fff'; x.fill(P); x.shadowColor = 'transparent'; x.clip(P); x.fillStyle = '#FFB020'; x.fillRect(-90, 120 - 230 * l, 180, 240); x.restore(); }
        marca(x, resorte(t, fin + .5, 3, .65), { y: 1700, fondo: MENTA, color: '#0E3B34' }); }
    },
    musica: { estilo: 'tarde', tono: 58, bpm: 104, semilla: 88, vol: .8 },
    sonidos: [...veces.map((t, i) => ({ t, tipo: 'pop', vol: .5 + i * .05 })), { t: tNada + .05, tipo: 'aire', vol: .8 }, { t: ini - .02, tipo: 'campana', vol: .5 }, ...abre.flatMap(([a, b]) => [{ t: a, tipo: 'tarjeta', vol: .9 }, { t: a + .08, tipo: 'sello', vol: .35 }, { t: b, tipo: 'tarjeta', vol: .9 }, { t: b + .1, tipo: 'campana', vol: .4 }]), ...[L(3), L(4), L(6), L(8), L(9)].map(t => ({ t: t - .18, tipo: 'aire', vol: .7 })), { t: sin, tipo: 'pop', vol: .6 }, { t: calma, tipo: 'estrellas', vol: .5 }, { t: T('guárdelo') + .2, tipo: 'estrellas', vol: .5 }],
  };
}
