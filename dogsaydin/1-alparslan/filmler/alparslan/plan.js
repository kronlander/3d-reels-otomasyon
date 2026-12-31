// plan.js: çekim listesi. Her çekim bir kelimeye bağlıdır ve o kelimeden 0,09 saniye önce başlar (kesme, sözün hemen önünde).
// [çekim no, kelime numarası | 't:saniye'].  Çizim fonksiyonları: c01(lt, dur, t) … c53(lt, dur, t), cekimler/ klasöründe.
const PLAN = [
  // kanca (a1_kanca.js)
  [1, 't:0'], [2, 3], [3, 8], [4, 11], [5, 13], [6, 19], [7, 21], [8, 25], [9, 26], [10, 28],
  // çocukluk (a2_cocukluk.js)
  [11, 31], [12, 34], [13, 37], [14, 41], [15, 44], [16, 47], [17, 51], [18, 55], [19, 59], [20, 62], [21, 64],
  // Malazgirt (a3_malazgirt.js)
  [22, 68], [23, 72], [24, 79], [25, 83], [26, 88], [27, 91], [28, 95], [29, 99], [30, 103], [31, 107],
  // esir imparator ve Ceyhun (a4_esir.js)
  [32, 109], [33, 113], [34, 114], [35, 116], [36, 119], [37, 125], [38, 127], [39, 130], [40, 133], [41, 139],
  // Yusuf ve son (a5_son.js)
  [42, 144], [43, 150], [44, 151], [45, 154], [46, 157], [47, 159], [48, 't:77.95'], [49, 163], [50, 164], [51, 167], [52, 171], [53, 175],
];
const CUT = PLAN.map(([n, w]) => typeof w === 'string' ? +w.slice(2) : +(WORDS[w].s - .09).toFixed(3));
