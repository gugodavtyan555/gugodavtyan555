"""Shrinks site/img product PNGs to 256-colour palette PNGs (about 7x smaller) so the site worker stays under the size limit.

Already-optimised (palette) images are skipped. Usage: python3 optimize_images.py
"""
from pathlib import Path

from PIL import Image

for f in sorted((Path(__file__).resolve().parent.parent / "site" / "img").glob("*.png")):
    im = Image.open(f)
    if im.mode == "P":
        continue
    im.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)
    print("optimized", f.name)
