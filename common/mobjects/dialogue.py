"""
بالونات الحوار والتفكير الموحدة لقناة MACH-MATH:
- الكلام: ذيل مدبب ملتحم بالبالونة، وعند طرفه "نقطة" نور.
- التفكير: دواير متدرجة.
- زجاج فحمي دافئ، وحجم أوتوماتيكي حوالين النص، وكلمات ملونة بـ <span>.
"""
from manim import *
import numpy as np

from channel.palette import IVORY_WHITE, GOLD_BRIGHT
from common.mobjects.effects import glow, glow_dot
from common.mobjects.reveal import spark_reveal

GLASS = "#24201A"
CORNER = 0.32


def _line(text, font, font_size, color):
    kind = MarkupText if "<span" in text else Text
    return kind(text, font=font, font_size=font_size, color=color)


def _glass(shape, color, bg_color, bg_opacity):
    """شكل زجاجي بحد رفيع وهالة خفيفة."""
    shape.set_fill(bg_color, bg_opacity).set_stroke(color, 1.8)
    return VGroup(glow(shape, color, layers=((12, 0.04), (6, 0.08))), shape)


def speech_bubble(
    lines_text,
    anchor_head,
    color=IVORY_WHITE,
    font_size=20,
    font="Cairo",
    text_color=IVORY_WHITE,
    buff=0.75,
    shift=ORIGIN,
    bg_color=GLASS,
    bg_opacity=0.85,
):
    """بترجع: box (البالونة بذيلها)، dots (نقطة طرف الذيل)، lines."""
    if isinstance(lines_text, str):
        lines_text = lines_text.split("\n")

    lines = VGroup(*[_line(t, font, font_size, text_color) for t in lines_text])
    lines.arrange(DOWN, buff=0.18, aligned_edge=RIGHT)

    body = RoundedRectangle(
        corner_radius=CORNER,
        width=max(lines.width + 0.8, 1.6),
        height=lines.height + 0.65,
    )
    body.next_to(anchor_head, UP, buff=buff).shift(shift)
    lines.move_to(body)

    # الذيل: قاعدته على الحافة السفلية ناحية الرأس، وطرفه فوق الرأس
    side = -1 if body.get_x() < anchor_head.get_x() else 1
    tip = anchor_head.get_top() + RIGHT * side * 0.12 + UP * 0.14
    half = 0.22
    low = body.get_left()[0] + CORNER + half
    high = body.get_right()[0] - CORNER - half
    base_x = np.clip(tip[0] + side * 0.25, low, max(low, high))
    base_y = body.get_bottom()[1] + 0.05
    tail = Polygon([base_x - half, base_y, 0], tip, [base_x + half, base_y, 0])

    box = _glass(Union(body, tail), color, bg_color, bg_opacity)
    dots = VGroup(glow_dot(GOLD_BRIGHT, 0.035).move_to(tip))
    return box, dots, lines


def show_bubble(scene, box, dots, lines, run_time=1.6):
    """النقطة تنوّر، البالونة تطلع منها، والكلام يتكشف من اليمين سطر سطر."""
    origin = dots.get_center()
    scene.play(FadeIn(dots, scale=2.5), run_time=run_time * 0.12)
    scene.play(GrowFromPoint(box, origin), run_time=run_time * 0.25, rate_func=rate_functions.ease_out_back)
    each = run_time * 0.63 / len(lines)
    for line in lines:
        line.set_z_index(6)
        spark_reveal(scene, line, run_time=max(each - 0.3, 0.3))


def thought_bubble(
    text,
    anchor_head,
    color=IVORY_WHITE,
    text_color=IVORY_WHITE,
    font_size=35,
    font="Cairo",
    buff=0.45,
    extra_shift=ORIGIN,
    tex_template=None,
    bg_color=GLASS,
    bg_opacity=0.85,
    use_math=False,
    side=RIGHT,          # LEFT لو الشخصية في يمين الشاشة
):
    """بترجع: box, dots, mark, draw_start, draw_end"""
    if isinstance(text, Mobject):
        mark = text
    elif use_math:
        kwargs = {"tex_template": tex_template} if tex_template else {}
        mark = MathTex(text, font_size=font_size, color=text_color or color, **kwargs)
    else:
        mark = _line(str(text), font, font_size, text_color or color)
        mark.submobjects.sort(key=lambda m: -m.get_center()[0])

    body = RoundedRectangle(corner_radius=CORNER, width=mark.width + 0.85, height=mark.height + 0.65)
    body.next_to(anchor_head, UP + side, buff=buff).shift(extra_shift)
    mark.move_to(body)
    box = _glass(body, color, bg_color, bg_opacity)

    way = np.sign(side[0]) or 1
    start = anchor_head.get_top() + RIGHT * way * 0.08 + UP * 0.03
    end = body.get_corner(DOWN - side) + RIGHT * way * 0.22 + UP * 0.02
    dots = VGroup(*[
        Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=0.9)
        .move_to(interpolate(start, end, a))
        for r, a in ((0.035, 0.12), (0.058, 0.42), (0.088, 0.74))
    ])

    draw_start = mark.get_right() + RIGHT * 0.08
    draw_end = mark.get_left() + RIGHT * 0.12
    return box, dots, mark, draw_start, draw_end