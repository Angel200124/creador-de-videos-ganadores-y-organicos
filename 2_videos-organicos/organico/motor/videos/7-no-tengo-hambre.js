// Energía pura: cinco deportes en cuatro segundos y… "no tengo hambre". Cortes con palabras gigantes y mucho color.
import { foto, clip, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, recorte, producto, resorte, paso, mezcla, lim, saleFuerte, sale, suave, W, H } from '../lib/real.js';
export async function crear(E) {
  const des = await foto('desayuno'), oms = await recorte('omegas'), rep = clip('reparte', 130), uni = clip('uniforme', 91), S = agrupar(E.tiempos, { tam: 90, peso: 900 }), { L, F, T } = E;
  const dep = [['Bicicleta', 'BICI', 'bici', 58, '#FFD400', .3], ['Básquet', 'BÁSQUET', 'basquet', 53, '#FF6A1A', .5], ['Natación', 'NATACIÓN', 'piscina', 63, '#25C3FF', .5], ['Karate', 'KARATE', 'karate', 53, '#FFFFFF', .35], ['Fútbol', 'FÚTBOL', 'futbol', 58, '#5CE06B', .7]].map(([p, n, c, f, col, de], i) => ({ a: i ? T(p) - .32 : 0, n, k: clip(c, f), c, col, de }));
  const tY = L(1) - .12, tNo = L(2) - .12, tLe = L(3) - .1, tEst = L(4) - .12, tDes = T('desayuno', 2) - .2, tMul = T('multivitamínico') - .15, tCua = L(5) - .12, tSol = T('Y', 2) - .1, tRee = L(6) - .12, tCom = T('complementan') - .4, tFin = L(7) - .12;
  function tarjetaProd(x, u, t) {
    x.fillStyle = '#FF5A3C'; x.fillRect(0, 0, W, H); x.save(); x.translate(540, 860); x.rotate(t * .22); x.fillStyle = '#FF7A45'; for (let i = 0; i < 16; i++) { x.rotate(Math.PI / 8); x.beginPath(); x.moveTo(0, 0); x.lineTo(-300, -1700); x.lineTo(300, -1700); x.closePath(); if (i % 1 === 0) { x.globalAlpha = .55; x.fill(); } } x.restore();
    const g = x.createRadialGradient(540, 860, 40, 540, 860, 620); g.addColorStop(0, 'rgba(255,240,190,.95)'); g.addColorStop(1, 'rgba(255,200,120,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const col = ['#FF3F55', '#FFB52E', '#FF8A1E', '#F0508A']; for (let i = 0; i < 12; i++) { const a = i * .524 + t * .35, r = 430 + 90 * Math.sin(i * 2.3), X = 540 + Math.cos(a) * r, Y = 860 + Math.sin(a) * r * 1.25, k = Math.min(1, resorte(u, .05 + i * .02, 3, .5)); x.save(); x.translate(X, Y); x.rotate(a * 2); x.scale(k, k); const s = 46 + (i % 3) * 8, h = x.createRadialGradient(-s * .4, -s * .5, 4, 0, 0, s * 1.7); h.addColorStop(0, '#fff'); h.addColorStop(.22, col[i % 4]); h.addColorStop(1, col[i % 4]); x.shadowColor = 'rgba(120,20,0,.35)'; x.shadowBlur = 22; x.shadowOffsetY = 12; x.fillStyle = h; redondo(x, -s, -s, s * 2, s * 2, s * .62); x.fill(); x.restore(); }
    const k = Math.min(1.04, resorte(u + .04, 0, 3, .5)); producto(x, oms, 540, 960 + Math.sin(u * 2.4) * 8, 1080 * k * (1 + u * .02), { sombra: .3, giro: Math.sin(u * 1.7) * .02 });
  }
  const ed = linea([
    ...dep.map((d, i) => ({ a: d.a, entra: i ? ['', 'barrido', 'sube', 'barrido', 'sube'][i] : 'corte', d: .2, dibuja: (x, u) => { const [a, b] = golpe(u, 14, .25); d.k.pinta(x, d.de + u * 1.35, { z: 1.08 + u * .14, cx: .5 + a / 2000, cy: .5 + b / 2000 }); } })),
    { a: tY, entra: 'zoom', dibuja: (x, u) => des.pinta(x, { cx: .4, cy: .6, z: 1.85 - u * .1, px: -.03 + u * .03, dol: .05 * u, luz: 1.05 }) },
    { a: tNo, entra: 'corte', dibuja: (x, u) => { const [a] = golpe(u, 16); des.pinta(x, { cx: .33 + a / 5000, cy: .4, z: 2.35 + u * .15, px: .01, dol: .05 * u, sat: .72, luz: .95 }); } },
    { a: tLe, entra: 'zoom', dibuja: (x, u) => des.pinta(x, { cx: .66, cy: .3, z: 2.4 + u * .2, dol: .05 * u, luz: 1.05 }) },
    { a: tEst, entra: 'barrido', dibuja: (x, u) => des.pinta(x, { cx: mezcla(.62, .72, sale(u)), cy: .7, z: 2.3 + u * .2, px: .03 - u * .03, dol: .07 * u, luz: 1.07 }) },
    { a: tDes, entra: 'corte', dibuja: (x, u) => des.pinta(x, { cx: .5, cy: .55, z: 1.28 + u * .16, px: -.03 + u * .03, dol: .05 * u, luz: 1.07 }) },
    { a: tMul, entra: 'zoom', dibuja: tarjetaProd },
    { a: tCua, entra: 'barrido', dibuja: (x, u) => rep.pinta(x, 1.0 + u * 1.2, { z: 1.4 + u * .1, cx: .5, cy: .5 }) },
    { a: tSol, entra: 'corte', dibuja: (x, u) => rep.pinta(x, 3.4 + u * 1.1, { z: 1.75 + u * .1, cx: .68, cy: .42 }) },
    { a: tRee, entra: 'sube', dibuja: (x, u) => des.pinta(x, { cx: .5, cy: .63, z: 1.7 + u * .1, px: .02 - u * .02, dol: .06 * u, luz: 1.07 }) },
    { a: tCom, entra: 'zoom', dibuja: (x, u) => uni.pinta(x, .9 + u, { z: 1.25 + u * .1, cy: .5 }) },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => uni.pinta(x, 2.0 + u * .7, { z: 1.08 + u * .05, cy: .5 }) },
  ]);
  return {
    fondo: ed, vineta: .3,
    encima(x, t) {
      dep.forEach((d, i) => { const b = i < 4 ? dep[i + 1].a : tY; if (t < d.a || t >= b) return; const k = Math.min(1.1, resorte(t + .04, d.a, 4, .5)), tam = { BICI: 250, KARATE: 176, FÚTBOL: 176, BÁSQUET: 150, NATACIÓN: 136 }[d.n]; x.save(); x.translate(540, 1330); x.rotate(i % 2 ? .045 : -.045); x.scale(k, k); borde(x, d.n, 0, 0, tam, { color: d.col, linea: '#0C1430', g: .14, fuente: 'Unbounded', sombra: .5 }); x.restore(); });
      if (t < tY) for (let i = 0; i < 5; i++) { const on = t >= dep[i].a; x.fillStyle = on ? '#FFD400' : 'rgba(255,255,255,.45)'; redondo(x, 150 + i * 160, 268, 140, 18, 9); x.fill(); }
      if (t >= tNo && t < tLe) { const k = Math.min(1.08, resorte(t + .02, L(2) - .06, 3.6, .5)); if (k > 0) { x.save(); x.translate(560, 400); x.scale(k, k); x.rotate(-.03); x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 36; x.fillStyle = '#fff'; redondo(x, -400, -130, 800, 250, 110); x.fill(); x.beginPath(); x.moveTo(-90, 100); x.lineTo(30, 100); x.lineTo(-90, 230); x.fill(); x.shadowColor = 'transparent'; borde(x, 'No tengo hambre', 0, 0, 98, { color: '#1B2350', g: 0 }); x.restore(); } }
      if (t >= tMul && t < tCua) { pastilla(x, 'Multivitamínico', 540, 285, 84, { fondo: '#fff', color: '#D92C1E', k: resorte(t, tMul + .1, 3.2, .5), giro: -.03 }); pastilla(x, '+ omegas', 700, 440, 84, { fondo: '#FFD400', color: '#1B2350', k: resorte(t, T('omegas') - .1, 3.2, .5), giro: .04 }); }
      if (t >= tCua && t < tSol) { const c = ['#FF3F55', '#FFB52E', '#FF8A1E', '#F0508A']; for (let i = 0; i < 4; i++) { const k = Math.min(1.1, resorte(t, tCua + .12 + i * .13, 3.8, .5)); if (k <= 0) continue; x.save(); x.translate(255 + i * 190, 360); x.scale(k, k); x.rotate((i % 2 ? 1 : -1) * .08); x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 24; x.fillStyle = c[i]; redondo(x, -78, -78, 156, 156, 50); x.fill(); x.shadowColor = 'transparent'; borde(x, String(i + 1), 0, 6, 100, { g: 0, fuente: 'Unbounded' }); x.restore(); } }
      if (t >= tY) subtitulos(x, S, t, { y: 1440, activo: '#FFD400', linea: '#0C1430', voces: { 2: '#7FE3FF' }, oculta: l => l === 0 || l === 2 });
      if (t > tFin) { pastilla(x, '¿Qué come el suyo?', 540, 285, 72, { fondo: '#FFD400', color: '#1B2350', k: resorte(t, T('único') - .1, 3, .55), giro: -.03 }); marca(x, resorte(t, F(7) - .7, 3, .65), { y: 1590, fondo: '#E32B1D', color: '#fff', txt: 'TU MARCA · Multi & Omegas' }); }
    },
    musica: { estilo: 'limpio', tono: 57, bpm: 126, semilla: 87, vol: .9 },
    ambiente: dep.map((d, i) => ({ clip: d.c, de: d.de, a: d.a, b: i < 4 ? dep[i + 1].a : tY, vol: .45 })),
    sonidos: [...dep.map(d => ({ t: d.a, tipo: 'impacto', vol: .5 })), ...dep.slice(1).map(d => ({ t: d.a - .06, tipo: 'aire', vol: .7 })), { t: tY, tipo: 'borrar', vol: .5 }, { t: tNo + .05, tipo: 'pop', vol: .9 }, { t: tLe, tipo: 'tac', vol: .7 }, ...[tEst, tCua, tRee, tFin].map(t => ({ t: t - .06, tipo: 'aire', vol: .75 })), { t: tMul, tipo: 'impacto', vol: .6 }, { t: tMul + .1, tipo: 'campana', vol: .5 }, { t: T('omegas') - .1, tipo: 'pop', vol: .9 }, ...[0, 1, 2, 3].map(i => ({ t: tCua + .12 + i * .13, tipo: 'pop', vol: .8 })), { t: T('único') - .1, tipo: 'pop', vol: .8 }],
  };
}
