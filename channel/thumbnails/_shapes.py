"""أشكال وأسهم عامة."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from common.geometry.arrows import HALF_WIDTH, NOTCH  # نفس نسب رأس MachArrow
from ._base import *


def pt(x, y):
    return np.array([x, y, 0.0])


def poly(points, fill, op=1.0, edge=None, w=0.0):
    return Polygon(*points, fill_color=fill, fill_opacity=op, stroke_color=edge or fill, stroke_width=w,
                   stroke_opacity=1.0 if edge else 0.0)


def mach_head(point, u, size, color):
    n = np.array([-u[1], u[0], 0.0]) * size * HALF_WIDTH
    face = VMobject().set_points_as_corners(
        [point, point - u * size + n, point - u * size * NOTCH, point - u * size - n, point])
    return face.set_fill(color, 1.0).set_stroke(IVORY_WHITE, width=1.8, opacity=0.85)


def mach_arrow(a, b, color, width=13, tip=0.52):
    """سهم عريض بتوهج وحدود، للصور الثابتة."""
    u = (b - a) / np.linalg.norm(b - a)
    front = b - u * tip * NOTCH * 0.95
    return VGroup(
        Line(a, front, color=color, stroke_width=width * 2.8, stroke_opacity=0.18),
        Line(a, front, color=THUMB_BG, stroke_width=width + 6),
        Line(a, front, color=color, stroke_width=width),
        Line(a, front, color=IVORY_WHITE, stroke_width=width * 0.22, stroke_opacity=0.65),
        mach_head(b, u, tip, color),
    )


def glow_arrow(start, end, color=GOLD_BRIGHT, width=11, glow_color=None, tip_ratio=0.22):
    """سهم بطل قوي وواضح."""
    glow_color = glow_color or color
    g = VGroup()
    for k, op in ((3.2, 0.07), (2.0, 0.14)):
        g.add(Arrow(start, end, buff=0, stroke_width=width * k, color=glow_color,
                    stroke_opacity=op, max_tip_length_to_length_ratio=tip_ratio + 0.03))
    g.add(Arrow(start, end, buff=0, stroke_width=width, color=color,
                max_tip_length_to_length_ratio=tip_ratio))
    return g


def _axis_arrow(start, end, color=GOLD_LIGHT, width=3.0, both=True):
    """محور بسهم في كل طرف (both=False لسهم في الطرف الأخير فقط). طوله محدود عشان ما يلمسش اسم القناة أو العنوان."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    line = Line(start, end, color=color, stroke_width=width, stroke_opacity=0.9)
    d = end - start
    ang = np.arctan2(d[1], d[0])

    def tip(point, a):
        t = Triangle(fill_color=color, fill_opacity=0.95, stroke_width=0).scale(0.13)
        return t.rotate(a - PI / 2).move_to(point)

    grp = VGroup(line, tip(end, ang))
    if both:
        grp.add(tip(start, ang + PI))
    return grp


def frame_mask(fx=FRAME_FX, fy=FRAME_TOP):
    """أربع شرايط بلون الخلفية بتقص أي حاجة برا الإطار."""
    return VGroup(*[
        Rectangle(width=w, height=h, stroke_width=0, fill_color=THUMB_BG, fill_opacity=1).move_to(pt(x, y))
        for x, y, w, h in ((0, fy + 1, 2 * fx + 4, 2), (0, -fy - 1, 2 * fx + 4, 2),
                           (-fx - 1, 0, 2, 2 * fy + 4), (fx + 1, 0, 2, 2 * fy + 4))])