// vurus.js: kancanın vuruşları. Ekran bir an titrer, hafifçe büyür ve parlar.
// Film kendi listesini yazar ve main.js'in her kareden sonra çağırdığı herKare içinde kullanır:
//   const VURUS = [[an, sarsıntı px, ışık 0…1, süre sn, ışık rengi], [0.76, 34, .40, .44, '#ffe6bd'], …];
//   function herKare(t) { if (t < 15) vurusIsle(t, VURUS); }
// Sarsıntı her karede yön değiştirir ve söner. Bir saniyede üçten fazla güçlü parlama koymayın (ışığa duyarlı izleyici).
function vurusIsle(t, liste) {
  let dx = 0, dy = 0, r = 0, z = 0, F = 0, col = '#ffe9c4';
  for (const [t0, px, isk, sure, cc] of liste) { const u = t - t0 + 1e-4; if (u < 0 || u > sure) continue; const k = Math.pow(1 - u / sure, 1.5), n = Math.floor(u * 30 + .01), sg = n % 2 ? -1 : 1;
    dx += sg * px * k * (.75 + .5 * hash(n + t0 * 13)); dy += (n % 3 ? 1 : -1) * px * .60 * k * (.6 + .6 * hash(n * 3 + t0 * 7)); r -= sg * px * .00016 * k; z += px * .0011 * k; const f = isk * (1 - u / Math.min(sure, .30)); if (f > F) { F = f; col = cc; } }
  if (z > 0) { const L = layer('vurus'); L.getContext('2d').drawImage(cv, 0, 0); ctx.save(); baseT(); ctx.translate(W / 2 + dx, H / 2 + dy); ctx.rotate(r); ctx.scale(1.004 + z, 1.004 + z); ctx.drawImage(L, -W / 2, -H / 2, W, H); ctx.restore(); }
  if (F > 0) { ctx.save(); baseT(); ctx.globalAlpha = F; ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
