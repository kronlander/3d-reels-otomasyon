"""k22 helper: the k5 hand (kr/el_hand.py) drawn again under the PYRE light instead of the low winter sun.

Same hand, same pose, same framing as k5 (that is the point of the mirror): only the light changes.  el_hand.drawing() reads its light
and colour constants (SKY, SUN, PAL, WARM, TAT, ...) from its module at call time, so pyre() swaps them in for the length of ONE call
and puts the originals back in a finally block (nothing in kr/el_hand.py is edited; other shots in the same process are unaffected).

    d = drawing(curl, trem, S)      -> the same dict as el_hand.drawing, lit by the pyre
Light: the fire is to the RIGHT of the hand, a little behind it and at hand height: an orange cel key from the right (the thumb side,
the heel of the palm, the right half of the forearm), hard orange kick on the edges that turn to the fire, the rest in the cold blue
of the snowy dusk.  Cache the results under your own names (cache/k22_*), never under k5's."""
from contextlib import contextmanager
from kr import el_hand as EH

FIRE_SKY = (.70, .45, .20)            # cel key (lit / shade split): the fire to the right, a little above the palm's plane
FIRE_SUN = (.85, .20, -.40)           # kick light: the flames behind and to the right
NIGHT = dict(
    SKY=FIRE_SKY, SUN=FIRE_SUN,
    PAL=dict(skin='#eeb68c', shade='#4d5679', deep='#353b5c', lit='#fbd4ac', line='#16101a', nail='#efc4a6', nail_shade='#6c6c8c',
             cuff='#5a3524', cuff_shade='#241a1e', cuff_deep='#161014', cuff_light='#8a5636'),
    TAT='#c81f17', TAT_SH='#5c0d1a', TAT_INK='#3a060a',
    SCAR='#f6d4be', SCAR_SH='#7a7292', SCAR_EDGE='#7a5060',
    STRAP='#3a2018', STRAP_SH='#1a1216', STRAP_LIT='#8a5236',
    STEEL='#8a7a70', STEEL_SH='#2a2a36', STEEL_LIT='#ffd8b0',
    WARM='#ffae62', WARM_LEATHER='#c47042')


@contextmanager
def pyre():
    old = {k: getattr(EH, k) for k in NIGHT}
    try:
        for k, v in NIGHT.items(): setattr(EH, k, v)
        yield
    finally:
        for k, v in old.items(): setattr(EH, k, v)


def drawing(curl=0., trem=None, S=1.06):
    with pyre():
        return EH.drawing(curl, trem=trem, S=S)


def mantle(seed=7):
    """the fur of the mantle at the bottom-right corner (el_hand.mantle), its fringe lit by the fire"""
    with pyre():
        return EH.mantle(seed)
