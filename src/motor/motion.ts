// Karakter hareket katmanı. Her şey karenin saf fonksiyonudur (Remotion kareleri sırasız üretir).
//   nefes / ağırlık kayması: yavaş sinüsler · vurgu: VURGU aralığında kelimeler kaş ve el oynatır (baş sallama YOK)
//   zıplama (squash/stretch): yalnız ŞOK listesindeki anlarda; sıradan ifade değişiminde yalnız göz kırpma
import type { Kelime } from "./core";
export type Vurgu = { who: string; a: number; b: number };
export type Sok = { who: string; f: number };
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const sm = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };

/** 0 -> peak 1 at `rise` frames -> exponential decay */
export const hit = (t: number, rise = 2.5, decay = 6) => (t < 0 ? 0 : t < rise ? sm(t / rise) : Math.exp(-(t - rise) / decay));
/** damped-oscillator impulse response (normalised so the first lobe peaks near 1) */
export const wob = (t: number, freq = 0.55, damp = 0.16) => (t < 0 ? 0 : Math.exp(-damp * t) * Math.sin(freq * t) * 1.25);
/** step response with overshoot: 0 -> ~1.12 -> settles at 1 */
export const springStep = (t: number, freq = 0.5, damp = 0.22) => (t <= 0 ? 0 : 1 - Math.exp(-damp * t) * (Math.cos(freq * t) + (damp / freq) * Math.sin(freq * t)));

/** follow-through: response of a lagging appendage to a driver d(f): sum of the driver's recent changes x wobble */
export const lag = (d: (f: number) => number, f: number, freq = 0.45, damp = 0.15, n = 20) => {
  let s = 0;
  for (let i = 1; i <= n; i++) s += (d(f - i + 1) - d(f - i)) * wob(i, freq, damp);
  return s;
};

export const breath = (f: number, seed: number) => Math.sin((2 * Math.PI * f) / (78 + 9 * (seed % 5)) + seed * 1.7);
export const idleSway = (f: number, seed: number) => Math.sin((2 * Math.PI * f) / (150 + 17 * (seed % 4)) + seed * 2.3);


export const accents = (words: Kelime[], beats: Vurgu[], who: string, f: number) => {
  let brow = 0, beat = 0;
  for (const q of beats.filter((t) => t.who === who && f >= t.a - 2 && f < t.b + 30)) words.map((w) => ({ w: w.w, a: w.s * 30 })).filter((w) => w.a >= q.a - 1 && w.a < q.b).forEach((w, i, arr) => {
    const t = f - w.a, last = i === arr.length - 1, k = w.w.length >= 6 ? 1 : 0.6;
    if (i % 2 === 0 || w.w.length >= 7 || last) brow += k * hit(t, 2, 8);
    if (i % 2 === 1 || last) beat += k * hit(t - 1, 3, 7);
  });
  return { brow: Math.min(1, brow), beat: Math.min(1, beat) };
};
export const pick = <T,>(f: number, steps: [number, T][]): T => { let v = steps[0][1]; for (const [a, x] of steps) if (f >= a) v = x; return v; };

/** squash/stretch yalnız ŞOK listesindeki anlarda */
export const extremePops = (extreme: Sok[], who: string | undefined, f: number) => {
  let sq = 0;
  if (who) for (const e of extreme) {
    if (e.who !== who) continue;
    const t = f - e.f;
    if (t >= -3 && t < 0) sq += -0.06 * sm((t + 3) / 3);
    else if (t >= 0 && t < 24) sq += 0.085 * Math.exp(-t / 3.2) * Math.cos(t * 0.8);
  }
  return Math.max(-0.12, Math.min(0.14, sq));
};
