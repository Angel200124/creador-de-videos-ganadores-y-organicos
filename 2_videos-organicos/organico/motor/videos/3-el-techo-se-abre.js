// Cuarto a oscuras cuyo techo se abre a una galaxia. Hilo conductor: el haz de luz.
import * as N from '../lib/nucleo.js';
const { THREE, C, mate, vinilo, caja, bola, capsula, cilindro, malla, grupo, tarjeta, lamina, paso, resorte, pista, lim, mezcla, flota } = N;

const galaxia = () => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: false, fog: false,
  uniforms: { t: { value: 0 }, a: { value: new THREE.Color('#2B3BFF') }, b: { value: new THREE.Color('#C1269B') }, f: { value: 1 } },
  vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: `varying vec3 d; uniform float t,f; uniform vec3 a,b;
  float h(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float n(vec3 x){ vec3 i=floor(x),u=fract(x); u=u*u*(3.-2.*u); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),u.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),u.x),u.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),u.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),u.x),u.y),u.z); }
  float q(vec3 p){ float s=0.,w=.5; for(int i=0;i<5;i++){ s+=w*n(p); p=p*2.03+7.1; w*=.5; } return s; }
  void main(){ vec3 p=d*3.2+vec3(0.,t*.05,t*.03); float w=q(p+q(p*1.4+t*.04)*1.8); float u=q(p*1.7+9.); 
    float m=smoothstep(.36,.84,w), k=smoothstep(.45,.9,u);
    vec3 c=mix(vec3(.012,.016,.06),a*.62,m)+b*pow(k,1.5)*.75*m+vec3(1.,.75,.5)*pow(m*k,4.)*.9;
    vec3 e=d*210.; vec3 g=floor(e); float s=h(g+3.); float r=length(fract(e)-.5); c+=step(.9965,s)*smoothstep(.45,.0,r)*(.65+.35*sin(t*5.+s*900.))*1.4;
    gl_FragColor=vec4(pow(c*f,vec3(.4545)),1.); }` });

export async function crear(E) {
  const { escena, camara, T, L, F } = E;
  escena.background = new THREE.Color('#02030D'); escena.environmentIntensity = 0.1;
  const luz = N.luces(escena, { sol: '#C7D4FF', fuerza: 0.3, pos: [3, 6, 7], cielo: '#7D92FF', suelo: '#1B1040', ambiente: 0.2, contra: '#8B7BFF', contraF: 1.4, area: 7 });
  const cielo = new THREE.Mesh(new THREE.SphereGeometry(60, 48, 32), galaxia()); cielo.position.y = 10; cielo.rotation.set(0.5, 0.4, 0); escena.add(cielo);
  // cuarto
  const cu = new THREE.Group(); escena.add(cu); const pm = mate('#4A5FC2', { roughness: 0.95, side: THREE.DoubleSide });
  cu.add(malla(new THREE.PlaneGeometry(7, 7), pm, 0, 0.5, -3)); [-1, 1].forEach(s => { const p = malla(new THREE.PlaneGeometry(14, 7), pm, s * 3.5, 0.5, 4); p.rotation.y = -s * Math.PI / 2; cu.add(p); });
  const piso = malla(new THREE.PlaneGeometry(7, 14), mate('#5B4391'), 0, -3, 4); piso.rotation.x = -Math.PI / 2; cu.add(piso);
  const techos = [-1, 1].map(s => { const g = caja(3.6, 0.22, 14.4, 0.04, mate('#EDEBFA', { roughness: 0.95 }), s * 1.78, 4.05, 4); cu.add(g); return g; });
  const cama = grupo(caja(2.6, 0.6, 2.4, 0.2, mate('#fff'), 0, -2.3, -1.4), caja(2.66, 0.66, 1.6, 0.28, mate('#FFC83D', { roughness: 0.95 }), 0, -2.2, -0.9), caja(1.3, 0.7, 0.4, 0.2, mate('#fff'), 0, -1.65, -2.3)); const cb = tarjeta(2.9, 2, 0.2, '#F5F0E4', null, { r: .6 }); cb.position.set(0, -1.7, -2.75); cama.add(cb); cu.add(cama);
  const lu = N.lunita({ gorro: '#6FD3E8' }); lu.scale.setScalar(0.62); escena.add(lu);
  // foco colgante e interruptor
  const vid = new THREE.MeshStandardMaterial({ color: '#FFE9B8', emissive: '#FFC25A', emissiveIntensity: 3 }); const foco = grupo(bola(0.27, vid, 0, 0, 0), cilindro(0.13, 0.16, 0.22, mate('#2A2F55'), 0, 0.3, 0), cilindro(0.015, 0.015, 3, mate('#2A2F55'), 0, 1.9, 0)); foco.children[0].castShadow = false; const col = new THREE.Group(); col.add(foco); foco.position.y = -3.75; col.position.set(0.62, 4, 0.2); cu.add(col);
  const pl = new THREE.PointLight('#FFD79A', 60, 16, 1.5); pl.position.set(0.5, 0.4, 0.8); cu.add(pl);
  // luz que se cuela por la rendija
  const rend = N.halo(3.4, 16, '#8E9BFF', 0.9, true); rend.rotation.x = Math.PI / 2; rend.position.set(0, 3.9, 4); escena.add(rend);

  // mundo de arriba, centrado en Y0
  const Y0 = 16, up = new THREE.Group(); up.position.y = Y0; escena.add(up);
  const ast = await N.foto('/web/img/producto/proyector-900.webp', 3.35); up.add(ast);
  const haz = new THREE.Mesh(new THREE.ConeGeometry(2.9, 5.2, 64, 1, true), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color('#7FA2FF') }, k: { value: 0 }, t: { value: 0 } },
    vertexShader: 'varying vec2 u; varying vec3 nn,vv; void main(){ u=uv; vec4 p=modelViewMatrix*vec4(position,1.); nn=normalize(normalMatrix*normal); vv=normalize(-p.xyz); gl_Position=projectionMatrix*p; }',
    fragmentShader: 'varying vec2 u; varying vec3 nn,vv; uniform vec3 c; uniform float k,t; void main(){ float e=pow(abs(dot(nn,vv)),1.6); float r=.75+.25*sin(u.x*60.+t*2.)*sin(u.x*23.-t); gl_FragColor=vec4(c,k*e*r*pow(u.y,1.7)*.62); }' }));
  haz.geometry.translate(0, -2.6, 0); haz.geometry.rotateX(Math.PI); up.add(haz);
  const brilloV = N.halo(1.5, 1.5, '#BFD0FF', 0.85, true); up.add(brilloV);
  // solo galaxia y estrellas: es lo que proyecta de verdad
  // control remoto
  const con = tarjeta(0.62, 1.5, 0.16, '#F2F4FA', null, { r: 0.2 }); const bots = [[-.14, .5, C.frambuesa], [.14, .5, '#7C89B5'], [-.14, .2, '#3E63E8'], [.14, .2, '#C1269B'], [-.14, -.1, '#22B8A6'], [.14, -.1, C.maiz]].map(([x, y, c]) => { const b = cilindro(0.088, 0.088, 0.06, vinilo(c), x, y, 0.1); b.rotation.x = Math.PI / 2; con.add(b); return b; }); const rueda = cilindro(0.17, 0.17, 0.06, vinilo('#2A3364'), 0, -0.45, 0.1); rueda.rotation.x = Math.PI / 2; con.add(rueda); up.add(con);
  // camita voladora
  const vol = grupo(caja(1.5, 0.3, 1.0, 0.13, mate('#fff'), 0, 0, 0), caja(1.54, 0.36, 0.7, 0.16, mate(C.maiz, { roughness: .95 }), 0, 0.06, 0.2), caja(0.2, 0.9, 1.02, 0.09, mate('#F5F0E4'), -0.8, 0.12, 0)); up.add(vol);
  // interrogación hecha de estrellas
  const pts = []; for (let i = 0; i <= 11; i++) { const a = Math.PI * 1.0 - i / 11 * Math.PI * 1.42; pts.push([Math.cos(a) * 0.62, Math.sin(a) * 0.62 + 0.55]); } pts.push([0.06, -0.12], [0, -0.42]); const punto = [0, -0.86];
  const eM = new THREE.MeshBasicMaterial({ color: '#FFE9A8', toneMapped: false }); const preg = [...pts, punto].map(([x, y]) => { const s = bola(0.055, eM, x, y, 0); s.castShadow = false; return s; }); const qg = grupo(...preg); qg.position.set(-0.42, 0.66, -0.4); up.add(qg);
  const lin = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(x, y, 0))), 160, 0.012, 8), new THREE.MeshBasicMaterial({ color: '#BFD0FF', transparent: true, opacity: 0.7, toneMapped: false })); qg.add(lin); const nInd = lin.geometry.index.count;
  // estrellas fugaces
  const fug = [0, 1, 2, 3].map(() => { const m = N.halo(2.2, 0.07, '#FFFFFF', 1, true); up.add(m); return m; });

  const tLuz = T('luz'), tTe = T('techo'), tAs = T('astronauta'), tGa = T('galaxia'), tCon = T('control'), tLev = T('levantarse'), tDiv = T('divertida'), tApa = T('apagar'), tQ = L(5), tCi = T('cielo');
  const cam = pista([[0, [0, -0.9, 7.2, 0, -0.7, -2]], [tLuz + 0.1, [0, -0.95, 6.9, 0, -0.65, -2], N.suave], [L(1) - 0.05, [0, -1.0, 6.8, 0, -0.4, -2], N.suave], [tTe + 0.05, [0, -1.4, 5.0, 0, 6, -1.5]], [tAs - 0.35, [0, 1.6, 6, 0, 12, 0], N.suave], [tAs + 0.35, [0, Y0 + 0.1, 12.6, 0, Y0, 0], N.sale], [tGa + 0.3, [0.35, Y0 + 0.05, 11.8, 0, Y0, 0], N.suave], [tLev, [-0.5, Y0 - 0.1, 12.5, 0, Y0, 0], N.suave], [L(5), [0.35, Y0 - 0.2, 12.7, 0, Y0 + 0.05, 0], N.suave], [E.dura, [0, Y0 - 0.1, 11.7, 0, Y0 + 0.05, 0], N.suave]]);
  const pal = [['#2B3BFF', '#C1269B'], ['#0FA3A3', '#3E63E8'], ['#7A1FD0', '#FF6A3D'], ['#2B3BFF', '#E0338A']].map(p => p.map(c => new THREE.Color(c)));
  const tc = [tCon + 0.28, tLev - 0.35, tDiv]; const ox = 0.133 * 3.35, oy = 0.227 * 3.35;
  function actualizar(t) {
    const c = cam(t); camara.pos = [c[0], c[1], c[2]]; camara.mira = [c[3], c[4], c[5]]; camara.ap = 0.03; camara.fov = t < tAs + .4 ? mezcla(34, 28, paso(t, tTe, tAs + .4 - tTe)) : 28;
    const on = t < tLuz + 0.06; const parp = on ? 1 : 0; pl.intensity = 60 * parp; vid.emissiveIntensity = on ? 3 : 0.02; luz.cielo.intensity = on ? 0.75 : 0.42; luz.sol.intensity = on ? 0.6 : 0.4; col.rotation.z = Math.sin(t * 2.4) * 0.05;
    const ab = paso(t, tTe - 0.05, 1.0, N.entra); techos.forEach((g, i) => { g.position.x = (i ? 1 : -1) * (1.78 + ab * 3.7); }); cu.visible = t < tAs + 0.1; rend.visible = t > tTe - 0.1 && t < tAs + .1; rend.material.opacity = paso(t, tTe - 0.1, .3); rend.scale.x = 0.2 + ab * 1.6;
    const u = cielo.material.uniforms; u.t.value = t * 1.6; let i = 0; tc.forEach((x, j) => { if (t > x) i = j + 1; }); const k = i ? paso(t, tc[i - 1], .45) : 1, p0 = pal[Math.max(0, i - 1)], p1 = pal[i]; u.a.value.lerpColors(p0[0], p1[0], k); u.b.value.lerpColors(p0[1], p1[1], k); const fl = tc.reduce((s, x) => s + (t > x ? Math.exp(-(t - x) * 4) * 0.55 : 0), 0) + (t > tGa ? Math.exp(-(t - tGa) * 2.5) * 0.7 : 0); u.f.value = 1.05 + fl;
    cielo.rotation.y = 0.4 + t * 0.035;
    // Lunita: en la cama, luego en su camita voladora
    if (t < tAs) { lu.position.set(0, -1.25 + flota(t, .5, .02), -1.75); lu.rotation.set(0, 0, 0); lu.scale.setScalar(0.62); lu.cara({ ojos: t < tLuz + .06 ? 'abiertos' : 'sorpresa', boca: t < tLuz + .06 ? 'plana' : 'o', my: t > tLuz + .3 ? 1 : 0, t: t + 1 }); lu.piernas.forEach(p => { p.visible = false; }); }
    const kV = resorte(t, tLev - 0.55, 1.2, 0.6); const vx = mezcla(-4, -0.98, kV), vy = -1.62 + flota(t, .3, .07), rz = flota(t, .3, .05, .2); vol.position.set(vx, vy, 1.4); vol.rotation.set(0.22, 0.3, rz); vol.visible = t > tLev - .6;
    if (t >= tAs) { lu.visible = t > tLev - .6; lu.position.set(vx - 0.12, Y0 + vy + 0.56, 1.4); lu.rotation.set(0, 0.25, rz); lu.scale.setScalar(0.5); lu.cara({ ojos: 'abiertos', boca: 'sonrie', mx: 0.6, my: t > tQ ? 0.9 : 0.4, t: t + 1 }); const br = Math.sin(t * 9) * .15; const fe = t > tDiv - .1; lu.brazos[0].rotation.z = fe ? -2.2 - br : -0.7; lu.brazos[1].rotation.z = fe ? 2.2 + br : 0.7; }
    // astronauta
    const kA = resorte(t, tAs - 0.25, 1.1, 0.62), baja = paso(t, tQ - 0.3, 0.8); const ay = mezcla(-7, -0.28, kA) + flota(t, .28, .06) - baja * 0.8, axx = mezcla(0, 0.28, paso(t, tLev - .6, .6)) + baja * .16; ast.position.set(axx, ay, 0.4); ast.rotation.z = flota(t, .2, .03); ast.scale.setScalar(1 - baja * 0.16);
    const s = ast.scale.x; const px = axx + ox * s, py = ay + oy * s; haz.position.set(px, py, 0.3); haz.rotation.z = Math.sin(t * .9) * 0.22; const kH = paso(t, tAs + 0.35, .6) * (1 - baja * .45); haz.material.uniforms.k.value = kH * (1 + fl * .6); haz.material.uniforms.t.value = t; haz.material.uniforms.c.value.lerpColors(new THREE.Color('#7FA2FF'), u.b.value, 0.35); brilloV.position.set(px, py, 0.55); brilloV.material.opacity = kH * (0.55 + .15 * Math.sin(t * 6)) + fl * .3;
    // control remoto: aprieta y el cielo cambia
    const kC = resorte(t, tCon - 0.25, 1.7, 0.5) * (1 - paso(t, tApa - .3, .35, N.entra)); con.visible = kC > .01; con.position.set(mezcla(3.4, 1.02, kC), mezcla(-2.6, -1.28, kC), 2.0); con.rotation.set(-0.35, -0.42, -0.2 + flota(t, .4, .04)); con.scale.setScalar(0.92);
    [[2, tc[0]], [3, tc[1]]].forEach(([b, x]) => { const d = Math.abs(t - x); bots[b].position.z = 0.1 - (d < .12 ? .05 * (1 - d / .12) : 0); });
    // interrogación
    const kq = lim((t - tQ + 0.15) / 0.85); preg.forEach((e, j) => { const z = resorte(t, tQ - 0.15 + j * 0.06, 3, .4); e.scale.setScalar(Math.max(.001, z * (1 + .25 * Math.sin(t * 7 + j)))); }); lin.geometry.setDrawRange(0, Math.floor(nInd * kq / 6) * 6); qg.visible = t > tQ - .2; qg.scale.setScalar(0.7);
    fug.forEach((m, j) => { const t0 = [tGa - .1, tLev + .1, tDiv + .1, tCi][j], z = lim((t - t0) / .7); m.visible = z > 0 && z < 1; m.position.set(mezcla(-3, 2.6, z), mezcla(2.6, 0.7, z) - j * .15, -2.5); m.rotation.z = -0.33; m.material.opacity = Math.sin(z * Math.PI); });
  }
  const son = [[tLuz + .03, 'interruptor', 1.1], [tTe - .05, 'impacto', .9], [tTe, 'aire', .8], [tAs - .15, 'aire', .9], [tGa, 'estrellas', .75], [tc[0], 'pop', .8], [tc[0] + .03, 'campana', .5], [tc[1], 'pop', .8], [tc[1] + .03, 'campana', .5, 4], [tLev - .5, 'aire', .5], [tDiv, 'estrellas', .6], [tQ - .1, 'campana', .5, 7], [tCi, 'estrellas', .45]].map(([a, tipo, vol2, n]) => ({ t: a, tipo, vol: vol2, n }));
  return { actualizar, luz, brillo: 0.42, vineta: 0.4, sub: { tam: 74, ancho: 840 }, subEstilo: { y: 346, modo: 'sube', activa: '#FFE08A', dicha: '#FFFFFF', sombra: 'rgba(0,0,20,.75)' }, marca: { color: 'rgba(255,255,255,.6)', y: 262 },
    sonidos: son, musica: { estilo: 'espacio', bpm: 80, tono: 62, semilla: 31, vol: 1.25 } };
}
