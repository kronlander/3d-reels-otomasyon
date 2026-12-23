// sahne.ts yardımcıları: karakterin canlı katmanı, konuşma, yürüyüş, belirme, parıltı, konuşma balonu, oturuş, kalabalık.
import { Expr, FrontOpts, Outfit, Pen, INK } from "./toon";
import { breath, idleSway, accents, extremePops, pick, Vurgu, Sok } from "./motion";
import { Stage, CamInfo, glint, orient, sideOf, kadro } from "./kart";
import { easeOut, Isik, Kelime, V3 } from "./core";
import { TINT } from "./isik";
import { FONT } from "./tex";

/** boş sahne: ışık durumuna uygun kart rengiyle */
export const bosSahne = (isik: Isik, isikAcisi = -90): Stage => ({ places: [], fx: [], cables: [], tint: TINT[isik] as V3, light: (isikAcisi * Math.PI) / 180 });

export type Canli = Partial<FrontOpts> & { vurus: number };
/** canlı katman üretici: `canli(f, tohum, [[kare, "ifade"], ...], "kim")` -> ifade + göz kırpma + nefes + vurgu */
export const canliYap = (kelimeler: Kelime[], vurgular: Vurgu[], soklar: Sok[]) => (f: number, tohum: number, adimlar: [number, Expr][], kim?: string): Canli => {
  let blink = 0;
  for (let i = 1; i < adimlar.length; i++) if (adimlar[i][1] !== adimlar[i - 1][1]) { const t = f - adimlar[i][0]; if (t >= -1 && t <= 1) blink = Math.max(blink, t === 0 ? 1 : 0.5); }
  const A = kim ? accents(kelimeler, vurgular, kim, f) : { brow: 0, beat: 0 };
  return { expr: pick(f, adimlar), squash: extremePops(soklar, kim, f), breath: 0.3 * breath(f, tohum), headTilt: 0.5 * idleSway(f, tohum), browK: 4.5 * A.brow, vurus: A.beat, ...(blink ? { blink } : {}) };
};
/** ağız açıklığı: konuşma aralığında 0..1, dışında undefined */
export const konus = (f: number, a: number, b: number) => (f >= a && f < b ? 0.35 + 0.65 * Math.abs(Math.sin((f - a) * 0.55)) : undefined);
/** yürüyüş fazı (kat edilen mesafeden) */
export const yuru = (mesafe: number, adim = 0.9) => ((mesafe / adim) % 1 + 1) % 1;
/** tek küçük taşmayla belirme: 0 -> 1 (f0'dan önce 0) */
export const belir = (f: number, f0: number) => { if (f < f0) return 0; const t = f - f0; return t < 5 ? 1.08 * easeOut(t / 5) : 1 + 0.08 * Math.exp(-(t - 5) / 3) * Math.cos((t - 5) * 0.7); };
export const parilti = (out: Stage, f: number, f0: number, x: number, y: number, z: number, r = 0.35, s = 0.11) => {
  for (const [dx, dy, d] of [[-1, 0.6, 0], [0.9, 0.9, 4], [1.1, -0.2, 8], [-0.8, -0.5, 6], [0.1, 1.2, 11], [-1.2, 0.2, 14]]) glint(out, f, f0 + d, 16, x + dx * r, y + dy * r, z, s);
};
const balonCiz = (p: Pen, s: string) => {
  const g = p.g, k = p.inkK; g.lineJoin = "round"; g.strokeStyle = INK; g.lineWidth = 12 * k;
  g.beginPath(); g.moveTo(150, 235); g.lineTo(90, 330); g.lineTo(250, 262); g.closePath(); g.fillStyle = "#ffffff"; g.fill(); g.stroke();
  g.beginPath(); g.ellipse(330, 150, 300, 130, 0, 0, Math.PI * 2); g.fill(); g.stroke();
  g.beginPath(); g.moveTo(165, 225); g.lineTo(150, 252); g.lineTo(245, 250); g.closePath(); g.fill();
  let size = s.length <= 2 ? 190 : 92; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = INK; g.font = `900 ${size}px "${FONT.sans}"`;
  while (g.measureText(s).width > 490 && size > 40) { size -= 4; g.font = `900 ${size}px "${FONT.sans}"`; }
  g.fillText(s, 330, 156);
};
/** konuşma balonu (1-4 kelime): kuyruğu sol alta bakar; x, y balonun merkezi. Kadrajdan taşarsa kendisi içeri kayar */
export const balon = (out: Stage, f: number, f0: number, f1: number, yazi: string, x: number, y: number, z: number, en = 0.95) => {
  const k = belir(f, f0); if (k <= 0 || f >= f1) return;
  out.fx.push({ key: `balon${yazi}`, cw: 640, ch: 340, draw: (p) => balonCiz(p, yazi), x, y, z, w: en * k, h: en * 0.53 * k, kadrajda: true });
};
/** karakterin (x, z) noktasında (hx, hz) yönüne bakması: kameraya göre facing / back / look hesaplar */
export const bak = (cam: CamInfo, x: number, z: number, hx: number, hz: number): Partial<FrontOpts> => { const o = orient(cam, x, z, hx - x, hz - z, 0.25 * Math.hypot(hx - x, hz - z)); return { facing: o.facing, back: o.back, look: 0.35 * (o.facing || 0) }; };

/** kalabalık: 12 farklı gündelik kıyafet. `...KALABALIK` olarak kadroya ekle, k0..k11 adıyla kullan */
const SKIN = "#fff3e8", K = "#2a2a3a", A = "#f4f1ea", S = "#2a2226";
const L: Outfit[] = [
  { jacket: "#e8604a", tee: true, pants: K, boots: A, hat: "hair", hair: "#f2c060", long: true }, { jacket: "#3a8ad8", tee: true, pants: K, boots: A, hat: "cap", cap: "#f2c230" },
  { jacket: "#5ab070", tee: true, pants: "#4a5a8a", boots: "#e85a4a", hat: "hair", hair: "#5a3a2a", glasses: true }, { jacket: "#c86aa8", tee: true, pants: "#3b3f52", boots: A, hat: "hair", hair: "#1e1a24", bob: true },
  { jacket: "#f2c230", tee: true, pants: "#3a3d52", boots: S, hat: "beanie", cap: "#c8443a" }, { jacket: "#d84a6a", tee: true, pants: K, boots: A, hat: "hair", hair: "#2a1a22", long: true, tote: "#f4ead8" },
  { jacket: K, tee: true, pants: "#c8b89a", boots: A, hat: "hair", hair: "#b86a3a", curly: true, headphones: "#e8604a" }, { jacket: "#8ad0c8", tee: true, pants: K, boots: S, hat: "beanie", cap: K },
  { jacket: A, tee: true, pants: "#4a72b0", boots: S, hat: "hair", hair: "#3a2a20", fringe: true }, { jacket: "#e8a04a", hood: "#e8a04a", pants: K, boots: A, hat: "hair", hair: "#1e1a24" },
  { jacket: "#7a5ac8", tee: true, pants: "#3a3d52", boots: A, hat: "hair", hair: "#d8a860", long: true, wavy: true }, { jacket: "#4a6a4a", tee: true, pants: "#c8b89a", boots: S, hat: "cap", cap: "#3a8ad8", glasses: true },
];
export const KALABALIK: Record<string, Outfit> = Object.fromEntries(L.map((o, i) => [`k${i}`, { skin: SKIN, ...o }]));
/** bir çizgi boyunca yürüyen yayalar: [kalabalık no, x0, z, hız m/kare, f0] */
export const yayalar = (front: ReturnType<typeof kadro>["front"], out: Stage, cam: CamInfo, f: number, liste: [number, number, number, number, number][], y: number) => {
  for (const [i, x0, z, v, f0] of liste) { const x = x0 + v * (f - f0), fc = sideOf(cam, x, z, x + Math.sign(v), z); front(out, cam, `k${i}`, f, x, y, z, { mode: "stroll", phase: yuru(Math.abs(v * (f - f0))), expr: "smile", facing: fc, look: 0.4 * fc }); }
};
