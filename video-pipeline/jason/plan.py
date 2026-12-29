# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: A=Trailer 1, T=Trailer 2, L=Launch Trailer, X=An Extended Look, IMG=official screenshots.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
J = 'shz/People/Jason Duval/Jason_Duval_%02d.jpg'; BR = 'shz/People/Brian Heder/Brian_Heder_%02d.jpg'
PLAN = {
 's00': [still(J % 10, 1920, 900, 2600), push('A', 19.25, 20.7, 1920, 1080, None, 2700), still(J % 9, 1900, 1000, 2600), push('L', 40.5, 42.3, 1700, 1200, None, 2400)],
 's01': [push('X', 717.15, 718.85, 1920, 1000, None, 2600), push('X', 718.95, 720.6, 1920, 1000, None, 2600), still(J % 5, 1900, 900, 2600)],
 's02': [push('L', 7.0, 9.95, 2200, 900, None, 2400), still(J % 7, 1900, 900, 2500), push('L', 11.95, 14.15, 2300, 900, None, 2400)],
 's03': [push('L', 2.7, 6.95, 1900, 900, None, 2500), push('T', 13.7, 18.8, 1920, 1000, None, 2700)],
 's04': [still(J % 17, 1900, 1000, 2600), push('X', 1029.9, 1033.0, 1920, 1080, None, 2700)],
 's05': [push('T', 83.15, 85.05, 1920, 1100, None, 2700), push('X', 1569.9, 1572.8, 1920, 1080, None, 2700), push('L', 29.5, 30.45, 1920, 1000, None, 2700), push('L', 27.85, 29.4, 1920, 1100, None, 2600)],
 's06': [push('L', 30.75, 32.7, 1920, 1080, None, 2600), still(J % 16, 1900, 1000, 2600), push('L', 65.05, 66.7, 1920, 1080, None, 2600)],
 's07': [push('T', 49.85, 51.85, 1920, 1000, None, 2700), push('A', 5.05, 6.5, 1920, 1080, None, 2700)],
 's08': [still(J % 2, 1700, 900, 2500, weight=5), push('X', 1550.75, 1552.45, 1920, 1080, None, 2700)],
 's09': [still(BR % 4, 1920, 1000, 2700), push('X', 1568.35, 1569.85, 1920, 1080, None, 2700), push('T', 85.15, 85.95, 1920, 1080, None, 2700)],
 's10': [push('X', 1042.2, 1045.0, 1920, 1080, None, 2700), push('L', 67.05, 68.45, 1900, 1000, None, 2500), push('X', 1572.8, 1576.2, 1920, 1080, None, 2600)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('спрятан', -0.1), 2: ('вспомина', -0.1), 3: ('пропустил', -0.2)}, 's01': {1: ('бандит', -0.15), 2: ('армию', -0.15)}, 's02': {1: ('проблем', -0.25), 2: ('кредит', -0.1)},
        's03': {1: ('работает', -0.1)}, 's04': {1: ('спрятан', -0.1)}, 's05': {1: ('медитац', -0.3), 2: ('джейсон', -0.1), 3: ('голос', -0.15)},
        's06': {1: ('один', -0.1), 2: ('другой', -0.1)}, 's07': {1: ('наказать', -0.2)}, 's08': {1: ('наркотик', -0.3)}, 's09': {1: ('теперь', -0.1), 2: ('возит', -0.15)},
        's10': {1: ('тишин', -0.2), 2: ('нашёл', -0.45)}}
COVER_SHOT = 0; COVER_TEXT = ('ТАЙНА', 'ДЖЕЙСОНА', 'GTA 6')
