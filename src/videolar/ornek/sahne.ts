// Çekim çekim sahneleme: kim nerede, hangi poz, hangi ifade, kelimeye bağlı efektler.
import { Expr } from "../../motor/toon";
import { Stage, CamInfo, sweat, sideOf } from "../../motor/kart";
import { bosSahne, canliYap, yuru, balon, bak, parilti } from "../../motor/yardim";
import { easeOut, lerp, clamp01 } from "../../motor/core";
import { USTA, SW } from "../../setler/olculer";
import { front } from "./karakterler";
import { W, ISIK, COCUK, KUYRUK } from "./zaman";
import kelimeler from "./kelimeler.json";

const [ux, uy, uz] = USTA(1);
const canli = canliYap(kelimeler, [], [{ who: "usta", f: W.kalabaligi + 6 }]);
const KIM = [5, 1, 10, 4, 2, 8, 6, 0, 9, 3, 7, 11];
const YUZ: Expr[] = ["smile_closed", "neutral", "smile", "stern"];

/** kuyruktaki n kişi: batıya, hafifçe yola dönük (yüzleri görünür); `ustaya` = hepsi tezgaha bakar. Üçte biri telefonda */
const kuyruk = (out: Stage, cam: CamInfo, f: number, n: number, atla: number[] = [], ustaya = false) => KUYRUK.slice(0, n).forEach(([x, z], i) => {
  if (atla.includes(i)) return;
  front(out, cam, `k${KIM[i]}`, f, x, SW, z, { mode: "stand", prop: i % 3 === 1 ? "phone" : i % 4 === 2 ? "hip" : null, k: 0.8, side: i % 2 ? 1 : -1, ...(ustaya ? bak(cam, x, z, ux, uz) : bak(cam, x, z, x - 1, z + 1.6)), expr: ustaya ? (i % 3 ? "smile" : "awe") : YUZ[(i + Math.floor((f + i * 17) / 55)) % 4] });
});
const cocuk = (out: Stage, cam: CamInfo, f: number, ifade: Expr = "whistle", x = COCUK[0], z = COCUK[2], yuruyor = false, hx = x - 1, hz = z + 1) =>
  front(out, cam, "cocuk", f, x, SW, z, { mode: yuruyor ? "stroll" : "stand", phase: yuru(Math.hypot(x - COCUK[0], z - COCUK[2]), 0.8), ...bak(cam, x, z, hx, hz), expr: ifade });

export const sahne = (c: number, f: number, cam: CamInfo): Stage => {
  const out = bosSahne(ISIK[c]);
  switch (c) {
    case 1: case 2:
      kuyruk(out, cam, f, 10); cocuk(out, cam, f);
      break;
    case 3: { // üç yaya sırayla gelip kuyruğun sonuna durur
      kuyruk(out, cam, f, 9);
      [0, 1, 2].forEach((j) => {
        const [hx, hz] = KUYRUK[9 + j], t = clamp01((f - (W.yoldan - 12 + j * 16)) / 46), x = lerp(hx + 4.2, hx, easeOut(t)), z = lerp(2.5, hz, t), yol = t < 1;
        front(out, cam, `k${KIM[9 + j]}`, f, x, SW, z, { mode: yol ? "stroll" : "stand", phase: yuru(x, 0.9), facing: sideOf(cam, x, z, x - 1, z), look: -0.4, expr: f < W.siraya + j * 5 ? "awe" : "smile" });
      });
      break;
    }
    case 4: { // iki komşu: omuz silkme + "?"
      kuyruk(out, cam, f, 8, [3, 4]);
      const [ax, az] = KUYRUK[3], [bx, bz] = KUYRUK[4], a = canli(f, 2, [[0, "neutral"], [W.kimse + 6, "nervous"]]), b = canli(f, 5, [[0, "stern"], [W.bilmiyor - 4, "dazed"]]);
      front(out, cam, `k${KIM[3]}`, f, ax, SW, az, { mode: "stand", prop: "shrug", ...a, facing: sideOf(cam, ax, az, bx, bz), look: 0.5 });
      front(out, cam, `k${KIM[4]}`, f, bx, SW, bz, { mode: "stand", prop: f >= W.bilmiyor - 4 ? "shrug" : null, ...b, facing: sideOf(cam, bx, bz, ax, az), look: -0.5 });
      balon(out, f, W.kimse + 4, W.bir, "?", ax + 0.28, SW + 1.98, az + 0.1, 0.5); balon(out, f, W.bilmiyor - 4, W.bir, "?", bx + 0.12, SW + 1.98, bz + 0.1, 0.5);
      break;
    }
    case 5: case 6: case 7: {
      kuyruk(out, cam, f, 9, [], c === 6); if (c === 6) cocuk(out, cam, f, "whistle", COCUK[0], COCUK[2], false, COCUK[0] + 1, COCUK[2] - 1); else cocuk(out, cam, f);
      const l = canli(f, 1, [[0, "smile"], [W.kalabaligi + 6, "shock"], [W.donup + 6, "dazed"]], "usta");
      if (c === 7 || (c === 5 && f > W.kepengi + 2)) front(out, cam, "usta", f, ux, uy, uz, { mode: "stand", prop: c === 5 ? "dance" : null, k: 0.25, look: 0.2, ...l });
      if (c === 7) sweat(out, f, W.donup + 8, ux + 0.2, SW + 1.62, uz + 0.1, 0.12);
      break;
    }
    case 8: // açıklama: çocuk durağa bakıyor; "otobüs" kelimesinde levha parlar
      kuyruk(out, cam, f, 6); cocuk(out, cam, f, f < W.sadece ? "whistle" : "smile");
      parilti(out, f, W.otobus, -3.0, SW + 2.35, 2.6, 0.5, 0.12);
      break;
    case 9: { // otobüs gelir, çocuk kapıya yürür
      kuyruk(out, cam, f, 9);
      const t = clamp01((f - W.cocuk) / 22), x = lerp(COCUK[0], -2.0, t), z = lerp(COCUK[2], 3.75, t);
      if (t < 1) cocuk(out, cam, f, "grin", x, z, t > 0, -2.0, 5);
      break;
    }
    case 10: // kuyruk yerinde, usta tezgahın arkasında
      kuyruk(out, cam, f, 12);
      front(out, cam, "usta", f, ux, uy, uz, { mode: "stand", prop: f > W.orada ? "shrug" : null, ...canli(f, 1, [[0, "dazed"], [W.orada, "nervous"]], "usta") });
      break;
  }
  return out;
};
