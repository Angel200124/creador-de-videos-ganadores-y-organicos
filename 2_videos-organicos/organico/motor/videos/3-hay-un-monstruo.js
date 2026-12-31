// Mini cuento de miedo con final feliz: la silueta del cuarto era el astronauta proyector.
import { foto, linea, golpe, agrupar, subtitulos, pastilla, borde, marca, redondo, recorte, producto, resorte, paso, mezcla, lim, saleFuerte, sale, suave, azar, W, H } from '../lib/real.js';
// e = (encendido 0..1, tono de la galaxia, fuerza extra, brillo de la noche)
const NOCHE = `float yy=1.-u.y; float techo=smoothstep(.36,.1,yy); vec3 base=k;
 float lum=dot(k,vec3(.3,.59,.11)); vec3 osc=mix(vec3(lum),k,.25)*vec3(.34,.46,.95)*e.w; osc=mix(osc,vec3(.020,.030,.075)*(1.+.6*fbm(u*7.)),smoothstep(.40,.27,yy));
 float bri=smoothstep(.045,.0,length((u-vec2(.705,.455))*vec2(.75,1.))); osc*=mix(1.,.16,bri);
 vec2 g=(u-vec2(.57,.865))*vec2(1.5,2.9); float rr=length(g), an=t*.16+.9/(rr+.35); g=mat2(cos(an),-sin(an),sin(an),cos(an))*g; float n=fbm(g*2.6+vec2(0.,t*.05)), n2=fbm(g*5.2-n*1.5+t*.04);
 vec3 c1=mix(vec3(.55,.20,1.),vec3(.10,.95,.75),smoothstep(0.,1.,e.y)), c2=mix(vec3(.10,.45,1.),vec3(1.,.35,.45),smoothstep(1.,2.,e.y)); c1=mix(c1,vec3(1.,.55,.15),smoothstep(1.,2.,e.y));
 vec3 gal=(c1*smoothstep(.42,.80,n)+c2*smoothstep(.40,.75,n2))*exp(-rr*rr*.75)*1.35; vec2 q=floor(u*vec2(150.,200.)); float es=step(.985,rnd(q))*smoothstep(.5,.0,length(fract(u*vec2(150.,200.))-.5))*(.55+.45*sin(t*5.+rnd(q+3.)*40.)); gal+=es*vec3(.8,.95,1.)*smoothstep(1.7,.2,rr);
 vec3 pren=mix(base,base*.55,techo*step(.01,e.z))+gal*techo*(.75+e.z); pren+=c1*.05*e.z; k=mix(osc,pren,e.x);`;
export async function crear(E) {
  const cuarto = await foto('estrellas', NOCHE), astro = await recorte('proyector'), S = agrupar(E.tiempos, { tam: 86 }), { L, F, T } = E;
  const tDonde = L(1) - .12, tAhi = L(2) - .12, tMira = T('mirando') - .1, tPre = L(3) - .1, on = F(3) + .06, tEra = L(4) - .1, tGal = T('llena') - .3, tTecho = T('galaxias') - .15, tCtl = L(5) - .12, tCama = T('levantarse') - .25, tApa = L(6) - .12, tDiv = T('divertida') - .5, tFin = L(7) - .12, noche2 = E.dura - .75;
  const OJO = [[.686, .5455], [.722, .5455]], parpadea = t => [[.75, .14], [2.9, .13], [tMira + .32, .12], [tMira + .62, .12], [noche2 + .3, .12]].reduce((a, [q, d]) => Math.min(a, Math.abs(lim((t - q) / d * 2, 0, 2) - 1)), 1);
  const ojos = (x, p, t, z, f = 1) => { const ab = parpadea(t); OJO.forEach(([a, b], i) => { const [X, Y] = p(a, b), r = 8.5 * z; x.save(); x.globalAlpha = f; x.translate(X, Y); x.rotate(i ? -.16 : .16); x.shadowColor = '#FFE14A'; x.shadowBlur = 16 * z; x.fillStyle = '#FFE96B'; x.beginPath(); x.ellipse(0, 0, r, Math.max(.6, r * .72 * ab), 0, 0, 7); x.fill(); x.shadowBlur = 0; x.fillStyle = '#1B1204'; x.beginPath(); x.ellipse(Math.sin(t * 1.3) * r * .2, 0, r * .26, Math.max(.1, r * .6 * ab), 0, 0, 7); x.fill(); x.restore(); }); };
  const osc = (o, ow = 1) => ({ ...o, e: [0, 0, 0, ow] });
  const mueve = [Math.sin, Math.cos];
  const ed = linea([
    { a: 0, dibuja: (x, u, t) => { const z = 1.9 + u * .25, p = cuarto.pinta(x, osc({ cx: .62, cy: .57, z, px: -.03 + u * .02, dol: .05 * u, t }, .85)); ojos(x, p, t, z); } },
    { a: 1.0, dibuja: (x, u, t) => cuarto.pinta(x, osc({ cx: .3, cy: .64, z: 2.5 + u * .2, px: .02 - u * .02, dol: .05 * u, t }, 1.05)) },
    { a: tDonde, entra: 'corte', dibuja: (x, u, t) => { const z = 1.18 + u * .05, p = cuarto.pinta(x, osc({ cx: .5, cy: .5, z, px: .03 - u * .02, t }, .9)); ojos(x, p, t, z); } },
    { a: tAhi, entra: 'corte', dibuja: (x, u, t) => { const z = 2.4 + u * .55, p = cuarto.pinta(x, osc({ cx: .69, cy: .57, z, dol: .04 * u, giro: .02 * Math.sin(u * 3), t }, .8)); ojos(x, p, t, z); } },
    { a: tMira, entra: 'zoom', dibuja: (x, u, t) => { const [a, b] = golpe(u, 18, .6), z = 5.2 + u * .8, p = cuarto.pinta(x, osc({ cx: .704 + a / 9000, cy: .55 + b / 9000, z, t }, .85)); ojos(x, p, t, z * .82); } },
    { a: tPre, entra: 'corte', dibuja: (x, u, t) => cuarto.pinta(x, osc({ cx: .3, cy: .635, z: 3 + u * .3, t }, 1)) },
    { a: on, entra: 'flash', d: .3, dibuja: (x, u, t) => cuarto.pinta(x, { cx: .7, cy: .585, z: 3.3 - .35 * sale(u / .8), px: -.012 + u * .02, dol: .04 * u, luz: 1.14, e: [1, 0, 0, 1], t }) },
    { a: tGal, entra: 'sube', dibuja: (x, u, t) => cuarto.pinta(x, { cx: .56, cy: mezcla(.3, .16, sale(u / .8)), z: 1.75, luz: 1.12, e: [1, 0, .75, 1], t }) },
    { a: tTecho, entra: 'zoom', dibuja: (x, u, t) => cuarto.pinta(x, { cx: .5, cy: .5, z: 1.04 + u * .06, px: .03 - u * .02, dol: .05 * u, luz: 1.12, e: [1, 0, .7, 1], t }) },
    { a: tCtl, entra: 'barrido', dibuja: (x, u, t) => { cuarto.pinta(x, { cx: .56, cy: .13, z: 3.4, luz: .95, e: [1, tono(t), 1, 1], t: t * 1.4 }); producto(x, astro, 370 + Math.sin(u * 1.6) * 8, 760 + (1 - Math.min(1.03, resorte(u + .05, 0, 2.6, .6))) * 500 + Math.sin(u * 2.3) * 8, 900, { sombra: .3, giro: -.03 + Math.sin(u * 1.2) * .02 }); control(x, u, t); } },
    { a: tCama, entra: 'barrido', dibuja: (x, u, t) => cuarto.pinta(x, { cx: .36, cy: .6, z: 1.75 + u * .1, px: .02 - u * .02, dol: .05 * u, luz: 1.1, e: [1, 2 - u * .4, .6, 1], t }) },
    { a: tApa, entra: 'corte', dibuja: (x, u, t) => cuarto.pinta(x, { cx: .3, cy: .63, z: 2.5 + u * .12, px: -.02 + u * .02, dol: .04 * u, luz: 1.12, e: [paso(u, .35, .1, q => q) * 1, 1, .4, 1.1], t }) },
    { a: tDiv, entra: 'zoom', dibuja: (x, u, t) => cuarto.pinta(x, { cx: .56, cy: .15, z: 1.9 + u * .1, luz: 1.12, e: [1, .5 + u * .5, .3, 1], t: t * 1.3 }) },
    { a: tFin, entra: 'barrido', dibuja: (x, u, t) => { const k = paso(t, noche2, .08, q => q), z = 1.02 + u * .05, p = cuarto.pinta(x, { cx: .5, cy: .5, z, px: -.03 + u * .02, dol: .03 * u, luz: 1.12, e: [1 - k, 0, .7, .9], t }); if (k) ojos(x, p, t, z, k); } },
  ]);
  const pul = [T('control') - .05, T('remoto') + .05, T('remoto') + .5]; function tono(t) { return paso(t, pul[1], .3, suave) + paso(t, pul[2], .3, suave); }
  function control(x, u, t) { // mando pequeño con ondas
    const k = Math.min(1.03, resorte(u - .15, 0, 2.8, .6)); if (k <= 0) return; const ap = Math.max(...pul.map(q => Math.max(0, 1 - Math.abs(t - q - .05) / .13)));
    x.save(); x.translate(800, 960 + (1 - k) * 700); x.rotate(.2); x.scale(1.05, 1.05);
    pul.forEach(q => { const d = t - q; if (d < 0 || d > .7) return; for (let i = 0; i < 3; i++) { const r = 60 + (d * 1.9 - i * .14) * 330, a = lim(1 - d / .7) * (r > 60 ? 1 : 0); x.strokeStyle = `rgba(255,255,255,${a * .85})`; x.lineWidth = 11; x.beginPath(); x.arc(0, -250, Math.max(1, r), -Math.PI * .86, -Math.PI * .34); x.stroke(); } });
    x.shadowColor = 'rgba(0,0,0,.55)'; x.shadowBlur = 50; x.shadowOffsetY = 26; const g = x.createLinearGradient(-110, 0, 110, 0); g.addColorStop(0, '#fff'); g.addColorStop(.7, '#EDEFF7'); g.addColorStop(1, '#C9CDDF'); x.fillStyle = g; redondo(x, -112, -250, 224, 500, 54); x.fill(); x.shadowColor = 'transparent';
    const b = (X, Y, r, c, h = 0) => { x.fillStyle = 'rgba(40,40,80,.16)'; x.beginPath(); x.arc(X, Y + 5, r + 3, 0, 7); x.fill(); x.fillStyle = c; x.beginPath(); x.arc(X, Y + h * 4, r * (1 - h * .08), 0, 7); x.fill(); };
    b(0, -175, 38, '#FF4D5E'); ['#7B5CFF', '#28D7B0', '#FFA53B', '#3E8BFF', '#FF6FB0', '#FFD84A'].forEach((c, i) => b(i % 2 ? 46 : -46, -70 + (i >> 1) * 92, 34, c, i === (tono(t) < .5 ? 0 : tono(t) < 1.5 ? 1 : 2) ? ap : 0)); x.fillStyle = '#B9BED2'; redondo(x, -46, 196, 92, 14, 7); x.fill(); x.restore();
  }
  return {
    fondo: ed, vineta: .5, grano: .07,
    encima(x, t) {
      if (t > tMira && t < tPre) { /* silencio visual: solo los ojos */ }
      if (t > tEra && t < tGal) pastilla(x, '¡Era un astronauta!', 540, 430, 78, { fondo: '#fff', color: '#35209A', k: resorte(t, T('astronauta') - .25, 3.2, .5), giro: -.03 });
      if (t > tCama && t < tApa) pastilla(x, 'Sin levantarse', 540, 420, 80, { fondo: '#7B5CFF', color: '#fff', k: resorte(t, tCama + .2, 3.2, .55), giro: .025 });
      if (t < noche2) subtitulos(x, S, t, { y: t >= tCtl && t < tCama ? 1480 : 1430, linea: '#120B33', activo: '#C9B4FF', voces: { 0: '#7FE3FF', 1: '#FFB3D9', 2: '#7FE3FF', 3: '#FFB3D9' } });
      if (t > tFin) marca(x, resorte(t, F(7) - .9, 3, .65), { y: 1585, fondo: '#7B5CFF', color: '#fff', txt: 'TU MARCA · Proyector astronauta' });
    },
    musica: { estilo: 'misterio', tono: 57, bpm: 104, semilla: 83, vol: .95, luz: on },
    sonidos: [{ t: 0.02, tipo: 'puerta', vol: .5 }, { t: .75, tipo: 'tic', vol: .6 }, { t: tDonde, tipo: 'tac', vol: .4 }, { t: tMira, tipo: 'impacto', vol: .9 }, { t: on - .02, tipo: 'interruptor', vol: 1.2 }, { t: on + .05, tipo: 'estrellas', vol: .8 }, { t: tGal - .06, tipo: 'aire', vol: .8 }, { t: tTecho, tipo: 'estrellas', vol: .6 }, { t: tCtl - .06, tipo: 'aire', vol: .8 }, ...pul.map(t => ({ t, tipo: 'pop', vol: .9 })), { t: tCama - .06, tipo: 'aire', vol: .7 }, { t: tApa + .35, tipo: 'interruptor', vol: 1 }, { t: tDiv, tipo: 'estrellas', vol: .6 }, { t: tFin - .06, tipo: 'aire', vol: .7 }, { t: noche2, tipo: 'interruptor', vol: 1.1 }],
  };
}
