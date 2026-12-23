// 2D effect cards (Canvas2D through the toon Pen), each tied to a word (cartoon-3d-short §4 Efekt): sweat drop / tear,
// glint, heart, the phone's back, camera flash, the fortune-teller dream card, dust cloud, calendar leaf, bird, the
// hand gripping a phone, bulb smoke.
import { Pen, INK, bodyFront, Outfit, Expr } from "./toon";
import { FONT } from "./tex";

type G = CanvasRenderingContext2D;
const rr = (g: G, x: number, y: number, w: number, h: number, r: number) => {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
};

/** big cartoon sweat drop on a 160 x 220 canvas */
export const fxSweat = (p: Pen) => {
  const g = p.g;
  g.beginPath(); g.moveTo(80, 12); g.bezierCurveTo(118, 80, 150, 120, 140, 160); g.arc(80, 156, 60, 0.07, Math.PI - 0.07); g.bezierCurveTo(10, 120, 42, 80, 80, 12); g.closePath();
  g.fillStyle = "#8fd0ff"; g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke();
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(58, 150, 12, 22, -0.4, 0, 7); g.fill();
};

/** little sparkle star (glint) on a 200 x 200 canvas */
export const fxGlint = (p: Pen) => {
  const g = p.g;
  g.fillStyle = "#fff6c8"; g.strokeStyle = INK; g.lineWidth = 8; g.lineJoin = "round";
  g.beginPath();
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, r = i % 2 ? 26 : 90; g.lineTo(100 + Math.cos(a) * r, 100 + Math.sin(a) * r); }
  g.closePath(); g.fill(); g.stroke();
};
/** incoming message bubble (grey, tail down-left) with one short word, on a 520 x 300 canvas */
/** head-turn whip marks: three curved strokes, on a 300 x 300 canvas; t 0..1 fades them */
/** little heart (the couple), on a 200 x 200 canvas */
export const fxHeart = (p: Pen) => {
  const g = p.g;
  g.beginPath(); g.moveTo(100, 170); g.bezierCurveTo(20, 110, 20, 40, 70, 40); g.bezierCurveTo(90, 40, 100, 55, 100, 70); g.bezierCurveTo(100, 55, 110, 40, 130, 40); g.bezierCurveTo(180, 40, 180, 110, 100, 170); g.closePath();
  g.fillStyle = "#f2607a"; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke();
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(68, 72, 10, 14, -0.5, 0, 7); g.fill();
};
/** a phone seen from the back, held up by its edge (the screen faces `side`: canvas -1 left / 1 right), on a
 *  240 x 480 canvas: dark body, camera module, the screen's glow spilling past its edge, fingers on the far edge */
export const fxPhoneBack = (p: Pen, side: number) => {
  const g = p.g, s = side >= 0 ? 1 : -1;
  const glow = g.createRadialGradient(120 + s * 110, 230, 10, 120 + s * 110, 230, 150);
  glow.addColorStop(0, "rgba(200,232,255,0.85)"); glow.addColorStop(1, "rgba(200,232,255,0)");
  g.fillStyle = glow; g.fillRect(0, 0, 240, 480);
  rr(g, 46, 40, 148, 400, 34); g.fillStyle = "#3a3d4c"; g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.stroke();
  g.strokeStyle = "#cfe8ff"; g.lineWidth = 9; g.beginPath(); g.moveTo(120 + s * 66, 80); g.lineTo(120 + s * 66, 400); g.stroke();
  rr(g, 120 - s * 50 - 30, 66, 62, 92, 18); g.fillStyle = "#24262f"; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
  for (const y of [92, 132]) { g.fillStyle = "#7084b0"; g.beginPath(); g.arc(120 - s * 50 + 1, y, 13, 0, 7); g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); }
  g.fillStyle = INK; for (const y of [250, 300, 350]) { g.beginPath(); g.ellipse(120 - s * 78, y, 20, 17, 0, 0, 7); g.fill(); }
  g.beginPath(); g.ellipse(120 - s * 60, 420, 34, 30, 0, 0, 7); g.fill();
};
/** big cartoon "?" (white fill, ink outline) on a 200 x 280 canvas */
/** music note in a colour, with a thick ink outline, on a 240 x 260 canvas */
/** a phone seen from the front, screen = an image (Selin's rooftop photo / the map), held by its edges, on a
 *  300 x 560 canvas */
/** camera-flash burst: white core + soft rays (additive), on a 512 x 512 canvas; t 0..1 */
export const fxFlash = (p: Pen, t: number) => {
  const g = p.g, a = 1 - t;
  const gr = g.createRadialGradient(256, 256, 0, 256, 256, 256); gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(0.25, `rgba(255,250,235,${0.8 * a})`); gr.addColorStop(1, "rgba(255,240,220,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = `rgba(255,255,255,${0.9 * a})`; g.lineCap = "round";
  for (let i = 0; i < 8; i++) { const ang = (i / 8) * Math.PI * 2 + 0.2; g.lineWidth = i % 2 ? 8 : 14; g.beginPath(); g.moveTo(256 + Math.cos(ang) * 70, 256 + Math.sin(ang) * 70); g.lineTo(256 + Math.cos(ang) * (150 + 90 * t), 256 + Math.sin(ang) * (150 + 90 * t)); g.stroke(); }
};

/** the HESAP folder as a flying card (the table prop's own painted face + an ink rim) */
// ---------------- ----------------
/** the fortune-teller dream card (thought cloud, 900 x 900): Selin in a turban behind a glowing crystal ball, a FALCI
 *  ribbon; k = pop scale 0..1 is applied by the card size, `glow` pulses the ball */
export const fxDream = (p: Pen, who: Outfit, expr: Expr, glow: number) => {
  const g = p.g;
  // the cloud: overlapping circles, ink rim, then a soft violet inside
  const blobs: [number, number, number][] = [[450, 420, 330], [230, 360, 170], [670, 360, 170], [300, 230, 150], [600, 230, 150], [450, 170, 160], [250, 560, 150], [650, 560, 150], [450, 640, 170]];
  g.save(); g.lineWidth = 26 * p.inkK; g.strokeStyle = INK;
  for (const [x, y, r] of blobs) { g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
  for (const [x, y, r] of blobs) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = "#f6f0ff"; g.fill(); }
  const inner = g.createRadialGradient(450, 430, 40, 450, 430, 380); inner.addColorStop(0, "#e8dcff"); inner.addColorStop(1, "#c8b4f0");
  g.beginPath(); g.arc(450, 430, 300, 0, 7); g.fillStyle = inner; g.fill();
  for (let i = 0; i < 14; i++) { const a = i * 0.45, r = 230 + (i % 3) * 30; g.fillStyle = "#fff6c8"; g.beginPath(); g.arc(450 + Math.cos(a) * r, 430 + Math.sin(a) * r * 0.8, 6 + (i % 2) * 4, 0, 7); g.fill(); }
  // trail bubbles toward the bottom-left
  for (const [x, y, r] of [[170, 780, 46], [100, 850, 28], [52, 890, 14]] as const) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = "#f6f0ff"; g.fill(); g.lineWidth = 10 * p.inkK; g.stroke(); }
  g.restore();
  // Selin in the turban (her body card, scaled into the cloud)
  g.save(); g.translate(450 - 0.62 * 300, 60); g.scale(0.62, 0.62);
  bodyFront(p, who, { mode: "stand", expr, prop: "hold", side: 1, k: 0.6, facing: 0, light: -2.2, seed: 2 });
  g.restore();
  // the crystal ball on its stand, glowing
  const bx = 450, by = 610;
  const halo = g.createRadialGradient(bx, by, 10, bx, by, 170); halo.addColorStop(0, `rgba(190,240,255,${0.5 + 0.3 * glow})`); halo.addColorStop(1, "rgba(190,240,255,0)");
  g.fillStyle = halo; g.beginPath(); g.arc(bx, by, 170, 0, 7); g.fill();
  g.fillStyle = "#c8a050"; g.beginPath(); g.moveTo(bx - 80, by + 120); g.lineTo(bx + 80, by + 120); g.lineTo(bx + 50, by + 70); g.lineTo(bx - 50, by + 70); g.closePath(); g.fill(); g.lineWidth = 9 * p.inkK; g.strokeStyle = INK; g.stroke();
  const ball = g.createRadialGradient(bx - 30, by - 40, 10, bx, by, 100); ball.addColorStop(0, "#ffffff"); ball.addColorStop(0.35, "#bfe8ff"); ball.addColorStop(1, "#6a8ad8");
  g.fillStyle = ball; g.beginPath(); g.arc(bx, by, 96, 0, 7); g.fill(); g.stroke();
  g.fillStyle = "rgba(255,255,255,0.8)"; g.beginPath(); g.ellipse(bx - 36, by - 40, 22, 14, -0.6, 0, 7); g.fill();
  for (let i = 0; i < 3; i++) { g.fillStyle = "#fff6c8"; const a = glow * 6 + i * 2.1; g.beginPath(); g.arc(bx + Math.cos(a) * 46, by + Math.sin(a) * 30, 7, 0, 7); g.fill(); }
  // the FALCI ribbon
  g.save(); g.translate(450, 800); g.rotate(-0.04);
  g.fillStyle = "#d8423a"; g.beginPath(); g.moveTo(-230, -50); g.lineTo(230, -50); g.lineTo(200, 0); g.lineTo(230, 50); g.lineTo(-230, 50); g.lineTo(-200, 0); g.closePath(); g.fill(); g.lineWidth = 10 * p.inkK; g.strokeStyle = INK; g.stroke();
  g.font = `900 78px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#fff3dc"; g.fillText("FALCI", 0, 6);
  g.restore();
};
/** dust cloud (toz bulutu) bursting out, on a 700 x 500 canvas; u 0..1 */
export const fxDust = (p: Pen, u: number) => {
  const g = p.g, a = 1 - u * u;
  const puffs: [number, number, number][] = [[350, 260, 120], [200, 290, 95], [500, 290, 95], [270, 180, 90], [430, 180, 90], [350, 340, 100], [120, 330, 60], [580, 330, 60], [350, 110, 70]];
  for (const [x, y, r] of puffs) {
    const dx = (x - 350) * (0.25 + 0.9 * u), dy = (y - 260) * (0.25 + 0.9 * u) - 30 * u, rr = r * (0.5 + 0.7 * u);
    g.fillStyle = `rgba(80,60,90,${(0.9 * a).toFixed(3)})`; g.beginPath(); g.arc(350 + dx, 262 + dy, rr + 9, 0, 7); g.fill();
    g.fillStyle = `rgba(236,226,214,${a.toFixed(3)})`; g.beginPath(); g.arc(350 + dx, 260 + dy, rr, 0, 7); g.fill();
    g.fillStyle = `rgba(255,255,255,${(0.6 * a).toFixed(3)})`; g.beginPath(); g.arc(350 + dx - rr * 0.3, 260 + dy - rr * 0.3, rr * 0.35, 0, 7); g.fill();
  }
  for (let i = 0; i < 10; i++) { const ang = i * 0.63, r = 120 + 200 * u; g.fillStyle = `rgba(255,246,200,${a.toFixed(3)})`; g.beginPath(); g.arc(350 + Math.cos(ang) * r, 260 + Math.sin(ang) * r * 0.7, 8 * (1 - u) + 3, 0, 7); g.fill(); }
};
/** a torn-off calendar leaf (paper with the red top band + a day number), on a 260 x 320 canvas */
export const fxLeaf = (p: Pen, num: string) => {
  const g = p.g;
  g.fillStyle = "#fbf8f0"; g.fillRect(10, 10, 240, 300);
  g.fillStyle = "#d8423a"; g.fillRect(10, 10, 240, 64);
  g.beginPath(); g.moveTo(10, 10); for (let x = 10; x <= 250; x += 20) g.lineTo(x, 10 + ((x / 20) % 2) * 8); g.lineTo(250, 10); g.fillStyle = "#fbf8f0"; g.fill();
  g.font = `900 150px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#2a2a36"; g.fillText(num, 130, 196);
  g.lineWidth = 6 * p.inkK; g.strokeStyle = INK; g.strokeRect(10, 10, 240, 300);
};
/** a small bird in flight (wing phase 0..1), on a 200 x 120 canvas */
export const fxBird = (p: Pen, ph: number) => {
  const g = p.g, w = Math.sin(ph * Math.PI * 2);
  g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = "#2a2430"; g.lineWidth = 12;
  g.beginPath(); g.moveTo(20, 60 - 40 * w); g.quadraticCurveTo(60, 40 - 20 * w, 100, 64); g.quadraticCurveTo(140, 40 - 20 * w, 180, 60 - 40 * w); g.stroke();
  g.fillStyle = "#2a2430"; g.beginPath(); g.ellipse(100, 66, 16, 10, 0, 0, 7); g.fill();
};
/** a hand gripping a phone from below (palm + fingers round the left edge + thumb on the right), 400 x 300; the
 *  phone card sits behind it */
export const fxGrip = (p: Pen, skin = "#fff3e8", sleeve = "#ead9bf") => {
  const g = p.g;
  g.lineWidth = 10 * p.inkK; g.strokeStyle = INK; g.lineJoin = "round";
  g.fillStyle = sleeve; g.beginPath(); g.moveTo(130, 300); g.lineTo(150, 210); g.lineTo(270, 210); g.lineTo(290, 300); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = skin; g.beginPath(); g.ellipse(210, 170, 95, 70, 0, 0, 7); g.fill(); g.stroke();
  for (let i = 0; i < 3; i++) { g.beginPath(); g.ellipse(70, 70 + i * 46, 34, 22, -0.2, 0, 7); g.fillStyle = skin; g.fill(); g.stroke(); }
  g.beginPath(); g.ellipse(340, 90, 26, 42, 0.35, 0, 7); g.fillStyle = skin; g.fill(); g.stroke();
};
/** a puff of grey smoke (a bulb blowing), 300 x 300; u 0..1 */
export const fxSmoke = (p: Pen, u: number) => {
  const g = p.g, a = 0.8 * (1 - u);
  for (let i = 0; i < 5; i++) { const y = 220 - u * 120 - i * 26, x = 150 + Math.sin(i * 1.7 + u * 3) * 24, r = 26 + i * 8 + u * 30; g.fillStyle = `rgba(120,116,130,${a.toFixed(3)})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  if (u < 0.3) for (let i = 0; i < 6; i++) { const ang = i * 1.05; g.strokeStyle = `rgba(255,236,170,${(1 - u / 0.3).toFixed(3)})`; g.lineWidth = 8; g.beginPath(); g.moveTo(150 + Math.cos(ang) * 30, 230 + Math.sin(ang) * 30); g.lineTo(150 + Math.cos(ang) * 80, 230 + Math.sin(ang) * 80); g.stroke(); }
};

// ---------------- ----------------
export type PlaceKind = "kahve" | "gunbatimi" | "teras";
/** a brandless saved-place card (a painted mini photo + a 1-2 word label), on a 360 x 440 canvas */
export const fxPlaceCard = (p: Pen, kind: PlaceKind) => {
  const g = p.g;
  rr(g, 14, 14, 332, 412, 34); g.fillStyle = "#fffaf2"; g.fill(); g.lineWidth = 12 * p.inkK; g.strokeStyle = INK; g.stroke();
  g.save(); rr(g, 34, 34, 292, 270, 22); g.clip();
  if (kind === "kahve") {
    const gr = g.createLinearGradient(0, 34, 0, 304); gr.addColorStop(0, "#f6d8b0"); gr.addColorStop(1, "#d89a68"); g.fillStyle = gr; g.fillRect(34, 34, 292, 270);
    g.fillStyle = "#fbf6ec"; g.beginPath(); g.ellipse(180, 250, 110, 34, 0, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 7 * p.inkK; g.stroke();
    g.fillStyle = "#ffffff"; g.beginPath(); g.moveTo(110, 140); g.lineTo(250, 140); g.lineTo(232, 245); g.lineTo(128, 245); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.arc(258, 180, 26, -1.3, 1.3); g.stroke();
    g.fillStyle = "#7a4a2a"; g.beginPath(); g.ellipse(180, 142, 68, 14, 0, 0, 7); g.fill();
    g.strokeStyle = "#fbe8d0"; g.lineWidth = 5; g.beginPath(); g.moveTo(160, 142); g.quadraticCurveTo(180, 128, 200, 142); g.stroke();
    g.strokeStyle = "rgba(255,255,255,0.85)"; g.lineWidth = 7; for (const x of [150, 180, 210]) { g.beginPath(); g.moveTo(x, 118); g.quadraticCurveTo(x + 16, 92, x, 64); g.stroke(); }
  } else if (kind === "gunbatimi") {
    const gr = g.createLinearGradient(0, 34, 0, 230); gr.addColorStop(0, "#7a5ac8"); gr.addColorStop(0.5, "#f08a6a"); gr.addColorStop(1, "#ffd27a"); g.fillStyle = gr; g.fillRect(34, 34, 292, 200);
    g.fillStyle = "#ffe8a0"; g.beginPath(); g.arc(180, 226, 52, Math.PI, 0); g.fill();
    g.fillStyle = "#3a5a9a"; g.fillRect(34, 226, 292, 80);
    g.strokeStyle = "#ffd27a"; g.lineWidth = 6; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(140 + i * 6, 244 + i * 16); g.lineTo(220 - i * 6, 244 + i * 16); g.stroke(); }
    g.fillStyle = "#2a2440"; g.fillRect(250, 120, 10, 110); for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(255 + Math.cos(k) * 30, 118 + Math.sin(k) * 8, 34, 8, k, 0, 7); g.fill(); }
  } else {
    g.fillStyle = "#24204a"; g.fillRect(34, 34, 292, 270);
    for (let i = 0; i < 30; i++) { g.fillStyle = "rgba(255,250,235,0.7)"; g.fillRect(40 + ((i * 97) % 280), 40 + ((i * 53) % 90), 3, 3); }
    g.strokeStyle = "#1a1418"; g.lineWidth = 3; g.beginPath(); g.moveTo(34, 90); g.quadraticCurveTo(180, 170, 326, 90); g.stroke();
    for (let i = 1; i < 9; i++) { const t = i / 9, x = 34 + 292 * t, y = 90 + 4 * 40 * t * (1 - t) * 2 + 8; g.fillStyle = "#ffd890"; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); const hg = g.createRadialGradient(x, y, 2, x, y, 30); hg.addColorStop(0, "rgba(255,210,140,0.6)"); hg.addColorStop(1, "rgba(255,210,140,0)"); g.fillStyle = hg; g.fillRect(x - 30, y - 30, 60, 60); }
    g.fillStyle = "#c8945a"; g.fillRect(90, 230, 180, 16); g.fillRect(170, 246, 14, 58);
    g.fillStyle = "#fbf6ec"; g.fillRect(130, 206, 26, 26); g.fillRect(206, 206, 26, 26);
  }
  g.restore();
  g.lineWidth = 8 * p.inkK; g.strokeStyle = INK; rr(g, 34, 34, 292, 270, 22); g.stroke();
  const label = kind === "kahve" ? "KAHVE" : kind === "gunbatimi" ? "GÜN BATIMI" : "TERAS";
  g.font = `900 ${label.length > 6 ? 48 : 60}px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#241726"; g.fillText(label, 180, 362);
  // the saved bookmark in the corner
  g.fillStyle = "#f2607a"; g.beginPath(); g.moveTo(276, 14); g.lineTo(316, 14); g.lineTo(316, 74); g.lineTo(296, 58); g.lineTo(276, 74); g.closePath(); g.fill(); g.lineWidth = 6 * p.inkK; g.strokeStyle = INK; g.stroke();
};
/** a round green "match" badge with a white check, on a 200 x 200 canvas */
export const fxCheck = (p: Pen) => {
  const g = p.g;
  g.fillStyle = "#3ac87a"; g.beginPath(); g.arc(100, 100, 82, 0, 7); g.fill(); g.lineWidth = 12 * p.inkK; g.strokeStyle = INK; g.stroke();
  g.strokeStyle = "#ffffff"; g.lineWidth = 22; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); g.moveTo(58, 104); g.lineTo(88, 134); g.lineTo(144, 72); g.stroke();
};

// ---------------- ----------------
/** Deniz's suitcase standing on its wheels (pull handle up), stickers: ERASMUS + a luggage tag "6 AY", 300 x 420 */
export const fxSuitcase = (p: Pen) => {
  const g = p.g, k = p.inkK;
  g.lineJoin = "round"; g.lineCap = "round";
  g.strokeStyle = INK; g.lineWidth = 9 * k;
  for (const x of [118, 182]) { g.beginPath(); g.moveTo(x, 120); g.lineTo(x, 22); g.stroke(); }
  g.fillStyle = "#3a3a46"; g.fillRect(108, 14, 84, 20); g.strokeRect(108, 14, 84, 20);
  rr(g, 40, 110, 220, 270, 30); g.fillStyle = "#2f7a8a"; g.fill(); g.lineWidth = 11 * k; g.stroke();
  g.strokeStyle = "rgba(0,0,0,0.25)"; g.lineWidth = 6; for (const x of [100, 150, 200]) { g.beginPath(); g.moveTo(x, 125); g.lineTo(x, 365); g.stroke(); }
  for (const x of [80, 220]) { g.fillStyle = INK; g.beginPath(); g.arc(x, 392, 17, 0, 7); g.fill(); }
  // the ERASMUS sticker (yellow stars ring on blue, white word) + a yellow tram sticker
  g.save(); g.translate(132, 196); g.rotate(-0.08);
  rr(g, -92, -36, 184, 72, 14); g.fillStyle = "#1f4fa8"; g.fill(); g.lineWidth = 6 * k; g.strokeStyle = INK; g.stroke();
  g.font = `900 40px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#ffffff"; g.fillText("ERASMUS", 0, 3);
  g.restore();
  g.save(); g.translate(96, 318); g.rotate(0.12); rr(g, -38, -24, 76, 48, 10); g.fillStyle = "#f2c21e"; g.fill(); g.lineWidth = 5 * k; g.strokeStyle = INK; g.stroke();
  g.fillStyle = "#cfe8ff"; for (let i = 0; i < 3; i++) g.fillRect(-28 + i * 20, -14, 14, 12); g.restore();
  // the luggage tag on a string from the handle: 6 AY
  g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.moveTo(182, 110); g.quadraticCurveTo(250, 200, 232, 262); g.stroke();
  g.save(); g.translate(226, 300); g.rotate(0.12);
  rr(g, -40, -36, 80, 74, 10); g.fillStyle = "#fff4dc"; g.fill(); g.lineWidth = 6 * k; g.strokeStyle = INK; g.stroke();
  g.font = `900 34px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#c8343a"; g.fillText("6 AY", 0, 4);
  g.restore();
};
/** the dream cloud over Deniz: a golden croissant on a little plate + the price tag 1 €, 900 x 760; k = gentle glow */
export const fxCroissantDream = (p: Pen, k: number) => {
  const g = p.g;
  const blobs: [number, number, number][] = [[450, 340, 270], [240, 300, 160], [660, 300, 160], [320, 170, 140], [580, 170, 140], [450, 130, 140], [270, 460, 130], [630, 460, 130], [450, 500, 150]];
  g.save(); g.lineWidth = 24 * p.inkK; g.strokeStyle = INK;
  for (const [x, y, r] of blobs) { g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
  for (const [x, y, r] of blobs) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = "#fffaf0"; g.fill(); }
  const inner = g.createRadialGradient(450, 340, 30, 450, 340, 320); inner.addColorStop(0, "#fff2c8"); inner.addColorStop(1, "#ffd8a0");
  g.beginPath(); g.arc(450, 340, 250, 0, 7); g.fillStyle = inner; g.fill();
  for (const [x, y, r] of [[200, 650, 40], [140, 712, 24], [100, 746, 12]] as const) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = "#fffaf0"; g.fill(); g.lineWidth = 9 * p.inkK; g.stroke(); }
  g.restore();
  // the plate + the croissant (crescent of puffy segments)
  g.lineJoin = "round"; g.strokeStyle = INK;
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(430, 430, 200, 46, 0, 0, 7); g.fill(); g.lineWidth = 9 * p.inkK; g.stroke();
  const seg: [number, number, number][] = [[260, 380, 46], [320, 345, 62], [400, 330, 74], [480, 335, 68], [550, 360, 56], [600, 392, 42]];
  for (const [x, y, r] of seg) { g.beginPath(); g.ellipse(x, y, r * 0.85, r, 0, 0, 7); g.fillStyle = "#d8862e"; g.fill(); g.lineWidth = 9 * p.inkK; g.stroke(); }
  for (const [x, y, r] of seg) { g.fillStyle = "rgba(255,226,150,0.85)"; g.beginPath(); g.ellipse(x - r * 0.25, y - r * 0.4, r * 0.32, r * 0.18, -0.4, 0, 7); g.fill(); }
  // sparkle + the price tag
  for (let i = 0; i < 4; i++) { const a = i * 1.6 + k * 2, x = 450 + Math.cos(a) * 200, y = 260 + Math.sin(a) * 110; g.fillStyle = "#fff6c8"; g.beginPath(); g.arc(x, y, 9 + 3 * Math.sin(k * 6 + i), 0, 7); g.fill(); }
  g.save(); g.translate(640, 210); g.rotate(0.16);
  g.beginPath(); g.moveTo(-70, -48); g.lineTo(60, -48); g.lineTo(100, 0); g.lineTo(60, 48); g.lineTo(-70, 48); g.closePath();
  g.fillStyle = "#c8343a"; g.fill(); g.lineWidth = 10 * p.inkK; g.stroke();
  g.fillStyle = "#fff4dc"; g.beginPath(); g.arc(70, 0, 9, 0, 7); g.fill();
  g.font = `900 64px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#ffffff"; g.fillText("1 €", -8, 4);
  g.restore();
};
/** the photo of the little red bar (a printed snapshot: red cubby wall, disco ball), 420 x 500 */
export const fxBarPhoto = (p: Pen) => {
  const g = p.g;
  g.save(); g.shadowColor = "rgba(0,0,0,0.25)"; g.shadowBlur = 18; g.shadowOffsetY = 8;
  rr(g, 16, 16, 388, 468, 12); g.fillStyle = "#fffaf2"; g.fill(); g.restore();
  g.lineWidth = 10 * p.inkK; g.strokeStyle = INK; rr(g, 16, 16, 388, 468, 12); g.stroke();
  g.save(); rr(g, 40, 40, 340, 360, 6); g.clip();
  g.fillStyle = "#2a0810"; g.fillRect(40, 40, 340, 360);
  for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) {
    const x = 46 + i * 56, y = 150 + j * 44, gr = g.createRadialGradient(x + 25, y + 18, 3, x + 25, y + 20, 34);
    gr.addColorStop(0, "#ff7060"); gr.addColorStop(1, "#b8101a"); g.fillStyle = gr; g.fillRect(x, y, 50, 38);
    g.fillStyle = "#3a0608"; if ((i + j) % 3 === 0) { g.fillRect(x + 18, y + 10, 10, 28); g.fillRect(x + 21, y + 2, 4, 10); } else if ((i + j) % 3 === 1) g.fillRect(x + 8, y + 22, 34, 16);
  }
  g.fillStyle = "#4a1018"; g.fillRect(40, 40, 340, 100);
  g.strokeStyle = "#1a0a0e"; g.lineWidth = 3; g.beginPath(); g.moveTo(210, 40); g.lineTo(210, 70); g.stroke();
  const db = g.createRadialGradient(198, 92, 4, 210, 104, 36); db.addColorStop(0, "#ffffff"); db.addColorStop(0.5, "#c8c8d8"); db.addColorStop(1, "#5a5a70"); g.fillStyle = db; g.beginPath(); g.arc(210, 104, 34, 0, 7); g.fill();
  g.strokeStyle = "rgba(40,40,60,0.6)"; g.lineWidth = 2; for (let k = -2; k <= 2; k++) { g.beginPath(); g.moveTo(176, 104 + k * 12); g.lineTo(244, 104 + k * 12); g.stroke(); g.beginPath(); g.moveTo(210 + k * 12, 70); g.lineTo(210 + k * 12, 138); g.stroke(); }
  for (let k = 0; k < 18; k++) { g.fillStyle = "rgba(255,240,240,0.85)"; g.beginPath(); g.arc(50 + ((k * 73) % 320), 50 + ((k * 41) % 330), 3, 0, 7); g.fill(); }
  g.restore();
  g.lineWidth = 6 * p.inkK; g.strokeStyle = INK; rr(g, 40, 40, 340, 360, 6); g.stroke();
};
/** the handwritten note card (unbranded): "Altı ay geç kaldım", written up to `u` (0..1), a pen stroke at
 *  the writing tip; 760 x 380 */
export const fxNote = (p: Pen, u: number) => {
  const g = p.g, W2 = 760, H2 = 380;
  g.save(); g.shadowColor = "rgba(0,0,0,0.22)"; g.shadowBlur = 16; g.shadowOffsetY = 8;
  rr(g, 14, 14, W2 - 28, H2 - 28, 26); g.fillStyle = "#fffdf6"; g.fill(); g.restore();
  g.lineWidth = 10 * p.inkK; g.strokeStyle = INK; rr(g, 14, 14, W2 - 28, H2 - 28, 26); g.stroke();
  g.strokeStyle = "rgba(120,150,200,0.35)"; g.lineWidth = 3; for (const y of [150, 250]) { g.beginPath(); g.moveTo(50, y + 30); g.lineTo(W2 - 50, y + 30); g.stroke(); }
  const lines = ["Altı ay", "geç kaldım"], total = lines.join("").length;
  let shown = Math.round(total * Math.max(0, Math.min(1, u)));
  g.font = `700 92px "${FONT.hand}"`; g.textBaseline = "middle"; g.textAlign = "left"; g.fillStyle = "#1e2a5a";
  let tip: [number, number] | null = null;
  lines.forEach((ln, i) => {
    const n = Math.min(ln.length, shown); shown -= n;
    const part = ln.slice(0, n), x0 = 60, y = 150 + i * 100;
    if (n > 0) { g.fillText(part, x0, y); tip = [x0 + g.measureText(part).width, y]; }
  });
  if (u > 0.98) { g.strokeStyle = "#e8344a"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.moveTo(560, 290); g.quadraticCurveTo(620, 320, 690, 282); g.stroke(); }
  if (tip && u < 1) { const [tx, ty] = tip as [number, number]; g.save(); g.translate(tx + 6, ty + 10); g.rotate(-0.7); g.fillStyle = "#2a2a36"; g.fillRect(-6, -70, 12, 70); g.fillStyle = "#e8b04a"; g.beginPath(); g.moveTo(-6, 0); g.lineTo(6, 0); g.lineTo(0, 14); g.closePath(); g.fill(); g.restore(); }
};

// ---------------- ----------------
/** Can's camouflage duffel lying on the floor (side view: a fat barrel, end caps, a strap loop) + a paper luggage tag on
 *  a string reading "6 AY"; 420 x 300 */
export const fxDuffel = (p: Pen, tag = true) => {
  const g = p.g, k = p.inkK;
  g.lineJoin = "round"; g.lineCap = "round";
  // strap loop over the top
  g.strokeStyle = INK; g.lineWidth = 16 * k; g.beginPath(); g.moveTo(110, 150); g.bezierCurveTo(130, 40, 290, 40, 310, 150); g.stroke();
  g.strokeStyle = "#5a5a3a"; g.lineWidth = 9; g.beginPath(); g.moveTo(110, 150); g.bezierCurveTo(130, 40, 290, 40, 310, 150); g.stroke();
  // the barrel
  rr(g, 30, 120, 360, 150, 70); g.fillStyle = "#7a7a4a"; g.fill();
  g.save(); rr(g, 30, 120, 360, 150, 70); g.clip();
  const bl: [number, number, number, string][] = [[80, 160, 34, "#4a5230"], [160, 220, 40, "#8a7a4a"], [250, 150, 30, "#3a3424"], [320, 230, 36, "#5a6a3a"], [200, 140, 26, "#4a5230"], [110, 240, 28, "#3a3424"], [290, 200, 24, "#8a7a4a"], [360, 150, 22, "#4a5230"]];
  for (const [x, y, r, c] of bl) { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, r * 1.3, r * 0.8, 0.4, 0, 7); g.fill(); }
  const sh = g.createLinearGradient(0, 120, 0, 270); sh.addColorStop(0, "rgba(255,255,230,0.18)"); sh.addColorStop(0.55, "rgba(0,0,0,0)"); sh.addColorStop(1, "rgba(20,20,10,0.35)"); g.fillStyle = sh; g.fillRect(30, 120, 360, 150);
  g.restore();
  g.strokeStyle = INK; g.lineWidth = 11 * k; rr(g, 30, 120, 360, 150, 70); g.stroke();
  for (const x of [72, 348]) { g.lineWidth = 7 * k; g.beginPath(); g.ellipse(x, 195, 16, 60, 0, 0, 7); g.stroke(); }
  g.strokeStyle = "#2a2a1e"; g.lineWidth = 5; g.beginPath(); g.moveTo(95, 150); g.lineTo(325, 150); g.stroke();
  if (!tag) return;
  // the luggage tag: 6 AY
  g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.moveTo(300, 120); g.quadraticCurveTo(330, 100, 340, 90); g.stroke();
  g.save(); g.translate(352, 58); g.rotate(0.14);
  rr(g, -46, -40, 92, 80, 10); g.fillStyle = "#fff4dc"; g.fill(); g.lineWidth = 6 * k; g.strokeStyle = INK; g.stroke();
  g.fillStyle = "#c8a060"; g.beginPath(); g.arc(0, -28, 6, 0, 7); g.fill();
  g.font = `900 38px "${FONT.sans}"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#c8343a"; g.fillText("6 AY", 0, 8);
  g.restore();
};
/** the photo Can takes on the seafront at sunset (a printed snapshot: orange sky, low sun, the sea, a ferry, the far
 *  shore), 420 x 500 */
export const fxSunsetPhoto = (p: Pen) => {
  const g = p.g;
  g.save(); g.shadowColor = "rgba(0,0,0,0.25)"; g.shadowBlur = 18; g.shadowOffsetY = 8;
  rr(g, 16, 16, 388, 468, 12); g.fillStyle = "#fffaf2"; g.fill(); g.restore();
  g.lineWidth = 10 * p.inkK; g.strokeStyle = INK; rr(g, 16, 16, 388, 468, 12); g.stroke();
  g.save(); rr(g, 40, 40, 340, 360, 6); g.clip();
  const sky = g.createLinearGradient(0, 40, 0, 270); sky.addColorStop(0, "#6a5ab8"); sky.addColorStop(0.45, "#f0806a"); sky.addColorStop(1, "#ffd27a"); g.fillStyle = sky; g.fillRect(40, 40, 340, 240);
  const sun = g.createRadialGradient(250, 246, 6, 250, 246, 80); sun.addColorStop(0, "#fff8d8"); sun.addColorStop(0.35, "#ffe08a"); sun.addColorStop(1, "rgba(255,200,120,0)"); g.fillStyle = sun; g.fillRect(150, 150, 220, 160);
  g.fillStyle = "#fff6d8"; g.beginPath(); g.arc(250, 262, 26, Math.PI, 0); g.fill();
  g.fillStyle = "#7a5a8a"; g.beginPath(); g.moveTo(40, 270); for (let x = 40; x <= 380; x += 20) g.lineTo(x, 262 - 10 * Math.sin(x * 0.03) - 6 * Math.sin(x * 0.11)); g.lineTo(380, 280); g.lineTo(40, 280); g.fill();
  const sea = g.createLinearGradient(0, 278, 0, 400); sea.addColorStop(0, "#e88a6a"); sea.addColorStop(1, "#3a4a8a"); g.fillStyle = sea; g.fillRect(40, 278, 340, 122);
  for (let i = 0; i < 9; i++) { g.fillStyle = "rgba(255,236,170,0.75)"; g.fillRect(250 - 30 + (i % 3) * 14 - i * 2, 290 + i * 11, 40 - i * 3, 3); }
  g.fillStyle = "#f4f1ea"; g.fillRect(96, 300, 70, 14); g.fillRect(110, 290, 40, 10); g.fillStyle = "#d8423a"; g.fillRect(124, 280, 8, 12);
  g.restore();
  g.lineWidth = 6 * p.inkK; g.strokeStyle = INK; rr(g, 40, 40, 340, 360, 6); g.stroke();
};
