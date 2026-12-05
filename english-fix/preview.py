"""Scene previews: python3 preview.py -> out/scenes.png (all scenes side by side)."""
import os, make, scenes, puppets
from PIL import Image, ImageDraw
os.makedirs("out", exist_ok=True); tiles = []
import sys
names = sys.argv[1:] or list(scenes.SCENES)
for name in names:
    fn = scenes.SCENES[name]
    im = fn(); d = ImageDraw.Draw(im)
    for who, cx, sc, mo in (("T", 290, .62, .7), ("L", 790, .5, 0)):
        p = puppets.draw(who, dict(mouth=mo, look=.8 if who == "L" else 0, arm=-30 if who == "T" else 0))
        p = p.resize((int(p.width * sc * 2), int(p.height * sc * 2)), Image.LANCZOS); im.paste(p, (int(cx - p.width / 2), 1500 - p.height), p)
    make.bubble(d, im, [{"w": w, "on": True, "bad": False} for w in "Stop saying I am agree!".split()], 290, 780)
    make.chip(d, "I am agree"); f = make.F(70); d.rectangle((0, 0, make.W, 110), fill=(0, 0, 0)); d.text((30, 15), name.upper(), font=f, fill="white")
    tiles.append(im.resize((540, 960)))
sheet = Image.new("RGB", (540 * len(tiles) + 20 * (len(tiles) - 1), 960), "white")
for i, t in enumerate(tiles): sheet.paste(t, (i * 560, 0))
o = "out/scenes_" + "_".join(n[:3] for n in names) + ".png" if sys.argv[1:] else "out/scenes.png"; sheet.save(o); print(o)
