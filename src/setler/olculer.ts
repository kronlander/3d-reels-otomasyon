// Hazır setlerin ölçüleri (metre). Kuzey cephe z = 0; kuzey kaldırım z 0..3, yol z 3..10, güney kaldırım z 10..13.
// x sağa (doğu), y yukarı, z izleyiciye doğru (güney). Karakter boyu ~1.7 m.
import type { V3 } from "../motor/core";
export const SW = 0.15;          // kaldırım yüksekliği: karakterler dışarıda y = SW'de durur
export const GF = 3.4, FL = 3.0, BD = 11, SOUTH_Z = 13;
export const HOMEWIN = { x0: -22.4, x1: -20.6, y0: SW + GF + 4 * FL + 0.42, y1: SW + GF + 4 * FL + 2.6 };

// ---- DÜKKANLAR (set: dukkan): yan yana üç dar dükkan, x -5.6..4.0 (0 = sol, 1 = orta, 2 = sağ) ----
export const DUKKAN = [-5.6, -2.4, 0.8].map((x0, i) => ({
  i, x0, x1: x0 + 3.2, cx: x0 + 1.6, open: { x0: x0 + 0.22, x1: x0 + 3.2 - 0.22, y0: SW, y1: SW + 2.7 },
}));
export const DUKKAN_D = 3.4;                                   // iç derinlik
export const TEZGAH = { z0: -0.62, z1: -0.06, h: SW + 1.05 };  // dükkanın önündeki tezgah
/** tezgahın arkasındaki ustanın yeri */
export const USTA = (i: number): V3 => [DUKKAN[i].cx + 0.35, SW, -1.05];
export const SIS = (i: number): V3 => [DUKKAN[i].cx - 0.72, SW + 1.0, -1.15];

// ---- DURAK + OTOBÜS (sokak setinin parçası; varsayılan gizli) ----
export const DURAK: V3 = [-3.0, SW, 2.45];
export const OTOBUS_Z = 4.75;                                  // otobüsün gittiği şerit (batıya, -x yönüne)

// ---- KAFE (set: kafe): x 4..12, içi z -9.7..-0.3 ----
export const KAFE = { x0: 4.3, x1: 11.7, z0: -9.7, z1: -0.3, y0: SW, y1: SW + 3.15 };
export const VITRIN = { x0: 5.0, x1: 9.6, y0: SW + 0.62, y1: SW + 2.85 };
export const KAPI = { x0: 9.9, x1: 11.1, y1: SW + 2.5 };
export const BAR = { x0: 6.4, x1: 11.2, z0: -8.1, z1: -7.25, h: SW + 1.05 };
export const MASALAR: [number, number][] = [[5.75, -1.35], [8.15, -3.0], [5.45, -3.8], [5.45, -6.05], [8.1, -5.4], [10.85, -3.6], [10.75, -5.75]];
/** [x, z, masa no]: her masada iki sandalye; karakter `mode: "chair"` ile tam bu noktaya oturur */
export const SANDALYELER: [number, number, number][] = MASALAR.flatMap(([x, z], i): [number, number, number][] => [[x - 0.58, z + (i % 2 ? 0.05 : -0.05), i], [x + 0.58, z + (i % 2 ? 0.05 : -0.05), i]]);
export const TH = SW + 0.755;    // masa üstü
export const CALW: V3 = [KAFE.x1 - 0.03, SW + 1.98, -5.15];
export const BOARD: V3 = [9.25, SW, 0.95];

// ---- EV (set: ev): x -3.85..3.85, z -5.4..0; penceresi ve kapısı sokağa bakar ----
export const EV = {
  x0: -3.85, x1: 3.85, z0: -5.4, z1: 0, y0: SW, y1: SW + 3.2,
  win: { x0: -3.5, x1: 0.4, y0: SW + 0.45, y1: SW + 2.65 }, door: { x0: 1.0, x1: 2.3, y0: SW, y1: SW + 2.5 },
  rug: [-0.6, -2.75] as [number, number], table: [-2.35, -1.75] as [number, number], bench: { x0: -3.0, x1: -0.9, z0: -0.75, z1: -0.3, h: 0.42 },
  stove: [1.2, -5.0] as [number, number], sofa: [-2.6, -4.75] as [number, number],
};

// ---- KENDİ SETİN: bu alan boş bırakılır (uzak şehir buraya bina koymaz). Yeni kapalı mekanları x = 200 civarına kur (örnek: ofis.ts). ----
export const BOS_ALAN = { x0: 185, x1: 215, z0: -25, z1: 10 };
