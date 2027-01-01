# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, L=Launch Trailer, A=Trailer 1, V=Raul_Bautista_Video_Clip (GTAVI_Videos.zip), IMG=official screenshots.
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md). Windows checked against scene cuts.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
LU = 'shz/People/Lucia Caminos/Lucia_Caminos_%02d.jpg'; JL = 'shz/People/Jason and Lucia/Jason_and_Lucia_%02d.jpg'
PLAN = {
 's00': [still(JL % 3, 1380, 950, 1900), push('L', 63.2, 64.0, 1920, 1000, None, 2600), still(LU % 7, 1700, 1000, 2600)],
 's01': [push('T', 96.15, 97.65, 1920, 1000, None, 2800), push('T', 94.8, 96.1, 1920, 1080, None, 2800), push('X', 663.3, 666.0, 1920, 1080, None, 3000), still(JL % 14, 1920, 900, 2600)],
 's02': [push('X', 600.6, 606.0, 1920, 1080, None, 3000), push('T', 123.0, 124.5, 1920, 1080, None, 2800), push('X', 666.0, 671.8, 1920, 1080, None, 3000)],
 's03': [still(LU % 9, 1920, 1000, 2400, weight=3.2), push('X', 1038.75, 1042.15, 1920, 1080, None, 2800)],
 's04': [push('A', 6.55, 8.45, 1920, 1000, None, 2800), push('A', 9.65, 10.9, 1920, 1000, None, 2600)],
 's05': [push('X', 718.95, 720.6, 1920, 1000, None, 2800), push('A', 76.5, 78.2, 1920, 1080, None, 3000), push('X', 729.2, 731.6, 1920, 1000, None, 2800)],
 's06': [still(JL % 5, 1920, 1000, 3000), push('X', 1096.0, 1101.5, 1920, 1080, None, 3000)],
 's07': [still(JL % 8, 1920, 1000, 3000), push('X', 1552.55, 1554.15, 1920, 1200, None, 3200), still(LU % 1, 1900, 900, 2600)],
 's08': [still(LU % 12, 1900, 900, 2800), still(JL % 19, 2400, 900, 2600), push('V', 0.0, 1.5, 1920, 1000, None, 3000)],
 's09': [still(LU % 6, 1920, 900, 2600), still(LU % 10, 1920, 900, 2600)],
 's10': [still(LU % 3, 1920, 900, 3000), still(JL % 2, 1920, 1000, 3000), push('L', 72.8, 73.75, 1920, 1000, None, 2800), push('A', 62.55, 63.55, 1920, 1000, None, 2800)],
 's11': [still(LU % 13, 1500, 900, 2400)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('два', -0.2), 2: ('второе', -0.15)},
        's01': {1: ('платье', -0.25), 2: ('коктейл', -0.2), 3: ('улыбк', -0.2)},
        's02': {1: ('рядом', -0.15), 2: ('никто', -0.15)},
        's03': {1: ('форме', -0.6)},
        's04': {1: ('тюрьм', -0.2)},
        's05': {1: ('ствол', -0.25), 2: ('кассу', -0.2)},
        's06': {1: ('фото', -0.5)},
        's07': {1: ('монти', -0.2), 2: ('драку', -0.25)},
        's08': {1: ('прорыва', -0.2), 2: ('привозит', -0.1)},
        's09': {1: ('какое', -0.15)},
        's10': {1: ('сдержив', -0.15), 2: ('палишь', -0.15), 3: ('психом', -0.35)}}
COVER_SHOT = 0; COVER_TEXT = ('НЕ ДОВЕРЯЙ', 'ЭТОЙ УЛЫБКЕ', 'GTA 6 • ЛЮЧИЯ')
