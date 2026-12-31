// plan.js : cekim listesi. Her cekim, w. kelimenin baslangicindan .09 sn once kesilir (kesme sozun hemen onunde).
// [cekim no, kelime sirasi | 't:saniye']. Cizim fonksiyonu: c01(lt, dur, t) … c65(lt, dur, t), cekimler/ klasorunde
const PLAN = [
  // kanca (a1_kanca.js, a1_vurus.js)
  [1, 't:0'], [59, 't:1.6'], [60, 't:2.08'], [2, 4], [61, 8], [3, 't:4.28'], [4, 10], [5, 14], [63, 't:7.26'], [6, 16], [7, 19], [64, 't:9.7'], [65, 't:10.25'], [8, 22], [9, 26], [10, 28],
  // a2_ayniyil.js : ayni yil dogan iki cocuk
  [11, 31], [12, 37], [13, 43], [14, 46], [15, 49], [16, 52], [17, 54], [18, 57], [19, 58], [20, 60], [21, 63], [22, 65],
  // a3_yasak.js : yangin ve yasak
  [23, 67], [24, 70], [25, 74], [26, 77], [27, 81], [28, 84], [29, 88], [30, 90], [31, 92], [32, 95],
  // a3_yasak.js, a4_berber.js : berber dukkani + kilik degistiren padisah
  [33, 99], [34, 102], [35, 105], [36, 109], [37, 117], [38, 120], [39, 122], [40, 123], [41, 126], [42, 129], [43, 131],
  // a4_berber.js, a5_gece.js : gece gelen musteri ve son
  [44, 133], [45, 137], [46, 141], [47, 143], [48, 147], [49, 149], [50, 151], [51, 155], [52, 157], [53, 159], [54, 161], [55, 167], [56, 169], [57, 172], [58, 177],
];
const CUT = PLAN.map(([n, w]) => typeof w === 'string' ? +w.slice(2) : +(WORDS[w].s - .09).toFixed(3));
