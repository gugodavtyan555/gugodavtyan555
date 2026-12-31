# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, IMG=official screenshots / single frames of X (st/).
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md).
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
def stilegg(name, cx, cy, w1, weight=3.0, hold=0.35, zf=0.9, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.12, WIDE), (1 - hold, cx, cy, w1, False), (1, cx, cy, w1 * zf, False)], ring=[2], **kw)
ZF = 0.8
JD = 'shz/People/Jason Duval/Jason_Duval_%02d.jpg'; LK = 'shz/Places/Leonida Keys/Leonida_Keys_%02d.jpg'; JL = 'shz/People/Jason and Lucia/Jason_and_Lucia_%02d.jpg'
PLAN = {
 's00': [push('X', 963.6, 966.2, 1500, 1150, None, 2900), push('X', 1062.0, 1067.4, 1920, 1150, None, 2700)],
 's01': [push('T', 123.05, 124.5, 1900, 1150, None, 2700), push('X', 396.0, 400.0, 1800, 1100, None, 2500)],
 's02': [push('X', 1039.0, 1041.9, 1920, 1000, None, 2600), push('X', 686.5, 687.5, 1350, 900, None, 2300)],
 's03': [push('X', 733.82, 735.1, 1300, 1000, None, 2700), push('X', 549.65, 551.3, 2050, 1000, None, 2500), push('X', 552.0, 554.25, 1900, 1100, None, 2800)],
 's04': [still(JD % 12, 2350, 1000, 2600), push('X', 1092.0, 1094.9, 1350, 1150, None, 2500)],
 's05': [push('X', 1080.05, 1083.3, 1650, 1100, None, 2600), push('X', 1470.0, 1471.9, 1300, 1200, None, 2400)],
 's06': [push('X', 1447.3, 1449.2, 1920, 1250, None, 2600), push('X', 937.5, 940.5, 1920, 1100, None, 2800)],
 's07': [still(JD % 7, 1950, 1000, 2500), push('X', 1497.0, 1500.5, 1700, 1100, None, 2600)],
 's08': [push('X', 288.0, 291.5, 1800, 1100, None, 2500), push('X', 274.0, 277.8, 1900, 1100, None, 2500)],
 's09': [push('X', 314.0, 320.5, 1900, 1100, None, 2700), push('X', 162.0, 165.0, 1800, 1100, None, 2600)],
 's10': [still(LK % 1, 1900, 1000, 2900), push('X', 966.3, 969.55, 2300, 1100, None, 2900)],
 's11': [dict(src=IMG('st/hud.png'), a=0, b=3.0, still=True, keys=[(0, 3600, 132, 780, False), (1, 3600, 132, 730, False)], ring=[1], ringhold=True, nocap=True, rbox=(0.23, 0.105)), push('T', 8.2, 9.75, 1920, 1080, None, 2800), push('X', 498.0, 503.5, 1920, 1250, None, 2700)],
 's12': [still(JL % 13, 1700, 1000, 2600, weight=4.0), still(JD % 9, 1920, 1000, 2600)],
 's13': [push('X', 1131.0, 1136.9, 1920, 1080, None, 2700)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('вот', -0.15)}, 's01': {1: ('рокстар', -0.15)}, 's02': {1: ('видно', -0.15)}, 's03': {1: ('ружь', -0.15), 2: ('люди', -0.15)},
        's04': {1: ('длинный', -0.15)}, 's05': {1: ('игра', -0.15)}, 's06': {1: ('копы', -0.15)}, 's07': {1: ('хорошим', -0.15)},
        's08': {1: ('каждый', -0.15)}, 's09': {1: ('один', -0.15)}, 's10': {1: ('конце', -0.15)}, 's11': {1: ('дом', -0.15), 2: ('все', -0.15)},
        's12': {1: ('купленные', -0.15)}}
COVER_SHOT = 5; COVER_TEXT = ('ПОТЕРЯЕШЬ', 'ВСЁ', 'GTA 6 • ЧАСТЬ 2')
