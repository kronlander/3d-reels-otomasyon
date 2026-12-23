// core: math helpers, the take / slot machinery (two persistent canvases, the hidden one frozen on the first frame
// of its next take, dissolves are CSS opacity) and the camera grammar (from /core.ts).
export const FPS = 30;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 3;
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const hh = (i: number, s: number) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };


// ---------------- takes / slots ----------------
/** one continuous camera; `xin` = dissolve frames INTO this take (0 = hard cut) */
export type Take = { n: number; a: number; b: number; slot: 0 | 1; xin: number };
export const takeSpan = (takes: Take[], total: number, t: Take) => {
  const next = takes.find((x) => x.n === t.n + 1);
  return { from: t.a - Math.floor(t.xin / 2), to: next ? next.a + Math.ceil(next.xin / 2) : total };
};
export const slotState = (takes: Take[], total: number, slot: 0 | 1, f: number) => {
  const mine = takes.filter((t) => t.slot === slot);
  for (const t of mine) {
    const { from, to } = takeSpan(takes, total, t);
    if (f >= from && f < to) {
      const inA = clamp01((f - from + 0.5) / Math.max(1, t.xin));
      return { take: t.n, alpha: t.xin ? inA : 1, top: f < t.a + Math.ceil(t.xin / 2), frame: f, live: true };
    }
  }
  const next = mine.find((t) => takeSpan(takes, total, t).from > f);
  if (next) return { take: next.n, alpha: 0, top: false, frame: takeSpan(takes, total, next).from, live: false };
  const last = mine[mine.length - 1];
  return { take: last.n, alpha: 0, top: false, frame: takeSpan(takes, total, last).to - 1, live: false };
};

// ---------------- camera grammar ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export type CamKey = { f: number; dur?: number; cut?: boolean; s: (f: number) => Partial<Cam> & { pos: V3; look: V3 } };
const full = (c: Partial<Cam> & { pos: V3; look: V3 }): Cam => ({ fov: 40, roll: 0, ...c });
const mixCam = (a: Cam, b: Cam, k: number): Cam => ({ pos: lerp3(a.pos, b.pos, k), look: lerp3(a.look, b.look, k), fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll, b.roll, k) });
/** evaluate a key list: each key glides from the previous pose over `dur` frames (or cuts) */
export const runCam = (keys: CamKey[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mixCam(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
/** slow dolly: the camera slides toward `look` by factor exp(-rate * (f - f0)) */
export const push = (pos: V3, look: V3, f: number, f0: number, rate: number, rest: Partial<Cam> = {}) => {
  const k = Math.exp(-rate * Math.max(-20, f - f0));
  return { pos: lerp3(look, pos, k), look, ...rest };
};
/** a two-pose glide over [f0, f1] (crane / track / arc in one move) */
export const move = (a: Partial<Cam> & { pos: V3; look: V3 }, b: Partial<Cam> & { pos: V3; look: V3 }, f: number, f0: number, f1: number) => {
  const k = glide((f - f0) / Math.max(1, f1 - f0)), A = full(a), B = full(b);
  return mixCam(A, B, k);
};
export const at = (x: number, y: number, z: number): V3 => [x, y, z];


// ---------------- VİDEO SÖZLEŞMESİ: src/videolar/<ad>/hikaye.ts bu nesneyi doldurur (açıklama: rehber/motor.md) ----------------
export type Isik = "gunduz" | "gunbatimi" | "gece" | "gece_gec" | "ic_sicak" | "ic_soguk" | "alarm";
export type Odak = { cInf: number; focus?: V3 };
export type Kelime = { w: string; s: number; e: number };
export type DukkanDurum = { kepenk: number; isik: boolean };   // kepenk 0 = açık .. 1 = kapalı
export type SetAyari = {
  /** sokağın ortasında ne var: üç dükkan (x -5.6..4), ev (x -4..4) ya da düz binalar */
  orta?: "dukkan" | "ev" | "duz";
  /** x 4..12'deki binanın altında gerçek, içine girilebilen kafe */
  kafe?: boolean;
  /** dükkan tabelaları: sol, orta, sağ */
  tabelalar?: [string, string, string];
};
export type Dunya = Record<string, import("three").Object3D>;
export type Video = {
  ad: string; toplam: number; cekimler: Take[]; isik: Record<number, Isik>; kameralar: Record<number, CamKey[]>;
  odak: (cekim: number, f: number) => Odak;
  /** gölge haritasının merkezi + yarı genişliği (çekimin gördüğü yer); boşsa kameranın baktığı nokta */
  golge?: (cekim: number) => { target: V3; half: number };
  setler: SetAyari;
  /** kendi setlerin: (Builder) => Parts; ışıklarına "ozel" etiketi ver */
  ozelSetler?: ((b: import("./build").Builder) => import("./setkit").Parts)[];
  dukkanDurum?: (cekim: number, f: number) => DukkanDurum[];
  /** hareketli set parçaları (otobüs, kapı, kendi parçaların) kare kare burada konumlanır */
  dunya?: (cekim: number, f: number, d: Dunya) => void;
  sahne: (cekim: number, f: number, cam: import("./kart").CamInfo) => import("./kart").Stage;
  kelimeler: Kelime[]; altyaziY?: (f: number) => number;
};
/** çekim listesi yazmayı kısaltır: [bitiş karesi, geçiş karesi] -> Take[] (tuvaller sırayla değişir) */
export const cekimListesi = (l: [number, number][]): Take[] => l.map(([b, xin], i) => ({ n: i + 1, a: i ? l[i - 1][0] : 0, b, slot: (i % 2) as 0 | 1, xin: i ? xin : 0 }));
/** kelimenin başladığı kare: kb("kuyruk") ilk geçiş, kb("kuyruk", 2) ikinci geçiş; noktalama ve büyük harf önemsiz */
export const kelimeBul = (k: Kelime[]) => {
  const d = (x: string) => x.toLocaleLowerCase("tr").replace(/[^a-zçğıöşü0-9]/g, "");
  return (w: string, kacinci = 1) => {
    const l = k.filter((x) => d(x.w) === d(w)), v = l[kacinci - 1];
    if (!v) throw new Error(`kelimeler.json içinde "${w}" ${kacinci}. kez geçmiyor`);
    return Math.round(v.s * FPS);
  };
};
/** son kelimenin bittiği kare */
export const sesSonu = (k: Kelime[]) => Math.round((k[k.length - 1]?.e ?? 0) * FPS);
