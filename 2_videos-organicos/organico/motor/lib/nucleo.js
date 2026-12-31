// Motor de video TU MARCA: cada cuadro es una función pura del tiempo (t en segundos).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export { THREE, RoundedBoxGeometry };
export const W = 1080, H = 1920, FPS = 30;
export const C = {
  noche: '#0B1233', noche2: '#131D4D', tinta: '#0F1A4A', azul: '#1C2E7E',
  plata: '#E9EDF3', plata2: '#D5DCE7', maiz: '#FFC83D', frambuesa: '#B3203A', crema: '#F5F0E4',
};

// ---------- tiempo ----------
export const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mezcla = (a, b, k) => a + (b - a) * k;
export const suave = k => k * k * (3 - 2 * k);
export const sale = k => 1 - Math.pow(1 - k, 3);
export const saleFuerte = k => 1 - Math.pow(1 - k, 5);
export const entra = k => k * k * k;
export const ambos = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
/** Avance 0→1 entre t0 y t0+d con suavizado. */
export const paso = (t, t0, d = 0.5, f = ambos) => f(lim((t - t0) / d));
/** Resorte 0→1 con rebote (f = vueltas por segundo, z = freno). */
export function resorte(t, t0, f = 2.2, z = 0.42) {
  const x = t - t0; if (x <= 0) return 0;
  const w = 2 * Math.PI * f, wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + (z * w / wd) * Math.sin(wd * x));
}
/** Pista de claves [[t, valor|[..]], ...] con suavizado entre claves. */
export function pista(claves, f = ambos) {
  return t => {
    if (t <= claves[0][0]) return claves[0][1];
    for (let i = 1; i < claves.length; i++) {
      const [t1, v1, g] = claves[i], [t0, v0] = claves[i - 1];
      if (t <= t1) {
        const k = (g || f)(lim((t - t0) / (t1 - t0)));
        return Array.isArray(v0) ? v0.map((v, j) => mezcla(v, v1[j], k)) : mezcla(v0, v1, k);
      }
    }
    return claves[claves.length - 1][1];
  };
}
export function azar(semilla = 1) {
  let a = semilla >>> 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
}
export const flota = (t, f = 0.35, a = 0.05, fase = 0) => Math.sin((t * f + fase) * Math.PI * 2) * a;

// ---------- piezas ----------
export const mate = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.62, metalness: 0, ...o });
export const vinilo = (color, o = {}) => new THREE.MeshPhysicalMaterial({
  color, roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.35, sheen: 0.25, sheenRoughness: 0.6, ...o });
export function malla(geo, mat, x = 0, y = 0, z = 0, sombra = true) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z);
  m.castShadow = sombra; m.receiveShadow = sombra; return m;
}
export const caja = (w, h, d, r, mat, x, y, z) => malla(new RoundedBoxGeometry(w, h, d, 5, Math.min(r, w / 2, h / 2, d / 2) * 0.999), mat, x, y, z);
export const bola = (r, mat, x, y, z) => malla(new THREE.SphereGeometry(r, 48, 32), mat, x, y, z);
export const capsula = (r, l, mat, x, y, z) => malla(new THREE.CapsuleGeometry(r, l, 10, 24), mat, x, y, z);
export const cilindro = (r1, r2, h, mat, x, y, z) => malla(new THREE.CylinderGeometry(r1, r2, h, 56), mat, x, y, z);
export function grupo(...hijos) { const g = new THREE.Group(); hijos.forEach(h => g.add(h)); return g; }
export function torno(puntos, mat, seg = 64) {
  return malla(new THREE.LatheGeometry(puntos.map(p => new THREE.Vector2(p[0], p[1])), seg), mat);
}

export function lienzo(w, h, dibujar) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'); if (dibujar) dibujar(x, w, h); return c;
}
export function textura(canvas) {
  const t = new THREE.CanvasTexture(canvas); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
/** Lámina con dibujo de canvas. px = píxeles por unidad. */
export function lamina(w, h, dibujar, { px = 320, mat = {}, basico = false } = {}) {
  const c = lienzo(Math.round(w * px), Math.round(h * px), (x, a, b) => dibujar(x, a, b, px));
  const tex = textura(c);
  const M = basico ? new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, ...mat })
    : new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.75, ...mat });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), M);
  m.receiveShadow = !basico; m.userData = { c, x: c.getContext('2d'), tex, px, dibujar };
  m.redibujar = f => { const x = m.userData.x; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.width, c.height); f(x, c.width, c.height, px); tex.needsUpdate = true; };
  return m;
}
/** Tarjeta con grosor y cara dibujada (y reverso opcional). */
export function tarjeta(w, h, g, color, dibujar, { r = 0.12, px = 320, reverso, mat = {} } = {}) {
  const base = caja(w, h, g, Math.min(r, g / 2), mate(color, mat));
  // esquinas redondas de verdad: se extruye un rectángulo redondeado
  const s = new THREE.Shape(), a = w / 2, b = h / 2;
  s.moveTo(-a + r, -b); s.lineTo(a - r, -b); s.quadraticCurveTo(a, -b, a, -b + r); s.lineTo(a, b - r);
  s.quadraticCurveTo(a, b, a - r, b); s.lineTo(-a + r, b); s.quadraticCurveTo(-a, b, -a, b - r);
  s.lineTo(-a, -b + r); s.quadraticCurveTo(-a, -b, -a + r, -b);
  const e = Math.min(0.02, g / 3);
  const geo = new THREE.ExtrudeGeometry(s, { depth: g - 2 * e, bevelEnabled: true, bevelSize: e, bevelThickness: e, bevelSegments: 3, curveSegments: 14 });
  geo.translate(0, 0, -(g - 2 * e) / 2);
  base.geometry.dispose(); base.geometry = geo;
  const G = grupo(base);
  if (dibujar) { const f = lamina(w * 0.985, h * 0.985, dibujar, { px, mat }); f.position.z = g / 2 + 0.004; G.add(f); G.userData.cara = f; }
  if (reverso) { const f = lamina(w * 0.985, h * 0.985, reverso, { px, mat }); f.position.z = -g / 2 - 0.004; f.rotation.y = Math.PI; G.add(f); }
  G.userData.base = base; return G;
}
/** Texto suelto en el espacio. */
export function letrero(txt, { alto = 0.6, color = C.crema, fuente = 'Gabarito', peso = 700, px = 260, basico = true, mat = {} } = {}) {
  const tam = Math.round(alto * px), F = `${peso} ${tam}px ${fuente}`;
  const m = document.createElement('canvas').getContext('2d'); m.font = F;
  const w = (m.measureText(txt).width + tam * 0.3) / px;
  return lamina(w, alto * 1.35, (x, a, b) => { x.font = F; x.fillStyle = color; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, a / 2, b * 0.54); }, { px, basico, mat });
}
export function escribe(x, txt, cx, cy, tam, color, { peso = 700, fuente = 'Gabarito', alinea = 'center' } = {}) {
  x.font = `${peso} ${tam}px ${fuente}`; x.fillStyle = color; x.textAlign = alinea; x.textBaseline = 'middle'; x.fillText(txt, cx, cy);
}
/** Foto real de producto (recorte transparente): se muestra tal cual, sin alterar colores. */
export async function foto(url, alto) {
  const tex = await new THREE.TextureLoader().loadAsync(url);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const w = alto * tex.image.width / tex.image.height;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, alto),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, alphaTest: 0.02 }));
  m.renderOrder = 5; m.userData.img = tex.image; return m;
}
/** Mancha de sombra o de luz suave. */
export function halo(w, h, color, fuerza = 1, suma = false) {
  const m = lamina(w, h, (x, a, b) => {
    x.save(); x.scale(a, b); const g = x.createRadialGradient(.5, .5, 0, .5, .5, .5);
    const c = new THREE.Color(color), rgb = `${Math.round(c.clone().convertLinearToSRGB().r * 255)},${Math.round(c.clone().convertLinearToSRGB().g * 255)},${Math.round(c.clone().convertLinearToSRGB().b * 255)}`;
    for (let i = 0; i <= 12; i++) { const k = i / 12; g.addColorStop(k, `rgba(${rgb},${fuerza * Math.pow(Math.cos(k * Math.PI / 2), 2.2)})`); }
    x.fillStyle = g; x.fillRect(0, 0, 1, 1); x.restore();
  }, { px: Math.min(200, 700 / Math.max(w, h)), basico: true, mat: { depthWrite: false, blending: suma ? THREE.AdditiveBlending : THREE.NormalBlending } });
  return m;
}

// ---------- Lunita: la luna que no quiere dormir ----------
export function lunita({ piel = '#F7E9C4', gorro = C.maiz, punta = '#FFFFFF' } = {}) {
  const G = new THREE.Group(), cuerpo = new THREE.Group(); G.add(cuerpo);
  const mp = vinilo(piel, { roughness: 0.55 }), osc = new THREE.MeshPhysicalMaterial({ color: '#1A1F3F', roughness: 0.15, clearcoat: 1 });
  const b = bola(1, mp); b.scale.set(1, 0.96, 0.92); cuerpo.add(b);
  // cráteres suaves
  [[-0.62, 0.38, 0.13], [0.7, -0.36, 0.1], [0.56, 0.42, 0.07]].forEach(([x, y, r]) => {
    const d = malla(new THREE.CircleGeometry(r, 32), mate('#E9D6A4', { roughness: 0.8 }), 0, 0, 0, false); d.castShadow = false;
    const n = new THREE.Vector3(x, y, Math.sqrt(Math.max(0.05, 1 - x * x - y * y))).normalize();
    d.position.set(n.x * 1.003, n.y * 0.964, n.z * 0.925); d.lookAt(d.position.clone().add(n)); cuerpo.add(d);
  });
  const ojos = [], cierres = [];
  [-1, 1].forEach(s => {
    const o = new THREE.Group(); o.position.set(0.31 * s, 0.1, 0.855);
    const e = bola(0.115, osc); e.scale.set(0.88, 1.25, 0.55); e.castShadow = false; o.add(e);
    const br = bola(0.036, new THREE.MeshBasicMaterial({ color: '#fff' }), 0.035, 0.055, 0.056); br.castShadow = false; o.add(br);
    cuerpo.add(o); ojos.push(o);
    const c = malla(new THREE.TorusGeometry(0.11, 0.024, 12, 28, Math.PI), osc, 0.31 * s, 0.12, 0.9, false); c.rotation.z = Math.PI; c.visible = false;
    cuerpo.add(c); cierres.push(c);
    const m = malla(new THREE.CircleGeometry(0.125, 32), new THREE.MeshStandardMaterial({ color: '#F2A08C', roughness: 0.9, transparent: true, opacity: 0.75 }), 0.55 * s, -0.13, 0.785, false);
    m.rotation.y = 0.58 * s; m.rotation.x = 0.12; m.scale.y = 0.72; cuerpo.add(m);
  });
  const bocas = {
    sonrie: malla(new THREE.TorusGeometry(0.12, 0.024, 12, 28, Math.PI), osc, 0, -0.08, 0.915, false),
    plana: malla(new THREE.CapsuleGeometry(0.022, 0.14, 6, 12), osc, 0, -0.16, 0.9, false),
    o: malla(new THREE.SphereGeometry(0.085, 28, 20), mate('#8E2A3A', { roughness: 0.5 }), 0, -0.16, 0.86, false),
    triste: malla(new THREE.TorusGeometry(0.1, 0.024, 12, 28, Math.PI), osc, 0, -0.24, 0.89, false),
  };
  bocas.sonrie.rotation.z = Math.PI; bocas.plana.rotation.z = Math.PI / 2; bocas.o.scale.set(0.9, 1.15, 0.6);
  Object.values(bocas).forEach(m => { m.castShadow = false; cuerpo.add(m); });
  const brazos = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(0.9 * s, -0.22, 0.12);
    const a = capsula(0.115, 0.34, mp, 0, -0.26, 0); p.add(a); p.add(bola(0.145, mp, 0, -0.5, 0)); cuerpo.add(p); return p; });
  const piernas = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(0.34 * s, -0.86, 0.05);
    p.add(capsula(0.13, 0.2, mp, 0, -0.14, 0)); const pie = bola(0.17, vinilo(C.frambuesa), 0, -0.36, 0.07); pie.scale.set(1, 0.72, 1.35); p.add(pie); cuerpo.add(p); return p; });
  // gorro de dormir
  const go = new THREE.Group(); go.position.set(0.05, 0.62, -0.04); go.rotation.z = -0.16; cuerpo.add(go);
  const mg = mate(gorro, { roughness: 0.8 });
  const eje = new THREE.CatmullRomCurve3([[0, 0, 0], [0.05, 0.38, 0], [0.26, 0.74, 0], [0.62, 0.8, 0.02], [0.86, 0.52, 0.05]].map(p => new THREE.Vector3(...p)));
  const N = 40, R = 28, pos = [], idx = [], marco = eje.computeFrenetFrames(N, false);
  for (let i = 0; i <= N; i++) { const k = i / N, p = eje.getPointAt(k), r = 0.7 * Math.pow(1 - k, 0.8) + 0.05;
    for (let j = 0; j <= R; j++) { const a = j / R * Math.PI * 2, v = p.clone().addScaledVector(marco.normals[i], Math.cos(a) * r).addScaledVector(marco.binormals[i], Math.sin(a) * r); pos.push(v.x, v.y, v.z); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < R; j++) { const a = i * (R + 1) + j, d = a + R + 1; idx.push(a, d, a + 1, d, d + 1, a + 1); }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gg.setIndex(idx); gg.computeVertexNormals();
  mg.side = THREE.DoubleSide; go.add(malla(gg, mg));
  const vuelta = malla(new THREE.TorusGeometry(0.7, 0.115, 20, 60), mate(punta, { roughness: 0.95 })); vuelta.rotation.x = Math.PI / 2; go.add(vuelta);
  const pom = bola(0.17, mate(punta, { roughness: 1 }), 0.9, 0.42, 0.06); go.add(pom);
  G.cuerpo = cuerpo; G.brazos = brazos; G.piernas = piernas; G.gorro = go;
  /** cara({ojos:'abiertos|cerrados|sorpresa', boca, mx, my, parpadeo t}) */
  G.cara = ({ ojos: o = 'abiertos', boca = 'sonrie', mx = 0, my = 0, t = 0 } = {}) => {
    const cerr = o === 'cerrados'; const ph = (t % 3.1), pest = ph < 0.14 ? Math.abs(ph - 0.07) / 0.07 : 1;
    ojos.forEach((g, i) => { g.visible = !cerr; const s = o === 'sorpresa' ? 1.28 : 1; g.scale.set(s, s * Math.max(0.08, o === 'sueño' ? 0.42 : pest), 1);
      g.position.x = 0.31 * (i ? 1 : -1) + mx * 0.09; g.position.y = 0.1 + my * 0.08; });
    cierres.forEach(c => { c.visible = cerr; });
    Object.entries(bocas).forEach(([k, m]) => { m.visible = k === boca; });
  };
  G.cara(); return G;
}

// ---------- escenario ----------
export async function crearEscenario() {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  r.setPixelRatio(1); r.setSize(W, H, false);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1;
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
  const escena = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r); escena.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; escena.environmentIntensity = 0.5;
  const cam = new THREE.PerspectiveCamera(28, W / H, 0.1, 200);
  return { r, cv, escena, cam };
}
export function luces(escena, { sol = '#FFF3DC', fuerza = 2.6, pos = [4, 7, 8], cielo = '#C9D6FF', suelo = '#40306A', ambiente = 0.6, contra = '#8FB4FF', contraF = 2.2, area = 7 } = {}) {
  const s = new THREE.DirectionalLight(sol, fuerza); s.position.set(...pos); s.castShadow = true;
  s.shadow.mapSize.set(2048, 2048); s.shadow.radius = 5; s.shadow.bias = -0.0004; s.shadow.normalBias = 0.03;
  Object.assign(s.shadow.camera, { left: -area, right: area, top: area, bottom: -area, near: 0.5, far: 40 });
  s.userData.base = s.position.clone();
  const h = new THREE.HemisphereLight(cielo, suelo, ambiente);
  const c = new THREE.DirectionalLight(contra, contraF); c.position.set(-5, 4, -6);
  escena.add(s, s.target, h, c); return { sol: s, cielo: h, contra: c };
}

// ---------- subtítulos ----------
export function prepararSubtitulos(x, tiempos, { tam = 68, ancho = 860, filas = 2, fuente = 'Gabarito', peso = 700 } = {}) {
  x.font = `${peso} ${tam}px ${fuente}`; const esp = x.measureText(' ').width;
  const grupos = []; let g = null, ult = -1;
  const abrir = () => { g = { filas: [[]], anchos: [0], pal: [] }; grupos.push(g); };
  tiempos.palabras.forEach(p => {
    const w = x.measureText(p.p).width;
    if (p.l !== ult) { abrir(); ult = p.l; }
    let f = g.filas.length - 1;
    if (g.anchos[f] + (g.filas[f].length ? esp : 0) + w > ancho) {
      if (g.filas.length >= filas) { abrir(); f = 0; } else { g.filas.push([]); g.anchos.push(0); f++; }
    }
    const xx = g.anchos[f] + (g.filas[f].length ? esp : 0);
    const q = { ...p, x: xx, w }; g.filas[f].push(q); g.pal.push(q); g.anchos[f] = xx + w;
  });
  grupos.forEach((q, i) => { q.a = q.pal[0].a - 0.06; q.b = i + 1 < grupos.length ? grupos[i + 1].pal[0].a - 0.06 : q.pal.at(-1).b + 0.7; });
  return { grupos, tam, fuente, peso };
}
export function dibujarSubtitulos(x, S, t, e = {}) {
  const { y = 372, activa = '#fff', dicha = 'rgba(255,255,255,.55)', modo = 'aparece', caja: cj, sombra = 'rgba(0,0,0,.35)', inter = 1.16, tinta } = e;
  const g = S.grupos.find(q => t >= q.a && t < q.b); if (!g) return;
  const { tam } = S; x.save(); x.font = `${S.peso} ${tam}px ${S.fuente}`; x.textBaseline = 'middle'; x.textAlign = 'left';
  g.filas.forEach((f, i) => {
    const x0 = (W - g.anchos[i]) / 2, yy = y + i * tam * inter;
    f.forEach(p => {
      const ya = t >= p.a - 0.05, k = lim((t - p.a + 0.05) / 0.12), sig = g.pal[g.pal.indexOf(p) + 1], es = ya && t < (sig ? sig.a - 0.05 : 99);
      if (!ya && modo !== 'resalta') return;
      x.save(); const cx = x0 + p.x + p.w / 2; x.translate(cx, yy);
      if (modo === 'aparece') { const s = mezcla(0.82, 1, sale(k)); x.scale(s, s); x.globalAlpha = k; }
      if (modo === 'sube') { x.translate(0, (1 - sale(k)) * 26); x.globalAlpha = k; }
      if (es && cj) { x.save(); x.fillStyle = cj; const s = mezcla(0.9, 1, sale(k)); x.scale(s, s); x.beginPath(); x.roundRect(-p.w / 2 - 16, -tam * 0.6, p.w + 32, tam * 1.16, 20); x.fill(); x.restore(); }
      if (sombra && !(es && cj)) { x.shadowColor = sombra; x.shadowBlur = 18; x.shadowOffsetY = 3; }
      x.fillStyle = es ? (cj && tinta ? tinta : activa) : (ya ? dicha : (e.futura || dicha));
      x.fillText(p.p, -p.w / 2, tam * 0.03); x.restore();
    });
  });
  x.restore();
}
export function marcaAgua(x, color = 'rgba(255,255,255,.62)', y = 1500) {
  x.save(); x.font = '600 30px Figtree'; x.fillStyle = color; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('TU MARCA', W / 2, y); x.restore();
}
