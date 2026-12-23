// Oyuncu kadrosu. Kimlik = saç/şapka + bir-iki ayırt edici eşya + renk. Bütün kıyafet seçenekleri: rehber/motor.md
import { kadro } from "../../motor/kart";
import { KALABALIK } from "../../motor/yardim";

export const { front, side } = kadro({
  /** dönerci ustası: beyaz aşçı şapkası, turuncu önlük, bıyık */
  usta: { jacket: "#f6f3ec", tee: true, apron: "#f08a2c", apronText: ["", ""], pants: "#2a2a3a", boots: "#2a2226", hat: "chef", hair: "#3a2a20", moustache: "#2a1e1e", skin: "#fff3e8" },
  /** en öndeki çocuk: mavi kapüşonlu, kırmızı şapka, kulaklık, sırt çantası */
  cocuk: { jacket: "#3a6ad8", hood: "#3a6ad8", pants: "#2a2a3a", boots: "#f4f1ea", hat: "cap", cap: "#e8443a", backpack: "#f2c230", build: "kid", skin: "#fff3e8" },
  ...KALABALIK,
});
