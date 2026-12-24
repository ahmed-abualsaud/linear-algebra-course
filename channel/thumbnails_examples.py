"""
مشهد "أمثلة على جمع وضرب المتجهات + اختبار القواعد العشر" (الحلقة 07).
الفكرة: "أسطرلاب القواعد العشر": حلقة ذهبية محفورة عليها عشر جواهر، تسعة منورين وواحدة حمرا
شرخت الحلقة. في القلب h = 2u + w وخلفها مكعب رباعي الأبعاد باهت، وتحت العنوان لوحة 25v ≠ 13v.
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

U_VEC = np.array([2.0, 1.0])
W_VEC = np.array([-1.0, 2.0])
TWO_U = 2 * U_VEC                       # [4, 2]
H_VEC = TWO_U + W_VEC                   # [3, 4]

C_U, C_W, C_H = COPPER_TERRA, TEAL, GOLD_BRIGHT
C_FAIL = "#FF5A4A"

# ترتيب الحلقتين 05 و06: ‏1-5 للجمع، 6-10 للضرب. "القدرة على التقسيم" هي رقم 9.
BROKEN_RULE = 9

R = 2.66                                  # نصف قطر حلقة الجواهر
GOLD_DEEP, GOLD_HI = "#6E4A17", "#FFF1BE"


def polar(c, r, a):
    return c + r * np.array([np.cos(a), np.sin(a), 0.0])


def metal(mob, width, opacity=1.0):
    """خط بلمعة دهبي معدني."""
    mob.set_stroke(color=[GOLD_DEEP, GOLD_HI, GOLD, GOLD_DEEP, GOLD_LIGHT], width=width, opacity=opacity)
    return mob.set_sheen_direction(UR)


# ---------------- الخلفية: أشعة ضوء + غبار دهبي ----------------
def light_rays(c, n=36):
    g = VGroup()
    for k in range(n):
        a = TAU * k / n + 0.04
        half = 0.035 if k % 2 == 0 else 0.018
        for length, op in ((5.0, 0.028), (7.5, 0.018), (10.5, 0.010)):
            g.add(Polygon(c, polar(c, length, a - half), polar(c, length, a + half),
                          stroke_width=0, fill_color=GOLD, fill_opacity=op))
    return g


def gold_dust(n=170, seed=7):
    rng = np.random.default_rng(seed)
    return VGroup(*[
        Dot([rng.uniform(-6.7, 6.7), rng.uniform(-3.65, 3.65), 0], radius=rng.uniform(0.006, 0.022),
            color=GOLD_HI).set_opacity(rng.uniform(0.10, 0.55))
        for _ in range(n)])


# ---------------- الأسطرلاب ----------------
def astrolabe(c, broken_angle):
    g = VGroup()
    g.add(Circle(radius=R - 0.30, stroke_width=0, fill_color="#0B0804", fill_opacity=0.93).move_to(c))
    for r, w, op in ((R + 0.36, 2.0, 0.8), (R + 0.27, 5.0, 1.0), (R - 0.30, 6.0, 1.0), (R - 0.40, 1.6, 0.7)):
        g.add(metal(Circle(radius=r).move_to(c), w, op))
    for k in range(120):                                   # تدريج محفور
        a = TAU * k / 120
        long = k % 5 == 0
        g.add(Line(polar(c, R + 0.36, a), polar(c, R + (0.50 if long else 0.43), a),
                   color=GOLD_LIGHT if long else GOLD, stroke_width=2.4 if long else 1.2,
                   stroke_opacity=0.85 if long else 0.5))
    # المسار بين الجواهر، مقطوع عند القاعدة المكسورة
    gap = 25 * DEGREES
    g.add(metal(Arc(radius=R, start_angle=broken_angle + gap, angle=TAU - 2 * gap, arc_center=c), 3.0, 0.9))
    return g


def tesseract(c, size):
    """إسقاط مكعب رباعي الأبعاد: مكعبين جوه بعض (إشارة لمثال الـ 4D)."""
    def cube(k):
        d = np.array([0.34, 0.26, 0.0]) * k
        sq = [np.array([x, y, 0.0]) * k for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return [c + p - d / 2 for p in sq] + [c + p + d / 2 for p in sq]
    out, inn = cube(size), cube(size * 0.5)
    g = VGroup()
    for pts in (out, inn):
        for i in range(4):
            for a, b in ((i, (i + 1) % 4), (i + 4, (i + 1) % 4 + 4), (i, i + 4)):
                g.add(Line(pts[a], pts[b], color=TEAL, stroke_width=1.8, stroke_opacity=0.34))
    for a, b in zip(out, inn):
        g.add(Line(a, b, color=TEAL, stroke_width=1.2, stroke_opacity=0.24))
        g.add(Dot(a, radius=0.035, color=TEAL).set_opacity(0.6))
    return g


def gem(c, i):
    broken = i == BROKEN_RULE
    r = 0.43 if broken else 0.31
    base = C_FAIL if broken else (GOLD if i <= 5 else TEAL)
    g = VGroup(soft_glow(c, r * (2.9 if broken else 1.9), base, layers=14, peak=0.20 if broken else 0.09))
    g.add(Circle(radius=r, stroke_width=0, fill_color="#0D0906", fill_opacity=1).move_to(c))
    for k in range(9):                                     # لمعة الجوهرة: دوائر بتفتح ناحية فوق-شمال
        t = k / 8
        g.add(Circle(radius=r * (0.86 - 0.66 * t), stroke_width=0,
                     fill_color=interpolate_color(ManimColor(base), ManimColor("#FFFFFF"), 0.55 * t),
                     fill_opacity=0.30).move_to(c + np.array([-1, 1, 0]) * r * 0.20 * t))
    if broken:
        g.add(Circle(radius=r, color=C_FAIL, stroke_width=7).move_to(c))
        g.add(Circle(radius=r + 0.09, color=C_FAIL, stroke_width=1.6, stroke_opacity=0.7).move_to(c))
        for d in (UR, UL):
            g.add(Line(c - d * 0.14, c + d * 0.14, color=IVORY_WHITE, stroke_width=11))
    else:
        g.add(metal(Circle(radius=r).move_to(c), 5.0))
        num = MathTex(str(i), tex_template=mach_math_template, font_size=38, color=IVORY_WHITE)
        g.add(stroked(num, 7).move_to(c))
    return g


def cracks(c, angle, seed=3):
    """شرخ متوهج من الجوهرة المكسورة + شظايا طايرة."""
    rng = np.random.default_rng(seed)
    hub = polar(c, R, angle)
    g = VGroup()

    def bolt(r_end, a_end, width):
        end = polar(c, r_end, a_end)
        d = end - hub
        n = np.array([-d[1], d[0], 0.0]) / np.linalg.norm(d)
        pts = [hub] + [hub + d * t + n * rng.uniform(-0.14, 0.14) for t in (0.25, 0.5, 0.75)] + [end]
        path = VMobject().set_points_as_corners(pts)
        for w, op in ((width * 3.5, 0.14), (width, 1.0)):
            g.add(path.copy().set_stroke(C_FAIL, width=w, opacity=op))

    bolt(R - 0.92, angle - 0.10, 3.6)
    bolt(R - 0.45, angle + 0.40, 2.6)
    bolt(R - 0.45, angle - 0.42, 2.6)
    bolt(R + 0.55, angle + 0.14, 2.6)
    for _ in range(16):
        p = hub + np.array([*rng.uniform(-0.85, 0.85, 2), 0.0])
        if np.linalg.norm(p - hub) < 0.52:
            continue
        shard = Triangle(stroke_width=0, fill_color=C_FAIL, fill_opacity=rng.uniform(0.5, 0.95))
        g.add(shard.scale(rng.uniform(0.03, 0.075)).rotate(rng.uniform(0, TAU)).move_to(p))
    return g


def plaque(width, height):
    """لوحة بإطار دهبي مزدوج ومعينات في الأركان."""
    g = VGroup(Rectangle(width=width, height=height, stroke_width=0, fill_color="#120C06", fill_opacity=0.94))
    g.add(metal(Rectangle(width=width, height=height), 4.0))
    g.add(metal(Rectangle(width=width - 0.18, height=height - 0.18), 1.4, 0.8))
    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        d = Square(0.15, stroke_width=0, fill_color=GOLD_HI, fill_opacity=1).rotate(PI / 4)
        g.add(d.move_to([sx * width / 2, sy * height / 2, 0]))
    return g


# ---------------- المشهد ----------------
def build_vector_examples_rules(scene, ltr, line1, line2, badge_text, line1_width, line2_width,
                                badge_width=3.5):
    scene.camera.background_color = THUMB_BG
    bottom = -(FRAME_TOP - MARGIN)
    C = np.array([3.30 if ltr else -3.30, -0.40, 0.0])
    step = -36 * DEGREES if ltr else 36 * DEGREES          # الترقيم في اتجاه القراءة
    start = 90 * DEGREES + step / 2
    angle = lambda i: start + step * (i - 1)

    back = VGroup(light_rays(C), soft_glow(C, 4.6, GOLD, layers=24, peak=0.14), gold_dust())
    ring = astrolabe(C, angle(BROKEN_RULE))
    cube = tesseract(C, 1.62)

    # ---- القلب: u ثم 2u ثم w ثم h
    U = 0.66
    O = C - np.array([2.0, 2.0, 0.0]) * U
    P = lambda v: O + U * np.array([v[0], v[1], 0.0])
    heart = VGroup(
        soft_glow(P(H_VEC), 1.5, GOLD_BRIGHT, layers=18, peak=0.28),
        glow_arrow(O, P(TWO_U), C_U, 9, C_U, tip_ratio=0.12),
        glow_arrow(P(TWO_U), P(H_VEC), C_W, 9, C_W, tip_ratio=0.17),
        glow_arrow(O, P(H_VEC), C_H, 15, GOLD, tip_ratio=0.13),
        glow_dot(O, 1.2), Dot(P(TWO_U), radius=0.07, color=IVORY_WHITE), glow_dot(P(H_VEC), 1.3),
    )

    def tx(tex, size, col, pos):
        return stroked(MathTex(tex, tex_template=mach_math_template, font_size=size, color=col), 11).move_to(pos)

    labels = VGroup(
        tx(r"2\mathbf{u}", 68, C_U, P(TWO_U * 0.62) + np.array([0.20, -0.36, 0])),
        tx(r"\mathbf{w}", 72, C_W, P((TWO_U + H_VEC) / 2) + np.array([0.36, 0.12, 0])),
        tx(r"2\mathbf{u}+\mathbf{w}", 58, GOLD_HI, P(H_VEC * 0.55) + np.array([-0.78, 0.30, 0])),
    )

    gems = VGroup(*[gem(polar(C, R, angle(i)), i) for i in range(1, 11) if i != BROKEN_RULE])
    broken = VGroup(cracks(C, angle(BROKEN_RULE)), gem(polar(C, R, angle(BROKEN_RULE)), BROKEN_RULE))
    hero = layer([ring, cube, heart, labels, gems, broken], 12)

    # ---- العنوان
    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    # ---- لوحة الفخ
    law = MathTex(r"c \odot \mathbf{v} = c^{2}\,\mathbf{v}", tex_template=mach_math_template,
                  font_size=50, color=GOLD_LIGHT)
    clash = MathTex(r"25\mathbf{v}", r"\neq", r"13\mathbf{v}", tex_template=mach_math_template,
                    font_size=108, color=GOLD_HI)
    clash[1].set_color(C_FAIL)
    stroked(law, 6)
    stroked(clash, 8)
    clash[1].set_stroke(width=0, background=True)
    words = VGroup(law, clash).arrange(DOWN, buff=0.26).set_width(4.2)
    top_y = title[2].get_bottom()[1] - 0.28
    h = min(words.height + 0.55, top_y - bottom)
    board = plaque(5.3, h)
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    board[0].move_to(ORIGIN)
    trap = VGroup(board, words)
    trap.shift(np.array([edge + (2.65 if ltr else -2.65), (top_y + bottom) / 2, 0.0]))
    trap.set_z_index(30)

    scene.add(back, channel_frame().set_z_index(25), hero, title, brand, trap)