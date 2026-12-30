# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, L=Launch Trailer, A=Trailer 1, IMG=official screenshots.
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md / working notes).
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
JL = 'shz/People/Jason and Lucia/Jason_and_Lucia_%02d.jpg'
PLAN = {
 's00': [push('X', 1015.0, 1017.1, 1660, 600, None, 2600), still(JL % 17, 2000, 950, 3000), push('A', 62.56, 63.56, 2080, 800, None, 2700), still(JL % 14, 1920, 900, 2800)],
 's01': [push('T', 61.2, 63.05, 900, 900, None, 2200), push('T', 66.25, 68.6, 2400, 850, None, 2900), still(JL % 2, 1920, 950, 2800)],
 's02': [push('X', 790.2, 793.9, 1920, 1000, None, 3000), push('A', 72.9, 76.4, 1920, 1000, None, 2800), push('T', 83.15, 85.0, 1920, 1000, None, 3000)],
 's03': [push('X', 1020.0, 1025.4, 1500, 700, None, 2600), push('T', 49.9, 51.8, 1920, 900, None, 3000), still(JL % 8, 1920, 1000, 2800)],
 's04': [push('X', 943.4, 947.5, 1600, 1100, None, 3000), push('X', 1529.5, 1536.8, 1800, 1000, None, 2900)],
 's05': [still(JL % 4, 1920, 1000, 2900), push('T', 106.8, 108.3, 1300, 1000, None, 2700), push('T', 109.3, 110.5, 2050, 950, None, 2600)],
 's06': [push('A', 19.25, 21.6, 1920, 1080, None, 3000), push('X', 1029.95, 1032.95, 1920, 1300, None, 2900), still('shz/Places/Grassrivers/Grassrivers_08.jpg', 1800, 1450, 2400)],
 's07': [push('L', 72.05, 72.8, 2300, 900, None, 3000), still('shz/Places/Leonida Keys/Leonida_Keys_01.jpg', 1730, 760, 2400), push('T', 45.3, 47.8, 1920, 1000, None, 3000)],
 's08': [push('X', 596.8, 600.5, 1880, 1600, None, 2000), push('L', 74.0, 75.4, 1920, 1080, None, 3200), push('L', 75.4, 76.6, 1920, 1080, None, 3000), push('T', 153.5, 155.6, 1920, 1100, None, 3000)],
 's09': [push('T', 145.4, 147.25, 2300, 900, None, 2800), still(JL % 12, 1920, 950, 2800), push('T', 75.0, 75.9, 1920, 1000, None, 3000), still(JL % 1, 1900, 800, 2600)],
 's10': [still(JL % 20, 1920, 1000, 2800), push('T', 57.0, 60.4, 1920, 1000, None, 3000), push('T', 149.32, 150.76, 2200, 1000, None, 3000), still(JL % 3, 1920, 900, 2800), still(JL % 11, 1920, 950, 2800)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('прикрыва', -0.2), 2: ('кто', -0.15), 3: ('ответ', -0.15)},
        's01': {1: ('джейс', -0.15), 2: ('одна', -0.2)},
        's02': {1: ('четыре', -0.2), 2: ('финал', -0.35)},
        's03': {1: ('тюрьм', -0.3), 2: ('сумк', -0.25)},
        's04': {1: ('джейсон', -0.15)},
        's05': {1: ('капитан', -0.25), 2: ('предлага', -0.2)},
        's06': {1: ('болот', -0.25), 2: ('аллигатор', -0.25)},
        's07': {1: ('мост', -0.3), 2: ('полици', -0.2)},
        's08': {1: ('отпуска', -0.3), 2: ('вод', -0.3), 3: ('оста', -0.2)},
        's09': {1: ('никто', -0.2), 2: ('другие', -0.3), 3: ('жертву', -0.2)},
        's10': {1: ('тюрьм', -0.3), 2: ('уезжают', -0.2), 3: ('доверил', -0.2), 4: ('комм', -0.3)}}
COVER_SHOT = 0; COVER_TEXT = ('КТО', 'ПРЕДАСТ?', 'GTA 6')
