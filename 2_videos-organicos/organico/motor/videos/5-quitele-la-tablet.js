// «Quítele la tablet y cuente hasta tres»: la sala como videojuego de casa; después, la jirafa que cambia la pantalla por dibujo.
import * as K from '../lib/casa.js';
import { foto, linea, agrupar, subtitulos, pastilla, borde, marca, recorte, producto, resorte, paso, mezcla, lim, sale, W, H } from '../lib/real.js';
import { hoja, trazar, pinta, lapiz } from '../lib/papel.js';
const { THREE, scene, hemi, fill, sun, lawn, hedge, tree, floor, wall, windowFrame, picture, roomLight, sofa, rug, lamp, plant, rbox, box, matte, gloss, woodTex, group, blob, makeSim, STAND, mixPose, smooth, track, gameCam } = K;
const elipse = (cx, cy, a, b, r = 0, n = 12, i0 = 0) => Array.from({ length: n + 1 }, (_, i) => { const t = i0 + (i % n) / n * Math.PI * 2, X = Math.cos(t) * a, Y = Math.sin(t) * b; return [cx + X * Math.cos(r) - Y * Math.sin(r), cy + X * Math.sin(r) + Y * Math.cos(r)]; });
const CONEJO = [ // orejas, cabeza, cuerpo, patas, cara
  [[455, 640], [400, 520], [385, 380], [430, 310], [490, 370], [510, 500], [515, 625]], [[565, 625], [575, 500], [600, 370], [660, 310], [700, 385], [680, 520], [625, 645]],
  [[515, 625], [565, 625], [625, 645], [700, 720], [715, 810], [660, 895], [540, 925], [420, 895], [365, 810], [380, 720], [455, 640], [515, 625]],
  [[430, 900], [350, 1010], [325, 1150], [375, 1260], [540, 1290], [705, 1260], [755, 1150], [730, 1010], [650, 900]], elipse(430, 1270, 75, 42), elipse(650, 1270, 75, 42),
  elipse(465, 765, 15, 24), elipse(615, 765, 15, 24), [[515, 818], [540, 806], [565, 818], [540, 842], [515, 818]], [[540, 842], [538, 868], [510, 880], [488, 868]], [[540, 842], [542, 868], [570, 880], [592, 868]],
  [[440, 830], [370, 815]], [[440, 850], [372, 862]], [[640, 830], [710, 815]], [[640, 850], [708, 862]], elipse(770, 1200, 46, 44)];
const PEZ = [[[250, 860], [380, 700], [590, 660], [770, 780], [830, 860], [770, 940], [590, 1060], [380, 1020], [250, 860]], [[800, 830], [930, 700], [960, 860], [930, 1020], [800, 890]], elipse(400, 820, 22, 26), [[520, 690], [590, 560], [690, 700]], [[540, 780], [590, 860], [540, 940]], [[650, 780], [700, 860], [650, 940]]];
const COHETE = [[[540, 380], [650, 520], [690, 720], [670, 1000], [410, 1000], [390, 720], [430, 520], [540, 380]], elipse(540, 680, 66, 66), [[400, 820], [290, 960], [300, 1090], [415, 990]], [[680, 820], [790, 960], [780, 1090], [665, 990]], [[460, 1010], [480, 1150], [540, 1260], [600, 1150], [620, 1010]]];
const GATO = [[[360, 640], [340, 440], [470, 560], [610, 560], [740, 440], [720, 640], [750, 780], [680, 910], [540, 950], [400, 910], [330, 780], [360, 640]], elipse(450, 740, 18, 30), elipse(630, 740, 18, 30), [[515, 815], [565, 815], [540, 845], [515, 815]], [[540, 845], [500, 885], [465, 865]], [[540, 845], [580, 885], [615, 865]], [[400, 830], [270, 810]], [[400, 860], [275, 890]], [[680, 830], [810, 810]], [[680, 860], [805, 890]], [[430, 935], [380, 1100], [420, 1240], [660, 1240], [700, 1100], [650, 935]]];

// ---------- la sala, media tarde ----------
scene.background = new THREE.Color(0x9fd3f2); scene.fog = new THREE.Fog(0x9fd3f2, 16, 40);
const X0 = -2.3, X1 = 2.3, Z0 = -1.6, Z1 = 2.0;
lawn(); hedge(-3.6, 3.0, 3.4); hedge(3.4, 3.0, 3); tree(-4.6, -1.4, 1.1); tree(4.8, -1.8, 1);
floor(X0, X1, Z0, Z1, '#b98a55', 'planks', [.5, .5]);
const wb = wall([X0, Z0], [X1, Z0], { paper: 'mustard', holes: [[.62, 1.45, 1.0, .85]] }); windowFrame(wb, .62, 1.45, 1.0, .85, '#f2ecdc');
wall([X1, Z0], [X1, Z1], { paper: 'mustard', cut: [[0, 2.35], [1.0, 2.35], [1.5, .16], [Z1 - Z0, .16]] });
wall([X0, Z1], [X0, Z0], { paper: 'mustard', cut: [[0, .16], [1.7, .16], [2.3, 2.35], [Z1 - Z0, 2.35]] });
wall([X1, Z1], [X0, Z1], { paper: 'mustard', cut: [[0, .12], [X1 - X0, .12]], base: false });
const cuadroFlor = picture(wb, 2.35, 1.72, .9, .55, (g, w, h) => { g.fillStyle = '#bfe3dc'; g.fillRect(0, 0, w, h); g.fillStyle = '#5fb7a8'; g.beginPath(); g.moveTo(0, h); g.lineTo(w * .35, h * .35); g.lineTo(w * .6, h * .75); g.lineTo(w * .78, h * .5); g.lineTo(w, h); g.fill(); g.fillStyle = '#ffd34d'; g.beginPath(); g.arc(w * .75, h * .25, 12, 0, 7); g.fill(); }, '#5a2c18');
roomLight(0, .6, 4.2, 6, 0xfff0d0);
sofa(null, 0, -.85, 0, '#2f8f86'); rug(.1, .75, 2.9, 1.5, '#e8705f', '#fff0d0', '#3b4aa0'); lamp(null, 1.75, -1.15, 1.5); plant(null, -1.7, 0, -1.1, 1.9);
for (const [x, z, c, r] of [[-1.35, 1.25, 0x4f7be0, .3], [-1.15, 1.42, 0xf3c14e, .8], [1.55, 1.3, 0xe8705f, .5]]) { const g = group(null, x, .09, z, r); rbox(g, .18, .18, .18, .02, gloss({ color: c }), 0, 0, 0); }
const papa = makeSim({ shirt: '#e07b39', trim: '#fff0d0', jeans: '#4a5a78', hair: '#2f1d13', skin: '#dda67e' });
const nino = makeSim({ shirt: '#4f7be0', trim: '#fff', jeans: '#7a5cc0', hair: '#2f1d13', skin: '#dda67e', shoes: '#fff' }); nino.root.scale.setScalar(.62); nino.B.head.scale.setScalar(1.4);
const fP = blob(scene, .8, .62, 0, 0, .5, .02), fN = blob(scene, .5, .4, 0, 0, .5, .021);
// tablet con pantalla que brilla
const pant = document.createElement('canvas'); pant.width = 256; pant.height = 176; const pg = pant.getContext('2d'), pTex = new THREE.CanvasTexture(pant); pTex.colorSpace = THREE.SRGBColorSpace;
const tablet = new THREE.Group(); scene.add(tablet); rbox(tablet, .4, .29, .025, .012, gloss({ color: 0x20242e }), 0, 0, 0); const cara = new THREE.Mesh(new THREE.PlaneGeometry(.36, .25), new THREE.MeshBasicMaterial({ map: pTex })); cara.position.z = .014; tablet.add(cara); const cara2 = cara.clone(); cara2.position.z = -.014; cara2.rotation.y = Math.PI; tablet.add(cara2);
const brillo = new THREE.PointLight(0x7fc4ff, 1.6, 1.3, 1.6); scene.add(brillo);
function pantalla(t) { pg.fillStyle = '#6fd0ff'; pg.fillRect(0, 0, 256, 176); pg.fillStyle = '#57c063'; pg.fillRect(0, 126, 256, 50); const s = Math.abs(Math.sin(t * 6)); pg.fillStyle = '#ffd34d'; for (let i = 0; i < 4; i++) { pg.beginPath(); pg.arc(((i * 80 - t * 130) % 320 + 320) % 320 - 20, 66, 13, 0, 7); pg.fill(); } pg.fillStyle = '#f0503c'; pg.beginPath(); pg.roundRect(76, 88 - 46 * s, 40, 40, 10); pg.fill(); pg.fillStyle = '#fff'; pg.fillRect(98, 98 - 46 * s, 9, 11); pTex.needsUpdate = true; }

const SX = .05, SZ = -.62;                               // puesto del niño en el sofá
const jugando = (t) => ({ ...STAND, pos: [SX, .16, SZ], yaw: 0, drop: .46, spine: [.16, 0, 0], neck: [.2, 0, 0], head: [.22, .05 * Math.sin(t * 2), 0], handL: [.17, .86, .36], handR: [-.17, .86, .36], elbowL: [1, -.6, 0], elbowR: [-1, -.6, 0], curlL: .7, curlR: .7, footL: [.13, .3, .5], footR: [-.13, .3, .5] });
const grito = (t) => { const s = Math.sin(t * 31), j = Math.abs(Math.sin(t * 9)); return { ...STAND, pos: [.05, .1 * j, .2], yaw: .15 * Math.sin(t * 7), drop: .05, spine: [-.12, 0, .05 * s], head: [-.38, .06 * s, .05 * s], handL: [.42, 1.32 + .12 * s, .12], handR: [-.42, 1.32 - .12 * s, .12], elbowL: [1, -.6, 0], elbowR: [-1, -.6, 0], curlL: 1.2, curlR: 1.2 }; };
const PP = { ...STAND, pos: [1.12, 0, -.05], yaw: -1.2 };
const acerca = (k) => ({ ...PP, pos: [1.22 - .3 * k, 0, 0], spine: [.1 + .2 * k, 0, 0], head: [.15, 0, 0], handL: [.12, .95, .3 + .28 * k], handR: [-.12, .95 + .0 * k, .3 + .28 * k], elbowL: [1, -.4, -.3], elbowR: [-1, -.4, -.3], curlL: .3, curlR: .3 });
const alto = (t) => ({ ...PP, pos: [1.15, 0, .1], yaw: -.75, spine: [-.05, 0, 0], head: [.1, .1 * Math.sin(t * 3), 0], handL: [.2, 1.02, .22], handR: [-.24, 2.02, .1], elbowL: [1, -.3, -.3], elbowR: [-1, .1, .1], curlL: .4, curlR: .9 });
const tapa = (t) => ({ ...PP, pos: [1.22, 0, .15], yaw: -.7, drop: .06, spine: [.16, 0, 0], head: [.22, .06 * Math.sin(t * 20), 0], handL: [.16, 1.62, .1], handR: [-.16, 1.62, .1], elbowL: [1, .2, .3], elbowR: [-1, .2, .3], curlL: .2, curlR: .2 });

export async function crear(E) {
  const APAGA = `vec2 lz=u-vec2(.355,.44); float hz=smoothstep(.16,.0,length(lz*vec2(1.,.75)-vec2(0.,-.045))); float yb=(.462-u.y)/.14; float hb=smoothstep(.034+.075*yb+.02,.034+.075*yb-.012,abs(u.x-.36+.01*yb))*smoothstep(-.02,.05,yb)*smoothstep(1.25,.75,yb); k=mix(k, max(k-vec3(.30,.27,.22)*hb*(1.-.55*yb),k*.35), e.x); k=mix(k, k*vec3(.60,.62,.80)*.74, e.x)+vec3(1.,.72,.30)*hz*e.y;`;
  const F0 = await foto('dibujo', APAGA), jir = await recorte('mesa-jirafa'), S = agrupar(E.tiempos, { tam: 86 }), { L, F, T } = E, papel = hoja(W + 240, H + 240, { base: [255, 254, 250], semilla: 9 });
  const D = trazar(CONEJO), otros = [['Un pez', PEZ, '#2E9BE6'], ['Un cohete', COHETE, '#F0503C'], ['Un gato', GATO, '#9B5DE5']].map(([n, p, c]) => [n, trazar(p), c]);
  const tQ = T('tablet') - .25, t1 = T('Uno') - .08, t2 = T('Dos') - .08, t3 = F(1) + .42, tYa = L(2) - .12, tEs = T('escondió') - .55, tCi = T('cinco') - .55, tNo = L(3) - .12, tCamb = T('Cámbiesela') - .1, on = tCamb + .35, tPro = L(4) - .1, tHoja = T('hoja') - .7, tRep = T('repasarlo') - .25, tLap = T('lápiz') - .3, tLin = L(5) - .12, tSuyo = T('suyo') - .5, tDis = L(6) - .12, tFin = L(7) - .12;
  function mesa(x, u, t, { proy = 0, k = 0, z = 1, cx = 540, cy = 820, giro = 0, dib = D, col = '#4A3A36', luz = '#FF8A1E', pinto = 0, pluma = true, tint = 1 }) {
    x.save(); x.translate(W / 2, H / 2 - 90); x.rotate(giro); x.scale(z, z); x.translate(-cx, -cy); x.drawImage(papel, -120, -120);
    if (proy > 0) { const g = x.createRadialGradient(540, 800, 60, 540, 800, 760); g.addColorStop(0, `rgba(255,236,170,${.62 * proy})`); g.addColorStop(.75, `rgba(255,214,120,${.42 * proy})`); g.addColorStop(.86, `rgba(255,170,60,${.30 * proy})`); g.addColorStop(.9, 'rgba(255,170,60,0)'); x.fillStyle = g; x.fillRect(-120, -120, W + 240, H + 240); x.save(); x.shadowColor = luz; x.shadowBlur = 14; pinta(x, dib, 1, { color: luz, ancho: 13, alfa: (.72 + .06 * Math.sin(t * 40)) * proy, guion: [4, 27] }); x.restore(); }
    if (pinto > 0) { x.save(); x.globalAlpha = .78; x.globalCompositeOperation = 'multiply'; const zonas = [[[2, 3], '#CFE5FF'], [[0, 1], '#BBD8FB'], [[4, 5, 15], '#FFFFFF']]; const r = pinto * 1100; x.beginPath(); x.arc(540, 820, r, 0, 7); x.clip(); x.fillStyle = '#C9E0FA'; [0, 1, 2, 3].forEach(i => { x.beginPath(); D.T[i].p.forEach(([a, b], j) => j ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); x.fill(); }); x.fillStyle = '#FFC2D6'; [[438, 440, 24, 90, .08], [645, 440, 24, 90, -.08], [410, 820, 34, 24, 0], [670, 820, 34, 24, 0]].forEach(([a, b, c, d, e]) => { x.beginPath(); x.ellipse(a, b, c, d, e, 0, 7); x.fill(); }); x.fillStyle = '#FFF3D0'; x.beginPath(); x.ellipse(540, 1110, 130, 140, 0, 0, 7); x.fill(); x.restore(); }
    const pt = pinta(x, dib, k, { color: col, ancho: 15, temblor: .9 }); if (pluma && k > 0 && k < 1) lapiz(x, pt[0], pt[1] - 3, { e: .95, ang: -.9 + Math.sin(t * 5) * .03 }); x.restore();
    if (tint < 1) { x.fillStyle = `rgba(20,22,58,${1 - tint})`; x.fillRect(0, 0, W, H); } const s = x.createLinearGradient(0, 0, W, H); s.addColorStop(0, 'rgba(255,236,200,.16)'); s.addColorStop(1, 'rgba(96,66,40,.28)'); x.fillStyle = s; x.fillRect(0, 0, W, H);
  }
  const TOMAS = [[-1, [.1, .72, -.3], -6, 30, 400, 24], [t1 - .02, [.35, .95, -.1], 8, 24, 470, 12], [t2, [.5, 1.1, 0], 14, 22, 540, 14], [t3, [.12, .95, .2], 0, 13, 760, 10], [t3 + .62, [.4, .8, .1], -8, 34, 350, -14], [tYa, [.05, .72, -.2], 7, 30, 430, 12], [tEs, [.02, .8, -.45], -4, 18, 640, 12], [tCi, [.25, .75, -.2], 10, 34, 380, 12]];
  function casa(x, t) {
    const g = t >= t3 && t < tYa, u3 = t - t3, h = [t1, t2, tYa, tEs, tCi].reduce((s, q) => s + (t > q ? Math.exp(-(t - q) * 7) : 0), 0) + (g ? 2.2 * Math.exp(-u3 * .9) : 0), c = TOMAS.filter((q) => t >= q[0]).pop(), u = t - Math.max(0, c[0]);
    gameCam({ target: c[1], az: c[2] + u * 2.2, pitch: c[3], zoom: c[4] + u * c[5], shake: [.016 * h * Math.sin(t * 61), .02 * h * Math.cos(t * 53)] });
    const quita = smooth(tQ, tQ + .5, t), sube = smooth(tQ + .5, tQ + .95, t), con = t < tQ + .5 || t >= tYa; // ¿tiene el niño la tablet?
    const P = t >= tYa ? { ...tapa(t), handL: [.24, 1.02, .2], handR: [-.24, .98, .22], elbowL: [1, -.2, -.4], elbowR: [-1, -.2, -.4], spine: [0, 0, 0], head: [.1, .12 * Math.sin(t * 9), 0] } : g && u3 > .3 ? tapa(t) : mixPose(acerca(quita), alto(t), sube);
    papa.pose(P); papa.face(g ? 'panic' : t >= tYa ? 'curious' : 'calm'); fP.position.set(P.pos[0], .02, P.pos[2]);
    const sinT = { ...jugando(t), head: [-.05, .5, 0], handL: [.2, .8, .3], handR: [-.2, .8, .3] }, N = g ? grito(t) : con ? jugando(t) : sinT; nino.pose(N); nino.face(g ? 'grito' : con ? 'nino' : 'serio'); fN.position.set(N.pos[0], .021, N.pos[2]); fN.visible = g;
    pantalla(t); const mano = papa.B.handR.getWorldPosition(new THREE.Vector3());
    if (con) { tablet.position.set(SX, .16 + .56 + .02 * Math.sin(t * 5), SZ + .3); tablet.rotation.set(-.75, Math.PI, 0); if (t < tYa) tablet.position.lerp(mano, quita * .3); } else { tablet.position.copy(mano).add(new THREE.Vector3(0, .13, .03)); tablet.rotation.set(0, -.3 + .1 * Math.sin(t * 8), .15); }
    brillo.position.copy(tablet.position).add(new THREE.Vector3(0, .12, con ? -.1 : .2)); brillo.intensity = con ? .45 : .4;
    K.pintaCasa(x);
    if (g) { x.fillStyle = `rgba(255,40,30,${.16 + .1 * Math.sin(t * 40)})`; x.fillRect(0, 0, W, H); const [X, Y] = K.enPantalla(nino.mouth()); x.save(); x.translate(X, Y); for (let i = 0; i < 4; i++) { const p = (u3 * 1.7 + i / 4) % 1; x.globalAlpha = (1 - p) * .8; x.strokeStyle = '#fff'; x.lineWidth = 16 * (1 - p) + 3; x.beginPath(); x.arc(0, 0, 70 + p * 620, 0, 7); x.stroke(); } x.restore(); }
    if (t < t3) K.barras(x, [['Pila', .03], ['Paz', t < t1 ? .95 : t < t2 ? .6 : .3], ['Grito', t < t1 ? .02 : t < t2 ? .5 : .97, true]], 60, 1130, t, { w: 460 });
  }
  const tablon = (cruz) => (x) => { x.fillStyle = '#20242e'; x.beginPath(); x.roundRect(-54, -40, 108, 80, 12); x.fill(); x.fillStyle = '#6fd0ff'; x.fillRect(-44, -30, 88, 60); if (cruz === 1) { x.fillStyle = '#fff'; x.beginPath(); x.arc(0, 0, 27, 0, 7); x.fill(); x.strokeStyle = '#1d4fa3'; x.lineWidth = 7; x.stroke(); x.lineCap = 'round'; x.beginPath(); x.moveTo(0, -16); x.lineTo(0, 0); x.lineTo(12, 7); x.stroke(); } if (cruz === 2) { x.fillStyle = '#e8705f'; x.beginPath(); x.roundRect(-60, 2, 120, 50, 12); x.fill(); } if (cruz === 3) { x.font = '900 58px Gabarito'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#e8140f'; x.fillText('5', 0, 3); } };
  const num = (x, n, t, a) => { const k = resorte(t, a, 3.4, .45); if (k <= 0) return; x.save(); x.translate(W / 2, 470); x.scale(k, k); x.rotate(n % 2 ? -.06 : .06); borde(x, String(n), 0, 0, 420, { color: n === 2 ? '#FFB020' : '#FFD23F', linea: '#1A1530', g: .1, fuente: 'Unbounded', sombra: .5 }); x.restore(); };
  const ed = linea([
    { a: 0, dibuja: (x, u, t) => casa(x, t) },
    { a: tNo, entra: 'barrido', dibuja: (x, u) => F0.pinta(x, { cx: .64, cy: .43, z: 1.95 + u * .15, px: -.02 + u * .025, dol: .05 * u, e: [.35, 0, 0, 0] }) },
    { a: tCamb, entra: 'zoom', dibuja: (x, u, t) => { const k = paso(t, on, .12, (q) => q); F0.pinta(x, { cx: .37, cy: .5, z: 2.0 + u * .22, px: .02 - u * .02, dol: .05 * u, e: [1 - k, .5 * k * (1 + .5 * Math.exp(-(t - on) * 5)), 0, 0], luz: 1.04 }); } },
    { a: tPro, entra: 'zoom', dibuja: (x, u) => F0.pinta(x, { cx: .5, cy: .5, z: 1.1 + u * .09, px: -.03 + u * .025, dol: .05 * u, luz: 1.07 }) },
    { a: tHoja, entra: 'barrido', dibuja: (x, u, t) => mesa(x, u, t, { proy: lim(u / .25), k: lim((u - .5) / 8), z: .98 + u * .06, giro: -.04 }) },
    { a: tRep, entra: 'corte', dibuja: (x, u, t) => mesa(x, u, t, { proy: 1, k: mezcla(.12, .36, lim(u / 1.1)), z: 1.75, cx: mezcla(560, 620, u), cy: mezcla(560, 700, u), giro: .06 }) },
    { a: tLap, entra: 'barrido', dibuja: (x, u) => F0.pinta(x, { cx: .42, cy: .69, z: 2.5 + u * .2, px: -.03 + u * .035, dol: .06 * u, luz: 1.06 }) },
    { a: tLin, entra: 'barrido', dibuja: (x, u, t) => mesa(x, u, t, { proy: 1, k: mezcla(.36, 1, lim(u / 1.0)), z: 1.32 + u * .06, cy: 980, giro: .03 }) },
    { a: tSuyo, entra: 'zoom', dibuja: (x, u, t) => mesa(x, u, t, { proy: Math.max(0, .8 - u * 5), k: 1, pinto: sale(lim((u - .1) / .7)), z: 1.02 + u * .07, giro: -.03 + u * .012, pluma: false }) },
    ...otros.map(([n, d, c], i) => ({ a: tDis + i * (tFin - tDis) / 4, entra: i ? 'corte' : 'sube', dibuja: (x, u, t) => mesa(x, u, t, { dib: d, proy: 1, luz: c, k: lim((u - .1) / .36), col: '#3E3532', z: 1.04 + u * .12, giro: [.04, -.04, .03][i] }) })),
    { a: tDis + 3 * (tFin - tDis) / 4, entra: 'zoom', dibuja: (x, u) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#FFE08A'); g.addColorStop(.68, '#FFF2CB'); g.addColorStop(.685, '#F6A94A'); g.addColorStop(1, '#E98A2B'); x.fillStyle = g; x.fillRect(0, 0, W, H); producto(x, jir, 540, 860, 1250 * Math.min(1.03, .8 + .2 * resorte(u + .05, 0, 3, .5)), { sombra: .3 }); } },
    { a: tFin, entra: 'barrido', dibuja: (x, u) => F0.pinta(x, { cx: .56, cy: .45, z: 1.35 + u * .06, px: .03 - u * .02, dol: .05 * u, luz: 1.07 }) },
  ]);
  const op = ['5 min', '1 hora', '¡Nada!'];
  return {
    fondo: ed, vineta: .26,
    encima(x, t) {
      if (t >= t1 && t < t2) num(x, 1, t, t1); if (t >= t2 && t < t3) num(x, 2, t, t2);
      if (t >= t3 && t < tYa) { const u = t - t3, k = resorte(u + .04, 0, 4, .4); [...'¡AAAAAH!'].forEach((l, i) => { x.save(); x.translate(130 + i * 104, 420 + 30 * Math.sin(t * 34 + i * 1.3)); x.rotate(.14 * Math.sin(t * 27 + i)); x.scale(k, k); borde(x, l, 0, 0, 190, { color: '#FF3B2F', linea: '#fff', g: .16, peso: 900, sombra: .5 }); x.restore(); }); }
      if (t >= tYa && t < tNo) { if (t < tEs) K.aviso(x, tablon(1), 'Horario: 1 hora', 'Duró: 4 minutos', t - tYa - .05); else if (t < tCi) K.aviso(x, tablon(2), 'Tablet escondida', 'La encontró en 2 min', t - tEs); else K.aviso(x, tablon(3), '«5 minutos más»', 'Ya van 40', t - tCi); }
      if (t >= tSuyo && t < tDis) pastilla(x, '¡Y sin pantalla!', 540, 330, 96, { fondo: '#2FBF71', color: '#fff', k: resorte(t, tSuyo + .15, 3.2, .5), giro: -.04 });
      if (t >= tDis && t < tFin) otros.forEach(([n, , c], i) => { const a = tDis + i * (tFin - tDis) / 4; if (t >= a && t < a + (tFin - tDis) / 4) pastilla(x, n, 540, 330, 92, { fondo: c, color: '#fff', k: resorte(t + .05, a, 3.8, .5), giro: i % 2 ? .03 : -.03 }); });
      if (t >= tFin) op.forEach((h, i) => pastilla(x, h, [230, 540, 850][i], 360 + (i % 2) * 30, 78, { fondo: i === 2 ? '#E5263A' : '#fff', color: i === 2 ? '#fff' : '#1A1530', k: resorte(t, tFin + .3 + i * .16, 3.2, .5), giro: [-.05, .03, .05][i] }));
      subtitulos(x, S, t, { y: t < tNo ? 1500 : 1450, estilo: 'cinta', linea: '#FF7A1A', activo: '#FFF08A' });
      if (t > tFin) marca(x, resorte(t, F(7) - .6, 3, .65), { y: 1590, fondo: '#fff', color: '#C24E00', txt: 'TU MARCA · Jirafa proyectora' });
    },
    musica: { estilo: 'madera', tono: 58, bpm: 112, semilla: 85, vol: .7 },
    sonidos: [{ t: tQ + .45, tipo: 'aire', vol: .7 }, { t: t1, tipo: 'sello', vol: .7 }, { t: t2, tipo: 'sello', vol: .8 }, { t: t3, tipo: 'impacto', vol: .9 }, ...[0, .26, .52, .78].map((q) => ({ t: t3 + q, tipo: 'bocina', vol: .5 })), ...[tYa, tEs, tCi].map((q) => ({ t: q + .05, tipo: 'pop', vol: .8 })), { t: tEs + .3, tipo: 'puerta', vol: .5 }, ...[tNo, tHoja, tLap, tLin, tFin].map((q) => ({ t: q - .06, tipo: 'aire', vol: .7 })), { t: on, tipo: 'interruptor', vol: 1.1 }, { t: on + .1, tipo: 'estrellas', vol: .5 }, ...[tHoja + .5, tRep, tLin].map((q) => ({ t: q, tipo: 'lapiz', n: 2, vol: .7 })), { t: tSuyo + .1, tipo: 'campana', vol: .6 }, ...[0, 1, 2, 3].map((i) => ({ t: tDis + i * (tFin - tDis) / 4, tipo: 'pop', vol: .8 })), ...op.map((_, i) => ({ t: tFin + .3 + i * .16, tipo: 'pop', vol: .6 }))],
  };
}
