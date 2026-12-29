"""الشبكات: المستقيمة الموحدة، واللي بتدوب."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from ._base import *


def grid_point(i, j, origin=GRID_ORIGIN, step=GRID_STEP, e1=None, e2=None):
    """تحويل إحداثيات الشبكة (i, j) إلى نقطة ثلاثية الأبعاد على الشاشة."""
    v1 = np.array([step, 0.0]) if e1 is None else np.asarray(e1, float)[:2]
    v2 = np.array([0.0, step]) if e2 is None else np.asarray(e2, float)[:2]
    pt = np.asarray(origin, float)[:2] + i * v1 + j * v2
    return np.array([pt[0], pt[1], 0.0])


def clip_line(p, q, box):
    """قص خط p→q داخل مستطيل box=(x0,x1,y0,y1) (Liang–Barsky)."""
    x0, x1, y0, y1 = box
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-d[0], p[0] - x0), (d[0], x1 - p[0]), (-d[1], p[1] - y0), (d[1], y1 - p[1])):
        if abs(pk) < 1e-9:
            if qk < 0:
                return None
            continue
        r = qk / pk
        if pk < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return p + t0 * d, p + t1 * d


def unified_grid(
    origin=GRID_ORIGIN,
    step=GRID_STEP,
    box=GRID_BOX,
    e1=None,
    e2=None,
    show_axes=True,
    color=STONE_AXIS,
    axis_color=GOLD_LIGHT,
    line_opacity=0.18,
    axis_opacity=0.52,
    span=16,
):
    """شبكة إحداثيات مستقيمة وموحّدة لكل الـ Thumbnails بخطوط متصلة ونظيفة."""
    v1 = np.array([step, 0.0]) if e1 is None else np.asarray(e1, float)[:2]
    v2 = np.array([0.0, step]) if e2 is None else np.asarray(e2, float)[:2]
    O2 = np.asarray(origin, float)[:2]
    P = lambda i, j: O2 + i * v1 + j * v2

    grid_group = VGroup()
    ext = span + 6

    for k in range(-span, span + 1):
        is_axis = (k == 0) and show_axes
        line_color = axis_color if is_axis else color
        sw = 2.2 if is_axis else 1.2
        op = axis_opacity if is_axis else line_opacity

        for a, b in ((P(k, -ext), P(k, ext)), (P(-ext, k), P(ext, k))):
            clipped = clip_line(a, b, box)
            if clipped:
                p0, p1 = clipped
                grid_group.add(
                    Line([p0[0], p0[1], 0], [p1[0], p1[1], 0],
                         color=line_color, stroke_width=sw, stroke_opacity=op)
                )

    return grid_group


def faded_grid(O, a, b, center, radius, color, width, base, side=None):
    """شبكة من غير حدود: بتدوب بالتدريج كل ما تبعد عن مركز الرسمة. side(p) بتقص ناحية معينة."""
    g = VGroup()
    for fam, step in ((a, b), (b, a)):
        d = fam / np.linalg.norm(fam)
        for k in range(-16, 17):
            c = O + k * step
            mid = c + d * np.dot(center - c, d)
            for i in range(-24, 24):
                p, q = mid + d * i * 0.30, mid + d * (i + 1) * 0.30
                m = (p + q) / 2
                if abs(m[0]) > 6.7 or abs(m[1]) > 3.62 or (side is not None and not side(m)):
                    continue
                op = base * max(0.0, 1 - np.linalg.norm(m - center) / radius) ** 1.2
                if op > 0.015:
                    g.add(Line(p, q, color=color, stroke_width=width, stroke_opacity=op))
    return g