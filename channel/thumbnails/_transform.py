"""رسمة التحويل الخطي والمصفوفة."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)
from channel.latex import mach_math_template
from ._base import *
from ._effects import glow_dot, stroked, layer
from ._grid import grid_point, unified_grid
from ._shapes import glow_arrow, _axis_arrow


def matrix_A(font_size=62):
    """A = [[a, b], [c, d]] بتلوين الأعمدة: العمود الأول BRONZE والثاني COPPER_TERRA."""
    mat = MathTex(
        r"A = \begin{bmatrix} a & b \\ c & d \end{bmatrix}",
        tex_template=mach_math_template, font_size=font_size, color=IVORY_WHITE,
    )
    mat[0][0].set_color(GOLD_LIGHT)
    if len(mat[0]) == 8:
        mat[0][3].set_color(BRONZE)
        mat[0][5].set_color(BRONZE)
        mat[0][4].set_color(COPPER_TERRA)
        mat[0][6].set_color(COPPER_TERRA)
    else:
        entries = [g for g in mat[0][2:] if g.height < 0.45 * mat.height]
        mid_x = np.mean([g.get_center()[0] for g in entries])
        for g in entries:
            g.set_color(BRONZE if g.get_center()[0] < mid_x else COPPER_TERRA)
    stroked(mat, width=10)
    mat.set_z_index(12)
    return mat


def place_matrix_under(mat, title, ltr=False, gap=0.80):
    """يحط المصفوفة تحت الخط التحتي للعنوان: متمركزة (RTL) أو محاذية لليسار (LTR)."""
    mat.next_to(title[2], DOWN, buff=gap)
    if ltr:
        mat.set_x(title[1].get_left()[0] + mat.width / 2 + 0.3)
    else:
        mat.set_x(title[2].get_center()[0] - 0.1)
    return mat


def transform_demo(origin=GRID_ORIGIN, side="left", e1=BASIS_E1, e2=BASIS_E2, unit=BASIS_UNIT,
                   tilted_box=None):
    """
    رسمة تحويل الإحداثيات: الشبكة المعتدلة + î/ĵ على محاورها + المربع الأصلي (COPPER_TERRA)
    + الشبكة المائلة (TEAL) + متوازي الأضلاع المظلل عليه det(A).
    side: "left" أو "right" = الجهة اللي الرسمة فيها من الشاشة (تحدد حدود الشبكة المائلة).
    ترجع: (grid, tilted_grid, det_visual, hero) — بالـ z-index جاهز (1 / 3 / 6 / 12).
    """
    O = np.asarray(origin, float)
    e1 = np.asarray(e1, float)
    e2 = np.asarray(e2, float)
    P_orig = lambda i, j: grid_point(i, j, origin=O)
    P_tilt = lambda i, j: grid_point(i, j, origin=O, e1=e1 * unit, e2=e2 * unit)

    box = tilted_box or GRID_BOX  # الشبكة المائلة تتمدد على الشاشة كلها زي المعتدلة

    # المحوران بسهم في كل طرف ومتماثلان حوالين الأصل (مش خط كامل لآخر الشاشة)
    hx = 2.7
    grid = unified_grid(origin=O, show_axes=False)
    grid.add(
        _axis_arrow(O + np.array([-hx, 0, 0]), O + np.array([hx, 0, 0])),
        _axis_arrow(O + np.array([0, -1.85, 0]), O + np.array([0, 4.1, 0])),
    )
    grid.set_z_index(1)

    tilted_grid = unified_grid(
        origin=O, e1=e1 * unit, e2=e2 * unit, box=box, show_axes=False,
        color=TEAL, line_opacity=0.34,
    )
    # محورا الشبكة المائلة: مقطعان أوضح وقصيران (مش خطين كاملين) عشان ما يقطعوش العنوان والمصفوفة
    for v in (e1 * unit, e2 * unit):
        a = np.array([*(O[:2] - 0.45 * v), 0.0])
        b = np.array([*(O[:2] + 1.70 * v), 0.0])
        tilted_grid.add(Line(a, b, color=TEAL, stroke_width=2.2, stroke_opacity=0.85))
    tilted_grid.set_z_index(3)

    orig_box = Polygon(
        P_orig(0, 0), P_orig(unit, 0), P_orig(unit, unit), P_orig(0, unit),
        stroke_color=COPPER_TERRA, stroke_width=2.8, stroke_opacity=0.95,
        fill_color=COPPER_TERRA, fill_opacity=0.10,
    )
    cell = [P_tilt(0, 0), P_tilt(1, 0), P_tilt(1, 1), P_tilt(0, 1)]
    cell_bg = Polygon(*cell, stroke_width=0, fill_color=TEAL, fill_opacity=0.26)
    cell_border = Polygon(*cell, stroke_color=TEAL, stroke_width=3.2, stroke_opacity=1.0)

    det_tag = MathTex(r"\det(A)", tex_template=mach_math_template, font_size=40, color=GOLD_BRIGHT)
    det_tag.move_to((cell[0] + cell[2]) / 2 + np.array([0.30, -0.05, 0]))  # يمين محور ĵ مش لازق فيه
    stroked(det_tag, width=10)
    det_visual = VGroup(orig_box, cell_bg, cell_border, det_tag)
    det_visual.set_z_index(6)

    i_tip, j_tip = P_orig(unit, 0), P_orig(0, unit)
    i_hat = MathTex(r"\hat{\imath}", tex_template=mach_math_template, font_size=84, color=GOLD_BRIGHT)
    j_hat = MathTex(r"\hat{\jmath}", tex_template=mach_math_template, font_size=84, color=COPPER_TERRA)
    i_hat.next_to(i_tip, DOWN, buff=0.14)
    j_hat.next_to(j_tip, LEFT, buff=0.16)
    stroked(i_hat, width=12)
    stroked(j_hat, width=12)

    hero = layer([
        glow_arrow(O, i_tip, GOLD_BRIGHT, 11),
        glow_arrow(O, j_tip, COPPER_TERRA, 11),
        glow_dot(O, scale=1.20),
        i_hat, j_hat,
    ], 12)
    return grid, tilted_grid, det_visual, hero