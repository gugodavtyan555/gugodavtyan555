# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, L=Launch Trailer, A=Trailer 1, V=Raul_Bautista_Video_Clip (GTAVI_Videos.zip), IMG=official screenshots.
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md). Windows checked against scene cuts.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
GR = 'shz/Places/Grassrivers/Grassrivers_%02d.jpg'; MK = 'shz/Places/Mount Kalaga National Park/Mount_Kalaga_National_Park_%02d.jpg'; LK = 'shz/Places/Leonida Keys/Leonida_Keys_%02d.jpg'
PLAN = {
 's00': [push('A', 19.25, 21.65, 1920, 1080, None, 2700), still(GR % 5, 2300, 1250, 2500), push('X', 1046.95, 1048.85, 1920, 1080, None, 2900)],
 's01': [push('X', 1104.1, 1108.4, 1920, 1080, None, 3000), still(MK % 5, 2900, 1450, 1500), push('T', 120.8, 121.85, 1920, 1080, None, 2800)],
 's02': [push('X', 1029.95, 1032.95, 1920, 1080, None, 2800), still(GR % 6, 2700, 1150, 1700), still(GR % 7, 1500, 1050, 2300)],
 's03': [push('T', 90.4, 91.95, 1920, 1080, None, 2800), still(LK % 3, 1920, 1080, 2600)],
 's04': [push('L', 11.95, 14.15, 1920, 1000, None, 2700), push('L', 27.9, 29.35, 1920, 1080, None, 2800)],
 's05': [still(GR % 8, 1900, 1000, 2300), push('T', 121.9, 122.88, 1920, 1080, None, 2800)],
 's06': [still(MK % 3, 1750, 1000, 1700), still(MK % 4, 1300, 700, 2300)],
 's07': [still(GR % 4, 1950, 800, 2400), push('T', 138.15, 139.05, 1920, 1080, None, 2900)],
 's08': [push('T', 139.15, 140.0, 1920, 1080, None, 2900), still(GR % 3, 1100, 1100, 2300)],
 's09': [push('L', 64.95, 66.6, 1920, 1080, None, 2800)],
 's10': [push('A', 41.35, 42.35, 1920, 1080, None, 3000), push('A', 60.5, 62.5, 1920, 1080, None, 2800), push('A', 43.95, 45.4, 1920, 1080, None, 3000)],
 's11': [push('L', 32.85, 33.6, 1920, 1080, None, 2800), still(GR % 1, 1920, 1000, 2600), still(GR % 2, 1920, 1080, 2800)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('спрятал', -0.15), 2: ('игрок', -0.1)},
        's01': {1: ('олен', -0.35), 2: ('дорог', -0.2)},
        's02': {1: ('местн', -0.15), 2: ('скунс', -0.2)},
        's03': {1: ('например', -0.1)},
        's04': {1: ('охота', -0.2)},
        's05': {1: ('ничего', -0.2)},
        's06': {1: ('краю', -0.15)},
        's07': {1: ('охота', -0.2)},
        's08': {1: ('дальше', -0.1)},
        's10': {1: ('джейсон', -0.25), 2: ('миллион', -0.4)},
        's11': {1: ('выстрел', -0.2), 2: ('пиши', -0.15)}}
COVER_SHOT = 0; COVER_TEXT = ('ЕГО НЕТ', 'В ТРЕЙЛЕРАХ', 'GTA 6 • БИГФУТ')
