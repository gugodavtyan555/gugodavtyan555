# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, L=Launch Trailer, IMG=official screenshots.
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md).
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
def hud(a, b, cx, cy, rbox, w1=850, camy=370):   # gameplay shot -> zoom into the HUD in the top-right corner, red box stays on it
    return dict(src='X', a=a, b=b, free=True, mark=(cx, cy), keys=[(0, 2600, 760, 2500, False), (0.08, 2600, 760, 2500, False), (0.62, cx, camy, w1, False), (1, cx, camy, w1 * 0.93, False)],
                ring=[2, 3], ringhold=True, nocap=True, rbox=rbox)
ZF = 0.8
JD = 'shz/People/Jason Duval/Jason_Duval_%02d.jpg'; VC = 'shz/Places/Vice City/Vice_City_%02d.jpg'
STARS = (3638, 92, (0.17, 0.05)); ICONS = (3645, 160, (0.165, 0.04))
LC = 'shz/People/Lucia Caminos/Lucia_Caminos_%02d.jpg'
PLAN = {
 's00': [push('X', 783.2, 786.6, 2030, 600, None, 2000), push('X', 878.3, 881.8, 1900, 1100, None, 2600)],
 's01': [hud(926.8, 931.6, *STARS)],
 's02': [hud(931.8, 936.6, *ICONS)],
 's03': [push('T', 148.27, 149.24, 1900, 1080, None, 2800), push('X', 862.6, 866.6, 1900, 1100, None, 2700)],
 's04': [push('X', 744.5, 749.0, 2150, 700, None, 2400), still(VC % 17, 1500, 1500, 2700, weight=3.2)],
 's05': [push('T', 117.95, 118.8, 2400, 950, None, 2800), push('X', 868.5, 872.4, 1900, 1100, None, 2700)],
 's06': [push('X', 856.0, 858.2, 1900, 1100, None, 2700), still(JD % 5, 1900, 1000, 2600)],
 's07': [push('X', 920.3, 924.9, 1920, 1300, None, 2800), hud(950.3, 954.6, *STARS)],
 's08': [hud(954.6, 958.4, *ICONS), push('X', 482.0, 484.6, 1900, 1000, None, 2600)],
 's09': [push('X', 848.6, 851.0, 1900, 1000, None, 2700), push('X', 841.6, 845.9, 1300, 700, None, 2400)],
 's10': [still(LC % 13, 2200, 1000, 2600, weight=2.6), still(VC % 6, 1100, 900, 2400, weight=3.0)],
 's11': [push('T', 46.2, 49.4, 2300, 1100, None, 2800), push('L', 70.9, 72.0, 2600, 1000, None, 2900)],
 's12': [still(JD % 11, 2400, 800, 2700, weight=4.0)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('уйти', -0.15)}, 's03': {1: ('но', -0.1)}, 's04': {1: ('обкладыва', -0.15)}, 's05': {1: ('охота', -0.15)},
        's06': {1: ('твой', -0.15)}, 's07': {1: ('звёзды', -0.25)}, 's08': {1: ('так', -0.15)}, 's09': {1: ('вертол', -0.15)},
        's10': {1: ('успоко', -0.4)}, 's11': {1: ('правда', -0.15)}}
COVER_SHOT = 21; COVER_TEXT = ('НЕ ЗЛИ', 'КОПОВ', 'GTA 6 • ВАЙС-СИТИ')
