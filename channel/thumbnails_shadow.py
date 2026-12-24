"""
مشهد الحلقة 02 "متجه وضلّين": سهم ذهبي مجسم في ركن أوضة، كشاف من فوق يرمي ضله على الأرض (v_x)،
وكشاف من الجنب يرمي ضله على الحيطة (v_y). الأشعة متوازية يعني الضل = المركبة بالظبط.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, TEAL, COPPER_TERRA, IVORY_WHITE
from channel.latex import mach_math_template
from channel.thumbnails import *

C_X, C_Y = "#4FD1C5", "#E8834F"
pt = lambda x, y: np.array([x, y, 0.0])
O = pt(-5.0, -2.05)
VX, VY = 3.60, 3.05
TEXT_GAP = 0.45


def poly(pts, fill, op=1.0, edge=None, w=0.0):
    return Polygon(*pts, fill_color=fill, fill_opacity=op, stroke_color=edge or fill, stroke_width=w,
                   stroke_opacity=1.0 if edge else 0.0)


def room():
    """ركن أوضة بمنظور: حيطة على الشمال وأرضية تحت ، وبلاط خطوطه بتفتح ناحية العين."""
    x1, y1 = O[0] + VX + 0.95, O[1] + VY + 0.75
    D = 0.80                                               # عمق السطح الظاهر
    corner = O + pt(-D, -D)
    g = VGroup()
    g.add(poly([O, pt(x1, O[1]), pt(x1, y1), pt(O[0], y1)], "#0E0B07", 0.80))
    g.add(poly([corner, pt(x1 + 0.25, O[1] - D), pt(x1, O[1]), O], "#5A4224"))             # الأرضية
    g.add(poly([corner, O, pt(O[0], y1), pt(O[0] - D, y1 + 0.25)], "#3E2D19"))             # الحيطة
    for k in range(1, 9):
        x = O[0] + 0.60 * k
        if x < x1:
            g.add(Line(pt(x, O[1]), pt(x + 0.06 * k - 0.45, O[1] - D), color=GOLD_LIGHT, stroke_width=1.6,
                       stroke_opacity=0.35))
        y = O[1] + 0.56 * k
        if y < y1:
            g.add(Line(pt(O[0], y), pt(O[0] - D, y + 0.06 * k - 0.45), color=GOLD_LIGHT, stroke_width=1.6,
                       stroke_opacity=0.30))
    for f in (0.36, 0.70):
        g.add(Line(O + pt(-D, -D) * f, pt(x1 + 0.25 * f, O[1] - D * f), color=GOLD_LIGHT, stroke_width=1.4,
                   stroke_opacity=0.30))
        g.add(Line(O + pt(-D, -D) * f, pt(O[0] - D * f, y1 + 0.25 * f), color=GOLD_LIGHT, stroke_width=1.4,
                   stroke_opacity=0.25))
    g.add(Line(corner, pt(x1 + 0.25, O[1] - D), color=GOLD, stroke_width=3),
          Line(corner, pt(O[0] - D, y1 + 0.25), color=GOLD, stroke_width=3))
    g.add(Line(O, pt(x1, O[1]), color=GOLD_LIGHT, stroke_width=4.5),
          Line(O, pt(O[0], y1), color=GOLD_LIGHT, stroke_width=4.5),
          Line(O, corner, color=GOLD_LIGHT, stroke_width=3))
    return g


def beam(a, b, direction, length, color):
    """شعاع متوازي من الكشاف (الضلع a-b) لحد السطح ، وحوافه بس منقطة."""
    g = VGroup()
    for k in range(14):
        t0, t1 = k / 14, (k + 1) / 14
        g.add(poly([a + direction * length * t0, b + direction * length * t0,
                    b + direction * length * t1, a + direction * length * t1], color, 0.15 - 0.008 * k))
    for p in (a, b):
        g.add(DashedLine(p, p + direction * length, color=color, stroke_width=3, dash_length=0.14, stroke_opacity=0.8))
    return g


def lamp(c, width, color, angle):
    """كشاف استوديو: علبة معدن وفتحة منورة. بيتبني متجه لتحت وبعدين يتلف."""
    g = VGroup(soft_glow(ORIGIN, 0.9, color, layers=14, peak=0.20))
    hw = width / 2
    g.add(poly([pt(-hw * 0.72, 0.42), pt(hw * 0.72, 0.42), pt(hw + 0.08, 0.02), pt(-hw - 0.08, 0.02)],
               "#26221D", 1, "#CFC6B0", 2.5))
    g.add(poly([pt(-hw, 0.02), pt(hw, 0.02), pt(hw, -0.09), pt(-hw, -0.09)], "#FFF8E0", 1, color, 4))
    g.add(Line(pt(0, 0.42), pt(0, 0.66), color="#CFC6B0", stroke_width=8), Dot(pt(0, 0.42), radius=0.08, color=GOLD))
    return g.rotate(angle, about_point=ORIGIN).shift(c)


def shadow_on(a, b, depth, color):
    """الضل: بقعة غامقة على وش السطح وحواليها خط منور بلون المركبة."""
    g = VGroup()
    for k in range(5):
        d = depth * (0.55 + 0.11 * k)
        g.add(poly([a, b, b + d, a + d], "#000000", 0.20))
    for w, op in ((30, 0.18), (16, 1.0)):
        g.add(Line(a, b, color=color, stroke_width=w, stroke_opacity=op))
    return g


def gold_arrow(a, b, width=0.19):
    """سهم مجسم: نصين (منور وغامق) ورأس مخروطي."""
    d = (b - a) / np.linalg.norm(b - a)
    n = pt(-d[1], d[0])
    neck = b - d * 0.72
    g = VGroup(Line(a, b - d * 0.2, color=GOLD_BRIGHT, stroke_width=58, stroke_opacity=0.14))
    g.add(poly([a + n * width / 2, neck + n * width / 2, neck, a], "#FFE9A8"))
    g.add(poly([a, neck, neck - n * width / 2, a - n * width / 2], "#A9762A"))
    g.add(poly([neck + n * 0.36, b, neck], "#FFF3C4"), poly([neck, b, neck - n * 0.36], "#B5832F"))
    g.add(Line(a + n * width * 0.22, neck + n * width * 0.22, color="#FFFFFF", stroke_width=2.5, stroke_opacity=0.8))
    return g


def build_what_is_vector(scene, ltr, line1, line2, badge_text, line1_width, line2_width, badge_width=3.5):
    scene.camera.background_color = THUMB_BG
    tip = O + pt(VX, VY)
    foot_x, foot_y = O + RIGHT * VX, O + UP * VY
    top_y, side_x = tip[1] + 0.95, tip[0] + 1.25

    walls = room()
    beams = VGroup(beam(pt(O[0], top_y), pt(tip[0], top_y), DOWN, top_y - O[1], C_X),
                   beam(pt(side_x, O[1]), pt(side_x, tip[1]), LEFT, side_x - O[0], C_Y))
    lamps = VGroup(lamp(pt((O[0] + tip[0]) / 2, top_y + 0.09), VX, C_X, 0),
                   lamp(pt(side_x + 0.09, (O[1] + tip[1]) / 2), VY, C_Y, -PI / 2))
    shadows = VGroup(shadow_on(O, foot_x, DOWN * 0.45, C_X), shadow_on(O, foot_y, LEFT * 0.45, C_Y))
    hero = VGroup(gold_arrow(O, tip), glow_dot(O, 1.4))

    def tx(tex, size, col, pos):
        m = MathTex(tex, tex_template=mach_math_template, font_size=size, color=col)
        edge = m.copy().set_fill(opacity=0).set_stroke(THUMB_BG, width=13)
        return VGroup(edge, m).move_to(pos)

    labels = VGroup(
        tx(r"v_x", 96, C_X, pt(O[0] + VX / 2, O[1] - 0.76)),
        tx(r"v_y", 96, C_Y, pt(O[0] - 0.80, O[1] + VY / 2)),
        tx(r"\vec{v}", 128, GOLD_BRIGHT, O + pt(VX, VY) * 0.55 + pt(-0.62, 0.62)),
    )

    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    def m_(tex, col):
        return MathTex(tex, tex_template=mach_math_template, font_size=76, color=col)

    col_vec = m_(r"\begin{bmatrix}\phantom{v_x}\\[3pt]\phantom{v_y}\end{bmatrix}", IVORY_WHITE)
    entries = VGroup(m_(r"v_x", C_X), m_(r"v_y", C_Y)).arrange(DOWN, buff=0.34).move_to(col_vec)
    row = VGroup(m_(r"\vec{v}", GOLD_BRIGHT), m_("=", IVORY_WHITE), VGroup(col_vec, entries)).arrange(RIGHT, buff=0.34)
    bottom = -(FRAME_TOP - MARGIN)
    top = title[2].get_bottom()[1] - 0.35
    row.scale(min(1.0, (top - bottom) / row.height) * 1.0)
    edge_x = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    center_x = title[2].get_center()[0]
    row.move_to(pt(center_x, (top + bottom) / 2))

    # ---- ضمان: الرسمة ما تدخلش على الكلام ولا على اسم القناة
    art = VGroup(walls, beams, shadows, lamps, hero, labels)
    core = VGroup(walls, shadows, lamps, hero, labels)     # القياس من غير هالات الأشعة
    if ltr:
        x0, x1 = max(title.get_right()[0], row.get_right()[0]) + TEXT_GAP, FRAME_FX - 0.18
    else:
        x0, x1 = -FRAME_FX + 0.18, min(title.get_left()[0], row.get_left()[0]) - TEXT_GAP
    y0, y1 = -FRAME_TOP + 0.16, brand[1].get_bottom()[1] - 0.12
    k = min(1.12, (x1 - x0) / core.width, (y1 - y0) / core.height)
    pivot = core.get_center()
    target = pt((x0 + x1) / 2, (y0 + y1) / 2)
    art.scale(k, about_point=pivot).shift(target - pivot)

    for z, m in enumerate((walls, beams, shadows, lamps, hero, labels)):
        m.set_z_index(10 + z)
    back = VGroup(vignette_bg(center=(2.5 if ltr else -2.5, -0.5, 0)),
                  soft_glow(hero.get_center(), 3.4, GOLD, layers=22, peak=0.11))
    scene.add(back, channel_frame().set_z_index(25), walls, beams, shadows, lamps, hero, labels,
              title.set_z_index(30), brand, row.set_z_index(30))