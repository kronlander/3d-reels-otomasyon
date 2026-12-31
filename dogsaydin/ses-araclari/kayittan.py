"""Bitmiş ses kaydından kelime zamanları (faster-whisper, kendi bilgisayarınızda çalışır, ses dışarı gitmez).

Tek başına çalıştırılmaz, zamanla.py çağırır:
    python ses-araclari/zamanla.py 2-kahveci/filmler/benim-filmim --ses

dinle(ses, satirlar, model) → zamanla.tahmin() ile aynı yapı: [{sec, text, start, end, words: [{w, start, end}]}, …]
Kelimelerin yazılışı ve sayısı hep metinden gelir, kayıttan yalnız zamanlar alınır. Böylece plan.js'teki kelime numaraları kaymaz.
model: small (yaklaşık 500 MB) ya da medium (yaklaşık 1,5 GB, daha yavaş, daha iyi duyar). Yalnız ilk kullanımda iner."""
import difflib
import os
import re
import sys

HZ, ADIM = 16000, 320; SN = ADIM / HZ                                 # 20 ms'lik adımlar
UNLU = set('aeıioöuüâîû')


def yalin(s): return re.sub(r'[\W_]', '', s.replace('İ', 'i').replace('I', 'ı').lower())
def agirlik(w): return max(1, sum(c in UNLU for c in yalin(w)))       # hece sayısı


def yukle(ad):
    try:
        import numpy                                                  # noqa: F401
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('HATA: Kaydı dinlemek için faster-whisper gerekli, bu Python\'da kurulu değil.\n'
                 '  Kurmak için:       %s -m pip install faster-whisper\n'
                 '  Kurmadan denemek:  komutu --ses olmadan çalıştırın, zamanlar okuma hızından tahmin edilir.' % ('"%s"' % sys.executable if ' ' in sys.executable else sys.executable))
    try: return WhisperModel(ad, device='cpu', compute_type='int8', local_files_only=True)
    except Exception: pass                                            # model bu bilgisayarda daha yok
    boy = {'small': 'yaklaşık 500 MB', 'medium': 'yaklaşık 1,5 GB'}.get(ad, 'boyutu modele göre değişir')
    print('"%s" konuşma modeli bu bilgisayarda yok, şimdi inecek (%s). Yalnız ilk kullanımda olur…' % (ad, boy), flush=True)
    try: return WhisperModel(ad, device='cpu', compute_type='int8')
    except Exception as h:
        sys.exit('HATA: "%s" modeli indirilemedi. İnternet bağlantısını ve model adını denetleyin (small ya da medium).\n  Ayrıntı: %s' % (ad, str(h).strip().splitlines()[0][:200]))


def dinle(ses, satirlar, model='small'):
    if not os.path.isfile(ses): sys.exit('HATA: Ses dosyası bulunamadı: %s' % ses)
    M = yukle(model)
    import numpy as np
    from faster_whisper import decode_audio
    try: x = decode_audio(ses, sampling_rate=HZ)
    except Exception as h: sys.exit('HATA: %s açılamadı. Bir mp3, wav ya da m4a dosyası verin.\n  Ayrıntı: %s' % (ses, h))
    sure = len(x) / HZ
    if sure < 1: sys.exit('HATA: %s boş ya da bir saniyeden kısa.' % ses)
    print('dinleniyor: %s (%.1f sn), model %s…' % (os.path.basename(ses), sure, model), flush=True)
    metin = [(i, w) for i, (_, s) in enumerate(satirlar) for w in s.split()]
    parca, _ = M.transcribe(x, language='tr', word_timestamps=True, condition_on_previous_text=False)
    duyulan = [(w.word.strip(), float(w.start), float(w.end)) for p in parca for w in p.words if yalin(w.word)]
    if not duyulan: sys.exit('HATA: %s içinde konuşma duyulmadı.' % ses)

    db = 20 * np.log10(np.sqrt(np.mean(x[:len(x) // ADIM * ADIM].reshape(-1, ADIM) ** 2, axis=1)) + 1e-7)
    sesli = np.flatnonzero(db > max(np.percentile(db, 95) - 32, -55))

    def bol(v, ara): return np.split(v, np.flatnonzero(np.diff(v) > ara) + 1)

    def daralt(a, b):
        v = sesli[(sesli >= round(a / SN)) & (sesli < b / SN)]
        if not len(v): return a, b
        G = bol(v, 3); tepe = max(db[g].max() for g in G)             # 0,06 sn'den uzun boşluklarda böl
        while db[G[0]].max() < tepe - 14: G.pop(0)                    # baştaki kısık parça bu kelimenin değil
        g = max(bol(np.concatenate(G), 9), key=lambda q: (10 ** (db[q] / 10)).sum())       # içinde gerçek durak (0,18 sn) varsa gür yan kalır
        return float(g[0] * SN), float(min(b, (g[-1] + 2) * SN))

    def paylas(kel, a, b):                                            # a–b arasındaki sesli süreyi hece sayısına göre bölüştür
        v = sesli[(sesli >= round(a / SN)) & (sesli < b / SN)]; top = sum(map(agirlik, kel)); out, n = [], 0
        for w in kel:
            p, n = n / top, n + agirlik(w); q = n / top
            if len(v) >= 2 * len(kel): out.append((float(v[min(len(v) - 1, int(p * len(v)))] * SN), float((v[min(len(v), max(1, round(q * len(v)))) - 1] + 1) * SN)))
            else: out.append((a + (b - a) * p, a + (b - a) * q))
        return out

    # Duyulan kelimeleri metindeki kelimelerle eşle. Harfi olmayan parçalar (tek başına "…" gibi) eşlemeye girmez, sonra yerleşir.
    no = [i for i, (_, w) in enumerate(metin) if yalin(w)]; zaman, tutmayan = [None] * len(metin), 0
    if not no: sys.exit('HATA: metin.txt içinde okunacak kelime yok.')
    esle = difflib.SequenceMatcher(None, [yalin(metin[i][1]) for i in no], [yalin(d[0]) for d in duyulan], autojunk=False)
    for tur, a0, a1, b0, b1 in esle.get_opcodes():
        if a1 == a0: continue
        if a1 - a0 == b1 - b0: Z = [d[1:] for d in duyulan[b0:b1]]    # aynı sayıda: kelime kelime (yanlış duyulmuş olsa da)
        elif b1 > b0: Z = paylas([metin[i][1] for i in no[a0:a1]], duyulan[b0][1], duyulan[b1 - 1][2])         # "1071" ile "bin yetmiş bir" gibi
        else: Z = paylas([metin[i][1] for i in no[a0:a1]], duyulan[b0 - 1][2] if b0 else 0., duyulan[b0][1] if b0 < len(duyulan) else sure)
        tutmayan += (a1 - a0) * (tur != 'equal')
        for i, z in zip(no[a0:a1], Z): zaman[i] = z

    # Model kelime sınırını çoğu kez duraktan önceye koyar. Yakındaki en uzun sessizliği bul: önceki kelime orada biter, sonraki orada başlar.
    P = bol(sesli, 3); sus = [((p[-1] + 1) * SN, q[0] * SN) for p, q in zip(P, P[1:])]
    for i, j in zip(no, no[1:]):
        (a0, a1), (b0, b1) = zaman[i], zaman[j]; enaz, uzak = (.10, .15) if metin[i][1][-1].isalnum() else (.06, .30)   # noktalamadan sonra durak beklenir
        S = [q for q in sus if q[1] - q[0] >= enaz - 1e-6 and (a0 + a1) / 2 <= q[0] <= b0 + uzak and q[1] < b1 - .04]
        if S: q = max(S, key=lambda q: q[1] - q[0]); zaman[i], zaman[j] = (a0, float(q[0])), (float(q[1]), b1)
    for i in no: zaman[i] = daralt(*zaman[i])
    t = 0.
    for i, z in enumerate(zaman):                                     # zaman geri gitmesin, boş kalan yer dolsun
        a, b = z or (t, t); a = max(a, t); b = max(b, a + .02); zaman[i] = (round(a, 3), round(b, 3)); t = b
    if tutmayan: print('  %d kelime metindekinden farklı duyuldu. Yazılışları metinden, zamanları yaklaşık.' % tutmayan)
    if tutmayan > len(no) / 4: print('  UYARI: Metin ile kayıt pek uyuşmuyor. Kayıtta okunan metin bu mu? Değilse metin.txt dosyasını düzeltin. --model medium ile de deneyin.')
    out, n = [], 0
    for bolum, s in satirlar:
        W = [{'w': w, 'start': zaman[n + j][0], 'end': zaman[n + j][1]} for j, w in enumerate(s.split())]; n += len(W)
        out.append({'sec': bolum, 'text': s, 'start': W[0]['start'], 'end': W[-1]['end'], 'words': W})
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); print(__doc__)
