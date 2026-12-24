# legobatman3-nx: draws the NRO's original icon (no game art, no logo): a night skyline, a moon and "LB3 NX".
# python tools/switch/icon/make_icon_lb3.py  ->  tools/switch/icon/legobatman3_icon.jpg (256x256)
import os, random
from PIL import Image, ImageDraw, ImageFont
W = 256
img = Image.new('RGB', (W, W))
d = ImageDraw.Draw(img)
for y in range(W):  # sky: deep blue to grey-violet
    t = y / W
    d.line([(0, y), (W, y)], fill=(int(12 + 40 * t), int(16 + 30 * t), int(40 + 50 * t)))
d.ellipse([150, 26, 222, 98], fill=(236, 226, 170))  # moon
random.seed(3)
x = 0
while x < W:  # skyline
    w = random.randint(18, 34); h = random.randint(70, 150)
    d.rectangle([x, W - h, x + w, W], fill=(20, 20, 28))
    for wy in range(W - h + 8, W - 10, 12):
        for wx in range(x + 4, x + w - 5, 8):
            if random.random() < 0.35:
                d.rectangle([wx, wy, wx + 3, wy + 5], fill=(240, 200, 80))
    x += w + random.randint(1, 4)
try:
    f = ImageFont.truetype('arialbd.ttf', 54)
except OSError:
    f = ImageFont.load_default()
for dx, dy, c in ((3, 3, (0, 0, 0)), (0, 0, (250, 210, 40))):
    d.text((18 + dx, 20 + dy), 'LB3', font=f, fill=c)
f2 = ImageFont.truetype('arialbd.ttf', 28) if f != ImageFont.load_default() else f
d.text((22, 80), 'NX', font=f2, fill=(230, 230, 240))
img.save(os.path.join(os.path.dirname(__file__), 'legobatman3_icon.jpg'), quality=92)
