"""Vector puppets of the channel mascots (boy: bald, orange shirt; girl: long navy hair).
draw(who, st) -> RGBA image (500x760, feet at bottom-centre). st: dict(mouth 0..1, blink bool,
head_rot deg, head_dy px, arm deg, arm2 deg, brow 0..1, look -1..1, breathe px)."""
import math
from PIL import Image, ImageDraw
NAVY, WHITE, ORANGE, PINK, MOUTH, TONGUE = (22, 34, 92), (255, 255, 255), (248, 168, 40), (244, 150, 150), (150, 20, 45), (240, 110, 120)
SS = 2  # supersample
CW, CH = 500, 760
def P(*v): return [x * SS for x in v]

def _limb(d, x0, y0, ang, ln, hand=True):
    x1, y1 = x0 + math.sin(math.radians(ang)) * ln, y0 + math.cos(math.radians(ang)) * ln
    d.line(P(x0, y0, x1, y1), fill=NAVY, width=11 * SS, joint="curve")
    if hand: d.ellipse(P(x1 - 15, y1 - 15, x1 + 15, y1 + 15), fill=WHITE, outline=NAVY, width=8 * SS)

def _head(who, st):
    im = Image.new("RGBA", (CW * SS, CW * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = 250, 250; lk = st.get("look", 0) * 10
    if who == "L":  # back hair
        d.chord(P(cx - 155, cy - 145, cx + 150, cy + 135), 150, 390, fill=NAVY)
        d.polygon(P(cx - 152, cy - 10, cx - 140, cy + 190, cx - 70, cy + 180, cx - 40, cy + 60), fill=NAVY)
        d.polygon(P(cx + 145, cy - 10, cx + 125, cy + 150, cx + 70, cy + 140, cx + 60, cy + 40), fill=NAVY)
    else:  # ear
        d.ellipse(P(cx + 118, cy - 5, cx + 160, cy + 45), fill=WHITE, outline=NAVY, width=9 * SS)
    d.ellipse(P(cx - 135, cy - 125, cx + 135, cy + 125), fill=WHITE, outline=NAVY, width=10 * SS)
    if who == "L":  # bangs swept to the side
        d.chord(P(cx - 142, cy - 133, cx + 142, cy + 133), 192, 352, fill=NAVY)
        d.polygon(P(cx - 138, cy - 30, cx - 120, cy - 70, cx + 20, cy - 92, cx - 70, cy - 50, cx - 128, cy + 40), fill=NAVY)
    # cheeks
    bl = st.get("blush", 0)
    for sx in (-88, 88):
        r_ = 24 + 14 * bl; d.ellipse(P(cx + sx - r_, cy + 46 - r_ * .66, cx + sx + r_, cy + 46 + r_ * .66), fill=(244, int(150 - 60 * bl), int(150 - 60 * bl)))
        if bl > .5:
            for k in (-12, 0, 12): d.line(P(cx + sx + k - 5, cy + 36, cx + sx + k + 3, cy + 52), fill=(210, 60, 70), width=3 * SS)
    # eyes
    ey = cy - 5
    for sx in (-50, 50):
        x = cx + sx + lk
        eyes = st.get("eyes", "normal")
        if eyes == "shy" and not st.get("blink"): d.arc(P(x - 18, ey - 6, x + 18, ey + 22), 200, 340, fill=NAVY, width=7 * SS)
        elif eyes == "wide" and not st.get("blink"):
            d.ellipse(P(x - 20, ey - 24, x + 20, ey + 20), fill=WHITE, outline=NAVY, width=5 * SS); d.ellipse(P(x - 8, ey - 10, x + 8, ey + 6), fill=NAVY)
        elif st.get("blink"): d.arc(P(x - 16, ey - 8, x + 16, ey + 14), 200, 340, fill=NAVY, width=7 * SS)
        else: d.ellipse(P(x - 11, ey - 16, x + 11, ey + 14), fill=NAVY); d.ellipse(P(x - 5, ey - 12, x + 1, ey - 5), fill=WHITE)
    # brows
    b = st.get("brow", 0) * 14
    if who == "T":
        for sx in (-50, 50): d.arc(P(cx + sx - 22, ey - 52 - b, cx + sx + 22, ey - 22 - b), 200, 340, fill=NAVY, width=6 * SS)
    # mouth
    m = max(0.0, min(1.0, st.get("mouth", 0))); my = cy + 50; mw = 42 - 8 * m * st.get("round", 0)
    ms = st.get("mouth_shape")
    if ms == "o":
        d.ellipse(P(cx - 24, my - 6, cx + 24, my + 50), fill=MOUTH, outline=NAVY, width=7 * SS)
    elif ms == "wavy":
        pts = [(cx - 36 + i * 9, my + 10 + (6 if i % 2 else -6)) for i in range(9)]
        d.line([c * SS for q in pts for c in q], fill=NAVY, width=6 * SS, joint="curve")
    elif m < 0.08:
        d.arc(P(cx - 32, my - 26, cx + 32, my + 12), 20, 160, fill=NAVY, width=7 * SS)
    else:
        h = 12 + 48 * m
        d.chord(P(cx - mw, my - h * 0.35, cx + mw, my + h), 0, 180, fill=MOUTH, outline=NAVY, width=7 * SS)
        if m > 0.35: d.chord(P(cx - mw * 0.55, my + h * 0.45, cx + mw * 0.55, my + h * 1.05), 180, 360, fill=TONGUE)
    return im

def draw(who, st):
    im = Image.new("RGBA", (CW * SS, CH * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    br = st.get("breathe", 0); hip = 600
    # legs + feet
    for sx in (-28, 28):
        d.line(P(250 + sx, hip - 20, 250 + sx * 1.3, 715), fill=NAVY, width=11 * SS)
        fx = 250 + sx * 1.3 + (14 if sx > 0 else -14)
        d.ellipse(P(fx - 26, 705, fx + 26, 735), fill=NAVY)
    # arms behind body
    sy = 455 + br
    _limb(d, 198, sy, -40 - st.get("arm2", 0), 130); _limb(d, 302, sy, 40 + st.get("arm", 0), 130)
    # body
    col = ORANGE if who == "T" else WHITE
    d.polygon(P(195, 440 + br, 305, 440 + br, 335, 612, 165, 612), fill=col, outline=NAVY, width=9 * SS)
    # head (rotated around neck)
    h = _head(who, st).rotate(st.get("head_rot", 0), resample=Image.BICUBIC, center=(250 * SS, 375 * SS))
    im.alpha_composite(h, (0, int((330 + br + st.get("head_dy", 0)) * SS) - 250 * SS + 0))
    return im.resize((CW, CH), Image.LANCZOS)
