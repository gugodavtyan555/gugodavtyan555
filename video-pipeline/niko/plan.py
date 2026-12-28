# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: A=Trailer 1, T=Trailer 2, L=Launch Trailer, O=Out Now, X=An Extended Look.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.72   # deeper landing so the picture fills more of the phone screen
def still(rel, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(rel), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1, False)], **kw)
IV = os.path.exists(DL + 'iv/1.jpg')   # GTA IV official art (rockstargames.com newswire), used where the line is about Niko himself
PLAN = {
 's00': ([still('iv/1.jpg', 1920, 1000, 1150, 2.0)] if IV else [push('O', 7.6, 8.9, 1920, 1000, None, 2700)]) + [push('X', 1548.6, 1550.6, 2000, 1000, None, 2600)],
 's01': [push('A', 77.0, 80.5, 1920, 1080, None, 2700), push('L', 26.45, 27.75, 1920, 1100, None, 2900), push('L', 40.45, 42.25, 1920, 1100, None, 2700)],
 's02': [push('A', 41.35, 42.35, 1920, 1200, None, 2300), push('A', 43.95, 45.4, 1920, 1250, None, 2300), push('A', 49.95, 52.15, 1920, 1150, None, 2300)],
 's03': [push('A', 63.65, 64.55, 1500, 1780, None, 2600), push('A', 64.65, 65.55, 1920, 1300, None, 2600), push('A', 66.75, 67.65, 1700, 1760, None, 2600)],
 's04': [push('O', 27.05, 28.45, 1920, 1080, None, 1250), push('O', 22.6, 25.4, 1920, 1000, None, 2700)],
 's05': [push('L', 68.55, 70.85, 1920, 900, None, 2600), push('X', 1374.2, 1378.0, 1920, 1000, None, 2500)],
 's06': [push('X', 570.9, 572.7, 1920, 1000, None, 2700), push('X', 672.0, 679.8, 2100, 950, None, 2200), push('A', 23.35, 24.75, 2100, 1150, None, 2400)],
 's07': ([still('iv/2.jpg', 1920, 1080, 1300, 2.2, fc=(0.5, 0.3))] if os.path.exists(DL + 'iv/2.jpg') else [push('X', 1382.2, 1386.0, 1920, 1000, None, 2500)]) + [push('L', 64.05, 67.05, 1920, 1000, None, 2400)],
 's08': [push('X', 1386.2, 1388.7, 1920, 1000, None, 2600), push('X', 1472.5, 1476.3, 1920, 1000, None, 2300)],
 's09': [push('A', 30.75, 32.55, 1920, 1080, None, 2700)] + ([still('iv/1.jpg', 1920, 700, 1000, 2.0)] if IV else []),
 's10': [push('L', 47.05, 48.85, 1920, 1100, None, 2600), push('X', 1427.3, 1431.1, 1300, 1000, None, 2350)],
 's11': [push('L', 67.15, 68.45, 1920, 1000, None, 2700), push('A', 35.75, 37.35, 1920, 1080, None, 2600)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('стоп', -0.1)}, 's01': {1: ('ник', -0.1), 2: ('джейсон', -0.1)}, 's02': {1: ('один', -0.1), 2: ('потом', -0.1)},
        's03': {2: ('два', -0.1)}, 's04': {1: ('новых', -0.45)}, 's05': {1: ('пятой', -0.15)}, 's06': {1: ('приход', -0.15), 2: ('пропав', -0.1)},
        's07': {1: ('титрах', -0.4)}, 's08': {1: ('когда', -0.1)}, 's09': {1: ('он', -0.1)}, 's10': {1: ('просто', -0.15)}, 's11': {1: ('пиши', -0.1)}}
COVER_SHOT = 0; COVER_TEXT = ('НИКО', 'УЖЕ В ИГРЕ', 'GTA 6')
