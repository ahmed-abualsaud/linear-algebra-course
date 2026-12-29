"""رسمة المتجه ومركّباته."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from channel.latex import mach_math_template
from ._base import *
from ._effects import soft_glow, glow_dot, stroked, layer
from ._grid import grid_point, unified_grid
from ._shapes import glow_arrow, _axis_arrow


def column_vector(font_size=62):
    """v = [v_x; v_y]: صف v_x بلون BRONZE وصف v_y بلون COPPER_TERRA (نفس ألوان المركّبتين في الرسمة)."""
    mat = MathTex(
        r"\vec{v} = \begin{bmatrix} v_x \\ v_y \end{bmatrix}",
        tex_template=mach_math_template, font_size=font_size, color=IVORY_WHITE,
    )
    glyphs = list(mat[0])
    tall = sorted([g for g in glyphs if g.height > 0.7 * mat.height], key=lambda g: g.get_center()[0])
    if len(tall) >= 2:
        left, right = tall[0], tall[-1]
        entries = [g for g in glyphs if g not in tall
                   and left.get_right()[0] < g.get_center()[0] < right.get_left()[0]]
        mid_y = mat.get_center()[1]
        for g in entries:
            g.set_color(BRONZE if g.get_center()[1] > mid_y else COPPER_TERRA)
        before = [g for g in glyphs if g.get_center()[0] < left.get_left()[0]]
        if before:
            eq = max(before, key=lambda g: g.get_center()[0])
            for g in before:
                if g is not eq:
                    g.set_color(GOLD_LIGHT)
    stroked(mat, width=10)
    mat.set_z_index(12)
    return mat


def vector_demo(origin=VECTOR_ORIGIN, steps=VECTOR_STEPS):
    """
    رسمة المتجه: شبكة معتدلة + محوران منتهيان بسهم وتدريج + المتجه البطل v + مركّبتاه
    + مستطيل المركّبات ومثلثها بـ TEAL + خط قياس المقدار |v| + الزاوية θ.
    ترجع: (grid, under, hero) — بالـ z-index جاهز (1 / 5 / 12).
    """
    O = np.asarray(origin, float)
    sx, sy = steps
    st = GRID_STEP
    tip = grid_point(sx, sy, origin=O)
    foot = grid_point(sx, 0, origin=O)
    corner = grid_point(0, sy, origin=O)

    grid = unified_grid(origin=O, show_axes=False)
    grid.set_z_index(1)

    # ---- المحاوران (منتهيان) + التدريج + الحرفان
    x_end = O + np.array([(sx + 0.7) * st, 0, 0])
    y_end = O + np.array([0, (sy + 1.7) * st, 0])
    axes = VGroup(
        _axis_arrow(O + np.array([-0.7, 0, 0]), x_end),
        _axis_arrow(O + np.array([0, -0.6, 0]), y_end),
    )
    tk = dict(color=GOLD_LIGHT, stroke_width=1.8, stroke_opacity=0.8)
    ticks = VGroup()
    for k in range(1, sx + 1):
        p = grid_point(k, 0, origin=O)
        ticks.add(Line(p + UP * 0.07, p + DOWN * 0.07, **tk))
    for k in range(1, sy + 2):
        p = grid_point(0, k, origin=O)
        ticks.add(Line(p + LEFT * 0.07, p + RIGHT * 0.07, **tk))
    x_lbl = MathTex(r"x", tex_template=mach_math_template, font_size=46, color=GOLD_LIGHT)
    x_lbl.next_to(x_end + LEFT * 0.25, DOWN, buff=0.14)
    y_lbl = MathTex(r"y", tex_template=mach_math_template, font_size=46, color=GOLD_LIGHT)
    y_lbl.next_to(y_end, RIGHT, buff=0.16)
    stroked(x_lbl, width=8)
    stroked(y_lbl, width=8)

    # ---- teal: هالة + مستطيل المركّبات + المثلث + الخطوط المنقطة
    glow = soft_glow((O + foot + tip) / 3, 3.0, TEAL, layers=18, peak=0.05)
    rect_fill = Polygon(O, foot, tip, corner, stroke_width=0, fill_color=TEAL, fill_opacity=0.07)
    tri_fill = Polygon(O, foot, tip, stroke_width=0, fill_color=TEAL, fill_opacity=0.22)
    dashed = DashedLine(tip, corner, dash_length=0.10, color=TEAL, stroke_width=2.4, stroke_opacity=0.9)
    corner_dot = Dot(corner, radius=0.07, color=TEAL_LIGHT)

    under = layer([glow, rect_fill, tri_fill, dashed, axes, ticks, x_lbl, y_lbl, corner_dot], 5)

    # ---- المركّبتان وعلامة الزاوية القائمة
    comp_x = Arrow(O, foot, buff=0, stroke_width=6, color=BRONZE, stroke_opacity=0.95,
                   max_tip_length_to_length_ratio=0.10)
    comp_y = Arrow(foot, tip, buff=0, stroke_width=6, color=COPPER_TERRA, stroke_opacity=0.95,
                   max_tip_length_to_length_ratio=0.12)
    s = 0.24
    right_angle = VGroup(
        Line(foot + LEFT * s, foot + LEFT * s + UP * s, color=GOLD_LIGHT, stroke_width=2.2, stroke_opacity=0.85),
        Line(foot + LEFT * s + UP * s, foot + UP * s, color=GOLD_LIGHT, stroke_width=2.2, stroke_opacity=0.85),
    )

    # ---- الزاوية θ
    ang = np.arctan2(tip[1] - O[1], tip[0] - O[0])
    arc = Arc(radius=1.15, start_angle=0, angle=ang, arc_center=O, color=COPPER_TERRA, stroke_width=3.4)
    theta = MathTex(r"\theta", tex_template=mach_math_template, font_size=46, color=COPPER_TERRA)
    theta.move_to(O + 1.65 * np.array([np.cos(ang / 2), np.sin(ang / 2), 0]))
    stroked(theta, width=8)

    # ---- خط قياس المقدار |v| (teal) موازي للمتجه فوقه وعلى شماله
    u = (tip - O) / np.linalg.norm(tip - O)
    n = np.array([-u[1], u[0], 0.0])
    a, b = O + n * 0.55, tip + n * 0.55
    cap = 0.12
    dkw = dict(color=TEAL_LIGHT, stroke_width=3.0, stroke_opacity=0.95)
    dim = VGroup(Line(a, b, **dkw), Line(a - n * cap, a + n * cap, **dkw), Line(b - n * cap, b + n * cap, **dkw))
    mag = MathTex(r"|\vec{v}|", tex_template=mach_math_template, font_size=56, color=TEAL_LIGHT)
    mag.move_to((a + b) / 2 + n * 0.50)

    # ---- التسميات
    vx = MathTex(r"v_x", tex_template=mach_math_template, font_size=58, color=BRONZE)
    vx.next_to((O + foot) / 2, DOWN, buff=0.16)
    vy = MathTex(r"v_y", tex_template=mach_math_template, font_size=58, color=COPPER_TERRA)
    vy.next_to((foot + tip) / 2, LEFT, buff=0.16)
    vv = MathTex(r"\vec{v}", tex_template=mach_math_template, font_size=96, color=GOLD_BRIGHT)
    vv.next_to(tip, RIGHT + UP * 0.10, buff=0.12)
    for m in (vx, vy, vv, mag):
        stroked(m, width=10)

    hero = layer([
        comp_x, comp_y, right_angle, arc, theta, dim,
        glow_arrow(O, tip, GOLD_BRIGHT, 12, GOLD),
        glow_dot(O, scale=1.2),
        vx, vy, vv, mag,
    ], 12)
    return grid, under, hero