"""اسم القناة كلمة واحدة: كل حرف M فيها هو اللوجو (زي البانر)."""
from manim import *
import numpy as np
from PIL import Image

from channel.brand.logo import COPPER, emblem_mask, luminous
from channel.palette import GOLD_LIGHT


def _emblem(height):
    mask, (px, py) = emblem_mask(300, 270)
    picture = Image.new("RGBA", mask.size, (*COPPER, 0))
    picture.putalpha(mask)
    picture.alpha_composite(luminous(160), (int(px * 300 - 80), int(py * 270 - 80)))
    picture = picture.crop(mask.getbbox())                     # من غير الهامش الشفاف
    return ImageMobject(np.array(picture)).scale_to_fit_height(height)


def brand_wordmark(corner, fx, fy, margin, scale=0.55):
    """MACH-MATH في ركن الإطار (UL أو UR)، على بعد margin منه."""
    style = dict(font="Serif", weight=BOLD, color=GOLD_LIGHT)
    ach = Text("ACH-", **style).scale(scale)
    ath = Text("ATH", **style).scale(scale)
    cap = ath.height
    parts = [_emblem(cap * 1.2), ach, _emblem(cap * 1.2), ath]
    x = 0.0
    for part, gap in zip(parts, (0.03, 0.08, 0.03, 0.0)):
        drop = -0.05 * cap if isinstance(part, ImageMobject) else 0.0   # على نفس سطر الحروف
        part.move_to([x + part.width / 2, part.height / 2 + drop, 0])
        x += part.width + gap
    mark = Group(*parts)
    target = np.array([np.sign(corner[0]) * (fx - margin), fy - margin, 0.0])
    mark.shift(target - mark.get_corner(corner))
    for part in mark:
        part.set_z_index(30)
    return mark