"""legomovie-nx (2026-12-22): the port's original icon, drawn from plain shapes (no game art, no logo, no brick).

A film clapperboard on a sky-blue field with a sun, and "nx". It replaces the base's icons, which were Beautiful
Katamari's cover art (ncaa14-nx did the same with tools/ncaa14_make_icon.py; this one is written here).
Writes:
  tools/switch/icon/legomovie_icon.jpg   256x256, the NRO's icon (app/CMakeLists.txt, rexglue_switch_add_nro)
  app/icon/app.ico                       256 to 16 px, the PC build's window icon
Run: python tools/legomovie_make_icon.py   (Pillow)
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 1024  # drawn large, scaled down


def font(size):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def draw():
    im = Image.new("RGB", (S, S), (70, 150, 230))
    d = ImageDraw.Draw(im)
    # Sky gradient, darker at the top.
    for y in range(S):
        t = y / S
        d.line([(0, y), (S, y)], fill=(int(40 + 60 * t), int(110 + 70 * t), int(200 + 40 * t)))
    # Sun.
    d.ellipse([700, 90, 940, 330], fill=(255, 214, 60))
    # Clapperboard body.
    body = [170, 470, 854, 900]
    d.rounded_rectangle(body, radius=40, fill=(35, 35, 40))
    # Clapper stick, tilted open, with diagonal stripes.
    stick = Image.new("RGBA", (720, 130), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stick)
    sd.rounded_rectangle([0, 0, 719, 129], radius=24, fill=(245, 245, 245))
    for i in range(-2, 9):
        x = i * 100
        sd.polygon([(x, 129), (x + 50, 129), (x + 110, 0), (x + 60, 0)], fill=(35, 35, 40))
    stick = stick.rotate(14, resample=Image.BICUBIC, expand=True)
    im.paste(stick, (150, 255), stick)
    # Stripes on the body's top edge.
    top = [170, 470, 854, 590]
    d.rectangle(top, fill=(245, 245, 245))
    for i in range(-1, 8):
        x = 170 + i * 100
        d.polygon([(x, 590), (x + 50, 590), (x + 110, 470), (x + 60, 470)], fill=(35, 35, 40))
    d.rectangle([150, 455, 874, 470], fill=(70, 150, 230))  # gap under the stick
    # Text.
    f = font(260)
    text = "nx"
    w = d.textlength(text, font=f)
    d.text(((S - w) / 2, 610), text, font=f, fill=(255, 214, 60))
    return im


def main():
    im = draw()
    jpg = os.path.join(ROOT, "tools", "switch", "icon", "legomovie_icon.jpg")
    os.makedirs(os.path.dirname(jpg), exist_ok=True)
    im.resize((256, 256), Image.LANCZOS).save(jpg, quality=92)
    ico = os.path.join(ROOT, "app", "icon", "app.ico")
    im.resize((256, 256), Image.LANCZOS).save(ico, sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print("wrote", jpg, "and", ico)


if __name__ == "__main__":
    main()
