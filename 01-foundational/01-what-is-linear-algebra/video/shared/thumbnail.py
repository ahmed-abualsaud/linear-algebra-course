"""
مشهد الحلقة 01 "عالم بيتحول": النقطة بتشد ركن المربع بحبل، فيتحوّل لمتوازي أضلاع.
المربع القديم متقطّع، ولقطات خافتة للحركة، والعنوان تحته المصفوفة.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_LIGHT, GOLD, IVORY_WHITE
from channel.latex import mach_math_template
from channel.point import MachPoint
from channel.brand.wordmark import brand_wordmark
from channel.thumbnails import (
    THUMB_BG, FRAME_FX, FRAME_TOP, MARGIN,
    title_block, soft_glow, channel_frame, pt, mach_arrow, faded_grid,
)

A = np.array([[1.5, 0.5], [0.3, 1.4]])       # المصفوفة اللي في الرسمة
UNIT = 1.95                                   # ضلع مربع الوحدة على الشاشة
LINE1_SCALE = 0.80                            # حجم السطر الأبيض ("ما هو" / "What is")

# ألوان خاصة بالرسمة دي (مكانها المناسب بعدين palette.py)
CREAM, B_COL, ROPE_DARK, INK = "#FFF1BE", "#E8834F", "#B8860B", "#24170A"
TEAL_EDGE, TEAL_FILL = "#9FFFF0", "#1F9E8C"


def _tag(tex, color, at, size=1.5):
    label = MathTex(tex, tex_template=mach_math_template, color=color).scale(size)
    return label.set_stroke(THUMB_BG, 12, background=True).move_to(at)


def _transform_art(ltr):
    """الرسمة: على الشمال في العربي وعلى اليمين في الإنجليزي."""
    O = pt(0.40, -2.8) if ltr else pt(-6.0, -2.8)

    def W(x, y):                              # العالم قبل التحويل
        return O + UNIT * pt(x, y)

    def T(x, y):                              # وبعده
        return W(*(A @ [x, y]))

    def side(m):                              # الشبكة ما تدخلش على العنوان
        return m[0] > -0.4 if ltr else m[0] < 0.4

    back = VGroup(
        faded_grid(O, pt(UNIT, 0), pt(0, UNIT), T(0.5, 0.5), 6.0, GOLD_LIGHT, 2.0, 0.50, side),
        faded_grid(O, T(1, 0) - O, T(0, 1) - O, T(0.5, 0.5), 6.0, TEAL_EDGE, 2.0, 0.75, side),
        soft_glow(T(0.55, 0.55), 3.3, TEAL_FILL, layers=26, peak=0.17),
        soft_glow(O, 2.0, GOLD, layers=20, peak=0.12),
        soft_glow(T(1, 1), 1.8, GOLD_LIGHT, layers=20, peak=0.11),
    )

    corners = ([0, 0], [1, 0], [1, 1], [0, 1])
    ghost = Polygon(*[W(*q) for q in corners]).set_fill(GOLD_LIGHT, 0.12).set_stroke(width=0)
    dashed = DashedVMobject(ghost.copy().set_fill(opacity=0).set_stroke(GOLD_LIGHT, 5), num_dashes=34)

    steps = VGroup()                          # المربع وهو في نص الطريق
    for t, op in ((0.33, 0.22), (0.66, 0.40)):
        M = np.eye(2) + t * (A - np.eye(2))
        step = Polygon(*[W(*(M @ q)) for q in corners])
        steps.add(step.set_fill(TEAL_FILL, 0.05).set_stroke(TEAL_EDGE, 3, op))

    body = Polygon(*[T(*q) for q in corners]).set_fill(TEAL_FILL, 0.45)
    shape = VGroup(body.copy().set_stroke(TEAL_EDGE, 22, 0.14), body.set_stroke(TEAL_EDGE, 7))

    basis = VGroup(
        mach_arrow(O, T(1, 0), CREAM), mach_arrow(O, T(0, 1), B_COL),
        soft_glow(O, 0.45, GOLD_LIGHT, layers=10, peak=0.35), Dot(O, 0.15, color=CREAM),
    )
    labels = VGroup(
        _tag(r"A\hat{\imath}", CREAM, T(1, 0) + pt(0.05, -0.62)),
        _tag(r"A\hat{\jmath}", B_COL, T(0, 1) + pt(-0.70, 0.12)),
        _tag("A", CREAM, T(0.56, 0.56), 2.8),
    )
    art = VGroup(back, ghost, dashed, steps, shape, basis, labels, _puller(T(1, 1), ltr))
    return art.set_z_index(10)


def _puller(corner, ltr):
    """النقطة وهي ساحبة الركن بحبل مشدود، مغمضة من المجهود."""
    way = pt(1.0, 0.74) / np.linalg.norm(pt(1.0, 0.74))
    n = pt(-way[1], way[0])
    P = corner + way * 2.05

    rope = VGroup(
        Line(corner, P).set_stroke(GOLD_LIGHT, 22, 0.16),
        Line(corner, P).set_stroke(CREAM, 8),
        *[Line(corner + way * d - n * 0.05 - way * 0.04, corner + way * d + n * 0.05 + way * 0.04)
          .set_stroke(ROPE_DARK, 4) for d in np.arange(0.28, 1.45, 0.14)],
    )
    knot = VGroup(Circle(0.17).set_stroke(CREAM, 8).set_fill(THUMB_BG, 1).move_to(corner),
                  Dot(corner, 0.07, color=IVORY_WHITE))

    point = MachPoint(color=GOLD_LIGHT, radius=0.56, alive=False).move_to(P)
    point.redraw()
    for part in (point.pool, point.eyes, point.glints):
        part.set_opacity(0)

    def stroke(a, b, width=10):
        line = Line(P + pt(*a), P + pt(*b)).set_stroke(INK, width)
        return line.set_cap_style(CapStyleType.ROUND)

    face = VGroup(stroke((0.04, -0.21), (0.22, -0.18), 8))       # بُق مشدود
    for cx, d in ((-0.08, 1), (0.34, -1)):                        # عينين  > <
        tip = (cx + d * 0.08, 0.08)
        face.add(stroke((cx - d * 0.08, 0.17), tip), stroke((cx - d * 0.08, -0.01), tip))

    top = P + (pt(-0.55, 0.78) if ltr else pt(0.62, 0.62))       # نقطة العرق
    sweat = VMobject().set_fill(TEAL_EDGE, 0.95).set_stroke(width=0)
    sweat.start_new_path(top)
    sweat.add_cubic_bezier_curve_to(top + pt(0.06, -0.14), top + pt(0.17, -0.20), top + pt(0.13, -0.31))
    sweat.add_cubic_bezier_curve_to(top + pt(0.07, -0.43), top + pt(-0.13, -0.40), top + pt(-0.11, -0.27))
    sweat.add_cubic_bezier_curve_to(top + pt(-0.09, -0.18), top + pt(-0.03, -0.10), top)

    return VGroup(rope, knot, point, face, sweat)


def _matrix():
    """A = [[a, b], [c, d]]: كل عمود بلون المتجه اللي رايح له."""
    mat = MathTex(r"A=\begin{bmatrix}a & b\\ c & d\end{bmatrix}",
                  tex_template=mach_math_template, color=IVORY_WHITE).scale(1.25)
    mat[0][0].set_color(GOLD_LIGHT)
    entries = sorted([g for g in mat[0][2:] if g.height < 0.5 * mat.height],
                     key=lambda g: g.get_center()[0])
    for i, glyph in enumerate(entries):
        glyph.set_color(CREAM if i < 2 else B_COL)
    return mat


def build_linear_algebra(scene, lang):
    say = lang.thumbnail
    ltr = not lang.rtl
    scene.camera.background_color = THUMB_BG

    title = title_block(
        say.line1, say.line2, say.badge,
        ltr=ltr, margin=MARGIN,
        line1_width=say.widths[0] * LINE1_SCALE, line2_width=say.widths[1], badge_width=say.widths[2],
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(0.98, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))

    matrix = _matrix()
    bottom = -(FRAME_TOP - MARGIN)
    top = title[2].get_bottom()[1] - 0.35
    matrix.scale(min(1.0, (top - bottom) / matrix.height))
    matrix.move_to(pt(title[2].get_center()[0], (top + bottom) / 2))

    brand = brand_wordmark(UR if ltr else UL, FRAME_FX, FRAME_TOP, MARGIN)

    scene.add(_transform_art(ltr), channel_frame().set_z_index(25),
              title.set_z_index(30), matrix.set_z_index(30))
    scene.add(brand)