// Motor «cine»: fotos reales con profundidad (2.5D), clips con movimiento, cortes y subtítulos. Todo en función del tiempo.
import * as THREE from 'three';
import { W, H, lim, mezcla, paso, resorte, pista, azar, ambos, sale, saleFuerte, entra, suave, lienzo, C } from './nucleo.js';
export { W, H, lim, mezcla, paso, resorte, pista, azar, ambos, sale, saleFuerte, entra, suave, lienzo, C };

// ---------- fotos con profundidad ----------
const cvGL = document.createElement('canvas');
const gl = new THREE.WebGLRenderer({ canvas: cvGL, preserveDrawingBuffer: true, premultipliedAlpha: false });
gl.setPixelRatio(1); gl.setSize(W, H, false); gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.toneMapping = THREE.NoToneMapping;
const camO = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), cuadroGL = new THREE.PlaneGeometry(2, 2);
const VERT = 'varying vec2 s; void main(){ s=position.xy; gl_Position=vec4(position.xy,0.,1.); }';
const FRAG = extra => `precision highp float; varying vec2 s; uniform sampler2D m,p; uniform vec2 c,tam,par; uniform float dol,foc,giro,luz,sat,con,t; uniform vec3 tin; uniform vec4 e;
float pr(vec2 u){ return texture2D(p,clamp(u,.002,.998)).r; }
float rnd(vec2 q){ return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453); }
float rui(vec2 q){ vec2 i=floor(q),f=fract(q); f=f*f*(3.-2.*f); return mix(mix(rnd(i),rnd(i+vec2(1,0)),f.x),mix(rnd(i+vec2(0,1)),rnd(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 q){ float a=.5,r=0.; for(int i=0;i<5;i++){ r+=a*rui(q); q=mat2(1.6,1.2,-1.2,1.6)*q; a*=.5; } return r; }
void main(){ float cg=cos(giro),sg=sin(giro),as=tam.x/tam.y; vec2 v=vec2(s.x*cg-s.y*sg*1.,s.x*sg+s.y*cg); vec2 q=c+v*tam, u=q, off;
 for(int i=0;i<14;i++){ off=(par-(q-c)*dol)*(pr(u)-foc); u=mix(u,q+off,.6); }
 float d=pr(u); vec3 k=texture2D(m,clamp(u,.001,.999)).rgb;
 { ${extra || ''} }
 float g=dot(k,vec3(.299,.587,.114)); k=mix(vec3(g),k,sat); k=(k-.5)*con+.5; k*=luz*tin; gl_FragColor=vec4(k,1.); }`;
/** Foto con mapa de profundidad. pinta(x, {cx,cy: centro 0..1 (y hacia abajo), z: acercamiento, px,py: cámara, dol: avance en 3D, foc: plano fijo}) */
export async function foto(nombre, extra) {
  const cargar = u => new THREE.TextureLoader().loadAsync(u);
  const [m, p] = await Promise.all([cargar(`material/fotos/${nombre}.jpg`), cargar(`material/fotos/${nombre}-prof.jpg`)]);
  [m, p].forEach(q => { q.colorSpace = THREE.NoColorSpace; q.generateMipmaps = true; q.minFilter = THREE.LinearMipmapLinearFilter; q.anisotropy = 8; });
  const U = { m: { value: m }, p: { value: p } }; ['c', 'tam', 'par'].forEach(n => { U[n] = { value: new THREE.Vector2() }; });
  ['dol', 'foc', 'giro', 'luz', 'sat', 'con', 't'].forEach(n => { U[n] = { value: 0 }; }); U.tin = { value: new THREE.Vector3(1, 1, 1) }; U.e = { value: new THREE.Vector4() };
  const esc = new THREE.Scene(); esc.add(new THREE.Mesh(cuadroGL, new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: FRAG(extra), depthTest: false })));
  const ai = m.image.width / m.image.height;
  return { ai, img: m.image, pinta(x, o = {}) {
    const w = Math.round(o.w || W), h = Math.round(o.h || H), a = w / h, z = o.z || 1, ty = (ai > a ? .5 : .5 * ai / a) / z, tx = ty * a / ai;
    const cx = o.libre ? o.cx : lim(o.cx ?? .5, Math.min(.5, tx), Math.max(.5, 1 - tx)), cy = o.libre ? o.cy : lim(o.cy ?? .5, Math.min(.5, ty), Math.max(.5, 1 - ty));
    U.c.value.set(cx, 1 - cy); U.tam.value.set(tx, ty); U.par.value.set(o.px || 0, o.py || 0); U.dol.value = .065 * Math.tanh((o.dol || 0) / .065); U.foc.value = o.foc ?? .4; U.giro.value = o.giro || 0;
    U.luz.value = o.luz ?? 1; U.sat.value = o.sat ?? 1.04; U.con.value = o.con ?? 1.03; U.t.value = o.t || 0; U.tin.value.set(...(o.tin || [1, 1, 1])); U.e.value.set(...(o.e || [0, 0, 0, 0]));
    gl.setViewport(0, 0, w, h); gl.render(esc, camO); x.drawImage(cvGL, 0, H - h, w, h, o.X || 0, o.Y || 0, w, h);
    /** punto de la foto (0..1) → píxel del cuadro, sin contar la profundidad */
    return (fx, fy) => [(o.X || 0) + ((fx - cx) / tx / 2 + .5) * w, (o.Y || 0) + ((fy - cy) / ty / 2 + .5) * h];
  } };
}

// ---------- clips ----------
const guardados = new Map(), pedidos = new Map();
export const pendientes = () => [...pedidos.values()];
function imagen(url) {
  if (guardados.has(url)) { const b = guardados.get(url); guardados.delete(url); guardados.set(url, b); return b; }
  if (!pedidos.has(url)) pedidos.set(url, fetch(url).then(r => { if (!r.ok) throw Error('falta ' + url); return r.blob(); }).then(createImageBitmap).then(b => {
    guardados.set(url, b); pedidos.delete(url);
    while (guardados.size > 10) { const [k, v] = guardados.entries().next().value; guardados.delete(k); v.close(); } }));
  return null;
}
/** Clip hecho de cuadros (24 por segundo). pinta(x, segundo, {z, cx, cy, giro, filtro}) */
export const clip = (nombre, n) => ({ n, pinta(x, s, { z = 1, cx = .5, cy = .5, giro = 0, filtro = 'none' } = {}) {
  const f = lim(Math.floor(s * 24), 0, n - 1) + 1, b = imagen(`material/clips/${nombre}/${String(f).padStart(3, '0')}.jpg`); if (!b) return;
  const m = .5 / z; cx = lim(cx, m, 1 - m); cy = lim(cy, m, 1 - m);
  x.save(); x.filter = filtro; x.translate(W / 2, H / 2); x.rotate(giro); x.scale(z, z); x.drawImage(b, -cx * W, -cy * H, W, H); x.restore();
} });
export async function recorte(nombre) { const i = new Image(); i.src = `/web/img/producto/${nombre}-900.webp`; await i.decode(); return i; }
/** Producto recortado con sombra de contacto. x,y = centro; al = alto en píxeles. */
export function producto(x, img, cx, cy, al, { giro = 0, sombra = .45, ex = 1, ey = 1, brillo = -1 } = {}) {
  const an = al * img.width / img.height;
  if (sombra) { x.save(); const g = x.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, `rgba(0,0,0,${sombra})`); g.addColorStop(1, 'rgba(0,0,0,0)'); x.translate(cx, cy + al * .485); x.scale(an * .56, al * .055); x.fillStyle = g; x.beginPath(); x.arc(0, 0, 1, 0, 7); x.fill(); x.restore(); }
  x.save(); x.translate(cx, cy + al / 2); x.scale(ex, ey); x.translate(0, -al / 2); x.rotate(giro); x.imageSmoothingQuality = 'high'; x.drawImage(img, -an / 2, -al / 2, an, al); x.restore();
}

// ---------- cortes ----------
const bufA = lienzo(W, H), bufB = lienzo(W, H), ba = bufA.getContext('2d'), bb = bufB.getContext('2d');
/** escenas = [{a: segundo, entra: 'corte|barrido|sube|zoom|flash|funde', d, dibuja(x, u, t)}]. u = segundos desde que entró. */
export function linea(escenas) {
  return (x, t) => {
    let i = 0; while (i + 1 < escenas.length && t >= escenas[i + 1].a) i++;
    const e = escenas[i], sig = escenas[i + 1], tipo = e.entra || 'corte', u = t - e.a, d = e.d || { barrido: .3, sube: .3, zoom: .26, flash: .22, funde: .4, corte: 0 }[tipo];
    if (!i || !d || u >= d) return e.dibuja(x, u, t);
    const k = u / d, ant = escenas[i - 1];
    if (tipo === 'flash') { e.dibuja(x, u, t); x.fillStyle = `rgba(255,255,255,${Math.pow(1 - k, 2) * .95})`; return x.fillRect(0, 0, W, H); }
    e.dibuja(bb, u, t);
    if (tipo === 'funde') { ant.dibuja(x, t - ant.a, t); x.globalAlpha = suave(k); x.drawImage(bufB, 0, 0); x.globalAlpha = 1; return; }
    if (tipo === 'zoom') { const n = 9, q = saleFuerte(k), v = (1 - q) * .55; for (let j = 0; j < n; j++) { const s = 1 + v * (1 + j / n * .5); x.globalAlpha = 1 / (j + 1); x.drawImage(bufB, W / 2 - W * s / 2, H / 2 - H * s / 2, W * s, H * s); } x.globalAlpha = 1; return; }
    ant.dibuja(ba, t - ant.a, t); const L = tipo === 'sube' ? H : W, n = 11, pos = q => saleFuerte(lim(q)) * L;
    const p0 = pos(k - .05), p1 = pos(k + .05);
    for (let j = 0; j < n; j++) { const o = mezcla(p0, p1, j / (n - 1)); x.globalAlpha = 1 / (j + 1); if (tipo === 'sube') { x.drawImage(bufA, 0, -o); x.drawImage(bufB, 0, H - o); } else { x.drawImage(bufA, -o, 0); x.drawImage(bufB, W - o, 0); } }
    x.globalAlpha = 1;
  };
}
/** Sacudida corta de cámara en px. */
export const golpe = (u, f = 16, d = .35) => { const k = Math.max(0, 1 - u / d); return [Math.sin(u * 71) * f * k * k, Math.cos(u * 57) * f * k * k]; };

// ---------- textos ----------
export const F = (tam, peso = 800, fuente = 'Gabarito') => `${peso} ${tam}px ${fuente}`;
export function redondo(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }
export function borde(x, txt, X, Y, tam, { color = '#fff', linea: l = '#0B0F22', g = .2, peso = 800, fuente = 'Gabarito', alinea = 'center', sombra = 0 } = {}) {
  x.font = F(tam, peso, fuente); x.textAlign = alinea; x.textBaseline = 'middle'; x.lineJoin = 'round';
  if (sombra) { x.shadowColor = `rgba(0,0,0,${sombra})`; x.shadowBlur = tam * .35; x.shadowOffsetY = tam * .06; }
  if (g) { x.strokeStyle = l; x.lineWidth = tam * g; x.strokeText(txt, X, Y); }
  if (g) { x.shadowColor = 'transparent'; } x.fillStyle = color; x.fillText(txt, X, Y); x.shadowColor = 'transparent'; x.shadowBlur = 0; x.shadowOffsetY = 0;
}
/** Titular grande que entra de golpe. filas = ['..','..'] */
export function titular(x, filas, Y, tam, k, o = {}) {
  if (k <= 0) return; x.save(); x.translate(W / 2, Y); const s = mezcla(1.35, 1, Math.min(1.06, k)); x.scale(s, s); x.rotate(o.giro || 0); x.globalAlpha = lim(k * 3);
  filas.forEach((f, i) => { const c = Array.isArray(f) ? f : [f]; borde(x, c[0], 0, i * tam * 1.04, c[2] || tam, { ...o, color: c[1] || o.color }); }); x.restore();
}
/** Etiqueta redondeada con texto. Devuelve el ancho. */
export function pastilla(x, txt, X, Y, tam, { fondo = '#fff', color = '#0F1A4A', k = 1, peso = 800, giro = 0, r = .5, alinea = 'center', borde: b } = {}) {
  if (k <= 0) return 0; x.font = F(tam, peso); const w = x.measureText(txt).width + tam * 1.1, h = tam * 1.62; x.save(); x.translate(X + (alinea === 'left' ? w / 2 : 0), Y); x.rotate(giro); x.scale(k, k);
  x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 26; x.shadowOffsetY = 9; x.fillStyle = fondo; redondo(x, -w / 2, -h / 2, w, h, h * r); x.fill(); x.shadowColor = 'transparent';
  if (b) { x.strokeStyle = b; x.lineWidth = tam * .1; x.stroke(); } x.fillStyle = color; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 0, tam * .05); x.restore(); return w;
}

// ---------- subtítulos por palabra ----------
const fuerte = w => w.replace(/[^\p{L}\p{N}]/gu, '').length;
/** Agrupa las palabras en golpes cortos (1–4 palabras, sin pasar el ancho). */
export function agrupar(tiempos, { tam = 88, ancho = 830, fuente = 'Gabarito', peso = 800, max = 4 } = {}) {
  const x = lienzo(8, 8).getContext('2d'); x.font = F(tam, peso, fuente); const esp = x.measureText(' ').width, gs = []; let g = null;
  for (const p of tiempos.palabras) {
    const w = x.measureText(p.p).width, corta = !g || g.l !== p.l || g.ps.length >= max || g.w + esp + w > ancho || /[.,:;?!]$/.test(g.ps[g.ps.length - 1].p) && g.w > ancho * .3;
    if (corta) { g = { l: p.l, a: p.a, ps: [], w: 0 }; gs.push(g); }
    g.ps.push({ ...p, w, X: g.w ? g.w + esp : 0 }); g.w += (g.w ? esp : 0) + w; g.b = p.b;
  }
  gs.forEach((q, i) => { q.fin = i + 1 < gs.length ? Math.min(gs[i + 1].a - .02, q.b + .5) : q.b + .8; }); return { gs, tam, fuente, peso };
}
/** estilo: 'borde' (blanco con filo), 'caja' (palabra activa en caja), 'cinta' (fondo por línea), 'suave' (sombra, elegante) */
export function subtitulos(x, S, t, { estilo = 'borde', y = 1330, color = '#fff', activo = C.maiz, linea: l = '#0B0F22', voces = {}, oculta, tinta = '#11162E' } = {}) {
  const g = S.gs.find(q => t >= q.a - .03 && t < q.fin); if (!g || (oculta && oculta(g.l, t))) return; const { tam, fuente, peso } = S, u = t - g.a, k = Math.min(1.05, resorte(u + .05, 0, 4.2, .55));
  const act = voces[g.l] || activo;
  x.save(); x.translate(W / 2, typeof y === 'function' ? y(t) : y); const s = estilo === 'suave' ? 1 : mezcla(.82, 1, k); x.scale(s, s); if (estilo === 'suave') x.globalAlpha = lim((u + .03) / .12);
  if (estilo === 'cinta') { x.fillStyle = l; redondo(x, -g.w / 2 - 34, -tam * .74, g.w + 68, tam * 1.44, 26); x.fill(); }
  g.ps.forEach((p, i) => { const on = t >= p.a - .02 && t < p.b + .06 && !(g.ps[i + 1] && t >= g.ps[i + 1].a - .02), ya = t >= p.a - .02, X = -g.w / 2 + p.X, cx = X + p.w / 2;
    x.save(); x.translate(cx, 0); if (estilo === 'borde' && on) { const q = 1 + .09 * Math.sin(lim((t - p.a) / .16) * Math.PI); x.scale(q, q); }
    if (estilo === 'caja' && on) { x.fillStyle = act; redondo(x, -p.w / 2 - 16, -tam * .62, p.w + 32, tam * 1.2, 20); x.fill(); }
    const col = estilo === 'caja' ? (on ? tinta : color) : on || (voces[g.l] && ya) ? act : color;
    borde(x, p.p, 0, tam * .03, tam, { color: col, linea: l, g: estilo === 'suave' || estilo === 'cinta' ? 0 : estilo === 'caja' ? (on ? 0 : .17) : .2, peso, fuente, sombra: estilo === 'suave' ? .75 : estilo === 'cinta' ? 0 : .35 });
    x.restore(); });
  x.restore();
}
/** Cierre pequeño con la marca. */
export function marca(x, k, { y = 1475, fondo = '#fff', color = '#0F1A4A', txt = 'TU MARCA · paga al recibir' } = {}) { pastilla(x, txt, W / 2, y, 40, { fondo, color, k: Math.min(1.04, k), peso: 700 }); }
