// Altyazı: 1-3 kelime, kelime başladığı anda sert değişir; animasyon, renk vurgusu ve kutu yok. Montserrat Black, beyaz
// dolgu, siyah kontur. Kelime zamanları kelimeler.json'dan gelir ([{w, s, e}] saniye).
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily } = loadFont("normal", { weights: ["800", "900"], subsets: ["latin", "latin-ext"] });

export type Word = { w: string; s: number; e: number };
export type Chunk = { text: string; s: number; e: number };

const ENDS = /[.,:;!?…]["”']?$/;
/** split the word list into caption chunks: break after punctuation, on pauses, at 3 words or ~13 characters */
export const chunkWords = (words: Word[], o: { maxWords?: number; maxChars?: number; gap?: number; hold?: number } = {}): Chunk[] => {
  const maxWords = o.maxWords ?? 3, maxChars = o.maxChars ?? 13, gap = o.gap ?? 0.28, hold = o.hold ?? 0.45;
  const groups: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    const prev = cur[cur.length - 1];
    const len = cur.reduce((n, x) => n + x.w.length + 1, 0) + w.w.length;
    const breakBefore = !prev || ENDS.test(prev.w) || w.s - prev.e > gap || cur.length >= maxWords || len > maxChars
      // long words stand alone; two short words pair up (1-2 words is the reference norm)
      || w.w.length >= 9 || prev.w.length >= 9 || (cur.length >= 2 && len > 9);
    if (breakBefore && cur.length) { groups.push(cur); cur = []; }
    cur.push(w);
    if (i === words.length - 1) groups.push(cur);
  });
  return groups.map((g, i) => {
    const next = groups[i + 1];
    const end = next ? Math.min(next[0].s, g[g.length - 1].e + hold) : g[g.length - 1].e + hold;
    return { text: g.map((x) => x.w).join(" "), s: g[0].s, e: end };
  });
};

export type CaptionsProps = {
  words: Word[];
  /** vertical centre as a fraction of the frame height, per frame (phone shots move the line down) */
  y?: number | ((frame: number) => number);
  size?: number;     // font px at 1080 wide
  stroke?: number;   // outline px at 1080 wide
  /** audio offset in frames (the voice starts this many frames into the composition) */
  offset?: number;
};

export const Captions: React.FC<CaptionsProps> = ({ words, y = 0.7, size = 75, stroke = 6, offset = 0 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const chunks = React.useMemo(() => chunkWords(words), [words]);
  const t = (frame - offset) / fps;
  const c = chunks.find((k) => t >= k.s && t < k.e);
  if (!c) return null;
  const k = width / 1080, yy = typeof y === "function" ? y(frame) : y;
  const base: React.CSSProperties = {
    position: "absolute", left: 40 * k, right: 40 * k, top: yy * height, transform: "translateY(-50%)",
    textAlign: "center", fontFamily, fontWeight: 900, fontSize: size * k, lineHeight: 1.08, letterSpacing: 0.5 * k,
    whiteSpace: "pre-wrap", wordBreak: "keep-all",
  };
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {/* back layer: stroke (drawn centred on the glyph edge, so 2x the visible width) + soft drop shadow */}
      <div style={{ ...base, color: "#000", WebkitTextStroke: `${2 * stroke * k}px #000`, textShadow: `0 ${5 * k}px ${12 * k}px rgba(0,0,0,0.55)` }}>{c.text}</div>
      <div style={{ ...base, color: "#ffffff" }}>{c.text}</div>
    </AbsoluteFill>
  );
};
