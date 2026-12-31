"""Hangi film? Bütün araçlar buradan başlar:  import ortam; FILM = ortam.kur()

Bir film = filmler/<ad>/ klasörü. İçinde iki Python paketi durur:
    kr/       karakterler, mekânlar, yazılar (ust.py) ve zaman çizelgesi (zaman.py)
    kshots/   her çekim için bir dosya (k1.py, k2.py …)
kur() 3-kratos/ klasörünü (motor burada) ve film klasörünü sys.path'e koyar, sonra film klasörüne geçer; cache/, out/, qa/ orada oluşur.
Film adı:  --film=ad  ya da  --film ad  ya da FILM ortam değişkeni. Yazılmazsa kratos.

Öbür yardımcılar:  arac('ffmpeg')  yolunu bulur, yoksa nasıl kurulacağını yazar;  isci()  bu bilgisayara uygun işçi sayısı;
resim_yaz(yol, bgr, kalite)  klasör adında ş, ğ gibi harfler olsa da jpg yazar."""
import ast
import functools
import importlib.util
import os
import shutil
import sys

MOTOR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PAKET = dict(numpy='numpy', scipy='scipy', numba='numba', cv2='opencv-python', cairo='pycairo', PIL='pillow')      # içe aktarma adı → pip adı


def _denetle():
    """eksik Python paketi varsa hepsini bir kerede söyle"""
    yok = [p for m, p in PAKET.items() if importlib.util.find_spec(m) is None]
    if yok:
        ist = os.path.join(os.path.dirname(MOTOR), 'requirements.txt')
        raise SystemExit('HATA: Python paketi eksik: %s\nÇalışan Python: %s\nKurmak için:\n  "%s" -m pip install -r "%s"\n'
                         'Sanal ortam (.venv) kurduysanız komutu onun içindeki python ile çalıştırın; ayrıntı ana README dosyasında.'
                         % (', '.join(yok), sys.executable, sys.executable, ist))


def kur():
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(encoding='utf-8', errors='replace')
        except AttributeError: pass
    ad = os.environ.get('FILM', 'kratos')
    a = sys.argv
    for i, x in enumerate(a):
        if x.startswith('--film='):
            ad = x[7:]; del a[i]; break
        if x == '--film' and i + 1 < len(a):
            ad = a[i + 1]; del a[i:i + 2]; break
    filmler = os.path.join(MOTOR, 'filmler'); film = os.path.join(filmler, ad)
    if not os.path.isfile(os.path.join(film, 'kr', 'zaman.py')):
        var = [d for d in sorted(os.listdir(filmler)) if os.path.isfile(os.path.join(filmler, d, 'kr', 'zaman.py'))]
        raise SystemExit('HATA: "%s" adlı film yok (filmler/%s/kr/zaman.py bulunamadı).\nVar olan filmler: %s' % (ad, ad, ', '.join(var)))
    _denetle()
    os.environ['FILM'] = ad                                 # yeni açılan işçi süreçler de aynı filmi görsün
    os.environ.setdefault('PYTHONUTF8', '1')
    for p in (MOTOR, film):
        if p in sys.path: sys.path.remove(p)
        sys.path.insert(0, p)                               # sonuç: önce film klasörü, sonra motor
    os.chdir(film)
    for d in ('cache', 'out', 'qa'): os.makedirs(d, exist_ok=True)
    return film


def arac(ad):
    """'ffmpeg' ya da 'ffprobe' yolu (FFMPEG_PATH verildiyse ona ve yanındaki ffprobe'a bakar)"""
    elle = os.environ.get('FFMPEG_PATH')
    if elle:
        yol = shutil.which(elle) or elle
        if ad == 'ffprobe': yol = os.path.join(os.path.dirname(yol), os.path.basename(yol).replace('ffmpeg', 'ffprobe'))
        if os.path.exists(yol): return yol
        if ad == 'ffmpeg': raise SystemExit('HATA: FFMPEG_PATH içindeki dosya yok: %s' % elle)
    yol = shutil.which(ad)
    if yol: return yol
    raise SystemExit('HATA: %s bulunamadı. Kareleri videoya o çevirir (ffprobe, ffmpeg ile birlikte gelir).\n'
                     '  Windows:  winget install Gyan.FFmpeg\n  macOS:    brew install ffmpeg\n  Linux:    sudo apt install ffmpeg\n'
                     'Kurduktan sonra yeni bir terminal açın ve "ffmpeg -version" ile deneyin. Başka bir yerdeyse yolunu FFMPEG_PATH ile verin.\n'
                     '(Tek kare görmek için ffmpeg gerekmez: python tools/still.py k1 30)' % ad)


def bellek_gb():
    """bilgisayardaki toplam bellek (GB); bulunamazsa 0"""
    try:
        if os.name == 'nt':
            import ctypes

            class M(ctypes.Structure):
                _fields_ = [('n', ctypes.c_ulong), ('yuk', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('top', 'bos', 'a', 'b', 'c', 'd', 'e')]
            m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.top / 2 ** 30
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30
    except Exception:
        return 0.


def isci():
    """--jobs yazılmazsa: çekirdeklerin yarısı, en çok 10 (fazlası hızlandırmıyor, bellek yolu doluyor), işçi başına 2 GB bellek"""
    n = min(10, max(1, (os.cpu_count() or 2) // 2)); g = bellek_gb()
    return max(1, min(n, int(g // 2))) if g else n


@functools.lru_cache(None)
def _ithal(m):
    """'kr.kratos' → (dosyası, içe aktardığı modüller)"""
    p = m.replace('.', '/')
    yol = next((q for kok in ('', MOTOR + '/') for q in (kok + p + '.py', kok + p + '/__init__.py') if os.path.isfile(q)), None)
    if not yol: return None, ()
    with open(yol, encoding='utf-8') as fh: agac = ast.parse(fh.read())
    ad = []
    for n in ast.walk(agac):
        if isinstance(n, ast.Import): ad += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            k = '.'.join(x for x in ((m if yol.endswith('__init__.py') else m.rpartition('.')[0]) if n.level else '', n.module or '') if x)
            ad += [k] + [k + '.' + a.name for a in n.names]
    return yol, tuple(x for x in ad if x.split('.')[0] in ('kr', 'kshots', 'motor'))


def kod_dosyalari(modul):
    """'kshots.k3' ya da 'kr.ust' → o dosya ve onun (dolaylı olarak) içe aktardığı kr/, kshots/ ve motor/ dosyaları"""
    bulunan, sira = {}, [modul]
    while sira:
        m = sira.pop()
        if m not in bulunan: bulunan[m], yeni = _ithal(m); sira += yeni
    return sorted({p for p in bulunan.values() if p})


def resim_yaz(yol, bgr, kalite=90):
    import cv2
    ok, b = cv2.imencode('.jpg', bgr, [cv2.IMWRITE_JPEG_QUALITY, kalite]); d = os.path.dirname(yol)
    if not ok: raise RuntimeError('jpg yazılamadı: ' + yol)
    if d: os.makedirs(d, exist_ok=True)
    b.tofile(yol)
