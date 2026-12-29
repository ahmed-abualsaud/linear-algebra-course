"""العنوان والـ badge ونص المعادلات."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from channel.latex import mach_math_template
from ._base import *


def fit_width(mob, width):
    mob.set(width=width)
    return mob


def _round_joints(mob):
    for sm in mob.family_members_with_points():
        sm.joint_type = LineJointType.ROUND
    return mob


def solid_text(text, width, color_a=IVORY_WHITE, color_b=GOLD_BRIGHT, glow=GOLD_LIGHT,
               stroke_w=0.7, outline_w=2.4, halo_w=(9, 4), font=THUMB_FONT):
    """نص عريض (عربي أو لاتيني) بتدرج لوني وتركيب حواف دائري نظيف وتوهج ناعم."""
    main = MarkupText(f"<b>{text}</b>", font=font, font_size=96)
    if len(main.family_members_with_points()) == 0:
        main = Text(text, font=font, font_size=96, weight=BOLD)
    main.set(width=width)
    main.set_color_by_gradient(color_a, color_b)
    for sm in main.family_members_with_points():
        sm.set_stroke(sm.get_fill_color(), width=stroke_w, opacity=1)
    _round_joints(main)
    outline = _round_joints(
        main.copy().set_fill(opacity=0).set_stroke(THUMB_BG, width=outline_w, opacity=0.92)
    )
    halo = VGroup(
        main.copy().set_fill(opacity=0).set_stroke(glow, width=halo_w[0], opacity=0.07),
        main.copy().set_fill(opacity=0).set_stroke(glow, width=halo_w[1], opacity=0.11),
    )
    _round_joints(halo)
    return VGroup(halo, outline, main)


def glowing_text(text, width, color_a=GOLD_BRIGHT, color_b=GOLD, outline=THUMB_BG,
                 weight=BOLD, glow=GOLD, font=THUMB_FONT):
    return solid_text(text, width, color_a=color_a, color_b=color_b, glow=glow, font=font)


def series_badge(text, width=3.5, align_right_to=None, y=3.2, cx=TITLE_CX):
    txt = Text(text, font=THUMB_FONT, weight=BOLD, color=COPPER_TERRA)
    fit_width(txt, width)
    bg = RoundedRectangle(corner_radius=0.18, width=txt.width + 0.55, height=txt.height + 0.36,
                          stroke_width=2.2, stroke_color=COPPER_TERRA,
                          fill_color="#17100A", fill_opacity=0.96)
    txt.move_to(bg)
    badge = VGroup(bg, txt).move_to([cx, y, 0])
    if align_right_to is not None:
        badge.align_to(align_right_to, RIGHT)
    return badge


def title_backing(cx=TITLE_CX, ltr=False):
    """خلفية داكنة ناعمة منفصلة على طبقة سفلية (z=2) عشان متغطيش أي معادلات أو رسوم."""
    if ltr:
        cx = -TITLE_CX - 0.8  # صورة مرآة لمكان الخلفية في النسخ RTL
    g = VGroup(*[
        Ellipse(width=9.2 - 2.2 * (i / 9), height=7.4 - 1.8 * (i / 9), stroke_width=0,
                fill_color=THUMB_BG, fill_opacity=0.20).move_to([cx + 0.4, 0.2, 0])
        for i in range(10)
    ])
    g.set_z_index(2)
    return g


def title_block(line1, line2, badge_text, cx=TITLE_CX, line1_width=2.6, line2_width=5.3,
                line2_y=0.30, badge_gap=0.34, badge_margin=0.40,
                ltr=False, margin=None, badge_width=3.5, ltr_offsets=(1.25, -0.75)):
    """
    كتلة العنوان الفخمة بالتدرج والتوهج (solid_text).
    ترجع VGroup بالترتيب: line1, line2, underline, badge

    RTL (الافتراضي): على اليمين، محاذاة لليمين.
      margin=None  -> السلوك القديم (badge_margin فقط).
      margin=قيمة  -> الـ badge على بعد margin من أعلى الإطار، والحافة اليمنى على بعد margin من الإطار.
    ltr=True: على الشمال، محاذاة لليسار، بمواضع رأسية ثابتة نسبة إلى line2_y:
      السطر الأول عند line2_y + ltr_offsets[0]، والخط التحتي عند line2_y + ltr_offsets[1]،
      والـ badge أعلى حافته على بعد margin من الإطار. (الحروف اللاتينية أطول من العربية بنفس العرض،
      فالمسافات النسبية بتخلي العنوان ينزل؛ المواضع الثابتة بتمنع ده.)
    """
    if ltr:
        m = MARGIN if margin is None else margin
        left = np.array([-FRAME_FX + m, 0.0, 0.0])

        l2 = solid_text(line2, line2_width, GOLD_BRIGHT, GOLD, glow=GOLD,
                        stroke_w=1.5, outline_w=7, halo_w=(18, 9))
        l2.move_to([0, line2_y, 0]).align_to(left, LEFT)
        l2.shift(UP * (line2_y - l2.get_center()[1]))

        l1 = solid_text(line1, line1_width, IVORY_WHITE, GOLD_BRIGHT, glow=GOLD_LIGHT,
                        stroke_w=0.7, outline_w=2.4, halo_w=(9, 4))
        l1.align_to(left, LEFT)
        l1.shift(UP * (line2_y + ltr_offsets[0] - l1.get_center()[1]))

        half = max(line1_width, line2_width) / 2  # الخط التحتي بعرض أعرض سطر
        underline = VGroup(
            Line(LEFT * half, RIGHT * half, color=GOLD, stroke_width=16, stroke_opacity=0.10),
            Line(LEFT * half, RIGHT * half, color=COPPER_TERRA, stroke_width=6),
        )
        for u in underline:
            u.set_cap_style(CapStyleType.ROUND)
        underline.align_to(left, LEFT)
        underline.shift(UP * (line2_y + ltr_offsets[1] - underline.get_center()[1]))

        badge = series_badge(badge_text, width=badge_width, y=0, cx=0)
        badge.align_to(left, LEFT)
        badge.shift(UP * ((FRAME_TOP - m) - badge.get_top()[1]))

        block = VGroup(l1, l2, underline, badge)
        block.set_z_index(30)
        return block

    if margin is not None:
        badge_margin = margin

    l2 = solid_text(line2, line2_width, GOLD_BRIGHT, GOLD, glow=GOLD,
                    stroke_w=1.5, outline_w=7, halo_w=(18, 9))
    l2.move_to([cx, line2_y, 0])

    l1 = solid_text(line1, line1_width, IVORY_WHITE, GOLD_BRIGHT, glow=GOLD_LIGHT,
                    stroke_w=0.7, outline_w=2.4, halo_w=(9, 4))
    l1.next_to(l2, UP, buff=0.32).align_to(l2, RIGHT)

    half = max(line1_width, line2_width) / 2  # الخط التحتي بعرض أعرض سطر
    underline = VGroup(
        Line(LEFT * half, RIGHT * half, color=GOLD, stroke_width=16, stroke_opacity=0.10),
        Line(LEFT * half, RIGHT * half, color=COPPER_TERRA, stroke_width=6),
    ).next_to(l2, DOWN, buff=0.26).align_to(l2, RIGHT)
    for u in underline:
        u.set_cap_style(CapStyleType.ROUND)

    badge = series_badge(badge_text, width=badge_width, cx=cx, align_right_to=l2)
    badge.next_to(l1, UP, buff=badge_gap).align_to(l2, RIGHT)

    block = VGroup(l1, l2, underline, badge)
    overflow = badge.get_top()[1] - (FRAME_TOP - badge_margin)
    if overflow > 0:
        block.shift(DOWN * overflow)
    if margin is not None:
        block.shift(RIGHT * ((FRAME_FX - margin) - badge.get_right()[0]))
    block.set_z_index(30)
    return block


def outlined_tex(tex, size, color, pos=ORIGIN, edge=THUMB_BG):
    """معادلة بحدود غامقة عشان تبان فوق الشبكة."""
    m = MathTex(tex, tex_template=mach_math_template, font_size=size, color=color)
    e = m.copy().set_fill(opacity=0).set_stroke(edge, width=13)
    return VGroup(e, m).move_to(pos)