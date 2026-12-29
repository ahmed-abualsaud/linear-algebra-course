"""
مشهد الحلقة 04 "عالمين ومتجه واحد": v هو الخط الفاصل.
ناحية بشبكة الأساس e (سلم 3e1 ثم 5e2)، والناحية التانية بشبكة الأساس f المايلة (1f2 ثم 4f1)، ونفس البداية والنهاية.
الاستخدام: build_basis_change بنفس البارامترات، بس الـ import من channel.thumbnails_split.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, TEAL, COPPER_TERRA, IVORY_WHITE
from channel.latex import mach_math_template
from channel.thumbnails import *

F2_COL = "#A8EDE3"
U = 0.90
PX0, PX1, PY0, PY1 = -6.40, 0.30, -3.38, 2.78          # إطار اللوحة (بيتحجّم بعدين حسب الكلام)
TEXT_GAP = 0.45
LABEL_GAP = 0.22                                       # نفس المسافة بين أي رمز والسهم بتاعه
HEAD_HALF = 0.16                                       # نص عرض رأس سهم السلم


def clip_convex(p, q, poly):
    """قص خط p→q داخل مضلع محدب رؤوسه عكس عقارب الساعة."""
    t0, t1, d = 0.0, 1.0, q - p
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        e = b - a
        n = np.array([-e[1], e[0], 0.0])                # ناحية جوه
        den, num = np.dot(n, d), np.dot(n, p - a)
        if abs(den) < 1e-9:
            if num < 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 >= t1:
            return None
    return p + t0 * d, p + t1 * d


def world_grid(O, a, b, poly, color):
    g = VGroup()
    for fam, step in ((a, b), (b, a)):
        for k in range(-16, 17):
            c = O + U * k * step
            seg = clip_convex(c - 30 * fam, c + 30 * fam, poly)
            if seg is not None:
                g.add(Line(*seg, color=color, stroke_width=3.2 if k == 0 else 1.8,
                           stroke_opacity=0.75 if k == 0 else 0.34))
    return g


def faded_grid(O, a, b, center, radius, color, width, base, side=None):
    """شبكة من غير حدود: بتدوب بالتدريج كل ما تبعد عن مركز الرسمة. side(p) بتقص ناحية معينة."""
    g = VGroup()
    for fam, step in ((a, b), (b, a)):
        d = fam / np.linalg.norm(fam)
        for k in range(-16, 17):
            c = O + k * step
            mid = c + d * np.dot(center - c, d)
            for i in range(-24, 24):
                p, q = mid + d * i * 0.30, mid + d * (i + 1) * 0.30
                m = (p + q) / 2
                if abs(m[0]) > 6.7 or abs(m[1]) > 3.62 or (side is not None and not side(m)):
                    continue
                op = base * max(0.0, 1 - np.linalg.norm(m - center) / radius) ** 1.2
                if op > 0.015:
                    g.add(Line(p, q, color=color, stroke_width=width, stroke_opacity=op))
    return g


def build_basis_change(scene, ltr, line1, line2, badge_text, line1_width, line2_width, badge_width=3.5):
    scene.camera.background_color = THUMB_BG
    pt = lambda x, y: np.array([x, y, 0.0])
    O = pt(-4.40, -2.55)
    P = lambda x, y: O + U * pt(x, y)
    tip = P(3, 5)
    d = (tip - O) / np.linalg.norm(tip - O)
    bottom_pt = O + d * ((PY0 - O[1]) / d[1])            # امتداد v لحد حافتي اللوحة
    top_pt = O + d * ((PY1 - O[1]) / d[1])

    seam = VGroup(*[Line(O - d * 0.55, tip + d * 0.55, color=col, stroke_width=w, stroke_opacity=op)
                    for col, w, op in ((GOLD_BRIGHT, 34, 0.10), (GOLD_BRIGHT, 16, 0.22), ("#FFF6D5", 3, 0.9))])

    def steps(start, step, n, color):
        g = VGroup()
        for i in range(n):
            a, b = start + i * step, start + (i + 1) * step
            g.add(Arrow(a, b, buff=0, color=color, stroke_width=11, max_tip_length_to_length_ratio=0.30,
                        max_stroke_width_to_length_ratio=20))
        return g

    stairs = VGroup(
        steps(P(0, 0), U * pt(1, 0), 3, GOLD),
        steps(P(3, 0), U * pt(0, 1), 5, COPPER_TERRA),
        steps(P(0, 0), U * pt(-1, 1), 1, F2_COL),        # f2 الأول عشان السلم يفضل في عالمه
        steps(P(-1, 1), U * pt(1, 1), 4, TEAL),
    )
    hero = VGroup(glow_arrow(O, tip, GOLD_BRIGHT, 17, GOLD, tip_ratio=0.11), glow_dot(O, 1.4), glow_dot(tip, 1.5))

    def tx(tex, size, col, pos):
        m = MathTex(tex, tex_template=mach_math_template, font_size=size, color=col)
        return m.set_stroke(THUMB_BG, width=12, background=True).move_to(pos)

    labels = VGroup(
        tx(r"3\,\mathbf{e}_1", 66, GOLD, ORIGIN),
        tx(r"5\,\mathbf{e}_2", 66, COPPER_TERRA, ORIGIN),
        tx(r"1\,\mathbf{f}_2", 60, F2_COL, ORIGIN),
        tx(r"4\,\mathbf{f}_1", 66, "#5FD6CB", ORIGIN),
        tx(r"\mathbf{v}", 120, GOLD_BRIGHT, ORIGIN),
    )

    def keep_clear(label, anchor, way, half_width):
        """يزق الرمز من anchor في اتجاه way لحد ما أقرب نقطة في حروفه تبعد LABEL_GAP عن حافة السهم."""
        way = way / np.linalg.norm(way)
        points = label.get_all_points()
        reach = np.max((label.get_center() - points) @ way)      # بُعد أقرب حرف عن مركز الرمز
        label.move_to(anchor + way * (half_width + LABEL_GAP + reach))

    keep_clear(labels[0], P(1.5, 0), pt(0, -1), HEAD_HALF)        # تحت 3e1
    keep_clear(labels[1], P(3, 2.5), pt(1, 0), HEAD_HALF)         # يمين 5e2
    keep_clear(labels[2], P(-0.5, 0.5), pt(-1, -1), HEAD_HALF)    # تحت وشمال 1f2
    keep_clear(labels[3], P(1, 3), pt(-1, 1), HEAD_HALF)          # فوق وشمال 4f1
    keep_clear(labels[4], tip, pt(1, 0), 0.20)                    # يمين راس v

    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    def basis_mat(a, b, letter, col):
        m = MathTex(rf"\begin{{bmatrix}}{a}\\[3pt]{b}\end{{bmatrix}}", tex_template=mach_math_template,
                    font_size=74, color=col)
        t = MathTex(rf"\mathbf{{{letter}}}", tex_template=mach_math_template, font_size=66, color=col)
        t.next_to(m, RIGHT, buff=0.06).align_to(m, DOWN)
        return VGroup(m, t)

    eq = MathTex("=", tex_template=mach_math_template, font_size=80, color=IVORY_WHITE)
    mrow = VGroup(basis_mat(3, 5, "e", GOLD_LIGHT), eq, basis_mat(4, 1, "f", "#5FD6CB")).arrange(RIGHT, buff=0.34)
    mrow.set_stroke(THUMB_BG, width=7, background=True).set_width(3.9)
    bottom = -(FRAME_TOP - MARGIN)
    top_y = title[2].get_bottom()[1] - 0.35
    if mrow.height > top_y - bottom:
        mrow.scale((top_y - bottom) / mrow.height)
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    mrow.align_to(np.array([edge, 0.0, 0.0]), LEFT if ltr else RIGHT)
    mrow.shift(UP * ((top_y + bottom) / 2 - mrow.get_center()[1]))

    # ---- ضمان: اللوحة ما تدخلش على الكلام ولا على اسم القناة
    art = VGroup(seam, stairs, hero, labels)
    if ltr:
        x0, x1 = max(title.get_right()[0], mrow.get_right()[0]) + TEXT_GAP, FRAME_FX - 0.20
    else:
        x0, x1 = -FRAME_FX + 0.20, min(title.get_left()[0], mrow.get_left()[0]) - TEXT_GAP
    y0, y1 = -FRAME_TOP + 0.18, brand[1].get_bottom()[1] - 0.16
    k = min(1.12, (x1 - x0) / art.width, (y1 - y0) / art.height)
    pivot = art.get_center()
    target = pt((x0 + x1) / 2, (y0 + y1) / 2)
    art.scale(k, about_point=pivot).shift(target - pivot)

    # ---- الشبكتان بيتبنوا بعد تحجيم الرسمة: e على يمين v و f على شماله
    o2, t2 = hero[1].get_center(), hero[2].get_center()
    u2 = (t2[1] - o2[1]) / 5
    cross = lambda m: (t2 - o2)[0] * (m - o2)[1] - (t2 - o2)[1] * (m - o2)[0]
    mid = (o2 + t2) / 2
    worlds = VGroup(
        faded_grid(o2, pt(u2, 0), pt(0, u2), mid, 6.2, GOLD_LIGHT, 1.8, 0.60, side=lambda m: cross(m) < 0),
        faded_grid(o2, pt(u2, u2) * 0.707, pt(-u2, u2) * 0.707, mid, 6.2, "#5FD6CB", 1.8, 0.66,
                   side=lambda m: cross(m) >= 0),
        soft_glow(o2 + u2 * pt(2.8, 1.2), 2.4, GOLD, layers=20, peak=0.13),
        soft_glow(o2 + u2 * pt(-0.6, 3.4), 2.4, TEAL, layers=20, peak=0.14),
    )

    for z, m in enumerate((worlds, seam, stairs, hero, labels)):
        m.set_z_index(10 + z)
    back = vignette_bg(center=(2.5 if ltr else -2.5, -0.5, 0))
    scene.add(back, channel_frame().set_z_index(25), worlds, seam, stairs, hero, labels,
              title.set_z_index(30), brand, mrow.set_z_index(30))