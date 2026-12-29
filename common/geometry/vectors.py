"""متجهات MACH-MATH الرسمية (2D و 3D)."""

from manim import *

from channel.palette import COPPER_TERRA
from .arrows import MachArrow, MachArrow3D


class MachVector(MachArrow):
    def __init__(self, start=ORIGIN, end=RIGHT, color=COPPER_TERRA,
                 stroke_width=4.0, show_pivot=True, **kwargs):
        super().__init__(start, end, color=color, stroke_width=stroke_width,
                         show_pivot=show_pivot, **kwargs)


class MachVector3D(MachArrow3D):
    def __init__(self, start=ORIGIN, end=RIGHT + UP + OUT, color=COPPER_TERRA,
                 stroke_width=4.0, tip_length=0.3, show_pivot=True,
                 pivot_radius=0.05, **kwargs):
        super().__init__(start, end, color=color, stroke_width=stroke_width,
                         tip_length=tip_length, show_pivot=show_pivot,
                         pivot_radius=pivot_radius, **kwargs)