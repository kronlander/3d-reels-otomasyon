// Neon tube lettering (the pink "kahve" sign on the photo wall). Cached per key like tex.ts (pure drawings).
import { paint, FONT, mixHex } from "./tex";

type G = CanvasRenderingContext2D;
const rr = (g: G, x: number, y: number, w: number, h: number, rad: number) => {
  g.beginPath(); g.moveTo(x + rad, y); g.arcTo(x + w, y, x + w, y + h, rad); g.arcTo(x + w, y + h, x, y + h, rad);
  g.arcTo(x, y + h, x, y, rad); g.arcTo(x, y, x + w, y, rad); g.closePath();
};
const text = (g: G, s: string, x: number, y: number, size: number, col: string, o: { font?: string; weight?: number; align?: CanvasTextAlign; stroke?: string; sw?: number; rot?: number; spacing?: number } = {}) => {
  g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
  g.font = `${o.weight ?? 900} ${size}px "${o.font ?? FONT.sans}"`; g.textAlign = o.align ?? "center"; g.textBaseline = "middle";
  if (o.spacing) (g as unknown as { letterSpacing: string }).letterSpacing = `${o.spacing}px`;
  if (o.stroke) { g.lineWidth = o.sw ?? size * 0.12; g.strokeStyle = o.stroke; g.lineJoin = "round"; g.strokeText(s, 0, 0); }
  g.fillStyle = col; g.fillText(s, 0, 0);
  g.restore();
};

/** neon tube lettering: dark board (or none), coloured glow halo, bright tube core. Drawn with MeshBasic (unlit) so it
 *  reads the same in every light; the board colour keeps the glow from washing out */
export const neonTex = (key: string, lines: string[], col: string, o: { w?: number; h?: number; board?: string | null; font?: string; size?: number } = {}) =>
  paint(`neon_${key}`, o.w ?? 1024, o.h ?? 300, (g, r, w, h) => {
    if (o.board !== null) { rr(g, 6, 6, w - 12, h - 12, 40); g.fillStyle = o.board ?? "#1a1230"; g.fill(); g.lineWidth = 8; g.strokeStyle = "#0a0614"; g.stroke(); }
    else g.clearRect(0, 0, w, h);
    const size = o.size ?? Math.min(h / (lines.length * 1.25), (w * 1.5) / Math.max(...lines.map((l) => l.length)));
    const font = o.font ?? FONT.hand, weight = font === FONT.hand ? 700 : 900;
    lines.forEach((ln, i) => {
      const y = h / 2 + (i - (lines.length - 1) / 2) * size * 1.12 + size * 0.04;
      for (const [bl, a] of [[34, 0.55], [18, 0.75], [8, 0.9]] as const) {
        g.save(); g.shadowColor = col; g.shadowBlur = bl; g.globalAlpha = a;
        text(g, ln, w / 2, y, size, col, { font, weight, stroke: col, sw: size * 0.1 });
        g.restore();
      }
      text(g, ln, w / 2, y, size, mixHex(col, "#ffffff", 0.72), { font, weight, stroke: mixHex(col, "#ffffff", 0.35), sw: size * 0.035 });
    });
    void r;
  });

