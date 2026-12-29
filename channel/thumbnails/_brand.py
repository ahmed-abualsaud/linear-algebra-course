"""هوية القناة: الإطار والاسم والشخصية."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from channel.point import MachPoint
from ._base import *
from ._effects import soft_glow
from ._text import fit_width


def channel_frame(fx=FRAME_FX, fy=FRAME_TOP, arm=0.50):
    """إطار القناة الهادئ في الأركان."""
    frame = VGroup()
    for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        c = np.array([sx * fx, sy * fy, 0])
        frame.add(
            Line(c, c + np.array([-sx * arm, 0, 0]), color=GOLD_LIGHT, stroke_width=2.6, stroke_opacity=0.65),
            Line(c, c + np.array([0, -sy * arm, 0]), color=GOLD_LIGHT, stroke_width=2.6, stroke_opacity=0.65),
        )
    rect = Rectangle(width=2 * fx, height=2 * fy, stroke_width=0.9,
                     stroke_color=GOLD_MUTED, stroke_opacity=0.40)
    return VGroup(rect, frame)


def brand_mark(pos=(-5.65, 3.28, 0), width=1.80):
    p = np.array(pos, dtype=float)
    backing = soft_glow(p, 1.5, THUMB_BG, layers=10, peak=0.22)
    brand = Text("MACH-MATH", font="Serif", weight=BOLD)
    fit_width(brand, width)
    brand.set_color_by_gradient(GOLD_BRIGHT, GOLD_LIGHT, GOLD_DARK)
    brand.move_to(p)
    return VGroup(backing, brand)


def brand_mark_at(corner=UL, margin=MARGIN, width=1.80):
    """اسم القناة في ركن محدد (UL / UR / DL / DR) على بعد margin من الإطار."""
    brand = brand_mark(width=width)
    target = np.array([np.sign(corner[0]) * (FRAME_FX - margin),
                       np.sign(corner[1]) * (FRAME_TOP - margin), 0.0])
    brand.shift(target - brand[1].get_corner(corner))
    brand.set_z_index(30)
    return brand


def point_with_glow(pos=CHAR_POS, radius=0.55, expression="neutral", **kwargs):
    """
    النقطة (شخصية القناة) في صورة ثابتة، والتوهج جزء منها.
    expression: "neutral" / "ask" / "think" / "aha".
    """
    point = MachPoint(radius=radius, expression=expression, alive=False, **kwargs)
    point.shift(np.array(pos, dtype=float) - point.body.get_center())
    point.redraw()
    point.set_z_index(20)
    return point