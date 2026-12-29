"""هالات ونقط متوهجة وطبقات."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from ._base import *


def soft_glow(center, radius, color, layers=22, peak=0.05, power=2.0):
    """هالة ناعمة بلا حواف: طبقات دوائر متراكبة."""
    g = VGroup()
    for i in range(layers):
        t = i / (layers - 1)
        r = radius * (1 - t * 0.92)
        op = peak * (0.25 + 0.75 * t ** power) / layers * 6
        g.add(Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(center))
    return g


def glow_dot(point, scale=1.0, color=GOLD_BRIGHT):
    """نقطة أصل متوهجة."""
    return VGroup(
        Dot(point, radius=0.32 * scale, color=GOLD).set_opacity(0.16),
        Dot(point, radius=0.18 * scale, color=GOLD_LIGHT).set_opacity(0.38),
        Dot(point, radius=0.095 * scale, color=color),
    )


def stroked(mob, width=10, color=THUMB_BG):
    return mob.set_stroke(color, width=width, background=True)


def layer(mobs, z):
    g = VGroup(*mobs) if not isinstance(mobs, VGroup) else mobs
    g.set_z_index(z)
    return g


def vignette_bg(center=(-2.5, -0.5, 0), radius=7.5, color=GOLD_DARK, peak=0.06):
    return soft_glow(np.array(center, dtype=float), radius, color, layers=24, peak=peak)


def backdrop(origin=GRID_ORIGIN, ltr=False):
    """الخلفية الدافئة + الهالة الساخنة حول نقطة الأصل (طبقات سفلية)."""
    warm = vignette_bg(center=(2.5 if ltr else -2.5, -0.5, 0))
    hot = soft_glow(np.asarray(origin, float) + np.array([0.8, 1.2, 0]), 3.4, GOLD, layers=20, peak=0.055)
    return VGroup(warm, hot)