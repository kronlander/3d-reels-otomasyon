// Dükkan tabelaları ve dokuları (canvas, Montserrat büyük harf).
import { paint, FONT } from "../motor/tex";
import { rr, txt } from "../motor/tex_vg";

type G = CanvasRenderingContext2D;
const grain = (g: G, r: () => number, w: number, h: number, n: number, a = 0.05) => {
  for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? `rgba(255,250,235,${a})` : `rgba(60,40,40,${a})`; g.fillRect(r() * w, r() * h, 2 + 5 * r(), 2 + 5 * r()); }
};

/** the menu board on the back wall: DÜRÜM / PORSİYON / AYRAN, dark board, chalky letters */
export const menuTex = () => paint("gd_menu", 900, 520, (g, r, w, h) => {
  rr(g, 6, 6, w - 12, h - 12, 20); g.fillStyle = "#2a2a36"; g.fill(); g.lineWidth = 10; g.strokeStyle = "#c89a5a"; g.stroke();
  [["DÜRÜM", "#ffe0a0"], ["PORSİYON", "#ffffff"], ["AYRAN", "#bfe6ff"]].forEach(([s, c], i) => {
    txt(g, s, 70, 120 + i * 140, 82, c, { align: "left" });
    g.fillStyle = "rgba(255,255,255,0.35)"; for (let x = 520; x < 820; x += 22) g.fillRect(x, 130 + i * 140, 10, 6);
  });
  grain(g, r, w, h, 300, 0.04);
});

/** the corrugated shutter (tiles vertically, 4 ribs per tile) */
export const shutterTex = () => paint("gd_shutter", 256, 256, (g, r, w, h) => {
  g.fillStyle = "#a8aab8"; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 4; i++) {
    const y = i * 64, gr = g.createLinearGradient(0, y, 0, y + 64);
    gr.addColorStop(0, "#d8dae4"); gr.addColorStop(0.45, "#a4a6b4"); gr.addColorStop(0.55, "#8a8c9a"); gr.addColorStop(1, "#c4c6d2");
    g.fillStyle = gr; g.fillRect(0, y, w, 64);
    g.fillStyle = "rgba(40,40,60,0.35)"; g.fillRect(0, y + 60, w, 4);
  }
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "120,80,60" : "60,60,80"},0.12)`; g.fillRect(r() * w, r() * h, 2 + 18 * r(), 2 + 3 * r()); }
});

/** white wall tiles (square, grey grout) */
export const wallTileTex = () => paint("gd_wtile", 256, 256, (g, r, w, h) => {
  g.fillStyle = "#c8ccd4"; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.fillStyle = r() < 0.15 ? "#eef0f4" : "#f8f8fa"; g.fillRect(x + 3, y + 3, 58, 58); }
  grain(g, r, w, h, 120, 0.03);
});

/** the döner meat: brown cone texture with darker horizontal layers and crispy highlights (wraps around the cone) */
export const meatTex = () => paint("gd_meat", 512, 512, (g, r, w, h) => {
  g.fillStyle = "#9a5a2a"; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 18) { g.fillStyle = `rgba(70,30,10,${0.25 + 0.2 * r()})`; g.fillRect(0, y + 10 * r(), w, 5 + 5 * r()); }
  for (let i = 0; i < 500; i++) { g.fillStyle = r() < 0.5 ? "rgba(230,160,80,0.45)" : "rgba(60,25,10,0.4)"; g.fillRect(r() * w, r() * h, 3 + 14 * r(), 2 + 4 * r()); }
});

/** dükkan tabelası: krem zemin, kırmızı yazı, turuncu çerçeve; uzun adlar sığacak kadar daralır */
export const tabelaTex = (ad: string) => paint(`tabela_${ad}`, 1000, 260, (g, r, w, h) => {
  rr(g, 6, 6, w - 12, h - 12, 26); g.fillStyle = "#e8722c"; g.fill();
  rr(g, 22, 22, w - 44, h - 44, 18); g.fillStyle = "#fff6e6"; g.fill();
  txt(g, ad, w / 2, h / 2 + 6, 150, "#d8302a", { spacing: 6, maxW: w - 120 });
  grain(g, r, w, h, 260);
});
/** kepenkteki KAPALI levhası */
export const kapaliTex = () => paint("kapali", 760, 336, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 30); g.fillStyle = "#d8302a"; g.fill(); g.lineWidth = 12; g.strokeStyle = "#fff6e6"; rr(g, 26, 26, w - 52, h - 52, 20); g.stroke();
  txt(g, "KAPALI", w / 2, h / 2 + 6, 140, "#ffffff", { maxW: w - 130 }); grain(g, r, w, h, 120);
});
/** otobüs durağı levhası ve otobüsün hat tabelası */
export const durakTex = () => paint("durak", 500, 700, (g, r, w, h) => {
  rr(g, 8, 8, w - 16, h - 16, 40); g.fillStyle = "#1f5fc4"; g.fill(); g.lineWidth = 14; g.strokeStyle = "#ffffff"; rr(g, 30, 30, w - 60, h - 60, 28); g.stroke();
  g.fillStyle = "#ffffff"; rr(g, 130, 110, 240, 220, 30); g.fill(); g.fillStyle = "#1f5fc4"; rr(g, 155, 140, 190, 90, 12); g.fill();
  g.fillStyle = "#ffffff"; for (const x of [175, 325]) { g.beginPath(); g.arc(x, 345, 26, 0, 7); g.fill(); }
  txt(g, "OTOBÜS", w / 2, 450, 84, "#ffffff", { maxW: w - 100 }); txt(g, "DURAĞI", w / 2, 560, 84, "#ffffff", { maxW: w - 100 }); grain(g, r, w, h, 100);
});
export const hatTex = (s: string) => paint(`hat_${s}`, 900, 160, (g, r, w, h) => { g.fillStyle = "#120e18"; g.fillRect(0, 0, w, h); txt(g, s, w / 2, h / 2 + 5, 100, "#ffc23a", { maxW: w - 60 }); void r; });
