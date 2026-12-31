"""Bir çekimin bitmiş videosu hâlâ doğru mu?  tools/film.py buna bakar ve yalnız eskiyen çekimleri yeniden çizer.

Her videonun yanına küçük bir kayıt yazılır: out/k3.mkv için out/k3.json.  İçinde, video çizilirken kullanılan dosyaların özeti durur.
Karşılaştırma dosyanın içeriğiyle yapılır, tarihiyle değil: indirilen bir pakette bütün tarihler aynıdır.

    neden('k3')        video güncelse None, değilse sebebi: 'kr/kahraman.py değişti'
    kaydet(...)        çizim bitince kaydı yazar (tools/havuz.py çağırır)

Hangi değişiklik hangi çekimi eskitir:
    kshots/k3.py ve onun içe aktardığı kr/, motor/ dosyaları      k3
    kr/ust.py (yazılar) ve onun kullandıkları                     yazısı olan çekimler
    ses/zaman.json, kr/zaman.py                                   hepsi
    hiçbir çekime bağlanamayan bir kr/ ya da motor/ dosyası       hepsi
    başka bir çekimin videosunu okuyan çekim (zaman.KAYNAK)       okuduğu video yenilenince"""
import functools
import hashlib
import json
import os
import uuid

import ortam

ONIZLEME = os.path.join('out', 'onizleme')
ZAMAN = 'ses/zaman.json'


def ozet(yol):
    """dosya içeriğinin kısa özeti (satır sonu farkı sayılmaz); dosya yoksa boş"""
    try:
        with open(yol, 'rb') as fh: return hashlib.sha1(fh.read().replace(b'\r\n', b'\n')).hexdigest()[:12]
    except OSError: return ''


def _tam(ad):
    """'motor/ink.py' → diskteki yeri (motor/ ve tools/ film klasörünün dışında)"""
    return os.path.join(ortam.MOTOR, ad) if ad.split('/')[0] in ('motor', 'tools') else ad


def _ad(yol):
    """diskteki yer → 'motor/ink.py'"""
    return (os.path.relpath(yol, ortam.MOTOR) if os.path.isabs(yol) else yol).replace('\\', '/')


@functools.lru_cache(None)
def _simdi():
    """bütün kr/ ve motor/ dosyaları → özet"""
    adlar = [ZAMAN, 'tools/render.py']
    for kok in ('kr', 'motor'):
        for d, alt, ds in os.walk(_tam(kok)):
            alt[:] = [a for a in alt if a != '__pycache__']
            adlar += [_ad(os.path.join(d, x)) for x in ds if not x.endswith(('.pyc', '.tmp', '~'))]
    return {a: ozet(_tam(a)) for a in sorted(adlar)}


def simdi():
    """dosyaların şu anki halini aklında tut; bu süreçte sonra yapılan her karşılaştırma buna göredir"""
    _simdi(); return ozet(ZAMAN)


@functools.lru_cache(None)
def _bagli(modul):
    return frozenset(_ad(p) for p in ortam.kod_dosyalari(modul))


@functools.lru_cache(None)
def kod(sid):
    """çekimin kullandığı kod dosyaları → özet (bu süreçte ilk sorulduğu andaki halleri)"""
    return {a: ozet(_tam(a)) for a in sorted(_bagli('kshots.' + sid))}


@functools.lru_cache(None)
def _sahipsiz():
    """hiçbir çekimin ve kr/ust.py'nin içe aktarmadığı kr/ ve motor/ dosyaları"""
    from kr import zaman
    b = set(_bagli('kr.ust')) | {ZAMAN, 'tools/render.py'}
    for s in zaman.LEN: b |= _bagli('kshots.' + s)
    return frozenset(_simdi()) - b


@functools.lru_cache(None)
def yazi_tipi():
    from motor import yazitipi as Y
    return [os.path.basename(Y.KALIN), os.path.basename(Y.EL)]


@functools.lru_cache(None)
def _yazili(sid):
    """kr/ust.py bu çekime yazı ekliyor mu: karelerine boş bir resim verip bakar"""
    import numpy as np
    from kr import ust, zaman
    from motor import W, H
    bos = np.full((H, W, 3), .5, np.float32); n = zaman.LEN[sid]
    try: return any(not np.array_equal(ust.apply(sid, bos.copy(), f), bos) for f in sorted({*range(0, n, 4), n - 1}, reverse=True))
    except Exception: return True


def _kaynak(sid):
    from kr import zaman
    return getattr(zaman, 'KAYNAK', {}).get(sid, ())


def _oku(mkv):
    try:
        with open(os.path.splitext(mkv)[0] + '.json', encoding='utf-8') as fh: d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}


def _no(sid):
    """out/<çekim>.mkv dosyasının çizim numarası; her çizimde değişir.  Video yoksa boş"""
    p = 'out/%s.mkv' % sid
    return (_oku(p).get('no') or 'kayıtsız') if os.path.exists(p) else ''


def _dosyalar(sid, kaynak):
    """çekimin kaydına giren bütün dosyalar.  Videosu olmayan kaynak çekimin karelerini bu çekim kendisi çizer: onun kodu da sayılır"""
    d = dict(_simdi(), **kod(sid))
    for s, no in kaynak.items():
        if not no: d.update(kod(s))
    return d


def basla(sid, adim, olcek):
    """çizim başlarken: dosyaların o anki hali (çizim sürerken değişen dosya bir sonraki sefer fark edilsin diye)"""
    k = {s: _no(s) for s in _kaynak(sid)}
    return dict(adim=adim, olcek=olcek, yazi_tipi=yazi_tipi(), dosyalar=_dosyalar(sid, k), kaynak=k)


def sil(mkv):
    p = os.path.splitext(mkv)[0] + '.json'
    if os.path.exists(p): os.remove(p)


def kaydet(mkv, kayit, yazili):
    p = os.path.splitext(mkv)[0] + '.json'
    with open(p + '.tmp', 'w', encoding='utf-8') as fh: json.dump(dict(no=uuid.uuid4().hex[:12], yazili=bool(yazili), **kayit), fh, ensure_ascii=False, indent=0)
    os.replace(p + '.tmp', p)


def neden(sid, mkv, kare, adim=1, olcek=1.):
    """video güncelse None; değilse kısa sebep.  kare: tools/film.py'nin videoda saydığı kare tutuyor mu"""
    if not os.path.exists(mkv): return 'daha çizilmedi'
    d = _oku(mkv)
    if not kare: return 'uzunluğu değişti'
    if not d or 'dosyalar' not in d: return 'hangi kodla çizildiği bilinmiyor'
    if d.get('adim') != adim or d.get('olcek') != olcek: return 'boyu ya da kare aralığı farklı'
    eski, simdi = d['dosyalar'], _dosyalar(sid, d.get('kaynak', {})); bagli = set(_bagli('kshots.' + sid))
    for s, no in d.get('kaynak', {}).items():
        if _no(s) != no: return '%s videosunu okuyor, o yenilendi' % s
        if not no: bagli |= _bagli('kshots.' + s)                 # o video yoktu, karelerini kendisi çizmişti
    degisen = [a for a in sorted(set(eski) | set(simdi)) if eski.get(a) != simdi.get(a)]
    if ZAMAN in degisen: return ZAMAN + ' değişti'
    if 'tools/render.py' in degisen: return 'tools/render.py değişti'
    for a in degisen:
        if a in bagli: return a + ' değişti'
    for a in degisen:
        if a in _sahipsiz() and a in eski: return '%s değişti (hangi çekimin kullandığı belli değil)' % a
    yazi = [a for a in degisen if a in _bagli('kr.ust')]
    if yazi and (d.get('yazili') or _yazili(sid)): return yazi[0] + ' değişti'
    if d.get('yazili') and d.get('yazi_tipi') != yazi_tipi(): return 'yazı tipi değişti'
    return None


# ------------------------------------------------------------------------------------------------- cache/ içindeki resimler
def _isaret(sid):
    return os.path.join('cache', 'hazir', sid + '.json')


def _hazir_oku(sid):
    try:
        with open(_isaret(sid), encoding='utf-8') as fh: d = json.load(fh)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError): return None


def _cizim(k):
    """zamanlama dışındaki kod: saklanan resimleri yalnız bunlar değiştirir"""
    return {a: v for a, v in k.items() if a not in (ZAMAN, 'kr/zaman.py')}


def _damgali(yol):
    """adında içerik damgası olan dosya (kr/ortak.py: gok_1a2b3c4d5e.npy) kendini yeniler, silmek gerekmez"""
    p = os.path.splitext(os.path.basename(yol))[0].rpartition('_')[2]
    return len(p) == 10 and all(c in '0123456789abcdef' for c in p)


def _sil(dosyalar):
    n = 0
    for p in dosyalar:
        if os.path.exists(p): os.remove(p); n += 1
    return n


def temizle(sid):
    """--temiz: çekimin cache/ dosyalarını sil (hangileri olduğunu bir önceki hazırlık yazmıştır)"""
    d = _hazir_oku(sid) or {}; n = _sil(d.get('dosyalar') or []); _sil([_isaret(sid)])
    print('%s: %d önbellek dosyası silindi' % (sid, n), flush=True)


def hazir_mi(sid):
    """çekim daha önce hazırlandı, dosyaları duruyor ve kod o zamandan beri değişmedi"""
    d = _hazir_oku(sid)
    return bool(d and d.get('hazir') and d.get('kod') == _kodlar(sid) and all(os.path.exists(p) for p in d['dosyalar']))


def _kodlar(sid): return dict(kod(sid), **{ZAMAN: ozet(ZAMAN)})


def _hazir_yaz(sid, hazir, dosyalar, kodlar, yarim=False):
    os.makedirs(os.path.join('cache', 'hazir'), exist_ok=True); p = _isaret(sid)
    with open('%s.%d.tmp' % (p, os.getpid()), 'w', encoding='utf-8') as fh:
        json.dump(dict(hazir=hazir, yarim=yarim, dosyalar=sorted(dosyalar), kod=kodlar), fh, ensure_ascii=False, indent=0)
    os.replace('%s.%d.tmp' % (p, os.getpid()), p)


def cache_ac(sid):
    """çekim yüklenmeden önce: çizim kodu değiştiyse onun saklanan resimlerini sil, böylece yeniden çizilirler"""
    d = _hazir_oku(sid)
    if d and _cizim(d.get('kod', {})) == _cizim(kod(sid)):       # yalnız zaman değiştiyse resimler kalır
        if d['kod'] != _kodlar(sid): _hazir_yaz(sid, False, d['dosyalar'], _kodlar(sid), yarim=bool(d.get('yarim')))
        return
    if d:
        liste = [p for p in d['dosyalar'] if not _damgali(p)]
        if d.get('yarim'):                                       # önceki hazırlık yarıda kalmış: ne yazdığı bilinmiyor, kimsenin saymadığı dosyalar onundur
            bilinen = {p for x in os.listdir(os.path.join('cache', 'hazir')) if x.endswith('.json') for p in (_hazir_oku(x[:-5]) or {}).get('dosyalar', [])}
            liste += [p for p in ('cache/' + x for x in os.listdir('cache')) if os.path.isfile(p) and p not in bilinen and not _damgali(p)]
        n = _sil(liste)
        if n: print('%s: çizim kodu değişmiş, saklanan %d resim yeniden çizilecek' % (sid, n), flush=True)
    _hazir_yaz(sid, False, [], _kodlar(sid), yarim=True)


def cache_kapat(sid, hazir=False):
    """çekim çizildikten sonra: kullandığı cache/ dosyalarını yaz.  hazir: işçiler başlayabilir (her şey hazırlandı ve derlendi)"""
    from motor import onbellek
    d = _hazir_oku(sid) or {}
    _hazir_yaz(sid, hazir or bool(d.get('hazir')), set(onbellek.KULLANILAN) | {p for p in (d.get('dosyalar') or []) if os.path.exists(p)}, d.get('kod') or _kodlar(sid))
