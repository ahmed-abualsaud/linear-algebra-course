"""شعار MACH-MATH: حرف M نحاسي على شكل شبكة عصبية، والنقطة المضيئة في قاعه.

    PYTHONPATH=. python -m channel.brand.logo [folder]      # default: media/brand

logo.png       1024x1024   صورة القناة
watermark.png   300x300    علامة مائية بخلفية شفافة
lockup.png     1920x1080   الشعار وتحته الاسم
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

from channel import palette

from .well import font_path

COPPER = ImageColor.getrgb(str(getattr(palette, "BRONZE", "#CD8B4A")))
CREAM = (246, 238, 214)
DARK = (14, 12, 8)

# geometry, in units of a 1024 canvas centred on (0, 0)
HALF = 300
TOP, BOTTOM = -270, 280
SS = 2  # supersampling


def _sag(x, depth):
    return depth * (np.exp(-(np.abs(x) / 150.0) ** 2.2) - np.exp(-(HALF / 150.0) ** 2.2))


def _top(x):
    return TOP + _sag(x, 370)


def _pinch(x, y):
    bend = np.sin(np.pi * np.clip((y - TOP) / (BOTTOM - TOP), 0, 1))
    return x * (1 - 0.10 * bend)


class _Canvas:
    def __init__(self, size, transparent):
        self.size = size * SS
        self.transparent = transparent
        self.rgb = np.zeros((self.size, self.size, 3), np.float32)
        if not transparent:
            self.rgb[:] = np.array(DARK, np.float32) / 255
        self.alpha = np.full((self.size, self.size), 0.0 if transparent else 1.0, np.float32)
        self.unit = self.size / 1024

    def px(self, x, y):
        half = self.size / 2
        return half + np.asarray(x) * self.unit, half + (np.asarray(y) + 15) * self.unit

    def paint(self, mask, color, opacity=1.0):
        """Alpha-composite a solid colour (premultiplied)."""
        a = (np.asarray(mask, np.float32) * opacity)[..., None]
        color = np.asarray(color, np.float32) / 255
        self.rgb = color * a + self.rgb * (1 - a)
        self.alpha = a[..., 0] + self.alpha * (1 - a[..., 0])

    def mask(self):
        image = Image.new("L", (self.size, self.size))
        return image, ImageDraw.Draw(image)

    def stroke(self, x, y, width, color, opacity=1.0):
        image, draw = self.mask()
        r = width * self.unit / 2
        for a, b in zip(*self.px(x, y)):
            draw.ellipse([a - r, b - r, a + r, b + r], fill=255)
        self.paint(np.asarray(image) / 255, color, opacity)

    def node(self, x, y, radius, ring):
        cx, cy = self.px(x, y)
        r, w = radius * self.unit, ring * self.unit
        outer, draw = self.mask()
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        self.paint(np.asarray(outer) / 255, COPPER)
        inner, draw = self.mask()
        draw.ellipse([cx - r + w, cy - r + w, cx + r - w, cy + r - w], fill=255)
        hole = np.asarray(inner, np.float32) / 255
        if self.transparent:  # punch the hole through
            self.rgb *= (1 - hole)[..., None]
            self.alpha *= 1 - hole
        else:
            self.paint(hole, DARK)

    def point(self, x, y, radius, spread=1.0):
        cx, cy = self.px(x, y)
        yy, xx = np.mgrid[0:self.size, 0:self.size].astype(np.float32)
        dist = np.hypot(xx - cx, yy - cy) / self.unit
        for size, color, strength in ((210, (255, 158, 13), 0.30),
                                      (125, (255, 184, 20), 0.62),
                                      (92, (255, 209, 51), 0.85)):
            glow = np.exp(-(dist / (size * spread)) ** 2) * strength
            color = np.array(color, np.float32) / 255
            if self.transparent:
                self.paint(glow, color * 255)
            else:  # screen: light adds up, it never covers
                self.rgb = 1 - (1 - self.rgb) * (1 - glow[..., None] * color)
        # white-hot centre fading into a golden rim
        mu = np.sqrt(np.clip(1 - (dist / radius) ** 2, 0, 1))
        body = np.stack([np.ones_like(mu), 0.76 + 0.24 * mu ** 0.8, 0.12 + 0.84 * mu ** 1.6], -1)
        m = np.clip((radius + 3 - dist) / 6, 0, 1)[..., None]
        self.rgb = self.rgb * (1 - m) + body * m
        self.alpha = self.alpha * (1 - m[..., 0]) + m[..., 0]

    def image(self, size):
        alpha = self.alpha[..., None]
        color = self.rgb / np.maximum(alpha, 1e-6)
        data = np.dstack([np.clip(color, 0, 1), np.clip(alpha, 0, 1)])
        out = Image.fromarray((data * 255).astype(np.uint8), "RGBA")
        out = out.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")
        return out if self.transparent else out.convert("RGB")


def mark(size=1024, transparent=False, stroke=34, links=True,
         node=(50, 22), point=84, spread=1.0, zoom=1.0):
    """الشعار نفسه. zoom يكبّره داخل المربع (للعلامة المائية)."""
    canvas = _Canvas(size, transparent)
    canvas.unit *= zoom
    low = float(_top(0.0))
    feet = [(-HALF, BOTTOM), (HALF, BOTTOM)]
    t = np.linspace(0, 1, 1400)
    if links:
        for x, y in feet:
            canvas.stroke(x * (1 - t), y + (low - y) * t, 9, COPPER, 0.55)
    for side in (-HALF, HALF):
        y = np.linspace(TOP, BOTTOM, 2200)
        canvas.stroke(_pinch(side, y), y, stroke, COPPER)
    x = np.linspace(-HALF, HALF, 2600)
    canvas.stroke(x, _top(x), stroke, COPPER)
    canvas.point(0, low, point, spread)
    for nx, ny in [(-HALF, TOP), (HALF, TOP)] + feet:
        canvas.node(nx, ny, *node)
    return canvas.image(size)


def emblem_mask(width, height, ss=4, taper=0.0):
    """
    شكل اللوجو كقناع أبيض وأسود بمقاس حرف (من غير النقطة)، ومكان النقطة جواه.
    taper من 0 لـ 1: قد إيه الجزء اللي تحت يرفع ويضيق، كأنه مشدود لتحت.
    """
    reach, ring, stroke, link = 88, 36, 112, 40
    x0, y0 = -HALF - reach, TOP - reach
    sx, sy = width * ss / (2 * (HALF + reach)), height * ss / (BOTTOM - TOP + 2 * reach)
    image = Image.new("L", (width * ss, height * ss))
    draw = ImageDraw.Draw(image)

    def disc(x, y, r, fill=255):
        down = float(np.clip(((y - TOP) / (BOTTOM - TOP) - 0.25) / 0.75, 0, 1))
        x = x * (1 - 0.22 * taper * down ** 2)
        r = r * (1 - taper * down ** 1.3)
        draw.ellipse([(x - r - x0) * sx, (y - r - y0) * sy, (x + r - x0) * sx, (y + r - y0) * sy], fill=fill)

    low = float(_top(0.0))
    t = np.linspace(0, 1, 500)
    for side in (-HALF, HALF):
        for u in t:
            disc(side * (1 - u), BOTTOM + (low - BOTTOM) * u, link / 2)
        for y in TOP + (BOTTOM - TOP) * t:
            disc(_pinch(side, y), y, stroke / 2)
    for x in np.linspace(-HALF, HALF, 900):
        disc(x, _top(x), stroke / 2)
    for x, y in ((-HALF, TOP), (HALF, TOP), (-HALF, BOTTOM), (HALF, BOTTOM)):
        disc(x, y, reach)
        disc(x, y, ring * (1 if y < 0 else 1 - 0.15 * taper), fill=0)
    point = (-x0 / (2 * (HALF + reach)), (low - y0) / (BOTTOM - TOP + 2 * reach))
    return image.resize((width, height), Image.LANCZOS), point


def luminous(size=400):
    """النقطة المضيئة لوحدها (RGBA شفافة) عشان البانر يستخدم نفس النقطة."""
    canvas = _Canvas(size, transparent=True)
    canvas.point(0, -15, 84)
    return canvas.image(size)


def logo():
    return mark()


def watermark():
    return mark(300, transparent=True, stroke=54, links=False,
                node=(62, 30), point=104, spread=0.7, zoom=1.38)


def lockup(text="MACH · MATH"):
    page = Image.new("RGB", (1920, 1080), DARK)
    page.paste(mark(900), (510, -20))
    draw = ImageDraw.Draw(page)
    font = ImageFont.truetype(font_path(), 118)
    draw.text((960, 915), text, font=font, fill=CREAM, anchor="mm")
    return page


def main(folder="media/brand"):
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    for name, build in (("logo", logo), ("watermark", watermark), ("lockup", lockup)):
        build().save(out / f"{name}.png")
        print("saved:", out / f"{name}.png")


if __name__ == "__main__":
    main(*sys.argv[1:2])