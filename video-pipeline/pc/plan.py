# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, A=Trailer 1, O=Out Now, C=Official Cover Art Landscape (GTAVI_Videos.zip),
# V/Y = Jason / Lucia video clips (GTAVI_Videos.zip), IMG=official screenshots. Line -> shot list in upload_texts.md. Windows checked against scene cuts.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
def egg(src, a, b, cx, cy, w1, hold=0.35, **kw):   # whole frame -> red box -> smooth zoom onto the detail, then hold
    return dict(src=src, a=a, b=b, keys=[(0, WIDE), (0.15, WIDE), (1 - hold, cx, cy, w1, False), (1, cx, cy, w1 * 0.9, False)], ring=[2], **kw)
def stilegg(name, cx, cy, w1, weight=2.6, hold=0.35, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.12, WIDE), (1 - hold, cx, cy, w1, False), (1, cx, cy, w1 * 0.92, False)], ring=[2], **kw)
ZF = 0.8
JD = 'shz/People/Jason Duval/Jason_Duval_%02d.jpg'; JL = 'shz/People/Jason and Lucia/Jason_and_Lucia_%02d.jpg'
PLAN = {
 's00': [dict(src=IMG(JD % 19), a=0, b=2.4, still=True, keys=[(0, 2350, 640, 2100, False), (1, 2350, 640, 1500, False)]), push('Y', 0.0, 1.48, 1920, 900, 2600, 2000)],  # Jason's tense face close from frame 0 (hook) -> Lucia close
 's01': [push('O', 0.6, 2.6, 1920, 1080, None, 1100), still(JD % 14, 1900, 900, 2300)],                        # Rockstar logo «Rockstar молчит» -> men talking «правда / слух»
 's02': [push('C', 22.6, 26.4, 1920, 1050, None, 3300), egg('O', 20.0, 28.55, 1880, 1730, 1700, hold=0.5, rbox=(0.36, 0.1), ringhold=True, nocap=True)],  # «NOVEMBER 19, 2026» -> end card, box on PS5 / Xbox Series X|S
 's03': [push('A', 64.6, 65.6, 1920, 1500, None, 3000), push('A', 66.7, 67.65, 1920, 1250, None, 3000), still(JD % 4, 1250, 650, 2000)],  # TV news -> Weazel News -> Jason reading his phone
 's04': [push('A', 46.56, 47.5, 1920, 1080, None, 2600), push('A', 49.93, 51.1, 1920, 1080, None, 2600)],  # social feed posts with comments = the rumour spreads again
 's05': [still(JD % 3, 1900, 900, 2400), push('X', 464.6, 467.5, 1920, 1080, None, 2800)],                    # Jason fishing = waiting «полтора года» -> the RDR2 landscape ad on TV «Red Dead»
 's06': [push('X', 462.0, 464.45, 1950, 1100, None, 2400), push('T', 162.3, 164.6, 1920, 1080, None, 2600)],  # TV in a living room -> «CAPTURED ON PS5» end card «на консолях»
 's07': [push('V', 0.0, 0.98, 1920, 900, None, 2400), push('T', 33.22, 34.58, 1900, 1100, None, 2600)],        # Jason masked (twist) -> hand on a cash register «продаж»
 's08': [push('A', 62.56, 63.54, 1700, 1300, None, 2700), push('C', 14.5, 18.6, 1920, 1080, None, 2200)],  # Lucia in a car with a fist of cash «огромные деньги» -> box art waiting
 's09': [still(JL % 7, 1800, 1000, 2600), push('C', 6.0, 10.5, 1920, 1080, None, 3000)],                     # Jason & Lucia -> glowing VI logo on «пиши в комменты»
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('до', -0.1)},
        's01': {1: ('давай', -0.1)},
        's02': {1: ('консол', -0.15)},
        's03': {1: ('журналист', -0.1), 2: ('аноним', -0.1)},
        's04': {1: ('мол', -0.1)},
        's05': {1: ('арет', -0.1)},
        's06': {1: ('по', -0.1)},
        's07': {1: ('у', -0.1)},
        's08': {1: ('так', -0.1)},
        's09': {1: ('пиши', -0.15)}}
COVER_SHOT = 0; COVER_TEXT = ('GTA 6 НА ПК', 'УЖЕ СКОРО?', 'GTA 6 • ПК')
