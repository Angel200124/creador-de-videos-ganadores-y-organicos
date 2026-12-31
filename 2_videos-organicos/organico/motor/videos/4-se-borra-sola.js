// Reto visual: la tinta del cuaderno desaparece ante los ojos. Macro de papel dibujado por código + foto real + producto.
import { foto, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, recorte, producto, resorte, paso, mezcla, lim, saleFuerte, sale, suave, lienzo, W, H } from '../lib/real.js';
import { hoja, trazar, pinta, surco, lapiz } from '../lib/papel.js';
const Y = (P, dx = 0, dy = 0, e = 1) => P.map(t => t.map(([a, b]) => [a * e + dx, b * e + dy]));
const A = [[[540, 520], [285, 1240]], [[540, 520], [795, 1240]], [[380, 975], [700, 975]]];
const B = [[[350, 520], [350, 1240]], [[350, 520], [560, 520], [690, 590], [700, 700], [610, 830], [350, 850]], [[350, 850], [600, 855], [745, 940], [745, 1090], [640, 1220], [350, 1240]]];
const CC = [[[760, 660], [690, 565], [560, 515], [420, 560], [325, 700], [300, 880], [330, 1070], [430, 1200], [570, 1245], [700, 1195], [770, 1095]]];
export async function crear(E) {
  const tareas = await foto('tareas'), cuad = await recorte('cuaderno'), S = agrupar(E.tiempos, { tam: 86 }), { L, F, T } = E;
  const papel = hoja(W + 240, H + 240, { base: [255, 253, 248] }), D = { A: { d: trazar(A, true), n: 'A' }, B: { d: trazar(B), n: 'B' }, C: { d: trazar(CC), n: 'C' } };
  // hoja con el surco ya hundido, una por letra
  Object.values(D).forEach(o => { const c = lienzo(W + 240, H + 240), x = c.getContext('2d'); x.drawImage(papel, 0, 0); x.translate(120, 120); x.strokeStyle = 'rgba(80,140,205,.45)'; x.lineWidth = 5; [455, 1305].forEach(y => { x.beginPath(); x.moveTo(-120, y); x.lineTo(W + 120, y); x.stroke(); }); x.setLineDash([22, 20]); x.beginPath(); x.moveTo(-120, 880); x.lineTo(W + 120, 880); x.stroke(); x.setLineDash([]); surco(x, o.d, 92); o.c = c; });
  const tHund = L(2) - .12, tLapiz = L(3) - .12, tMano = T('mano') - .15, tTinta = L(4) - .12, tMire = T('Mire') - .05, tOtra = L(5) - .12, r2 = T('otra', 1) - .1, r3 = T('otra', 2) - .1, r4 = T('otra', 3) - .1, tCua = L(6) - .12, tFin = L(7) - .12;
  const esfero = { cuerpo: ['#23242B', '#5A5C68', '#0F1014'], punta: '#8E93A3', madera: '#2C2D35', agarre: ['#FF6FA8', '#FFB0D0', '#D8437F'], ang: -.86 };
  /** Macro del papel. k = trazo dibujado, borra 0..1 de izquierda a derecha con chispas */
  function macro(x, u, t, { L: l = 'A', k = 1, borra = 0, z = 1, cx = 540, cy = 900, giro = -.05, pluma = true, luz = 0 }) {
    const o = D[l]; x.save(); x.translate(W / 2, H / 2 - 60); x.rotate(giro); x.scale(z, z); x.translate(-cx, -cy); x.drawImage(o.c, -120, -120); let pt = [0, 0];
    const tinta = (alfa, col = '#1B3FE0') => { pt = pinta(x, o.d, k, { color: col, ancho: 56, alfa }); };
    if (borra <= 0) { tinta(1); pinta(x, o.d, k, { color: 'rgba(255,255,255,.16)', ancho: 14 }); }
    else if (borra < 1) { const tmp = capa.getContext('2d'); tmp.setTransform(1, 0, 0, 1, 0, 0); tmp.globalCompositeOperation = 'source-over'; tmp.clearRect(0, 0, W, H); pinta(tmp, o.d, k, { color: '#1B3FE0', ancho: 56 }); tmp.globalCompositeOperation = 'destination-in'; const y = mezcla(330, 1500, borra), g = tmp.createLinearGradient(0, y - 170, 0, y + 170); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, '#000'); tmp.fillStyle = g; tmp.fillRect(0, 0, W, H); x.globalAlpha = .95 * (1 - borra * .35); x.drawImage(capa, 0, 0); x.globalAlpha = 1;
      for (let i = 0; i < 46; i++) { const a = (i * .618) % 1, Y0 = 520 + a * 720, d = (y - Y0) / 240; if (d < 0 || d > 1) continue; const q = i % 2 ? 540 - (Y0 - 520) * .354 : 540 + (Y0 - 520) * .354; x.fillStyle = `rgba(39,73,201,${.7 * (1 - d)})`; x.beginPath(); x.arc((l === 'A' ? q : 350 + ((i * 97) % 380)) + Math.sin(i * 7 + d * 5) * 34, Y0 - d * 190, 11 * (1 - d * .7), 0, 7); x.fill(); } }
    else if (!pluma) pt = null;
    if (pluma && pt && k > 0) lapiz(x, pt[0], pt[1] - 4 + Math.sin(t * 31) * 1.5, { ...esfero, e: 1.05 }); x.restore();
    // luz de ventana que cruza
    const g = x.createLinearGradient(-300 + luz * 1500, 0, 500 + luz * 1500, 900); g.addColorStop(0, 'rgba(255,214,140,0)'); g.addColorStop(.5, 'rgba(255,226,168,.26)'); g.addColorStop(1, 'rgba(255,214,140,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H); const s = x.createLinearGradient(0, 0, W, H); s.addColorStop(0, 'rgba(255,250,236,.10)'); s.addColorStop(1, 'rgba(96,84,120,.20)'); x.fillStyle = s; x.fillRect(0, 0, W, H);
  }
  const capa = lienzo(W, H), vuelta = (l, d) => (x, u, t) => macro(x, u, t, { L: l, k: suave(lim(u / (d * .56))), borra: lim((u - d * .6) / (d * .4)), pluma: u < d * .6, z: 1.02 + u * .1, giro: { A: -.05, B: .05, C: -.03 }[l], luz: u });
  const nombres = [['letras', '#4B8DE8'], ['números', '#F2B632'], ['dibujo', '#F0719C'], ['sumas', '#54B66A']];
  const ed = linea([
    { a: 0, dibuja: (x, u, t) => macro(x, u, t, { k: 1, borra: lim((u - .55) / 2.5), pluma: false, z: 1.0 + u * .09, giro: -.05 + u * .012, luz: .2 + u * .15 }) },
    { a: tHund, entra: 'zoom', dibuja: (x, u, t) => macro(x, u, t, { borra: 1, pluma: false, z: 2.3 + u * .12, cx: mezcla(420, 640, suave(u / 2)), cy: mezcla(1080, 760, suave(u / 2)), giro: .22 - u * .04, luz: u * .55 - .1 }) },
    { a: tLapiz, entra: 'barrido', dibuja: (x, u, t) => macro(x, u, t, { k: suave(lim(u / 1.35)), z: 1.35 + u * .1, cx: 560, cy: 900, giro: .04, luz: .3 }) },
    { a: tMano, entra: 'zoom', dibuja: (x, u) => tareas.pinta(x, { cx: .3, cy: .68, z: 2.35 + u * .15, px: -.03 + u * .03, dol: .06 * u, luz: 1.08 }) },
    { a: tTinta, entra: 'corte', dibuja: (x, u, t) => macro(x, u, t, { L: 'B', borra: lim((t - tMire) / .85), pluma: false, z: 1.12 + u * .1, giro: .05, luz: .5 }) },
    { a: tOtra, entra: 'sube', dibuja: vuelta('A', r2 - tOtra) }, { a: r2, entra: 'corte', dibuja: vuelta('B', r3 - r2) }, { a: r3, entra: 'corte', dibuja: vuelta('C', r4 - r3) }, { a: r4, entra: 'corte', dibuja: vuelta('A', tCua - r4) },
    { a: tCua, entra: 'sube', dibuja: (x, u) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#BFE6F5'); g.addColorStop(.62, '#EAF7EE'); g.addColorStop(.63, '#F3D9A9'); g.addColorStop(1, '#E2B873'); x.fillStyle = g; x.fillRect(0, 0, W, H); const s = x.createRadialGradient(540, 620, 20, 540, 620, 620); s.addColorStop(0, 'rgba(255,255,255,.95)'); s.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = s; x.fillRect(0, 0, W, H); const k = Math.min(1.04, resorte(u, .05, 2.8, .55)); x.save(); x.translate(540, 1010); x.scale(k * (1 + u * .015), k * (1 + u * .015)); producto(x, cuad, 0, 0, 1060, { sombra: 0, giro: Math.sin(u * 1.4) * .012 }); x.restore(); } },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => tareas.pinta(x, { cx: .5, cy: .55, z: 1.12 + u * .09, px: .03 - u * .025, dol: .05 * u, luz: 1.07 }) },
    { a: E.dura - .55, entra: 'zoom', dibuja: (x, u, t) => macro(x, u, t, { k: 1, borra: 0, pluma: false, z: 1.0, giro: -.05, luz: .2 }) },
  ]);
  return {
    fondo: ed, vineta: .2,
    encima(x, t) {
      if (t < tHund) { const s = Math.max(0, Math.ceil(3 - t * 1.0)); pastilla(x, 'No parpadee', 540, 300, 74, { fondo: '#FFD23F', color: '#1C2A6B', k: mezcla(.9, 1, lim(t * 8)) + .03 * Math.sin(t * 9), giro: -.03 }); pastilla(x, 'video acelerado', 540, 400, 36, { fondo: 'rgba(28,42,107,.82)', color: '#fff', peso: 700, k: paso(t, .3, .2, sale) }); }
      if (t >= tOtra && t < tCua) { const n = t < r2 ? 1 : t < r3 ? 2 : t < r4 ? 3 : 4, u = t - [tOtra, r2, r3, r4][n - 1], k = Math.min(1.1, resorte(u + .03, 0, 3.8, .5)); x.save(); x.translate(850, 330); x.rotate(.08); x.scale(k, k); borde(x, '×' + n, 0, 0, 210, { color: '#FF5C93', linea: '#fff', g: .16, fuente: 'Unbounded', sombra: .3 }); x.restore(); }
      if (t >= tCua && t < tFin) nombres.forEach(([p, c], i) => pastilla(x, p[0].toUpperCase() + p.slice(1), [300, 780, 300, 780][i], [330, 330, 470, 470][i], 74, { fondo: c, color: '#fff', k: resorte(t, T(p) - .08, 3.4, .5), giro: [-.04, .03, .03, -.03][i] }));
      if (t < E.dura - .5) subtitulos(x, S, t, { y: 1450, linea: '#17245E', activo: '#FFD23F' });
      if (t > tFin && t < E.dura - .5) marca(x, resorte(t, F(7) - 1, 3, .65), { y: 1585, fondo: '#FF5C93', color: '#fff', txt: 'TU MARCA · Cuaderno mágico' });
    },
    musica: { estilo: 'tarde', tono: 60, bpm: 86, semilla: 84, vol: 1 },
    sonidos: [{ t: .05, tipo: 'campana', vol: .4 }, { t: .6, tipo: 'estrellas', vol: .6 }, { t: 1.6, tipo: 'estrellas', vol: .4 }, { t: tHund - .06, tipo: 'aire', vol: .8 }, { t: tLapiz, tipo: 'lapiz', n: 3, vol: .9 }, { t: tTinta, tipo: 'tac', vol: .7 }, { t: tMire, tipo: 'borrar', vol: .6 }, { t: tMire + .2, tipo: 'estrellas', vol: .7 }, ...[tOtra, r2, r3, r4].flatMap(t => [{ t, tipo: 'pop', vol: .8 }, { t: t + .04, tipo: 'lapiz', n: 1, vol: .8 }]), { t: tCua - .06, tipo: 'aire', vol: .8 }, ...nombres.map(([p]) => ({ t: T(p) - .06, tipo: 'pop', vol: .8 })), { t: tFin - .06, tipo: 'aire', vol: .8 }],
  };
}
