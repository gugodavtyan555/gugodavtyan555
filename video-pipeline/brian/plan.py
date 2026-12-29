# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: A=Trailer 1, T=Trailer 2, L=Launch Trailer, X=An Extended Look, IMG=official screenshots.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
BR = 'shz/People/Brian Heder/Brian_Heder_%02d.jpg'; JL = 'shz/People/Jason and Lucia/Jason_and_Lucia_%02d.jpg'; RA = 'shz/People/Raul Bautista/Raul_Bautista_%02d.jpg'
PLAN = {
 's00': [still(BR % 3, 2080, 1050, 2400), push('T', 9.85, 11.4, 1920, 1080, None, 2700), still(BR % 4, 2700, 700, 2300), push('T', 83.15, 85.05, 1920, 1080, None, 2700)],
 's01': [still(BR % 1, 2000, 800, 2400), push('L', 3.0, 4.98, 1920, 1000, None, 2600), push('L', 10.0, 11.85, 1920, 1080, None, 2700), still(BR % 4, 520, 760, 1900)],
 's02': [push('T', 8.2, 9.75, 1920, 1000, None, 2700), push('T', 52.0, 54.2, 1700, 1000, None, 2600), push('T', 41.7, 43.7, 1920, 1080, None, 2700)],
 's03': [still(BR % 2, 2050, 900, 2500), push('T', 11.55, 13.6, 1920, 1000, None, 2700), push('L', 7.05, 9.9, 2200, 900, None, 2500)],
 's04': [push('L', 11.95, 14.15, 2300, 900, None, 2500), push('L', 64.1, 67.0, 1920, 1080, None, 2700), still(BR % 1, 2000, 760, 2000), still(JL % 6, 2700, 900, 2400)],
 's05': [push('T', 14.0, 16.4, 1920, 1000, None, 2700), still(BR % 4, 2300, 1100, 2600), push('T', 60.65, 63.05, 1920, 1080, None, 2700)],
 's06': [push('L', 27.9, 29.35, 1920, 1080, None, 2700), push('T', 139.15, 140.0, 1920, 1080, None, 2800), push('T', 86.05, 86.9, 1920, 1080, None, 2800), push('T', 119.7, 123.4, 1920, 1080, None, 2700), still(BR % 4, 560, 800, 1500)],
 's07': [push('X', 1029.9, 1032.9, 1920, 1080, None, 2700), still(BR % 2, 2050, 700, 2000), push('T', 81.45, 83.05, 1920, 1080, None, 2700)],
 's08': [push('T', 16.4, 18.75, 1920, 950, None, 2400), push('T', 20.55, 23.2, 1920, 1080, None, 2700), still(BR % 4, 1600, 1000, 3400)],
 's09': [still(JL % 1, 1700, 900, 2600), still(RA % 1, 1840, 800, 2400), still(JL % 2, 1700, 1100, 2700), push('L', 40.5, 42.3, 1700, 1200, None, 2400), push('L', 14.25, 15.1, 1920, 1080, None, 2800)],
 's10': [still(BR % 3, 2100, 1000, 1900), push('T', 140.05, 141.8, 1920, 1080, None, 2700), push('T', 9.85, 11.4, 1920, 1080, None, 2300), push('X', 1572.8, 1576.2, 1920, 1080, None, 2600)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('злоде', -0.15), 2: ('предаст', -0.15), 3: ('правда', -0.15)},
        's01': {1: ('кис', -0.3), 2: ('верф', -0.3), 3: ('лори', -0.25)},
        's02': {1: ('платит', -0.15), 2: ('аренд', -0.2)},
        's03': {1: ('других', -0.15), 2: ('грязн', -0.15)},
        's04': {1: ('замолч', -0.2), 2: ('радар', -0.2), 3: ('убить', -0.15)},
        's05': {1: ('подстав', -0.2), 2: ('спину', -0.3)},
        's06': {1: ('болот', -0.2), 2: ('ловушк', -0.2), 3: ('мёртв', -0.2), 4: ('заложник', -0.3)},
        's07': {1: ('брайан', -0.1), 2: ('завязыва', -0.2)},
        's08': {1: ('умирает', -0.2), 2: ('финал', -0.2)},
        's09': {1: ('раул', -0.2), 2: ('оружие', -0.2), 3: ('совет', -0.15), 4: ('соскоч', -0.2)},
        's10': {1: ('вышел', -0.2), 2: ('ждал', -0.15), 3: ('комментах', -0.3)}}
COVER_SHOT = 0; COVER_TEXT = ('БРАЙАН', 'ЗЛОДЕЙ?', 'GTA 6')
