// plan.js : filmin sözü, ekran yazıları ve kesmeleri. Bütün film bu dosyaya bağlıdır: vuruşlar ve efektler saniyeyi buradan alır.

// BURASI DEĞİŞİR: ekranda görünen yazılar. İki kelimelik ad iki satır yazılır: ad: ['EVLİYA', 'ÇELEBİ']
const EKRAN = { ad: 'BEKÇİ', adAlt: '(yani sen)', sus: 'şşş…', fisilti: '“bekçi…”', bebek: 'SEN', bebekAlt: '0 yaşında' };

// BURASI DEĞİŞİR: kelime sıraları. zamanla.py çalışınca metni böyle yazar: Osmanlı'da[0] bekçi[1] olarak[2] doğsaydın,[3] …
// Soldaki adlar (ad, dogsaydin, koca…) etikettir: çekimler ve ses_yap.py onları bu adla arar. Yalnız metin değiştiyse adlara dokunmayın, sayıları değiştirin.
const SOZ = { ad: 1, dogsaydin: 3, koca: 4, fenerinle: 6, uyurdu: 7, ve: 8, gece: 10, biri: 13, fisildardi: 15, ama: 16, besikte: 18, bebeksin: 20 };

// BURASI DEĞİŞİR: [çekim no, başladığı kelime]. Çekim, kelimeden .09 sn önce başlar. Kelimeye bağlı olmayan kesme için 't:2.4' yazılır (saniye).
const PLAN = [
  [1, 't:0'],            // karanlıktan gelir, feneri kaldırır, adı çakılır
  [2, SOZ.dogsaydin],    // sopa taşa iner
  [3, SOZ.koca],         // mekân: ışıklar o geçtikçe söner
  [4, SOZ.fenerinle],    // yüz ve kahramanın eşyası
  [5, SOZ.ve],           // duvarda ikinci bir gölge
  [6, SOZ.biri],         // kulağına eğilen gölge
  [7, SOZ.fisildardi],   // gözler
  [8, SOZ.ama],          // beşikteki bebek
];

// ── buradan aşağısı her filmde aynı ──
const planHata = m => { window.hata = m; document.getElementById('bilgi').textContent = 'HATA: ' + m; throw new Error(m); };
for (const [ad, i] of Object.entries(SOZ)) if (!WORDS[i]) planHata(`plan.js: SOZ.${ad} = ${i}, ama metinde ${WORDS.length} kelime var (0–${WORDS.length - 1}). zamanla.py çıktısındaki sıraları SOZ satırına yazın.`);
const CUT = PLAN.map(([n, w]) => typeof w === 'string' ? +w.slice(2) : WORDS[w] ? +(WORDS[w].s - .09).toFixed(3) : planHata(`plan.js: ${n}. çekim ${w}. kelimeye bağlı, metinde o kadar kelime yok.`));
CUT.forEach((t, i) => { if (!(t < DUR) || (i && t <= CUT[i - 1])) planHata(`plan.js: ${PLAN[i][0]}. çekim ${t} saniyede başlıyor; çekimler sırayla ve film süresi (${DUR} sn) içinde olmalı.`); });
const AD_EN_ERKEN = .56, adAn = () => Math.max(kel(SOZ.ad), AD_EN_ERKEN);      // adın çakıldığı an. Ad metnin ilk kelimesiyse bile yüz aydınlanana kadar bekler
const cekimBas = no => CUT[PLAN.findIndex(p => p[0] === no)];      // çekimin başladığı saniye
