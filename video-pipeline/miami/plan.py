# shot plan for render.py (exec'd there). Panes: 'top' = GTA 6 (Rockstar official media only: A=Trailer 1, T=Trailer 2, X=Extended Look,
# IMG=official screenshots), 'bot' = real Florida (US-government public-domain video from DVIDS: 877300 USACE Miami Beach 03.2023,
# 913911 USCG Station Miami Biscayne Bay 02.2024, 870601 USACE South Florida wildlife 01.2022, 551583 US Navy Florida Keys 09.2017),
# 'full' = full-screen shots. key = (u, cx, cy, w) in 3840x2160 source pixels (w = source px across the pane width).
# Windows checked against scene cuts (A: 19.17 20.73 21.73 23.27 32.57 34.13 35.67 37.43 42.4 43.9 45.47; T: 125.77 126.73 140.03 141.83 149.27).
FILLP = 3840 * 0.99; FILLT = 1728 * PW / PH * 0.99   # pane fill widths (16:9 / Trailer 2 letterbox)
def P(src, a, b, cx=1920, cy=1080, w1=None, w0=None, c0=None, **kw):   # pane shot: fill -> smooth push
    f = FILLT if src == 'T' else min(FILLP, 2160 * PW / PH * 0.99)
    w0 = w0 or f; w1 = w1 or w0 * 0.78; x0, y0 = c0 or (cx, cy + (1080 if src == 'T' else 0) * 0)
    return dict(src=src, a=a, b=b, keys=[(0, x0, y0, w0, False), (1, cx, cy, w1, False)], **kw)
def PS(name, cx=1920, cy=1080, w1=2600, weight=2.6, **kw):   # pane still
    f = min(FILLP, 2160 * PW / PH * 0.99)
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, 1920, 1080, f, False), (1, cx, cy, w1, False)], **kw)
def F(src, a, b, cx=1920, cy=1080, w1=1215, **kw):   # full screen: whole 16:9 frame -> push to full height
    return dict(src=src, a=a, b=b, keys=[(0, WIDE), (0.18, WIDE), (1, cx, cy, w1, False)], **kw)
def FS(name, cx=1920, cy=1080, w1=1215, weight=2.6, **kw):
    return dict(src=IMG(name), a=0, b=weight, still=True, keys=[(0, WIDE), (0.15, WIDE), (1, cx, cy, w1, False)], **kw)
VC = 'shz/Places/Vice City/Vice_City_%02d.jpg'; LK = 'shz/Places/Leonida Keys/Leonida_Keys_%02d.jpg'; GR = 'shz/Places/Grassrivers/Grassrivers_%02d.jpg'
PLAN = {
 's00': {'top': [P('X', 541.84, 544.04, 1920, 1080), PS(VC % 6, 1920, 1000, 2600)],
         'bot': [P('877300', 88.0, 91.6, 1920, 1000), P('877300', 91.6, 95.0, 1920, 1000)]},
 's01': {'top': [P('A', 32.62, 34.08, 1920, 1100), P('T', 125.82, 126.68, 1900, 1080), P('T', 125.82, 126.68, 2850, 760, 1500, c0=(1920, 1080))],
         'bot': [P('877300', 95.0, 99.2, 1920, 1000), P('877300', 99.2, 103.6, 1920, 1000)]},
 's02': {'top': [PS(VC % 5, 1500, 800, 2400), P('A', 21.78, 23.22, 1920, 1100)],
         'bot': [P('877300', 33.6, 37.0, 2700, 950, 1900), P('877300', 104.6, 109.6, 1920, 1000)]},
 's03': {'top': [PS(VC % 15, 1920, 900, 2600, 2.2), P('T', 140.08, 141.78, 1920, 1000)],
         'bot': [P('913911', 1.0, 6.0, 1920, 900), P('913911', 44.5, 49.5, 1920, 1000)]},
 's04': {'top': [P('T', 152.8, 155.9, 1920, 900)],
         'bot': [P('913911', 54.2, 62.5, 1920, 1000)]},
 's05': {'top': [P('A', 35.72, 37.38, 1920, 1000), PS(LK % 1, 1900, 900, 2600)],
         'bot': [P('551583', 21.5, 28.5, 1920, 1080), P('551583', 28.5, 35.5, 1920, 1080)]},
 's06': {'top': [P('A', 19.2, 20.7, 1920, 1000), P('A', 20.76, 21.7, 1920, 1000), PS(GR % 5, 1920, 1000, 2600)],
         'bot': [P('870601', 32.0, 40.0, 1920, 1080), P('870601', 388.0, 398.0, 1700, 900, 2400)]},
 's07': {'top': [PS(GR % 1, 1900, 1500, 2600), PS(GR % 8, 1700, 1500, 2600)],
         'bot': [P('870601', 64.5, 72.0, 1920, 1080), P('870601', 249.0, 257.0, 1920, 1080)]},
 's08': {'full': [dict(src='A', a=42.44, b=43.86, keys=[(0, WIDE), (0.15, WIDE), (1, 1600, 1300, 1215, False)], ring=[2], ringhold=True, mark=(1965, 1545), rbox=(0.26, 0.16)), F('870601', 76.0, 86.0, 1920, 1080, 1215)]},
 's09': {'full': [F('A', 43.94, 45.43, 1920, 1080, 1215), dict(src='A', a=43.94, b=45.43, keys=[(0, 1920, 1080, 1215, False), (1, 1920, 1120, 1150, False)])]},
 's10': {'full': [FS(VC % 1, 1920, 1000, 1300), FS(VC % 27, 1920, 1000, 1300), FS(VC % 8, 1920, 1000, 1300)]},
}
# cut to the next shot when the line names what it shows: {(seg, pane): {shot index: (word stem, offset s)}}
ANCH = {('s01', 'top'): {1: ('столик', -0.3), 2: ('доминион', -0.5)}, ('s02', 'top'): {1: ('толп', -0.2)}, ('s02', 'bot'): {1: ('точно', -0.2)},
        ('s03', 'top'): {1: ('катер', -0.2)}, ('s06', 'top'): {1: ('фламинго', -0.6), 2: ('розов', -0.3)}, ('s06', 'bot'): {1: ('розов', -0.3)},
        ('s08', 'full'): {1: ('флорид', -0.2)}, ('s09', 'full'): {1: ('копи', -0.3)}, ('s10', 'full'): {1: ('флорид', -0.1), 2: ('где', -0.2)}}
PILL = {'s00': ('ГДЕ ИГРА?', 68, (255, 214, 40)), 's02': ('ПЛЯЖ', 64), 's03': ('ЗАЛИВ', 64), 's04': ('НАЙДИ ОТЛИЧИЕ', 62, (255, 60, 170), (255, 255, 255)),
        's05': ('ОСТРОВА', 64), 's06': ('БОЛОТА', 64), 's07': ('АЛЛИГАТОРЫ', 64), 's08': ('ЭТО БЫЛО В НОВОСТЯХ', 60, (235, 40, 55), (255, 255, 255)),
        's09': ('РЕАЛЬНОЕ ВИДЕО', 62, (235, 40, 55), (255, 255, 255)), 's10': ('А ТЫ УГАДАЛ?', 64)}
PLACE = {'s01': ('ВАЙС-СИТИ • ОУШЕН-ДРАЙВ', 'МАЙАМИ-БИЧ'), 's02': ('ВАЙС-СИТИ', 'МАЙАМИ-БИЧ'), 's03': ('ВАЙС-СИТИ', 'ЗАЛИВ БИСКЕЙН'),
         's04': ('ВАЙС-СИТИ', 'МАЙАМИ'), 's05': ('ЛЕОНИДА-КИС', 'ФЛОРИДА-КИС'), 's06': ('ГРАССРИВЕРС', 'ФЛОРИДА'), 's07': ('ГРАССРИВЕРС', 'ФЛОРИДА')}
COVER_T = 3.0; COVER_TEXT = ('ГДЕ ИГРА,', 'А ГДЕ МАЙАМИ?', 'GTA 6 • ВАЙС-СИТИ')
