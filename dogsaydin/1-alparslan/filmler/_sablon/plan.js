// plan.js: filmin çekim listesi. Saniye yazılmaz; her şey bir KELİMEYE bağlanır. Metin ya da ses değişince kesmeler kendiliğinden kayar.

// BURASI DEĞİŞİR: önemli kelimelerin numaraları (zamanla.py yazdırır). Çekimler, vuruşlar ve ses efektleri yalnız bu adları kullanır,
// yani metin değişince önce bu listeyi düzeltin. Kendi filminizde yeni adlar ekleyin, kullanmadığınızı silin.
const SOZ = { ulak: 2, firtina: 5, tek: 6, dalardin: 8, elindeki: 9, mektup: 10, savas: 12, durdu: 13, ama: 14, simdilik: 15, bir: 16, bebek: 17 };

// BURASI DEĞİŞİR: [çekim no, SOZ adı]. Çekim, o kelimeden 0,09 saniye önce başlar. İlk çekim hep 't:0' (filmin 0. saniyesi).
// Çekim 4 → cekimler.js içindeki c04(lt, sure, t) fonksiyonu.
const PLAN = [
  [1, 't:0'],          // güneşin içinden bir atlı çıkar
  [2, SOZ.ulak],       // kahraman, adı çakılır
  [3, SOZ.firtina],    // toz duvarına dörtnala
  [4, SOZ.dalardin],   // yüz, çok yakın
  [5, SOZ.elindeki],   // el ve mektup
  [6, SOZ.savas],      // iki ordu, ortada o
  [7, SOZ.ama],        // sert karşıtlık: sakin sabah, oba
  [8, SOZ.bir],        // beşikteki bebek
];

// Buradan aşağısı değişmez: kesme saniyelerini hesaplar, yanlış numarada anlaşılır bir hata verir.
const CUT = PLAN.map(([n, w]) => {
  if (typeof w === 'string') return +w.slice(2);
  if (!WORDS[w]) { window.hata = `plan.js: çekim ${n}, ${w} numaralı kelimeye bağlı ama metinde 0–${WORDS.length - 1} arası kelime var. SOZ listesini düzeltin.`; return 0; }
  return +(WORDS[w].s - .09).toFixed(3);
});
CUT.forEach((s, i) => { if (i && s <= CUT[i - 1] && !window.hata) window.hata = `plan.js: çekim ${PLAN[i][0]}, bir önceki çekimden önce başlıyor (${s} sn). SOZ numaralarının sırası yanlış.`; });
