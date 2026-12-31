// Noche: una sola toma que recorre el cuarto. Hilo conductor: la guirnalda de luces.
import * as N from '../lib/nucleo.js';
const { THREE, C, mate, vinilo, caja, bola, capsula, cilindro, malla, grupo, torno, tarjeta, lamina, escribe, paso, resorte, pista, lim, mezcla, flota } = N;

function vaso() {
  const v = new THREE.MeshPhysicalMaterial({ color: '#DCEBFF', roughness: 0.06, transparent: true, opacity: 0.3, clearcoat: 1, side: THREE.DoubleSide, envMapIntensity: 2.4, depthWrite: false });
  const g = grupo(torno([[0, 0], [0.2, 0], [0.225, 0.04], [0.27, 0.66], [0.255, 0.66], [0.21, 0.07], [0, 0.07]], v));
  const agua = cilindro(0.245, 0.212, 0.4, new THREE.MeshPhysicalMaterial({ color: '#5FA8F5', roughness: 0.05, transparent: true, opacity: 0.82, clearcoat: 1 }), 0, 0.28, 0);
  const borde = malla(new THREE.TorusGeometry(0.262, 0.012, 10, 48), v, 0, 0.66, 0); borde.rotation.x = Math.PI / 2;
  g.add(agua, borde); g.children[0].castShadow = false; g.children[0].renderOrder = 3; return g;
}
function pato() {
  const a = vinilo('#FFC21A'), n = vinilo('#F0672B'), o = vinilo('#141833', { roughness: 0.1 });
  const c = bola(0.42, a); c.scale.set(1.15, 0.82, 0.95); const cola = bola(0.16, a, -0.46, 0.16, 0); cola.scale.set(1.2, 0.8, 0.8);
  const p = malla(new THREE.SphereGeometry(0.12, 24, 16), n, 0.52, 0.5, 0); p.scale.set(1.2, 0.5, 1);
  return grupo(c, cola, bola(0.29, a, 0.22, 0.5, 0), p, bola(0.042, o, 0.42, 0.6, 0.17), bola(0.042, o, 0.42, 0.6, -0.17));
}
function libro() {
  const t = mate(C.frambuesa), h = mate('#FFF8E6');
  const l = tarjeta(0.95, 1.2, 0.05, C.frambuesa, (x, a, b) => { x.fillStyle = C.frambuesa; x.fillRect(0, 0, a, b); x.strokeStyle = C.maiz; x.lineWidth = a * .02; x.strokeRect(a * .08, b * .06, a * .84, b * .88);
    escribe(x, 'OTRO', a / 2, b * .3, a * .23, C.crema, { peso: 800 }); escribe(x, 'CUENTO', a / 2, b * .47, a * .2, C.crema, { peso: 800 }); escribe(x, '☾', a / 2, b * .72, a * .34, C.maiz); }, { r: 0.05, px: 420 });
  l.position.z = 0.12; const tr = caja(0.95, 1.2, 0.05, 0.02, t, 0, 0, -0.12); return grupo(l, caja(0.88, 1.12, 0.2, 0.02, h, 0.02, 0, 0), tr, caja(0.05, 1.2, 0.28, 0.02, t, -0.46, 0, 0));
}
const caraPase = (x, a, b) => {
  x.fillStyle = C.crema; x.fillRect(0, 0, a, b); x.strokeStyle = C.azul; x.lineWidth = b * .018; x.setLineDash([b * .05, b * .035]); x.beginPath(); x.roundRect(a * .035, b * .055, a * .93, b * .89, b * .07); x.stroke(); x.setLineDash([]);
  escribe(x, 'PASE DE LA CAMA', a / 2, b * .21, b * .105, C.azul, { peso: 700 });
  escribe(x, '1', a * .25, b * .57, b * .56, C.frambuesa, { peso: 900 }); escribe(x, 'SALIDA', a * .62, b * .55, b * .25, C.tinta, { peso: 900 });
  escribe(x, 'Vale por esta noche', a / 2, b * .85, b * .08, C.azul, { peso: 500, fuente: 'Figtree' });
};

export async function crear(E) {
  const { escena, camara, T, L, F } = E;
  escena.background = new THREE.Color('#0A1032'); escena.fog = new THREE.Fog('#0A1032', 17, 32); escena.environmentIntensity = 0.32;
  const luz = N.luces(escena, { sol: '#D9E2FF', fuerza: 1.5, pos: [3.5, 6, 8], cielo: '#7F97E8', suelo: '#2A1E4E', ambiente: 0.55, contra: '#6F9BFF', contraF: 1.6, area: 6 });
  const lampara = new THREE.PointLight('#FFC68A', 26, 9, 1.7); lampara.position.set(-2.1, 1.0, 0.2); escena.add(lampara);

  // cuarto largo
  const pared = malla(new THREE.PlaneGeometry(60, 14), mate('#1B2766', { roughness: 0.95 }), 8, 2, -3.2); pared.castShadow = false; escena.add(pared);
  escena.add(caja(60, 0.34, 0.14, 0.04, mate('#E6E3F5'), 8, -2.33, -3.1));
  const piso = malla(new THREE.PlaneGeometry(60, 20), mate('#3A2B5E', { roughness: 0.8 }), 8, -2.5, 3); piso.rotation.x = -Math.PI / 2; escena.add(piso);
  const est = N.azar(4); for (let i = 0; i < 70; i++) { const s = lamina(0.16, 0.16, (x, a) => { x.translate(a / 2, a / 2); x.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? a * .2 : a * .46, q = k * Math.PI / 5 - Math.PI / 2; x.lineTo(Math.cos(q) * r, Math.sin(q) * r); } x.fillStyle = '#3B4BA0'; x.fill(); }); s.position.set(-7 + est() * 28, -1.2 + est() * 6, -3.18); s.rotation.z = est() * 3; s.scale.setScalar(0.7 + est()); escena.add(s); }
  // guirnalda
  const nudos = []; for (let i = 0; i <= 14; i++) nudos.push(new THREE.Vector3(-5 + i * 1.7, i % 2 ? 0.95 : 1.55, -2.6));
  const cuerda = new THREE.CatmullRomCurve3(nudos); escena.add(malla(new THREE.TubeGeometry(cuerda, 240, 0.014, 8), mate('#0A0F2E')));
  const focos = []; for (let i = 0; i < 58; i++) { const p = cuerda.getPointAt((i + 0.5) / 58), m = new THREE.MeshStandardMaterial({ color: C.maiz, emissive: '#FFB52E', emissiveIntensity: 2 }); const f = bola(0.06, m, p.x, p.y - 0.09, p.z); f.castShadow = false; escena.add(f); focos.push(m); }

  // cama vista de frente
  const cama = new THREE.Group(); escena.add(cama); const mad = mate('#F3EBDD', { roughness: 0.55 });
  const cab = tarjeta(3.7, 2.6, 0.24, '#F3EBDD', null, { r: 0.75 }); cab.position.set(0, -1.05, -2.35); cama.add(cab);
  cama.add(caja(3.45, 0.7, 3.6, 0.2, mate('#FFFFFF', { roughness: 0.95 }), 0, -1.6, -0.5));
  const alm = caja(1.7, 0.95, 0.5, 0.25, mate('#FFFFFF', { roughness: 1 }), 0, -0.75, -1.85); alm.rotation.x = -0.28; cama.add(alm);
  const cobija = caja(3.62, 0.72, 2.5, 0.3, mate('#2F4BC4', { roughness: 0.95 }), 0, -1.5, 0.15); cama.add(cobija);
  const dobl = caja(3.66, 0.3, 0.5, 0.15, mate('#8FB0FF', { roughness: 0.95 }), 0, -1.16, -0.98); cama.add(dobl);
  const bulto = bola(0.72, cobija.material, 0, -1.22, -0.1); bulto.scale.set(1.35, 0.55, 1.5); cama.add(bulto);
  const pies = caja(3.8, 0.95, 0.42, 0.18, mad, 0, -1.62, 1.55); cama.add(pies);
  const rot = lamina(3.1, 0.62, (x, a, b) => escribe(x, 'VASO DE AGUA N.º 5', a / 2, b * .55, b * .43, C.frambuesa, { peso: 900 }), { px: 380 }); rot.position.set(0, -1.5, 1.765); cama.add(rot);
  // velador con lámpara
  cama.add(caja(1.1, 1.3, 1, 0.1, mad, -2.65, -1.85, -1.5)); const pant = cilindro(0.3, 0.52, 0.6, new THREE.MeshStandardMaterial({ color: '#FFD9A0', emissive: '#FF9F45', emissiveIntensity: 1.1 }), -2.45, -0.35, -1.5); pant.castShadow = false; cama.add(pant, cilindro(0.05, 0.05, 0.5, mad, -2.45, -0.9, -1.5));

  // personaje
  const lu = N.lunita(); lu.scale.setScalar(0.88); escena.add(lu);
  // cinco vasos en el pie de la cama
  const vasos = [-1.1, -0.55, 0, 0.55, 1.1].map((x, i) => { const v = vaso(); v.scale.setScalar(0.92); v.position.set(x, -1.14, 1.55); escena.add(v); return v; });
  const orden = [0, 1, 3, 4, 2];
  // lo que pide
  const pa = pato(), li = libro(), vg = vaso(); [pa, li, vg].forEach(o => escena.add(o));
  // pase
  const pase = tarjeta(2.9, 1.82, 0.05, C.crema, caraPase, { r: 0.14, px: 400, mat: { roughness: 0.7 } }); escena.add(pase);
  // puerta con luz y cajita de pases
  const px = 5.1; const hueco = malla(new THREE.PlaneGeometry(1.9, 3.5), new THREE.MeshBasicMaterial({ color: '#FFD08A' }), px + 0.5, -0.65, -3.08, false); escena.add(hueco);
  const marco = mate('#E6E3F5'); escena.add(caja(0.22, 3.75, 0.3, 0.05, marco, px - 0.5, -0.6, -3), caja(0.22, 3.75, 0.3, 0.05, marco, px + 1.5, -0.6, -3), caja(2.2, 0.24, 0.3, 0.05, marco, px + 0.5, 1.2, -3));
  const luzP = new THREE.PointLight('#FFB765', 22, 8, 1.7); luzP.position.set(px + 0.6, 0.3, -1.7); escena.add(luzP);
  const caj = new THREE.Group(); caj.position.set(px + 1.0, -1.62, 0.1); escena.add(caj);
  caj.add(caja(1.44, 1.25, 1.0, 0.12, mate(C.frambuesa, { roughness: 0.7 })), caja(1.24, 0.09, 0.2, 0.03, mate('#3A0711'), 0, 0.6, 0.1));
  const et = lamina(1.24, 0.62, (x, a, b) => { x.fillStyle = C.crema; x.beginPath(); x.roundRect(0, 0, a, b, b * .18); x.fill(); escribe(x, 'PASES USADOS', a / 2, b * .53, b * .26, C.frambuesa, { peso: 800 }); }); et.position.set(0, -0.08, 0.506); caj.add(et);
  // el estudio
  const ex = 9.9; const tab = tarjeta(2.95, 3.7, 0.12, '#B98552', null, { r: 0.18 }); tab.position.set(ex, -0.55, -0.4); escena.add(tab);
  const hoja = lamina(2.6, 3.15, (x, a, b) => { x.fillStyle = '#FFFDF6'; x.fillRect(0, 0, a, b);
    escribe(x, 'EL ESTUDIO', a / 2, b * .1, b * .062, C.azul, { peso: 800 }); x.fillStyle = C.plata2; x.fillRect(a * .1, b * .155, a * .8, 4);
    escribe(x, 'Niños de 3 a 6 años', a / 2, b * .215, b * .05, C.tinta, { peso: 600, fuente: 'Figtree' });
    escribe(x, 'SIN PASE', a * .28, b * .84, b * .045, C.tinta, { peso: 800 }); escribe(x, 'CON PASE', a * .72, b * .84, b * .045, C.tinta, { peso: 800 });
    escribe(x, 'Dibujo ilustrativo, no son cifras', a / 2, b * .9, b * .029, '#5A648C', { peso: 600, fuente: 'Figtree' });
    escribe(x, 'Moore, Friman y otros, J Pediatr Psychol, 2007', a / 2, b * .945, b * .029, '#5A648C', { peso: 500, fuente: 'Figtree' }); }, { px: 400 }); hoja.position.set(ex, -0.68, -0.32); escena.add(hoja);
  const clip = caja(1.0, 0.26, 0.2, 0.08, new THREE.MeshStandardMaterial({ color: '#D7DEEA', metalness: 0.85, roughness: 0.28 }), ex, 1.12, -0.28); escena.add(clip);
  const huellas = []; const hueM = vinilo(C.frambuesa), hueB = vinilo(C.azul); // huellas = salidas de la cama
  const huella = m => { const p = bola(0.12, m); p.scale.set(0.78, 1.15, 0.35); const g = grupo(p); [-0.09, -0.03, 0.035, 0.09].forEach((x, i) => { const d = bola(0.034, m, x, 0.18 - Math.abs(i - 1.2) * 0.012, 0); d.scale.z = 0.5; g.add(d); }); return g; };
  for (let i = 0; i < 6; i++) { const h = huella(hueM); h.position.set(ex - 0.57 + (i % 2 ? 0.23 : -0.23), -1.4 + Math.floor(i / 2) * 0.5 + (i % 2) * 0.16, -0.27); h.rotation.z = i % 2 ? -0.18 : 0.18; escena.add(h); huellas.push([h, 0]); }
  for (let i = 0; i < 2; i++) { const h = huella(hueB); h.position.set(ex + 0.57 + (i % 2 ? 0.23 : -0.23), -1.4 + (i % 2) * 0.16, -0.27); h.rotation.z = i % 2 ? -0.18 : 0.18; escena.add(h); huellas.push([h, 1]); }
  // mesa: cartón y marcador
  const mx = 14.9; const mesa = caja(6.4, 0.3, 4, 0.12, mate('#C78F5A', { roughness: 0.6 }), mx, -2.0, 0.2); escena.add(mesa);
  const cart = tarjeta(2.7, 1.7, 0.09, '#C9965F', (x, a, b) => {}, { r: 0.08, px: 400, mat: { roughness: 0.95 } }); cart.position.set(mx, -0.72, 0.3); cart.rotation.x = -0.16; escena.add(cart);
  const trazo = cart.userData.cara; const base = N.lienzo(1064, 670, (x, a, b) => { x.fillStyle = '#CF9D67'; x.fillRect(0, 0, a, b); const r = N.azar(3); for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(${r() > .5 ? '255,235,200' : '110,70,30'},${r() * .12})`; x.fillRect(r() * a, r() * b, 6 + r() * 40, 1.5); } });
  const texto = N.lienzo(1064, 670, (x, a, b) => { escribe(x, '1 SALIDA', a / 2, b * .52, b * .36, '#131D4D', { peso: 900 }); });
  const marc = new THREE.Group(); marc.add(cilindro(0.13, 0.13, 1.25, vinilo('#131D4D'), 0, 0.92, 0), cilindro(0.135, 0.135, 0.42, vinilo('#F5F0E4'), 0, 0.98, 0), cilindro(0.12, 0.05, 0.2, vinilo('#0a0f2c'), 0, 0.2, 0), cilindro(0.045, 0.02, 0.12, mate('#0a0f2c'), 0, 0.06, 0)); escena.add(marc);

  // --- tiempos ---
  const tA = T('agua'), tB = T('baño'), tC = T('cuento'), tD = T('dormirse'), tTar = T('tarjeta'), tPase = T('pase'), tUna = T('una', 2);
  const tLev = T('levanta'), tEnt = T('entrega'), tAc = T('acabaron'), tEst = T('estudio'), tSal = T('salieron'), tHag = L(6), tCar = T('cartón'), tMar = T('marcador'), tEnv = L(7), tQui = T('quinto');
  const cam = pista([[0, [0.12, 0.3, 10.1, 0, -0.2, 0, 0.05]], [L(1), [0, 0.5, 12.2, 0, 0.0, 0, 0.05], N.sale], [L(2) - 0.1, [0.4, 0.55, 12.9, 0, 0.1, 0, 0.05], N.suave], [tTar + 0.2, [0, 0.3, 11.4, 0, 0.05, 2, 0.1]], [L(4) - 0.2, [-0.35, 0.3, 11.1, 0, 0.05, 2, 0.1], N.suave],
    [tEnt - 0.05, [px + 0.12, 0.4, 12.2, px + 0.12, 0, 0, 0.05]], [tAc + 0.5, [px + 0.55, 0.5, 11.6, px + 0.35, 0.05, 0, 0.05], N.suave], [tEst + 0.1, [ex - 0.2, 0.2, 12.0, ex, 0.12, 0, 0.05]], [L(6) - 0.35, [ex + 0.3, 0.15, 11.1, ex, 0.1, 0, 0.05], N.suave], [tHag + 0.42, [mx - 0.2, 0.7, 11.2, mx, 0.15, 0, 0.05]], [tEnv - 0.15, [mx + 0.3, 0.5, 10.6, mx, 0.1, 0, 0.05], N.suave],
    [tEnv + 0.5, [0, 0.55, 12.6, 0, 0.05, 0, 0.05]], [E.dura, [0.1, 0.45, 11.4, 0, -0.1, 0, 0.05], N.suave]]);
  let wPrev = -1;
  const aparece = (o, t, t0, t1, s = 1) => { const k = resorte(t, t0, 2.4, 0.45) * (1 - paso(t, t1, 0.3, N.entra)); o.visible = k > 0.002; o.scale.setScalar(Math.max(0.001, k * s)); return k; };

  function actualizar(t) {
    const c = cam(t); camara.pos = [c[0], c[1] + flota(t, 0.2, 0.03), c[2]]; camara.mira = [c[3], c[4], c[5]]; camara.ap = c[6];
    focos.forEach((m, i) => { m.emissiveIntensity = 1.7 + Math.sin(t * 2.2 + i * 1.9) * 0.8; });
    const fin = t > tEnv + 0.1, enCaja = t > L(4) - 0.05 && t < tAc + 1.3;
    // vasos: el quinto cae de golpe en la primera frase
    vasos.forEach((v, i) => { const o = orden.indexOf(i); const cae = o === 4 ? 0.28 : -1; const k = lim((t - cae) / 0.2); v.position.y = -1.14 + (1 - k * k) * 2.6; const g = t - cae - 0.2; v.scale.y = 0.92 - (g > 0 && o === 4 ? Math.exp(-g * 9) * Math.sin(g * 34) * 0.2 : 0);
      const salto = o !== 4 && t > 0.48 ? Math.abs(Math.sin((t - 0.48) * 16)) * Math.exp(-(t - 0.48) * 8) * 0.12 : 0; v.position.y += salto; v.visible = o !== 4 || t > 0.1; });
    // lo que pide salta alrededor
    aparece(vg, t, tA - 0.05, L(2) - 0.1, 1.3); vg.position.set(-1.12, 0.35 + flota(t, .5, .06), 0.7); vg.rotation.z = 0.16 + flota(t, .6, .05);
    aparece(pa, t, tB - 0.05, L(2) - 0.02, 0.8); pa.position.set(1.02, 0.5 + flota(t, .5, .06, .3), 0.8); pa.rotation.set(0.1, -0.55, flota(t, .7, .08));
    aparece(li, t, tC - 0.05, L(2) + 0.04, 0.95); li.position.set(0.0, 1.05 + flota(t, .5, .05, .6), 0.5); li.rotation.set(-0.05, 0.3 + flota(t, .4, .1), -0.1);
    // Lunita
    let x = 0, y = -0.28, z = -0.75, ry = 0, rz = flota(t, .5, .03), oj = 'abiertos', bo = 'sonrie', mx_ = 0, my_ = 0, ap = 0;
    if (t < L(1) - 0.1) { mx_ = 0; my_ = -0.6; oj = 'sorpresa'; bo = 'o'; if (t < 0.3) { bo = 'sonrie'; oj = 'abiertos'; } y += Math.abs(Math.sin(lim((t - 0.45) / 0.5) * Math.PI)) * 0.12; }
    else if (t < L(2) - 0.1) { const m = t < tB - 0.1 ? [-1, 0.3] : t < tC - 0.1 ? [1, 0.3] : t < tD - 0.6 ? [0, 1] : [0, 0]; mx_ = m[0]; my_ = m[1]; y += Math.abs(Math.sin((t - L(1)) * 5.2)) * 0.1; if (t > tD - 0.6) oj = 'sorpresa'; ap = 1; }
    else if (t < L(4) - 0.15) { my_ = t < tPase ? 0.6 : 0.1; ap = 1; bo = t > tPase ? 'sonrie' : 'o'; }
    else if (enCaja) { const k = paso(t, L(4) - 0.1, tEnt - L(4), N.suave), n = 3; x = mezcla(0, px - 0.56, k); z = mezcla(-0.75, 0.2, Math.min(1, k * 2)); y = mezcla(-0.28, -1.5, k) + Math.abs(Math.sin(k * Math.PI * n)) * 0.75 * (1 - k * 0.4); ry = k < 1 ? 0.45 * Math.sin(k * Math.PI) : 0.3 * paso(t, tEnt, .3); rz = Math.sin(k * Math.PI * n * 2) * 0.09; mx_ = 0.8;
      if (t > tEnt + 0.35) { bo = t > tAc ? 'plana' : 'o'; my_ = -0.4; } if (t > tAc) { oj = 'sueño'; rz = 0.05; } }
    if (fin) { oj = 'cerrados'; bo = 'sonrie'; y = -0.62 + flota(t, .28, .03); rz = 0.16; z = -0.95; }
    lu.position.set(x, y, z); lu.scale.setScalar(enCaja ? mezcla(0.88, 0.72, paso(t, L(4) - 0.1, 0.5)) : 0.88); lu.rotation.set(fin ? -0.12 : 0, ry, rz); lu.cara({ ojos: oj, boca: bo, mx: mx_, my: my_, t: t + 1 });
    lu.piernas.forEach(p => { p.visible = enCaja; });
    const br = Math.sin(t * 11) * 0.12; lu.brazos[0].rotation.z = fin ? -0.35 : ap ? -1.9 - br : -0.6; lu.brazos[1].rotation.z = fin ? 0.35 : ap ? 1.9 + br : 0.6; if (enCaja) { lu.brazos[1].rotation.z = t < tEnt + 0.3 ? 1.9 : 0.4; lu.brazos[0].rotation.z = -0.5; }
    // pase: entra girando, va en la mano, cae en la caja
    pase.visible = t > tTar - 0.45 && t < tEnt + 0.75;
    if (t < L(4) - 0.15) { const k = resorte(t, tTar - 0.4, 1.5, 0.55); pase.position.set(0, mezcla(5, 0.3, k), mezcla(4, 2.0, k)); pase.rotation.set(flota(t, .3, .05), (1 - k) * 5 + flota(t, .25, .22), (1 - k) * 0.8 - 0.05); const g = 1 + (t > tUna ? Math.exp(-(t - tUna) * 5) * Math.sin((t - tUna) * 20) * 0.09 : 0); pase.scale.setScalar(0.88 * g); }
    else { const k = paso(t, L(4) - 0.15, 0.45), e = paso(t, tEnt - 0.12, 0.42), c2 = paso(t, tEnt + 0.3, 0.38, N.entra); const ox = mezcla(0, x + 0.8, k), oy = mezcla(0.3, y + 0.6, k), oz = mezcla(2.0, z + 0.7, k);
      pase.position.set(mezcla(ox, px + 1.0, e), mezcla(oy, -0.35, e) - c2 * 1.15, mezcla(oz, 0.2, e)); pase.rotation.set(0, 0, mezcla(-0.05, 0.12 + rz, k) * (1 - e)); pase.scale.setScalar(mezcla(mezcla(0.88, 0.36, k), 0.42, e)); }
    const gc = t - tEnt - 0.68; caj.scale.set(1 + (gc > 0 ? Math.exp(-gc * 8) * Math.sin(gc * 26) * 0.06 : 0), 1 - (gc > 0 ? Math.exp(-gc * 8) * Math.sin(gc * 26) * 0.09 : 0), 1);
    // estudio
    tab.rotation.z = hoja.rotation.z = 0;
    huellas.forEach(([h, g], i) => { const k = resorte(t, g ? tSal + 0.75 + (i - 6) * 0.2 : tSal - 1.55 + i * 0.17, 2.6, 0.5); h.visible = k > 0.01; h.scale.setScalar(Math.max(.001, k * 1.12)); });
    // cartón y marcador
    const kC = resorte(t, tHag + 0.1, 1.8, 0.5); cart.position.y = mezcla(-4, -0.55, kC); cart.rotation.z = (1 - kC) * 0.8 - 0.02;
    const w = lim((t - tCar - 0.05) / (tMar + 0.35 - tCar)); if (w !== wPrev) trazo.redibujar((x_, a, b) => { x_.drawImage(base, 0, 0, a, b); x_.save(); x_.beginPath(); x_.rect(0, 0, a * (0.1 + w * 0.82), b); x_.clip(); x_.drawImage(texto, 0, 0, a, b); x_.restore(); });
    wPrev = w; const wx = -1.35 + (0.1 + w * 0.82) * 2.7, on = w > 0 && w < 1; marc.position.set(mx + wx + 0.02, -0.6 + (on ? Math.sin(w * 62) * 0.24 : 0.05) - (1 - kC) * 4, 0.42 + (on ? 0.02 : 0.35)); marc.rotation.set(0.75, 0, -0.5 + (on ? Math.sin(w * 62) * 0.05 : 0)); marc.visible = t > tHag;
    lampara.intensity = 26 * (fin ? mezcla(1, 0.45, paso(t, tQui, 1.2)) : 1);
  }
  const s = [[0.48, 'vaso', 1], [tA, 'pop', .7], [tB, 'pato', .7], [tC, 'pagina', .8], [L(2) - .05, 'aire', .6], [tTar - .35, 'aire', .8], [tTar + .02, 'tarjeta', .9], [tUna, 'sello', .9], [L(4) + .12, 'salto', .6], [L(4) + .35, 'salto', .6], [tEnt - .1, 'salto', .6], [tEnt + .62, 'caja', 1], [tEst - .5, 'aire', .6],
    ...[0, 1, 2, 3, 4, 5].map(i => [tSal - 1.5 + i * .17, 'paso', .55]), [tSal + .8, 'campana', .5], [tSal + 1, 'campana', .5, 4], [tHag - .05, 'aire', .8], [tHag + .3, 'tarjeta', .8], [tCar, 'marcador', .9, 1.0], [tEnv - .1, 'aire', 1], [tQui, 'vaso', .55], [E.dura - 1.2, 'campana', .35, 7]].map(([a, tipo, vol, n]) => ({ t: a, tipo, vol, n }));
  return { actualizar, luz, encuadre: [.87, .02], brillo: 0.35, vineta: 0.5, sub: { tam: 70, ancho: 850 }, subEstilo: { y: 350, modo: 'aparece', activa: '#fff', dicha: 'rgba(222,230,255,.86)' }, marca: { color: 'rgba(233,237,243,.55)', y: 262 },
    sonidos: s, musica: { estilo: 'cuna', bpm: 96, tono: 60, semilla: 11, vol: 1 } };
}
