// canvases: every sign/label is Turkish, 1-4 words, Montserrat for capitals (İ/Ş/Ğ), the hand font only for
// lower-case neon / marker. KAFE board, YENİ AÇILDI banner, tear-off calendars (1 AY ÖNCE / 1 AY SONRA / day pages),
// the SELİN cup label, SIRA BURADA plate, the short-video phone screen (1,2M hearts), shop boards + window displays,
// building window interiors (curtains / blinds / plants), weathering overlays, the cafe's menu board, prints, tiles.
// Cached per key (pure drawings); each World wraps them in its own textures.
import { paint, FONT, mixHex, shadeHex } from "./tex";

type G = CanvasRenderingContext2D;
export const rr = (g: G, x: number, y: number, w: number, h: number, rad: number) => {
  g.beginPath(); g.moveTo(x + rad, y); g.arcTo(x + w, y, x + w, y + h, rad); g.arcTo(x + w, y + h, x, y + h, rad);
  g.arcTo(x, y + h, x, y, rad); g.arcTo(x, y, x + w, y, rad); g.closePath();
};
export const txt = (g: G, s: string, x: number, y: number, size: number, col: string, o: { font?: string; weight?: number; align?: CanvasTextAlign; stroke?: string; sw?: number; rot?: number; spacing?: number; maxW?: number } = {}) => {
  g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
  g.font = `${o.weight ?? 900} ${size}px "${o.font ?? FONT.sans}"`; g.textAlign = o.align ?? "center"; g.textBaseline = "middle";
  if (o.spacing) (g as unknown as { letterSpacing: string }).letterSpacing = `${o.spacing}px`;
  if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) g.scale(o.maxW / m, 1); }
  if (o.stroke) { g.lineWidth = o.sw ?? size * 0.12; g.strokeStyle = o.stroke; g.lineJoin = "round"; g.strokeText(s, 0, 0); }
  g.fillStyle = col; g.fillText(s, 0, 0);
  g.restore();
};
const U = (r: () => number, a: number, b: number) => a + (b - a) * r();
const INK = "#1d1420";
const grain = (g: G, r: () => number, w: number, h: number, n: number, a = 0.06) => {
  for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? `rgba(255,250,235,${a})` : `rgba(60,40,40,${a})`; g.fillRect(r() * w, r() * h, U(r, 2, 8), U(r, 2, 8)); }
};

// ---------------- the cafe ----------------
export const KAFE_BG = "#2f5a4a", KAFE_FG = "#fff1dc", KAFE_ACC = "#e8a04a";
/** the KAFE fascia board (cup icon + KAFE), cream on deep green, brass edge */
export const kafeSignTex = () => paint("vg_kafe", 1400, 300, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 26); g.fillStyle = KAFE_BG; g.fill(); g.lineWidth = 14; g.strokeStyle = "#c8a050"; g.stroke();
  grain(g, r, w, h, 300, 0.05);
  // cup icon
  const cx = 330, cy = 156;
  g.fillStyle = KAFE_FG; g.beginPath(); g.moveTo(cx - 70, cy - 46); g.lineTo(cx + 70, cy - 46); g.lineTo(cx + 54, cy + 64); g.lineTo(cx - 54, cy + 64); g.closePath(); g.fill();
  g.lineWidth = 16; g.strokeStyle = KAFE_FG; g.beginPath(); g.arc(cx + 78, cy + 2, 28, -1.4, 1.4); g.stroke();
  g.strokeStyle = KAFE_ACC; g.lineWidth = 10; g.lineCap = "round";
  for (const dx of [-30, 0, 30]) { g.beginPath(); g.moveTo(cx + dx, cy - 66); g.quadraticCurveTo(cx + dx + 16, cy - 92, cx + dx, cy - 118); g.stroke(); }
  txt(g, "KAFE", 820, 160, 190, KAFE_FG, { spacing: 18 });
});
/** the opening banner (cloth, red with cream letters, eyelets, flag bunting edge) */
export const yeniTex = () => paint("vg_yeni", 1600, 360, (g, r, w, h) => {
  g.fillStyle = "#d8423a"; g.fillRect(0, 0, w, h);
  grain(g, r, w, h, 500, 0.05);
  g.strokeStyle = "rgba(255,240,220,0.9)"; g.lineWidth = 8; g.setLineDash([26, 16]); g.strokeRect(24, 24, w - 48, h - 48); g.setLineDash([]);
  for (const x of [40, w - 40]) for (const y of [40, h - 40]) { g.fillStyle = "#c8c8d0"; g.beginPath(); g.arc(x, y, 14, 0, 7); g.fill(); g.fillStyle = "#3a2a2a"; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); }
  txt(g, "YENİ AÇILDI", w / 2, h / 2 + 8, 190, "#fff3dc", { maxW: w - 140, stroke: "#8a1e1e", sw: 10 });
});
/** a tear-off wall calendar page: red top band with the rings, then the text (1-3 lines) */
export const calTex = (lines: string[], small = "") => paint(`vg_cal_${lines.join("_")}_${small}`, 520, 640, (g, r, w, h) => {
  g.fillStyle = "#fbf8f0"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#d8423a"; g.fillRect(0, 0, w, 150);
  for (let i = 0; i < 6; i++) { g.fillStyle = "#3a3440"; g.beginPath(); g.arc(70 + i * 76, 30, 13, 0, 7); g.fill(); }
  txt(g, small || "TAKVİM", w / 2, 98, 52, "#fff3dc", { maxW: w - 60 });
  const size = lines.length === 1 ? (lines[0].length <= 3 ? 300 : 150) : 128;
  lines.forEach((ln, i) => txt(g, ln, w / 2, 150 + (h - 150) / 2 + (i - (lines.length - 1) / 2) * size * 1.05, size, lines.length === 1 && lines[0].length <= 3 ? "#2a2a36" : "#d8423a", { maxW: w - 50 }));
  g.strokeStyle = "rgba(60,40,40,0.25)"; g.lineWidth = 3; g.strokeRect(1, 1, w - 2, h - 2);
  grain(g, r, w, h, 120, 0.035);
});
/** the paper cup label with the name being written: k letters of SELİN drawn so far (+ the current stroke part) */
export const cupLabelTex = (k: number) => paint(`vg_cup_${k.toFixed(2)}`, 512, 300, (g, r, w, h) => {
  g.fillStyle = "#fbf6ec"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#c8945a"; g.fillRect(0, h - 60, w, 60);           // kraft sleeve
  g.fillStyle = KAFE_BG; g.fillRect(0, 0, w, 26);
  const name = "SELİN", n = Math.floor(k), part = k - n;
  g.save(); g.beginPath(); g.rect(0, 0, 120 + (n + part) * 64, h); g.clip();
  txt(g, name, 256, 132, 120, "#1e1e2a", { font: FONT.sans, weight: 800, rot: -0.06 });
  g.restore();
  if (k >= 5) { g.strokeStyle = "#d8423a"; g.lineWidth = 7; g.beginPath(); g.moveTo(440, 120); g.bezierCurveTo(470, 90, 500, 120, 470, 150); g.bezierCurveTo(450, 170, 440, 150, 440, 120); g.stroke(); }
  void r;
});
/** the SIRA BURADA plate on the cone (arrow down) */
export const siraTex = () => paint("vg_sira", 600, 360, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 30); g.fillStyle = "#ffd23a"; g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.stroke();
  txt(g, "SIRA", w / 2, 108, 110, INK); txt(g, "BURADA", w / 2, 222, 100, INK, { maxW: w - 60 });
  g.fillStyle = INK; g.beginPath(); g.moveTo(w / 2 - 40, 284); g.lineTo(w / 2 + 40, 284); g.lineTo(w / 2, 334); g.closePath(); g.fill();
  void r;
});
/** "AÇIK" door sign */
export const acikTex = () => paint("vg_acik", 360, 200, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 20); g.fillStyle = "#fbf6ec"; g.fill(); g.lineWidth = 8; g.strokeStyle = KAFE_BG; g.stroke();
  txt(g, "AÇIK", w / 2, h / 2 + 4, 100, KAFE_BG); void r;
});
/** the chalk menu board behind the counter */
export const menuTex = () => paint("vg_menu", 1100, 620, (g, r, w, h) => {
  g.fillStyle = "#23302c"; g.fillRect(0, 0, w, h); grain(g, r, w, h, 900, 0.04);
  g.strokeStyle = "#8a6a3a"; g.lineWidth = 26; g.strokeRect(13, 13, w - 26, h - 26);
  txt(g, "MENÜ", w / 2, 92, 84, "#fff1dc", { spacing: 10 });
  const items: [string, string][] = [["FİLTRE KAHVE", "95"], ["ESPRESSO", "85"], ["LATTE", "120"], ["FLAT WHITE", "125"], ["MATCHA", "140"], ["KURABİYE", "70"]];
  items.forEach(([a, b], i) => { const x = i < 3 ? 80 : 590, y = 200 + (i % 3) * 120; txt(g, a, x, y, 50, "#f4ead8", { align: "left", weight: 800, maxW: 330 }); txt(g, b, x + 430, y, 50, "#f2c060", { align: "right", weight: 800 }); });
  for (let i = 0; i < 6; i++) { g.strokeStyle = "rgba(255,255,255,0.25)"; g.lineWidth = 3; g.beginPath(); g.arc(U(r, 80, w - 80), U(r, 560, 590), 14, 0, 7); g.stroke(); }
});
/** framed prints for the cafe walls */
export const printTex = (k: number) => paint(`vg_print_${k}`, 300, 400, (g, r, w, h) => {
  const bgs = ["#f2d8b8", "#cfe0d8", "#f4c8b8", "#d8d0ec", "#fbe8b0"]; g.fillStyle = bgs[k % bgs.length]; g.fillRect(0, 0, w, h);
  if (k % 3 === 0) { g.fillStyle = "#e8604a"; g.beginPath(); g.arc(w / 2, h * 0.45, 90, 0, 7); g.fill(); g.fillStyle = "#2f5a4a"; g.fillRect(0, h * 0.62, w, h * 0.38); }
  else if (k % 3 === 1) { for (let i = 0; i < 5; i++) { g.fillStyle = ["#2f5a4a", "#e8a04a", "#d8423a", "#4a6ab0", "#fff"][i]; g.beginPath(); g.ellipse(U(r, 60, 240), U(r, 80, 320), U(r, 30, 70), U(r, 30, 70), r() * 3, 0, 7); g.fill(); } }
  else { g.strokeStyle = "#3a2a2a"; g.lineWidth = 10; g.beginPath(); g.moveTo(80, 300); g.quadraticCurveTo(150, 60, 220, 300); g.stroke(); g.fillStyle = "#c8945a"; g.fillRect(110, 250, 80, 80); }
  g.strokeStyle = "#fbf6ec"; g.lineWidth = 26; g.strokeRect(0, 0, w, h);
});
/** cement tiles (the cafe's wainscot / counter front) */
export const tileTex = () => paint("vg_tiles", 512, 512, (g, r, w, h) => {
  const s = 128;
  for (let y = 0; y < h; y += s) for (let x = 0; x < w; x += s) {
    g.fillStyle = "#f0e6d4"; g.fillRect(x, y, s, s);
    g.fillStyle = "#2f5a4a"; g.beginPath(); g.moveTo(x + s / 2, y + 10); g.lineTo(x + s - 10, y + s / 2); g.lineTo(x + s / 2, y + s - 10); g.lineTo(x + 10, y + s / 2); g.closePath(); g.fill();
    g.fillStyle = "#e8a04a"; g.beginPath(); g.arc(x + s / 2, y + s / 2, 16, 0, 7); g.fill();
    for (const [cx, cy] of [[x, y], [x + s, y], [x, y + s], [x + s, y + s]]) { g.fillStyle = "#d8b890"; g.beginPath(); g.arc(cx, cy, 22, 0, 7); g.fill(); }
    g.strokeStyle = "rgba(60,40,30,0.35)"; g.lineWidth = 2; g.strokeRect(x, y, s, s);
  }
  grain(g, r, w, h, 300, 0.05);
});
/** glass lettering on the shop window (reads correctly from the street; mirrored from inside, as on a real window) */
export const glassLetteringTex = () => paint("vg_glass", 1200, 300, (g, r, w, h) => {
  g.clearRect(0, 0, w, h);
  txt(g, "FİLTRE KAHVE", w / 2, 120, 118, "rgba(255,246,228,0.92)", { maxW: w - 80 });
  txt(g, "KAHVE · TATLI", w / 2, 236, 64, "rgba(232,160,74,0.95)", { maxW: w - 200 });
  void r;
});

// ---------------- the short-video phone screen (T5) ----------------
/** a brandless vertical short-video player: the KAFE front with a crowd, the right-hand icons, the heart counter */
export const shortScreenTex = (count: string, pulse: number) => paint(`vg_short_${count}_${pulse}`, 540, 1120, (g, r, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#9ad0f5"); gr.addColorStop(0.55, "#f4dcc0"); gr.addColorStop(1, "#c89870"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  // the facade + awning + KAFE board
  g.fillStyle = "#e9d2b0"; g.fillRect(30, 250, 480, 620);
  g.fillStyle = KAFE_BG; g.fillRect(60, 300, 420, 90); txt(g, "KAFE", 270, 346, 70, KAFE_FG, { spacing: 8 });
  for (let i = 0; i < 7; i++) { g.fillStyle = i % 2 ? "#fbf2e2" : "#c8553a"; g.fillRect(60 + i * 60, 410, 60, 70); }
  g.fillStyle = "#3a4a6a"; g.fillRect(80, 500, 240, 260); g.fillStyle = "#5a3a2a"; g.fillRect(350, 520, 110, 240);
  // the crowd (heads + raised phones)
  const cols = ["#e8604a", "#3a8ad8", "#f2c230", "#5ab070", "#c86aa8", "#2a2a3a", "#f4f1ea"];
  for (let i = 0; i < 22; i++) {
    const x = 20 + (i % 11) * 48 + (i > 10 ? 24 : 0), y = 820 + (i > 10 ? 70 : 0);
    g.fillStyle = cols[i % cols.length]; g.fillRect(x - 20, y + 22, 40, 120);
    g.fillStyle = "#fff3e8"; g.beginPath(); g.arc(x, y, 24, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 3; g.stroke();
    if (i % 3 !== 1) { g.fillStyle = "#24262f"; g.fillRect(x + 12, y - 70, 18, 32); }
  }
  // gradient + UI
  const sh = g.createLinearGradient(0, h * 0.6, 0, h); sh.addColorStop(0, "rgba(0,0,0,0)"); sh.addColorStop(1, "rgba(0,0,0,0.55)"); g.fillStyle = sh; g.fillRect(0, 0, w, h);
  const ix = w - 62;
  const heart = (y: number, s: number, col: string) => { g.save(); g.translate(ix, y); g.scale(s, s); g.fillStyle = col; g.beginPath(); g.moveTo(0, 22); g.bezierCurveTo(-40, -4, -26, -36, 0, -16); g.bezierCurveTo(26, -36, 40, -4, 0, 22); g.fill(); g.restore(); };
  heart(560, 1.6 + 0.3 * pulse, "#ff3a5c");
  txt(g, count, ix - 6, 632, 52, "#ffffff", { weight: 900, stroke: "rgba(0,0,0,0.6)", sw: 8 });
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(ix, 700, 30, 24, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(ix - 14, 718); g.lineTo(ix - 22, 736); g.lineTo(ix - 2, 722); g.fill();
  txt(g, "48B", ix, 752, 28, "#ffffff", { weight: 800 });
  g.beginPath(); g.moveTo(ix - 26, 830); g.lineTo(ix + 26, 810); g.lineTo(ix + 6, 860); g.closePath(); g.fill();
  txt(g, "Paylaş", ix, 884, 22, "#ffffff", { weight: 700 });
  txt(g, "@yenikafe", 30, 960, 32, "#ffffff", { align: "left", weight: 800 });
  txt(g, "bu kafe neden bu kadar güzel", 30, 1004, 26, "#ffffff", { align: "left", weight: 600 });
  g.fillStyle = "rgba(255,255,255,0.4)"; g.fillRect(0, h - 10, w, 10); g.fillStyle = "#ffffff"; g.fillRect(0, h - 10, w * 0.62, 10);
  void r;
});

// ---------------- shops + buildings ----------------
/** a shop fascia board */
export const boardTex = (name: string, bg: string, fg: string) => paint(`vg_board_${name}_${bg}`, 1000, 220, (g, r, w, h) => {
  rr(g, 6, 6, w - 12, h - 12, 18); g.fillStyle = bg; g.fill(); g.lineWidth = 10; g.strokeStyle = shadeHex(bg, 0.6); g.stroke();
  grain(g, r, w, h, 200, 0.05);
  txt(g, name, w / 2, h / 2 + 6, 120, fg, { maxW: w - 80, spacing: 6 });
});
export type Display = "firin" | "cicek" | "kitap" | "manav" | "eczane" | "plak" | "berber" | "terzi" | "kirtasiye" | "dark" | "telefon";
/** what a shop window shows (a painted interior behind the glass), 800 x 520 */
export const displayTex = (kind: Display) => paint(`vg_disp_${kind}`, 800, 520, (g, r, w, h) => {
  const warm = kind === "dark" ? ["#3a3a4a", "#22222e"] : ["#f8e2c0", "#d8b088"];
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, warm[0]); gr.addColorStop(1, warm[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  const shelf = (y: number) => { g.fillStyle = "#7a5232"; g.fillRect(0, y, w, 14); };
  if (kind === "telefon") { // the telefoncu's window: pegboard of colourful phone cases, earphones, a lit counter
    g.fillStyle = "#e8eef4"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#c8d4e0"; for (let y = 20; y < 330; y += 26) for (let x = 14; x < w; x += 26) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); }
    const cols = ["#ff6a8a", "#6ad0f0", "#ffd23a", "#9a7ad8", "#5ab070", "#1d1420", "#f08a50", "#ffffff"];
    for (let row = 0; row < 3; row++) for (let i = 0; i < 9; i++) {
      const x = 30 + i * 86, y = 30 + row * 100, c = cols[(i + row * 3) % cols.length];
      g.fillStyle = "#8a96a4"; g.fillRect(x + 26, y - 8, 6, 12);
      rr(g, x, y, 58, 86, 12); g.fillStyle = c; g.fill(); g.lineWidth = 3; g.strokeStyle = "rgba(20,20,30,0.6)"; g.stroke();
      rr(g, x + 8, y + 8, 18, 18, 5); g.fillStyle = "rgba(20,20,30,0.75)"; g.fill();
    }
    g.fillStyle = "#3a4a5a"; g.fillRect(0, 340, w, 26);
    const ct = g.createLinearGradient(0, 366, 0, h); ct.addColorStop(0, "#f4f8fc"); ct.addColorStop(1, "#b8c4d0"); g.fillStyle = ct; g.fillRect(0, 366, w, h - 366);
    for (let i = 0; i < 6; i++) { const x = 60 + i * 125; rr(g, x, 392, 64, 110, 10); g.fillStyle = "#1d1420"; g.fill(); rr(g, x + 5, 398, 54, 98, 7); g.fillStyle = ["#6ad0f0", "#ff9ab8", "#ffd23a"][i % 3]; g.fill(); }
    g.strokeStyle = "#f4f4f8"; g.lineWidth = 5; for (let i = 0; i < 3; i++) { const x = 700 + i * 0; g.beginPath(); g.moveTo(x - 30 + i * 20, 60); g.bezierCurveTo(x - 60 + i * 20, 160, x + 20 + i * 20, 200, x - 10 + i * 20, 300); g.stroke(); }
  } else if (kind === "firin") { for (const y of [180, 340]) { shelf(y); for (let i = 0; i < 9; i++) { const x = 50 + i * 85; g.fillStyle = i % 2 ? "#c8843e" : "#e0a65a"; g.beginPath(); g.ellipse(x, y - 30, 36, 26, 0, 0, 7); g.fill(); g.strokeStyle = "#8a5a2a"; g.lineWidth = 3; g.stroke(); if (i % 2) { g.fillStyle = "#f8e2c0"; g.beginPath(); g.ellipse(x, y - 30, 12, 8, 0, 0, 7); g.fill(); } } } }
  else if (kind === "cicek") {
    g.fillStyle = "#e8f0e0"; g.fillRect(0, 0, w, h);
    for (const [y, n] of [[250, 7], [470, 8]] as const) { shelf(y); for (let i = 0; i < n; i++) {
      const x = 50 + i * ((w - 100) / (n - 1)), col = ["#e8407a", "#ffd84a", "#ffffff", "#f08a50", "#b06ad8", "#ff9ab8"][(i + y) % 6];
      g.strokeStyle = "#4a8a4a"; g.lineWidth = 4; for (let k = -2; k <= 2; k++) { g.beginPath(); g.moveTo(x, y - 40); g.lineTo(x + k * 12, y - 130 - (k % 2) * 20); g.stroke(); }
      for (let k = -2; k <= 2; k++) { const fx = x + k * 12, fy = y - 135 - (k % 2) * 20; g.fillStyle = col; for (let a = 0; a < 5; a++) { g.beginPath(); g.arc(fx + Math.cos(a * 1.26) * 9, fy + Math.sin(a * 1.26) * 9, 8, 0, 7); g.fill(); } g.fillStyle = "#f2c230"; g.beginPath(); g.arc(fx, fy, 5, 0, 7); g.fill(); }
      g.fillStyle = "#9aa8b4"; g.fillRect(x - 26, y - 46, 52, 46); g.strokeStyle = "#5a6470"; g.lineWidth = 3; g.strokeRect(x - 26, y - 46, 52, 46);
    } }
  }
  else if (kind === "kitap" || kind === "plak") { for (const y of [130, 270, 410]) { shelf(y); let x = 10; while (x < w - 20) { const bw = kind === "plak" ? 60 : U(r, 18, 34), bh = kind === "plak" ? 100 : U(r, 70, 110); g.fillStyle = ["#c8443a", "#3a6ab0", "#e8a04a", "#2f5a4a", "#f4ead8", "#7a3a6a"][Math.floor(r() * 6)]; g.fillRect(x, y - bh, bw - 3, bh); x += bw; } } }
  else if (kind === "manav") { for (let i = 0; i < 8; i++) { const x = 60 + (i % 4) * 190, y = 260 + Math.floor(i / 4) * 170; g.fillStyle = "#a8743a"; g.fillRect(x - 80, y, 160, 70); for (let k = 0; k < 14; k++) { g.fillStyle = ["#e8402e", "#f2c230", "#5ab04a", "#f08a30"][i % 4]; g.beginPath(); g.arc(x - 60 + (k % 7) * 20, y - 6 + Math.floor(k / 7) * 16, 13, 0, 7); g.fill(); } } }
  else if (kind === "eczane") { g.fillStyle = "#f4f8f6"; g.fillRect(0, 0, w, h); for (const y of [150, 300, 450]) { shelf(y); for (let i = 0; i < 16; i++) { g.fillStyle = ["#ffffff", "#9ad0ff", "#f4b8c8", "#c8e8b0"][i % 4]; g.fillRect(16 + i * 49, y - 60, 38, 60); } } g.fillStyle = "#2aa860"; g.fillRect(w / 2 - 22, 30, 44, 110); g.fillRect(w / 2 - 55, 63, 110, 44); }
  else if (kind === "berber") { g.fillStyle = "#e8eef4"; g.fillRect(0, 0, w, h); g.fillStyle = "#cfe0f0"; g.fillRect(80, 80, 240, 260); g.fillRect(480, 80, 240, 260); g.fillStyle = "#3a3a4a"; g.fillRect(140, 330, 120, 160); g.fillRect(540, 330, 120, 160); }
  else if (kind === "terzi" || kind === "kirtasiye") { for (let i = 0; i < 6; i++) { g.fillStyle = ["#c8443a", "#3a6ab0", "#e8a04a", "#2f5a4a", "#f4ead8", "#7a3a6a"][i]; g.fillRect(40 + i * 125, 140, 90, 260); } shelf(400); }
  else { for (let i = 0; i < 40; i++) { g.fillStyle = "rgba(255,255,255,0.04)"; g.fillRect(U(r, 0, w), U(r, 0, h), 40, 40); } }
  // glass sheen
  g.fillStyle = "rgba(255,255,255,0.18)"; g.beginPath(); g.moveTo(w * 0.1, 0); g.lineTo(w * 0.32, 0); g.lineTo(w * 0.12, h); g.lineTo(0, h); g.closePath(); g.fill();
});
/** what an upper-floor window shows from outside: dim room + curtains / blinds / a plant / a lamp, 256 x 320 */
export const winInsideTex = (k: number) => paint(`vg_win_${k}`, 256, 320, (g, r, w, h) => {
  const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#3c4a72"); gr.addColorStop(1, "#22284a"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = "rgba(255,230,190,0.12)"; g.fillRect(0, h * 0.55, w, h * 0.45);
  const kind = k % 5;
  if (kind === 0) { g.fillStyle = "#f2e6d4"; g.fillRect(0, 0, w * 0.3, h); g.fillRect(w * 0.7, 0, w * 0.3, h); g.fillStyle = "rgba(0,0,0,0.12)"; for (let x = 8; x < w * 0.3; x += 18) g.fillRect(x, 0, 5, h); }
  else if (kind === 1) { for (let y = 0; y < h * 0.6; y += 14) { g.fillStyle = "#e8dcc8"; g.fillRect(0, y, w, 9); } }
  else if (kind === 2) { g.fillStyle = "#e88a7a"; g.fillRect(0, 0, w * 0.35, h); g.fillStyle = "#3d6a3a"; g.beginPath(); g.ellipse(w * 0.72, h * 0.78, 40, 50, 0, 0, 7); g.fill(); g.fillStyle = "#b8643a"; g.fillRect(w * 0.64, h * 0.86, 46, 44); }
  else if (kind === 3) { g.fillStyle = "#c9a0e0"; g.fillRect(w * 0.62, 0, w * 0.38, h); g.fillStyle = "#ffd89a"; g.beginPath(); g.arc(w * 0.3, h * 0.35, 22, 0, 7); g.fill(); g.fillStyle = "#4a4a5a"; g.fillRect(w * 0.29, h * 0.38, 4, h * 0.5); }
  else { g.fillStyle = "#f4f0e8"; g.fillRect(0, 0, w, h * 0.22); g.fillStyle = "rgba(0,0,0,0.15)"; g.fillRect(0, h * 0.22, w, 4); }
  // reflection band
  g.fillStyle = "rgba(220,235,255,0.22)"; g.beginPath(); g.moveTo(w * 0.15, 0); g.lineTo(w * 0.45, 0); g.lineTo(w * 0.1, h); g.lineTo(0, h); g.lineTo(0, h * 0.7); g.closePath(); g.fill();
  void r;
});
/** weathering overlay for a facade: grime streaks under the sills and cornices, damp at the base, faint patches;
 *  transparent, multiplied over the plaster (one per facade), 512 x 512 per (w x h) metres */
export const grimeTex = (seed: number) => paint(`vg_grime_${seed}`, 512, 512, (g, r, w, h) => {
  g.clearRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) { const x = r() * w, y = r() * h, len = U(r, 20, 140); const gr = g.createLinearGradient(0, y, 0, y + len); gr.addColorStop(0, "rgba(60,45,50,0.28)"); gr.addColorStop(1, "rgba(60,45,50,0)"); g.fillStyle = gr; g.fillRect(x, y, U(r, 2, 9), len); }
  for (let i = 0; i < 22; i++) { const x = r() * w, y = r() * h, rad = U(r, 20, 70); const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, "rgba(90,70,60,0.16)"); gr.addColorStop(1, "rgba(90,70,60,0)"); g.fillStyle = gr; g.fillRect(x - rad, y - rad, 2 * rad, 2 * rad); }
  const base = g.createLinearGradient(0, h * 0.86, 0, h); base.addColorStop(0, "rgba(50,40,45,0)"); base.addColorStop(1, "rgba(50,40,45,0.42)"); g.fillStyle = base; g.fillRect(0, h * 0.86, w, h * 0.14);
  // a few cracks
  g.strokeStyle = "rgba(50,35,40,0.35)"; g.lineWidth = 1.6;
  for (let i = 0; i < 6; i++) { let x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += U(r, -12, 12); y += U(r, 4, 16); g.lineTo(x, y); } g.stroke(); }
});
/** far-building window atlas cell (2 x 2 variants), 512 x 512: plaster bay with one window each */
export const farWinTex = () => paint("vg_farwin", 512, 512, (g, r, w, h) => {
  const S = 256;
  for (let v = 0; v < 4; v++) {
    const ox = (v % 2) * S, oy = Math.floor(v / 2) * S;
    g.fillStyle = "#ffffff"; g.fillRect(ox, oy, S, S);
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "255,250,240" : "120,100,90"},0.08)`; g.fillRect(ox + r() * S, oy + r() * S, U(r, 6, 30), U(r, 6, 30)); }
    g.fillStyle = "rgba(90,80,90,0.18)"; g.fillRect(ox, oy + S - 18, S, 6);                                   // floor band
    const ww = v === 3 ? 150 : 96, wh = v === 2 ? 120 : 140, x0 = ox + (S - ww) / 2, y0 = oy + 64;
    g.fillStyle = "#f4efe6"; g.fillRect(x0 - 10, y0 - 10, ww + 20, wh + 22);
    const gl = g.createLinearGradient(x0, y0, x0 + ww, y0 + wh); gl.addColorStop(0, "#5a6e9a"); gl.addColorStop(1, "#2a3458"); g.fillStyle = gl; g.fillRect(x0, y0, ww, wh);
    g.fillStyle = "rgba(220,235,255,0.3)"; g.beginPath(); g.moveTo(x0 + ww * 0.2, y0); g.lineTo(x0 + ww * 0.5, y0); g.lineTo(x0 + ww * 0.15, y0 + wh); g.lineTo(x0, y0 + wh); g.closePath(); g.fill();
    g.fillStyle = "#f4efe6"; g.fillRect(x0 + ww / 2 - 4, y0, 8, wh);
    if (v === 1) { g.fillStyle = "#4a8a6a"; g.fillRect(x0 - 34, y0, 26, wh); g.fillRect(x0 + ww + 8, y0, 26, wh); }
    if (v === 2) { g.fillStyle = "#5a4a5a"; g.fillRect(x0 - 20, y0 + wh + 4, ww + 40, 10); for (let k = 0; k < 9; k++) g.fillRect(x0 - 18 + k * ((ww + 36) / 8), y0 + wh - 30, 4, 34); g.fillRect(x0 - 20, y0 + wh - 32, ww + 40, 5); }
    g.fillStyle = "rgba(60,40,50,0.35)"; g.fillRect(x0 - 12, y0 + wh + 10, ww + 24, 6);
  }
});
/** far-building window glow mask (same layout as farWinTex): white = glass */
export const farWinGlowTex = () => paint("vg_farwinE", 512, 512, (g) => {
  const S = 256; g.fillStyle = "#000"; g.fillRect(0, 0, 512, 512);
  for (let v = 0; v < 4; v++) {
    const ox = (v % 2) * S, oy = Math.floor(v / 2) * S, ww = v === 3 ? 150 : 96, wh = v === 2 ? 120 : 140, x0 = ox + (S - ww) / 2, y0 = oy + 64;
    g.fillStyle = "#ffc888"; g.fillRect(x0, y0, ww, wh);
  }
});
export const mixC = mixHex;

// ---------------- ----------------
/** a moving-box label: brown packing tape + a white sticker with the marker word (TAŞINMA / KİTAPLAR / MUTFAK) */
export const boxLabelTex = (word: string) => paint(`ks_box_${word}`, 600, 260, (g, r, w, h) => {
  g.clearRect(0, 0, w, h);
  g.fillStyle = "rgba(196,150,90,0.9)"; g.fillRect(0, 0, w, 54);
  g.save(); g.translate(w / 2, h / 2 + 30); g.rotate(-0.03);
  g.fillStyle = "#fbf8f0"; g.fillRect(-250, -90, 500, 180); g.strokeStyle = "rgba(60,40,40,0.35)"; g.lineWidth = 4; g.strokeRect(-250, -90, 500, 180);
  txt(g, word, 0, 6, 104, "#1e1e2a", { font: FONT.hand, weight: 700, maxW: 460 });
  g.restore(); grain(g, r, w, h, 60, 0.04);
});
/** the A-frame chalkboard by the cafe door: BUGÜN + the day + FİLTRE KAHVE, chalk on slate in a wooden frame */
export const chalkTex = (day: string) => paint(`ks_chalk_${day}`, 600, 800, (g, r, w, h) => {
  g.fillStyle = "#8a5a36"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#26302e"; g.fillRect(34, 34, w - 68, h - 68); grain(g, r, w, h, 700, 0.045);
  for (let i = 0; i < 9; i++) { g.strokeStyle = "rgba(255,255,255,0.06)"; g.lineWidth = 30; g.beginPath(); g.moveTo(U(r, 40, w - 40), U(r, 40, h - 40)); g.lineTo(U(r, 40, w - 40), U(r, 40, h - 40)); g.stroke(); }
  txt(g, "BUGÜN", w / 2, 150, 96, "#f4f0e6", { font: FONT.hand, weight: 700 });
  g.strokeStyle = "#f2c060"; g.lineWidth = 6; g.beginPath(); g.moveTo(150, 215); g.quadraticCurveTo(300, 235, 450, 212); g.stroke();
  txt(g, day, w / 2, 360, day.length > 6 ? 104 : 150, "#ffe7a8", { font: FONT.hand, weight: 700, maxW: w - 110 });
  txt(g, "FİLTRE KAHVE", w / 2, 540, 76, "#f4f0e6", { font: FONT.hand, weight: 700, maxW: w - 110 });
  // a chalk cup + steam
  g.strokeStyle = "#f4f0e6"; g.lineWidth = 7; g.lineJoin = "round";
  g.beginPath(); g.moveTo(240, 630); g.lineTo(360, 630); g.lineTo(345, 720); g.lineTo(255, 720); g.closePath(); g.stroke();
  g.beginPath(); g.arc(372, 664, 22, -1.3, 1.3); g.stroke();
  for (const x of [275, 300, 325]) { g.beginPath(); g.moveTo(x, 615); g.quadraticCurveTo(x + 14, 595, x, 575); g.stroke(); }
});
/** the wall calendar: KASIM, a 5 x 7 grid, one week (10-16) crossed out in red marker */
export const wallCalTex = () => paint("ks_wallcal", 560, 700, (g, r, w, h) => {
  g.fillStyle = "#fbf8f0"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#2f5a4a"; g.fillRect(0, 0, w, 170);
  for (let i = 0; i < 5; i++) { g.fillStyle = "#3a3440"; g.beginPath(); g.arc(80 + i * 100, 26, 12, 0, 7); g.fill(); }
  txt(g, "KASIM", w / 2, 104, 92, "#fff1dc", { spacing: 6 });
  const days = ["P", "S", "Ç", "P", "C", "C", "P"], cw = (w - 40) / 7, y0 = 220;
  days.forEach((d, i) => txt(g, d, 20 + cw * (i + 0.5), y0, 34, "#8a6a5a", { weight: 800 }));
  for (let n = 1; n <= 30; n++) {
    const c = (n + 4) % 7, row = Math.floor((n + 4) / 7), x = 20 + cw * (c + 0.5), y = y0 + 70 + row * 82;
    txt(g, String(n), x, y, 40, "#2a2a36", { weight: 800 });
    if (n >= 10 && n <= 16) { g.strokeStyle = "#d8323a"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.moveTo(x - 26, y - 26); g.lineTo(x + 26, y + 26); g.moveTo(x + 26, y - 26); g.lineTo(x - 26, y + 26); g.stroke(); }
  }
  grain(g, r, w, h, 120, 0.03);
  g.strokeStyle = "rgba(60,40,40,0.3)"; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4);
});
/** a palm frond (pinnate leaflets on a midrib), alpha cut-out, 256 x 1024, the stem at the bottom */
export const frondTex = () => paint("ks_frond", 256, 1024, (g, r, w, h) => {
  g.clearRect(0, 0, w, h);
  for (let i = 0; i < 46; i++) {
    const t = i / 45, y = h - 60 - t * (h - 90), len = (w / 2 - 6) * Math.sin(Math.PI * Math.min(1, 0.15 + t * 0.95)) * (0.85 + 0.15 * r());
    for (const s of [-1, 1]) {
      g.fillStyle = ["#3f8a3e", "#4f9a48", "#5aa84a", "#3a7a3a"][(i + (s > 0 ? 1 : 0)) % 4];
      g.beginPath(); g.moveTo(w / 2, y); g.quadraticCurveTo(w / 2 + s * len * 0.6, y - 30, w / 2 + s * len, y - 46 - 10 * r()); g.quadraticCurveTo(w / 2 + s * len * 0.5, y - 18, w / 2, y + 6); g.closePath(); g.fill();
      g.strokeStyle = "rgba(30,50,30,0.55)"; g.lineWidth = 2; g.stroke();
    }
  }
  g.strokeStyle = "#6a7a3a"; g.lineWidth = 9; g.beginPath(); g.moveTo(w / 2, h); g.lineTo(w / 2, 20); g.stroke();
});
/** the night sky (equirect 1024 x 512): deep navy at the top, violet toward the horizon with a warm city glow, stars */
export const nightSkyTex = () => paint("ks_night", 1024, 512, (g, r, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h / 2);
  gr.addColorStop(0, "#070a22"); gr.addColorStop(0.55, "#16194a"); gr.addColorStop(0.86, "#3a2a66"); gr.addColorStop(0.97, "#7a4a6a"); gr.addColorStop(1, "#c07a5a");
  g.fillStyle = gr; g.fillRect(0, 0, w, h / 2);
  g.fillStyle = "#1a1424"; g.fillRect(0, h / 2, w, h / 2);
  for (let i = 0; i < 260; i++) { const y = r() * h * 0.38, a = 0.4 + 0.6 * r(); g.fillStyle = `rgba(255,250,235,${a * (1 - y / (h * 0.45))})`; g.fillRect(r() * w, y, r() < 0.1 ? 2 : 1, r() < 0.1 ? 2 : 1); }
  // the moon
  const mx = w * 0.62, my = h * 0.2; const mg = g.createRadialGradient(mx, my, 2, mx, my, 40); mg.addColorStop(0, "rgba(255,248,225,0.5)"); mg.addColorStop(1, "rgba(255,248,225,0)");
  g.fillStyle = mg; g.fillRect(mx - 40, my - 40, 80, 80); g.fillStyle = "#fff6dc"; g.beginPath(); g.arc(mx, my, 9, 0, 7); g.fill();
});
