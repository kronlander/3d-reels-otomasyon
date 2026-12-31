"""Timeline of the film, read from the word times in ses/zaman.json.  24 fps.  Cuts sit on words, so new word times re-time every
shot without touching the shots.

    the hook   (k1..k8)       HOOK, N_HOOK
    the film   (k1..k25)      SHOTS, N

    from kr.zaman import SHOTS, START, LEN, N, at, sec
    at('k3', 2, 'külünü')        -> frame inside shot k3 where the word starts (edge='end' for its end)
    at('k13', 10, 'tanrısına')   -> line indices count over the WHOLE script (0..6 hook, 7 SİMGELER, 8-9 ÇOCUKLUK, 10-13
                                    YETİŞKİN, 14-16 KUZEY, 17 KAPANIŞ); `python filmler/kratos/kr/zaman.py` prints them all
    sec('k3', 5.6)               -> frame inside shot k3 of an absolute time in seconds
"""
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))      # filmler/<film>/

if __name__ == '__main__':                        # hata yazıları da Türkçe harfle çıksın
    for _a in (sys.stdout, sys.stderr):
        _a.reconfigure(encoding='utf-8')

FPS = 24
SRC = os.path.join(ROOT, 'ses', 'zaman.json')                 # [{sec, text, start, end, words: [{w, start, end}]}]


def _load():
    s = open(SRC, encoding='utf-8').read()
    return json.loads(s[s.index('['): s.rindex(']') + 1])


VO = _load()
LINE = VO                                     # every line of the script, in order (the first 7 are the hook)


def word(li, prefix):
    for w in LINE[li]['words']:
        if w['w'].lower().startswith(prefix.lower()): return w
    raise KeyError((li, prefix))


def _ls(li, pre=.12): return LINE[li]['start'] - pre
def _ws(li, prefix, pre=.12): return word(li, prefix)['start'] - pre


# shot id -> cut time (s) where it starts
CUTS = [
    ('k1', 0.),
    ('k2', _ws(1, 'izlerini', .10)),
    ('k3', _ls(2)),
    ('k4', _ls(3)),
    ('k5', _ls(4)),
    ('k6', _ls(5, .10)),
    ('k7', _ls(6, .04)),
    ('k8', _ws(6, 'Sparta', .06)),
    # ---- the film goes on
    ('k9', LINE[6]['end'] + 1.15),            # = end of the hook: baby close-up, "ne balta. Sakal bile yok."
    ('k10', _ls(8)),                          # Deimos taken by two gods
    ('k11', _ls(9)),                          # "Onun kırmızı lekelerini": Deimos's birthmarks (memory)
    ('k12', _ws(9, 'kendi', .08)),            # "kendi tenine işletiyorsun": the tattoo needle
    ('k13', _ls(10)),                         # battlefield oath to Ares
    ('k14', _ls(11)),                         # "Bir baskında gözün dönüyor": rage
    ('k15', _ws(11, 'Yerdekiler')),           # "Yerdekiler: karın ve kızın": the aftermath
    ('k16', _ls(12)),                         # "Külleri tenine yapışıyor": the ash binds to him
    ('k17', _ws(12, 'artık', .10)),           # "artık Sparta'nın Hayaletisin": the Ghost of Sparta
    ('k18', _ls(13)),                         # "Ares'i öldürüyorsun"
    ('k19', _ws(13, 'Sonra')),                # "Sonra babanı: Zeus'u."
    ('k20', _ls(14)),                         # north: new family, the cabin
    ('k21', _ls(15)),                         # "O kadın ölünce": the pyre
    ('k22', _ws(15, 'avucunda', .10)),        # "avucunda yine kül var": the palm, again
    ('k23', _ls(16)),                         # "Bu kez katil sen değilsin": the old face by the pyre
    ('k24', _ws(16, 'Oğlunla')),              # "Oğlunla onu en yüksek dağa taşıyorsun": the climb
    ('k25', _ls(17)),                         # "Sırada kim doğsun? Yorumlara yaz.": the summit, the ash goes
]
END_HOOK = LINE[6]['end'] + 1.15
END = LINE[-1]['end'] + 1.4

IDS = [s for s, _ in CUTS]
_FR = [int(round(t * FPS)) for _, t in CUTS] + [int(round(END * FPS))]
SHOTS = [(IDS[i], _FR[i], _FR[i + 1] - _FR[i]) for i in range(len(IDS))]
START = {s: a for s, a, n in SHOTS}
LEN = {s: n for s, a, n in SHOTS}
N = _FR[-1]
HOOK = SHOTS[:8]
KAYNAK = {'k7': ('k6', 'k5', 'k4', 'k3', 'k2')}      # k7 (the rewind) reads the finished video of these shots: drawn last
AGIR = ('k18', 'k15', 'k22')                           # their first preparation takes about a minute: tools/film.py starts them early
N_HOOK = int(round(END_HOOK * FPS))
assert HOOK[-1][1] + HOOK[-1][2] == N_HOOK and START['k9'] == N_HOOK


def at(shot, li, prefix, edge='start'):
    """frame inside `shot` where word `prefix` of script line `li` starts (or ends); may lie outside the shot"""
    return int(round(word(li, prefix)[edge] * FPS)) - START[shot]


def sec(shot, t):
    return int(round(t * FPS)) - START[shot]


if __name__ == '__main__':
    for s, a, n in SHOTS: print(s, a, n, '%.2f-%.2f s' % (a / FPS, (a + n) / FPS))
    print('N', N, '%.2f s' % (N / FPS), '  hook', N_HOOK, '%.2f s' % (N_HOOK / FPS))
    for i, l in enumerate(LINE): print(i, l['sec'], l['text'], [(w['w'], int(round(w['start'] * FPS))) for w in l['words']])
