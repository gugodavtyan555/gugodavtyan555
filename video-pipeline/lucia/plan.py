# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look (main, fresh windows), V=official Lucia video clip (GTAVI_Videos.zip), IMG=official screenshots.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
LU = 'shz/People/Lucia Caminos/Lucia_Caminos_%02d.jpg'; JL = 'shz/People/Jason and Lucia/Jason_and_Lucia_%02d.jpg'
PLAN = {
 's00': [push('V', 0.0, 1.5, 1920, 1000, None, 2700), push('T', 63.25, 65.9, 1500, 1000, None, 2600), still(LU % 14, 1500, 900, 2900), still(LU % 10, 2400, 1000, 2300), push('X', 795.0, 799.6, 1460, 860, None, 2600)],
 's01': [push('T', 115.65, 117.05, 1920, 1080, None, 2800), push('X', 575.0, 579.8, 2530, 1080, None, 2500), still(LU % 2, 1980, 760, 2800)],
 's02': [push('X', 660.0, 662.5, 3000, 1080, None, 2300), push('L', 26.45, 27.75, 1300, 1000, None, 2600), still(LU % 11, 2700, 850, 2400), push('T', 117.15, 117.9, 2300, 900, None, 2400)],
 's03': [still(LU % 9, 2280, 800, 2600), push('X', 388.0, 389.35, 2000, 1080, None, 3000), push('X', 209.5, 211.65, 1270, 970, None, 2600)],
 's04': [push('X', 696.0, 698.8, 1730, 1150, None, 2600), push('X', 646.0, 650.0, 1700, 1000, None, 3000), push('X', 698.9, 701.7, 2400, 1000, None, 3000), still(LU % 8, 1500, 800, 3000)],
 's05': [still(JL % 9, 1920, 900, 3000), still(LU % 5, 2200, 700, 2500), still(LU % 4, 1500, 900, 2800)],
 's06': [push('X', 1431.2, 1432.9, 2600, 700, None, 2600), push('T', 49.95, 51.75, 1920, 900, None, 3000)],
 's07': [still(LU % 3, 1920, 900, 2600), push('X', 1009.0, 1011.9, 2300, 970, None, 2800), push('X', 790.2, 793.9, 2100, 1080, None, 2800), push('X', 801.0, 805.9, 2230, 970, None, 2200)],
 's08': [still(LU % 13, 1100, 900, 2400), push('L', 48.05, 48.85, 1920, 1100, None, 3000), push('L', 72.85, 73.7, 1700, 1100, None, 2800), push('X', 580.0, 584.4, 2530, 1080, None, 2100)],
 's09': [still(JL % 12, 2300, 900, 2800), still(JL % 16, 1920, 1000, 3000), still(JL % 13, 2200, 700, 2400), push('X', 586.6, 590.4, 1920, 1080, None, 3000), push('X', 591.0, 596.5, 2110, 1450, None, 2500)],
 's10': [push('L', 67.15, 68.45, 1920, 1000, None, 2600), still(JL % 3, 1500, 700, 2800), still(LU % 6, 2400, 800, 2400)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('тюрьм', -0.15), 2: ('копов', -0.2), 3: ('страх', -0.2), 4: ('джейсон', -0.15)},
        's01': {1: ('сама', -0.2), 2: ('красив', -0.2)},
        's02': {1: ('трейлер', -0.35), 2: ('сын', -0.2), 3: ('скрыва', -0.2)},
        's03': {1: ('рассталась', -0.2), 2: ('ничего', -0.2)},
        's04': {1: ('кафе', -0.25), 2: ('идёт', -0.15), 3: ('контор', -0.2)},
        's05': {1: ('тюрьм', -0.2), 2: ('сына', -0.2)},
        's06': {1: ('решётк', -0.4)},
        's07': {1: ('джейсон', -0.15), 2: ('хотя', -0.15), 3: ('правду', -0.15)},
        's08': {1: ('копов', -0.2), 2: ('пуль', -0.2), 3: ('томас', -0.2)},
        's09': {1: ('концовк', -0.2), 2: ('одной', -0.2), 3: ('свобод', -0.2), 4: ('семья', -0.2)},
        's10': {1: ('знал', -0.2), 2: ('комм', -0.3)}}
COVER_SHOT = 0; COVER_TEXT = ('ТАЙНА', 'ЛЮЧИИ', 'GTA 6')
