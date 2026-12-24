"""
مشهد الحلقة 06 "النشاب": v بيتشد لورا (-v بنفسجي) وبينطلق 2v (أزرق) على نفس الخط.
الاستخدام: نفس اسم الدالة القديمة، بس الـ import من channel.thumbnails_crossbow.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, TEAL, STONE_AXIS, COPPER_TERRA, IVORY_WHITE
from channel.latex import mach_math_template
from channel.thumbnails import *
from channel.thumbnails_basis import lattice, E1, E2

C_POS, C_NEG, GOLD_HI_F = "#5BB4FF", "#B58CF0", "#FFF1BE"
WOOD_DARK, WOOD, WOOD_HI = "#3B2410", "#8A5A24", "#E3B366"
U = 0.68
V = np.array([3.0, 2.0, 0.0])


STEEL_DARK, STEEL, STEEL_HI = "#141312", "#46423C", "#CFC6B0"
BODY, BODY_2, RIM = "#211C16", "#383026", "#C9A45C"
K = 0.90                                 # مقياس النشاب كله
TEXT_GAP = 0.60                          # أقل مسافة بين الرسمة والكلام
DRAW = 2.45                              # مسافة شد الوتر = |v| على الشاشة


def crossbow_kit(O, d, n):
    """أدوات الرسم بإحداثيات محلية: x على محور السهم، y عمودي عليه، والأصل عند الوتر المرتخي."""
    q = lambda x, y: O + (d * x + n * y) * K

    def poly(pts, fill, edge=RIM, w=2.2, op=1.0):
        return Polygon(*[q(*p) for p in pts], fill_color=fill, fill_opacity=op, stroke_color=edge, stroke_width=w)

    def line(a, b, col, w, op=1.0):
        return Line(q(*a), q(*b), color=col, stroke_width=w, stroke_opacity=op)

    return q, poly, line


def crossbow(O, d, n):
    q, poly, line = crossbow_kit(O, d, n)
    g = VGroup()

    # ---- الدبشك (مفرغ) ومسند الخد
    g.add(poly([(-4.35, 0.13), (-2.95, 0.13), (-2.85, -0.30), (-3.30, -0.36), (-4.25, -0.98), (-4.55, -0.90)], BODY))
    g.add(poly([(-4.10, -0.12), (-3.30, -0.12), (-4.08, -0.70)], "#070503", RIM, 1.6))
    g.add(line((-4.36, 0.13), (-4.56, -0.90), "#0A0908", 17))
    g.add(poly([(-4.10, 0.13), (-3.20, 0.13), (-3.35, 0.30), (-4.00, 0.30)], BODY_2))
    # ---- مقبض المسدس + الزناد وحارسه
    g.add(poly([(-2.62, -0.28), (-2.22, -0.28), (-2.52, -1.10), (-2.92, -1.00)], BODY))
    for k in range(4):
        y = -0.55 - 0.13 * k
        g.add(line((-2.70 - 0.05 * k, y), (-2.40 - 0.05 * k, y - 0.03), RIM, 2, 0.55))
    guard = VMobject().set_points_smoothly([q(-2.28, -0.30), q(-2.02, -0.62), q(-1.62, -0.56), q(-1.50, -0.28)])
    g.add(guard.set_stroke(STEEL_HI, width=4), line((-2.02, -0.28), (-1.92, -0.50), STEEL_HI, 5))
    # ---- جسم النشاب والمقبض الأمامي
    g.add(poly([(-3.00, 0.15), (0.55, 0.15), (0.80, 0.08), (0.80, -0.16), (0.30, -0.22), (-1.05, -0.24),
                (-1.25, -0.34), (-2.85, -0.34)], BODY))
    g.add(poly([(-1.05, -0.22), (0.20, -0.20), (0.05, -0.46), (-0.90, -0.48)], BODY_2))
    for k in range(5):
        g.add(line((-0.82 + 0.18 * k, -0.26), (-0.88 + 0.18 * k, -0.43), "#0A0908", 5))
    # ---- المجرى المعدني (السهم بيقعد عليه)
    g.add(poly([(-2.75, 0.15), (0.78, 0.15), (0.78, 0.04), (-2.75, 0.04)], STEEL, STEEL_HI, 1.4))
    for x in (-1.9, -1.2, -0.5):
        g.add(Dot(q(x, -0.08), radius=0.045, color=STEEL_HI))

    # ---- الذراعين: مسلوبين من الجذر للطرف، راجعين لورا
    cams = []
    for sgn in (1, -1):
        def bez(t, p0, p1, p2, p3):
            return tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t ** 2 * p2[i]
                         + t ** 3 * p3[i] for i in range(2))
        outer = [bez(t, (0.98, 0.20), (0.98, 0.85), (0.62, 1.35), (0.10, 1.66)) for t in np.linspace(0, 1, 18)]
        inner = [bez(t, (0.58, 0.20), (0.62, 0.72), (0.36, 1.18), (-0.08, 1.52)) for t in np.linspace(0, 1, 18)]
        pts = [(x, sgn * y) for x, y in outer + inner[::-1]]
        g.add(poly(pts, STEEL_DARK, RIM, 2.6))
        shine = VMobject().set_points_smoothly(
            [q((o[0] * 0.65 + i[0] * 0.35), sgn * (o[1] * 0.65 + i[1] * 0.35)) for o, i in zip(outer, inner)])
        g.add(shine.set_stroke(STEEL_HI, width=3, opacity=0.65))
        cams.append((0.00, sgn * 1.62))

    # ---- الجزء الأمامي ورِكاب الرجل
    stirrup = VMobject().set_points_smoothly(
        [q(1.00, 0.26), q(1.38, 0.34), q(1.56, 0.20), q(1.56, -0.24), q(1.38, -0.38), q(1.00, -0.30)])
    g.add(stirrup.set_stroke(STEEL_HI, width=7))
    g.add(poly([(0.50, 0.36), (1.02, 0.28), (1.02, -0.32), (0.50, -0.40)], STEEL, RIM, 2.6))
    g.add(Dot(q(0.76, -0.22), radius=0.06, color=STEEL_HI))
    return g, cams


def cams_and_string(O, d, n, cams, latch_x):
    """الكابلات، ثم الوتر المشدود لحد الزناد، ثم البكرات فوقهم."""
    q, poly, line = crossbow_kit(O, d, n)
    g = VGroup(line((cams[0][0], cams[0][1]), (0.55, -0.30), STEEL_HI, 2, 0.45),
               line((cams[1][0], cams[1][1]), (0.55, 0.30), STEEL_HI, 2, 0.45))
    for cam in cams:
        for col, w, op in ((C_NEG, 17, 0.20), (C_NEG, 6, 1.0), (IVORY_WHITE, 1.4, 0.85)):
            g.add(line(cam, (latch_x, 0.09), col, w, op))
    for cam in cams:
        g.add(Circle(radius=0.19 * K, fill_color=STEEL_DARK, fill_opacity=1, stroke_color=RIM, stroke_width=4)
              .move_to(q(*cam)))
        g.add(Circle(radius=0.085 * K, stroke_color=STEEL_HI, stroke_width=2).move_to(q(*cam)))
        g.add(Dot(q(*cam), radius=0.035, color=STEEL_HI))
    return g


def bolt(O, d, n, tail, tip, color, glow=False):
    """سهم نشاب كامل: نوك، ثلاث ريش، عود، ورأس معدني. كله على محور واحد."""
    q, poly, line = crossbow_kit(O, d, n)
    g = VGroup()
    if glow:
        g.add(line((tail, 0.09), (tip - 0.2, 0.09), color, 34, 0.14), line((tail, 0.09), (tip - 0.2, 0.09), color, 20, 0.2))
    for sgn in (1, -1):
        g.add(poly([(tail + 0.12, 0.09), (tail + 0.20, 0.09 + 0.25 * sgn), (tail + 0.58, 0.09 + 0.25 * sgn),
                    (tail + 0.80, 0.09)], color, IVORY_WHITE, 1.6))
    g.add(line((tail, 0.09), (tip - 0.42, 0.09), color, 10), line((tail, 0.105), (tip - 0.42, 0.105), IVORY_WHITE, 1.8, 0.7))
    g.add(line((tail + 0.14, 0.09), (tail + 0.74, 0.09), IVORY_WHITE, 3))
    g.add(line((tail - 0.04, 0.09), (tail + 0.08, 0.09), GOLD_BRIGHT, 14))
    g.add(poly([(tip, 0.09), (tip - 0.52, 0.33), (tip - 0.40, 0.09), (tip - 0.52, -0.15)], STEEL_HI, IVORY_WHITE, 1.8))
    g.add(line((tip - 0.40, 0.09), (tip - 0.05, 0.09), STEEL, 2.5))
    return g


def build_scalar_multiplication(scene, ltr, line1, line2, badge_text, line1_width, line2_width, badge_width=3.5):
    scene.camera.background_color = THUMB_BG
    O = np.array([2.95 if ltr else -2.85, -0.45, 0.0])     # الأصل = منتصف الوتر وهو مرتخي
    d = V / np.linalg.norm(V)
    n = np.array([-d[1], d[0], 0.0])
    q = crossbow_kit(O, d, n)[0]
    latch = -DRAW / K                                      # مكان الزناد: الشدة = |v|

    back = VGroup(
        vignette_bg(center=(2.5 if ltr else -2.5, -0.5, 0)),
        lattice(O, 0.68, E1, E2, STONE_AXIS, width=1.3, base=0.28, fade_rate=0.035, min_op=0.05),
        soft_glow(q(3.6, 0), 2.6, C_POS, layers=22, peak=0.18),
        soft_glow(q(latch, 0), 1.8, C_NEG, layers=18, peak=0.16),
        soft_glow(q(0, 0), 3.0, GOLD, layers=20, peak=0.14),
    )

    body, cams = crossbow(O, d, n)
    string = cams_and_string(O, d, n, cams, latch)
    loaded = bolt(O, d, n, latch, 1.95, COPPER_TERRA)      # مؤخرته على الوتر بالظبط
    flying = bolt(O, d, n, 2.45, 4.75, C_POS, glow=True)   # المنطلق على نفس المحور
    speed = VGroup(*[Line(q(a, y), q(b, y), color=C_POS, stroke_width=w, stroke_opacity=0.7)
                     for y, a, b, w in ((0.50, 2.55, 3.75, 3.5), (-0.34, 2.45, 3.60, 3.5),
                                        (0.76, 3.00, 3.85, 2), (-0.60, 2.95, 3.80, 2))])

    def tx(tex, size, col, pos):
        m = MathTex(tex, tex_template=mach_math_template, font_size=size, color=col)
        return m.set_stroke(THUMB_BG, width=13, background=True).move_to(pos)

    labels = VGroup(
        tx(r"2\mathbf{v}", 108, C_POS, q(3.55, -1.02)),
        tx(r"\mathbf{v}", 92, COPPER_TERRA, q(1.75, 0.95)),
        tx(r"-\mathbf{v}", 92, C_NEG, q(-1.55, 1.15)),
    )

    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    def mat(a, b, col):
        return MathTex(rf"\begin{{bmatrix}}{a}\\[3pt]{b}\end{{bmatrix}}", tex_template=mach_math_template,
                       font_size=74, color=col)

    mrow = VGroup(
        MathTex(r"c", tex_template=mach_math_template, font_size=86, color=TEAL), mat("v_1", "v_2", COPPER_TERRA),
        MathTex(r"=", tex_template=mach_math_template, font_size=74, color=IVORY_WHITE),
        mat("cv_1", "cv_2", IVORY_WHITE),
    ).arrange(RIGHT, buff=0.30)
    mrow.set_stroke(THUMB_BG, width=7, background=True)
    mrow.set_width(4.2)
    bottom = -(FRAME_TOP - MARGIN)
    top_y = title[2].get_bottom()[1] - 0.35
    if mrow.height > top_y - bottom:
        mrow.scale((top_y - bottom) / mrow.height)
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    mrow.align_to(np.array([edge, 0.0, 0.0]), LEFT if ltr else RIGHT)
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    mrow.align_to(np.array([edge, 0.0, 0.0]), LEFT if ltr else RIGHT)
    if not ltr:
        mrow.shift(LEFT * 0.6)    # لو عايزها تتوسطن تحت الخط البرتقالي بالظبط، أو عدّل الرقم (مثلاً 0.5 / 0.8)
    mrow.shift(UP * ((top_y + bottom) / 2 - mrow.get_center()[1]))
    mrow.shift(UP * ((top_y + bottom) / 2 - mrow.get_center()[1]))

    # ---- ضمان: الرسمة ما تدخلش على الكلام (بنقيس حدود العنوان والمعادلة الفعلية بعد ما يتبنوا)
    art = VGroup(body, string, loaded, speed, flying, labels)
    if ltr:
        x0, x1 = max(title.get_right()[0], mrow.get_right()[0]) + TEXT_GAP, FRAME_FX - 0.25
    else:
        x0, x1 = -FRAME_FX + 0.25, min(title.get_left()[0], mrow.get_left()[0]) - TEXT_GAP
    y0, y1 = -FRAME_TOP + 0.22, 2.80                       # القمة تحت اسم القناة
    k = min(1.0, (x1 - x0) / art.width, (y1 - y0) / art.height)
    pivot = art.get_center()
    w, h = art.width * k, art.height * k
    target = np.array([np.clip(pivot[0], x0 + w / 2, x1 - w / 2), np.clip(pivot[1], y0 + h / 2, y1 - h / 2), 0.0])
    for m in (art, *back[2:]):                             # التوهجات بتتحرك مع الرسمة
        m.scale(k, about_point=pivot).shift(target - pivot)

    # ترتيب العمق: الجسم، الوتر، السهم، ثم التسميات
    hero = [body, string, loaded, speed, flying, labels]
    for z, m in enumerate(hero):
        m.set_z_index(10 + z)
    scene.add(back, channel_frame().set_z_index(25), *hero, title.set_z_index(30), brand, mrow.set_z_index(30))