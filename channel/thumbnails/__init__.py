"""
أدوات مشتركة لكل thumbnails قناة MACH-MATH.
الاستخدام:  from channel.thumbnails import *

_base     ثوابت التخطيط          _shapes     أشكال وأسهم
_effects  هالات وطبقات           _grid       الشبكات
_text     العنوان والنصوص        _transform  التحويل الخطي والمصفوفة
_brand    الإطار والاسم والنقطة   _vector     المتجه
"""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from channel.latex import mach_math_template
from channel.point import MachPoint

from ._base import *
from ._effects import *
from ._text import *
from ._brand import *
from ._shapes import *
from ._grid import *
from ._transform import *
from ._vector import *

# أسماء خاصة، لو ملف قديم بيعملها import بالاسم
from ._shapes import _axis_arrow
from ._text import _round_joints