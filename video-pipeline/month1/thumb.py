"""16:9 YouTube cover for the long video: official Launch-Trailer frame, GTA VI logo, 3D text in the channel style.
usage: thumb.py DL_DIR OUT.jpg"""
import sys, os, subprocess
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
cover.W, cover.H = 1920, 1080; W, H = 1920, 1080
DL, OUT = sys.argv[1:3]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '63.6', '-i', DL + '/GTAVI_Launch_Trailer.mp4', '-frames:v', '1', '-vf', 'crop=2600:1462:214:300,scale=1920:1080:flags=lanczos', '/tmp/m1_bg.png'], check=True)
bg = Image.open('/tmp/m1_bg.png').convert('RGB')
bg = ImageEnhance.Contrast(ImageEnhance.Color(bg).enhance(1.3)).enhance(1.08)
im = bg.convert('RGBA')
sh = Image.new('RGBA', (W, H), (12, 4, 30, 0)); g = Image.new('L', (W, 1))
for x in range(W): g.putpixel((x, 0), int(225 * max(0, 1 - x / 1150) ** 1.1))
sh.putalpha(g.resize((W, H))); im.alpha_composite(sh)
lg = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); lg = lg.resize((int(lg.width * 230 / lg.height), 230), Image.LANCZOS)
s2 = Image.new('RGBA', (lg.width + 80, lg.height + 80), (0, 0, 0, 0)); s2.paste((0, 0, 0, 200), (40, 40), lg.split()[3])
im.alpha_composite(s2.filter(ImageFilter.GaussianBlur(14)), (40, 20)); im.alpha_composite(lg, (80, 50))
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
cover.text3d(layer, 470, 'МЕСЯЦ', 230, [(255, 255, 255), (225, 215, 255), (150, 130, 235)], maxw=1000)
cover.text3d(layer, 700, 'СПУСТЯ', 200, [(255, 250, 170), (255, 205, 40), (255, 120, 20)], glow=(255, 150, 30), maxw=1000)
bb = layer.getbbox(); layer = layer.crop(bb); im.alpha_composite(layer, (70, bb[1]))
d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 66)
t = 'ЧТО ИЗМЕНИЛОСЬ?'; tw = d.textlength(t, font=f); x, y = 90, 860
d.rounded_rectangle((x, y, x + tw + 60, y + 100), radius=22, fill=(236, 40, 140), outline=(255, 255, 255), width=5); d.text((x + 30, y + 50), t, font=f, fill=(255, 255, 255), anchor='lm')
im.convert('RGB').save(OUT, quality=94); print('ok', OUT)
