# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1, False)], **kw)
def still(n, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(n), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1, False)], **kw)
PLAN = {
 's00': [push('X', 900.5, 902.6, 1622, 700, 2300, 1350), push('L', 64.0, 67.1, 1700, 800, None, 2300)],
 's01': [push('X', 894.4, 898.0, 1090, 700, None, 1450), still(4, 1808, 640, 1350)],
 's02': [push('X', 908.5, 914.9, 1920, 1000, None, 2600), push('X', 999.4, 1003.7, 2200, 900, None, 2700)],
 's03': [push('X', 717.1, 720.7, 2100, 1300, None, 2500), push('L', 35.1, 36.5, 1920, 1080, None, 2600)],
 's04': [dict(src='A', a=62.5, b=63.6, keys=[(0, WIDE), (0.12, WIDE), (1, 1600, 1400, 2500, False)]), push('X', 568.8, 570.8, 1920, 1080, None, 2700)],
 's05': [push('X', 1442.0, 1446.6, 2200, 900, None, 2200), still(1, 2300, 760, 1500)],
 's06': [push('X', 1020.4, 1024.8, 2084, 900, None, 1900), push('T', 81.4, 83.1, 1920, 1080, None, 2700)],
 's07': [push('L', 36.5, 38.0, 1779, 895, None, 1800), push('X', 1525.8, 1531.0, 1920, 1080, None, 2400), push('T', 106.7, 110.5, 1710, 760, None, 1400)],
 's08': [push('X', 905.3, 908.5, 1587, 847, 2400, 1450), still(2, 1500, 1700, 1700)],
 's09': [still(3, 2358, 360, 1300), push('X', 898.0, 900.5, 1920, 1000, None, 1800)],
 's10': [push('L', 47.0, 48.9, 1920, 1200, None, 2700), push('L', 68.5, 70.9, 1920, 1080, None, 2600)],
 's11': [push('X', 1013.2, 1017.2, 1920, 1000, None, 2200), push('X', 1569.9, 1572.8, 1920, 1080, None, 2600)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('предал', -0.1)}, 's01': {1: ('обаян', -0.15)}, 's02': {1: ('так', -0.1)}, 's03': {1: ('берут', -0.1)},
        's04': {1: ('отмыв', -0.15)}, 's05': {1: ('рауль', -0.15)}, 's06': {1: ('срочно', -0.1)}, 's07': {1: ('рауль', -0.15), 2: ('мендес', -0.15)},
        's08': {1: ('та', -0.1)}, 's09': {1: ('но', -0.1)}, 's10': {1: ('вертол', -0.6)}, 's11': {1: ('опасн', -0.1)}}
