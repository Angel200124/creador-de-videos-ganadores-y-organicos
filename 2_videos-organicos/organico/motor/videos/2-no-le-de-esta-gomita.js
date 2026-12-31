// Lista para guardar: qué mirar en el frasco. Estética de laboratorio limpio, rojo y blanco, números gigantes.
import { foto, clip, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, resorte, paso, mezcla, lim, saleFuerte, sale, suave, W, H } from '../lib/real.js';
export async function crear(E) {
  const [frasco, gomas] = await Promise.all(['frasco', 'macro'].map(n => foto(n))), C = (n, q) => clip(n, q), macro = C('macro', 106), toma = C('toma', 111), gira = C('gira', 106), tapa = C('tapa', 82), dedo = C('dedo', 87), heroe = C('heroe', 72), luz = C('luz', 120), caen = C('caen', 96);
  const S = agrupar(E.tiempos, { tam: 84, peso: 900, ancho: 850 }), { L, F, T } = E, rojo = '#E5263A';
  const t1 = L(1) - .12, tTres = T('tres') - .1, a1 = L(2) - .12, cero = T('cero') - .16, a2 = L(3) - .12, cien = T('Cien') - .1, porc = T('porción') - .55, a3 = L(4) - .12, dos = T('desde', 2) - .1, no = L(5) - .12, tNo = T('compre') - .5, fin = L(6) - .12, volt = T('voltee') - .15;
  const ed = linea([
    { a: 0, dibuja: (x, u) => macro.pinta(x, 1.5 + u * 1.7, { z: 1.05 + u * .22, cy: .52 }) },
    { a: .95, dibuja: (x, u) => { const [a, b] = golpe(u, 20); toma.pinta(x, 1.3 + u * 1.1, { z: 1.5 + u * .15, cx: .5 + a / 900, cy: .52 + b / 900 }); } },
    { a: t1, entra: 'barrido', dibuja: (x, u) => gira.pinta(x, .2 + u * 1.5, { z: 1.08 + u * .08 }) },
    { a: tTres, entra: 'zoom', dibuja: (x, u) => frasco.pinta(x, { cx: .5, cy: .6, z: 1.12 + u * .1, px: -.02 + u * .03, dol: .05 * u }) },
    { a: a1, entra: 'sube', dibuja: (x, u) => caen.pinta(x, .3 + u * 1.2, { z: 1.15 + u * .1, cy: .5 }) },
    { a: a1 + 1.0, dibuja: (x, u) => tapa.pinta(x, 1.3 + u * 1.2, { z: 1.25 + u * .15, cy: .5 }) },
    { a: cero, entra: 'zoom', dibuja: (x, u) => { const [a, b] = golpe(u, 24); frasco.pinta(x, { cx: .495 + a / 6000, cy: .725 + b / 6000, z: 2.75 + u * .18, px: -.014 + u * .02, dol: .04 * u, con: 1.07 }); } },
    { a: a2, entra: 'sube', dibuja: (x, u) => gomas.pinta(x, { cx: mezcla(.36, .5, sale(u / 2)), cy: .7, z: 1.75, px: .04 - u * .035, dol: .06 * u, foc: .5 }) },
    { a: a2 + 1.0, dibuja: (x, u) => gira.pinta(x, 2.6 + u, { z: 1.15 + u * .16, cy: .5 }) },
    { a: cien, entra: 'zoom', dibuja: (x, u) => frasco.pinta(x, { cx: .665, cy: .765, z: 3.4 + u * .2, px: -.012 + u * .014, dol: .04 * u, con: 1.07 }) },
    { a: porc, entra: 'barrido', dibuja: (x, u) => frasco.pinta(x, { cx: .5, cy: .58, z: 1.25 + u * .12, px: .02 - u * .03, dol: .05 * u }) },
    { a: a3, entra: 'sube', dibuja: (x, u) => dedo.pinta(x, .2 + u * 1.1, { z: 1.25 + u * .12, cy: .45, cx: .52 }) },
    { a: dos, entra: 'zoom', dibuja: (x, u) => { const p = frasco.pinta(x, { cx: .69, cy: .655, z: 3.5 + u * .16, px: .012 - u * .014, dol: .04 * u, con: 1.07 }), k = paso(u, .5, .45, suave), [X, Y] = p(.724, .683); if (k) { x.strokeStyle = rojo; x.lineWidth = 20; x.lineCap = 'round'; x.beginPath(); x.ellipse(X, Y, 218, 226, -.2, -1.9, -1.9 + 6.7 * k); x.stroke(); } } },
    { a: no, entra: 'barrido', dibuja: (x, u) => { x.filter = `blur(${26 + 6 * Math.sin(u * 2)}px) grayscale(1) contrast(.8) brightness(.72)`; x.save(); x.translate(540, 960); x.scale(1.12, 1.12); x.translate(-540, -960); frasco.pinta(x, { cx: .5, cy: .58, z: 1.05 + u * .08 }); x.restore(); x.filter = 'none'; } },
    { a: fin, entra: 'flash', dibuja: (x, u) => heroe.pinta(x, .3 + u * .9, { z: 1.12 + u * .1, cy: .56 }) },
    { a: volt, entra: 'barrido', dibuja: (x, u) => gira.pinta(x, .5 + u * 1.05, { z: 1.06 + u * .05 }) },
  ]);
  const pasos = [[a1, 'Azúcar', cero + .75, 'Cero'], [a2, 'Magnesio', cien + 1.0, '100 mg'], [a3, 'Edad', dos + 1, '2+ años']];
  return {
    fondo: ed, vineta: .3,
    encima(x, t) {
      if (t > .1 && t < t1 - .02) { const k = Math.min(1.08, resorte(t, .12, 3.6, .5)); x.save(); x.translate(540, 470); x.rotate(-.05); x.scale(k, k); borde(x, 'NO', 0, 0, 330, { color: rojo, linea: '#fff', g: .11, fuente: 'Unbounded', sombra: .5 }); x.restore(); }
      if (t >= tTres && t < tTres + .75) [1, 2, 3].forEach(i => { const k = Math.min(1.1, resorte(t, tTres + .08 + i * .12, 3.6, .5)); if (k <= 0) return; x.save(); x.translate(300 + (i - 1) * 240, 330); x.scale(k, k); x.fillStyle = rojo; x.beginPath(); x.arc(0, 0, 92, 0, 7); x.fill(); x.fillStyle = '#fff'; x.font = '800 104px Unbounded'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(i, 0, 6); x.restore(); });
      if (t >= tTres + .75 && t < no) pasos.forEach(([a, n, ok, v], i) => { // respuestas tapadas: se destapan una a una y nadie se va antes de la última
        const X = 60 + i * 325, w = 310, act = t >= a && (i === 2 || t < pasos[i + 1][0]), k = Math.min(1.04, resorte(t, tTres + .8 + i * .08, 3.4, .6)), u = lim((t - ok) / .36), q = saleFuerte(u); if (k <= 0) return;
        x.save(); x.translate(X + w / 2, 300); x.scale(k * (act ? 1.04 : 1), k * (act ? 1.04 : 1)); x.textAlign = 'center'; x.textBaseline = 'middle';
        x.shadowColor = 'rgba(0,0,0,.3)'; x.shadowBlur = 22; x.fillStyle = '#fff'; redondo(x, -w / 2, -92, w, 184, 34); x.fill(); x.shadowColor = 'transparent';
        x.fillStyle = act ? rojo : '#5B6075'; x.font = '800 42px Gabarito'; x.fillText(`${i + 1}. ${n}`, 0, -50);
        x.fillStyle = '#1B8F4D'; x.font = '900 66px Gabarito'; if (u > 0) x.fillText(v, 0, 34);
        if (u < 1) { x.globalAlpha = 1 - q * q; x.translate(q * 130, 32 - q * 120); x.rotate(q * .5 + (act ? .012 * Math.sin(t * 22) : 0)); x.fillStyle = act ? rojo : '#C9CDDA'; redondo(x, -w / 2 + 16, -42, w - 32, 88, 22); x.fill(); x.fillStyle = '#fff'; x.font = '900 62px Gabarito'; x.fillText('?', 0, 6); }
        x.restore(); });
      if (t >= cero + .1 && t < a2) { const k = Math.min(1.08, resorte(t, cero + .14, 3.2, .5)); x.save(); x.translate(540, 610); x.scale(k, k); borde(x, '0', -150, 0, 330, { color: '#fff', linea: rojo, g: .12, fuente: 'Unbounded', sombra: .4 }); borde(x, 'azúcar', 160, 60, 118, { color: '#fff', linea: rojo, g: .2, sombra: .4 }); x.restore(); }
      if (t >= cien + .05 && t < porc) { const v = Math.round(100 * saleFuerte((t - cien) / .7)), k = Math.min(1.05, resorte(t, cien + .05, 3.4, .55)); x.save(); x.translate(540, 585); x.scale(k, k); borde(x, String(v), -70, 0, 270, { color: '#fff', linea: '#D9601A', g: .12, fuente: 'Unbounded', sombra: .4 }); borde(x, 'mg', 340, 55, 120, { color: '#fff', linea: '#D9601A', g: .2, sombra: .4 }); x.restore(); }
      if (t >= dos + .3 && t < no) { const k = Math.min(1.05, resorte(t, dos + .5, 3.4, .55)); if (k > 0) { x.save(); x.translate(540, 500); x.scale(k, k); borde(x, 'Desde 2 años', 0, 0, 132, { color: '#fff', linea: '#1677B8', g: .2, sombra: .4 }); x.restore(); } }
      if (t >= no && t < fin) { const k = resorte(t, no + .15, 3.2, .55); if (k > 0) { x.save(); x.translate(540, 900); x.scale(k, k); borde(x, '¿?', 0, 0, 340, { color: '#fff', g: 0, fuente: 'Unbounded', sombra: .5 }); x.restore(); }
        const q = paso(t, tNo, .3, saleFuerte); if (q) { x.strokeStyle = rojo; x.lineWidth = 78; x.lineCap = 'round'; const s = 250; x.lineCap = 'round'; x.beginPath(); x.moveTo(540 - s, 900 - s); const a = lim(q * 2), b = lim(q * 2 - 1); x.lineTo(540 - s + 2 * s * a, 900 - s + 2 * s * a); x.stroke(); if (b) { x.beginPath(); x.moveTo(540 + s, 900 - s); x.lineTo(540 + s - 2 * s * b, 900 - s + 2 * s * b); x.stroke(); } } }
      if (t >= fin) { const k = Math.min(1.05, resorte(t, fin + .14, 3, .6)); if (k > 0) { // ficha para guardar o capturar
        x.save(); x.translate(540, 480); x.scale(k, k); x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 40; x.fillStyle = '#fff'; redondo(x, -430, -255, 860, 510, 48); x.fill(); x.shadowColor = 'transparent';
        x.fillStyle = rojo; redondo(x, -430, -255, 860, 118, [48, 48, 0, 0]); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '900 60px Gabarito'; x.fillText('Antes de comprar, mire:', 0, -192);
        pasos.forEach(([, n, , v], i) => { const e = Math.min(1.03, resorte(t, fin + .35 + i * .13, 3.4, .6)); if (e <= 0) return; const Y = -72 + i * 118; x.save(); x.translate(0, Y); x.scale(e, e); x.textAlign = 'left'; x.fillStyle = '#1B8F4D'; x.beginPath(); x.arc(-350, 0, 34, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 9; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(-365, 1); x.lineTo(-354, 13); x.lineTo(-334, -12); x.stroke(); x.fillStyle = '#23263A'; x.font = '700 58px Gabarito'; x.fillText(n, -290, 3); x.textAlign = 'right'; x.font = '900 64px Gabarito'; x.fillText(v, 375, 3); x.restore(); });
        x.restore(); } }
      subtitulos(x, S, t, { estilo: 'caja', activo: rojo, tinta: '#fff', y: 1440 });
      if (t > fin) marca(x, resorte(t, F(6) - .6, 3, .65), { y: 1590, fondo: rojo, color: '#fff' });
    },
    musica: { estilo: 'pop', tono: 60, bpm: 122, semilla: 82, vol: .8 },
    sonidos: [{ t: .1, tipo: 'bocina', vol: .4 }, { t: .12, tipo: 'impacto', vol: .7 }, { t: .95, tipo: 'sello', vol: .5 }, ...[t1, a1, a2, a3, no, volt].map(t => ({ t: t - .06, tipo: 'aire', vol: .8 })), ...[1, 2, 3].map(i => ({ t: tTres + .08 + i * .12, tipo: 'pop', vol: .8 })), { t: cero + .14, tipo: 'impacto', vol: .7 }, ...[0, 1, 2, 3, 4, 5, 6].map(i => ({ t: cien + i * .08, tipo: 'tic', vol: .6 })), { t: cien + .7, tipo: 'campana', vol: .5 }, { t: dos + .5, tipo: 'marcador', n: 1, vol: .7 }, { t: tNo, tipo: 'sello', vol: 1 }, { t: tNo + .16, tipo: 'sello', vol: 1 }, ...pasos.map(p => ({ t: p[2], tipo: 'tarjeta', vol: .9 })), { t: fin + .18, tipo: 'pop', vol: .8 }, ...[0, 1, 2].map(i => ({ t: fin + .35 + i * .13, tipo: 'tic', vol: .7 })), { t: fin + .75, tipo: 'estrellas', vol: .5 }],
  };
}
