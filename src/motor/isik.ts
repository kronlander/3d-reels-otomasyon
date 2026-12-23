// Işık durumları: hangi etiketli lambalar yanar, gök dolgusu, HDRI ortam, güneş/ay, sis + renk düzeltmesi + AO.
// "ozel" etiketli lambalar (kendi setlerin) her durumda yanar. Gölgeler mavi-mor, asla gri. Her durumda TEK baskın ışık vardır. Yeni durum: core.ts `Isik`'e ad + buraya üç kayıt.
import { GradeParams } from "./grade";
import type { Isik, V3 } from "./core";

export type Sun = { col: string; I: number; dir: V3; map: number; radius: number };
export type Rig = { tags: string[]; sky: string; ground: string; hemi: number; fog: string; near: number; far: number;
  env: "day" | "sunset" | "night"; envI: number; bgI: number; bgYaw: number; sun: Sun; winGlow: number };
const MOON: Sun = { col: "#8a96ff", I: 0.55, dir: [-0.4, -0.8, -0.5], map: 2048, radius: 4 };
const GECE: Rig = { tags: ["lampN", "shop", "pool", "ev", "cafe"], sky: "#6a62d0", ground: "#2a1a3a", hemi: 0.62, fog: "#18143a", near: 40, far: 420, env: "night", envI: 0.16, bgI: 1, bgYaw: 0, sun: MOON, winGlow: 1 };
export const RIG: Record<Isik, Rig> = {
  gunduz: { tags: ["shop", "dayIn", "cafe"], sky: "#d4e6ff", ground: "#8a7a68", hemi: 0.36, fog: "#c8dcf2", near: 70, far: 1600, env: "day", envI: 0.44, bgI: 1.12, bgYaw: 1.9, sun: { col: "#fff0d8", I: 5.6, dir: [0.35, -1.0, -0.9], map: 4096, radius: 3 }, winGlow: 0 },
  gunbatimi: { tags: ["shop", "ev", "cafe"], sky: "#ffd0c8", ground: "#7a5a78", hemi: 0.5, fog: "#ffb49a", near: 30, far: 420, env: "sunset", envI: 0.45, bgI: 0.5, bgYaw: 4.0, sun: { col: "#ffa860", I: 5.2, dir: [0.86, -0.3, -0.22], map: 4096, radius: 3 }, winGlow: 0.25 },
  gece: GECE,
  gece_gec: { ...GECE, hemi: 0.36, envI: 0.08, winGlow: 0.45 },
  ic_sicak: { ...GECE, tags: ["ev", "cafe", "shop", "lampN"], sky: "#ffd8b0", ground: "#8a5a48", hemi: 0.42, fog: "#1c1a48", near: 22, far: 260, envI: 0.12, bgI: 0.9, sun: { ...MOON, I: 0.25 } },
  ic_soguk: { ...GECE, tags: ["cold", "eski"], sky: "#8a9ad8", ground: "#3a3448", hemi: 0.45, fog: "#1a1a30", envI: 0.14, bgI: 0.8, sun: { ...MOON, I: 0.3 }, winGlow: 0.6 },
  alarm: { ...GECE, tags: ["lampN", "red", "pool"], sky: "#7a4a9a", ground: "#3a1a2a", hemi: 0.5, fog: "#2a1028", envI: 0.12, bgI: 0.9, sun: { ...MOON, col: "#ff8a9a", I: 0.4 }, winGlow: 0.8 },
};
const NIGHT: GradeParams = { ky: [0, 0.1, 0.3, 0.62, 0.86, 0.96, 1], sat: [1.1, 1.24, 1.14], tintS: [0.05, -0.03], tintM: [0.004, 0.0], tintH: [-0.028, 0.02], vig: [0.24, 0.42] };
export const GRADE: Record<Isik, GradeParams> = {
  gunduz: { ky: [0, 0.09, 0.27, 0.585, 0.84, 0.955, 1], sat: [1.1, 1.24, 1.12], tintS: [0.022, -0.008], tintM: [0.0, 0.0], tintH: [-0.012, 0.008], vig: [0.12, 0.48] },
  gunbatimi: { ky: [0, 0.1, 0.29, 0.6, 0.85, 0.96, 1], sat: [1.12, 1.26, 1.12], tintS: [0.035, -0.01], tintM: [-0.006, 0.012], tintH: [-0.025, 0.03], vig: [0.16, 0.46] },
  gece: NIGHT, gece_gec: NIGHT,
  ic_sicak: { ky: [0, 0.1, 0.29, 0.6, 0.85, 0.96, 1], sat: [1.1, 1.2, 1.1], tintS: [0.02, 0.004], tintM: [-0.006, 0.006], tintH: [-0.02, 0.018], vig: [0.18, 0.46] },
  ic_soguk: { ky: [0, 0.08, 0.26, 0.56, 0.82, 0.95, 1], sat: [0.95, 1.0, 0.95], tintS: [0.04, -0.04], tintM: [0.01, -0.012], tintH: [0.0, 0.0], vig: [0.3, 0.4] },
  alarm: { ...NIGHT, sat: [1.15, 1.3, 1.2], tintS: [0.03, 0.0], tintM: [-0.02, 0.025], tintH: [-0.03, 0.03], vig: [0.3, 0.4] },
};
const ao = (aoRadius: number, intensity: number) => ({ aoRadius, distanceFalloff: 0.75, intensity });
export const AO: Record<Isik, Record<string, unknown>> = { gunduz: ao(1.2, 2.6), gunbatimi: ao(1.1, 2.4), gece: ao(0.9, 2.0), gece_gec: ao(0.9, 2.0), ic_sicak: ao(0.8, 2.2), ic_soguk: ao(0.9, 2.2), alarm: ao(0.9, 2.0) };
/** karakter kartlarının ışık rengi (sahne.ts `tint` için hazır değerler) */
export const TINT: Record<Isik, V3> = { gunduz: [1, 0.98, 0.96], gunbatimi: [1.06, 0.94, 0.88], gece: [1, 0.92, 1], gece_gec: [0.95, 0.88, 1], ic_sicak: [1.05, 0.97, 0.9], ic_soguk: [0.9, 0.97, 1.06], alarm: [1.1, 0.84, 0.84] };
