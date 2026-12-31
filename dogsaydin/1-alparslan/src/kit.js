// kit.js: çizim araçları, yalnız Canvas 2D. Stil: düz renk, tek sert gölge, sıcak koyu kahve kontur, kâğıt dokusu, uçuşan toz.
// Every shot draws only with these helpers, so the whole film reads as one hand.
// Bütün fonksiyonların Türkçe anlatımı ve çalışan örnekleri: CIZIM_REHBERI.md
const Q = new URLSearchParams(location.search);
const W = 1920, H = 1080, SC = +(Q.get('sc') || 1);          // SC: cikti olcegi (1 = 1080p, 1.3333 = 1440p)
const cv = document.getElementById('cv'); cv.width = Math.round(W * SC); cv.height = Math.round(H * SC);
let ctx = cv.getContext('2d');
const baseT = (g = ctx) => g.setTransform(SC, 0, 0, SC, 0, 0);

// ── maths ───────────────────────────────────────────────────────────────────────────────────────────────
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const eio = k => (k = clamp(k), k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const eo = k => 1 - Math.pow(1 - clamp(k), 3);
const ei = k => Math.pow(clamp(k), 3);
const eback = k => { k = clamp(k); const c = 1.5; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };   // small overshoot (labels, stamps)
const TAU = Math.PI * 2, D2R = Math.PI / 180;
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function noise1(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; }
const rot2 = (p, o, a) => { const c = Math.cos(a), s = Math.sin(a), x = p[0] - o[0], y = p[1] - o[1]; return [o[0] + x * c - y * s, o[1] + x * s + y * c]; };

// ── colour ──────────────────────────────────────────────────────────────────────────────────────────────
function rgb(h) { h = h.replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
function hx(c) { return '#' + c.map(v => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join(''); }
function mixc(a, b, k) { const A = rgb(a), B = rgb(b); return hx(A.map((v, i) => lerp(v, B[i], clamp(k)))); }
function rgba(h, a) { const c = rgb(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; }

// OL = outline colour (a warm dark brown, never pure black), LW = outline width in px at normal size.
const OL = '#241813', LW = 4.4;
// SCL = product of every olcek() scale in force; LWK turns LW into drawing units so that the on-screen outline grows only a
// little in close-ups and gets a little thinner on small figures (width on screen = LW * SCL^0.35).
let SCL = 1, LWK = 1;
function olcek(k, fn) { const s0 = SCL, l0 = LWK; SCL *= k; LWK = Math.pow(SCL, -.65); ctx.save(); ctx.scale(k, k); fn(); ctx.restore(); SCL = s0; LWK = l0; }
const PAL = {
  ink: OL,
  ten: '#dba274', tenSh: '#b77a4e',          // bozkir insani
  tenA: '#ecc29c', tenASh: '#c9966c',        // acik ten (Bizans)
  sac: '#1f1613', sacHi: '#3b2a23', kir: '#8d8279', kirSh: '#685e56', ak: '#e9e2d6', akSh: '#bfb5a6',
  kizil: '#b5332a', kizilSh: '#862119', kizilHi: '#d6503f',   // Alparslan'in kaftani, sancak
  turkuaz: '#2ba39b', turkuazSh: '#1c766f', turkuazHi: '#5cc9bf',   // Selcuklu rengi: tirazlar, puskuller, cini
  altin: '#e0a53a', altinSh: '#b0761f', altinHi: '#f7d67e',
  celik: '#a9b0b8', celikSh: '#767e88', celikHi: '#dde3e8',
  deri: '#6a4229', deriSh: '#4a2c1a', deriHi: '#8d5c3b',
  kurk: '#8a5a37', kurkSh: '#643d23', kurkHi: '#ab7a50',
  mor: '#6a3b8c', morSh: '#4a2566', morHi: '#8c5cb0',          // Bizans
  lacivert: '#2c4a78', lacivertSh: '#1d3356', yesil: '#3d6b4c', yesilSh: '#294b34', hardal: '#c08a35', hardalSh: '#936420',
  komur: '#4a4541', komurSh: '#322e2b',
  keten: '#f3ecdf', ketenSh: '#cfc4b2',                        // beyazlar / kefen
  ahsap: '#8a5a35', ahsapSh: '#623c20', ahsapHi: '#a87548',
  kece: '#e7d3ad', keceSh: '#cdb387',                          // cadir kecesi
  fire1: '#e2461d', fire2: '#f48a25', fire3: '#fdd35e',
  paper: '#f2e7cf', paperSh: '#ddcdab', paperLine: '#c9b48d',
  red: '#b4241d', redHi: '#d9433a', white: '#fbf7ef',
};

// ── paths ───────────────────────────────────────────────────────────────────────────────────────────────
// A "path" in this kit is a function that builds the current path; ink()/cel() call it as often as they need.
function poly(P, closed = true) { ctx.beginPath(); P.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); if (closed) ctx.closePath(); }
// smooth curve through points (Catmull-Rom → bezier)
function smooth(P, closed = true, k = .5) {
  ctx.beginPath(); const n = P.length; if (n < 2) return;
  const g = i => closed ? P[(i + n) % n] : P[clamp(i, 0, n - 1)];
  ctx.moveTo(P[0][0], P[0][1]);
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    ctx.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3, p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3, p2[0], p2[1]);
  }
  if (closed) ctx.closePath();
}
const P_poly = P => () => poly(P);
const P_smooth = (P, k = .5) => () => smooth(P, true, k);
const P_rr = (x, y, w, h, r) => () => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); };
const P_ell = (x, y, rx, ry, a = 0) => () => { ctx.beginPath(); ctx.ellipse(x, y, rx, ry, a, 0, TAU); };
// a capsule between a and b, radius r1 at a and r2 at b (puppet limbs)
const P_limb = (a, b, r1, r2 = r1) => () => {
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
  ctx.beginPath(); ctx.arc(a[0], a[1], r1, ang + Math.PI / 2, ang - Math.PI / 2); ctx.arc(b[0], b[1], r2, ang - Math.PI / 2, ang + Math.PI / 2); ctx.closePath();
};
// a rounded box along a→b (paper-doll limb with squarer ends)
const P_seg = (a, b, w1, w2 = w1, r = 18) => () => {
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), L = Math.hypot(b[0] - a[0], b[1] - a[1]);
  ctx.save(); ctx.translate(a[0], a[1]); ctx.rotate(ang - Math.PI / 2);
  const p = [[-w1 / 2, 0], [w1 / 2, 0], [w2 / 2, L], [-w2 / 2, L]];
  ctx.beginPath(); ctx.moveTo(0, 0);
  // rounded quad by arcTo
  const q = p.concat(p.slice(0, 2)); ctx.moveTo((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2);
  for (let i = 1; i <= 4; i++) ctx.arcTo(q[i][0], q[i][1], q[i + 1][0], q[i + 1][1], r);
  ctx.closePath(); ctx.restore();
};
function bez(a, b, c, d, n = 16) { const P = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t;
  P.push([u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0], u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1]]); } return P; }

// ── the look: fill + hard cel shadow + outline ──────────────────────────────────────────────────────────
// ink(path, fill, {shade(), lw, col, noStroke})  — fill, then anything drawn in shade() is clipped to the shape, then outline.
function ink(path, fill, o = {}) {
  path(); if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (o.shade) { ctx.save(); path(); ctx.clip(); o.shade(); ctx.restore(); }
  if (!o.noStroke) { path(); ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = o.col || OL; ctx.lineWidth = (o.lw ?? LW) * LWK; ctx.stroke(); }
}
// cel(path, base, shade, dx, dy): the shadow is a crescent on one side — the shape shifted by (dx,dy) stays lit.
// Light in this film comes from the upper right, so the usual call is cel(p, base, sh, 14, 0) … shadow on the left edge.
function cel(path, base, shade, dx, dy, o = {}) {
  ink(path, base, { ...o, shade: () => {
    ctx.fillStyle = shade; ctx.fillRect(-1e4, -1e4, 2e4, 2e4);
    ctx.save(); ctx.translate(dx, dy); path(); ctx.fillStyle = base; ctx.fill(); ctx.restore();
    if (o.shade) o.shade();
  } });
}
// a plain outlined stroke (detail lines: muscle hints, pleats, cracks)
function line(P, w = LW * .7, col = OL, curve = true) {
  if (curve) smooth(P, false); else poly(P, false);
  ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = col; ctx.lineWidth = w * LWK; ctx.stroke();
}
// a tapered brush line (brows, red slashes)
function taper(P, w, col = OL, ends = [.15, .15]) {
  const n = P.length; if (n < 2) return;
  const L = [], R = [];
  for (let i = 0; i < n; i++) {
    const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
    const k = i / (n - 1), f = Math.min(1, k / Math.max(.001, ends[0]), (1 - k) / Math.max(.001, ends[1]));
    const ww = w * (.15 + .85 * Math.sqrt(clamp(f))) / 2;
    L.push([P[i][0] - dy / d * ww, P[i][1] + dx / d * ww]); R.push([P[i][0] + dy / d * ww, P[i][1] - dx / d * ww]);
  }
  ctx.fillStyle = col; poly(L.concat(R.reverse())); ctx.fill();
}

// ── camera (never still; no snap zooms, no bumps) ───────────────────────────────────────────────────────
// shot space is 1920×1080; s = zoom about (x, y) placed at the screen centre
function cam(c, fn) { ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(c.r || 0); olcek(c.s, () => { ctx.translate(-c.x, -c.y); fn(); }); ctx.restore(); }
function camMove(t, t0, t1, A, B) { const k = eio((t - t0) / (t1 - t0)); const o = {}; for (const key in A) o[key] = lerp(A[key], key in B ? B[key] : A[key], k); return o; }
// a slow linear-ish push (eased only at the very start), for shots that are cut mid-move
function camGlide(k, A, B) { k = clamp(k); const e = k < .15 ? k * k / .3 : k - .075; const kk = e / .925; const o = {}; for (const key in A) o[key] = lerp(A[key], key in B ? B[key] : A[key], kk); return o; }
// parallax: draw a layer as if it were at depth d (0 = screen, 1 = subject plane) — call inside cam()
// d = 1 moves with the subject, d = .3 is far away (moves 30 % as much)
function para(c, d, fn) { ctx.save(); ctx.translate((c.x - W / 2) * (1 - d), (c.y - H / 2) * (1 - d)); fn(); ctx.restore(); }

// ── light ───────────────────────────────────────────────────────────────────────────────────────────────
function glow(x, y, r, col, a = 1, mode = 'lighter') {
  ctx.save(); ctx.globalCompositeOperation = mode; const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, rgba(col, a)); g.addColorStop(.4, rgba(col, a * .35)); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore();
}
function vgrad(y0, y1, stops) { const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach(([k, c]) => g.addColorStop(k, c)); return g; }
// soft round light pools on a wall: big faint discs behind the characters
function pools(seed, n, box, col, a = .08, rr = [120, 260]) {
  ctx.save();
  for (let i = 0; i < n; i++) { const h = k => hash(seed * 53 + i * 11 + k);
    ctx.fillStyle = rgba(col, a * (.6 + .4 * h(4))); ctx.beginPath(); ctx.arc(box[0] + h(1) * box[2], box[1] + h(2) * box[3], lerp(rr[0], rr[1], h(3)), 0, TAU); ctx.fill(); }
  ctx.restore();
}

// ── set pieces ──────────────────────────────────────────────────────────────────────────────────────────
// Flat layered flames: three colours of sharp tongues, no outline, licking with t.
function flames(x0, x1, yb, h, t, seed = 1, o = {}) {
  const cols = o.cols || [PAL.fire1, PAL.fire2, PAL.fire3], ks = o.ks || [1, .72, .42], step = o.step || 54;
  cols.forEach((col, li) => {
    const n = Math.ceil((x1 - x0) / step) + 1, P = [[x0, yb + 40]];
    for (let i = 0; i <= n; i++) {
      const bx = x0 + i * step, hh = h * ks[li] * (.5 + .5 * hash(seed * 7 + i * 3.1 + li)) * (.82 + .18 * Math.sin(t * (5 + hash(i + li) * 4) + i * 1.7 + li));
      const lean = (noise1(t * 1.3 + i * .7 + seed) * .35 + (o.wind || 0)) * hh;
      P.push([bx - step * .5, yb - hh * .16]);
      P.push([bx + lean * .45 - step * .12, yb - hh * .62]);
      P.push([bx + lean, yb - hh]);
      P.push([bx + step * .14 + lean * .3, yb - hh * .55]);
    }
    P.push([x1 + step, yb + 40]);
    ctx.fillStyle = col; poly(P); ctx.fill();
  });
  if (o.glow !== false) glow((x0 + x1) / 2, yb - h * .4, Math.max(x1 - x0, h) * .7, PAL.fire2, o.glowA ?? .18);
}
// one standalone flame (brazier, torch, candle): tip up, size h
function flame(x, y, h, t, seed = 1, o = {}) {
  const cols = o.cols || [PAL.fire1, PAL.fire2, PAL.fire3];
  cols.forEach((col, li) => {
    const k = [1, .74, .46][li], hh = h * k * (.92 + .08 * Math.sin(t * 9 + seed + li)), w = h * .42 * k;
    const sw = noise1(t * 2.2 + seed * 3 + li) * w * .35;
    smooth([[x - w, y], [x - w * .8, y - hh * .45], [x - w * .15 + sw, y - hh * .78], [x + sw * 1.4, y - hh], [x + w * .45 + sw * .5, y - hh * .55], [x + w, y - hh * .2], [x + w * .6, y + h * .05], [x - w * .55, y + h * .05]], true, .7);
    ctx.fillStyle = col; ctx.fill();
  });
}
// scalloped cloud band: a row of overlapping flat ovals hanging from the top, drifting.
function cloudBand(y, t, col, back, o = {}) {
  const n = o.n || 9, sp = W * 1.5 / n, drift = (o.speed ?? 6) * t;
  ctx.fillStyle = back; ctx.fillRect(-W, -H, W * 3, y + H + (o.backDrop ?? 40));
  for (let row = 0; row < 2; row++) for (let i = -2; i < n + 2; i++) {
    const h = k => hash(i * 17 + row * 91 + k + (o.seed || 0));
    const x = -W * .25 + i * sp + (row ? sp / 2 : 0) + drift * (row ? .6 : 1), yy = y + (row ? 28 : 0) + h(1) * 30;
    ctx.fillStyle = row ? (o.col2 || col) : back; ctx.beginPath(); ctx.ellipse(x, yy + (row ? 0 : 46), sp * (.52 + .2 * h(2)), 44 + 18 * h(3), 0, 0, TAU); ctx.fill();
  }
}
// a broken white column (fluted), standing on y = base
function column(x, base, w, hgt, o = {}) {
  const top = base - hgt, br = o.broken ?? true;
  const P = [[x - w / 2, base], [x - w / 2, top + 26], [x - w * .18, top + 6], [x, top + 22], [x + w * .22, top], [x + w / 2, top + 14], [x + w / 2, base]];
  cel(P_poly(br ? P : [[x - w / 2, base], [x - w / 2, top], [x + w / 2, top], [x + w / 2, base]]), o.col || '#ece8e2', o.sh || '#c3bdb6', w * .32, 0);
  for (let i = 1; i < 4; i++) line([[x - w / 2 + i * w / 4, top + 30], [x - w / 2 + i * w / 4, base - 6]], 2.2, rgba(OL, .55), false);
}
// mountains: flat triangles with a lit right face
function mountain(x, base, w, hgt, col, lit, o = {}) {
  const tip = [x + (o.lean || 0), base - hgt];
  ctx.fillStyle = col; poly([[x - w / 2, base], tip, [x + w / 2, base]]); ctx.fill();
  ctx.fillStyle = lit; poly([tip, [x + w / 2, base], [x + w * .08, base]]); ctx.fill();
  if (o.snow) { ctx.fillStyle = o.snow; const k = .26; poly([[tip[0] - w / 2 * k, tip[1] + hgt * k], tip, [tip[0] + w / 2 * k, tip[1] + hgt * k], [tip[0] + w * .06, tip[1] + hgt * k * .78], [tip[0] - w * .05, tip[1] + hgt * k * 1.05]]); ctx.fill(); }
  if (o.outline) { ctx.strokeStyle = OL; ctx.lineWidth = LW; poly([[x - w / 2, base], tip, [x + w / 2, base]], false); ctx.stroke(); }
}

// ── specks (every frame has a few drifting) ─────────────────────────────────────────────────────────────
// kind: 'ember' (rising warm sparks with a short tail) | 'dust' (pale motes) | 'snow' | 'ash'
function specks(seed, n, t, kind = 'dust', o = {}) {
  const speed = o.speed ?? ({ ember: -55, dust: -8, snow: 55, ash: 38 })[kind], sz = o.size ?? ({ ember: 2.6, dust: 2.4, snow: 4.5, ash: 5 })[kind];
  const box = o.box || [-100, -100, W + 200, H + 200];
  ctx.save();
  for (let i = 0; i < n; i++) {
    const h = k => hash(seed * 31 + i * 7.3 + k);
    const depth = .5 + h(1), sp = speed * depth;
    let y = (h(2) * box[3] + sp * t) % box[3]; if (y < 0) y += box[3]; y += box[1];
    const x = box[0] + h(3) * box[2] + Math.sin(t * (.5 + h(4)) + h(5) * 9) * 22 * depth + (o.wind || 0) * t * depth;
    const s = sz * depth;
    if (kind === 'ember') {
      const fl = .55 + .45 * Math.sin(t * 5 + i * 1.3), c = h(6) > .5 ? '#ffc35a' : '#ff8a3a';
      ctx.strokeStyle = rgba(c, .85 * fl); ctx.lineWidth = s; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.sin(t + i) * 2, y + s * 3.2); ctx.stroke();
      glow(x, y, s * 6, c, .22 * fl);
    } else if (kind === 'dust') {
      ctx.fillStyle = rgba(o.col || '#fff4dc', (.25 + .35 * h(6)) * (.6 + .4 * Math.sin(t * 1.5 + i)));
      ctx.beginPath(); ctx.arc(x, y, s, 0, TAU); ctx.fill();
    } else if (kind === 'snow') {
      ctx.fillStyle = `rgba(246,249,255,${.6 + .4 * h(6)})`; ctx.beginPath(); ctx.arc(x, y, s, 0, TAU); ctx.fill();
    } else {
      const g = Math.round(lerp(150, 215, h(6))); ctx.fillStyle = `rgba(${g},${g - 3},${g - 6},${.75 + .25 * h(7)})`;
      ctx.save(); ctx.translate(x, y); ctx.rotate(t * (1 + h(8) * 3) + h(9) * 6); ctx.scale(1, .35 + .65 * Math.abs(Math.sin(t * 2 + i)));
      ctx.beginPath(); ctx.ellipse(0, 0, s * 1.3, s * .8, 0, 0, TAU); ctx.fill(); ctx.restore();
    }
  }
  ctx.restore();
}

// ── type ────────────────────────────────────────────────────────────────────────────────────────────────
// Fonts: Slab (Roboto Slab 800/900 — headings, signs), Ital (Playfair 600 italic — asides like "(hepsi)"),
// Round (Nunito 800/900 — name cards and arrow labels), Hand (Caveat 700 — signatures, scribbles).
// txt(s, x, y, {font, fill, stroke, sw, align, base, spacing, shadow})
function txt(s, x, y, o = {}) {
  ctx.save(); ctx.font = o.font || '900 64px Slab'; ctx.textAlign = o.align || 'center'; ctx.textBaseline = o.base || 'middle';
  if (o.spacing) ctx.letterSpacing = o.spacing + 'px';
  if (o.shadow) { ctx.fillStyle = o.shadow; ctx.fillText(s, x + (o.sdx ?? 0), y + (o.sdy ?? 6)); if (o.stroke) { ctx.lineJoin = 'round'; ctx.strokeStyle = o.shadow; ctx.lineWidth = o.sw || 10; ctx.strokeText(s, x + (o.sdx ?? 0), y + (o.sdy ?? 6)); } }
  if (o.stroke) { ctx.lineJoin = 'round'; ctx.strokeStyle = o.stroke; ctx.lineWidth = o.sw || 10; ctx.strokeText(s, x, y); }
  ctx.fillStyle = o.fill || OL; ctx.fillText(s, x, y);
  ctx.restore();
}
// Free-standing name: white rounded heavy letters with a dark rim, a small aside under it (for a white card use etiket).
// k = 0…1 entry (pops in with a slight overshoot and a tilt that settles).
function nameCard(name, aside, x, y, k, o = {}) {
  if (k <= 0) return;
  const s = (o.size || 92) * lerp(.55, 1, eback(clamp(k * 1.25))), a = clamp(k * 3);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate((o.tilt ?? -3) * D2R * (1 - eo(k)) + (o.rest ?? -2) * D2R);
  txt(name, 0, 0, { font: `900 ${s}px Round`, fill: '#ffffff', stroke: OL, sw: s * .16, shadow: 'rgba(0,0,0,.35)', sdy: s * .07 });
  if (aside) txt(aside, 0, s * .62, { font: `800 ${s * .36}px Round`, fill: '#ffffff', stroke: OL, sw: s * .09 });
  ctx.restore();
}
// red rubber stamp: rounded double border + slab text, slams in with k (0…1), stays slightly tilted
function stamp(s, x, y, k, o = {}) {
  if (k <= 0) return;
  // drawn on its own layer so the worn-ink nicks cut only the stamp, not the picture under it
  const L = layer('stamp'), g = L.getContext('2d'); g.setTransform(ctx.getTransform());
  withCtx(g, () => stampInk(s, x, y, k, o));
  ctx.save(); baseT(); ctx.drawImage(L, 0, 0, W, H); ctx.restore();
}
function stampInk(s, x, y, k, o) {
  const size = o.size || 70, ang = (o.ang ?? -8) * D2R, sc = lerp(1.9, 1, eo(clamp(k * 1.6))), a = clamp(k * 4) * (o.alpha ?? .92);
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc); ctx.globalAlpha = a;
  ctx.font = `900 ${size}px Slab`; if (o.spacing) ctx.letterSpacing = o.spacing + 'px';
  const w = ctx.measureText(s).width + size * .9, h = size * 1.45, col = o.col || PAL.red;
  ctx.strokeStyle = col; ctx.lineWidth = size * .09; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, size * .22); ctx.stroke();
  ctx.lineWidth = size * .04; ctx.beginPath(); ctx.roundRect(-w / 2 + size * .14, -h / 2 + size * .14, w - size * .28, h - size * .28, size * .14); ctx.stroke();
  ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s, 0, size * .05);
  // worn ink: a few paper-coloured nicks
  ctx.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 26; i++) { const hh = j => hash(i * 9.1 + j + s.length); ctx.globalAlpha = .5 * hh(4); ctx.beginPath(); ctx.arc((hh(1) - .5) * w, (hh(2) - .5) * h, 2 + hh(3) * 5, 0, TAU); ctx.fill(); }
  ctx.restore();
}
// hand-drawn curved arrow (white with a dark rim), drawn on with k. P = 4 bezier points
function arrow(P, k, o = {}) {
  if (k <= 0) return;
  const pts = bez(...P, 30), m = Math.max(2, Math.round(pts.length * clamp(k))), Q = pts.slice(0, m);
  const w = o.w || 9;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const [col, ww] of [[o.rim || OL, w + 7], [o.col || '#ffffff', w]]) {
    ctx.strokeStyle = col; ctx.lineWidth = ww; poly(Q, false); ctx.stroke();
    if (k >= .98) { const a = Q[Q.length - 1], b = Q[Q.length - 3] || Q[0], ang = Math.atan2(a[1] - b[1], a[0] - b[0]), hs = w * 3.2;
      poly([[a[0] - Math.cos(ang - .5) * hs, a[1] - Math.sin(ang - .5) * hs], a, [a[0] - Math.cos(ang + .5) * hs, a[1] - Math.sin(ang + .5) * hs]], false); ctx.stroke(); }
  }
  ctx.restore();
}
// red brush X drawn on (two strokes) with k; ends in a small spark star when k reaches 1
function xMark(x, y, r, k, o = {}) {
  if (k <= 0) return;
  const col = o.col || PAL.red, w = o.w || r * .22;
  const s1 = clamp(k * 2), s2 = clamp(k * 2 - 1);
  const L1 = [[x - r, y - r], [x + r, y + r]], L2 = [[x + r, y - r * 1.02], [x - r * .98, y + r]];
  const part = (L, f) => { const n = 12, P = []; for (let i = 0; i <= n * f; i++) P.push([lerp(L[0][0], L[1][0], i / n) + Math.sin(i * 1.7) * r * .02, lerp(L[0][1], L[1][1], i / n)]); return P; };
  if (s1 > 0) { const P = part(L1, s1); if (P.length > 1) taper(P, w, col, [.08, .25]); }
  if (s2 > 0) { const P = part(L2, s2); if (P.length > 1) taper(P, w, col, [.08, .25]); }
}
// little 8-point spark star (the hit flash at the end of a strike-through)
function spark(x, y, r, k, col = '#ffd85e') {
  if (k <= 0 || k >= 1) return;
  const s = r * Math.sin(Math.PI * k), a = 1 - k * .6, P = [];
  for (let i = 0; i < 16; i++) { const rr = i % 2 ? s * .42 : s; const an = i / 16 * TAU + k * .6; P.push([x + Math.cos(an) * rr, y + Math.sin(an) * rr]); }
  ctx.save(); ctx.globalAlpha = a; ink(P_poly(P), col, { lw: 3 }); ctx.restore();
}
// parchment card / sign board
function paperCard(x, y, w, h, o = {}) {
  const r = o.r ?? 26;
  ctx.save(); ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.roundRect(x + 10, y + 16, w, h, r); ctx.fill(); ctx.restore();
  cel(P_rr(x, y, w, h, r), o.col || PAL.paper, o.sh || PAL.paperSh, -w * .03, -h * .03, { lw: o.lw ?? LW });
  ctx.save(); ctx.strokeStyle = rgba(OL, .35); ctx.lineWidth = 2.5; ctx.beginPath(); ctx.roundRect(x + 18, y + 18, w - 36, h - 36, Math.max(4, r - 12)); ctx.stroke(); ctx.restore();
  // paper flecks
  for (let i = 0; i < Math.round(w * h / 9000); i++) { const hh = j => hash(i * 5.7 + j + x * .01); ctx.fillStyle = rgba(OL, .07 + .06 * hh(3)); ctx.beginPath(); ctx.arc(x + 24 + hh(1) * (w - 48), y + 24 + hh(2) * (h - 48), 1.5 + hh(4) * 2, 0, TAU); ctx.fill(); }
}

// ── finishing: grain + vignette ─────────────────────────────────────────────────────────────────────────
const GRAIN = [];
for (let k = 0; k < 4; k++) {
  const c = document.createElement('canvas'); c.width = 640; c.height = 360; const g = c.getContext('2d'), im = g.createImageData(640, 360);
  let sd = 1234 + k * 999; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (rnd() - .5) * 70; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); GRAIN.push(c);
}
function finish(t, o = {}) {
  ctx.save(); baseT(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  const v = ctx.createRadialGradient(W / 2, H / 2, H * .42, W / 2, H / 2, H * 1.02);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(10,4,2,${o.vig ?? .42})`); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = o.grain ?? .07; ctx.drawImage(GRAIN[Math.floor(t * 12) % 4], 0, 0, W, H);
  ctx.restore();
}
// offscreen layer helper (wipes / masks)
const LAYERS = {};
function layer(name) { if (!LAYERS[name]) { const c = document.createElement('canvas'); c.width = cv.width; c.height = cv.height; LAYERS[name] = c; } const c = LAYERS[name]; const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.clearRect(0, 0, c.width, c.height); return c; }
function withCtx(c2, fn) { const keep = ctx; ctx = c2; try { fn(); } finally { ctx = keep; } }

// ═════════════════════════════════════ FILM ARACLARI ═════════════════════════════════════
// ── zaman ───────────────────────────────────────────────────────────────────────────────────
const kelBul = i => WORDS[i] || (() => { throw new Error(`kel(${i}): metinde bu kelime yok. Kelimeler 0 ile ${WORDS.length - 1} arasında (zamanla.py numaraları yazar).`); })();
const kel = i => kelBul(i).s, kelSon = i => kelBul(i).e;          // i. kelimenin baslangici / bitisi (global sn)
const pop = (t, t0, d = .32) => clamp((t - t0) / d);            // etiket girisi icin 0…1 (eback ile kullanilir)
const cik = (t, t1, d = .22) => 1 - clamp((t - t1) / d);        // cikis: 1 → 0
// goz kirpma: ~3 sn'de bir, 0.13 sn suren 0…1 degeri
function kirp(t, seed = 1) { const p = 2.6 + hash(seed) * 1.6, u = ((t + hash(seed + 5) * p) % p); return u < .13 ? Math.sin(Math.PI * u / .13) : 0; }
const nefes = (t, seed = 0) => Math.sin(t * 2.1 + seed * 1.7);   // −1…1, bekleme salinimi

// arkaplani bulanik cizer (yakin cekimlerde alan derinligi)
function bulanik(px, fn) {
  const L = layer('blur'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  ctx.save(); baseT(); ctx.filter = `blur(${px * SC}px)`; ctx.drawImage(L, -px, -px, W + 2 * px, H + 2 * px); ctx.restore();
}
// sahneyi tek renk siluete cevirir (golge figurler)
function siluet(col, fn, a = 1) {
  const L = layer('sil'), g = L.getContext('2d'); g.setTransform(ctx.getTransform()); withCtx(g, fn);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, L.width, L.height); g.restore();
  ctx.save(); baseT(); ctx.globalAlpha *= a; ctx.drawImage(L, 0, 0, W, H); ctx.restore();
}
// isik huzmeleri (yumusak gunes isinlari)
function huzme(x, y, r, n, col, a, t, aci = 0, yay = TAU) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) { const an = aci + yay * (i + .5) / n + Math.sin(t * .25 + i) * .03, w = yay / n * (.07 + .11 * hash(i + 3)), g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, rgba(col, a)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, y); ctx.arc(x, y, r, an - w, an + w); ctx.closePath(); ctx.fill(); }
  ctx.restore();
}
// yerdeki yumusak golge
function golge(x, y, rx, a = .28) { ctx.fillStyle = `rgba(30,14,8,${a})`; ctx.beginPath(); ctx.ellipse(x, y, rx, rx * .16, 0, 0, TAU); ctx.fill(); }

// ── etiketler ───────────────────────────────────────────────────────────────────────────────
// beyaz isim karti: buyuk ad + altinda kucuk, kuru bir not. k 0…1 giris, a = saydamlik
function etiket(ad, alt, x, y, k, o = {}) {
  if (k <= 0) return; const sz = o.size || 46, a = clamp(k * 4) * (o.a ?? 1), s = lerp(.5, 1, eback(k));
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(((o.rest ?? -2) + (o.tilt ?? 7) * (1 - eo(k))) * D2R);
  olcek(s, () => {
    ctx.font = `900 ${sz}px Round`; const w1 = ctx.measureText(ad).width; ctx.font = `800 ${sz * .62}px Round`; const w2 = alt ? ctx.measureText(alt).width : 0;
    const w = Math.max(w1, w2) + sz * 1.1, h = sz * (alt ? 2.36 : 1.5);
    ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.roundRect(-w / 2 + 5, -h / 2 + 8, w, h, sz * .24); ctx.fill();
    ink(P_rr(-w / 2, -h / 2, w, h, sz * .24), o.col || '#fbf6ea', { lw: 4 });
    txt(ad, 0, alt ? -sz * .33 : sz * .05, { font: `900 ${sz}px Round`, fill: o.ink || OL });
    if (alt) txt(alt, 0, sz * .62, { font: `800 ${sz * .62}px Round`, fill: o.ink2 || '#6b5546' });
  });
  ctx.restore();
}
// beyaz, koyu kenarli serbest yazi. o.fill ile sari vurgu: '#ffd45e'
function yazi(s, x, y, k, o = {}) {
  if (k <= 0) return; const sz = o.size || 64;
  ctx.save(); ctx.globalAlpha = clamp(k * 4) * (o.a ?? 1); ctx.translate(x, y); ctx.rotate(((o.rest ?? -3) + (o.tilt ?? -6) * (1 - eo(k))) * D2R);
  const q = lerp(.5, 1, eback(k)); ctx.scale(q, q);
  txt(s, 0, 0, { font: `900 ${sz}px Round`, fill: o.fill || '#ffffff', stroke: OL, sw: sz * .2, shadow: 'rgba(0,0,0,.35)', sdy: sz * .08, spacing: o.spacing });
  if (o.alt) txt(o.alt, 0, sz * .82, { font: `800 ${sz * .46}px Round`, fill: '#ffffff', stroke: OL, sw: sz * .13 });
  ctx.restore();
}
// ad çakılması: kahramanın adı üç karede uzaktan gelir, u = 0 anında yerine oturur ve bir an yaylanır; altındaki küçük yazı 0,28 sn sonra çıkar.
// u = lt − vuruş anı (sn). cam() DIŞINDA, ekran uzayında çağrılır. Aynı ana vurusIsle listesinden bir sarsıntı ve efekt listesinden "damga" koyun.
// o = { size, en: en fazla genişlik (uzun ad kendiliğinden küçülür), fill, rest: eğim derecesi, halka: halkanın büyüklüğü, spacing, a }
function cakAd(ad, alt, x, y, u, o = {}) {
  const G = .10; if (u < -G) return; let sz = o.size || 190; if (o.en) { ctx.save(); ctx.font = `900 ${sz}px Slab`; sz *= Math.min(1, o.en / (ctx.measureText(ad).width + sz * .17)); ctx.restore(); } const k = clamp((u + G) / G), s = u < 0 ? lerp(2.7, 1.12, k * k) : 1 + .12 * Math.exp(-u * 13) * Math.cos(u * 52), a = (u < 0 ? .25 + .6 * k : 1) * (o.a ?? 1);
  ctx.save(); baseT(); if (u >= 0) vurHalka(x, y, sz * (o.halka || 3.1), u, { yas: .42, w: 26, n: 20, d: .30 });
  ctx.translate(x, y); ctx.rotate(((o.rest ?? -3.5) + (u < 0 ? -5 * (1 - k) : 1.6 * Math.exp(-u * 12) * Math.sin(u * 60))) * D2R); ctx.scale(s, s); ctx.globalAlpha = a;
  if (u < 0) for (let i = 2; i > 0; i--) { ctx.save(); ctx.globalAlpha = a * .22; ctx.scale(1 + i * .16, 1 + i * .16); txt(ad, 0, 0, { font: `900 ${sz}px Slab`, fill: '#ffe2a8', spacing: o.spacing }); ctx.restore(); }
  txt(ad, 0, 0, { font: `900 ${sz}px Slab`, fill: o.fill || '#ffeecb', stroke: OL, sw: sz * .17, shadow: 'rgba(12,5,3,.75)', sdy: sz * .085, spacing: o.spacing });
  if (alt && u > .28) { ctx.globalAlpha = a * clamp((u - .28) / .10); txt(alt, 0, sz * .80, { font: `800 ${sz * .29}px Round`, fill: '#ffffff', stroke: OL, sw: sz * .085 }); }
  ctx.restore();
}
// vuruş halkası + ışınlar. u: vuruştan beri geçen sn, o.d ömrü, o.yas basıklık (1 daire, .3 yerde yatan halka)
function vurHalka(x, y, r, u, o = {}) {
  const D = o.d || .34; if (u < 0 || u > D) return; const k = u / D, e = eo(k), cc = o.col || '#ffe9c0'; ctx.save(); ctx.translate(x, y); ctx.scale(1, o.yas ?? .5); ctx.lineCap = 'round'; ctx.strokeStyle = rgba(cc, .85 * (1 - k)); ctx.lineWidth = (o.w || 22) * (1 - k) + 1; ctx.beginPath(); ctx.arc(0, 0, r * (.35 + .85 * e), 0, TAU); ctx.stroke();
  const n = o.n ?? 16; for (let i = 0; i < n; i++) { const a = (i + hash(i + x) * .7) / n * TAU, r0 = r * (.42 + .75 * e) * (.9 + .3 * hash(i + 3)), L = r * (.20 + .30 * hash(i + 7)) * (1 - k); ctx.lineWidth = (4 + 7 * hash(i + 9)) * (1 - k * .6); ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); ctx.lineTo(Math.cos(a) * (r0 + L), Math.sin(a) * (r0 + L)); ctx.stroke(); }
  ctx.restore();
}
// konusma balonu: (x,y) balon merkezi, (tx,ty) kuyruk ucu. s satir dizisi olabilir.
function balon(s, x, y, tx, ty, k, o = {}) {
  if (k <= 0) return; const L = Array.isArray(s) ? s : [s], sz = o.size || 48;
  ctx.save(); ctx.globalAlpha = clamp(k * 4) * (o.a ?? 1); const q = lerp(.4, 1, eback(k)); ctx.translate(tx, ty); ctx.scale(q, q); ctx.translate(-tx, -ty);
  ctx.font = `900 ${sz}px Round`; const w = Math.max(...L.map(l => ctx.measureText(l).width)) + sz * 1.5, h = L.length * sz * 1.12 + sz * .95, r = Math.min(h / 2, sz * .95);
  const ang = Math.atan2(ty - y, tx - x), bx = x + Math.cos(ang) * w * .18, by = y + Math.sin(ang) * h * .2, n = [-Math.sin(ang), Math.cos(ang)], tw = sz * .42;
  const kuyruk = () => { ctx.beginPath(); ctx.moveTo(bx + n[0] * tw, by + n[1] * tw); ctx.lineTo(tx, ty); ctx.lineTo(bx - n[0] * tw, by - n[1] * tw); ctx.closePath(); }, kutu = P_rr(x - w / 2, y - h / 2, w, h, r);
  const col = o.col || '#fffdf7'; ctx.lineJoin = 'round'; ctx.strokeStyle = OL; ctx.lineWidth = 9 * LWK;
  kutu(); ctx.stroke(); kuyruk(); ctx.stroke(); ctx.fillStyle = col; kutu(); ctx.fill(); kuyruk(); ctx.fill();
  L.forEach((l, i) => txt(l, x, y + (i - (L.length - 1) / 2) * sz * 1.12 + sz * .05, { font: `900 ${sz}px Round`, fill: o.ink || OL }));
  ctx.restore();
}
// ── carpma, toz, hiz ────────────────────────────────────────────────────────────────────────
// sari patlama yildizi (vurus ani). k 0…1 omru
function patla(x, y, r, k, col = '#ffe48a') {
  if (k <= 0 || k >= 1) return; const s = r * (k < .25 ? eo(k / .25) : 1 + (k - .25) * .15), P = [];
  for (let i = 0; i < 24; i++) { const rr = i % 2 ? s * .56 : s * (.86 + .28 * hash(i + r)); const a = i / 24 * TAU + .1; P.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); }
  ctx.save(); ctx.globalAlpha = 1 - ss(.6, 1, k); ink(P_poly(P), col, { lw: 4 }); ctx.restore();
}
// yerden kalkan toz toplari (cizgili yuvarlaklar). k 0…1
function toz(x, y, r, k, o = {}) {
  if (k <= 0 || k >= 1) return; const n = o.n || 6; ctx.save(); ctx.globalAlpha = (1 - k) * (o.a ?? .9);
  for (let i = 0; i < n; i++) { const d = (i - (n - 1) / 2) / n * 2, px = x + d * r * (.5 + eo(k)), py = y - Math.abs(Math.sin(i * 2.3)) * r * .3 * eo(k) - r * .06, rr = r * (.13 + .1 * hash(i + 2)) * (.6 + .6 * eo(k));
    ink(P_ell(px, py, rr, rr), o.col || '#e6d3ae', { lw: 2.6, col: rgba(OL, .55) }); }
  ctx.restore();
}
// hiz cizgileri: (x,y)'den geriye dogru n cizgi. yon −1 sola uzar, +1 saga
function hizCizgi(x, y, len, h, n = 4, yon = -1, a = .85) {
  ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = `rgba(255,255,255,${a})`;
  for (let i = 0; i < n; i++) { const yy = y + (i / (n - 1) - .5) * h, l = len * (.55 + .45 * hash(i + n)); ctx.lineWidth = 5 * LWK; ctx.beginPath(); ctx.moveTo(x + yon * hash(i * 3) * 20, yy); ctx.lineTo(x + yon * l, yy); ctx.stroke(); }
  ctx.restore();
}
// parlama (4 kollu yildiz, celik/kask parlamasi). k 0…1
function parilti(x, y, r, k, col = '#ffffff') {
  if (k <= 0 || k >= 1) return; const s = r * Math.sin(Math.PI * k), P = []; for (let i = 0; i < 8; i++) { const rr = i % 2 ? s * .2 : s, a = i / 8 * TAU + k * .5; P.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); }
  ctx.fillStyle = col; poly(P); ctx.fill(); glow(x, y, s * 1.6, col, .35);
}
// Selcuklu bordur bandi: sekiz kollu yildizlar + kucuk elmaslar
function bordur(x0, x1, y, h, o = {}) {
  const col = o.col || PAL.kizil, mot = o.mot || '#f1dfb6', step = h * 1.5;
  ctx.fillStyle = col; ctx.fillRect(x0, y, x1 - x0, h); ctx.save(); ctx.beginPath(); ctx.rect(x0, y, x1 - x0, h); ctx.clip();
  const yildiz = (cx, cy, r) => { const P = []; for (let i = 0; i < 16; i++) { const rr = i % 2 ? r * .74 : r, a = i / 16 * TAU; P.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } poly(P); };
  for (let x = x0 + step / 2, i = 0; x < x1 + step; x += step, i++) {
    ctx.fillStyle = mot; yildiz(x, y + h / 2, h * .33); ctx.fill(); ctx.fillStyle = o.ic || PAL.turkuaz; yildiz(x, y + h / 2, h * .19); ctx.fill();
    ctx.fillStyle = mot; const cx = x + step / 2, r = h * .13; poly([[cx - r, y + h / 2], [cx, y + h / 2 - r * 1.7], [cx + r, y + h / 2], [cx, y + h / 2 + r * 1.7]]); ctx.fill();
  }
  ctx.fillStyle = mot; ctx.fillRect(x0, y + h * .07, x1 - x0, h * .045); ctx.fillRect(x0, y + h * .885, x1 - x0, h * .045); ctx.restore();
  ctx.strokeStyle = OL; ctx.lineWidth = LW * LWK; for (const yy of [y, y + h]) { ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke(); }
}
