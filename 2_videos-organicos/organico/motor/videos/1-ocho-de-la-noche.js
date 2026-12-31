// Humor de mamá: la hora de dormir contada con un reloj. Fotos con profundidad + clip del pasillo.
import { foto, clip, linea, golpe, agrupar, subtitulos, titular, pastilla, borde, marca, redondo, resorte, paso, mezcla, lim, saleFuerte, sale, suave, W, H } from '../lib/real.js';
export async function crear(E) {
  const [cama, cuarto, noche, frasco] = await Promise.all(['salto-cama', 'mama-hija', 'noche-v', 'frasco'].map(n => foto(n)));
  const pasillo = clip('pasillo', 149), abre = clip('abre', 121), luz = clip('luz', 120), S = agrupar(E.tiempos, { tam: 92 }), { L, F, T } = E;
  const tMedia = L(1) - .12, tNueve = L(2) - .12, tMan = L(3) - .15, tPant = L(4) - .1, tLuz = T('luz') - .08, tTodas = T('todas') - .12, tGom = L(5) - .1, tEst = T('estas') - .1, tSin = T('sin') - .1, tDice = L(6) - .1, tCal = T('calma') - .5, tFin = L(7) - .12;
  const ruido = (x, img, o, u, f = 14) => { const [a, b] = golpe(u, f); return img.pinta(x, { ...o, cx: o.cx + a / 5000, cy: o.cy + b / 5000 }); };
  const ed = linea([
    { a: 0, dibuja: (x, u) => pasillo.pinta(x, .2 + u * 1.05, { z: 1.2 + u * .06, cy: .42 }) },
    { a: 1.15, dibuja: (x, u) => pasillo.pinta(x, 1.62 + u * .42, { z: 1.3 + u * .1, cy: .385, cx: .52, giro: -.03 + u * .02 }) },
    { a: tMedia, entra: 'barrido', dibuja: (x, u) => cama.pinta(x, { cx: .36, cy: mezcla(.72, .36, saleFuerte(u / .9)), z: 1.4 + u * .1, px: -.03 + u * .025, py: .02, dol: .05 * u, foc: .3 }) },
    { a: tMedia + 1.35, entra: 'zoom', dibuja: (x, u) => ruido(x, cama, { cx: .42, cy: .245, z: 2.2 + u * .22, px: .02 - u * .03, dol: .06 * u, giro: .05 }, u) },
    { a: tNueve, entra: 'barrido', dibuja: (x, u) => cama.pinta(x, { cx: .66, cy: .41, z: 2.0 + u * .25, px: .025 - u * .03, dol: .05 * u, sat: .92 }) },
    { a: T('amenazó') - .08, dibuja: (x, u) => ruido(x, cama, { cx: .39, cy: .262, z: 2.0 + u * .3, giro: -.05, px: -.01 }, u, 22) },
    { a: T('rezó') - .1, dibuja: (x, u) => ruido(x, cama, { cx: .67, cy: .405, z: 2.7 + u * .35, sat: .8, giro: .02 }, u, 22) },
    { a: tMan, entra: 'funde', d: .3, dibuja: (x, u, t) => { const p = noche.pinta(x, { cx: .5, cy: mezcla(.95, .8, sale(u / 1.8)), z: 1.75 - .35 * sale(u / 1.8), dol: .05 * u, luz: 1.35 }); return p; } },
    { a: tPant, entra: 'zoom', dibuja: (x, u, t) => { const p = noche.pinta(x, { cx: .455, cy: .87, z: 3.4 + u * .3, luz: 1.3, dol: .02 * u }), k = paso(t, T('apagadas'), .06, q => q); if (k) { const [X, Y] = p(.457, .889); x.save(); x.globalCompositeOperation = 'multiply'; const g = x.createRadialGradient(X, Y, 10, X, Y, 235), v = 1 - .9 * k, q = 1 - .55 * k; g.addColorStop(0, `rgb(${70 * v + 0},${95 * v},${190 * v + 30})`); g.addColorStop(.6, `rgb(${255 * q * .8},${255 * q * .9},${255 * q})`); g.addColorStop(1, '#fff'); x.fillStyle = g; x.fillRect(X - 240, Y - 240, 480, 480); x.restore(); } } },
    { a: tLuz, entra: 'flash', d: .15, dibuja: (x, u) => cuarto.pinta(x, { cx: .82, cy: .42, z: 2.3 + u * .12, px: -.03 + u * .03, luz: mezcla(1.12, .84, suave(u / .7)), tin: [1.03, 1, .94], dol: .03 * u }) },
    { a: tTodas, entra: 'barrido', dibuja: (x, u) => cuarto.pinta(x, { cx: .42, cy: .45, z: 1.32 + u * .07, px: .035 - u * .025, dol: .05 * u }) },
    { a: tGom, entra: 'zoom', dibuja: (x, u) => cuarto.pinta(x, { cx: mezcla(.42, .5, u), cy: .56, z: 2.3 + u * .35, px: .02, dol: .06 * u }) },
    { a: tEst, entra: 'barrido', dibuja: (x, u) => abre.pinta(x, 1.45 + u * 1.5, { z: 1.35 - u * .06, cy: .6, cx: .5 }) },
    { a: tSin, entra: 'zoom', dibuja: (x, u) => { frasco.pinta(x, { cx: .5, cy: .74, z: 2.7 + u * .22, px: -.012 + u * .02, dol: .04 * u, con: 1.06 }); } },
    { a: tDice, entra: 'barrido', dibuja: (x, u) => luz.pinta(x, .15 + u * .8, { z: 1.12 + u * .1, cy: .57 }) },
    { a: tCal - .25, entra: 'zoom', dibuja: (x, u) => { const p = frasco.pinta(x, { cx: .46, cy: .47, z: 1.62 + u * .06, px: .01 - u * .014, dol: .03 * u }), k = paso(u, .22, .5, suave), [a, b] = p(.268, .418), [c] = p(.66, .418); x.strokeStyle = 'rgba(255,201,40,.95)'; x.lineWidth = 18; x.lineCap = 'round'; if (k) { x.beginPath(); x.moveTo(a, b + 14); x.quadraticCurveTo((a + c) / 2, b + 34, mezcla(a, c, k), b + mezcla(14, 14, k)); x.stroke(); } } },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => pasillo.pinta(x, 3.35 + u * .9, { z: 1.12 + .1 * Math.max(0, 1 - u), cy: .54 }) },
  ]);
  const horas = [[0, '8:00'], [tMedia, '8:30'], [tNueve, '9:00']], rojo = '#FF4B3E';
  function reloj(x, t) { // despertador digital que salta de hora
    if (t > tMan) return; let i = horas.findIndex((h, j) => j + 1 === horas.length || t < horas[j + 1][0]); const u = t - horas[i][0], k = i ? resorte(u + .02, 0, 3.6, .5) : mezcla(.94, 1, lim(u * 6)), temb = i === 2 ? Math.sin(t * 60) * 5 * Math.max(0, 1 - u) : 0;
    x.save(); x.translate(W / 2 + temb, 315); x.rotate([-.025, .02, -.015][i]); x.scale(k * .82, k * .82); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 44; x.shadowOffsetY = 18; x.fillStyle = '#15161D'; redondo(x, -290, -135, 580, 270, 58); x.fill(); x.shadowColor = 'transparent'; x.strokeStyle = 'rgba(255,255,255,.16)'; x.lineWidth = 4; redondo(x, -286, -131, 572, 262, 54); x.stroke();
    let h = horas[i][1]; if (i && u < .28) { const v = Math.floor(u / .04); h = `8:${String([7, 13, 19, 24, 27, 29, 30][Math.min(v, 6)] + (i === 2 ? 29 : 0)).padStart(2, '0')}`; if (i === 2 && u > .2) h = '9:00'; }
    x.font = '800 212px Unbounded'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.shadowColor = rojo; x.shadowBlur = 38; x.fillStyle = rojo; const [a, b] = h.split(':'); x.save(); x.scale(.72, 1); x.textAlign = 'right'; x.fillText(a, -124, 8); x.textAlign = 'left'; x.fillText(b, -56, 8); if (Math.floor(t * 2.2) % 2 === 0 || u < .3) { x.textAlign = 'center'; x.fillText(':', -90, -10); } x.restore(); x.restore();
  }
  const usted = [['negoció', '✓ negoció'], ['amenazó', '✓ amenazó'], ['rezó', '✓ rezó']];
  const lista = [['apagadas', 'Pantallas apagadas'], ['bajita', 'Luz bajita'], ['mismo', 'Todas las noches igual']];
  return {
    fondo: ed, vineta: .42,
    encima(x, t) {
      reloj(x, t);
      if (t < tMan) usted.forEach(([p, s], i) => pastilla(x, s, 540, 1285 + i * 118, 74, { fondo: '#FFD23F', color: '#1A1530', k: resorte(t, T(p), 3.4, .55), giro: [-.03, .025, -.02][i] }));
      if (t >= tMan && t < tPant) titular(x, ['Mañana,', ['pruebe así', '#FFD23F']], 700, 150, resorte(t, tMan + .1, 3, .6), { sombra: .5, g: .12 });
      if (t >= tPant && t < tGom) lista.forEach(([p, s], i) => { const k = resorte(t, T(p) - .25, 3.2, .6); if (k <= 0) return; const w = pastilla(x, s, 190, 330 + i * 118, 56, { fondo: 'rgba(16,20,48,.86)', color: '#fff', k, alinea: 'left' });
        const c = resorte(t, T(p) + .05, 3.6, .5); x.save(); x.translate(140, 330 + i * 118); x.scale(k, k); x.fillStyle = '#2FBF71'; x.beginPath(); x.arc(0, 0, 42, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 11; x.lineCap = x.lineJoin = 'round'; x.scale(c, c); x.beginPath(); x.moveTo(-18, 1); x.lineTo(-5, 15); x.lineTo(20, -14); x.stroke(); x.restore(); });
      if (t >= tSin && t < tDice) pastilla(x, '0 azúcar', 540, 420, 118, { fondo: '#E5263A', color: '#fff', k: resorte(t, tSin + .06, 3.2, .5), giro: -.04 });
      if (t < tMan || t >= tPant) subtitulos(x, S, t, { oculta: (l, q) => l === 2 && q > T('negoció') - .06, y: t >= tSin && t < tFin ? 1500 : 1410 });
      if (t > tFin) { pastilla(x, 'Envíeselo →', 540, 420, 84, { fondo: '#fff', color: '#1A1530', k: resorte(t, tFin + .35, 3, .55), giro: -.03 }); marca(x, resorte(t, F(7) - .5, 3, .65), { y: 1545, fondo: '#FFD23F', color: '#1A1530' }); }
    },
    musica: { estilo: 'juego', tono: 57, bpm: 118, semilla: 81, vol: .85 },
    ambiente: [{ clip: 'pasillo', de: .25, a: 0, b: tMedia, vol: .5 }],
    sonidos: [{ t: .02, tipo: 'campana', vol: .5 }, { t: 1.13, tipo: 'impacto', vol: .35 }, ...[tMedia, tNueve, tEst, tDice, tFin].map(t => ({ t: t - .06, tipo: 'aire', vol: .8 })), ...[0, 1, 2, 3, 4].map(i => ({ t: tMedia + i * .055, tipo: 'tic', vol: .7 })), ...[0, 1, 2, 3, 4].map(i => ({ t: tNueve + i * .055, tipo: 'tic', vol: .7 })), { t: tMedia + 1.35, tipo: 'salto', vol: .6 },
      ...usted.map(([p]) => ({ t: T(p), tipo: 'sello', vol: .7 })), { t: tMan, tipo: 'borrar', vol: .5 }, { t: T('apagadas'), tipo: 'interruptor', vol: 1 }, ...lista.map(([p]) => ({ t: T(p) + .05, tipo: 'pop', vol: .8 })), { t: tEst + .15, tipo: 'vaso', vol: .5 }, { t: tSin + .05, tipo: 'sello', vol: .8 }, { t: tCal, tipo: 'marcador', n: 1, vol: .6 }, { t: tFin + .35, tipo: 'pop', vol: .7 }],
  };
}
