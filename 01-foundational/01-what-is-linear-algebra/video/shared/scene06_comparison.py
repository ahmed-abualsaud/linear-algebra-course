from manim import *
import numpy as np
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, STONE_AXIS
from channel.point import MachPoint
from common.geometry.arrows import MachArrow
from common.geometry.number_line import arrow_number_line
from common.mobjects.pace import set_pace
from common.mobjects.effects import wait_until, glow_dot
from common.mobjects.light_table import LightTable
from common.mobjects.concept import OBJ, OPS, arabic, math, bridge_layout


NAME, THING, OPER = 0, 1, 2


def fit(mob, width):
    return mob if mob.width <= width else mob.scale_to_fit_width(width)


def mini_line(center):
    line = arrow_number_line(-3, 3, length=1.65, font_size=15, color=STONE_AXIS)
    line.move_to(center)
    return line


def mini_graph(center):
    def axis(a, b):
        return MachArrow(a, b, color=STONE_AXIS, stroke_width=2, tip_length=0.11, double=True, shine=False)

    axes = VGroup(axis(center + LEFT * 1.05, center + RIGHT * 1.05),
                  axis(center + DOWN * 0.68, center + UP * 0.68))
    curve = ParametricFunction(
        lambda t: center + np.array([t, 0.62 * t**2 - 0.45, 0]),
        t_range=[-1.12, 1.12], color=OBJ, stroke_width=4,
    )
    return axes, curve


def play_scene06(scene, lang):
    say = lang.scene06
    t0 = scene.renderer.time
    table = LightTable(col_widths=[3.1, 4.3, 4.0], row_heights=[0.8, 1.7, 1.7, 1.7], top=2.1, rtl=lang.rtl)
    cell = table.center
    d = lang.d

    set_pace(scene, getattr(say, "pace", 1.0))     # لحد سؤال الجبر الخطي

    # ============ 1. الجدول بيترسم بالنور ============
    lines, dots = table.rows(0, 2)
    heads = VGroup(
        arabic(say.science, 28, STONE_AXIS).move_to(cell(0, NAME)),
        arabic(say.study, 30, OBJ).move_to(cell(0, THING)),
        arabic(say.operations, 30, OPS).move_to(cell(0, OPER)),
    )
    panel = table.panel(2)
    scene.play(panel.construct(run_time=1.5), table.draw(lines, dots, 1.5))
    scene.play(LaggedStart(*[FadeIn(h, shift=DOWN * 0.15) for h in heads], lag_ratio=0.3), run_time=0.8)

    # ============ 2. العلمين ============
    wait_until(scene, t0, say.T_NAMES)
    name_a = fit(arabic(say.arithmetic, 30), 2.8).move_to(cell(1, NAME))
    name_c = fit(arabic(say.calculus, 28), 2.8).move_to(cell(2, NAME))
    scene.play(LaggedStart(FadeIn(name_a, shift=LEFT * 0.3 * d), FadeIn(name_c, shift=LEFT * 0.3 * d), lag_ratio=0.5), run_time=1.2)

    wait_until(scene, t0, say.T_THINGS)
    numbers = fit(arabic(say.numbers, 34, OBJ), 1.3).move_to(cell(1, THING) + RIGHT * 1.22 * d)
    functions = fit(arabic(say.functions, 34, OBJ), 1.3).move_to(cell(2, THING) + RIGHT * 1.22 * d)
    scene.play(FadeIn(numbers, scale=0.7), run_time=0.7)
    scene.wait(0.7)
    scene.play(FadeIn(functions, scale=0.7), run_time=0.7)

    # ============ 3. التمثيل البصري ============
    wait_until(scene, t0, say.T_VISUAL)
    line = mini_line(cell(1, THING) + LEFT * 0.75 * d)
    scene.play(FadeIn(line, shift=UP * 0.1), run_time=0.8)
    walker = glow_dot(OBJ, 0.075).move_to(line.n2p(-2))
    scene.play(FadeIn(walker, scale=0.2), run_time=0.25)
    scene.play(walker.animate.move_to(line.n2p(2)), run_time=1.0)
    axes, curve = mini_graph(cell(2, THING) + LEFT * 0.75 * d)
    scene.play(FadeIn(axes), run_time=0.5)
    rider = glow_dot(OBJ, 0.075).move_to(curve.get_start())
    scene.play(Create(curve), MoveAlongPath(rider, curve), run_time=1.1, rate_func=linear)

    # ============ 4. العمليات ============
    wait_until(scene, t0, say.T_OPS)
    arithmetic = math(r"+\quad-\quad\times\quad\div", 46, OPS).move_to(cell(1, OPER))
    calculus = math(r"\dfrac{d}{dx}\qquad\displaystyle\int", 46, OPS).move_to(cell(2, OPER))
    scene.play(LaggedStart(*[FadeIn(s, scale=2) for s in arithmetic[0]], lag_ratio=0.5), run_time=1.6)
    scene.play(walker.animate.move_to(line.n2p(-1)), run_time=0.8)
    scene.wait(0.8)
    scene.play(Write(calculus), run_time=1.6)
    scene.play(FadeOut(walker, rider), run_time=0.4)

    # ============ 5. طيب والجبر الخطي؟ ============
    set_pace(scene)
    wait_until(scene, t0, say.T_ASK)
    sheet = VGroup(panel, lines, dots, heads, name_a, name_c, numbers, functions, line, axes, curve, arithmetic, calculus)
    lift = UP * 0.85
    branch = arabic(say.branch, 28, STONE_AXIS).move_to(heads[0])
    scene.play(sheet.animate.shift(lift), run_time=1.0)
    table.ys = table.ys + lift[1]
    branch.shift(lift)
    scene.play(Transform(heads[0], branch), run_time=0.6)

    more_lines, more_dots = table.rows(3, 3)
    scene.play(table.grow(panel, 3), table.draw(more_lines, more_dots, 1.0))
    name_l = fit(arabic(say.linear, 32), 2.8).set_color(GOLD_BRIGHT).move_to(cell(3, NAME))
    scene.play(FadeIn(name_l, shift=LEFT * 0.3 * d), run_time=0.7)

    guide = MachPoint(color=GOLD_LIGHT, radius=0.38).move_to([6.48 * d, cell(3, NAME)[1], 0])
    guide.name = "lg-guide"
    scene.play(FadeIn(guide, scale=0.1), run_time=0.4)
    scene.play(guide.express("think", 0.5))

    # ============ 6. النمط بينزل لحد الصف الفاضي ============
    wait_until(scene, t0, say.T_MAYBE)
    marks = []
    for col, color in ((THING, OBJ), (OPER, OPS)):
        beam = table.cells(col, 1, 3, color)
        drop = glow_dot(color, 0.09).move_to(cell(1, col) + UP * 0.8)
        mark = arabic(say.mark, 64, color).move_to(cell(3, col))
        scene.play(FadeIn(beam), FadeIn(drop), run_time=0.4)
        scene.play(drop.animate.move_to(cell(3, col)), run_time=0.9, rate_func=rate_functions.ease_in_quad)
        scene.play(FadeOut(drop, scale=3), FadeIn(mark, scale=0.2), run_time=0.6)
        marks.append((beam, mark))
    scene.play(guide.express("ask", 0.4))
    scene.play(guide.hop(height=0.45))

    # ============ 7. الصف الفاضي يبقى بداية المشهد السابع ============
    wait_until(scene, t0, say.T_END - 2.0)
    title, thing, actions, link = bridge_layout(say.linear, say.mark, d=d)
    (beam_t, mark_t), (beam_o, mark_o) = marks
    keep = [name_l, beam_t, mark_t, beam_o, mark_o, guide]
    rest = [m for m in (*sheet, more_lines, more_dots) if m not in keep]
    panel.stop_shimmer()
    scene.play(*[FadeOut(m) for m in rest], run_time=0.6)
    scene.remove(panel.light_group)
    scene.play(
        ReplacementTransform(name_l, title),
        ReplacementTransform(VGroup(beam_t, mark_t), thing),
        ReplacementTransform(VGroup(beam_o, mark_o), actions),
        guide.fly_to(DOWN * 2.6, arc=0.3),
        guide.express("neutral", 0.6),
        run_time=1.0,
    )
    scene.play(Create(link), run_time=0.4)