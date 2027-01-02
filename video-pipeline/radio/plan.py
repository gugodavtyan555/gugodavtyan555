# shot plan for render.py (exec'd there). key = (u, cx, cy, w, track) in 4K source pixels, WIDE = whole frame.
# Only Rockstar official media: X = An Extended Look, A = Trailer 1, IMG = official screenshots (GTAVI_Screenshots.zip)
# and official radio-station art from rockstargames.com/VI/music (station icons + backgrounds, composed to 3840x2160 in dl/radio/prep).
# Line -> shot list in upload_texts.md.
def push(src, a, b, cx=1920, cy=1080, w0=None, w1=2500, **kw):   # full shot (or w0) -> smooth push to (cx, cy, w1)
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=src, a=a, b=b, keys=[k0, (0.12, WIDE) if w0 is None else (0.12, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def still(name, cx, cy, w1, weight=2.6, w0=None, **kw):
    k0 = (0, WIDE) if w0 is None else (0, cx, cy, w0, False)
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[k0, (0.1, WIDE) if w0 is None else (0.1, cx, cy, w0, False), (1, cx, cy, w1 * ZF, False)], **kw)
def pan(name, p0, p1, weight=2.6, **kw):   # still: smooth move from p0=(cx,cy,w) to p1
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, *p0, False), (1, *p1, False)], **kw)
ZF = 0.8
R = 'radio/prep/'; LC = 'shz/People/Lucia Caminos/Lucia_Caminos_%02d.jpg'; AM = 'shz/Places/Ambrosia/Ambrosia_%02d.jpg'
PLAN = {
 's00': [still(LC % 10, 2000, 900, 1500, 2.2, w0=1900), still(R + 'icon_cocoteo.jpg', 1920, 1080, 1500, 2.4, w0=2000)],   # Lucia's face close in a car at night (hook, from frame 0) -> Cocoteo FM icon on «Бэд Банни»
 's01': [pan(R + 'grid6.jpg', (1920, 1080, 2400), (1920, 1080, 1700), 3.6), push('X', 1127.6, 1130.0, 1900, 1150, None, 2300)],   # 6 official station icons «больше двадцати» -> Lucia walks on foot «пешком»
 's02': [pan(R + 'chamber_bg.jpg', (2320, 1000, 2600), (2320, 760, 1500), 3.0), still(R + 'icon_the.jpg', 1920, 1080, 1550, 2.0, w0=2100)],   # The Chamber art (skeleton metalhead) -> The Chamber 106.6 icon «легенды»
 's03': [pan(R + 'country_bg.jpg', (1700, 1000, 2500), (1640, 900, 1500), 3.0), push('X', 1119.3, 1122.35, 1920, 1080, None, 2400)],   # Back Country art (guitarist on an airboat) -> night drive through Vice City «Vice City FM»
 's04': [push('X', 508.0, 513.0, 1920, 1250, None, 2300), push('X', 1122.5, 1127.4, 1920, 1000, None, 2200)],   # driving with the radio on «ток-радио» -> Lucia driving at night
 's05': [still(AM % 1, 1920, 1100, 2300, 3.0), still(AM % 5, 1920, 1080, 2300, 3.0)],   # Ambrosia town street «Амброзия» -> car dashboard in Ambrosia = campaign ad on the car radio
 's06': [push("X", 1096.0, 1099.6, 1920, 1080, None, 2400), push('X', 1104.1, 1108.4, 1920, 1080, None, 2400)],   # people filming on phones «подкаст» -> livestream UI on the street «название»
 's07': [push('A', 32.62, 34.08, 1920, 1080, None, 2200), push('A', 31.05, 32.55, 1920, 1080, None, 2600), push('T', 153.0, 156.2, 1920, 1000, None, 2600), pan(R + 'radio_bg.jpg', (1920, 1080, 3000), (1920, 1150, 1700), 3.0)],   # neon Vice City night «поворот» -> night aerial of Vice City «станцию Kaleidoscope» -> sunset skyline «обладатель Оскара» -> official radio-page art (night street party) «голос Шрама»
 's08': [pan(R + 'grid6.jpg', (1920, 1080, 1700), (1920, 1080, 2600), 3.0)],   # station icons «какую станцию включишь первой?»
}
ANCH = {'s00': {1: ('бет', -0.1)},
        's01': {1: ('пешк', -0.15)},
        's02': {1: ('да', -0.1)},
        's03': {1: ('вайс', -0.1)},
        's04': {1: ('певиц', -0.1)},
        's05': {1: ('кандидат', -0.1)},
        's06': {1: ('назван', -0.1)},
        's07': {1: ('станц', -0.1), 2: ('обладат', -0.1), 3: ('да', -0.1)}}
COVER_SHOT = 0; COVER_TEXT = ('ДИЧЬ', 'НА РАДИО', 'GTA 6 • РАДИО')
