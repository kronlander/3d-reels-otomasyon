// VİTRİN: hazır setleri ve ışık durumlarını gösteren katalog (her 10 karede bir çekim). Set seçerken:
//   npm run kare -- vitrin 5,15,25,35,45,55,65,75,85,95
import React from "react";
import { Oynatici } from "../../motor/Video";
import { Video, CamKey, Isik, V3, cekimListesi } from "../../motor/core";
import { kadro } from "../../motor/kart";
import { bosSahne, KALABALIK } from "../../motor/yardim";
import { EV, SANDALYELER, SW } from "../../setler/olculer";
import { buildOfis } from "../../setler/ofis";

const { front } = kadro(KALABALIK);
type G = { isik: Isik; pos: V3; look: V3; fov: number; yer: [number, number, "stand" | "chair"][]; y?: number };
const otur = (i: number): [number, number, "chair"] => [SANDALYELER[i][0], SANDALYELER[i][1], "chair"];
/** 1-3 ev, 4-6 kafe, 7-8 sokak, 9-10 ofis (ornek videosu: dükkanlar, durak, otobüs) */
const L: G[] = [
  { isik: "ic_sicak", pos: [1.9, 1.75, -0.6], look: [-1.0, 1.15, -3.8], fov: 62, yer: [[EV.rug[0], EV.rug[1], "stand"], [0.4, -3.2, "stand"]] },
  { isik: "ic_soguk", pos: [1.9, 1.75, -0.6], look: [-1.0, 1.15, -3.8], fov: 62, yer: [[EV.rug[0], EV.rug[1], "stand"]] },
  { isik: "gece", pos: [-0.8, 1.7, 7.2], look: [-0.8, 1.6, 0], fov: 56, yer: [[1.6, 1.0, "stand"]] },
  { isik: "gunduz", pos: [10.6, 1.75, -0.9], look: [7.2, 1.2, -4.6], fov: 60, yer: [otur(2), otur(3), otur(4)] },
  { isik: "ic_sicak", pos: [8.2, 1.7, -2.0], look: [8.8, 1.35, -8.0], fov: 56, yer: [[8.6, -8.75, "stand"], [8.0, -6.6, "stand"]] },
  { isik: "gunduz", pos: [8.0, 1.8, 9.2], look: [8.0, 1.9, 0], fov: 58, yer: [[6.6, 1.6, "stand"], [10.4, 1.4, "stand"]] },
  { isik: "gunbatimi", pos: [-9.5, 1.8, 6.4], look: [6, 2.6, 1.2], fov: 58, yer: [[-5.2, 1.8, "stand"], [-3.6, 2.2, "stand"]] },
  { isik: "gunduz", pos: [-7, 8.6, 9.6], look: [3.5, 1.8, 0.6], fov: 60, yer: [[0, 1.6, "stand"], [3, 2, "stand"]] },
  { isik: "gunduz", pos: [203.2, 1.75, -0.5], look: [199.3, 1.15, -3.6], fov: 62, yer: [[200.4, -2.9, "stand"], [198.4, -2.7, "stand"]], y: 0 },
  { isik: "ic_soguk", pos: [197.2, 1.7, -0.5], look: [201.4, 1.2, -3.4], fov: 62, yer: [[201.2, -2.6, "stand"], [199.9, -2.9, "stand"]], y: 0 },
];
export const VITRIN_KARE = L.length * 10;
const V: Video = {
  ad: "vitrin", toplam: VITRIN_KARE, kelimeler: [], cekimler: cekimListesi(L.map((_, i) => [(i + 1) * 10, 0])),
  isik: Object.fromEntries(L.map((g, i) => [i + 1, g.isik])), kameralar: Object.fromEntries(L.map((g, i): [number, CamKey[]] => [i + 1, [{ f: 0, s: () => ({ pos: g.pos, look: g.look, fov: g.fov }) }]])),
  odak: () => ({ cInf: 4 }), setler: { orta: "ev", kafe: true }, ozelSetler: [buildOfis],
  sahne: (c, f, cam) => { const out = bosSahne(L[c - 1].isik); L[c - 1].yer.forEach(([x, z, mode], i) => front(out, cam, `k${(c * 3 + i * 5) % 12}`, f, x, L[c - 1].y ?? SW, z, { mode, expr: i ? "smile" : "grin", facing: i % 2 ? 1 : -1 })); return out; },
};
export const Vitrin: React.FC = () => <Oynatici V={V} ses={null} />;
