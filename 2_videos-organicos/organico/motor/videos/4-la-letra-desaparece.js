// Escritorio soleado visto desde arriba: una letra que se borra sola. Hilo conductor: el lápiz.
import * as N from '../lib/nucleo.js';
const { THREE, C, mate, vinilo, caja, bola, capsula, cilindro, malla, grupo, tarjeta, lamina, escribe, paso, resorte, pista, lim, mezcla, flota } = N;

export async function crear(E) {
  const { escena, camara, T, L, F } = E;
  escena.background = new THREE.Color('#F6C453'); escena.environmentIntensity = 0.5;
  const luz = N.luces(escena, { sol: '#FFF0CF', fuerza: 2.9, pos: [-4.5, 4.5, 8], cielo: '#FFFFFF', suelo: '#E59A3C', ambiente: 0.75, contra: '#FFD9A0', contraF: 0.5, area: 7 });
  // mesa: plano vertical (la cámara mira de frente, parece cenital)
  const mesa = malla(new THREE.PlaneGeometry(60, 30), mate('#F4BE49', { roughness: 0.85 }), 6, 0, -0.6); mesa.castShadow = false; escena.add(mesa);
  // hoja con la letra hundida
  const hw = 3.1, hh = 3.5, HX = 0; const PX = 340;
  const hoja = new THREE.Group(); hoja.position.set(HX, -0.55, 0); escena.add(hoja);
  hoja.add(...[0, 1, 2].map(i => { const g = tarjeta(hw, hh, 0.05, ['#E8E0CC', '#F3ECDB', '#FFFFFF'][i], null, { r: 0.1 }); g.position.set(0.05 - i * 0.02, -0.05 + i * 0.02, -0.5 + i * 0.055); return g; }));
  // trazos de la A en coordenadas de la hoja (−1..1)
  const tr = [[[-0.72, -0.86], [0, 0.86]], [[0, 0.86], [0.72, -0.86]], [[-0.46, -0.22], [0.46, -0.22]]];
  const lar = tr.map(([a, b]) => Math.hypot(b[0] - a[0], b[1] - a[1])), tot = lar.reduce((a, b) => a + b);
  const enTrazo = k => { let d = lim(k) * tot; for (let i = 0; i < 3; i++) { if (d <= lar[i] || i === 2) { const q = lim(d / lar[i]), [a, b] = tr[i]; return [mezcla(a[0], b[0], q), mezcla(a[1], b[1], q), i]; } d -= lar[i]; } };
  const dib = (x, a, b, hasta, tinta, tenue) => { const s = a / hw * 1.18, cx = a / 2, cy = b * 0.53; const P = ([u, v]) => [cx + u * s, cy - v * s]; x.lineCap = 'round'; x.lineJoin = 'round';
    const camino = (k) => { let d = lim(k) * tot; tr.forEach(([p, q], i) => { if (d <= 0) return; const z = lim(d / lar[i]); const [x0, y0] = P(p), [x1, y1] = P([mezcla(p[0], q[0], z), mezcla(p[1], q[1], z)]); x.beginPath(); x.moveTo(x0, y0); x.lineTo(x1, y1); x.stroke(); d -= lar[i]; }); };
    // canal hundido: sombra arriba a la izquierda, luz abajo a la derecha
    x.lineWidth = s * 0.27; x.save(); x.translate(4, 5); x.strokeStyle = '#FFFFFF'; camino(1); x.restore(); x.save(); x.translate(-3, -4); x.strokeStyle = 'rgba(120,100,70,.38)'; camino(1); x.restore(); x.strokeStyle = '#EDE6D6'; camino(1); x.save(); x.lineWidth = 5; x.setLineDash([14, 16]); x.strokeStyle = 'rgba(28,46,126,.42)'; camino(1); x.restore();
    if (tenue > 0 && hasta > 0) { x.globalAlpha = tenue; x.strokeStyle = tinta; x.lineWidth = s * 0.155; camino(hasta); x.globalAlpha = 1; } };
  const cara = lamina(hw - 0.1, hh - 0.1, () => {}, { px: PX, mat: { roughness: 0.9 } }); cara.position.set(0.01, -0.01, -0.355); hoja.add(cara);
  let prev = ''; const pinta = (k, op, col) => { const key = k.toFixed(3) + op.toFixed(3) + col; if (key === prev) return; prev = key; cara.redibujar((x, a, b) => { x.fillStyle = '#FFFEFA'; x.fillRect(0, 0, a, b); x.strokeStyle = 'rgba(92,140,235,.28)'; x.lineWidth = 3; [.12, .94].forEach(f => { x.beginPath(); x.moveTo(a * .06, b * f); x.lineTo(a * .94, b * f); x.stroke(); }); dib(x, a, b, k, col, op); }); };
  // espiral
  for (let i = 0; i < 13; i++) { const an = malla(new THREE.TorusGeometry(0.11, 0.022, 10, 28), new THREE.MeshStandardMaterial({ color: '#D5DBE6', metalness: 0.9, roughness: 0.25 }), -hw / 2, -hh / 2 + 0.22 + i * (hh - 0.44) / 12, -0.38); an.rotation.x = Math.PI / 2; an.rotation.y = 0.2; hoja.add(an); }
  // lápiz como el que trae el producto: negro con agarre rosado
  const lap = new THREE.Group(); const cuer = malla(new THREE.CylinderGeometry(0.13, 0.13, 2.3, 6), vinilo('#23252F'), 0, 1.65, 0); lap.add(cuer, cilindro(0.18, 0.15, 0.62, mate('#F28DB6', { roughness: .8 }), 0, 0.82, 0), cilindro(0.13, 0.035, 0.38, vinilo('#23252F'), 0, 0.31, 0), cilindro(0.045, 0.012, 0.14, mate('#1C2E7E'), 0, 0.075, 0), cilindro(0.14, 0.14, 0.18, vinilo('#3A3D4C'), 0, 2.86, 0), cilindro(0.13, 0.13, 0.24, vinilo('#23252F'), 0, 3.05, 0)); escena.add(lap);
  // adornos del escritorio
  const adornos = [[-1.62, 1.5, 'c', '#4F7BEE'], [1.62, 1.35, 'b', C.frambuesa], [1.72, -2.35, 'c', '#2BB39B'], [-1.75, -2.55, 'b', C.azul], [4.3, 2.2, 'c', '#E8628F'], [9.4, -2.5, 'b', '#2BB39B'], [5.0, -2.7, 'c', '#4F7BEE']];
  adornos.forEach(([x, y, k, c], i) => { if (k === 'c') { const g = grupo(capsula(0.1, 0.75, vinilo(c)), malla(new THREE.ConeGeometry(0.1, 0.24, 24), vinilo(c), 0, 0.58, 0), malla(new THREE.CylinderGeometry(.105, .105, .5, 24), mate('#FFF6E2'))); g.position.set(x, y, -0.45); g.rotation.z = i * 1.7 + 0.5; escena.add(g); } else { const g = caja(0.42, 0.28, 0.2, 0.06, vinilo(c), x, y, -0.48); g.rotation.z = i + .4; escena.add(g); } });
  // los cuadernos de verdad
  const QX = 7.2; const cua = await N.foto('/web/img/producto/cuaderno-900.webp', 3.55); escena.add(cua); const som = N.halo(3.9, 1.1, '#7A4A08', 0.5); som.position.set(QX, -1.55, -0.55); escena.add(som);
  const fic = [['A', 'Letras', '#2BB39B'], ['3', 'Números', '#E0A21B'], ['✎', 'Dibujo', '#E8628F'], ['+', 'Sumas', '#4F7BEE']].map(([s, n, c], i) => { const g = tarjeta(1.62, 0.66, 0.12, c, (x, a, b) => { x.fillStyle = c; x.beginPath(); x.roundRect(0, 0, a, b, b * .24); x.fill(); x.fillStyle = 'rgba(255,255,255,.95)'; x.beginPath(); x.arc(b * .5, b * .5, b * .33, 0, 7); x.fill(); escribe(x, s, b * .5, b * .53, b * .46, c, { peso: 900 }); escribe(x, n, b * .98, b * .53, b * .37, '#fff', { peso: 800, alinea: 'left' }); }, { r: 0.15, px: 420 }); g.position.set(QX + (i % 2 ? 0.87 : -0.87), -1.5 - Math.floor(i / 2) * 0.78, 0.4); escena.add(g); return g; });
  // letras difíciles para la pregunta final
  const abc = 'ABCDEFGHIJKLMNÑOPQRSTUVWXYZ'.split(''), r = N.azar(12); const cols = ['#E8486B', C.azul, '#2BB39B', '#4F7BEE', '#8B4FD8', '#E57A1F']; const ZX = 13.6;
  const letras = abc.map((l, i) => { const g = tarjeta(0.72, 0.72, 0.22, cols[i % 6], (x, a, b) => { x.fillStyle = cols[i % 6]; x.fillRect(0, 0, a, b); escribe(x, l, a / 2, b * .55, b * .74, '#fff', { peso: 900 }); }, { r: 0.13, px: 300 }); const c = i % 4, f = Math.floor(i / 4); g.userData.p = [ZX - 1.28 + c * 0.855 + (f === 6 ? .43 : 0), 1.2 - f * 0.64 - 0, -0.35]; g.scale.setScalar(.8); g.userData.g = (r() - .5) * .35; escena.add(g); return g; });

  const tDes = T('desaparecer'), tMi = L(1), tHun = T('hundidas'), tLap = T('lápiz'), tCam = T('camino'), tTin = T('tinta'), tSola = T('sola'), tOtra = T('otra'), tHoja = T('hoja'), tCu = L(4), tN = ['letras', 'números', 'dibujo', 'sumas'].map((p, i) => i ? T(p) : T('letras', 2)), tQ = L(5), tCue = T('cuesta'), tAb = T('abajo');
  const cam = pista([[0, [0.6, -1.2, 7.2, 0.1, -0.55, -0.3]], [tDes, [0, -1.0, 11.0, 0, -0.1, -0.3], N.sale], [L(2) - .1, [0, -0.6, 10.2, 0, -0.1, -0.3], N.suave], [tHun + .2, [-1.6, -2.6, 7.0, -0.25, -0.25, -0.3], N.ambos], [tCam + .3, [0.7, -2.2, 9.2, 0.0, -0.1, -0.3], N.suave], [tSola + .4, [-0.3, -1.2, 11.0, 0, 0.05, -0.3], N.suave], [tCu - .2, [0.3, -0.9, 10.4, 0, 0, -0.3], N.suave], [tCu + .5, [QX - .1, -0.7, 12.0, QX, -0.1, 0]], [tQ - .25, [QX + .3, -0.5, 11.3, QX, -0.12, 0], N.suave], [tQ + .4, [ZX, -1.4, 11.2, ZX, -0.05, 0]], [E.dura, [ZX, -0.8, 10.5, ZX, -0.05, 0], N.suave]]);
  function actualizar(t) {
    const c = cam(t); camara.pos = [c[0], c[1], c[2]]; camara.mira = [c[3], c[4], c[5]]; camara.ap = 0.05;
    // tinta: primero escrita entera, se borra; luego se repasa; se borra; se vuelve a repasar
    let k = 1, op = 1, col = '#1C2E7E', on = false;
    if (t < L(2)) { op = 1 - paso(t, tDes - .1, 1.35, N.suave); }
    else if (t < tCu - .1) { const k1 = lim((t - tHun - .35) / (F(2) - tHun - .3)); if (t < tTin + .35) { k = k1; on = k1 > 0 && k1 < 1; } else if (t < tSola + .95) { op = 1 - paso(t, tTin + .35, tSola + .45 - tTin, N.suave); } else { k = lim((t - tOtra + .1) / 1.35); on = k > 0 && k < 1; col = '#1C2E7E'; } }
    else { col = '#1C2E7E'; }
    pinta(k, op, col);
    const [u, v] = enTrazo(k); const s = 1.18; const dentro = (t > tLap - .55 && t < F(2) + .1) || (t > tOtra - .45 && t < tHoja + .75) || t < .35; let lx = HX + u * s * 1.0 + .01, ly = -0.55 - .01 - (hh - .1) * 0.03 + v * s, lz = -0.33 + (on ? 0 : .3);
    const z1 = t > tHun + .1 && t < tTin + .3, z2 = t > tOtra - .5 && t < tCu; const vis = z1 ? paso(t, tHun + .1, .3) * (1 - paso(t, tTin - .1, .35)) : z2 ? paso(t, tOtra - .45, .35) : 0; void dentro;
    lap.visible = vis > .01; lap.position.set(lx + (1 - vis) * 3.2, ly + (1 - vis) * 1.5, lz + (1 - vis) * 1.2); lap.rotation.set(0.75, 0, -0.72 + (on ? Math.sin(t * 13) * .025 : 0));
    hoja.rotation.set(0, 0, -0.025 + flota(t, .12, .012)); hoja.scale.setScalar(1 + (t > .02 ? Math.exp(-t * 6) * Math.sin(t * 22) * .05 : 0));
    const kc = resorte(t, tCu - .05, 1.6, .5); cua.position.set(QX, mezcla(4.6, 0.33, kc), 0.1); cua.rotation.z = (1 - kc) * .5; som.material.opacity = lim(kc) * .8; som.position.y = -1.02;
    fic.forEach((g, i) => { const z = resorte(t, tN[i] - .05, 2.6, .42); g.visible = z > .01; g.scale.setScalar(Math.max(.001, z)); g.rotation.set(-.1, flota(t, .3, .1, i * .2), (1 - z) * .6); });
    letras.forEach((g, i) => { const z = resorte(t, tQ - .1 + i * .021, 2.4, .45), [x, y, q] = g.userData.p; const ola = t > tCue ? Math.exp(-Math.pow((t - tCue) * 3.2 - i * .11, 2) * 3) : 0; g.position.set(x, y + (1 - z) * 5, q + ola * .55); g.rotation.set(-ola * .3, ola * .4, g.userData.g * (1.6 - z * .8)); g.scale.setScalar(.8 + ola * .16); });
    if (t > tAb) { const b = Math.exp(-(t - tAb) * 4) * Math.sin((t - tAb) * 18) * .12; letras.forEach(g => { g.position.y -= b; }); }
  }
  const son = [[.02, 'tarjeta', .8], [tDes - .05, 'borrar', 1, 1.3], [tDes + .95, 'campana', .4], [tMi, 'aire', .3], [tHun - .1, 'aire', .5], [tHun + .4, 'lapiz', 1, F(2) - tHun - .3], [tTin + .35, 'borrar', 1, 1.1], [tSola + .3, 'campana', .45, 3], [tOtra - .1, 'lapiz', 1, 1.35], [tCu, 'aire', .8], [tCu + .3, 'tarjeta', .9], ...tN.map((x, i) => [x - .03, 'pop', .75 + i * .03]), [tQ - .1, 'aire', .8], ...[0, 1, 2, 3, 4, 5].map(i => [tQ + .12 + i * .09, 'paso', .45]), [tCue, 'campana', .4, 5], [tAb, 'pop', .6]].map(([a, tipo, vol, n]) => ({ t: a, tipo, vol, n }));
  return { actualizar, luz, encuadre: [.84, .03], brillo: 0.05, vineta: 0.2, vinetaRGB: '130,70,0', grano: 0.035, sub: { tam: 70, ancho: 850, peso: 800 }, subEstilo: { y: 344, modo: 'sube', activa: '#FFFFFF', tinta: '#FFFFFF', caja: '#D92C57', dicha: '#3A2203', sombra: null }, marca: { color: 'rgba(58,34,3,.6)', y: 258 },
    sonidos: son, musica: { estilo: 'madera', bpm: 104, tono: 55, semilla: 41, vol: .95 } };
}
