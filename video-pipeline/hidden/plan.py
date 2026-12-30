# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, IMG=official screenshots / single frames of X (st/).
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md).
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def egg(src, a, b, cx, cy, w1, track=False, hold=0.35, **kw):   # whole frame -> red ring -> smooth zoom onto the hidden detail, then hold on it
    return dict(src=src, a=a, b=b, keys=[(0, WIDE), (0.15, WIDE), (1 - hold, cx, cy, w1, track), (1, cx, cy, w1 * 0.9, track)], ring=[2], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
def stilegg(name, cx, cy, w1, weight=3.0, hold=0.35, zf=0.9, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.12, WIDE), (1 - hold, cx, cy, w1, False), (1, cx, cy, w1 * zf, False)], ring=[2], **kw)
ZF = 0.8
LK = 'shz/Places/Leonida Keys/Leonida_Keys_%02d.jpg'
PLAN = {
 's00': [push('X', 455.0, 458.4, 1920, 1050, None, 2700), push('X', 459.6, 461.9, 1920, 1050, None, 2500)],
 's01': [push('X', 382.7, 384.4, 1700, 700, None, 2000), egg('X', 438.25, 440.55, 2760, 420, 950, True, hold=0.45, path='fleeca_path.json', rbox=(0.1, 0.09)),
         stilegg('st/fleeca.png', 2760, 420, 760, 3.0, rbox=(0.13, 0.12))],
 's02': [still(LK % 3, 2280, 560, 2400), egg('T', 90.40, 91.95, 2620, 750, 1500), still(LK % 5, 1920, 1000, 2900)],
 's03': [push('X', 462.0, 464.45, 1920, 1050, None, 2500), push('X', 467.6, 470.65, 1900, 900, None, 2700), push('X', 470.75, 477.9, 2700, 1200, None, 2600),
         stilegg('st/prairie.png', 830, 1378, 880, 3.0, zf=1.0, capy=1590)],
 's04': [push('X', 459.6, 461.9, 1920, 1050, None, 2400), push('X', 464.55, 467.5, 1920, 1100, None, 3000), stilegg('st/forest.png', 2250, 1150, 2300, 3.4)],
 's05': [push('X', 1047.0, 1048.9, 1920, 1000, None, 2600), push('X', 380.0, 382.6, 1920, 1080, None, 2900)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('заметили', -0.2)},
        's01': {1: ('среди', -0.2), 2: ('это', -0.15)},
        's02': {1: ('внутри', -0.2), 2: ('ирма', -0.25)},
        's03': {1: ('милые', -0.2), 2: ('потом', -0.2), 3: ('всего', -0.15)},
        's04': {1: ('фанат', -0.2), 2: ('почти', -0.25)},
        's05': {1: ('пиши', -0.2)}}
COVER_SHOT = 12; COVER_TEXT = ('СПРЯТАЛИ', 'ДРУГУЮ ИГРУ', 'GTA 6 • ПАСХАЛКИ')
