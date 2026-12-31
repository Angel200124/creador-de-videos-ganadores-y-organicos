// Estudio claro: un reloj gigante que camina hacia atrás. Hilo conductor: la aguja.
import * as N from '../lib/nucleo.js';
const { THREE, C, mate, vinilo, caja, bola, capsula, cilindro, malla, grupo, tarjeta, lamina, escribe, paso, resorte, pista, lim, mezcla, flota } = N;
const TAU = Math.PI * 2;
const hora = h => { const x = ((Math.round(h * 60) / 60 % 24) + 24) % 24, H = Math.floor(x + 1e-6), m = Math.round((x - H) * 60) % 60, q = H % 12 || 12; return [`${q}:${String(m).padStart(2, '0')}`, H < 12 ? 'a. m.' : 'p. m.']; };

export async function crear(E) {
  const { escena, camara, T, L, F } = E;
  escena.background = new THREE.Color('#DDE4F0'); escena.fog = new THREE.Fog('#DDE4F0', 15, 26); escena.environmentIntensity = 0.62;
  const luz = N.luces(escena, { sol: '#FFF6E6', fuerza: 2.3, pos: [-3.5, 6, 8], cielo: '#FFFFFF', suelo: '#B9C6E4', ambiente: 1.0, contra: '#BFD2FF', contraF: 1.2, area: 6 });
  // el fondo también retrocede: amanecer, noche, anochecer
  const matFon = mate('#E3E9F4', { roughness: 1 }), matPiso = mate('#D3DCEC', { roughness: 0.9 }), cie = [[-4, '#D2B6F2'], [0, '#93A8F0'], [3, '#A9BDF5'], [6, '#FFD3A6']].map(([h, c]) => [h, new THREE.Color(c)]), cAct = new THREE.Color();
  const pintaCielo = H => { let i = 0; while (i < 2 && H > cie[i + 1][0]) i++; const [a, b] = [cie[i], cie[i + 1]]; cAct.lerpColors(a[1], b[1], lim((H - a[0]) / (b[0] - a[0]))); escena.background.copy(cAct); escena.fog.color.copy(cAct); matFon.color.copy(cAct); matPiso.color.copy(cAct).multiplyScalar(.93); };
  const fon = malla(new THREE.PlaneGeometry(50, 30), matFon, 5, 4, -2.2); fon.castShadow = false; escena.add(fon);
  const piso = malla(new THREE.PlaneGeometry(50, 20), matPiso, 5, -2.75, 4); piso.rotation.x = -Math.PI / 2; escena.add(piso);

  // reloj
  const R = 1.24, reloj = new THREE.Group(); reloj.position.set(0, 0.36, 0); escena.add(reloj);
  const cu = cilindro(R + 0.02, R + 0.1, 0.34, vinilo(C.azul), 0, 0, -0.02); cu.rotation.x = Math.PI / 2; const aro = malla(new THREE.TorusGeometry(R + 0.03, 0.12, 24, 96), vinilo(C.azul), 0, 0, 0.14); reloj.add(cu, aro);
  const cara = lamina(2 * R, 2 * R, (x, a) => { x.beginPath(); x.arc(a / 2, a / 2, a / 2, 0, TAU); x.fillStyle = '#FFFFFF'; x.fill(); x.translate(a / 2, a / 2);
    for (let i = 0; i < 60; i++) { x.save(); x.rotate(i * TAU / 60); x.fillStyle = i % 5 ? '#B9C3DA' : C.tinta; const w = i % 5 ? 4 : 9, h = i % 5 ? 16 : 34; x.beginPath(); x.roundRect(-w / 2, -a * 0.475, w, h, 4); x.fill(); x.restore(); }
    for (let i = 1; i <= 12; i++) escribe(x, String(i), Math.sin(i * TAU / 12) * a * 0.365, -Math.cos(i * TAU / 12) * a * 0.365, a * 0.088, C.tinta, { peso: 800 }); }, { px: 420 }); cara.position.z = 0.17; reloj.add(cara);
  const sector = lamina(2 * R, 2 * R, () => {}, { px: 220, mat: { depthWrite: false } }); sector.position.z = 0.175; sector.renderOrder = 2; reloj.add(sector);
  const aguja = (l, w, col, z) => { const g = grupo(caja(w, l, 0.05, 0.024, vinilo(col), 0, l / 2 - 0.12, 0)); g.position.z = z; reloj.add(g); return g; };
  const aH = aguja(0.8, 0.13, C.tinta, 0.24), aM = aguja(1.08, 0.075, C.frambuesa, 0.31); const eje = cilindro(0.1, 0.1, 0.12, vinilo(C.maiz), 0, 0, 0.34); eje.rotation.x = Math.PI / 2; reloj.add(eje);
  // campanillas y patas
  [-1, 1].forEach(s => { const c = malla(new THREE.SphereGeometry(0.36, 40, 20, 0, TAU, 0, Math.PI / 2), vinilo(C.maiz), s * 0.78, 1.16, 0); c.rotation.z = -s * 0.6; reloj.add(c); const p = capsula(0.09, 0.24, vinilo(C.azul), s * 0.8, -1.22, 0); p.rotation.z = s * 0.6; reloj.add(p); });
  const mart = grupo(capsula(0.035, 0.24, vinilo(C.tinta), 0, 0.12, 0), bola(0.09, vinilo(C.tinta), 0, 0.3, 0)); mart.position.set(0, 1.3, 0); reloj.add(mart);
  // cartelito de la cuenta
  const placa = tarjeta(3.0, 0.62, 0.14, C.tinta, () => {}, { r: 0.18, px: 400, mat: { roughness: 0.5 } }); placa.position.set(0, -1.35, 0.55); escena.add(placa);
  let ult = ''; const placaTxt = (a, b, col = '#fff') => { const k = a + b + col; if (k === ult) return; ult = k; placa.userData.cara.redibujar((x, w, h) => { x.fillStyle = C.tinta; x.beginPath(); x.roundRect(0, 0, w, h, h * .28); x.fill();
    const mide = (s, tx, p) => { x.font = `${p} ${s}px Gabarito`; return x.measureText(tx).width; }; const q = h * .56 * Math.min(1, w * .86 / (mide(h * .56, a, 800) + mide(h * .56, b, 700) + h * .2)), wa = mide(q, a, 800), wb = mide(q, b, 700), x0 = (w - wa - wb - h * .2) / 2;
    escribe(x, a, x0, h * .54, q, '#fff', { peso: 800, alinea: 'left' }); escribe(x, b, x0 + wa + h * .2, h * .54, q, col, { alinea: 'left' }); }); };
  // dos respuestas
  const resp = (edad, hrs, h, col, x0) => { const g = tarjeta(1.62, 1.02, 0.12, col, (x, a, b) => { x.fillStyle = col; x.beginPath(); x.roundRect(0, 0, a, b, b * .12); x.fill();
    escribe(x, edad, a / 2, b * .2, b * .165, '#fff', { peso: 700 }); escribe(x, h, a * .42, b * .53, b * .4, C.maiz, { peso: 900 }); escribe(x, 'p. m.', a * .79, b * .58, b * .16, C.maiz, { peso: 700 }); escribe(x, hrs, a / 2, b * .85, b * .118, 'rgba(255,255,255,.9)', { peso: 500, fuente: 'Figtree' }); }, { r: 0.14, px: 420, mat: { roughness: 0.55 } }); g.position.set(x0, -1.92, 0.8); escena.add(g); return g; };
  const r1 = resp('3 a 5 años', '10 h o más, con siesta', '8:00', C.azul, -0.86), r2 = resp('6 a 12 años', '9 h o más', '9:00', C.frambuesa, 0.86);
  const fuenteT = N.letrero('Fuente: Academia Americana de Medicina del Sueño', { alto: 0.125, color: C.tinta, fuente: 'Figtree', peso: 600, px: 460 }); fuenteT.position.set(0, -2.53, 1.1); escena.add(fuenteT);
  // sol y luna que dan la vuelta
  const sol = grupo(bola(0.3, vinilo(C.maiz))); for (let i = 0; i < 10; i++) { const r = capsula(0.045, 0.1, vinilo('#FFA928'), Math.cos(i * TAU / 10) * 0.45, Math.sin(i * TAU / 10) * 0.45, 0); r.rotation.z = i * TAU / 10 - Math.PI / 2; sol.add(r); } escena.add(sol);
  // rincón de la almohada
  const ax = 6.4, almo = caja(2.9, 1.05, 0.9, 0.42, mate('#FFFFFF', { roughness: 1 }), ax, -1.2, -0.3); almo.rotation.x = -0.12; escena.add(almo);
  const lu = N.lunita(); lu.scale.setScalar(0.82); lu.position.set(ax, -0.15, 0.1); escena.add(lu); lu.piernas.forEach(p => { p.visible = false; });
  escena.add(caja(3.1, 1.5, 1.2, 0.35, mate('#3857D6', { roughness: 0.95 }), ax, -2.0, 0.55), caja(3.14, 0.34, 1.3, 0.16, mate('#A9C0FF', { roughness: 0.95 }), ax, -1.24, 0.6));
  const eti = (t, col) => { const e = tarjeta(2.5, 0.66, 0.12, col, (x, a, b) => { x.fillStyle = col; x.beginPath(); x.roundRect(0, 0, a, b, b * .25); x.fill(); escribe(x, t, a / 2, b * .54, b * .55, '#fff', { peso: 900 }); }, { r: 0.18, px: 400 }); e.position.set(ax, -1.95, 1.35); escena.add(e); return e; };
  const e1 = eti('ACOSTADO', '#7A86A8'), e2 = eti('DORMIDO', C.azul);

  const tAt = T('atrás'), tSeis = T('seis'), t10 = T('diez'), tOcho = T('ocho'), tL4 = L(4), t9 = T('nueve'), tNue = T('nueve', 2), tOjo = T('Ojo'), tDor = T('dormido', 4), tNo = T('no'), tG = L(6), tMir = T('mire');
  // hora que marca el reloj
  const h = pista([[0, 6], [0.25, 6], [L(1), 5.5, N.suave], [tAt, 5.2, N.suave], [L(2) - 0.1, 3.3, N.suave], [tSeis, 6, N.ambos], [t10 - 0.25, 6], [tOcho + 0.05, -4, N.suave], [tL4 + 0.1, -4], [tL4 + 0.75, 6], [t9 - 0.2, 6], [tNue + 0.05, -3, N.suave], [E.dura, -3]]);
  const cam = pista([[0, [0.7, 0.6, 13.2, 0, 0.42, 0.2]], [L(1), [0.1, 0.6, 14.4, 0, 0.36, 0.2], N.sale], [t10, [-0.6, 0.5, 14.8, 0, 0.3, 0.2], N.suave], [tOcho + 0.3, [0.6, 0.2, 16.3, 0, -0.16, 0.3], N.suave], [tNue + 0.4, [-0.4, 0.25, 16.3, 0, -0.16, 0.3], N.suave],
    [tOjo + 0.35, [ax - 0.2, -0.1, 13.6, ax, -0.45, 0.3]], [tG - 0.2, [ax + 0.25, -0.2, 12.9, ax, -0.42, 0.3], N.suave], [tG + 0.45, [0.2, 0.2, 16.3, 0, -0.16, 0.3]], [E.dura, [-0.1, 0.15, 15.9, 0, -0.18, 0.3], N.suave]]);
  let sPrev = '';
  function actualizar(t) {
    const c = cam(t); camara.pos = [c[0], c[1], c[2]]; camara.mira = [c[3], c[4], c[5]]; camara.ap = 0.045;
    const H = h(t); pintaCielo(H); aH.rotation.z = -H / 12 * TAU; aM.rotation.z = -H * TAU;
    const tim = t < 0.9 ? Math.sin(t * 90) * Math.exp(-t * 4) : 0, tim2 = t > tMir ? Math.sin((t - tMir) * 80) * Math.exp(-(t - tMir) * 3.2) : 0; mart.rotation.z = (tim + tim2) * 0.75; reloj.rotation.z = (tim + tim2) * 0.05; reloj.position.x = (tim + tim2) * 0.05;
    const gA = resorte(t, tOcho, 2.6, .4), gB = resorte(t, tNue, 2.6, .4); reloj.scale.setScalar(mezcla(1, .92, paso(t, tOcho - .5, .5)) + (t > tOcho && t < tOcho + 1 ? (gA - 1) * 0.12 : 0) + (t > tNue && t < tNue + 1 ? (gB - 1) * 0.12 : 0));
    // sector recorrido hacia atrás
    const cuenta = t > t10 - 0.3 && t < tL4 + 0.5 ? [6 - H, 0] : t > t9 - 0.25 ? [6 - H, 1] : null; const op = t > tL4 + 0.1 && t < tL4 + 0.5 ? 1 - paso(t, tL4 + .1, .3) : 1; const s = cuenta ? cuenta[0].toFixed(3) + cuenta[1] + op.toFixed(2) : '';
    if (s !== sPrev) { sPrev = s; sector.redibujar((x, a) => { if (!cuenta || cuenta[0] < 0.01) return; x.translate(a / 2, a / 2); x.globalAlpha = op * 0.32; x.fillStyle = cuenta[1] ? C.frambuesa : '#3E63E8'; x.beginPath(); x.moveTo(0, 0); const f = 6 / 12 * TAU - Math.PI / 2; x.arc(0, 0, a * 0.31, f, f - cuenta[0] / 12 * TAU, true); x.fill(); }); }
    // cuenta escrita
    if (t < L(1) - 0.1) placaTxt('6:00 a. m.', '− 10 h = ?', C.maiz); else if (t < L(2) - 0.1) placaTxt('◀', 'hacia atrás', C.maiz);
    else if (t < t10 - 0.3) placaTxt('6:00', 'a. m.'); else { const [a, b] = hora(Math.round(H * 4) / 4); placaTxt(a, b, H < 0 ? C.maiz : '#fff'); }
    const gp = (t0) => t > t0 ? Math.exp(-(t - t0) * 6) * Math.sin((t - t0) * 24) * 0.08 : 0; placa.scale.setScalar(1 + gp(tSeis) + gp(tOcho) + gp(tNue)); placa.rotation.set(-0.06, flota(t, .22, .1), 0);
    placa.position.y = mezcla(-1.55, -1.13, paso(t, tOcho - 0.5, 0.5));
    [[r1, tOcho + 0.12, 0], [r2, tNue + 0.12, .4]].forEach(([g, t0, f]) => { const k = resorte(t, t0, 2.0, 0.48); g.visible = k > 0.005; g.scale.setScalar(Math.max(0.001, k) * (1 + (t > tG ? gp(tG + 0.3 + f) : 0))); g.rotation.set(-0.05, (1 - k) * 2 + flota(t, .25, .08, f), flota(t, .3, .015, f)); });
    fuenteT.visible = t > tNue + 0.5; fuenteT.material.opacity = paso(t, tNue + 0.5, 0.4);
    // astro
    sol.position.set(1.52, mezcla(1.45, -1.2, lim((6 - H) / 3)), -0.6); sol.scale.setScalar(Math.max(.001, 0.85 * resorte(t, tSeis - 0.1, 2.4, .45) * (t < tNo ? 1 : 0))); sol.visible = t > tSeis - 0.1 && H > 3.2 && t < tNue; sol.rotation.z = t * 0.6;
    // Lunita: acostado no es dormido
    const dormida = t < tNo ? t > tDor - 0.05 : t > tG - 0.55; lu.cara({ ojos: dormida ? 'cerrados' : 'abiertos', boca: dormida ? 'sonrie' : 'plana', mx: Math.sin(t * 5) * 0.8, my: 0.2, t: t + 1 });
    lu.position.y = -0.15 + flota(t, dormida ? .35 : .8, dormida ? .035 : .015); lu.rotation.z = dormida ? 0.12 : Math.sin(t * 6) * 0.03; lu.brazos.forEach((b, i) => { b.rotation.z = (i ? 1 : -1) * 0.5; });
    const giro = paso(t, tNo + 0.1, 0.35), vuelve = paso(t, tG - 0.62, 0.3); const ver1 = giro > .5 && vuelve < .5;
    const ang = giro < .5 ? giro * Math.PI : ver1 ? (giro - 1) * Math.PI + vuelve * Math.PI : (vuelve - 1) * Math.PI; e1.visible = ver1; e2.visible = !ver1; [e1, e2].forEach(e => { e.rotation.x = ang; });
  }
  const son = [[0.02, 'timbre', .55], [tAt, 'aire', .5], [tSeis, 'campana', .7], [tSeis - .35, 'aire', .35], ...Array.from({ length: 10 }, (_, i) => [t10 - .2 + (tOcho - t10 + .2) * (i + .5) / 10, i % 2 ? 'tac' : 'tic', .8]), [tOcho + .1, 'sello', .9], [tOcho + .15, 'campana', .5], [tL4 + .15, 'aire', .6], ...Array.from({ length: 9 }, (_, i) => [t9 - .15 + (tNue - t9 + .15) * (i + .5) / 9, i % 2 ? 'tac' : 'tic', .8]), [tNue + .1, 'sello', .9], [tNue + .15, 'campana', .5, 2], [tOjo - .05, 'aire', .8], [tNo + .1, 'tarjeta', .8], [tG - .55, 'tarjeta', .7], [tG + .05, 'aire', .8], [tMir, 'timbre', .5]].map(([a, tipo, vol, n]) => ({ t: a, tipo, vol, n }));
  return { actualizar, luz, brillo: 0, vineta: 0.16, vinetaRGB: '60,80,140', grano: 0.03, sub: { tam: 66, ancho: 860 }, subEstilo: { y: 340, modo: 'resalta', activa: '#B4103C', dicha: C.tinta, futura: 'rgba(15,26,74,.42)', sombra: null }, marca: { color: 'rgba(15,26,74,.55)', y: 262 },
    sonidos: son, musica: { estilo: 'reloj', bpm: 112, tono: 57, semilla: 21, vol: 0.95 } };
}
