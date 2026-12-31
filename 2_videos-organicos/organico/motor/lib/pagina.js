import * as N from './nucleo.js';
const id = new URLSearchParams(location.search).get('v');
const final = N.lienzo(N.W, N.H); document.body.append(final);
const fx = final.getContext('2d', { alpha: false });
const mini = N.lienzo(108, 192), mx = mini.getContext('2d');
const med = {}; window.med = med;
const mide = (n, f) => { const a = performance.now(); f(); med[n] = (med[n] || 0) + performance.now() - a; };

async function iniciar() {
  await Promise.all(['700 40px Gabarito', '800 40px Gabarito', '500 40px Figtree', '600 40px Figtree', '700 40px Figtree'].map(f => document.fonts.load(f, 'áñ¿A')));
  const tiempos = await (await fetch(`salida/${id}/tiempos.json`)).json();
  const mod = await import(`../videos/${id}.js`);
  const E = await N.crearEscenario();
  const limpia = s => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
  /** Segundo en que empieza la n-ésima vez que se dice la palabra. */
  E.T = (p, n = 1) => { const q = tiempos.palabras.filter(w => limpia(w.p) === limpia(p)); if (!q[n - 1]) throw Error(`No se dice "${p}" (${n})`); return q[n - 1].a; };
  E.L = i => tiempos.lineas[i].a; E.F = i => tiempos.lineas[i].b; E.dura = tiempos.dura; E.tiempos = tiempos;
  E.camara = { pos: [0, 0, 14], mira: [0, 0, 0], ap: 0, giro: 0 };
  const V = await mod.crear(E); window.V = V;
  const S = V.sub ? N.prepararSubtitulos(fx, tiempos, V.sub) : null;
  const grano = N.lienzo(512, 512, (x, w, h) => { const d = x.createImageData(w, h), r = N.azar(7); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); });
  const oro = Math.PI * (3 - Math.sqrt(5)), v3 = new N.THREE.Vector3(), der = new N.THREE.Vector3(), arr = new N.THREE.Vector3(), ade = new N.THREE.Vector3();

  function dibujar(t, sub = 1) {
    for (let k = 0; k < sub; k++) {
      const j = (k * 5 + 2) % sub, rr = sub > 1 ? Math.sqrt((j + 0.5) / sub) : 0, an = j * oro;
      const dx = Math.cos(an) * rr, dy = Math.sin(an) * rr;
      const ts = Math.max(0, t + (sub > 1 ? ((k + 0.5) / sub - 0.5) * 0.5 / N.FPS : 0));
      V.actualizar(ts); const c = E.camara, cam = E.cam;
      cam.fov = c.fov || 28; cam.position.set(...c.pos); v3.set(...c.mira);
      ade.subVectors(v3, cam.position).normalize(); der.crossVectors(ade, N.THREE.Object3D.DEFAULT_UP).normalize(); arr.crossVectors(der, ade);
      cam.position.addScaledVector(der, dx * (c.ap || 0)).addScaledVector(arr, dy * (c.ap || 0));
      cam.up.set(Math.sin(c.giro || 0), Math.cos(c.giro || 0), 0); cam.lookAt(v3);
      // encuadre [escala, baja]: aleja la imagen y la corre hacia abajo para que quepa entre subtítulos y botones
      const [esc, baja] = V.encuadre || [1, 0], m = (1 / esc - 1) / 2;
      cam.setViewOffset(N.W, N.H, (sub > 1 ? ((k * 0.618) % 1) - 0.5 : 0) - N.W * m, (sub > 1 ? ((k * 0.382) % 1) - 0.5 : 0) - N.H * (m + baja / esc), N.W / esc, N.H / esc); cam.updateProjectionMatrix();
      if (V.luz) { const s = V.luz.sol; s.position.copy(s.userData.base).add(v3.set(dx * 0.9, dy * 0.6, -dx * 0.5)); }
      E.r.render(E.escena, cam);
      fx.globalAlpha = 1 / (k + 1); fx.drawImage(E.cv, 0, 0);
    }
    fx.globalAlpha = 1;
    if (V.brillo) { // resplandor suave de las luces
      mx.filter = 'brightness(.85) contrast(1.9) blur(2.6px)'; mx.drawImage(final, 0, 0, 108, 192); mx.filter = 'none';
      fx.save(); fx.globalCompositeOperation = 'screen'; fx.globalAlpha = V.brillo; fx.imageSmoothingQuality = 'high'; fx.drawImage(mini, 0, 0, N.W, N.H); fx.restore();
    }
    if (V.vineta) { const g = fx.createRadialGradient(540, 900, 520, 540, 960, 1200); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(${V.vinetaRGB || '3,6,24'},${V.vineta})`); fx.fillStyle = g; fx.fillRect(0, 0, N.W, N.H); }
    fx.save(); fx.globalCompositeOperation = 'overlay'; fx.globalAlpha = V.grano ?? 0.045; const f = Math.round(t * N.FPS); const ox = (f * 197) % 512, oy = (f * 131) % 512;
    for (let a = -ox; a < N.W; a += 512) for (let b = -oy; b < N.H; b += 512) fx.drawImage(grano, a, b); fx.restore();
    if (V.encima) V.encima(fx, t);
    if (S) N.dibujarSubtitulos(fx, S, t, V.subEstilo);
    if (V.marca !== false) N.marcaAgua(fx, V.marca?.color, V.marca?.y);
  }
  window.perfil = async t => { const a = performance.now(); dibujar(t, 1); const b = performance.now(); await blob(0.95); return [b - a, performance.now() - b]; };
  const blob = q => new Promise(r => final.toBlob(r, 'image/jpeg', q));
  window.cuadro = async (t, sub, nombre) => { dibujar(t, sub); await fetch(`/cuadro?n=${nombre}`, { method: 'POST', body: await blob(0.93) }); };
  window.filmar = async (a, b, sub) => { for (let n = a; n < b; n++) { dibujar(n / N.FPS, sub); const r = await fetch('/filmar', { method: 'POST', body: await blob(0.96) }); if (!r.ok) throw Error('servidor'); } };
  window.info = { dura: tiempos.dura, sonidos: V.sonidos || [], musica: V.musica || null };
}
iniciar().then(() => { window.listo = true; }).catch(e => { window.fallo = String(e.stack || e); });
