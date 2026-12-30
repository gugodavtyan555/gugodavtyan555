# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X=An Extended Look, T=Trailer 2, A=Trailer 1, O=Out Now, V=Boobie_Ike_Video_Clip, IMG=official screenshots.
# Every line is cut to a shot that shows what it says (line -> shot list in upload_texts.md).
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.1, WIDE), (1, cx, cy, w1 * ZF, False)], **kw)
ZF = 0.8
P = 'shz/People/'; BI_ = P + 'Boobie Ike/Boobie_Ike_%02d.jpg'; DQ = P + "DreQuan Priest/DreQuan_Priest_%02d.jpg"; VC = 'shz/Places/Vice City/Vice_City_%02d.jpg'
PLAN = {
 's00': [push('X', 1052.6, 1054.5, 1920, 1000, None, 3000), still(BI_ % 3, 1920, 800, 2200), push('V', 0.0, 1.0, 1920, 1080, None, 3000)],
 's01': [still(VC % 1, 1920, 1000, 3000), still(VC % 4, 1920, 900, 2800), still(VC % 10, 1920, 1000, 3000), still(VC % 7, 1920, 1000, 2900), still(DQ % 4, 1920, 1000, 2900)],
 's02': [push('X', 1059.8, 1061.75, 1920, 1080, None, 3000), still(P + 'Real Dimez/Real_Dimez_01.jpg', 1920, 1000, 2900), still(VC % 18, 1920, 1000, 2800)],
 's03': [still(DQ % 3, 1920, 900, 2700), push('X', 1054.6, 1059.4, 1920, 1000, None, 3100), push('X', 437.0, 440.6, 1920, 1080, None, 3000)],
 's04': [push('X', 441.0, 444.6, 1920, 1080, None, 3000), still(BI_ % 4, 1920, 900, 2600), push('X', 1237.0, 1241.0, 2300, 1000, None, 3000), still(DQ % 2, 2900, 1100, 2400)],
 's05': [push('X', 762.5, 766.5, 1920, 1200, None, 3000), push('T', 33.22, 34.58, 2600, 1100, None, 2600)],
 's06': [still(VC % 23, 1920, 1000, 2900), still(P + 'Jason Duval/Jason_Duval_18.jpg', 650, 1650, 1700, weight=3)],
 's07': [push('T', 140.05, 141.8, 1920, 1000, None, 2800)],
 's08': [still(BI_ % 1, 1600, 1000, 2300), still(VC % 21, 1920, 900, 2800), still(VC % 19, 2300, 1000, 2700)],
 's09': [still(DQ % 1, 1920, 900, 2700), push('O', 12.7, 14.1, 1920, 1000, None, 3000), still(P + 'Real Dimez/Real_Dimez_04.jpg', 1920, 1000, 2800)],
 's10': [still(VC % 25, 1920, 1000, 3000), still(BI_ % 2, 1900, 800, 3000, weight=4), still(VC % 27, 1920, 1000, 3000)],
}
# cut to the next shot when the line names what it shows: {seg: {shot index: (word stem, offset s)}}
ANCH = {'s00': {1: ('буби', -0.15), 2: ('этот', -0.15)},
        's01': {1: ('улиц', -0.25), 2: ('недвиж', -0.2), 3: ('стрип', -0.2), 4: ('студи', -0.2)},
        's02': {1: ('студи', -0.25), 2: ('деньги', -0.2)},
        's03': {1: ('приводит', -0.2), 2: ('квартир', -0.35)},
        's04': {1: ('скоро', -0.2), 2: ('отправит', -0.2), 3: ('вместе', -0.15)},
        's05': {1: ('собирает', -0.25)},
        's06': {1: ('воры', -0.2)},
        's08': {1: ('улиц', -0.3), 2: ('каждый', -0.2)},
        's09': {1: ('лейбл', -0.25), 2: ('вложил', -0.3)},
        's10': {1: ('джек', -0.3), 2: ('пиши', -0.25)}}
COVER_SHOT = 1; COVER_TEXT = ('НЕ ВЕРЬ', 'ЕГО УЛЫБКЕ', 'GTA 6 • БУБИ АЙК')
