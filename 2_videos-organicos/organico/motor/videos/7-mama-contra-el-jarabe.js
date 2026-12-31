// «Mamá contra el jarabe»: juego de pelea de los noventa en tres asaltos; gana la gomita y entra el frasco real.
import { foto, clip, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, recorte, producto, resorte, mezcla, lim, sale, suave, azar, lienzo, W, H } from '../lib/real.js';

// ---------- pantalla de píxeles gruesos (216 × 384, cada punto se ve de 5) ----------
const PW = 216, PH = 384, cv = lienzo(PW, PH), g = cv.getContext('2d'), R = Math.round;
const b = (X, Y, w, h, c) => { g.fillStyle = c; g.fillRect(R(X), R(Y), R(w), R(h)); };
const disco = (X, Y, r, c, ry = r) => { g.fillStyle = c; for (let j = -R(ry); j <= ry; j++) { const w = R(r * Math.sqrt(Math.max(0, 1 - (j / ry) ** 2))); g.fillRect(R(X) - w, R(Y) + j, w * 2 + 1, 1); } };
const palo = (x0, y0, x1, y1, w, c) => { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0)); g.fillStyle = c; for (let i = 0; i <= n; i++) g.fillRect(R(x0 + (x1 - x0) * i / n - w / 2), R(y0 + (y1 - y0) * i / n - w / 2), w, w); };
const NEGRO = '#1a1026', PIEL = '#e2a272', PIEL2 = '#c47f52', SUELO = 292;
function fondoPelea(t) { // cocina de noche con azulejos, ventana y público de peluches
  b(0, 0, PW, PH, '#2b1b52'); for (let j = 0; j < 12; j++) for (let i = 0; i < 14; i++) b(i * 16 + 1, 84 + j * 16 + 1, 14, 14, (i + j) % 2 ? '#3f2b78' : '#463186');
  b(66, 108, 84, 66, '#8a4b2d'); b(70, 112, 76, 58, '#ff9a5a'); b(70, 134, 76, 36, '#ff6a6a'); disco(122, 138, 11, '#ffe07a'); for (let i = 0; i < 76; i++) { const h = 10 + 9 * Math.sin(i * .11) + 5 * Math.sin(i * .31); b(70 + i, 170 - h, 1, h, '#5b2a6e'); } b(106, 112, 4, 58, '#8a4b2d'); b(66, 174, 84, 5, '#b5683f');
  b(0, 214, PW, 8, '#c9743f'); b(0, 222, PW, 40, '#7a3f2c'); for (let i = 0; i < 5; i++) { b(4 + i * 43, 227, 38, 32, '#96523a'); b(20 + i * 43, 231, 6, 3, '#ffd34d'); }
  [[26, '#e8a13a'], [62, '#e86a8a'], [152, '#6ac6e8'], [190, '#8ae86a']].forEach(([X, c], i) => { const s = R(2 * Math.abs(Math.sin(t * 6 + i))); disco(X, 206 - s, 9, c); disco(X - 7, 198 - s, 3, c); disco(X + 7, 198 - s, 3, c); b(X - 4, 204 - s, 2, 2, NEGRO); b(X + 3, 204 - s, 2, 2, NEGRO); });
  for (let j = 0; j < 14; j++) b(0, 262 + j * 9, PW, 9, j % 2 ? '#a8623a' : '#94542f'); for (let i = -7; i < 14; i++) palo(108 + i * 14, 262, 108 + i * 44, 388, 1, '#6e3a22'); b(0, 262, PW, 2, '#ffd08a');
}
function mama(X, Y, { brazo = 0, atras = 0, mancha = 0, cansada = 0, alegre = 0, t = 0 }) { // mira a la derecha; Y = piso
  const r = R(1.5 * Math.sin(t * 7)), y = Y + (cansada ? 5 : 0), h = X + 3 - atras * 9, k = y - 58 - r;
  disco(X, Y + 1, 19, 'rgba(10,4,20,.45)', 3);
  palo(X - 7, y - 26, X - 11, Y - 3, 8, '#3d5da8'); palo(X + 5, y - 26, X + 11, Y - 3, 8, '#4a6fc2'); b(X - 17, Y - 4, 12, 5, '#fff'); b(X + 6, Y - 4, 13, 5, '#fff');
  palo(X - 7, k + 4, X - 15, k + 20, 6, PIEL2);
  b(X - 12, k - 1, 24, 34, '#3fae7a'); b(X - 12, k - 1, 6, 34, '#2f8a60'); b(X - 6, k - 3, 13, 5, PIEL); if (mancha) { disco(X + 3, k + 13, 8 * mancha, '#8b35c9'); disco(X - 4, k + 20, 4 * mancha, '#8b35c9'); b(X + 5, k + 18, 3, 12 * mancha, '#8b35c9'); }
  disco(h - 9, k - 25, 7, '#2a1512'); disco(h, k - 15, 14, '#2a1512'); disco(h + 3, k - 12, 11, PIEL); b(h - 9, k - 27, 20, 7, '#2a1512'); b(h - 11, k - 22, 6, 18, '#2a1512');
  if (cansada) { b(h + 3, k - 13, 5, 2, NEGRO); b(h + 10, k - 13, 4, 2, NEGRO); b(h + 5, k - 5, 6, 2, '#8a3527'); b(h + 14, k - 20, 3, 5, '#8fd3ff'); } else { b(h + 4, k - 15, 3, 5, NEGRO); b(h + 11, k - 15, 3, 5, NEGRO); if (alegre) { b(h + 4, k - 7, 9, 4, '#8a3527'); b(h + 5, k - 7, 7, 2, '#fff'); } else { b(h + 3, k - 18, 5, 2, '#2a1512'); b(h + 10, k - 18, 5, 2, '#2a1512'); b(h + 6, k - 5, 6, 2, '#8a3527'); } }
  const mx = X + 16 + brazo * 26, my = k + 12 - brazo * 14; palo(X + 6, k + 6, X + 13 + brazo * 10, k + 14 - brazo * 8, 6, '#3fae7a'); palo(X + 13 + brazo * 10, k + 14 - brazo * 8, mx, my, 6, PIEL); disco(mx, my, 4, PIEL); return [mx, my];
}
function nino(X, Y, { boca = 0, infla = 0, salto = 0, contento = 0, brazos = 0, t = 0 }) { // mira a la izquierda
  const r = R(1.5 * Math.sin(t * 8 + 1)), y = Y - salto, k = y - 35 - r;
  disco(X, Y + 1, 15, 'rgba(10,4,20,.45)', 3); palo(X - 5, y - 16, X - 8, y - 3, 7, '#c9493f'); palo(X + 5, y - 16, X + 8, y - 3, 7, '#e25b4f'); b(X - 15, y - 4, 11, 5, '#ffe07a'); b(X + 3, y - 4, 11, 5, '#ffe07a');
  b(X - 10, k + 2, 20, 21, '#ffd23f'); b(X + 5, k + 2, 5, 21, '#d9a51e'); b(X - 10, k + 10, 20, 4, '#e25b4f');
  const br = brazos * 14; palo(X - 8, k + 6, X - 15, k + 14 - br, 5, PIEL); palo(X + 8, k + 6, X + 15, k + 14 - br, 5, PIEL2);
  disco(X, k - 13, 15, '#4a2413'); disco(X - 2, k - 10, 13, PIEL); b(X - 13, k - 27, 25, 8, '#4a2413'); b(X - 4, k - 31, 6, 5, '#4a2413'); b(X + 3, k - 30, 6, 5, '#4a2413');
  if (infla) { disco(X - 12, k - 4, 6 * infla, '#f0b184'); disco(X + 7, k - 4, 6 * infla, '#f0b184'); }
  if (contento) { palo(X - 11, k - 12, X - 8, k - 15, 2, NEGRO); palo(X - 8, k - 15, X - 5, k - 12, 2, NEGRO); palo(X + 1, k - 12, X + 4, k - 15, 2, NEGRO); palo(X + 4, k - 15, X + 7, k - 12, 2, NEGRO); } else { b(X - 10, k - 15, 4, 6, NEGRO); b(X + 1, k - 15, 4, 6, NEGRO); b(X - 9, k - 14, 1, 2, '#fff'); b(X + 2, k - 14, 1, 2, '#fff'); if (!boca) { palo(X - 13, k - 20, X - 7, k - 17, 2, '#4a2413'); palo(X + 7, k - 20, X + 1, k - 17, 2, '#4a2413'); } }
  if (boca) disco(X - 5, k - 3, 4 + boca * 2, '#5a1512', 3 + boca * 2); else if (contento) { b(X - 8, k - 5, 9, 4, '#5a1512'); b(X - 7, k - 5, 7, 1, '#fff'); } else b(X - 7, k - 4, 6, 2, '#8a3527'); return [X - 9, k - 3];
}
const corazon = (X, Y, c) => { [' ## ## ', '#######', '#######', ' ##### ', '  ###  ', '   #   '].forEach((f, j) => [...f].forEach((q, i) => q === '#' && b(X + i - 3, Y + j - 3, 1, 1, c))); };
const estallido = (X, Y, r, c1, c2) => { for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, q = r * (i % 2 ? .62 : 1); palo(X, Y, X + Math.cos(a) * q, Y + Math.sin(a) * q, 4, i % 2 ? c2 : c1); } disco(X, Y, r * .45, '#fff'); };

export async function crear(E) {
  const [des, oms] = await Promise.all([foto('desayuno'), recorte('omegas')]), rep = clip('reparte', 130), uni = clip('uniforme', 91), S = agrupar(E.tiempos, { tam: 86 }), { L, F, T } = E, rnd = azar(9);
  const a2 = L(2) - .32, a3 = L(4) - .32, tEsc = T('escupió') - .1, tBlu = T('blusa') - .15, tPas = T('pastilla') - .1, tLen = T('escondió') - .1, tGo = T('gomita') - .15, tMul = L(5) - .14, tOm = T('omegas') - .1, tCua = T('Cuatro') - .14, tRee = L(6) - .12, tCom = T('complementa') - .5, tFin = L(7) - .12;
  const gotas = Array.from({ length: 26 }, () => [rnd(), rnd(), rnd()]);
  function tarjetaProd(x, u, t) {
    x.fillStyle = '#FF5A3C'; x.fillRect(0, 0, W, H); x.save(); x.translate(540, 860); x.rotate(t * .22); x.fillStyle = '#FF7A45'; for (let i = 0; i < 16; i++) { x.rotate(Math.PI / 8); x.beginPath(); x.moveTo(0, 0); x.lineTo(-300, -1700); x.lineTo(300, -1700); x.closePath(); if (i % 1 === 0) { x.globalAlpha = .55; x.fill(); } } x.restore();
    const g = x.createRadialGradient(540, 860, 40, 540, 860, 620); g.addColorStop(0, 'rgba(255,240,190,.95)'); g.addColorStop(1, 'rgba(255,200,120,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const col = ['#FF3F55', '#FFB52E', '#FF8A1E', '#F0508A']; for (let i = 0; i < 12; i++) { const a = i * .524 + t * .35, r = 430 + 90 * Math.sin(i * 2.3), X = 540 + Math.cos(a) * r, Y = 860 + Math.sin(a) * r * 1.25, k = Math.min(1, resorte(u, .05 + i * .02, 3, .5)); x.save(); x.translate(X, Y); x.rotate(a * 2); x.scale(k, k); const s = 46 + (i % 3) * 8, h = x.createRadialGradient(-s * .4, -s * .5, 4, 0, 0, s * 1.7); h.addColorStop(0, '#fff'); h.addColorStop(.22, col[i % 4]); h.addColorStop(1, col[i % 4]); x.shadowColor = 'rgba(120,20,0,.35)'; x.shadowBlur = 22; x.shadowOffsetY = 12; x.fillStyle = h; redondo(x, -s, -s, s * 2, s * 2, s * .62); x.fill(); x.restore(); }
    const k = Math.min(1.04, resorte(u + .04, 0, 3, .5)); producto(x, oms, 540, 960 + Math.sin(u * 2.4) * 8, 1080 * k * (1 + u * .02), { sombra: .3, giro: Math.sin(u * 1.7) * .02 });
  }
  function pelea(x, t) {
    const as = t >= a3 ? 3 : t >= a2 ? 2 : 1, u = t - [0, 0, a2, a3][as]; let sx = 0, sy = 0; const sac = (q, f = 5) => { const v = t - q; if (v > 0 && v < .35) { sx += Math.sin(v * 80) * f * (1 - v / .35); sy += Math.cos(v * 67) * f * (1 - v / .35); } };
    sac(tEsc + .32); sac(tLen + .12, 4); fondoPelea(t);
    const ent = suave(lim(u / .4)), MX = mezcla(-30, 66, as === 1 && u < .4 ? ent : 1), NX = mezcla(246, 158, as === 1 && u < .4 ? ent : 1);
    if (as === 1) { // cuchara de jarabe → lo escupe
      const av = suave(lim((t - .95) / .5)) * (1 - suave(lim((t - tEsc - .5) / .4))), esc = t > tEsc, ch = lim((t - tEsc - .22) / .1), [mx, my] = mama(MX + av * 32 - ch * 14 * (t < tEsc + .9 ? 1 : 1 - lim((t - tEsc - .9) / .3)), SUELO, { brazo: av, atras: ch * (t < tBlu + .6 ? 1 : 0), mancha: ch, cansada: t > tBlu ? 1 : 0, t });
      const [bx, by] = nino(NX, SUELO, { infla: !esc && t > 1.5 ? lim((t - 1.5) / .3) : 0, boca: esc && t < tEsc + .75 ? 1 : 0, contento: t > tBlu ? 1 : 0, brazos: t > tBlu ? Math.abs(Math.sin(t * 9)) : 0, salto: t > tBlu ? 9 * Math.abs(Math.sin(t * 9)) : 0, t });
      if (!esc || t < tEsc + .3) { palo(mx, my, mx + 13, my - 3, 2, '#e9edf6'); disco(mx + 16, my - 4, 5, '#e9edf6', 3); if (t < 1.55) disco(mx + 16, my - 5, 4, '#8b35c9', 2); }
      if (esc && t < tEsc + 1.1) gotas.forEach(([p, q, r]) => { const v = t - tEsc - p * .25; if (v < 0 || v > .7) return; const X = bx - v * (150 + q * 90), Y = by - 10 * v + v * v * 160 * q - r * 6; if (X > MX - 4) { b(X, Y, 3 + r * 3, 3 + r * 3, r > .5 ? '#8b35c9' : '#b56ae8'); } });
      if (t > tEsc + .28 && t < tEsc + .5) estallido(MX + 18, SUELO - 48, 26, '#ffd23f', '#b56ae8');
    } else if (as === 2) { // pastilla → la esconde bajo la lengua
      const lan = suave(lim((t - tPas) / .3)), sup = t > tLen; const [mx, my] = mama(MX + 8 * lan, SUELO, { brazo: lan * (sup ? 0 : 1), mancha: 1, cansada: sup ? 1 : 0, t }), v = lim((t - tPas - .2) / .4);
      const [bx, by] = nino(NX, SUELO, { boca: v > .5 && !sup ? 1 : 0, infla: sup ? .8 : 0, contento: t > tLen + 1.1 ? 1 : 0, brazos: t > tLen + 1.1 ? 1 : 0, salto: t > tLen + 1.1 ? 7 * Math.abs(Math.sin(t * 9)) : 0, t });
      if (v < 1) { const X = mezcla(mx, bx, v), Y = mezcla(my, by, v) - Math.sin(v * Math.PI) * 26; disco(X, Y, 5, '#fff', 4); b(X - 4, Y, 9, 1, '#9aa6c0'); }
      if (sup && t < tLen + .32) estallido(bx + 2, by - 6, 24, '#6fe0ff', '#fff'); if (sup) { const q = lim((t - tLen - .1) / .25); disco(bx + 6, by - 52, 19 * q, '#fff', 14 * q); disco(bx + 2, by - 32, 3 * q, '#fff'); if (q === 1) { disco(bx + 6, by - 50, 12, '#e0766a', 6); disco(bx + 6, by - 54, 5, '#fff', 3); b(bx + 2, by - 54, 9, 1, '#9aa6c0'); } }
    } else { // gomita → los dos contentos
      const dar = suave(lim((t - tGo + .35) / .35)); const [mx, my] = mama(MX + 14 * dar, SUELO, { brazo: dar, mancha: 1, alegre: 1, t }); const lis = t > tGo + .15; const [bx, by] = nino(NX - 8 * dar, SUELO, { boca: lis && t < tGo + .55 ? 1 : 0, contento: !lis || t > tGo + .55 ? 1 : 0, brazos: 1, salto: 10 * Math.abs(Math.sin(t * 9)), t });
      const v = lim((t - tGo - .15) / .3); if (v < 1) { const X = mezcla(mx + 4, bx, v), Y = mezcla(my - 7, by, v); disco(X, Y, 6, '#ff3f55'); disco(X, Y, 4, '#ff7a88'); b(X - 3, Y - 3, 2, 2, '#fff'); }
      for (let i = 0; i < 9; i++) { const p = (u * .8 + i * .37) % 1; corazon(40 + i * 17 + 6 * Math.sin(p * 6 + i), 226 - p * 90, i % 2 ? '#ff5a7a' : '#ffd23f'); }
    }
    // vidas
    const vm = as === 1 ? mezcla(1, .55, lim((t - tEsc - .3) / .4)) : as === 2 ? mezcla(.55, .12, lim((t - tLen - .1) / .4)) : mezcla(.12, 1, lim(u / .9)), vn = 1;
    x.imageSmoothingEnabled = false; x.fillStyle = '#1a1026'; x.fillRect(0, 0, W, H); { // la cámara se acerca a la acción
      const K = [[0, 1.22, 108], [tEsc - .05, 1.42, 104], [tBlu, 1.6, 80], [a2, 1.22, 108], [tPas, 1.38, 112], [tLen, 1.62, 136], [a3, 1.22, 108], [tGo - .2, 1.5, 112]].filter((q) => t >= q[0]).pop(), z = K[1] + (t - K[0]) * .05, w = PW / z, h = PH / z, X = lim(K[2] - w / 2, 0, PW - w), Y = lim(240 - h * .56, 0, PH - h); x.drawImage(cv, X, Y, w, h, sx * 5, sy * 5, W, H); }
    x.imageSmoothingEnabled = true; x.fillStyle = 'rgba(10,4,30,.2)'; for (let y = 0; y < H; y += 5) x.fillRect(0, y, W, 1.6);
    [[40, vm, 0], [580, vn, 1]].forEach(([X, v, d]) => { x.fillStyle = '#fff'; x.fillRect(X, 270, 460, 66); x.fillStyle = '#5a0f1c'; x.fillRect(X + 9, 279, 442, 48); const w = 442 * v, c = v < .25 && Math.floor(t * 8) % 2 ? '#ff4a3d' : v < .4 ? '#ff8a2e' : '#ffd23f'; x.fillStyle = c; x.fillRect(d ? X + 9 : X + 451 - w, 279, w, 48); x.fillStyle = 'rgba(255,255,255,.6)'; x.fillRect(d ? X + 9 : X + 451 - w, 284, w, 9); });
  }
  const ROT = (x, s, X, Y, tam, c, k = 1, gi = 0) => { if (k <= 0) return; x.save(); x.translate(X, Y); x.rotate(gi); x.scale(k, k); borde(x, s, 0, 0, tam, { color: c, linea: '#1a1026', g: .2, fuente: 'Unbounded', peso: 900, sombra: .4 }); x.restore(); };
  const ed = linea([
    { a: 0, dibuja: (x, u, t) => pelea(x, t) },
    { a: a2, entra: 'flash', dibuja: (x, u, t) => pelea(x, t) },
    { a: a3, entra: 'flash', dibuja: (x, u, t) => pelea(x, t) },
    { a: tMul, entra: 'zoom', dibuja: tarjetaProd },
    { a: tCua, entra: 'barrido', dibuja: (x, u) => rep.pinta(x, 1.0 + u * 1.2, { z: 1.4 + u * .1, cx: .5, cy: .5 }) },
    { a: tRee, entra: 'sube', dibuja: (x, u) => des.pinta(x, { cx: mezcla(.5, .6, u / 2), cy: .63, z: 1.7 + u * .1, px: .02 - u * .02, dol: .06 * u, luz: 1.07 }) },
    { a: tCom, entra: 'zoom', dibuja: (x, u) => rep.pinta(x, 3.4 + u * 1.1, { z: 1.75 + u * .1, cx: .68, cy: .42 }) },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => uni.pinta(x, .9 + u * .9, { z: 1.12 + u * .05, cy: .5 }) },
  ]);
  const ASA = [[0, 'ASALTO 1', 'JARABE', '#B56AE8'], [a2, 'ASALTO 2', 'PASTILLA', '#6FE0FF'], [a3, 'ASALTO 3', 'GOMITA', '#FF5A7A']], POLL = [['MAMÁ', '#2FBF71'], ['EL JARABE', '#8B35C9']];
  return {
    fondo: ed, vineta: .2, grano: .02,
    encima(x, t) {
      if (t < tMul) {
        borde(x, 'MAMÁ', 40, 232, 50, { alinea: 'left', fuente: 'Unbounded', color: '#fff', linea: '#1a1026' }); borde(x, 'SU HIJO', 1040, 232, 50, { alinea: 'right', fuente: 'Unbounded', color: '#fff', linea: '#1a1026' });
        ASA.forEach(([a, n, c, col], i) => { const fin = i < 2 ? ASA[i + 1][0] : tMul; if (t < a || t >= fin) return; ROT(x, n, 540, 455, 118, '#FFD23F', Math.min(1.08, resorte(t + .03, a, 3.6, .5))); ROT(x, c, 540, 590, 104, col, Math.min(1.08, resorte(t, a + .22, 3.6, .5)), -.03); });
        if (t > tEsc + .28 && t < a2) ROT(x, '¡PLAF!', 600, 790, 150, '#B56AE8', Math.min(1.1, resorte(t, tEsc + .28, 4, .4)), -.12);
        if (t > tLen + .5 && t < a3) ROT(x, '¡TRAMPA!', 285, 730, 80, '#6FE0FF', Math.min(1.1, resorte(t, tLen + .5, 4, .4)), -.08);
        if (t > tGo + .45) ROT(x, '¡GANAN LOS DOS!', 540, 745, 88, '#fff', Math.min(1.1, resorte(t, tGo + .45, 3.6, .45)), -.03);
      }
      if (t >= tMul && t < tCua) { pastilla(x, 'Multivitamínico', 540, 285, 84, { fondo: '#fff', color: '#D92C1E', k: resorte(t, tMul + .1, 3.2, .5), giro: -.03 }); pastilla(x, '+ omegas', 700, 440, 84, { fondo: '#FFD400', color: '#1B2350', k: resorte(t, tOm, 3.2, .5), giro: .04 }); }
      if (t >= tCua && t < tRee) { const c = ['#FF3F55', '#FFB52E', '#FF8A1E', '#F0508A']; for (let i = 0; i < 4; i++) { const k = Math.min(1.1, resorte(t, tCua + .12 + i * .13, 3.8, .5)); if (k <= 0) continue; x.save(); x.translate(255 + i * 190, 360); x.scale(k, k); x.rotate((i % 2 ? 1 : -1) * .08); x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 24; x.fillStyle = c[i]; redondo(x, -78, -78, 156, 156, 50); x.fill(); x.shadowColor = 'transparent'; borde(x, String(i + 1), 0, 6, 100, { g: 0, fuente: 'Unbounded' }); x.restore(); } }
      if (t >= tFin) POLL.forEach(([n, c], i) => pastilla(x, n, [215, 800][i], [300, 300][i], 62, { fondo: c, color: '#fff', k: resorte(t, tFin + .3 + i * .22, 3.2, .5), giro: i ? .04 : -.05 }));
      subtitulos(x, S, t, { y: t < tMul ? 1560 : 1440, activo: '#FFD400', linea: '#1a1026' });
      if (t > tFin) marca(x, resorte(t, F(7) - .7, 3, .65), { y: 1590, fondo: '#E32B1D', color: '#fff', txt: 'TU MARCA · Multi & Omegas' });
    },
    musica: { estilo: 'juego', tono: 52, bpm: 138, semilla: 77, vol: .8 },
    sonidos: [...[0, a2, a3].flatMap((q) => [{ t: q + .02, tipo: 'campana', vol: .55 }, { t: q + .24, tipo: 'sello', vol: .6 }]), { t: 1.0, tipo: 'aire', vol: .6 }, { t: tEsc, tipo: 'aire', vol: .8 }, { t: tEsc + .3, tipo: 'impacto', vol: .9 }, { t: tPas + .1, tipo: 'aire', vol: .7 }, { t: tLen + .1, tipo: 'impacto', vol: .6 }, { t: tLen + .5, tipo: 'bocina', vol: .4 }, { t: tGo + .4, tipo: 'gomita', vol: .9 }, { t: tGo + .5, tipo: 'estrellas', vol: .7 }, { t: tMul + .1, tipo: 'pop', vol: .8 }, { t: tOm, tipo: 'pop', vol: .8 }, ...[0, 1, 2, 3].map((i) => ({ t: tCua + .12 + i * .13, tipo: 'pop', vol: .8 })), ...[tCua, tRee, tFin].map((q) => ({ t: q - .06, tipo: 'aire', vol: .7 })), ...[0, 1].map((i) => ({ t: tFin + .3 + i * .22, tipo: 'pop', vol: .7 }))],
  };
}
