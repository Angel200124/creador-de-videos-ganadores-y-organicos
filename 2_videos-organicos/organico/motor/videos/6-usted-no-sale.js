// Emotivo: la mamá nunca sale en las fotos porque ella las toma. Fotos reales, búsqueda en el celular y foto revelada.
import { foto, clip, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, recorte, producto, resorte, paso, mezcla, lim, saleFuerte, sale, suave, lienzo, W, H } from '../lib/real.js';
export async function crear(E) {
  const [des, tar, dib, est, bal, cama] = await Promise.all(['desayuno', 'tareas', 'dibujo', 'estrellas', 'fotos', 'salto-cama'].map(n => foto(n))), cam = await recorte('camara'), pas = clip('pasillo', 149);
  const S = agrupar(E.tiempos, { tam: 80, fuente: 'Figtree', peso: 800, ancho: 860 }), { L, F, T } = E;
  // recortes cuadrados fijos para la galería y la pantalla de la cámara
  const mini = (f, o, w = 420, h = 420) => { const c = lienzo(w, h); f.pinta(c.getContext('2d'), { ...o, w, h }); return c; };
  const M = [mini(des, { cx: .31, cy: .52, z: 2.1 }), mini(tar, { cx: .6, cy: .42, z: 1.7 }), mini(dib, { cx: .66, cy: .34, z: 1.8 }), mini(est, { cx: .3, cy: .64, z: 1.9 }), mini(cama, { cx: .37, cy: .3, z: 2 }), mini(dib, { cx: .45, cy: .6, z: 1.5 }), mini(tar, { cx: .3, cy: .72, z: 2.2 }), mini(des, { cx: .42, cy: .7, z: 2.6 }), mini(cama, { cx: .4, cy: .5, z: 1.5 }), mini(est, { cx: .68, cy: .6, z: 2.4 }), mini(tar, { cx: .62, cy: .36, z: 2.6 }), mini(dib, { cx: .7, cy: .3, z: 2.8 })];
  const mama = mini(bal, { cx: .71, cy: .39, z: 2.55 }, 900, 900), mama43 = mini(bal, { cx: .7, cy: .38, z: 2.5 }, 860, 764), dib43 = mini(dib, { cx: .6, cy: .45, z: 1.3 }, 860, 764), tar43 = mini(tar, { cx: .55, cy: .5, z: 1.3 }, 860, 764);
  const q = [0, .55, 1.08, 1.6], tCel = L(1) - .13, tDes = L(2) - .1, tTar = T('tarea') - .28, tHora = T('hora') - .22, tTodos = T('Están') - .1, tMenos = T('menos') - .08, tPor = L(3) - .12, tDia = L(4) - .12, tPrest = T('préstele') - .12, tTam = L(5) - .12, tFot = T('fotos', 2) - .05, tVid = T('videos') - .12, tPan = T('ve') - .25, tMire = L(6) - .12, rev = T('ve', 2) - .1, tFin = L(7) - .12;
  function marcoFoto(x, u) { const k = Math.max(0, 1 - u / .16); x.strokeStyle = '#fff'; x.lineWidth = 34; x.strokeRect(17, 17, W - 34, H - 34); if (k) { x.fillStyle = `rgba(255,255,255,${k * .85})`; x.fillRect(0, 0, W, H); } }
  function visor(x, X, Y, w, h, t, a = 1) { x.save(); x.globalAlpha = a; x.strokeStyle = '#fff'; x.lineWidth = 11; x.lineCap = 'round'; const e = 74; [[X, Y, 1, 1], [X + w, Y, -1, 1], [X, Y + h, 1, -1], [X + w, Y + h, -1, -1]].forEach(([a, b, c, d]) => { x.beginPath(); x.moveTo(a, b + d * e); x.lineTo(a, b); x.lineTo(a + c * e, b); x.stroke(); }); x.restore(); }
  function celular(x, u, t) {
    const f = x.createLinearGradient(0, 0, W, H); f.addColorStop(0, '#F6D9C8'); f.addColorStop(1, '#E7A98F'); x.fillStyle = f; x.fillRect(0, 0, W, H);
    const k = Math.min(1.02, resorte(u + .06, 0, 2.8, .62)); x.save(); x.translate(540, 830 + (1 - k) * 900); x.rotate(-.035 + u * .012); x.scale(.86 + u * .03, .86 + u * .03); x.shadowColor = 'rgba(80,30,20,.5)'; x.shadowBlur = 80; x.shadowOffsetY = 40; x.fillStyle = '#14141A'; redondo(x, -400, -760, 800, 1560, 96); x.fill(); x.shadowColor = 'transparent'; x.save(); redondo(x, -374, -734, 748, 1508, 74); x.clip(); x.fillStyle = '#fff'; x.fillRect(-374, -734, 748, 1508);
    x.fillStyle = '#14141A'; redondo(x, -105, -712, 210, 46, 23); x.fill(); x.textBaseline = 'middle'; x.textAlign = 'left'; x.font = '800 62px Figtree'; x.fillStyle = '#1A1A22'; x.fillText('Galería', -330, -590);
    x.fillStyle = '#EFEFF4'; redondo(x, -336, -530, 672, 96, 48); x.fill(); x.strokeStyle = '#8B8B99'; x.lineWidth = 7; x.beginPath(); x.arc(-282, -486, 17, 0, 7); x.moveTo(-269, -473); x.lineTo(-256, -460); x.stroke();
    const n = lim(Math.floor((u - .16) / .07), 0, 4), txt = 'mamá'.slice(0, n), ok = u > .6; x.font = '600 48px Figtree'; x.fillStyle = n ? '#1A1A22' : '#9A9AA8'; x.fillText(n ? txt : 'Buscar', -232, -480); if (Math.floor(t * 3) % 2 && n) { x.fillStyle = '#3478F6'; x.fillRect(-226 + x.measureText(txt).width, -506, 5, 52); }
    if (!ok) M.forEach((m, i) => { const a = 236, X = -354 + (i % 3) * (a + 0), Y0 = -390 + (i / 3 | 0) * a; x.drawImage(m, X, Y0, a - 8, a - 8); });
    else { const r = Math.min(1.06, resorte(u, .6, 3.4, .5)); x.save(); x.translate(0, 60); x.scale(r, r); x.textAlign = 'center'; x.fillStyle = '#E2543F'; x.font = '800 300px Figtree'; x.fillText('0', 0, -70); x.fillStyle = '#1A1A22'; x.font = '800 74px Figtree'; x.fillText('fotos de mamá', 0, 120); x.restore(); }
    x.restore(); x.restore();
  }
  function camara(x, u, t) {
    const cer = suave(lim((t - tPan) / .7)), f = x.createRadialGradient(540, 760, 60, 540, 900, 1300); f.addColorStop(0, '#FFF1EC'); f.addColorStop(1, '#F2A9A6'); x.fillStyle = f; x.fillRect(0, 0, W, H);
    const k = Math.min(1.03, resorte(u + .05, 0, 2.8, .55)), e = 1.12 * k * (1 + u * .02) + cer * 1.05, cxp = mezcla(450, 325, cer), cyp = mezcla(450, 505, cer); x.save(); x.translate(540, mezcla(860, 800, cer)); x.rotate(-.03 + Math.sin(u * 1.5) * .018); x.scale(e, e); x.translate(-cxp, -cyp); producto(x, cam, 450, 450, 900, { sombra: 0 });
    x.save(); x.transform(344 / 860, 20 / 860, 0, 306 / 764, 153, 344); x.beginPath(); x.rect(0, 0, 860, 764); x.clip();
    if (t >= tVid && t < tPan) { x.save(); x.scale(860 / W, 860 / W); x.translate(0, -430); pas.pinta(x, .4 + (t - tVid) * 1.1); x.restore(); if (Math.floor(t * 3) % 2 === 0) { x.fillStyle = '#FF2E3E'; x.beginPath(); x.arc(80, 80, 28, 0, 7); x.fill(); } x.fillStyle = '#fff'; x.font = '800 64px Figtree'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText('REC', 126, 84); }
    else { const n = t < tFot ? dib43 : t < tVid ? tar43 : mama43; x.drawImage(n, 0, 0); const fl = Math.min(Math.abs(t - tFot) < .5 && t >= tFot ? (t - tFot) / .3 : 9, t >= tPan ? (t - tPan) / .3 : 9); if (fl < 1) { x.fillStyle = `rgba(255,255,255,${1 - fl})`; x.fillRect(0, 0, 860, 764); } }
    const br = x.createLinearGradient(0, 0, 860, 764); br.addColorStop(0, 'rgba(255,255,255,.2)'); br.addColorStop(.42, 'rgba(255,255,255,.02)'); br.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = br; x.fillRect(0, 0, 860, 764); x.restore(); x.restore();
  }
  function revelada(x, u, t) { // foto de papel que se revela
    bal.pinta(x, { cx: .62, cy: .5, z: 1.5 + u * .04, px: .02 - u * .02, luz: .5, sat: .8 }); x.fillStyle = 'rgba(48,24,26,.35)'; x.fillRect(0, 0, W, H);
    const v = t - rev, k = Math.min(1.03, resorte(u + .04, 0, 2.6, .6)); x.save(); x.translate(540, 830 + (1 - k) * 1000); x.rotate(-.05 + u * .018); x.scale(1 + u * .04, 1 + u * .04); x.shadowColor = 'rgba(0,0,0,.55)'; x.shadowBlur = 70; x.shadowOffsetY = 34; x.fillStyle = '#FFFDF8'; x.fillRect(-440, -470, 880, 1060); x.shadowColor = 'transparent'; const r = suave(lim((v + .25) / .75)); x.fillStyle = '#2B2A30'; x.fillRect(-392, -422, 784, 784); x.globalAlpha = r; x.filter = `sepia(${1 - r}) brightness(${1.35 - .35 * r})`; x.drawImage(mama, -392, -422, 784, 784); x.filter = 'none'; x.globalAlpha = 1; x.font = '800 78px Figtree'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#B4473A'; x.globalAlpha = lim((v - .1) * 4); x.fillText('mi mamá', 0, 476); x.restore();
  }
  const R = [.03, .345, .49, .475]; // zona de la hija dentro de la foto del desayuno
  const ed = linea([
    { a: q[0], dibuja: (x, u) => { des.pinta(x, { cx: .3, cy: .5, z: 2.1 + u * .2, px: -.01, dol: .05 * u }); marcoFoto(x, u + .08); } },
    { a: q[1], dibuja: (x, u) => { tar.pinta(x, { cx: .62, cy: .4, z: 1.75 + u * .2, dol: .05 * u }); marcoFoto(x, u); } },
    { a: q[2], dibuja: (x, u) => { dib.pinta(x, { cx: .66, cy: .37, z: 1.9 + u * .2, dol: .05 * u }); marcoFoto(x, u); } },
    { a: q[3], dibuja: (x, u) => { cama.pinta(x, { cx: .36, cy: .34, z: 1.8 + u * .2, dol: .05 * u }); marcoFoto(x, u); } },
    { a: tCel, entra: 'sube', dibuja: celular },
    { a: tDes, entra: 'zoom', dibuja: (x, u) => { des.pinta(x, { cx: .28, cy: .56, z: 1.95 + u * .14, px: .015 - u * .015, dol: .05 * u, luz: 1.05 }); } },
    { a: tTar, entra: 'barrido', dibuja: (x, u) => tar.pinta(x, { cx: .5, cy: .52, z: 1.4 + u * .14, px: -.02 + u * .02, dol: .05 * u, luz: 1.05 }) },
    { a: tHora, entra: 'barrido', dibuja: (x, u) => est.pinta(x, { cx: .34, cy: .56, z: 1.5 + u * .12, px: .02 - u * .02, dol: .05 * u, luz: 1.18 }) },
    { a: tTodos, entra: 'barrido', dibuja: (x, u, t) => { const k = suave(lim((t - tMenos) / .5)), o = { cx: mezcla(.36, .46, k), cy: .46, z: mezcla(1.75, 1.32, k), px: 0 }, p = des.pinta(x, { ...o, luz: 1.04 }), [X, Y] = p(R[0], R[1]), [X2, Y2] = p(R[0] + R[2], R[1] + R[3]), a = Math.max(24, X), w = X2 - a, h = Y2 - Y; x.save(); x.fillStyle = `rgba(12,10,20,${.66 * k})`; x.beginPath(); x.rect(0, 0, W, H); x.rect(a, Y, w, h); x.fill('evenodd'); x.restore(); visor(x, a, Y, w, h, t, lim(u * 5)); } },
    { a: tPor, entra: 'zoom', dibuja: (x, u) => des.pinta(x, { cx: .66, cy: .33, z: 2.0 + u * .16, px: -.02 + u * .02, dol: .06 * u, luz: 1.06 }) },
    { a: tDia, entra: 'barrido', dibuja: (x, u) => bal.pinta(x, { cx: .5, cy: .52, z: 2.5 - u * .1, px: .02 - u * .025, dol: .04 * u, luz: 1.08 }) },
    { a: tPrest, entra: 'zoom', dibuja: (x, u) => bal.pinta(x, { cx: .5, cy: .5, z: 1.3 - u * .06, px: -.035 + u * .035, dol: .05 * u, luz: 1.1 }) },
    { a: tTam, entra: 'sube', dibuja: camara },
    { a: tMire, entra: 'flash', dibuja: revelada },
    { a: tFin, entra: 'funde', dibuja: (x, u) => bal.pinta(x, { cx: .56, cy: .46, z: 1.36 + u * .07, px: .03 - u * .025, dol: .05 * u, luz: 1.12 }) },
  ]);
  return {
    fondo: ed, vineta: .34, grano: .06,
    encima(x, t) {
      if (t >= tMenos && t < tPor) pastilla(x, 'usted, afuera', 830, 790, 62, { fondo: '#fff', color: '#B4473A', k: resorte(t, T('usted', 2) - .05, 3, .6), giro: .025 });
      if (t >= tTam && t < tPan) { pastilla(x, 'Fotos', 330, 330, 74, { fondo: '#fff', color: '#B4473A', k: resorte(t, tFot, 3.2, .55), giro: -.03 }); pastilla(x, 'Videos', 720, 330, 74, { fondo: '#B4473A', color: '#fff', k: resorte(t, tVid + .05, 3.2, .55), giro: .03 }); }
      const claro = (t >= tCel && t < tDes) || (t >= tTam && t < tMire); subtitulos(x, S, t, claro ? { y: t < tDes ? 1580 : 1440, estilo: 'cinta', linea: '#fff', color: '#4A1C22', activo: '#D2452F' } : { y: 1480, estilo: 'suave', activo: '#FFD9A0' });
      if (t > tFin) marca(x, resorte(t, F(7) - .7, 2.4, .8), { y: 1600, fondo: '#fff', color: '#B4473A', txt: 'TU MARCA · Cámara para niños' });
    },
    musica: { estilo: 'piano', tono: 60, bpm: 78, semilla: 86, vol: 1.25 },
    sonidos: [...q.map(t => ({ t: t + .01, tipo: 'interruptor', vol: .7 })), { t: tCel - .06, tipo: 'aire', vol: .6 }, ...[0, 1, 2, 3].map(i => ({ t: tCel + .23 + i * .07, tipo: 'tic', vol: .6 })), { t: tCel + .6, tipo: 'tac', vol: .8 }, ...[tTar, tHora, tDia].map(t => ({ t: t - .06, tipo: 'aire', vol: .5 })), { t: tFot, tipo: 'interruptor', vol: 1 }, { t: tVid + .05, tipo: 'pop', vol: .6 }, { t: tPan, tipo: 'tic', vol: .6 }, { t: tMire, tipo: 'interruptor', vol: 1.1 }, { t: rev, tipo: 'campana', vol: .5 }],
  };
}
