// «No se quiere dormir»: la noche contada como un videojuego de casa; después, la rutina con el frasco real.
import * as K from '../lib/casa.js';
import { foto, clip, linea, agrupar, subtitulos, pastilla, marca, resorte, paso, mezcla, suave } from '../lib/real.js';
const { THREE, scene, hemi, fill, sun, lawn, hedge, tree, floor, wall, windowFrame, halo, add, picture, roomLight, bed, rug, rbox, box, cyl, matte, gloss, woodTex, group, blob, makeSim, footRing, STAND, mixPose, smooth, lerp, track, gameCam } = K;

// ---------- el cuarto ----------
scene.background = new THREE.Color(0x0d1230); scene.fog = new THREE.Fog(0x0d1230, 14, 34);
hemi.color.set(0x8f9be0); hemi.groundColor.set(0x5a4a66); hemi.intensity = 1.75; fill.color.set(0x7f8fe6); fill.intensity = .95; sun.color.set(0xa9b6ff); sun.intensity = 1.05;
const X0 = -2.35, X1 = 2.1, Z0 = -1.75, Z1 = 1.95;
lawn(); hedge(-4.4, -3.4, 4); hedge(3.9, -3.2, 3.6); tree(-4.6, -1.2, 1.1); tree(4.6, -1.6, 1); hedge(0, 2.75, 3.6);
floor(X0, X1, Z0, Z1, '#7a5638', 'planks', [.5, .5]);
const wb = wall([X0, Z0], [X1, Z0], { paper: 'sky', holes: [[2.95, 1.45, .95, .85]] }); windowFrame(wb, 2.95, 1.45, .95, .85);
wall([X1, Z0], [X1, Z1], { paper: 'sky', cut: [[0, 2.35], [1.0, 2.35], [1.5, .16], [Z1 - Z0, .16]] });
wall([X0, Z1], [X0, Z0], { paper: 'sky', cut: [[0, .16], [1.7, .16], [2.3, 2.35], [Z1 - Z0, 2.35]] });
wall([X1, Z1], [X0, Z1], { paper: 'sky', cut: [[0, .12], [X1 - X0, .12]], base: false });
{ const m = halo(1.5, 0xfff0b8, .55); m.position.set(X0 + 3.2, 2.0, Z0 - .9); scene.add(m); add(scene, new THREE.SphereGeometry(.17, 24, 16), new THREE.MeshBasicMaterial({ color: 0xfff3c4 }), X0 + 3.2, 1.62, Z0 - .5); }
picture(wb, .72, 1.62, .62, .5, (g, w, h) => { g.fillStyle = '#ffd36b'; g.fillRect(0, 0, w, h); g.fillStyle = '#ff7d6b'; g.beginPath(); g.arc(32, 52, 20, 0, 7); g.fill(); g.fillStyle = '#4f7be0'; g.fillRect(56, 34, 26, 40); }, '#f2ecdc');
roomLight(.3, .7, 6.4, 6, 0xffdcae); roomLight(1.55, -1.1, 3.4, 2.6, 0xffb978);
const BX = -.95, BZ = -.62; const cama = bed(null, BX, BZ, 0, '#e8705f');
rug(.35, 1.0, 2.3, 1.35, '#3b4aa0', '#f3d58c', '#e8705f');
rbox(scene, .5, .5, .42, .04, matte({ map: woodTex('#c98a34') }), .15, .25, Z0 + .34); const lam = group(null, .15, .5, Z0 + .34); cyl(lam, .05, .07, .14, gloss({ color: 0x5fb7a8 }), 0, .07, 0); add(lam, new THREE.CylinderGeometry(.09, .17, .2, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xffe3a0, side: THREE.DoubleSide }), 0, .25, 0);
// repisa con libros y juguetes por el piso
rbox(scene, .8, .95, .34, .03, matte({ map: woodTex('#b97a3a') }), 1.62, .475, Z0 + .28); for (let i = 0; i < 7; i++) box(scene, .07, .2 + .03 * (i % 3), .2, matte({ color: [0xe8705f, 0x5fb7a8, 0xf3c14e, 0x4f7be0][i % 4] }), 1.32 + i * .085, 1.07, Z0 + .3);
const cubo = (x, z, c, r, y = .09) => { const g = group(null, x, y, z, r); rbox(g, .18, .18, .18, .02, gloss({ color: c }), 0, 0, 0); }; cubo(1.5, 1.35, 0xe8705f, .3); cubo(1.72, 1.2, 0x5fb7a8, .9); cubo(1.6, 1.28, 0xf3c14e, .1, .27);
add(scene, new THREE.SphereGeometry(.16, 24, 18), gloss({ color: 0x4f7be0 }), -.55, .16, 1.45); blob(scene, .4, .4, -.55, 1.45, .5);
const libro = group(null, .1, .03, 1.35, .5); rbox(libro, .3, .05, .22, .01, matte({ color: 0xf3c14e }), 0, 0, 0);

const dad = makeSim({ shirt: '#5d6fc4', trim: '#e9edf6', jeans: '#56627c', hair: '#3a2417', skin: '#e6b28c' });
const kid = makeSim({ shirt: '#f3c14e', trim: '#e8705f', jeans: '#5fb7a8', hair: '#4a2c1a', skin: '#e0aa84', shoes: '#e0aa84' }), kr = kid.root;
const KS = .6; kr.scale.setScalar(KS); kid.B.head.scale.setScalar(1.36); kr.position.set(BX, .6, BZ + .3);
const ringG = footRing(), fD = blob(scene, .8, .62, 0, 0, .55, .02);
// estrella de humor sobre la cabeza del papa
const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .055 : .125, a = i / 10 * Math.PI * 2 + Math.PI / 2; sh[i ? 'lineTo' : 'moveTo'](r * Math.cos(a), r * Math.sin(a)); } sh.closePath();
const starM = new THREE.MeshStandardMaterial({ color: 0xffd34d, emissive: 0xffb400, emissiveIntensity: .55, roughness: .35 }), star = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .04, bevelEnabled: true, bevelSize: .012, bevelThickness: .012, bevelSegments: 3 }), starM); scene.add(star);
const c1 = new THREE.Color(0xffd34d), c2 = new THREE.Color(0xff4a3d);

const DB = { ...STAND, pos: [1.12, 0, .78], yaw: -.8 };
const wait = (t) => ({ ...DB, spine: [.02, 0, 0], head: [.06, 0, .03 * Math.sin(t * 2)], handL: [.24, 1.02, .2], handR: [-.24, .98, .22], elbowL: [1, -.2, -.4], elbowR: [-1, -.2, -.4], curlL: .8, curlR: .8 });
const beg = (t) => { const s = Math.sin(t * 9); return { ...DB, spine: [.14, 0, 0], chest: [.08, 0, 0], head: [-.05, 0, .06 * s], handL: [.34, 1.18 + .05 * s, .42], handR: [-.34, 1.18 - .05 * s, .42], elbowL: [1, -.7, -.2], elbowR: [-1, -.7, -.2], curlL: -.1, curlR: -.1 }; };
const lost = (t) => { const s = Math.sin(t * 5); return { ...DB, yaw: .3, drop: .05, spine: [.1, 0, .03 * s], chest: [.06, 0, 0], neck: [.05, 0, 0], head: [-.12, .2 * s, 0], handL: [.17, 1.74, .1], handR: [-.17, 1.74, .1], elbowL: [1, .1, .1], elbowR: [-1, .1, .1], curlL: .5, curlR: .5 }; };
const jump = (t) => { const w = t * Math.PI * 2 * 1.45, up = Math.pow(Math.abs(Math.sin(w / 2)), .75), land = 1 - smooth(0, .3, up), s = Math.sin(w); return { ...STAND, pos: [BX + .1 + .12 * Math.sin(t * 2.3), .6 + .42 * up, BZ + .12 + .06 * Math.cos(t * 1.9)], yaw: .3 + .45 * Math.sin(t * 1.7), drop: .1 * land, spine: [.05 * land, 0, .05 * s], head: [-.05, .1 * s, .06 * s], handL: [.5, 1.5 + .28 * up, .1], handR: [-.5, 1.5 + .28 * up, .1], elbowL: [1, -.5, .1], elbowR: [-1, -.5, .1], curlL: -.1, curlR: -.1, footL: [.17, .16 * up, .02], footR: [-.17, .16 * up, .02], toeL: [.2, -.4 * up], toeR: [-.2, -.4 * up] }; };

// papá rendido en la alfombra
const tirado = (t) => ({ ...STAND, pos: [-.5, .13, .75], yaw: -1.25, sway: [0, -.02 + .012 * Math.sin(t * 2.4)], handL: [.32, 1.55, .02], handR: [-.34, .86, .04], elbowL: [1, 0, .1], elbowR: [-1, 0, .1], curlL: .5, curlR: .5, footL: [.17, 0, .02], footR: [-.13, .05, .06], head: [0, .25, .1] });

export async function crear(E) {
  const [cuarto, frasco] = await Promise.all(['mama-hija', 'frasco'].map((n) => foto(n)));
  const pasillo = clip('pasillo', 149), abre = clip('abre', 121), luz = clip('luz', 120), S = agrupar(E.tiempos, { tam: 86 }), { L, F, T } = E;
  const tB = L(1) - .1, tC = L(2) - .1, tFresco = T('fresco') - .12, tD = L(3) - .1, tLe = T('leche') - .3, tDu = T('durmió') - .3, tSol = L(4) - .12, tGom = L(5) - .1, tSin = T('sin') - .1, tEdad = T('desde') - .12, tSup = L(6) - .1, tFin = L(7) - .12;
  // cada toma: [desde, blanco, giro, altura, acercamiento, avance por segundo]
  const TOMAS = [[-1, [-.05, .5, -.1], -5, 40, 262, 9], [tB, [.35, .78, .2], 14, 28, 372, 10], [tC, [-.25, .8, -.2], -9, 27, 400, 14], [tFresco, [-.86, 1.62, -.5], 3, 10, 640, 60], [tD, [.1, .6, 0], 10, 36, 300, 10], [tDu, [-.05, .62, .1], -10, 38, 318, 12]];
  const golpes = [tB, tC, tFresco, tDu];
  function casa(x, t) {
    const h = golpes.reduce((s, q) => s + (t > q ? Math.exp(-(t - q) * 7) : 0), 0), c = TOMAS.filter((q) => t >= q[0]).pop(), u = t - Math.max(0, c[0]);
    gameCam({ target: c[1], az: c[2] + u * 2.4, pitch: c[3], zoom: c[4] + u * c[5], shake: [.02 * h * Math.sin(t * 61), .03 * h * Math.cos(t * 53)] });
    const kB = smooth(tB, tB + .3, t), kC = smooth(tC, tC + .3, t), kD = t >= tDu ? 1 : 0;
    const P = kD ? tirado(t) : mixPose(mixPose(wait(t), beg(t), kB), t < tD ? lost(t) : beg(t), kC);
    dad.root.rotation.order = 'YXZ'; dad.root.rotation.x = kD ? -Math.PI / 2 : 0; dad.pose(P); dad.face(kD ? 'dormido' : t > tC ? 'panic' : t > tB ? 'curious' : 'calm');
    fD.position.set(kD ? .35 : P.pos[0], .02, kD ? .5 : P.pos[2]); fD.scale.setScalar(kD ? 1.9 : 1); ringG.set(P.pos[0], P.pos[2], kC, 1 + .05 * Math.sin(t * 5), kD ? 0 : .8);
    const hd = dad.top(.36); star.visible = !kD; star.position.set(hd.x, hd.y + .03 * Math.sin(t * 3), hd.z); star.rotation.y = t * 1.8; starM.color.lerpColors(c1, c2, kC); starM.emissive.copy(starM.color);
    const J = jump(t * .92); kid.pose(J); kid.face('nino'); cama.scale.y = 1 - .05 * (1 - smooth(.6, .8, J.pos[1]));
    K.pintaCasa(x);
    if (t < tFresco) K.barras(x, [['Calma', lerp(lerp(.95, .5, kB), .06, kC)], ['Sueño', lerp(lerp(.8, .5, kB), .1, kC)], ['Paz', lerp(lerp(.7, .35, kB), .07, kC)], ['Niño', 1]], 60, 1010, t);
    if (t < tFresco) K.visor(x, t < tB ? '8:30' : t < tC ? '9:15' : '10:04', 375, 262, { k: 1 + .16 * h });
    [tB, tC].forEach((q) => [0, 1, 2].forEach((i) => K.menos(x, t - q - .1 - i * .12, 650 + (i % 2) * 26, 1075 + i * 78)));
    if (kD) for (let i = 0; i < 3; i++) { const p = ((t - tDu) * .55 + i / 3) % 1, [X, Y] = K.enPantalla(dad.top(.05)); x.save(); x.globalAlpha = Math.sin(p * Math.PI); x.font = `800 ${60 + 70 * p}px Gabarito`; x.textAlign = 'center'; x.lineWidth = 14; x.strokeStyle = '#123a78'; x.fillStyle = '#ffe98a'; x.translate(X + 30 * Math.sin(p * 5) + 60 * p, Y - 40 - 300 * p); x.rotate(.2 * Math.sin(p * 6)); x.strokeText('Z', 0, 0); x.fillText('Z', 0, 0); x.restore(); }
  }
  const tele = (x) => { x.fillStyle = '#233'; x.beginPath(); x.roundRect(-52, -38, 104, 68, 10); x.fill(); x.fillStyle = '#5b6b7c'; x.fillRect(-22, 34, 44, 8); x.strokeStyle = '#e8140f'; x.lineWidth = 11; x.lineCap = 'round'; x.beginPath(); x.moveTo(-40, 44); x.lineTo(40, -48); x.stroke(); };
  const vaso = (x) => { x.fillStyle = '#fff'; x.strokeStyle = '#3d6fa8'; x.lineWidth = 7; x.beginPath(); x.moveTo(-34, -46); x.lineTo(34, -46); x.lineTo(25, 50); x.lineTo(-25, 50); x.closePath(); x.fill(); x.stroke(); x.fillStyle = '#e9dfc8'; x.beginPath(); x.moveTo(-29, -18); x.lineTo(29, -18); x.lineTo(22, 45); x.lineTo(-22, 45); x.closePath(); x.fill(); };
  const luna = (x) => { x.fillStyle = '#ffc93a'; x.strokeStyle = '#b97a12'; x.lineWidth = 6; x.beginPath(); x.arc(0, 0, 46, .5, 5.2); x.quadraticCurveTo(-22, -4, 40, 22); x.closePath(); x.fill(); x.stroke(); };
  const ed = linea([
    { a: 0, dibuja: (x, u, t) => casa(x, t) },
    { a: tSol, entra: 'funde', d: .35, dibuja: (x, u) => cuarto.pinta(x, { cx: .42, cy: .45, z: 1.32 + u * .07, px: .035 - u * .025, dol: .05 * u }) },
    { a: tGom, entra: 'zoom', dibuja: (x, u) => cuarto.pinta(x, { cx: mezcla(.42, .5, u), cy: .56, z: 2.3 + u * .35, px: .02, dol: .06 * u }) },
    { a: tGom + .75, entra: 'barrido', dibuja: (x, u) => abre.pinta(x, 1.45 + u * 1.5, { z: 1.35 - u * .06, cy: .6, cx: .5 }) },
    { a: tSin, entra: 'zoom', dibuja: (x, u) => frasco.pinta(x, { cx: .5, cy: .74, z: 2.7 + u * .22, px: -.012 + u * .02, dol: .04 * u, con: 1.06 }) },
    { a: tEdad, entra: 'barrido', dibuja: (x, u) => frasco.pinta(x, { cx: .5, cy: .5, z: 1.5 + u * .1, px: .014 - u * .02, dol: .05 * u, con: 1.05 }) },
    { a: tSup, entra: 'barrido', dibuja: (x, u) => luz.pinta(x, .15 + u * .9, { z: 1.12 + u * .08, cy: .57 }) },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => pasillo.pinta(x, .2 + u * 1.15, { z: 1.16, cy: .45 }) },
  ]);
  const horas = ['8', '9', '10', '¡11!'];
  return {
    fondo: ed, vineta: .3,
    encima(x, t) {
      if (t >= tD && t < tSol) { if (t < tLe) K.aviso(x, tele, 'Tele apagada', 'Sueño del niño: 0 %', t - tD - .05); else if (t < tDu) K.aviso(x, vaso, 'Leche tibia', 'Sueño del niño: 0 %', t - tLe); else K.aviso(x, luna, 'Papá: dormido', 'Niño: ¡otra vuelta!', t - tDu - .15); }
      if (t >= tSin && t < tEdad) pastilla(x, '0 azúcar', 540, 420, 112, { fondo: '#E5263A', color: '#fff', k: resorte(t, tSin + .06, 3.2, .5), giro: -.04 });
      if (t >= tEdad && t < tSup) pastilla(x, 'Desde los 2 años', 540, 400, 86, { fondo: '#FFD23F', color: '#1A1530', k: resorte(t, tEdad + .06, 3.2, .5), giro: .03 });
      if (t >= tSup && t < tFin) pastilla(x, 'Suplemento, no medicamento', 540, 390, 60, { fondo: 'rgba(16,20,48,.88)', color: '#fff', k: resorte(t, tSup + .1, 3, .6) });
      if (t >= tFin) horas.forEach((h, i) => pastilla(x, h, 200 + i * 225, 420 + (i % 2) * 26, 92, { fondo: i === 3 ? '#E5263A' : '#fff', color: i === 3 ? '#fff' : '#1A1530', k: resorte(t, tFin + .25 + i * .14, 3.2, .5), giro: [-.05, .04, -.03, .05][i] }));
      subtitulos(x, S, t, { y: t < tSol ? 1490 : t >= tSin && t < tFin ? 1500 : 1410 });
      if (t > tFin) marca(x, resorte(t, F(7) - .5, 3, .65), { y: 1545, fondo: '#FFD23F', color: '#1A1530' });
    },
    musica: { estilo: 'juego', tono: 57, bpm: 112, semilla: 81, vol: .8 },
    ambiente: [{ clip: 'pasillo', de: .25, a: tFin, b: E.dura, vol: .3 }],
    sonidos: [{ t: .02, tipo: 'campana', vol: .4 }, ...[tB, tC].flatMap((q) => [{ t: q, tipo: 'sello', vol: .6 }, ...[0, 1, 2].map((i) => ({ t: q + .1 + i * .12, tipo: 'tic', vol: .8 }))]), { t: tFresco, tipo: 'impacto', vol: .5 }, ...Array.from({ length: Math.floor((tSol - .4) * .667) }, (_, i) => ({ t: .35 + i * 1.5, tipo: 'salto', vol: .28 })),
      { t: tD + .05, tipo: 'pop', vol: .7 }, { t: T('apagó'), tipo: 'interruptor', vol: .8 }, { t: tLe, tipo: 'pop', vol: .7 }, { t: tLe + .3, tipo: 'vaso', vol: .5 }, { t: tDu, tipo: 'caja', vol: .7 }, { t: tDu + .15, tipo: 'pop', vol: .7 }, { t: tSol, tipo: 'campana', vol: .35 }, { t: tGom + .85, tipo: 'vaso', vol: .5 }, ...[tEdad, tSup, tFin].map((q) => ({ t: q - .06, tipo: 'aire', vol: .7 })), { t: tSin + .05, tipo: 'sello', vol: .7 }, { t: tEdad + .08, tipo: 'pop', vol: .7 }, ...horas.map((_, i) => ({ t: tFin + .25 + i * .14, tipo: 'pop', vol: .6 }))],
  };
}
