// Estudio plata y frambuesa: una pregunta de verdad, contestada con la etiqueta. Hilo conductor: la lupa.
import * as N from '../lib/nucleo.js';
const { THREE, C, mate, vinilo, caja, bola, capsula, cilindro, malla, grupo, torno, tarjeta, lamina, escribe, paso, resorte, pista, lim, mezcla, flota } = N;

function gomita(col, r = .2) { // gota azucarada, sin repetir la forma de ninguna marca
  const g = malla(new THREE.SphereGeometry(r, 40, 28), new THREE.MeshPhysicalMaterial({ color: col, roughness: .35, clearcoat: .5, transmission: 0, sheen: 1, sheenColor: new THREE.Color('#FF9DB2'), sheenRoughness: .4 })); g.scale.set(1, .86, .92);
  const n = 90, ci = new THREE.InstancedMesh(new THREE.BoxGeometry(.016, .016, .016), new THREE.MeshStandardMaterial({ color: '#FFF3F5', roughness: .3 }), n), z = N.azar(Math.round(r * 1000)), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < n; i++) { const a = Math.acos(1 - 2 * (i + .5) / n), b = i * 2.39996; const v = new THREE.Vector3(Math.sin(a) * Math.cos(b), Math.sin(a) * Math.sin(b), Math.cos(a)).multiplyScalar(r * 1.0); e.set(z() * 6, z() * 6, z() * 6); q.setFromEuler(e); m.compose(v, q, new THREE.Vector3(1, 1, 1).multiplyScalar(.7 + z())); ci.setMatrixAt(i, m); }
  g.add(ci); return grupo(g);
}
export async function crear(E) {
  const { escena, camara, T, L, F } = E;
  escena.background = new THREE.Color('#A81C38'); escena.environmentIntensity = 0.75;
  const luz = N.luces(escena, { sol: '#FFFFFF', fuerza: 2.2, pos: [-3.5, 6, 8], cielo: '#FFFFFF', suelo: '#8E1A33', ambiente: 0.9, contra: '#FFD3DC', contraF: 2.0, area: 6 });
  const fondo = lamina(40, 20, (x, a, b) => { const g = x.createRadialGradient(a / 2, b * .5, 10, a / 2, b * .5, a * .16); g.addColorStop(0, '#D63A5B'); g.addColorStop(.55, '#B3203A'); g.addColorStop(1, '#8C1530'); x.fillStyle = g; x.fillRect(0, 0, a, b); }, { px: 40, basico: true }); fondo.position.set(0, 0, -5); escena.add(fondo);
  // pedestal de plata
  const pla = new THREE.MeshStandardMaterial({ color: '#DDE3EE', metalness: .85, roughness: .26 });
  const ped = grupo(cilindro(1.35, 1.42, .3, pla, 0, 0, 0), cilindro(1.62, 1.7, .26, pla, 0, -.28, 0)); ped.position.set(0, -2.28, 0); escena.add(ped);
  const base = malla(new THREE.CircleGeometry(12, 64), mate('#9C1932', { roughness: .55 }), 0, -2.56, 0); base.rotation.x = -Math.PI / 2; escena.add(base);
  // frasco real
  const A = 3.5, fr = await N.foto('/web/img/producto/gomitas-900.webp', A); escena.add(fr); const som = N.halo(2.3, .5, '#1A2038', .75); escena.add(som);
  // zoom de la etiqueta: el mismo archivo, ampliado dentro de la lupa
  const LR = .78, lup = new THREE.Group(); escena.add(lup); const aro = malla(new THREE.TorusGeometry(LR, .085, 24, 80), pla); const mango = capsula(.1, .95, vinilo(C.azul), Math.sin(2.35) * (LR + .66), Math.cos(2.35) * (LR + .66), 0); mango.rotation.z = -2.35;
  const tex = fr.material.map; const vid = new THREE.Mesh(new THREE.CircleGeometry(LR, 72), new THREE.ShaderMaterial({ toneMapped: false, transparent: true, uniforms: { m: { value: tex }, c: { value: new THREE.Vector2(.5, .5) }, z: { value: .14 } },
    vertexShader: 'varying vec2 u; void main(){ u=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 u; uniform sampler2D m; uniform vec2 c; uniform float z; void main(){ float r=length(u)*2.; vec2 p=c+u*z*2.*(1.-.10*(1.-r*r)); vec4 k=texture2D(m,p); vec3 o=mix(vec3(.90,.92,.96),k.rgb,k.a); o+=smoothstep(.86,1.,r)*-.10; o+=smoothstep(.22,.0,length(u-vec2(-.22,.27)))*.10; gl_FragColor=vec4(o,1.);
      gl_FragColor=linearToOutputTexel(gl_FragColor); }` })); vid.position.z = -.01; vid.renderOrder = 8; lup.add(aro, vid, mango);
  // burbuja con la pregunta
  const bur = new THREE.Group(); escena.add(bur); const cb = tarjeta(3.25, 1.62, .26, '#FFFFFF', (x, a, b) => { x.fillStyle = '#fff'; x.beginPath(); x.roundRect(0, 0, a, b, b * .24); x.fill(); escribe(x, '¿Tienen', a / 2, b * .3, b * .27, C.tinta, { peso: 800 }); escribe(x, 'melatonina?', a / 2, b * .64, b * .32, C.frambuesa, { peso: 900 }); }, { r: .36, px: 420, mat: { roughness: .5 } });
  const cola = malla(new THREE.ConeGeometry(.24, .5, 4), mate('#FFFFFF', { roughness: .5 }), -.95, -.95, 0); cola.rotation.set(0, Math.PI / 4, Math.PI - .35); bur.add(cb, cola);
  // sellos con las respuestas
  const sello = (a1, a2, col, w = 1.72, h = .92) => { const g = tarjeta(w, h, .16, col, (x, a, b) => { x.fillStyle = col; x.beginPath(); x.roundRect(0, 0, a, b, b * .2); x.fill(); escribe(x, a1, a / 2, b * .38, b * .42, '#fff', { peso: 900 }); escribe(x, a2, a / 2, b * .74, b * .2, 'rgba(255,255,255,.94)', { peso: 600, fuente: 'Figtree' }); }, { r: .18, px: 440, mat: { roughness: .45 } }); escena.add(g); return g; };
  const s1 = sello('100 mg', 'por porción', C.azul), s2 = sello('0 azúcar', 'lo dice la etiqueta', '#C98A00'), s3 = sello('2+ años', 'desde los 2 años', '#1E7F6D');
  const no = tarjeta(2.5, 1.34, .24, C.azul, (x, a, b) => { x.fillStyle = C.azul; x.beginPath(); x.roundRect(0, 0, a, b, b * .24); x.fill(); escribe(x, 'NO', a / 2, b * .55, b * .92, '#fff', { peso: 900 }); }, { r: .3, px: 420, mat: { roughness: .4 } }); escena.add(no);
  const cal = tarjeta(3.3, .98, .16, '#FFFFFF', (x, a, b) => { x.fillStyle = '#fff'; x.beginPath(); x.roundRect(0, 0, a, b, b * .24); x.fill(); escribe(x, 'La etiqueta dice', a / 2, b * .25, b * .17, '#5A6488', { peso: 600, fuente: 'Figtree' }); escribe(x, 'Calma y relajación', a / 2, b * .61, b * .34, C.azul, { peso: 900 }); }, { r: .2, px: 440 }); escena.add(cal);
  const avi = tarjeta(3.3, .98, .16, C.tinta, (x, a, b) => { x.fillStyle = C.tinta; x.beginPath(); x.roundRect(0, 0, a, b, b * .24); x.fill(); escribe(x, 'Suplemento alimenticio', a / 2, b * .34, b * .27, '#fff', { peso: 800 }); escribe(x, 'No es un medicamento', a / 2, b * .69, b * .21, '#FFD9E0', { peso: 600, fuente: 'Figtree' }); }, { r: .2, px: 440 }); escena.add(avi);
  const caj = tarjeta(3.3, .8, .16, '#FFFFFF', () => {}, { r: .38, px: 440 }); escena.add(caj); let pv = -1; const frase = 'Escriba su pregunta aquí';
  const gom = Array.from({ length: 13 }, (_, i) => { const g = gomita(['#A3152F', '#B81D3C', '#8C1029'][i % 3], .17 + (i % 4) * .018); escena.add(g); return g; }); const rz = N.azar(9), dat = gom.map(() => [rz(), rz(), rz(), rz()]);

  const tE = T('Estas'), tMe = T('melatonina'), tNo = T('No'), tCi = T('citrato'), tMa = T('magnesio'), tCien = T('Cien'), tAz = T('azúcar'), tDos = T('dos'), tEt = T('etiqueta'), tCa = T('calma'), tRe = T('relajación'), tSu = T('suplemento'), tMed = T('medicamento'), tQ = L(6), tPr = T('Pregunte'), tRes = T('respondemos');
  const cam = pista([[0, [0, .1, 8.4, 0, .2, .4]], [tE, [0, .15, 10.6, 0, .0, .4], N.sale], [tNo - .1, [.5, .3, 11.8, 0, -.05, .3], N.suave], [tCi, [.0, -.1, 9.6, -.02, -.25, .3]], [tCien - .15, [.4, -.2, 9.2, -.02, -.25, .3], N.suave], [tCien + .4, [-.4, .1, 12.2, 0, -.1, .3]], [tEt - .2, [.4, .1, 11.9, 0, -.1, .3], N.suave], [tEt + .4, [.0, .1, 10.2, 0, -.12, .3]], [tSu - .15, [-.2, .1, 9.9, 0, -.12, .3], N.suave], [tSu + .4, [0, .1, 12.0, 0, -.15, .3]], [E.dura, [.2, .1, 11.4, 0, -.15, .3], N.suave]]);
  // punto de la etiqueta que mira la lupa (0–1 en la foto) y dónde está la lupa
  const punto = pista([[0, [.5, .5, .15]], [tNo + .3, [.47, .56, .16]], [tCi + .15, [.445, .575, .165]], [tMa + .5, [.445, .60, .15], N.suave], [tEt, [.44, .64, .14]], [tCa, [.40, .655, .13]], [tRe + .4, [.56, .655, .13], N.suave], [E.dura, [.56, .655, .13]]]);
  const sale_ = (t, a, b, f = 2.3) => resorte(t, a, f, .45) * (1 - paso(t, b, .28, N.entra));
  const pon = (g, k, x, y, z, ry = 0, rz_ = 0) => { g.visible = k > .01; g.scale.setScalar(Math.max(.001, k)); g.position.set(x, y, z); g.rotation.set(-.04, ry, rz_); };
  function actualizar(t) {
    const c = cam(t); camara.pos = [c[0], c[1], c[2]]; camara.mira = [c[3], c[4], c[5]]; camara.ap = .05;
    const kF = resorte(t, tNo + .12, 1.5, .55); const yF = -2.13 + A / 2 - .03; fr.position.set(0, mezcla(yF + 9, yF, kF), .25); fr.visible = kF > .001; fr.rotation.z = (1 - kF) * .3 + (t > tQ ? Math.sin((t - tQ) * 9) * Math.exp(-(t - tQ) * 2) * .03 : 0); fr.renderOrder = 5; som.position.set(0, -2.1, .3); som.rotation.x = -1.15; som.material.opacity = lim(kF) * .8;
    // burbuja de entrada
    const kB = (1 - paso(t, tNo - .02, .25, N.entra)) * (1 + Math.exp(-t * 7) * Math.sin(t * 24) * .09); const kM = t > tMe ? 1 + Math.exp(-(t - tMe) * 6) * Math.sin((t - tMe) * 22) * .07 : 1; pon(bur, kB * kM, 0, .25 + flota(t, .4, .05), .5, flota(t, .3, .12), -.03);
    pon(no, sale_(t, tNo - .06, tCi - .22, 3), 0, .1, 2.1, 0, -.09);
    // lupa
    const k1 = sale_(t, tCi - .15, tCien - .25, 1.9), k2 = sale_(t, tEt - .1, tSu - .22, 1.9), kl = Math.max(k1, k2); const p = punto(t); lup.visible = kl > .01; const sx = (p[0] - .5) * A, sy = yF + (p[1] - .5) * A; const ab = k2 > k1 ? -.05 : 0; lup.scale.setScalar(Math.max(.001, kl) * 1.24); lup.position.set(sx + .02 + (1 - kl) * 2, sy + ab - (1 - kl) * 1.5, 1.35); lup.rotation.z = flota(t, .3, .04); vid.material.uniforms.c.value.set(p[0], p[1]); vid.material.uniforms.z.value = p[2]; vid.rotation.z = -lup.rotation.z;
    // sellos
    pon(s1, sale_(t, tCien - .08, tEt - .35), -.92, 1.02, 1.0, .16, .05 + flota(t, .3, .02)); pon(s2, sale_(t, tAz - .15, tEt - .3), .92, .52, 1.05, -.16, -.05 + flota(t, .3, .02, .3)); pon(s3, sale_(t, tDos - .3, tEt - .25), -.92, -1.62, 1.1, .16, .04 + flota(t, .3, .02, .6));
    pon(cal, .84 * sale_(t, tCa - .1, tSu - .2), 0, -1.78, 1.5, flota(t, .25, .06)); pon(avi, sale_(t, tSu - .08, tQ - .15), 0, -1.78, 1.5, flota(t, .25, .06), t > tMed ? Math.exp(-(t - tMed) * 6) * Math.sin((t - tMed) * 22) * .05 : 0);
    const kc = resorte(t, tQ + .05, 2, .5); pon(caj, kc * .9, 0, -1.78, 1.5, flota(t, .25, .05)); const n = Math.floor(lim((t - tPr + .1) / (tRes - tPr - .1)) * frase.length), cur = Math.floor(t * 3) % 2, key = n * 2 + cur;
    if (key !== pv) { pv = key; caj.userData.cara.redibujar((x, a, b) => { x.fillStyle = '#fff'; x.beginPath(); x.roundRect(0, 0, a, b, b * .47); x.fill(); x.fillStyle = '#C9D1E3'; x.beginPath(); x.arc(b * .52, b * .5, b * .27, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(b * .52, b * .42, b * .095, 0, 7); x.fill(); x.beginPath(); x.ellipse(b * .52, b * .68, b * .17, b * .12, 0, 0, 7); x.fill(); const s = frase.slice(0, n); x.font = `600 ${b * .27}px Figtree`; const w = x.measureText(s).width; escribe(x, s, b * .98, b * .52, b * .27, C.tinta, { peso: 600, fuente: 'Figtree', alinea: 'left' }); if (cur) { x.fillStyle = C.frambuesa; x.fillRect(b * 1.0 + w, b * .33, 5, b * .36); } }); }
    // gomitas: una lluvia corta al entrar el frasco y flotando alrededor
    gom.forEach((g, i) => { const [a, b, d, e] = dat[i]; const t0 = tNo + .1 + a * .35, z = lim((t - t0) / 1.0); g.visible = t > t0; const lado = i % 2 ? 1 : -1; const X = lado * (1.25 + b * .5), Y0 = -1.2 + d * 3.0; g.position.set(X, mezcla(5, Y0, N.saleFuerte(z)) + flota(t, .2 + e * .15, .1, a), -.9 - d * 1.4); g.rotation.set(t * (.4 + a) + b * 6, t * .3 + d * 6, 0); });
  }
  const son = [[.02, 'pop', .9], [tMe, 'gomita', .7], [tNo - .04, 'sello', 1], [tNo + .42, 'frasco', .9], ...[0, 1, 2, 3].map(i => [tNo + .5 + i * .12, 'gomita', .4]), [tCi - .15, 'aire', .6], [tMa, 'campana', .45], [tCien - .06, 'pop', .9], [tAz - .13, 'pop', .9], [tDos - .28, 'pop', .9], [tEt - .1, 'aire', .6], [tCa - .08, 'tarjeta', .8], [tRe, 'campana', .4, 4], [tSu - .06, 'sello', .8], [tMed, 'tarjeta', .5], [tQ + .05, 'pop', .8], ...Array.from({ length: 12 }, (_, i) => [tPr + i * (tRes - tPr) / 12, i % 3 ? 'tic' : 'tac', .45]), [tRes + .2, 'campana', .5, 7]].map(([a, tipo, vol, n]) => ({ t: a, tipo, vol, n }));
  return { actualizar, luz, encuadre: [.8, .05], brillo: 0.12, vineta: 0.25, vinetaRGB: '60,0,16', grano: 0.03, sub: { tam: 72, ancho: 860, peso: 800 }, subEstilo: { y: 340, modo: 'aparece', activa: '#FFFFFF', dicha: 'rgba(255,228,233,.94)', sombra: 'rgba(70,0,20,.45)' }, marca: { color: 'rgba(255,255,255,.65)', y: 256 },
    sonidos: son, musica: { estilo: 'limpio', bpm: 100, tono: 53, semilla: 51, vol: 1 } };
}
