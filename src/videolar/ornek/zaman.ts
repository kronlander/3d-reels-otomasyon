// Zamanlar ve yerler: hikaye.ts (kamera) ile sahne.ts (oyuncular) buradan okur.
// Kareler kelimelerden hesaplanır (30 kare = 1 sn): ses değişince `npm run ses` yeterli, görüntü yeni sese kendisi uyar.
import { Isik, V3, kelimeBul, sesSonu, lerp, easeOut } from "../../motor/core";
import { SW } from "../../setler/olculer";
import kelimeler from "./kelimeler.json";

const kb = kelimeBul(kelimeler);
/** kilit kelimelerin başladığı kareler */
export const W = {
  ama: kb("ama"), yoldan: kb("yoldan"), siraya: kb("sıraya"), kimse: kb("kimse"), bilmiyor: kb("bilmiyor"), bir: kb("bir", 2), kepengi: kb("kepengi"),
  kalabaligi: kb("kalabalığı"), donup: kb("donup"), meger: kb("meğer"), sadece: kb("sadece"), otobus: kb("otobüs"), otobus2: kb("otobüs", 2), cocuk: kb("çocuk", 2), kuyruk2: kb("kuyruk", 2), orada: kb("orada"),
};
export const TOPLAM = sesSonu(kelimeler) + 36;
/** her çekimin bittiği kare */
export const BITIS = [W.ama - 3, W.yoldan - 4, W.kimse - 4, W.bir - 5, W.kalabaligi - 2, W.donup - 2, W.meger - 6, W.otobus2 - 4, W.kuyruk2 - 4, TOPLAM];
export const ISIK: Record<number, Isik> = { 1: "gece", 2: "gece", 3: "gece", 4: "gece", 5: "gece", 6: "gece", 7: "ic_sicak", 8: "gece", 9: "gece", 10: "gece" };

/** kuyruk: en öndeki çocuk + arkasındakiler (doğuya doğru), batıya bakarlar */
export const COCUK: V3 = [-1.75, SW, 1.75];
export const KUYRUK: [number, number][] = Array.from({ length: 12 }, (_, i) => [-0.75 + i * 0.78, 1.5 + (i % 2 ? 0.22 : -0.08)]);
/** otobüsün burnu: sağdan girer, "çocuk" kelimesinden önce durakta durur */
export const otobusX = (f: number) => lerp(17, -3.35, easeOut((f - (W.otobus2 - 8)) / (W.cocuk - W.otobus2 + 4)));
