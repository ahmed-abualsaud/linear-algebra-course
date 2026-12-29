"""
إنترو MACH-MATH (8.2 ثانية) من نفس رسم البانر واللوجو.

    PYTHONPATH=. python -m channel.brand.intro [ملف.mp4] [--4k] [--fps 60]
    PYTHONPATH=. manim -qk channel/brand/intro.py IntroScene      # بمانيم (-qk = 4K)

جوه أي حلقة:   from channel.brand.intro import play_intro;  play_intro(self)

النقطة تقع والسطح ينحني ← MACH تيجي من الشمال و MATH من اليمين
← الاتنين يلفوا لفة حوالين النقطة زي الكواكب ← يستقروا على القوس
← النقطة تفتح عينيها ← الكاميرا تدخل فيها.
"""

import argparse
import multiprocessing
import os
import subprocess
import sys
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from manim import ImageMobject, Scene, UpdateFromAlphaFunc, config, linear
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

from channel.brand.logo import COPPER, CREAM, emblem_mask, luminous
from channel.brand.well import Well, blur, font_path, pulled_title, ramp, scene_light

DURATION = 8.2
# مقياس الرسم: 1 = 1080p و 2 = 4K (بـ --4k، أو تلقائي مع manim -qk). كل مقاس بالبكسل مضروب فيه
S = 2 if "--4k" in sys.argv or config.pixel_height >= 2160 else 1
W, H = 1920 * S, 1080 * S
POINT_Y = 578 * S      # مكان النقطة على الشاشة
ZOOM = 1.45            # تكبير الاسم والبئر عن البانر
DEPTH = 3.2
WORD_Y = 372 * S       # خط منتصف الحروف قبل ما تتشكل على القوس
LINE_Y = 790 * S       # السطر التعريفي
INK = (36, 23, 10)     # عيون النقطة (نفس MachPoint)

# مواعيد المراحل (ثانية)
FALL = (0.15, 1.05)
BEND = (1.05, 2.2)
ENTER = (1.30, 2.20)    # الكلمتين يدخلوا من الجنبين
ORBIT = (2.20, 4.90)    # لفة حوالين النقطة
SETTLE = (3.90, 5.90)   # ويستقروا على القوس
SWELL = (6.05, 6.40)    # النقطة تكبر
EYES = (6.40, 6.70)     # وتفتح عينيها
BLINK = (6.95, 7.15)
DIVE = (7.45, DURATION)

# المدار: دايرة على سطح المخروط نفسه، زي حلقاته بالظبط (نفس المنظور ونفس الكاميرا)
ORBIT_R = 2.82          # نصف قطرها: أوسع من كده والكلمة تخرج برا الكادر على الجنبين
SIZE = 0.50             # حجم الكلمة وهي بتلف
# لكل كلمة: زاوية الدخول، وكام راديان تلف لحد مكانها على القوس
# MACH (k=0) بتدخل من ورا و MATH (k=1) من قدام
PATHS = ((1.25 * np.pi, 2 * np.pi + 0.50), (0.25 * np.pi, 2 * np.pi - 1.00))


def softly(t):
    """تقدم الشد: بيبدأ وينتهي على مهله خالص."""
    u = span(t, SETTLE)
    return u * u * u * (u * (6 * u - 15) + 10)


def span(t, window):
    return float(np.clip((t - window[0]) / (window[1] - window[0]), 0, 1))


def smooth(x):
    return x * x * (3 - 2 * x)


@dataclass
class IntroWell(Well):
    """بئر الإنترو: الكاميرا باصة على مركز البئر، والنقطة بتقع من فوق مستقلة عنها."""

    lift: float = 0.0        # ارتفاع النقطة وهي لسه بتقع
    ripple: float = -1.0     # نصف قطر موجة الاصطدام (سالب = مفيش)

    @property
    def mass(self):
        return np.array([0.0, -0.66 * self.depth + self.lift, 0.0])

    def project(self, p):
        anchor = np.array([0.0, -0.66 * self.depth, 0.0])
        p = np.asarray(p, float) - anchor
        c, s = np.cos(np.radians(self.pitch)), np.sin(np.radians(self.pitch))
        up = p[..., 1] * c + p[..., 2] * s
        far = self.distance + p[..., 2] * c - p[..., 1] * s
        k = self.scale * self.distance / np.maximum(far, 0.5)
        return np.stack([self.center[0] + p[..., 0] * k, self.center[1] - up * k], -1), far

    def height_at(self, r):
        height = super().height_at(r)
        if self.ripple >= 0:
            fade = 0.34 * np.exp(-self.ripple / 3.0)
            height = height + fade * np.exp(-((r - self.ripple) / 0.55) ** 2)
        return height


@lru_cache(maxsize=4)
def backdrop(depth, lift, ripple, power):
    well = IntroWell(width=W, height=H, center=(W / 2, POINT_Y), scale=161 * ZOOM * S,
                     throat=1.65, depth=depth, lift=lift, ripple=ripple)
    light = scene_light(well, dust=False, glow_power=power, glow_size=1 / S)
    return ramp(light).astype(np.float32), well.project(well.mass)[0]


def state(t):
    """حالة البئر في اللحظة t: (العمق، ارتفاع النقطة، الموجة، قوة الوهج)."""
    fall = span(t, FALL)
    bend = span(t, BEND)
    swing = 1 - np.exp(-4.2 * bend) * np.cos(7.0 * bend) if bend < 1 else 1.0    # بينزل ويرتد
    lift = 2.5 * (1 - fall ** 2)
    ripple = 12.0 * bend if 0 < bend < 1 else -1.0
    power = 0.9 + 0.7 * np.exp(-((t - FALL[1]) / 0.12) ** 2)          # ومضة الاصطدام
    return (round(float(DEPTH * swing), 3), round(float(lift), 3), round(float(ripple), 2),
            round(float(power), 2))


# ---------------- الاسم ----------------
@lru_cache(maxsize=1)
def title():
    """الاسم النهائي مقطّع: كل حرف لوحده، واللوجوهين، ومكان نقطتهم."""
    well = IntroWell(width=W, height=H, center=(W / 2, POINT_Y), scale=161 * ZOOM * S, throat=1.65)
    letters, threads, emblems, places = pulled_title(
        well, size=int(124 * ZOOM), top=770 - (770 - 528) * ZOOM, arc=1500 * ZOOM, pull=0.55,
        emblem=lambda w, h, i: emblem_mask(w, h, taper=(0.0, 0.55)[i]),
        turn=(8, 0), stretch=(1.0, 1.18), shift=(0.0, 0.06))
    text = np.clip(letters - emblems, 0, 1) * (emblems < 0.02)
    labels, count = ndimage.label(text > 0.25)
    boxes = ndimage.find_objects(labels)
    pieces = []
    for index, box in enumerate(boxes, 1):
        if (labels[box] == index).sum() < 60 * S * S:
            continue
        pad = tuple(slice(max(s.start - 3 * S, 0), s.stop + 3 * S) for s in box)
        mine = ndimage.binary_dilation(labels[pad] == index, iterations=2 * S)
        pieces.append((pad[1].start, pad[0].start, text[pad] * mine))
    pieces.sort(key=lambda p: p[0])
    if S > 1:                              # الخيوط في 4K بتطلع أسمك سنة، فبنخففها
        threads = threads * 0.67
    y = np.arange(float(H))[:, None] * np.ones((1, W))
    top = (770 - (770 - 528) * ZOOM) * W / 2560
    mix = np.clip((y - top) / (200 * ZOOM * 0.75 * S), 0, 1)[..., None]
    colour = (1 - mix) * np.array(CREAM) / 255 + mix * np.array(COPPER) / 255
    return pieces, emblems, places, threads.astype(np.float32), colour.astype(np.float32)


def crop(mask):
    """(قناع مقصوص، مستطيله [x, y, عرض, طول])."""
    ys, xs = np.nonzero(mask > 0.05)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return mask[y0:y1, x0:x1], np.array([x0, y0, x1 - x0, y1 - y0], float)


@lru_cache(maxsize=1)
def parts():
    """قطع القوس النهائي: M A C H · M A T H (كل واحدة قناع ومستطيل)، ونقط الـ M."""
    pieces, emblems, places, threads, colour = title()
    assert len(pieces) == 7, f"expected A C H · A T H, got {len(pieces)} pieces"
    text = [(piece, np.array([x, y, piece.shape[1], piece.shape[0]], float)) for x, y, piece in pieces]
    xx = np.arange(W)[None, :]
    marks = [crop(emblems * (np.abs(xx - px) < 100 * ZOOM * S)) for px, _ in places]
    return [marks[0], *text[0:3], text[3], marks[1], *text[4:7]]


@lru_cache(maxsize=1)
def flat_word():
    """MACH واقفة (قبل الشد): أقنعة M A C H وحرف T، ومكان نقطة الـ M جواها."""
    size = 210 * S
    font = ImageFont.truetype(font_path(), size)
    top, bottom = font.getbbox("H")[1], font.getbbox("H")[3]
    cap = bottom - top
    advances = [font.getlength(c) + 10 * S for c in "MACH"]
    left = W / 2 - sum(advances) / 2
    glyphs, spot = [], None
    for i, letter in enumerate("MACHT"):
        slot = 2 if letter == "T" else i                      # T بتاخد مكان C
        x = left + sum(advances[:slot])
        if letter == "M":
            shape, point = emblem_mask(int(font.getlength("M")), cap)
            mask = np.asarray(shape, float) / 255
            rect = np.array([x, WORD_Y - cap / 2, shape.width, cap], float)
            spot = point
        else:
            tile = Image.new("L", (size * 2, size * 2), 0)
            ImageDraw.Draw(tile).text((size // 2, 0), letter, font=font, fill=255)
            mask, box = crop(np.asarray(tile, float) / 255)
            centre = x + font.getlength("MACH"[slot]) / 2
            rect = np.array([centre - box[2] / 2, WORD_Y - cap / 2 + box[1] - top, box[2], box[3]], float)
        glyphs.append((mask, rect))
    return glyphs, spot


def area(mask, pad=0):
    """المستطيل اللي فيه رسم (شرايح numpy)، أو None لو القناع فاضي."""
    rows = np.flatnonzero(mask.max(1) > 0.002)
    if not rows.size:
        return None
    cols = np.flatnonzero(mask.max(0) > 0.002)
    return (slice(max(rows[0] - pad, 0), rows[-1] + pad + 1),
            slice(max(cols[0] - pad, 0), cols[-1] + pad + 1))


def soft(layer, radius):
    """نفس blur بس للأنصاف الكبيرة بيتحسب على صورة مصغرة (أسرع بكتير ونفس الشكل)."""
    small = max(int(radius // 5), 1)
    image = Image.fromarray((np.clip(layer, 0, 1) * 255).astype(np.uint8))
    size = image.size
    if small > 1:
        image = image.reduce(small)
    image = image.filter(ImageFilter.GaussianBlur(radius / small))
    if small > 1:
        image = image.resize(size, Image.BILINEAR, box=(0, 0, size[0] / small, size[1] / small))
    return np.asarray(image, np.float32) / 255


def add_light(image, mask, colour, toward_white=False):
    """يضيف نور على الصورة (في مكانها). toward_white: بيقف عند الأبيض."""
    where = area(mask)
    if where is None:
        return
    light = mask[where][..., None] * np.asarray(colour, np.float32)
    if toward_white:
        light = light * (1 - image[where])
    image[where] += light


def stamp(image, text, marks, colour, strength=1.0):
    """الحروف واللوجوهين على الصورة (في مكانها): ظل، وهج، وبعدين الحبر."""
    where = area(np.maximum(text, marks), 70 * S)
    if where is None:
        return
    text, marks = text[where].astype(np.float32), marks[where].astype(np.float32)
    base = np.clip(text + marks, 0, 1)
    shown = base * np.float32(strength)
    page = image[where]
    page = page * (1 - 0.9 * np.clip(soft(shown, 18 * S) * 3.6, 0, 1)[..., None])
    page += soft(shown, 9 * S)[..., None] * (np.array((110, 91, 36), np.float32) / 255 * 0.9)
    share = np.clip(marks / np.maximum(base, 1e-6), 0, 1)[..., None]
    if np.ndim(colour) == 3:
        colour = colour[where]
    ink = colour * (1 - share) + np.array(COPPER, np.float32) / 255 * share
    np.clip(page, 0, 1, out=page)
    image[where] = page * (1 - shown[..., None]) + ink * shown[..., None]


def put(canvas, mask, rect, opacity=1.0):
    """يحط قناع في مستطيل [x, y, عرض, طول] جوه اللوحة."""
    w, h = int(round(rect[2])), int(round(rect[3]))
    if w < 2 or h < 2 or opacity <= 0.003:
        return
    image = Image.fromarray((mask * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    x, y = int(round(rect[0])), int(round(rect[1]))
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    piece = np.asarray(image, float)[y0 - y:y1 - y, x0 - x:x1 - x] / 255 * opacity
    canvas[y0:y1, x0:x1] = np.maximum(canvas[y0:y1, x0:x1], piece)


def shape_of(mask, rect):
    """مركز الحرف على الشاشة وانتشاره (منهم بنعرف ميله ومطه)."""
    ys, xs = np.nonzero(mask > 0.5)
    pts = np.stack([xs * rect[2] / mask.shape[1], ys * rect[3] / mask.shape[0]], 1)
    centre = pts.mean(0)
    values, vectors = np.linalg.eigh(np.cov((pts - centre).T))
    return rect[:2] + centre, vectors @ np.diag(np.sqrt(values)) @ vectors.T, centre


def place(canvas, mask, rect, centre, inner, matrix, opacity):
    """يرسم القناع بعد تحويل matrix حوالين مركزه، ويحط المركز في centre."""
    if opacity <= 0.003:
        return
    size = (max(int(round(rect[2])), 1), max(int(round(rect[3])), 1))
    image = Image.fromarray((mask * 255).astype(np.uint8)).resize(size, Image.BILINEAR)
    inverse = np.linalg.inv(matrix)
    offset = inner - inverse @ centre
    corners = centre + (np.array([(0, 0), (size[0], 0), (0, size[1]), size]) - inner) @ matrix.T
    x0, y0 = np.maximum(np.floor(corners.min(0)).astype(int) - 2, 0)
    x1, y1 = np.minimum(np.ceil(corners.max(0)).astype(int) + 2, (W, H))
    if x1 <= x0 or y1 <= y0:
        return
    offset = offset + inverse @ (x0, y0)
    moved = image.transform((int(x1 - x0), int(y1 - y0)), Image.AFFINE,
                            (inverse[0, 0], inverse[0, 1], offset[0], inverse[1, 0], inverse[1, 1], offset[1]),
                            Image.BILINEAR)
    part = canvas[y0:y1, x0:x1]
    np.maximum(part, np.asarray(moved, np.float32) / 255 * np.float32(opacity), out=part)


@lru_cache(maxsize=None)
def stretching(source, target):
    """
    إزاي الحرف الواقف (source) بيتمط لحد حرف القوس (target): بعد ما الميل والمقاس
    يتظبطوا، بنحسب لكل بيكسل هو رايح فين (demons)، مرة واحدة لكل حرف.
    """
    (mask_a, rect_a), (mask_b, rect_b) = flat_word()[0][source], parts()[target]
    _, spread_a, inner_a = shape_of(mask_a, rect_a)
    centre_b, spread_b, _ = shape_of(mask_b, rect_b)
    change = spread_b @ np.linalg.inv(spread_a)
    pad = 24 * S
    origin = np.floor(rect_b[:2]) - pad
    size = (int(rect_b[2]) + 2 * pad, int(rect_b[3]) + 2 * pad)

    after = np.zeros((size[1], size[0]))
    x, y = (rect_b[:2] - origin).astype(int)
    h, w = mask_b.shape
    after[y:y + h, x:x + w] = mask_b
    inverse = np.linalg.inv(change)
    offset = inner_a + inverse @ (origin - centre_b)
    image = Image.fromarray((mask_a * 255).astype(np.uint8))
    image = image.resize((int(round(rect_a[2])), int(round(rect_a[3]))), Image.BILINEAR)
    before = np.asarray(image.transform(size, Image.AFFINE, (inverse[0, 0], inverse[0, 1], offset[0],
                                                           inverse[1, 0], inverse[1, 1], offset[1]),
                                        Image.BILINEAR), float) / 255

    grid = np.mgrid[0:size[1], 0:size[0]].astype(float)
    small_before, small_after = before[::S, ::S], after[::S, ::S]
    small = np.mgrid[0:small_before.shape[0], 0:small_before.shape[1]].astype(float)
    flow = np.zeros_like(small)
    goal_full = (small_after > 0.15).astype(float)                 # الشفافية اللي تحت ما تلخبطش المطابقة
    for soft in (6.0, 3.5, 2.0):
        start, goal = gaussian_filter(small_before, soft), gaussian_filter(goal_full, soft)
        for _ in range(120):
            moved = map_coordinates(start, small + flow, order=1)
            slope = np.array(np.gradient(moved))
            gap = goal - moved
            flow += 1.6 * gap * slope / ((slope ** 2).sum(0) + gap ** 2 * 0.4 + 1e-4)
            flow = np.array([gaussian_filter(f, 2.5) for f in flow])
    if S > 1:
        flow = np.array([S * map_coordinates(f, grid / S, order=1, mode="nearest") for f in flow])
    return before, after, flow, grid, origin, centre_b - origin, change


def bend_into(canvas, start, source, target, p):
    """
    الحرف الواقف بيميل ويتمط شوية شوية لحد ما يبقى هو حرف القوس.
    start = (قناع، مستطيل) مكانه دلوقتي على المدار.
    """
    (mask_a, rect_a), (mask_b, rect_b) = start, parts()[target]
    centre_a, _, inner_a = shape_of(mask_a, rect_a)
    before, after, flow, grid, origin, inner, change = stretching(source, target)
    centre_b = origin + inner
    # نفس التغيير بس بمقاس الحرف الحالي على المدار
    scale = rect_a[2] / flat_word()[0][source][1][2]
    matrix = (1 - p) * np.eye(2) + p * change / scale
    centre = centre_a + (centre_b - centre_a) * p
    if p <= 0:
        place(canvas, mask_a, rect_a, centre, inner_a, matrix, 1.0)
    else:
        mix = map_coordinates(before, grid + p * flow, order=1) * (1 - p)
        mix += map_coordinates(after, grid - (1 - p) * flow, order=1) * p
        rect = np.array([*origin, mix.shape[1], mix.shape[0]], float)
        place(canvas, np.clip(mix, 0, 1), rect, centre, inner, matrix @ np.linalg.inv(change / scale), 1.0)
    return matrix, centre, centre_a


# ---------------- المدار ----------------
@lru_cache(maxsize=1)
def orbit_well():
    return IntroWell(width=W, height=H, center=(W / 2, POINT_Y), scale=161 * ZOOM * S, throat=1.65,
                     depth=DEPTH)


def ring(angle):
    """
    (مكان على الشاشة، حجم المنظور) لزاوية على حلقة المخروط.
    sin موجب = قدام (ناحية المشاهد) فبيبان أكبر وأوطى، والسالب ورا.
    """
    well = orbit_well()
    angle = np.asarray(angle, float)
    screen, far = well.project(well.surface(np.full_like(angle, ORBIT_R), -angle))
    return screen, well.distance / far


def orbiting(t, k):
    """(مركز الكلمة k، حجمها، شدتها) في اللحظة t. 0 = MACH من الشمال، 1 = MATH من اليمين."""
    angle, turn = PATHS[k]
    if t < ORBIT[0]:                                          # داخلة من برا على مماس المدار
        u = span(t, ENTER)
        joint, size = ring(angle)
        heading = (ring(angle + 0.01)[0] - ring(angle - 0.01)[0]) / 0.02
        speed = turn / (ORBIT[1] - ORBIT[0]) * (ENTER[1] - ENTER[0])
        bend = joint - heading * speed / 2                    # نفس السرعة فمفيش نقلة
        side = 1 if k else -1
        start = np.array([W / 2 + side * (W / 2 + 420 * S), bend[1] + side * 20 * S])
        where = (1 - u) ** 2 * start + 2 * u * (1 - u) * bend + u ** 2 * joint
    else:
        u = span(t, ORBIT)
        angle += turn * (u + u * u - u ** 3)                  # يبدأ بنفس سرعة الدخول ويهدى في الآخر
        where, size = ring(angle)
    near = np.sin(angle)
    return where, SIZE * float(size), 0.9 + 0.1 * min(near * 2 + 1, 1.0)


def orbit_path(image, t):
    """خط المدار نفسه، خافت، والنص اللي قدام أوضح: ده اللي بيخلي المستوى يتشاف."""
    fade = smooth(span(t, ENTER)) * (1 - smooth(span(t, (SETTLE[0], SETTLE[0] + 1.0))))
    if fade <= 0:
        return
    angles = np.linspace(0, 2 * np.pi, 241)
    points = ring(angles)[0]
    layer = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(layer)
    for i in range(len(angles) - 1):
        near = np.sin(angles[i])
        draw.line([tuple(points[i]), tuple(points[i + 1])], fill=int(120 + 90 * near), width=(3 if near > 0 else 2) * S)
    line_ = np.asarray(layer, np.float32) / 255
    line_ = np.clip(line_ + soft(line_, 7 * S) * 1.4, 0, 1) * np.float32(fade * 0.8)
    add_light(image, line_, (1.0, 0.93, 0.66), toward_white=True)


def letters_at(t, point):
    """(الحروف، اللوجوهين، أماكن نقط الـ M وشدتها) في اللحظة t."""
    text, marks, lamps_at = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), []
    if t < ENTER[0]:
        return text, marks, lamps_at
    glyphs, spot = flat_word()
    places = title()[2]
    merge = softly(t)
    born = smooth(span(t, (ENTER[0], ENTER[0] + 0.25)))
    words = ((0, (0, 1, 2, 3), (0, 1, 2, 3)), (1, (5, 6, 7, 8), (0, 1, 4, 3)))    # MACH ثم MATH
    for k, targets, sources in words:
        where, size, strength = orbiting(t, k)
        strength = born * (strength + (1 - strength) * merge)
        for slot, (target, source) in enumerate(zip(targets, sources)):
            mask, rect = glyphs[source]
            middle = rect[:2] + rect[2:] / 2
            middle = where + (middle - (W / 2, WORD_Y)) * size
            start = mask, np.array([*(middle - rect[2:] * size / 2), *(rect[2:] * size)])
            layer = np.zeros((H, W), np.float32)
            matrix, centre, home = bend_into(layer, start, source, target, merge)
            into = marks if slot == 0 else text
            np.maximum(into, layer * strength, out=into)
            if slot == 0:
                box = start[1]
                a = centre + matrix @ (box[:2] + np.array(spot) * box[2:] - home)
                lamps_at.append((tuple(a + (np.array(places[k]) - a) * merge ** 3), strength))
    put(text, *parts()[4], smooth(span(merge, (0.75, 1.0))))     # النقطة اللي بين الكلمتين
    return text, marks, lamps_at


def trails(t):
    """ذيل ضوء ورا كل كلمة، زي المذنب، فيبان مسار اللفة."""
    fade = smooth(span(t, ENTER)) * (1 - smooth(span(t, (SETTLE[0], SETTLE[1] - 0.2))))
    if fade <= 0:
        return 0
    image = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(image)
    for k in (0, 1):
        past = [orbiting(max(t - lag, ENTER[0]), k)[0] for lag in np.linspace(0.75, 0.0, 46)]
        for i in range(45):
            age = (i + 1) / 45
            draw.line([tuple(past[i]), tuple(past[i + 1])], fill=int(255 * age ** 2),
                      width=max(int(9 * age * S), 1))
    core = np.asarray(image, np.float32) / 255
    return np.clip(core * 0.7 + soft(core, 10 * S) * 2.2, 0, 1) * np.float32(fade)


def add_title(image, t, point):
    text, marks, lamps_at = letters_at(t, point)
    if t < ENTER[0]:
        return image, lamps_at
    _, _, _, threads, arc_colour = title()
    merge = softly(t)
    cream = np.array(CREAM, np.float32) / 255
    colour = cream + (arc_colour - cream) * np.float32(merge)

    image = image.astype(np.float32)                       # نسخة: الخلفية متخزنة
    orbit_path(image, t)
    tail = trails(t)
    if np.ndim(tail):
        add_light(image, tail, (1.0, 0.82, 0.42), toward_white=True)
    pulled = smooth(span(merge, (0.6, 1.0)))
    if pulled > 0:
        add_light(image, threads, np.array((247, 220, 111), np.float32) / 255 * np.float32(0.9 * pulled))
    stamp(image, text, marks, colour)
    return image, lamps_at


# ---------------- السطر التعريفي ----------------
BOTH = (("MACH", COPPER), ("ine learning", CREAM), ("   |   ", COPPER),
        ("MATH", COPPER), ("ematics", CREAM))


@lru_cache(maxsize=4)
def line(pieces):
    """سطر متلون جوه خلفية داكنة (RGBA على قده)."""
    font = ImageFont.truetype(font_path(), 40 * S)
    width = sum(font.getlength(s) for s, _ in pieces)
    layer = Image.new("RGBA", (int(width) + 60 * S, 80 * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle([0, 0, layer.width - 1, layer.height - 1], 24 * S, fill=(0, 0, 0, 170))
    x = 30 * S
    for text, colour in pieces:
        draw.text((x, 40 * S), text, font=font, fill=(*colour, 255), anchor="lm")
        x += font.getlength(text)
    return layer


def add_line(page, t):
    born = smooth(span(t, (SETTLE[1] - 0.45, SETTLE[1] + 0.15)))
    if born > 0:
        overlay(page, line(BOTH), (W / 2, LINE_Y + 14 * S * (1 - born)), born)


# ---------------- عيون النقطة ----------------
def add_face(page, t, point):
    face(page, point, smooth(span(t, SWELL)), smooth(span(t, EYES)),
         1 - 0.9 * np.sin(np.pi * span(t, BLINK)))


def face(page, point, swell, opened, blink=1.0, look=(0.0, 0.0)):
    """النقطة تكبر وتبقى شخصية القناة: قلب دافي، وعينين بتفتح وترمش وتبص."""
    if swell <= 0:
        return
    s = 3
    r = (26 + 62 * swell) * S
    size = int(r * 2.6)
    body = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(body)
    mid = size * s / 2
    edge, warm = np.array((244, 196, 46)), np.array((255, 251, 234))
    for i in range(22):                                       # نفس تدرج MachPoint
        u = i / 21
        k = (1.0 - 0.9 * u) * r * s
        cx, cy = mid - 0.16 * r * u * s, mid - 0.2 * r * u * s
        colour = tuple(int(v) for v in edge + (warm - edge) * u ** 1.6)
        draw.ellipse([cx - k, cy - k, cx + k, cy + k], fill=(*colour, 255))
    if opened > 0:
        for side in (-1, 1):
            cx = mid + (side * 0.31 + 0.3 * look[0]) * r * s
            cy = mid + (-0.02 + 0.26 * look[1]) * r * s
            wide, tall = 0.27 * r * s, max(0.5 * r * s * opened * blink, 0.07 * r * s)
            draw.rounded_rectangle([cx - wide / 2, cy - tall / 2, cx + wide / 2, cy + tall / 2],
                                   min(wide, tall) / 2.05, fill=(*INK, 255))
            if tall > 0.2 * r * s:
                g = 0.055 * r * s
                gx, gy = cx + 0.04 * r * s, cy - 0.26 * tall
                draw.ellipse([gx - g, gy - g, gx + g, gy + g], fill=(255, 255, 255, 255))
    overlay(page, body.resize((size, size), Image.LANCZOS), point, smooth(span(swell, (0.0, 0.4))))


def overlay(page, layer, centre, opacity=1.0):
    if opacity < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda a: int(a * opacity)))
    page.alpha_composite(layer, (int(centre[0] - layer.width / 2), int(centre[1] - layer.height / 2)))


@lru_cache(maxsize=1)
def lamps():
    return luminous(330 * S), luminous(150 * S), luminous(1000 * S)


def composed(t):
    background, point = backdrop(*state(t))
    image, emblem_points = add_title(background, t, point)
    page = Image.fromarray((np.clip(image, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    big, small, halo = lamps()
    overlay(page, big, point)
    swell = smooth(span(t, SWELL))
    if swell > 0:                                             # الهالة بتكبر معاها
        overlay(page, halo, point, 0.85 * swell)
    for place, strength in emblem_points:
        overlay(page, small, place, strength)
    add_line(page, t)
    add_face(page, t, point)
    return page, point


@lru_cache(maxsize=1)
def held():
    return composed(DIVE[0])


def frame(t):
    """الفريم في اللحظة t كمصفوفة RGB."""
    dive = span(t, DIVE)
    if dive > 0:                                  # الكاميرا بتدخل في النقطة
        page, point = held()
        zoom = float(np.exp(3.4 * dive ** 2.2))
        k = 1 / zoom
        page = page.transform((W, H), Image.AFFINE,
                              (k, 0, point[0] * (1 - k), 0, k, point[1] * (1 - k)), Image.BICUBIC)
    else:
        page, point = composed(t)
    if dive <= 0.35 and t >= 0.35:
        return np.asarray(page.convert("RGB"))
    image = np.asarray(page.convert("RGB"), np.float32) / 255
    if dive > 0.35:                               # النور بيملا الشاشة وبعدين يطفي
        flash = smooth(span(dive, (0.35, 0.8)))
        image = image + (np.array((1.0, 0.93, 0.72)) - image) * flash * 0.96
        image *= 1 - smooth(span(dive, (0.82, 1.0)))
    image *= smooth(span(t, (0.0, 0.35)))
    return (np.clip(image, 0, 1) * 255).astype(np.uint8)


# ---------------- التشغيل ----------------
def play(scene, make_frame, duration):
    """يشغّل أي دالة فريمات جوه مشهد مانيم."""
    picture = ImageMobject(make_frame(0.0))
    picture.height = config.frame_height

    def show(mobject, alpha):
        rgb = make_frame(alpha * duration)
        mobject.pixel_array = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])

    scene.add(picture)
    scene.play(UpdateFromAlphaFunc(picture, show), run_time=duration, rate_func=linear)
    scene.remove(picture)


_FRAME = None            # دالة الفريم اللي العمال بيرندروها (بيورثوها بالـ fork)


def _work(t):
    return _FRAME(t).tobytes()


def workers():
    """كام فريم يترندر مع بعض: على قد الأنوية والرام الفاضية."""
    cores = max((os.cpu_count() or 2) - 1, 1)
    try:                       # MemAvailable: الرام اللي تقدر تستخدمها فعلًا (بما فيها الكاش)
        info = Path("/proc/meminfo").read_text()
        free = int(info.split("MemAvailable:")[1].split()[0]) * 1024 / 1e9
    except (OSError, IndexError, ValueError):
        free = 8.0
    return max(min(cores, int(free / (0.55 * S * S)), 8), 1)


def parallel(times, jobs):
    """الفريمات بالترتيب من كذا عملية، من غير ما تتكوم في الرام."""
    fork = multiprocessing.get_context("fork")
    with ProcessPoolExecutor(jobs, mp_context=fork) as pool:
        waiting = deque()
        for t in times:
            waiting.append(pool.submit(_work, t))
            if len(waiting) >= 2 * jobs:
                yield waiting.popleft().result()
        while waiting:
            yield waiting.popleft().result()


def render(make_frame, duration, path, fps=30, jobs=None):
    """يكتب الفريمات mp4 على طول بـ ffmpeg، وبيرندر كذا فريم مع بعض."""
    global _FRAME
    _FRAME = make_frame
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    total = int(round(duration * fps))
    times = [i / fps for i in range(total)]
    print("Preparing...", flush=True)
    make_frame(duration * 0.62)            # يحسب الاسم والخلفية مرة واحدة قبل ما العمال يبدأوا
    jobs = jobs or workers()
    if "fork" not in multiprocessing.get_all_start_methods():
        jobs = 1
    pipe = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", str(out)],
        stdin=subprocess.PIPE)
    print(f"{total} frames, {W}x{H}, {jobs} parallel jobs", flush=True)
    start = time.time()
    try:
        frames = parallel(times, jobs) if jobs > 1 else map(_work, times)
        for done, data in enumerate(frames, 1):
            pipe.stdin.write(data)
            left = (time.time() - start) / done * (total - done)
            print(f"\r{done}/{total}  ({done / total:.0%})  about {left / 60:.0f} min left   ",
                  end="", flush=True)
    except BrokenProcessPool:
        sys.exit(f"\nNot enough RAM: run again with  --jobs {max(jobs // 2, 1)}")
    finally:
        pipe.stdin.close()
        pipe.wait()
    print("\nsaved:", out)


def play_intro(scene):
    play(scene, frame, DURATION)


class IntroScene(Scene):
    def construct(self):
        play_intro(self)


def arguments(default, extra=()):
    """خيارات سطر الأوامر المشتركة بين الإنترو والأوترو."""
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default=default)
    parser.add_argument("--4k", action="store_true", help="3840x2160")
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--jobs", type=int, help="كام فريم يترندر مع بعض (تلقائي)")
    for name, text in extra:
        parser.add_argument(name, help=text)
    return parser.parse_args()


def main():
    args = arguments("media/brand/intro.mp4")
    render(frame, DURATION, args.path, args.fps, args.jobs)


if __name__ == "__main__":
    main()