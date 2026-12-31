"""python tools/film.py [--film ad] [--jobs 4]          filmin tamamı: gereken çekimleri çizer, sesle birleştirir → filmler/<ad>/out/<ad>.mp4

  --onizleme        hızlı deneme: her dördüncü kare, yarı boy, sesli → out/<ad>_onizleme.mp4   (--adim 8 daha da hızlı)
  --altyazi         anlatılan cümleyi alta yazar (seslendirme yokken).  Birleştirirken konur, çekimler yeniden çizilmez
  --only k3,k4      yalnız bu çekimleri (yeniden) çizer, birleştirmez        --temiz   çizmeden önce onların cache/ dosyalarını siler
  --assemble        çizmez, yalnız birleştirir.  --only ile birlikte: çizer, sonra birleştirir
  --part kanca      yalnız kanca (kr/zaman.py içindeki HOOK) → out/<ad>_kanca.mp4
  --sessiz          ses eklemez          --crf 14   kalite (küçük = iyi, büyük dosya)          --out YOL   başka bir çıkış dosyası

Çekimler aynı anda, tek işçi havuzunda çizilir (tools/havuz.py) → out/<çekim>.mkv.  Yeniden çalıştırınca yalnız eskiyenler çizilir: kodu, zamanı ya da
yazısı değişenler (tools/taze.py dosyaların içeriğine bakar) ve yarım kalanlar.  Başka çekimlerin videosunu okuyan çekimler
(kr/zaman.py içindeki KAYNAK, örneğin geri sarma) en sona kalır.  Ses: ses/miks.wav varsa o, yoksa ses/miks.mp3."""
import os
import sys
import time
import argparse
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortam                                                    # noqa: E402
import taze                                                     # noqa: E402
ROOT = ortam.kur()                                              # filmler/<film>, motor da sys.path'te
FILM = os.path.basename(ROOT).lstrip('_')
ONIZLEME = os.path.join('out', 'onizleme')


def _secim():
    """yazılan komut önerilerine filmin adını ekler"""
    ad = os.path.basename(ROOT); return '' if ad == 'kratos' else ' --film ' + ad


def _kaynak():
    from kr import zaman
    return getattr(zaman, 'KAYNAK', {})


def _agir():
    from kr import zaman
    return getattr(zaman, 'AGIR', ())


def _order(ids):
    """timeline order; shots that read the finished video of other shots go last"""
    K = _kaynak()
    return [s for s in ids if s not in K] + [s for s in ids if s in K]


def _packets(path):
    r = subprocess.run([ortam.arac('ffprobe'), '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries',
                        'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True)
    s = r.stdout.strip().strip(',').splitlines()
    try:
        return int(s[0].strip().strip(',')) if s else -1
    except ValueError:
        return -1


def _video(sid, adim): return os.path.join(ONIZLEME if adim > 1 else 'out', sid + '.mkv')


def eskiler(ids, adim=1):
    """yeniden çizilmesi gereken çekimler → sebebi (tools/taze.py)"""
    from render import kareler
    olcek = .5 if adim > 1 else 1.; out = {}
    for s in _order(ids):
        v = _video(s, adim); n = taze.neden(s, v, os.path.exists(v) and _packets(v) == len(kareler(s, adim)), adim, olcek)
        if not n and adim == 1:                                   # okuduğu çekim bu turda yeniden çizilecekse o da eskir
            k = [q for q in _kaynak().get(s, ()) if q in out]
            if k: n = '%s videosunu okuyor, o yenilenecek' % k[0]
        if n: out[s] = n
    return out


def _liste(ids): return ', '.join(ids)


def render(sebep, jobs, adim=1, temiz=False):
    """sebep: çekim → neden çiziliyor.  Hepsini tek işçi havuzunda çizer (tools/havuz.py); çizilemeyenlerin listesini döndürür"""
    import havuz
    from render import kareler
    if not sebep: return []
    K = _kaynak(); t0 = time.time(); isler = []; jobs = jobs or ortam.isci()
    onde = {s for x in sebep for s in K.get(x, ())} if adim == 1 else ()      # önce başka bir çekimin beklediği videolar, sonra hazırlığı uzun sürenler (zaman.AGIR), sonra uzundan kısaya
    ids = sorted(sebep, key=lambda s: (s not in onde, s not in _agir(), -len(kareler(s, adim))))
    for s in ids:
        k = kareler(s, adim)
        if not k: continue
        q = havuz.Is(s, k, os.path.abspath(_video(s, adim)), adim, .5 if adim > 1 else 1., neden=sebep[s]); kaynak = K.get(s, ()); isler.append(q)
        q.bekler = tuple(x for x in kaynak if x in sebep) if adim == 1 else ()
        q.tek = any(x not in q.bekler and not os.path.exists('out/%s.mkv' % x) for x in kaynak)      # okuyacağı video yok, o kareleri kendisi çizecek: tek işçi yeter
        if temiz: taze.temizle(s)
    print('%d çekim, %d işçi. Biten çekim yazılır; ilk çekimin bitmesi birkaç dakika sürebilir.' % (len(isler), jobs), flush=True)
    failed = havuz.ciz(isler, jobs); print('çizim toplam %.1f dakika' % ((time.time() - t0) / 60.), flush=True)
    return failed


def ses_dosyasi():
    return next((p for p in ('ses/miks.wav', 'ses/miks.mp3') if os.path.exists(p)), None)


def ses_denetle(ses, sure):
    """bu ses gerçekten bu filmin mi?"""
    ad = os.path.basename(ROOT); yap = 'python filmler/%s/ses/miks.py' % ad
    with open(ses, 'rb') as fh: b = fh.read()
    for f in ('_sablon', 'kratos'):
        for x in ('miks.mp3', 'miks.wav'):
            p = os.path.join('..', f, 'ses', x)
            if f != ad and os.path.exists(p) and os.path.getsize(p) == len(b):
                with open(p, 'rb') as fh: ayni = fh.read() == b
                if ayni: print('UYARI: bu ses %s sesi. Filmin kendi sesini yapın: %s' % ('şablonun' if f == '_sablon' else 'örnek filmin', yap)); return
    r = subprocess.run([ortam.arac('ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ses], capture_output=True, text=True)
    try: s = float(r.stdout.strip())
    except ValueError: print('UYARI: %s okunamadı.' % ses); return
    if abs(s - sure) > .5: print(('UYARI: ses %.1f sn, film %.1f sn. Ses büyük ihtimalle eski: %s' % (s, sure, yap)).replace('.', ',', 2))


def assemble(shots, crf, out, ses=None, adim=1, kes=False, altyazi=False):
    """çekimleri ses ile birleştirir.  kes: film sesten önce bitiyor, sesi son .4 saniyede kıs"""
    from render import kareler
    kl = ONIZLEME if adim > 1 else 'out'; problems = []
    shots = [(s, a, len(kareler(s, adim))) for s, a, n in shots]; shots = [q for q in shots if q[2]]      # önizlemede çok kısa bir çekime kare düşmeyebilir
    for sid, a, n in shots:
        p = os.path.join(kl, sid + '.mkv')
        if not os.path.exists(p):
            problems.append('%s: %s yok' % (sid, p.replace('\\', '/')))
            continue
        k = _packets(p)
        if k != n:
            problems.append('%s: dosyada %d kare var, çizelge %d istiyor' % (sid, k, n))
    if problems:
        for p in problems:
            print('SORUN', p)
        print('Eksikleri çizmek için: python tools/film.py' + _secim())
        return 1
    lst = os.path.join(kl, 'liste.txt')
    with open(lst, 'w', encoding='utf-8') as fh:
        for sid, a, n in shots:
            fh.write("file '%s.mkv'\n" % sid)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tot = sum(n for _, _, n in shots); sure = tot * adim / 24.
    vf = ('scale=w=iw:h=ih:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv:'
          'flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,'
          'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv')
    cmd = [ortam.arac('ffmpeg'), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst]
    serit = None
    if altyazi:                                                   # altyazı şeridi ikinci görüntü olarak borudan gelir
        import altyazi as A
        from kr import zaman
        en, boy = (960, 540) if adim > 1 else (1920, 1080); y, h, serit = A.seritler(zaman.LINE, tot, adim / 24., en, boy, [a / 24. for a in zaman.START.values()])
        cmd += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (en, h), '-r', '24/%d' % adim, '-i', '-']
    if ses: cmd += ['-i', ses, '-map', '[v]' if serit else '0:v', '-map', '2:a' if serit else '1:a', '-af', 'aresample=48000,apad' + (',afade=t=out:st=%.3f:d=0.4' % (sure - .4) if kes else ''), '-c:a', 'aac', '-b:a', '320k']
    if serit:
        if not ses: cmd += ['-map', '[v]']
        cmd += ['-filter_complex', '[0:v]%s[a];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[b];[a][b]overlay=0:%d:format=yuv420,format=yuv420p,%s[v]' % (vf, y, vf.split(',')[-1])]
    else: cmd += ['-vf', vf]
    cmd += ['-r', '24/%d' % adim, '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', str(crf), '-g', '48',
            '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
            '-color_range', 'tv', '-t', '%.6f' % sure, '-movflags', '+faststart', out]
    t = time.time()
    if serit:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for b in serit: p.stdin.write(b)
            p.stdin.close()
        except OSError: pass                                      # ffmpeg durdu: sebebini kendisi yazdı
        rc = p.wait()
    else: rc = subprocess.run(cmd).returncode
    if rc != 0:
        print('HATA: birleştirilemedi (ffmpeg %d)' % rc)
        return 1
    print('→ %s   %.1f sn film, %s   (%.1f sn sürdü)' % (os.path.abspath(out), sure, ('ses: ' + ses if ses else 'sessiz') + (', altyazılı' if serit else ''), time.time() - t))
    return 0


def main():
    ap = argparse.ArgumentParser(description='eksik çekimleri çizer ve filmi birleştirir')
    ap.add_argument('--jobs', type=int, default=0, help='işçi süreç sayısı (yazılmazsa bilgisayara göre, en çok 10)')
    ap.add_argument('--only', default='', help='yalnız bu çekimler, virgülle')
    ap.add_argument('--assemble', action='store_true', help='birleştir')
    ap.add_argument('--part', default='tam', choices=['tam', 'kanca'])
    ap.add_argument('--onizleme', action='store_true', help='her dördüncü kare, yarı boy')
    ap.add_argument('--adim', type=int, default=0, help='önizlemede her kaçıncı kare (4)')
    ap.add_argument('--temiz', action='store_true', help='çizmeden önce çekimin cache/ dosyalarını sil')
    ap.add_argument('--sessiz', action='store_true', help='ses ekleme')
    ap.add_argument('--altyazi', action='store_true', help='anlatılan cümleyi alta yaz (seslendirme yokken)')
    ap.add_argument('--crf', type=int, default=0, help='kalite: 14 (önizlemede 20); büyük sayı = küçük dosya')
    ap.add_argument('--out', default='')
    A = ap.parse_args()
    ortam.arac('ffmpeg'); ortam.arac('ffprobe')
    from kr import zaman
    SHOTS = zaman.SHOTS; adim = A.adim or (4 if A.onizleme else 1)
    if A.part == 'kanca':
        SHOTS = getattr(zaman, 'HOOK', None)
        if not SHOTS: raise SystemExit('HATA: bu filmin kr/zaman.py dosyasında HOOK (kanca çekimleri) yok.')
    A.crf = A.crf or (20 if adim > 1 else 14)
    out = A.out or 'out/%s%s%s.mp4' % (FILM, '_kanca' if A.part == 'kanca' else '', '_onizleme' if adim > 1 else '')
    ids = [s for s, _, _ in SHOTS]
    only = [s.strip() for s in A.only.split(',') if s.strip()]
    unknown = [s for s in only if s not in ids]
    if unknown:
        raise SystemExit('HATA: %s adlı çekim yok. Bu filmin çekimleri: %s' % (', '.join(unknown), ', '.join(ids)))
    if only or not A.assemble:
        if only:
            sebep = {s: 'siz istediniz' for s in ids if s in only}
            if A.assemble and adim == 1:                          # örneğin geri sarma, yeniden çizilen çekimin videosunu okur: o da yenilenmeli
                for s in ids:
                    k = [q for q in _kaynak().get(s, ()) if q in only]
                    if k and s not in only: sebep[s] = '%s videosunu okuyor, o yenilenecek' % k[0]
        else:
            sebep = eskiler(ids, adim); kalan = [s for s in ids if s not in sebep]
            if kalan: print('Duruyor (değişen bir şey yok): ' + _liste(kalan), flush=True)
            if sebep: print('Çizilecek: ' + _liste([s for s in ids if s in sebep]), flush=True)
        failed = render(sebep, A.jobs, adim=adim, temiz=A.temiz)
        if failed:
            print('Çizilemeyen çekimler: %s' % _liste(failed))
            sys.exit(1)
    if A.assemble or not only:
        ses = None if A.sessiz else ses_dosyasi()
        if not ses and not A.sessiz: print('UYARI: ses/miks.wav ya da ses/miks.mp3 yok, film sessiz olacak.')
        if ses: ses_denetle(ses, zaman.N / 24.)
        rc = assemble(SHOTS, A.crf, out, ses, adim, kes=A.part == 'kanca' and len(SHOTS) < len(zaman.SHOTS), altyazi=A.altyazi)
        e = eskiler(ids, adim) if A.assemble and rc == 0 else {}
        if e: print('UYARI: bu çekimlerin filmdeki görüntüsü eski: %s\nYenilemek için: python tools/film.py%s%s' % (', '.join('%s (%s)' % (s, e[s]) for s in ids if s in e), _secim(), ' --onizleme' if adim > 1 else ''))
        sys.exit(rc)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        sys.exit('\ndurduruldu')
