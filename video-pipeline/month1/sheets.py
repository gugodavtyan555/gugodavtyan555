"""contact sheets of scene frames from 640x360 proxies: sheets.py PROXY.mp4 CUTS TAG OUTDIR [every]"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
px, cutsf, tag, od = sys.argv[1:5]; every = float(sys.argv[5]) if len(sys.argv) > 5 else 8.0
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', px], capture_output=True, text=True).stdout)
cuts = [0.0] + [float(x) for x in open(cutsf) if x.strip()] + [dur]
ts = []
for a, b in zip(cuts, cuts[1:]):
    if b - a < 0.4: continue
    n = max(1, int((b - a) // every)); ts += [a + (b - a) * (k + 0.5) / n for k in range(n)]
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 22)
tw, th, cols = 320, 180, 8; per = cols * 7
for si in range(0, len(ts), per):
    if os.path.exists(f'{od}/{tag}_{si // per:02d}.jpg'): continue
    chunk = ts[si:si + per]; rows = (len(chunk) + cols - 1) // cols; sh = Image.new('RGB', (cols * tw, rows * th))
    for i, t in enumerate(chunk):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{t:.2f}', '-i', px, '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) < tw * th * 3: continue
        im = Image.frombytes('RGB', (tw, th), raw[:tw * th * 3]); d = ImageDraw.Draw(im)
        d.text((6, 4), f'{tag}{t:.1f}', font=f, fill=(255, 255, 0), stroke_width=3, stroke_fill=(0, 0, 0)); sh.paste(im, ((i % cols) * tw, (i // cols) * th))
    sh.save(f'{od}/{tag}_{si // per:02d}.jpg', quality=70)
print(tag, len(ts))
