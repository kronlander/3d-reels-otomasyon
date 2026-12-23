# Motor rehberi (kod yazarken)

Bir video = `src/videolar/<ad>/` içinde 4 dosya. Her şey **karenin saf fonksiyonu** olmalı: `Math.random`, `Date`, durum saklama yok (kareler sırasız üretilir). 30 kare = 1 sn. Ölçüler metre. Örneğin tamamı kısa: `ornek/` dört dosyasını oku, onun kalıbıyla yaz.

## zaman.ts
`kb("kelime")` o kelimenin başladığı kare, `kb("kelime", 2)` ikinci geçişi; metindeki yazımla (ekleriyle) aranır. `BITIS` her çekimin bittiği kare, `TOPLAM = sesSonu(kelimeler) + 36`. Elle sabit kare yazma; kelimeye göre `W.x - 4` gibi yaz.

## hikaye.ts → `VIDEO: Video`
| alan | ne |
|---|---|
| `cekimler` | `cekimListesi([[bitiş, geçişKaresi], ...])`; geçiş 4-6 erime, 0 sert kesme |
| `isik` | çekim → `"gunduz" "gunbatimi" "gece" "gece_gec" "ic_sicak" "ic_soguk" "alarm"` |
| `kameralar` | çekim → `CamKey[]`; her anahtar `{ f, s: (f) => ({ pos, look, fov, roll }) }` |
| `odak` | `{ cInf, focus? }`: bulanıklık 0-16, odak noktası (boşsa bakılan nokta) |
| `golge` | `{ target, half }`: güneş/ay gölgesinin ortası ve yarı genişliği (8-12). Güneşli çekimde karenin gördüğü yere koy |
| `setler` | `{ orta: "dukkan" \| "ev" \| "duz", kafe?: true, tabelalar?: [sol, orta, sağ] }` |
| `ozelSetler` | `[buildOfis]` ya da kendi set fonksiyonların |
| `dukkanDurum` | çekim, kare → üç dükkan için `{ kepenk: 0 açık..1 kapalı, isik }` |
| `dunya(c, f, d)` | hareketli parçalar: `d.durak`, `d.otobus` (varsayılan gizli), ev: `d.kapiAcik/kapiKapali/aile/eski/ocak`, kafe: `d.door`, kendi `dyn` parçaların; `.visible`, `.position`, `.rotation` ver |
| `altyaziY` | altyazının dikey yeri (0.7); yüz kapanıyorsa o karelerde 0.8 |

**Kamera yardımcıları:** `push(pos, look, f, f0, 0.004, { fov })` yavaş yaklaşma · `move(A, B, f, f0, f1)` iki poz arası kayma/vinç · dikey kadrajda `fov` yakın 38-46, orta 46-52, geniş 54-66. İnsan boyu 1.7 m; göz hizası y ≈ 1.6. Orta plan için kamera kişiden 3-4 m, yüz için 2-2.5 m uzakta.

**Yön:** x sağa (doğu), y yukarı, z izleyiciye (güney). Cepheler z = 0'da; kuzey kaldırım z 0-3, yol 3-10, güney kaldırım 10-13. Sokağı z 5-10'dan kuzeye bakarak çek.

## Hazır setler (görmek için `npm run kare -- vitrin 5,15,25,35,45,55,65,75,85,95`)
Bütün ölçüler `src/setler/olculer.ts`'te: kopyalama, içe aktar.
| set | nerede | kullanışlı noktalar |
|---|---|---|
| sokak (hep var) | x -70..70 | kaldırımda karakter `y = SW`, z 1-2.5; `DURAK`, `OTOBUS_Z`; arabalar gündüz kendiliğinden geçer |
| dükkanlar `orta:"dukkan"` | x -5.6..4 | `DUKKAN[i].cx`, `USTA(i)` tezgah arkası, müşteri z ≈ 1-1.8 |
| ev `orta:"ev"` | x -3.85..3.85, z -5.4..0 | `EV.rug` (halı), `EV.sofa`, `EV.table` (iki sandalye x ±0.78), `EV.stove`; içeride `y = SW` |
| kafe `kafe:true` | x 4.3..11.7, z -9.7..-0.3 | `MASALAR`, `SANDALYELER` (`mode:"chair"`), `BAR` (barista z -8.75), içeride `y = SW` |
| ofis `ozelSetler:[buildOfis]` | x 196..204, z -6..0 | `OFIS.masalar`, `OFIS.toplanti`, `OFIS.kahve`; içeride `y = 0` |

Aynı anda yalnız bir `orta`. İç mekanda kamera odanın içinde kalmalı (duvar sınırından en az 0.3 m içeride).

### Dükkanı başka bir mesleğe çevirmek
`tabelalar` ile adı değişir. İç eşya için videonun klasörüne küçük bir `buildX` yaz, `ozelSetler`'e ekle: tezgahın üstüne (y = `TEZGAH.h`, z -0.5..-0.1) ve önündeki kaldırıma (z 0.3-0.8) mesleğin eşyasını koy; dönen şişi `dunya` içinde `d.sis1.visible = false` yap, önüne kendi rafını koy; menü tahtasının önüne (y `SW + 2.25`, z `-DUKKAN_D + 0.04`, 1.5 x 0.87) kendi tahtanı as.

### Yeni set
`src/setler/ofis.ts`'i videonun klasörüne kopyala ve değiştir; `BOS_ALAN` (x 185-215, z -25..10) içinde kur; ışıklarına `"ozel"` etiketi ver (her ışık durumunda yanar).
- `roomShell(b, G, oda, malzemeler, { back: [pencere] })` kapalı oda · `b.box(G, malzeme, x0, x1, y0, y1, z0, z1)` · `b.cyl(G, m, x, y0, z, r, h)` · `b.picture(G, canvas, x, y, z, en, boy, yön, { unlit, emissive, transparent })` afiş/tabela/ekran
- Malzeme: `b.col("#renk")`, `b.pbr("anahtar", "doku", { tint, rep })`; dokular: laminate_floor_02, wood_floor_worn, painted_plaster_wall, red_brick_03, asphalt_02, wood_table_001, dark_wooden_planks, white_stucco, clay_roof_tiles, herringbone_pavement, damaged_plaster, wood_planks_grey, concrete_floor
- Yazılı yüzey: `paint("benzersiz-anahtar", en, boy, (g, r, w, h) => { ... })` + `txt(g, "YAZI", x, y, punto, renk, { maxW })`. Anahtar benzersiz olmalı.
- Hazır 3D model: `b.kitAt(G, "model", { h: boy } | { w: en }, x, y, z, yön, { malzeme: "#renk" })`. Renklenen malzeme adları: mobilya `wood, woodDark, metal, metalDark, metalLight, carpet, carpetWhite, carpetDarker, carpetBlue, lamp, plant, glass`; doğa `leafsGreen, woodBark, grass, colorRed, colorYellow, colorPurple` (çiçek başları). Yiyecek ve arabalar kendi dokusuyla gelir, renklenmez. Yüklü adlar `src/motor/kit.ts` başındaki listelerde. `public/kits/{furniture,food,car,nature}` içinde 400 model var; listede olmayan birini kullanacaksan adını o listeye ekle (motorda izin verilen tek değişiklik).
- Sokağa bina eklemek: `building()` (`src/setler/sokak.ts`). Hareketli parça: `fixed(new THREE.Group())` yap, `dyn`'e koy, `dunya` içinde oynat.
- Oda canlı dursun: 10-20 eşya, bir pencere ya da kapı, duvarda 2-3 şey, bir bitki, bir sıcak lamba.

## karakterler.ts
`export const { front, side } = kadro({ ad: { ...kıyafet }, ...KALABALIK })` (kalabalık: k0..k11).
| | seçenekler |
|---|---|
| temel | `jacket` (üst rengi), `pants`, `boots`, `skin`, `build: "adult" \| "stout" \| "kid"`, `tee: true` (düğmesiz), `dress` |
| saç | `hat: "hair"` + `hair` rengi + biri: `long, wavy, curly, bob, pony, braid, bun, fringe, messy, mop, buzz` |
| şapka | `hat: "cap" \| "beanie" \| "chef" \| "bucket" \| "fedora" \| "tophat" \| "bonnet"` + `cap` rengi (chef hariç); `beret`, `bandana`, `turban` |
| yüz | `glasses`, `shades` (renk), `moustache`, `stache`, `beard`, `lashes` |
| üst | `hood` (kapüşonlu), `inner` (açık ceket içi), `apron` + `apronText: ["", ""]`, `waist` (bel önlüğü), `vest`, `tie`, `bow`, `scarf: [a, b]`, `stripes`, `fur`, `gown`, `leather`, `chest` (göğüs yazısı) |
| eşya | `backpack`, `bag`, `tote`, `headphones` (boyunda), `cans` (başta), `lanyard`, `chain`, `pencil`, `rag`, `curlers` |
| alt | `wide` (bol paça), `cargo`, `chunky` (kalın ayakkabı) |
Renk isteyenler hex metin, diğerleri `true`.

## sahne.ts
`front(out, cam, "ad", f, x, y, z, { ...poz })` karakteri koyar; `side(...)` yandan yürüyüş.
- **mode:** `stand` ayakta · `stroll` yürüyor (`phase: yuru(mesafe)`) · `march` koşuyor (`knee: 1.3, swingAmp: 1`) · `chair` sandalyede · `sit` yerde/sekide
- **prop (el hareketi):** `phone, phone1` (yürürken), `selfie, type, write, cup, mug, drink` (`drink: "coffee" | "cay" | "simit" | ...`), `fork, chips, tray, carry, offer, hold, envelope, folder` (`doc: "YAZI"`), `sign, point, clap, shrug, chin, hip, cross, ear, mic, guitar, dance, frame, stamp, chalk`. `side: -1 | 1` hangi el, `k: 0..1` hareketin ilerlemesi.
- **expr (ifade):** `neutral, smile, smile_closed, grin, laugh, smug, snob, wink, awe, shock, nervous, pained, sad, cry, wail, grumpy, stern, dazed, eyeroll, relief, yawn, talk, whistle`
- **Yön:** `...bak(cam, x, z, hedefX, hedefZ)` karakteri hedefe çevirir (gerekirse sırtını gösterir). Yüz görünsün istiyorsan hedefi kameraya doğru kaydır. `facing: -1 | 0 | 1`, `look: -1..1`, `headTilt` derece.
- **Canlılık:** `canliYap(kelimeler, VURGU, SOK)` → `canli(f, tohum, [[0, "smile"], [W.x, "shock"]], "ad")`; dönen nesneyi poza yay (`...l`). `VURGU: [{ who, a, b }]` o aralıkta kaş/el vurgusu, `SOK: [{ who, f }]` tek büyük sıçrama. Konuşan karakter: `talkK: konus(f, a, b)`.
- **Efekt:** `sweat(out, f, f0, x, y, z)`, `tearDrops`, `burst` (vuruş), `parilti`, `glowAt`, `balon(out, f, f0, f1, "YAZI", x, y, z)`. Baş üstü y ≈ zemin + 1.95, yüz ≈ zemin + 1.5.
- **Kendi efekt kartın:** `out.fx.push({ key, cw, ch, draw: (p) => { const g = p.g; ... }, x, y, z, w, h })`. `key` çizimin içeriğiyle değişmeli (aynı key = aynı resim). Hazır çizimler: `src/motor/fx2d.ts` (`fxHeart, fxCheck, fxSuitcase, fxSmoke, fxLeaf...`).
- Karakterin önüne geçen eşya (masa, tezgah) için karakterin z'sini eşyanın arkasına koy; derinlik kendiliğinden çözülür.

## Deneme kareleri
- `npm run kare -- <ad> 40,120 0.4`. Serbest kamera (yalnız Mac/Linux terminali): 4. değer `'{"dbgCam":{"pos":[0,3,9],"look":[0,1,0],"fov":50}}'`, karaktersiz `'{"nocast":true}'`.
- Canlı önizleme isteyen kullanıcı için: `npm run studyo` (tarayıcıda açılır).
