// canvases: every sign Turkish, 1-4 words, Montserrat for capitals (İ/Ş/Ğ), the hand font for chalk / marker.
// Lisbon: blue-white azulejo facade tiles, the tiled LİZBON street plaque, the tram's MERKEZ destination board.
// İstanbul: the blue MODA CD. street plate, the simit cart's SİMİT 20 ₺ sign, the cafe's PAZAR calendar + chalkboard.
// The little red bar: the red-lit cubby wall. Cached per key (pure drawings); each World wraps them in its own textures.
import { paint, FONT } from "./tex";
import { rr, txt } from "./tex_vg";

type G = CanvasRenderingContext2D;
const U = (r: () => number, a: number, b: number) => a + (b - a) * r();
const grain = (g: G, r: () => number, w: number, h: number, n: number, a = 0.06) => {
  for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? `rgba(255,250,235,${a})` : `rgba(60,40,40,${a})`; g.fillRect(r() * w, r() * h, U(r, 2, 8), U(r, 2, 8)); }
};

/** a 4 x 4 block of azulejo tiles (repeats): white glaze, a cobalt (or teal) quatrefoil per tile, corner quarter-motifs
 *  that join into rosettes across tiles, slight per-tile glaze variation and grout lines */
export const azulejoTex = (col: string) => paint(`er_azul_${col}`, 512, 512, (g, r, w, h) => {
  const n = 4, s = w / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const x = i * s, y = j * s, cx = x + s / 2, cy = y + s / 2;
    g.fillStyle = `rgb(${244 + Math.round(r() * 8)},${244 + Math.round(r() * 8)},${236 + Math.round(r() * 12)})`; g.fillRect(x, y, s, s);
    g.fillStyle = col;
    for (let k = 0; k < 4; k++) { const a = (k * Math.PI) / 2; g.beginPath(); g.ellipse(cx + Math.cos(a) * s * 0.17, cy + Math.sin(a) * s * 0.17, s * 0.16, s * 0.08, a, 0, 7); g.fill(); }
    g.beginPath(); g.arc(cx, cy, s * 0.07, 0, 7); g.fillStyle = "#e8b030"; g.fill();
    g.fillStyle = col;
    for (const [qx, qy] of [[x, y], [x + s, y], [x + s, y + s], [x, y + s]]) { g.beginPath(); g.arc(qx, qy, s * 0.2, 0, 7); g.fill(); }
    g.strokeStyle = col; g.lineWidth = 3;
    g.beginPath(); g.arc(cx, cy, s * 0.36, 0, 7); g.stroke();
    g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(x + 4, y + 4, s * 0.35, 5);
  }
  g.strokeStyle = "rgba(120,110,100,0.55)"; g.lineWidth = 3;
  for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, h); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); }
  grain(g, r, w, h, 140, 0.04);
});
/** the tiled LİZBON street plaque (azulejo panel: white with a blue border + blue capitals) */
export const lisPlaqueTex = () => paint("er_lisplaque", 900, 360, (g, r, w, h) => {
  g.fillStyle = "#f6f4ec"; g.fillRect(0, 0, w, h);
  g.strokeStyle = "#1f4fa8"; g.lineWidth = 26; g.strokeRect(20, 20, w - 40, h - 40);
  g.lineWidth = 6; g.strokeRect(52, 52, w - 104, h - 104);
  for (const [x, y] of [[20, 20], [w - 20, 20], [w - 20, h - 20], [20, h - 20]]) { g.fillStyle = "#1f4fa8"; g.beginPath(); g.arc(x, y, 30, 0, 7); g.fill(); }
  txt(g, "LİZBON", w / 2, h / 2 + 8, 160, "#1f4fa8", { spacing: 10 });
  g.strokeStyle = "rgba(120,110,100,0.4)"; g.lineWidth = 3; for (let i = 1; i < 5; i++) { g.beginPath(); g.moveTo((i * w) / 5, 0); g.lineTo((i * w) / 5, h); g.stroke(); }
  g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke();
  grain(g, r, w, h, 120, 0.04);
});
/** the tram's destination board (lit): MERKEZ */
export const tramBoardTex = () => paint("er_trambd", 600, 160, (g, r, w, h) => {
  g.fillStyle = "#14141c"; g.fillRect(0, 0, w, h);
  txt(g, "MERKEZ", w / 2, h / 2 + 4, 104, "#ffcf5a", { spacing: 8 });
  void r;
});
/** the blue İstanbul street-name plate: MODA CD. (white capitals on enamel blue, a thin white rim) */
export const plateTex = () => paint("er_plate", 760, 220, (g, r, w, h) => {
  rr(g, 6, 6, w - 12, h - 12, 22); g.fillStyle = "#1f56b0"; g.fill();
  rr(g, 22, 22, w - 44, h - 44, 14); g.lineWidth = 8; g.strokeStyle = "#f4f6fa"; g.stroke();
  txt(g, "MODA CD.", w / 2, h / 2 + 6, 112, "#f4f6fa", { spacing: 6 });
  grain(g, r, w, h, 60, 0.04);
});
/** the simit cart's front sign: SİMİT 20 ₺ (red on cream, a painted simit ring) */
export const simitSignTex = () => paint("er_simitsign", 900, 360, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 26); g.fillStyle = "#fff4dc"; g.fill(); g.lineWidth = 14; g.strokeStyle = "#c8282e"; g.stroke();
  txt(g, "SİMİT", 330, 128, 132, "#c8282e", { spacing: 4 });
  txt(g, "20 ₺", 330, 262, 132, "#1d1420");
  g.lineWidth = 46; g.strokeStyle = "#1d1420"; g.beginPath(); g.ellipse(720, h / 2, 100, 92, 0, 0, 7); g.stroke();
  g.lineWidth = 34; g.strokeStyle = "#c87a32"; g.stroke();
  g.fillStyle = "#fff0c8"; for (let i = 0; i < 26; i++) { const a = i * 0.24; g.beginPath(); g.ellipse(720 + Math.cos(a) * 100, h / 2 + Math.sin(a) * 92, 5, 3, a, 0, 7); g.fill(); }
  grain(g, r, w, h, 90, 0.04);
});
/** the cafe's wall calendar: KASIM, one big day page PAZAR (the day after the Saturday) */
export const pazarCalTex = () => paint("er_pazar", 560, 700, (g, r, w, h) => {
  g.fillStyle = "#fbf8f0"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#c8343a"; g.fillRect(0, 0, w, 170);
  for (let i = 0; i < 5; i++) { g.fillStyle = "#3a3440"; g.beginPath(); g.arc(80 + i * 100, 26, 12, 0, 7); g.fill(); }
  txt(g, "KASIM", w / 2, 104, 92, "#fff1dc", { spacing: 6 });
  txt(g, "16", w / 2, 360, 250, "#2a2a36");
  txt(g, "PAZAR", w / 2, 575, 110, "#c8343a", { spacing: 4 });
  grain(g, r, w, h, 120, 0.03);
  g.strokeStyle = "rgba(60,40,40,0.3)"; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4);
});
/** the A-frame chalkboard: GÜNÜN KAHVESİ + FİLTRE KAHVE (no day name: it stands there every day) */
export const boardChalkTex = () => paint("er_chalk", 600, 800, (g, r, w, h) => {
  g.fillStyle = "#8a5a36"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#26302e"; g.fillRect(34, 34, w - 68, h - 68); grain(g, r, w, h, 700, 0.045);
  txt(g, "GÜNÜN", w / 2, 170, 110, "#f4f0e6", { font: FONT.hand, weight: 700 });
  txt(g, "KAHVESİ", w / 2, 300, 120, "#ffe7a8", { font: FONT.hand, weight: 700, maxW: w - 110 });
  g.strokeStyle = "#f2c060"; g.lineWidth = 6; g.beginPath(); g.moveTo(150, 375); g.quadraticCurveTo(300, 395, 450, 372); g.stroke();
  txt(g, "FİLTRE KAHVE", w / 2, 500, 76, "#f4f0e6", { font: FONT.hand, weight: 700, maxW: w - 110 });
  g.strokeStyle = "#f4f0e6"; g.lineWidth = 7; g.lineJoin = "round";
  g.beginPath(); g.moveTo(240, 600); g.lineTo(360, 600); g.lineTo(345, 690); g.lineTo(255, 690); g.closePath(); g.stroke();
  g.beginPath(); g.arc(372, 634, 22, -1.3, 1.3); g.stroke();
});
/** the little red bar's cubby wall (repeat tile, 1 x 1 cell): dark lacquered frame, a red-lit back, a bottle / a
 *  stack of glasses / a small object silhouetted in each cell (variant by key) */
export const cubbyTex = (v: number) => paint(`er_cubby_${v}`, 256, 256, (g, r, w, h) => {
  // warm amber-lit cubbies in a dark violet frame (the room is violet-blue, the shelves are the warm practicals)
  g.fillStyle = "#1a0c22"; g.fillRect(0, 0, w, h);
  const m = 20, gr = g.createRadialGradient(w / 2, h * 0.42, 10, w / 2, h / 2, w * 0.62);
  gr.addColorStop(0, "#ffe2a0"); gr.addColorStop(0.5, "#f0a040"); gr.addColorStop(1, "#7a3414");
  g.fillStyle = gr; g.fillRect(m, m, w - 2 * m, h - 2 * m);
  g.fillStyle = "rgba(255,240,200,0.25)"; g.fillRect(m, m, w - 2 * m, 10);
  g.fillStyle = "#2a1208";
  if (v % 4 === 0) { g.fillRect(96, 110, 34, 120); g.fillRect(105, 70, 16, 44); g.fillRect(140, 150, 30, 80); g.beginPath(); g.arc(155, 150, 15, Math.PI, 0); g.fill(); }
  else if (v % 4 === 1) { for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(70 + k * 44, 236); g.lineTo(78 + k * 44, 170); g.lineTo(104 + k * 44, 170); g.lineTo(112 + k * 44, 236); g.fill(); } }
  else if (v % 4 === 2) { g.beginPath(); g.ellipse(128, 200, 60, 36, 0, Math.PI, 0); g.fill(); g.fillRect(90, 196, 76, 40); }
  else { for (let k = 0; k < 5; k++) g.fillRect(60 + k * 28, 120 + (k % 2) * 16, 20, 116 - (k % 2) * 16); }
  g.strokeStyle = "#120818"; g.lineWidth = 6; g.strokeRect(m, m, w - 2 * m, h - 2 * m);
  grain(g, r, w, h, 50, 0.04);
});

// ---------------- ----------------
/** the A4 paper taped to the old cafe's shutter: KAPANDI in black marker, two strips of tape, a fold, a few drips */
export const kapandiTex = () => paint("ad_kapandi", 600, 800, (g, r, w, h) => {
  g.fillStyle = "#fbf8f0"; g.fillRect(0, 0, w, h);
  g.fillStyle = "rgba(0,0,0,0.05)"; g.fillRect(0, h * 0.5 - 3, w, 6);
  grain(g, r, w, h, 120, 0.03);
  txt(g, "KAPANDI", w / 2, 330, 136, "#141218", { maxW: w - 70, spacing: 2 });
  g.strokeStyle = "#141218"; g.lineWidth = 10; g.lineCap = "round"; g.beginPath(); g.moveTo(90, 420); g.quadraticCurveTo(300, 440, 510, 414); g.stroke();
  txt(g, "teşekkürler", w / 2, 560, 70, "#2a2a36", { font: FONT.hand, weight: 700 });
  for (const [x, y, a] of [[90, 40, -0.5], [510, 40, 0.5]] as const) { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = "rgba(235,225,190,0.85)"; g.fillRect(-70, -22, 140, 44); g.restore(); }
});
/** the telefoncu's A-frame: KILIF 150 ₺ (red on yellow) with a painted phone case */
export const kilifSignTex = () => paint("ad_kilif", 600, 800, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 24); g.fillStyle = "#ffd23a"; g.fill(); g.lineWidth = 14; g.strokeStyle = "#c8282e"; g.stroke();
  txt(g, "KILIF", w / 2, 170, 150, "#c8282e", { spacing: 4 });
  txt(g, "150 ₺", w / 2, 340, 150, "#1d1420");
  rr(g, 210, 450, 180, 290, 34); g.fillStyle = "#6ad0f0"; g.fill(); g.lineWidth = 10; g.strokeStyle = "#1d1420"; g.stroke();
  rr(g, 236, 474, 70, 70, 18); g.fillStyle = "#1d1420"; g.fill();
  g.fillStyle = "#ff6aa8"; for (const [x, y] of [[320, 600], [270, 650], [340, 690]] as const) { g.beginPath(); g.arc(x, y, 18, 0, 7); g.fill(); }
  grain(g, r, w, h, 120, 0.04);
});
/** the rooftop's wooden sign board: TERAS */
export const terasSignTex = () => paint("ad_teras", 900, 300, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 30); g.fillStyle = "#f4ead8"; g.fill(); g.lineWidth = 14; g.strokeStyle = "#5a3a2a"; g.stroke();
  txt(g, "TERAS", w / 2, h / 2 + 8, 170, "#c8553a", { spacing: 14 });
  grain(g, r, w, h, 120, 0.04);
});
/** the music bar's chalkboard: CANLI MÜZİK + bu akşam + a little guitar */
export const canliTex = () => paint("ad_canli", 600, 800, (g, r, w, h) => {
  g.fillStyle = "#8a5a36"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#26302e"; g.fillRect(34, 34, w - 68, h - 68); grain(g, r, w, h, 700, 0.045);
  txt(g, "CANLI", w / 2, 170, 130, "#ffe7a8", { maxW: w - 110, spacing: 6 });
  txt(g, "MÜZİK", w / 2, 320, 130, "#ffe7a8", { maxW: w - 110, spacing: 6 });
  txt(g, "bu akşam", w / 2, 450, 84, "#f4f0e6", { font: FONT.hand, weight: 700 });
  g.strokeStyle = "#f4f0e6"; g.lineWidth = 8; g.lineJoin = "round"; g.lineCap = "round";
  g.beginPath(); g.ellipse(270, 640, 56, 48, 0, 0, 7); g.stroke(); g.beginPath(); g.ellipse(320, 598, 40, 34, 0, 0, 7); g.stroke();
  g.beginPath(); g.moveTo(330, 590); g.lineTo(450, 500); g.stroke(); g.beginPath(); g.arc(285, 625, 12, 0, 7); g.stroke();
});
/** the seafront's blue street sign: MODA SAHİL */
export const sahilSignTex = () => paint("ad_sahil", 900, 260, (g, r, w, h) => {
  rr(g, 6, 6, w - 12, h - 12, 22); g.fillStyle = "#1f56b0"; g.fill();
  rr(g, 22, 22, w - 44, h - 44, 14); g.lineWidth = 8; g.strokeStyle = "#f4f6fa"; g.stroke();
  txt(g, "MODA SAHİL", w / 2, h / 2 + 6, 112, "#f4f6fa", { spacing: 6, maxW: w - 90 });
  grain(g, r, w, h, 60, 0.04);
});
