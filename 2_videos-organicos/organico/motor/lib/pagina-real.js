import * as R from './real.js';
const id = new URLSearchParams(location.search).get('v'), { W, H } = R;
const final = R.lienzo(W, H); document.body.append(final); const fx = final.getContext('2d', { alpha: false });
async function iniciar() {
  await Promise.all(['700 40px Gabarito', '800 40px Gabarito', '900 40px Gabarito', '600 40px Figtree', '800 40px Figtree', '800 40px Unbounded'].map(f => document.fonts.load(f, 'áñ¿A')));
  const tiempos = await (await fetch(`salida/${id}/tiempos.json`)).json(), limpia = s => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
  const E = { tiempos, dura: tiempos.dura, L: i => tiempos.lineas[i].a, F: i => tiempos.lineas[i].b,
    T: (p, n = 1) => { const q = tiempos.palabras.filter(w => limpia(w.p) === limpia(p)); if (!q[n - 1]) throw Error(`No se dice "${p}" (${n})`); return q[n - 1].a; } };
  const V = await (await import(`../videos/${id}.js`)).crear(E);
  const grano = R.lienzo(512, 512), gx = grano.getContext('2d'), d = gx.createImageData(512, 512), r = R.azar(7); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = r() * 255; d.data[i + 3] = 255; } gx.putImageData(d, 0, 0);
  const vin = fx.createRadialGradient(540, 900, 560, 540, 960, 1220); vin.addColorStop(0, 'rgba(0,0,0,0)'); vin.addColorStop(1, `rgba(4,6,18,${V.vineta ?? .38})`);
  async function dibujar(t) {
    for (let v = 0; v < 6; v++) { // si faltaba un cuadro de un clip, se espera y se repite
      fx.setTransform(1, 0, 0, 1, 0, 0); fx.globalAlpha = 1; fx.filter = 'none'; fx.fillStyle = '#000'; fx.fillRect(0, 0, W, H); V.fondo(fx, t);
      const p = R.pendientes(); if (!p.length) break; await Promise.all(p);
    }
    fx.fillStyle = vin; fx.fillRect(0, 0, W, H);
    fx.save(); fx.globalCompositeOperation = 'overlay'; fx.globalAlpha = V.grano ?? .05; const f = Math.round(t * 30), ox = (f * 197) % 512, oy = (f * 131) % 512; for (let a = -ox; a < W; a += 512) for (let b = -oy; b < H; b += 512) fx.drawImage(grano, a, b); fx.restore();
    if (V.encima) V.encima(fx, t);
  }
  const blob = q => new Promise(r => final.toBlob(r, 'image/jpeg', q));
  window.cuadro = async (t, _s, n) => { await dibujar(t); await fetch(`/cuadro?n=${n}`, { method: 'POST', body: await blob(.93) }); };
  window.filmar = async (a, b) => { for (let n = a; n < b; n++) { await dibujar(n / 30); if (!(await fetch('/filmar', { method: 'POST', body: await blob(.96) })).ok) throw Error('servidor'); } };
  window.info = { dura: tiempos.dura, sonidos: V.sonidos || [], musica: V.musica, ambiente: V.ambiente || [] };
}
iniciar().then(() => { window.listo = true; }).catch(e => { window.fallo = String(e.stack || e); });
