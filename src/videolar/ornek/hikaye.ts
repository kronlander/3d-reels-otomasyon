// ORNEK: "Bu dükkanın önünde her gece uzun bir kuyruk oluyor." Zaman çizelgesi, kameralar, ışık, set hareketleri.
// Her şey karenin saf fonksiyonudur (30 kare = 1 sn); zamanlar zaman.ts'ten gelir.
import { Video, CamKey, cekimListesi, push, move, at, smooth, glide, lerp } from "../../motor/core";
import { DUKKAN, USTA, OTOBUS_Z } from "../../setler/olculer";
import { sahne } from "./sahne";
import { W, TOPLAM, BITIS, ISIK, COCUK, otobusX } from "./zaman";
import kelimeler from "./kelimeler.json";

const D = DUKKAN[1].cx;                                        // orta dükkanın ekseni (x = -0.8)

const B = (n: number) => (n < 2 ? 0 : BITIS[n - 2]);           // n. çekimin başladığı kare

const K: Record<number, CamKey[]> = {
  // 1 HOOK: kuyruğun sonundan başına doğru kayar, en önde çocuk ve kapalı dükkan
  1: [{ f: 0, s: (f) => move({ pos: at(6.9, 1.75, 5.9), look: at(5.0, 1.45, 1.0), fov: 50 }, { pos: at(1.9, 1.75, 5.9), look: at(-0.1, 1.5, 0.8), fov: 52 }, f, -4, BITIS[0] + 4) }],
  // 2: kepenk ve KAPALI levhası
  2: [{ f: B(2), s: (f) => push(at(D + 0.9, 1.7, 4.6), at(D + 0.1, 1.95, 0.2), f, B(2), 0.006, { fov: 46, roll: 0.006 }) }],
  // 3: yoldan geçenler kuyruğun sonuna giriyor
  3: [{ f: B(3), s: (f) => push(at(8.9, 1.75, 6.7), at(7.0, 1.35, 1.5), f, B(3), 0.003, { fov: 52, roll: -0.005 }) }],
  // 4: iki kişi birbirine bakıyor: "?"
  4: [{ f: B(4), s: (f) => push(at(2.2, 1.6, 5.1), at(2.0, 1.62, 1.5), f, B(4), 0.004, { fov: 42, roll: 0.005 }) }],
  // 5: kepenk kalkıyor
  5: [{ f: B(5), s: (f) => push(at(-2.9, 2.0, 5.6), at(D + 0.05, 1.75, -0.6), f, B(5), 0.004, { fov: 50, roll: 0.004 }) }],
  // 6: ustanın gözünden kalabalık: herkes ona bakıyor
  6: [{ f: B(6), s: (f) => push(at(D + 0.15, 1.75, -0.72), at(D + 0.05, 1.5, 1.6), f, B(6), 0.003, { fov: 70, roll: -0.005 }) }],
  // 7: ustanın yüzü: donup kalıyor
  7: [{ f: B(7), s: (f) => push(at(D + 0.75, 1.65, 1.35), at(D + 0.35, 1.62, -1.0), f, B(7), 0.004, { fov: 40, roll: 0.006 }) }],
  // 8 AÇIKLAMA: çocuktan durağa kayar
  8: [{ f: B(8), s: (f) => move({ pos: at(-1.3, 1.45, 4.6), look: at(-1.7, 1.15, 1.75), fov: 40 }, { pos: at(-1.9, 1.7, 6.6), look: at(-2.45, 1.65, 1.9), fov: 46 }, f, W.sadece - 14, W.otobus + 10) }],
  // 9: otobüs geliyor, çocuk biniyor (kaldırımdan, kuyruk solda otobüs sağda)
  9: [{ f: B(9), s: (f) => push(at(-7.4, 1.9, 1.5), at(-2.2, 1.35, 2.7), f, B(9), 0.0025, { fov: 52, roll: -0.004 }) }],
  // 10 SON: yukarıdan; kuyruk hâlâ orada, usta tezgahta
  10: [{ f: B(10), s: (f) => { const k = glide((f - B(10)) / 80); return { pos: at(lerp(0.4, 1.5, k), lerp(2.6, 5.2, k), lerp(6.8, 9.4, k)), look: at(lerp(0.0, 1.1, k), lerp(1.4, 1.75, k), 0.6), fov: 54 }; } }],
};

export const VIDEO: Video = {
  ad: "ornek", toplam: TOPLAM, kelimeler,
  cekimler: cekimListesi(BITIS.map((b, i): [number, number] => [b, [0, 4, 4, 4, 4, 4, 0, 5, 5, 6][i]])),
  isik: ISIK,
  kameralar: K,
  odak: (c) => c === 10 ? { cInf: 3 } : c === 6 ? { cInf: 10, focus: [D + 0.3, 1.4, 1.6] } : c === 7 ? { cInf: 16, focus: USTA(1) } : c === 4 ? { cInf: 14 } : c === 9 ? { cInf: 6, focus: COCUK } : { cInf: 8 },
  golge: (c) => ({ target: c === 3 ? [8.5, 0, 1.5] : c === 1 ? [3, 0, 1.5] : [0, 0, 1.5], half: 9 }),
  // 5. çekimde çocuk önde durur: altyazı yüzüne binmesin diye aşağı iner
  altyaziY: (f) => (f >= BITIS[3] && f < BITIS[4] ? 0.82 : 0.7),
  setler: { orta: "dukkan", tabelalar: ["BÜFE", "DÖNERCİ", "TOSTÇU"] },
  dukkanDurum: (c, f) => {
    const kapali = { kepenk: 1, isik: false }, k = 1 - smooth((f - (W.kepengi - 4)) / 30);
    return [kapali, c < 5 ? kapali : c === 5 ? { kepenk: k, isik: k < 0.98 } : { kepenk: 0, isik: true }, kapali];
  },
  dunya: (c, f, d) => {
    d.durak.visible = true;
    d.otobus.visible = c === 9; d.otobus.position.set(otobusX(f), 0, OTOBUS_Z);
  },
  sahne,
};
