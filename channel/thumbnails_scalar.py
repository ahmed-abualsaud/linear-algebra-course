"""
مشهد "ضرب المتجه في رقم قياسي" (الحلقة 06): "مفتاح الرقم القياسي" — المتجه v النحاسي ممدود على خيط واحد من الأصل،
وطرفه بيتحرك على الخيط حسب الرقم c:
  c > 0  أزرق (#5BB4FF): نفس الاتجاه (v ثم 2v مط)   |   c = 0  ذهبي: انهيار في نقطة   |   c < 0  بنفسجي (#B58CF0): اتجاه معكوس
الاستخدام (داخل Scene عادي):
    from channel.thumbnails_scalar import *
    build_scalar_multiplication(self, ltr=False, line1=..., line2=..., badge_text=..., line1_width=..., line2_width=...)

المنطق (نفس نظام الحلقتين 04 و05):
  - نفس شبكة الحلقة 05 (وحدة 0.527) بتملأ الإطار وتخفت مع البعد، ومحاور محدودة بسهم في الطرفين.
  - تحت الرسمة صف خمس أيقونات لشروط الضرب في رقم قياسي، وتحت العنوان المعادلة: c·[v1;v2] = [c·v1; c·v2].
  - RTL: الرسمة على الشمال والعنوان على اليمين. LTR: العكس.
"""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, TEAL, STONE_AXIS, COPPER_TERRA, IVORY_WHITE,
)
from channel.latex import mach_math_template
from channel.thumbnails import *
from channel.thumbnails import _axis_arrow
from channel.thumbnails_basis import lattice, E1, E2
from channel.thumbnails_addition import small_arrow

V_VEC = np.array([3.0, 2.0])                  # المتجه v = [3, 2]
GRID_U = 0.527                                # نفس وحدة شبكة الحلقة 05
C_V, C_C = COPPER_TERRA, TEAL                 # v نحاسي ، c تركواز (زي الحلقة)
C_POS, C_NEG, C_ZERO = "#5BB4FF", "#B58CF0", GOLD_BRIGHT
C_W = "#FF5A4A"
C_LO, C_HI = -1.0, 2.0                        # أصغر وأكبر c مرسومين

PILL_GAP = 0.12
MROW_W = 4.4
RULES_GAP = 0.65

REGION_X_RTL = (-6.40, 0.10)
REGION_X_LTR = (-0.10, 6.40)
REGION_TOP = 2.75
RULE_COLS = [TEAL, GOLD_BRIGHT, GOLD_LIGHT, COPPER_TERRA, IVORY_WHITE]


# ---------------- أيقونات الشروط الخمس ----------------
def rule_icon(i, col):
    c = ORIGIN
    p = lambda x, y: c + np.array([x, y, 0.0])
    if i == 1:        # الإغلاق: cv جوه فقاعة الفضاء
        ring = Circle(radius=0.30, color=col, stroke_width=3.2).set_fill(col, 0.08)
        return VGroup(ring, small_arrow(p(-0.14, -0.12), p(0.14, 0.14), C_V))
    if i == 2:        # الاستقلال عن البنية: u ثم w رأس لذيل + المحصلة قطري
        a, b, e = p(-0.30, -0.16), p(0.06, -0.16), p(0.06, 0.20)
        return VGroup(small_arrow(a, b, GOLD_LIGHT, 4.0), small_arrow(b, e, C_W, 4.0), small_arrow(a, e, C_V, 4.0))
    if i == 3:        # الاستقلال عن المقياس: h ثم 2h ثم 6h (سلالم)
        rows = [(0.12, 0.17, GOLD_LIGHT), (0.24, 0.0, TEAL), (0.60, -0.17, GOLD_BRIGHT)]
        g = VGroup()
        for L, y, cc in rows:
            g.add(small_arrow(p(-0.30, y), p(-0.30 + L, y), cc, 3.6))
        return g
    if i == 4:        # القدرة على التقسيم: 2u + 3u = 5u
        t = p(-0.32, 0.14)
        top = [small_arrow(t, t + np.array([0.26, 0, 0]), TEAL, 4.0),
               small_arrow(t + np.array([0.26, 0, 0]), t + np.array([0.64, 0, 0]), GOLD_LIGHT, 4.0)]
        b = p(-0.32, -0.14)
        return VGroup(*top, small_arrow(b, b + np.array([0.64, 0, 0]), C_V, 4.0))
    # 5 سكون الفضاء: 1·v = v
    one = MathTex("1", tex_template=mach_math_template, font_size=46, color=TEAL).move_to(p(-0.20, 0))
    return VGroup(one, small_arrow(p(-0.02, 0), p(0.32, 0), C_V, 5.0))


def rule_pill(i, col):
    pill = RoundedRectangle(corner_radius=0.16, width=0.98, height=1.12, stroke_color=col, stroke_width=2.2,
                            fill_color="#14100A", fill_opacity=0.92)
    icon = rule_icon(i, col).move_to(pill.get_center() + UP * 0.14)
    num = MathTex(str(i), tex_template=mach_math_template, font_size=28, color=col)
    num.move_to(pill.get_bottom() + UP * 0.20)
    return VGroup(pill, icon, num)


def build_rules_row(ltr):
    pills = [rule_pill(i + 1, c) for i, c in enumerate(RULE_COLS)]
    return VGroup(*(pills if ltr else reversed(pills))).arrange(RIGHT, buff=PILL_GAP)


# ---------------- الهندسة ----------------
def scalar_geometry(ltr, row_height):
    """(U, O): وحدة الشبكة = وحدة الحلقة 05، والأصل بحيث الخيط يتمركز في المساحة فوق صف الأيقونات."""
    x0, x1 = REGION_X_LTR if ltr else REGION_X_RTL
    y0 = -(FRAME_TOP - MARGIN) + row_height + RULES_GAP
    y1 = REGION_TOP
    U = GRID_U
    xmin = C_LO * V_VEC[0] * U - 0.90
    xmax = C_HI * V_VEC[0] * U + 0.90
    ymin = C_LO * V_VEC[1] * U - 0.35
    ymax = C_HI * V_VEC[1] * U + 0.50
    ox = (x0 + x1) / 2 - (xmin + xmax) / 2
    oy = (y0 + y1) / 2 - (ymin + ymax) / 2
    return U, np.array([ox, oy, 0.0])


def build_scalar_multiplication(scene, ltr, line1, line2, badge_text, line1_width, line2_width, badge_width=3.5):
    scene.camera.background_color = THUMB_BG

    rules = build_rules_row(ltr)
    U, O = scalar_geometry(ltr, rules.height)
    P = lambda c: np.array([O[0] + c * U * V_VEC[0], O[1] + c * U * V_VEC[1], 0.0])     # موضع c·v
    d = np.array([*(V_VEC / np.linalg.norm(V_VEC)), 0.0])                               # اتجاه الخيط
    n_l = np.array([-d[1], d[0], 0.0])                                                  # عمودي ناحية فوق/شمال
    n_r = -n_l                                                                          # عمودي ناحية تحت/يمين

    # ---------------- 1. الخلفية والتوهج والشبكة (بالعرض الكامل)
    warm = vignette_bg(center=(2.5 if ltr else -2.5, -0.5, 0))
    glow = VGroup(
        soft_glow(P(1.5), 2.6, C_POS, layers=20, peak=0.075),
        soft_glow(P(-0.8), 1.9, C_NEG, layers=18, peak=0.075),
        soft_glow(O, 1.3, GOLD, layers=14, peak=0.10),
    )
    grid = lattice(O, U, E1, E2, STONE_AXIS, width=1.4, base=0.45, fade_rate=0.035, min_op=0.08)

    # ---------------- 2. المحاور (محدودة وبسهم في الطرفين)
    axes = VGroup(
        _axis_arrow(O + np.array([C_LO * V_VEC[0] * U - 0.55, 0, 0]),
                    O + np.array([C_HI * V_VEC[0] * U + 0.65, 0, 0]), color=GOLD_LIGHT),
        _axis_arrow(O + np.array([0, C_LO * V_VEC[1] * U - 0.30, 0]),
                    O + np.array([0, C_HI * V_VEC[1] * U + 0.45, 0]), color=GOLD_LIGHT),
    )

    # ---------------- 3. الخيط: امتداد باهت + معكوس (بنفسجي) + مط (أزرق) + v (نحاسي) فوقهم
    def ext_line(c0, c1, col):
        return DashedLine(P(c0), P(c1), dash_length=0.12, color=col, stroke_width=2.4, stroke_opacity=0.5)

    extension = VGroup(ext_line(C_LO, C_LO - 0.42, C_NEG), ext_line(C_HI, C_HI + 0.30, C_POS))
    neg_arrow = glow_arrow(O, P(C_LO), C_NEG, 8.5, C_NEG, tip_ratio=0.13)
    pos_arrow = glow_arrow(P(1), P(C_HI), C_POS, 8.5, C_POS, tip_ratio=0.17)
    v_arrow = glow_arrow(O, P(1), C_V, 12, COPPER_TERRA, tip_ratio=0.17)

    # علامات القياس عند c = -1 ، ½ ، 1 ، 2 (عرضية قصيرة)
    ticks = VGroup()
    for c, col in ((-1, C_NEG), (0.5, IVORY_WHITE), (2, C_POS)):
        ticks.add(Line(P(c) - n_l * 0.14, P(c) + n_l * 0.14, color=col, stroke_width=3.2,
                       stroke_opacity=0.95).set_cap_style(CapStyleType.ROUND))
        ticks.add(Dot(P(c), radius=0.05, color=IVORY_WHITE))

    # نقطة الانهيار عند الأصل (0·v): هالة ذهبية + شرارات
    spokes = VGroup()
    for k in range(12):
        a = 2 * PI * k / 12 + 0.2
        u_ = np.array([np.cos(a), np.sin(a), 0.0])
        r1 = 0.52 if k % 2 == 0 else 0.38
        spokes.add(Line(O + u_ * 0.26, O + u_ * r1, color=C_ZERO, stroke_width=3.0 if k % 2 == 0 else 2.0,
                        stroke_opacity=0.85 if k % 2 == 0 else 0.55).set_cap_style(CapStyleType.ROUND))
    collapse = VGroup(spokes, glow_dot(O, color=C_ZERO))

    def tag(parts, cols, size, pos):
        m = MathTex(*parts, tex_template=mach_math_template, font_size=size, color=IVORY_WHITE)
        for sm, cc in zip(m, cols):
            sm.set_color(cc)
        return stroked(m, width=9).move_to(pos)

    # التسميات: متبادلة الجانبين عشان ما تتزاحمش (2v و v يمين الخيط ، ½v و -v شماله ، 0v تحت-يمين الأصل)
    l2 = tag([r"2", r"\mathbf{v}"], [C_C, C_V], 74, P(2) + n_r * 0.55 + d * 0.12)
    l1 = tag([r"\mathbf{v}"], [C_V], 78, P(1) + n_r * 0.50 - d * 0.02)
    lh = tag([r"\tfrac{1}{2}", r"\mathbf{v}"], [C_C, C_V], 60, P(0.5) + n_l * 0.62 + d * 0.35)
    l0 = tag([r"0", r"\mathbf{v}"], [C_C, C_V], 60, O + np.array([0.98, -0.52, 0.0]))
    lm = tag([r"-1", r"\mathbf{v}"], [C_C, C_V], 70, P(-1) + n_l * 0.62 + d * 0.04)

    hero = layer([extension, neg_arrow, pos_arrow, ticks, v_arrow, collapse, l2, l1, lh, l0, lm], 12)

    # ---------------- 4. العنوان والبادج
    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24,
        ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    # ---------------- 5. المعادلة تحت العنوان: c · [v1; v2] = [c v1; c v2]
    def mat(a, b, col):
        return MathTex(rf"\begin{{bmatrix}}{a}\\[3pt]{b}\end{{bmatrix}}", tex_template=mach_math_template,
                       font_size=74, color=col)

    c_tex = MathTex(r"c", tex_template=mach_math_template, font_size=86, color=C_C)
    eq = MathTex(r"=", tex_template=mach_math_template, font_size=74, color=IVORY_WHITE)
    mrow = VGroup(c_tex, mat("v_1", "v_2", C_V), eq, mat("cv_1", "cv_2", IVORY_WHITE)).arrange(RIGHT, buff=0.30)
    stroked(mrow, width=6)
    mrow.set_width(MROW_W)
    top_y = title[2].get_bottom()[1] - 0.35
    bottom_limit = -(FRAME_TOP - MARGIN)
    avail = top_y - bottom_limit
    if mrow.height > avail:
        mrow.scale(avail / mrow.height)
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    mrow.align_to(np.array([edge, 0.0, 0.0]), LEFT if ltr else RIGHT)
    mrow.shift(UP * ((top_y + bottom_limit) / 2 - mrow.get_center()[1]))
    mrow.set_z_index(30)

    # ---------------- 6. صف الأيقونات تحت الرسمة
    x0, x1 = REGION_X_LTR if ltr else REGION_X_RTL
    rules.move_to([(x0 + x1) / 2, bottom_limit + rules.height / 2, 0])
    rules.set_z_index(30)

    scene.add(warm, glow, grid, axes, channel_frame().set_z_index(25), hero, title, brand, mrow, rules)