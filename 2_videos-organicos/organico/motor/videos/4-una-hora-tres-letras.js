// «Una hora sentados, tres letras»: dibujo de línea (line art) que se dibuja solo; luego el cuaderno de verdad.
import { foto, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, recorte, producto, resorte, paso, mezcla, lim, saleFuerte, sale, suave, lienzo, W, H } from '../lib/real.js';
import { hoja, trazar, pinta, surco, lapiz } from '../lib/papel.js';
const Y = (P, dx = 0, dy = 0, e = 1) => P.map(t => t.map(([a, b]) => [a * e + dx, b * e + dy]));
const A = [[[540, 520], [285, 1240]], [[540, 520], [795, 1240]], [[380, 975], [700, 975]]];
const B = [[[350, 520], [350, 1240]], [[350, 520], [560, 520], [690, 590], [700, 700], [610, 830], [350, 850]], [[350, 850], [600, 855], [745, 940], [745, 1090], [640, 1220], [350, 1240]]];
const CC = [[[760, 660], [690, 565], [560, 515], [420, 560], [325, 700], [300, 880], [330, 1070], [430, 1200], [570, 1245], [700, 1195], [770, 1095]]];
const TINTA = '#20264D', CREMA = '#FBF3E2', AGUA = '#4AA8F0';
const circ = (X, Y, r, r2 = r, n = 14) => Array.from({ length: n + 1 }, (_, i) => [X + Math.cos(i % n / n * Math.PI * 2 - 1.6) * r, Y + Math.sin(i % n / n * Math.PI * 2 - 1.6) * r2]);
const llena = (x, p, c) => { x.fillStyle = c; x.beginPath(); p.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); x.fill(); };
/** Escena de línea: manchas de color corridas (como impresas) y trazos que aparecen en orden. */
const dibujo = (manchas, trazos) => { const D = trazar(trazos); return (x, k, t) => { x.save(); x.globalAlpha = lim(k * 2.2 - .5); x.translate(14, 12); manchas.forEach(([p, c]) => llena(x, p, c)); x.restore(); pinta(x, D, k, { color: TINTA, ancho: 11, temblor: .0 }); }; };
const cam = (x, z, X, Y, gi, f) => { x.save(); x.translate(W / 2, H / 2); x.rotate(gi); x.scale(z, z); x.translate(-X, -Y); f(); x.restore(); };
const punto = (x, X, Y, r, c = TINTA) => { x.fillStyle = c; x.beginPath(); x.ellipse(X, Y, r, r, 0, 0, 7); x.fill(); };
const arco = (x, a, m, b, w = 11, c = TINTA) => { x.strokeStyle = c; x.lineWidth = w; x.lineCap = 'round'; x.beginPath(); x.moveTo(...a); x.quadraticCurveTo(...m, ...b); x.stroke(); };
const camisaN = [[250, 1240], [268, 1090], [330, 1030], [430, 1030], [500, 1090], [520, 1240]], camisaM = [[610, 1240], [622, 1060], [690, 985], [800, 985], [880, 1060], [900, 1240]];
const peloN = [[262, 890], [272, 790], [320, 815], [340, 755], [380, 800], [422, 750], [442, 812], [492, 788], [498, 890], [440, 842], [380, 850], [320, 842]], peloM = [[622, 1015], [596, 860], [640, 730], [745, 688], [850, 730], [896, 860], [868, 1015], [842, 900], [850, 830], [745, 790], [660, 830], [648, 900]];
const papeles = [[190, 1660, 1], [420, 1790, .8], [830, 1620, 1.1], [690, 1780, .9]];
const mesa = dibujo([[camisaN, '#FFD25E'], [camisaM, '#F58FA8'], [[[40, 1240], [1040, 1240], [1040, 1290], [40, 1290]], '#E7B57A'], [circ(540, 530, 140), '#fff'], [peloN, '#9A6540'], [peloM, '#7A5AA8'], [circ(745, 862, 104, 100), '#FFF9EE']], [
  [[20, 1240], [540, 1238], [1060, 1240]], [[20, 1292], [540, 1290], [1060, 1292]], [[110, 1292], [100, 1920]], [[970, 1292], [980, 1920]], circ(540, 530, 140),
  camisaN, circ(380, 905, 118, 112), [[268, 880], [280, 800], [320, 830], [340, 770], [380, 815], [420, 765], [440, 825], [490, 800], [496, 880]], camisaM, circ(745, 850, 122, 118), [[630, 1010], [600, 860], [640, 730], [745, 690], [850, 730], [892, 860], [862, 1010]], [[640, 830], [690, 770], [760, 800], [850, 830]]]);
/** Hoja en la mesa y bolas de papel en el piso: los intentos anteriores. */
function cosas(x, n = 4) { x.strokeStyle = TINTA; x.lineWidth = 10; x.lineJoin = 'round'; x.fillStyle = '#fff'; x.beginPath(); [[300, 1196], [560, 1196], [600, 1240], [260, 1240]].forEach((q) => x.lineTo(...q)); x.closePath(); x.fill(); x.stroke(); papeles.slice(0, n).forEach(([X, Y, e], j) => { x.save(); x.translate(X, Y); x.rotate(j * 1.3); x.scale(e, e); x.beginPath(); [[-62, -10], [-40, -50], [0, -42], [38, -58], [60, -8], [48, 40], [6, 52], [-44, 44]].forEach((q) => x.lineTo(...q)); x.closePath(); x.fill(); x.stroke(); x.lineWidth = 7; x.beginPath(); x.moveTo(-40, -50); x.lineTo(-8, -4); x.lineTo(38, -58); x.moveTo(-8, -4); x.lineTo(6, 52); x.moveTo(-8, -4); x.lineTo(60, -8); x.stroke(); x.restore(); }); }
function caras(x, t, llora) {
  for (const [X, Y, e] of [[380, 920, 1], [745, 870, 1]]) { if (llora) { for (const s of [-1, 1]) { arco(x, [X + s * 44 - 20, Y - 4], [X + s * 44, Y - 26], [X + s * 44 + 20, Y - 4], 10); } x.fillStyle = '#B8324A'; x.strokeStyle = TINTA; x.lineWidth = 9; const a = 24 + 8 * Math.sin(t * 22 + X); x.beginPath(); x.ellipse(X, Y + 58, 34, a, 0, 0, 7); x.fill(); x.stroke(); } else { const p = (t + X) % 2.4 < .12 ? .15 : 1; for (const s of [-1, 1]) { x.save(); x.translate(X + s * 42, Y); x.scale(1, p); punto(x, 0, 6, 11); x.restore(); arco(x, [X + s * 42 - 18, Y - 16], [X + s * 42, Y - 14], [X + s * 42 + 18, Y - 16], 8); arco(x, [X + s * 42 - 14, Y + 26], [X + s * 42, Y + 33], [X + s * 42 + 14, Y + 26], 4, '#9AA0C4'); } arco(x, [X - 24, Y + 60], [X, Y + 48], [X + 24, Y + 60], 9); } }
}
function reloj(x, t) { const g = t * 5.2; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; arco(x, [540 + 124 * Math.cos(a), 530 + 124 * Math.sin(a)], [540 + 116 * Math.cos(a), 530 + 116 * Math.sin(a)], [540 + 110 * Math.cos(a), 530 + 110 * Math.sin(a)], 7); } arco(x, [540, 530], [540, 530], [540 + 98 * Math.sin(g), 530 - 98 * Math.cos(g)], 11, '#E5405E'); arco(x, [540, 530], [540, 530], [540 + 60 * Math.sin(g / 12 + 1), 530 - 60 * Math.cos(g / 12 + 1)], 13); punto(x, 540, 530, 13); }
const letras = [[[[210, 1010], [300, 700], [330, 690], [420, 1040]], [[240, 900], [330, 880], [400, 905]]], [[[620, 830], [560, 790], [490, 850], [500, 960], [590, 985], [630, 880]], [[640, 780], [625, 900], [668, 1000]]], [[[760, 760], [752, 900], [770, 1030]], [[756, 770], [850, 730], [890, 810], [840, 880], [765, 890]], [[800, 892], [850, 960], [930, 1010]]]].map((l) => trazar(l));
/** Hoja del intento: k letras, borra 0..1, rota 0..1 */
function intento(x, t, { k = 1, borra = 0, rota = 0 } = {}) {
  const hojaD = () => { x.fillStyle = '#fff'; x.fillRect(110, 420, 860, 1000); x.strokeStyle = 'rgba(80,140,205,.5)'; x.lineWidth = 5; for (let i = 0; i < 7; i++) { x.beginPath(); x.moveTo(110, 560 + i * 130); x.lineTo(970, 560 + i * 130); x.stroke(); } x.strokeStyle = 'rgba(230,80,100,.6)'; x.beginPath(); x.moveTo(180, 420); x.lineTo(180, 1420); x.stroke();
    let p = null; letras.forEach((l, i) => { const q = lim(k * 3 - i); if (q > 0) { const z = pinta(x, l, q, { color: '#3A3F63', ancho: 21, alfa: 1 - borra * .72 }); if (q < 1) p = z; } });
    if (borra > 0) for (let i = 0; i < 26 * borra; i++) { x.fillStyle = `rgba(90,95,130,${.05 + .04 * (i % 3)})`; x.beginPath(); x.ellipse(250 + (i * 137) % 600, 740 + (i * 71) % 270, 110, 34, -.25, 0, 7); x.fill(); } x.strokeStyle = TINTA; x.lineWidth = 11; x.lineJoin = 'round'; x.strokeRect(110, 420, 860, 1000); return p; };
  if (!rota) { const p = hojaD(); if (p) lapiz(x, p[0], p[1], { e: 1, ang: -.86 }); return; }
  const z = Array.from({ length: 13 }, (_, i) => [540 + (i % 2 ? 46 : -40) + 14 * Math.sin(i * 5), 400 + i * 87]); for (const s of [-1, 1]) { x.save(); x.translate(s * 210 * rota, 120 * rota * rota); x.translate(540, 1420); x.rotate(s * .2 * rota); x.translate(-540, -1420); x.beginPath(); z.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.lineTo(s * 2000 + 540, 1500); x.lineTo(s * 2000 + 540, 300); x.closePath(); x.save(); x.clip(); hojaD(); x.restore(); x.strokeStyle = TINTA; x.lineWidth = 10; x.lineJoin = 'round'; x.beginPath(); z.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.stroke(); x.restore(); }
}
function llanto(x, t, u) {
  for (const [X, Y] of [[380, 918], [745, 868]]) for (const s of [-1, 1]) { const k = lim(u * 3), a = [X + s * 46, Y], b = [X + s * (46 + 150 * k), Y + 300 * k], m = [X + s * (60 + 110 * k), Y - 110 * k]; arco(x, a, m, b, 40); arco(x, a, m, b, 22, AGUA); x.save(); x.setLineDash([26, 40]); x.lineDashOffset = -t * 420; arco(x, a, m, b, 8, '#D8F0FF'); x.restore(); }
  const y = 1960 - 560 * suave(lim(u / 1.3)); x.fillStyle = 'rgba(74,168,240,.82)'; x.beginPath(); x.moveTo(-200, y); for (let X = -200; X <= 1300; X += 40) x.lineTo(X, y + 16 * Math.sin(X * .018 + t * 7)); x.lineTo(1300, 2400); x.lineTo(-200, 2400); x.fill(); x.strokeStyle = TINTA; x.lineWidth = 11; x.beginPath(); for (let X = -200; X <= 1300; X += 40) x.lineTo(X, y + 16 * Math.sin(X * .018 + t * 7)); x.stroke();
}
export async function crear(E) {
  const tareas = await foto('tareas'), cuad = await recorte('cuaderno'), S = agrupar(E.tiempos, { tam: 86 }), { L, F, T } = E;
  const papel = hoja(W + 240, H + 240, { base: [255, 253, 248] }), D = { A: { d: trazar(A, true), n: 'A' }, B: { d: trazar(B), n: 'B' }, C: { d: trazar(CC), n: 'C' } };
  // hoja con el surco ya hundido, una por letra
  Object.values(D).forEach(o => { const c = lienzo(W + 240, H + 240), x = c.getContext('2d'); x.drawImage(papel, 0, 0); x.translate(120, 120); x.strokeStyle = 'rgba(80,140,205,.45)'; x.lineWidth = 5; [455, 1305].forEach(y => { x.beginPath(); x.moveTo(-120, y); x.lineTo(W + 120, y); x.stroke(); }); x.setLineDash([22, 20]); x.beginPath(); x.moveTo(-120, 880); x.lineTo(W + 120, 880); x.stroke(); x.setLineDash([]); surco(x, o.d, 92); o.c = c; });
  const crema = hoja(W, H, { base: [251, 243, 226] });
  const tTres = T('Tres') - .15, tBor = L(1) - .1, tRom = T('rompió') - .2, tLlo = T('lloraron') - .3, tPru = L(2) - .12, tRep = T('deja') - .15, tHund = L(3) - .12, tLapiz = T('lápiz') - .35, tTinta = L(4) - .12, tMire = T('Mire') - .05, tOtra = L(5) - .12, r2 = T('misma') - .2, r3 = T('otra') - .1, r4 = T('otra', 2) - .15, tCua = L(6) - .12, tFin = L(7) - .12;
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
    { a: 0, dibuja: (x, u, t) => { x.drawImage(crema, 0, 0); cam(x, 1.0 + u * .07, 540, 960, 0, () => { mesa(x, Math.min(1, .35 + u * 1.8), t); if (u > .25) { cosas(x, 1 + Math.floor(u * 2.2)); caras(x, t); reloj(x, t); } }); } },
    { a: tTres, entra: 'zoom', dibuja: (x, u, t) => { x.drawImage(crema, 0, 0); cam(x, 1.06 + u * .05, 560, 930, -.05 + u * .02, () => intento(x, t, { k: lim(.2 + u / 1.0) })); } },
    { a: tBor, entra: 'barrido', dibuja: (x, u, t) => { x.drawImage(crema, 0, 0); const s = Math.sin(t * 24); cam(x, 1.28, 540 + s * 6, 900, .04, () => { intento(x, t, { borra: lim(u / .7) }); x.save(); x.translate(520 + 250 * s, 880 + 90 * Math.sin(t * 9)); x.rotate(-.5); x.fillStyle = '#FF8FA8'; x.strokeStyle = TINTA; x.lineWidth = 11; redondo(x, -120, -56, 240, 112, 30); x.fill(); x.stroke(); x.fillStyle = '#5B8DEF'; redondo(x, 10, -56, 110, 112, 30); x.fill(); x.stroke(); x.restore(); }); } },
    { a: tRom, entra: 'corte', dibuja: (x, u, t) => { x.drawImage(crema, 0, 0); const [a, b] = golpe(u, 22, .5); cam(x, 1.1, 540 + a, 920 + b, 0, () => intento(x, t, { borra: 1, rota: saleFuerte(lim((u - .06) / .55)) + u * .05 })); } },
    { a: tLlo, entra: 'zoom', dibuja: (x, u, t) => { x.drawImage(crema, 0, 0); cam(x, 1.12 + u * .04, 560, 1000, .012 * Math.sin(t * 20), () => { mesa(x, 1, t); cosas(x); caras(x, t, 1); reloj(x, t * 2); llanto(x, t, u); }); } },
    { a: tPru, entra: 'flash', d: .3, dibuja: (x, u, t) => macro(x, u, t, { borra: 1, pluma: false, z: 1.0 + u * .08, giro: -.05 + u * .02, luz: .1 + u * .3 }) },
    { a: tRep, entra: 'barrido', dibuja: (x, u) => tareas.pinta(x, { cx: .3, cy: .68, z: 2.35 + u * .15, px: -.03 + u * .03, dol: .06 * u, luz: 1.08 }) },
    { a: tHund, entra: 'zoom', dibuja: (x, u, t) => macro(x, u, t, { borra: 1, pluma: false, z: 2.3 + u * .12, cx: mezcla(420, 640, suave(u / 2)), cy: mezcla(1080, 760, suave(u / 2)), giro: .22 - u * .04, luz: u * .55 - .1 }) },
    { a: tLapiz, entra: 'barrido', dibuja: (x, u, t) => macro(x, u, t, { k: suave(lim(u / 1.35)), z: 1.35 + u * .1, cx: 560, cy: 900, giro: .04, luz: .3 }) },
    { a: tTinta, entra: 'corte', dibuja: (x, u, t) => macro(x, u, t, { L: 'B', borra: lim((t - tMire) / .85), pluma: false, z: 1.12 + u * .1, giro: .05, luz: .5 }) },
    { a: tOtra, entra: 'sube', dibuja: vuelta('A', r2 - tOtra) }, { a: r2, entra: 'corte', dibuja: vuelta('B', r3 - r2) }, { a: r3, entra: 'corte', dibuja: vuelta('C', r4 - r3) }, { a: r4, entra: 'corte', dibuja: vuelta('A', tCua - r4) },
    { a: tCua, entra: 'sube', dibuja: (x, u) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#BFE6F5'); g.addColorStop(.62, '#EAF7EE'); g.addColorStop(.63, '#F3D9A9'); g.addColorStop(1, '#E2B873'); x.fillStyle = g; x.fillRect(0, 0, W, H); const s = x.createRadialGradient(540, 620, 20, 540, 620, 620); s.addColorStop(0, 'rgba(255,255,255,.95)'); s.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = s; x.fillRect(0, 0, W, H); const k = Math.min(1.04, resorte(u, .05, 2.8, .55)); x.save(); x.translate(540, 1010); x.scale(k * (1 + u * .015), k * (1 + u * .015)); producto(x, cuad, 0, 0, 1060, { sombra: 0, giro: Math.sin(u * 1.4) * .012 }); x.restore(); } },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => tareas.pinta(x, { cx: .5, cy: .55, z: 1.12 + u * .09, px: .03 - u * .025, dol: .05 * u, luz: 1.07 }) },
    { a: E.dura - .55, entra: 'zoom', dibuja: (x, u, t) => macro(x, u, t, { k: 1, borra: 0, pluma: false, z: 1.0, giro: -.05, luz: .2 }) },
  ]);
  return {
    fondo: ed, vineta: .16,
    encima(x, t) {
      if (t < tTres) pastilla(x, `${String(Math.min(60, Math.round(t / (tTres - .4) * 60))).padStart(2, '0')} min`, 540, 290, 92, { fondo: '#E5405E', color: '#fff', k: resorte(t, .1, 3, .6), giro: -.03 });
      if (t >= tMire && t < tOtra) pastilla(x, 'video acelerado', 540, 330, 44, { fondo: 'rgba(28,42,107,.82)', color: '#fff', peso: 700, k: paso(t, tMire, .2, sale) });
      if (t >= tOtra && t < tCua) { const n = t < r2 ? 1 : t < r3 ? 2 : t < r4 ? 3 : 4, u = t - [tOtra, r2, r3, r4][n - 1], k = Math.min(1.1, resorte(u + .03, 0, 3.8, .5)); x.save(); x.translate(850, 330); x.rotate(.08); x.scale(k, k); borde(x, '×' + n, 0, 0, 210, { color: '#FF5C93', linea: '#fff', g: .16, fuente: 'Unbounded', sombra: .3 }); x.restore(); }
      if (t >= tCua && t < tFin) nombres.forEach(([p, c], i) => pastilla(x, p[0].toUpperCase() + p.slice(1), [300, 780, 300, 780][i], [330, 330, 470, 470][i], 74, { fondo: c, color: '#fff', k: resorte(t, T(p, p === 'letras' ? 3 : 1) - .08, 3.4, .5), giro: [-.04, .03, .03, -.03][i] }));
      if (t < E.dura - .5) subtitulos(x, S, t, { y: 1450, linea: '#17245E', activo: '#FFD23F' });
      if (t > tFin && t < E.dura - .5) marca(x, resorte(t, F(7) - .8, 3, .65), { y: 1585, fondo: '#FF5C93', color: '#fff', txt: 'TU MARCA · Cuaderno mágico' });
    },
    musica: { estilo: 'tarde', tono: 60, bpm: 92, semilla: 84, vol: 1 },
    sonidos: [{ t: .05, tipo: 'lapiz', n: 3, vol: .8 }, { t: .8, tipo: 'tic', vol: .7 }, { t: 1.1, tipo: 'tac', vol: .7 }, { t: 1.4, tipo: 'tic', vol: .7 }, { t: tTres, tipo: 'lapiz', n: 3, vol: .9 }, { t: tBor, tipo: 'borrar', vol: .9 }, { t: tBor + .35, tipo: 'borrar', vol: .8 }, { t: tRom, tipo: 'pagina', vol: 1.2 }, { t: tRom + .06, tipo: 'impacto', vol: .5 }, { t: tLlo, tipo: 'vaso', vol: .8 }, { t: tPru, tipo: 'campana', vol: .5 }, { t: tRep - .05, tipo: 'aire', vol: .7 }, { t: tHund - .06, tipo: 'aire', vol: .8 }, { t: tLapiz, tipo: 'lapiz', n: 2, vol: .9 }, { t: tTinta, tipo: 'tac', vol: .7 }, { t: tMire, tipo: 'borrar', vol: .6 }, { t: tMire + .2, tipo: 'estrellas', vol: .7 }, ...[tOtra, r2, r3, r4].flatMap(t => [{ t, tipo: 'pop', vol: .8 }, { t: t + .04, tipo: 'lapiz', n: 1, vol: .8 }]), { t: tCua - .06, tipo: 'aire', vol: .8 }, ...nombres.map(([p]) => ({ t: T(p, p === 'letras' ? 3 : 1) - .06, tipo: 'pop', vol: .8 })), { t: tFin - .06, tipo: 'aire', vol: .8 }],
  };
}
