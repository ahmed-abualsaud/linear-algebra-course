from manim import *
import numpy as np
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, STONE_AXIS
from channel.point import MachPoint
from common.geometry.arrows import MachArrow
from common.mobjects.pace import set_pace
from common.mobjects.effects import wait_until, glow_dot
from common.mobjects.concept import OBJ, OPS, obj, ops, arabic, math, show_concept


A, B = -2.5, 2.5


def f(x):
    return 1 + 0.7 * np.sin(1.5 * x)


def slope(x):
    return 1.05 * np.cos(1.5 * x)


def total(x):
    """المساحة المتراكمة من A لحد x."""
    return (x - A) - (0.7 / 1.5) * (np.cos(1.5 * x) - np.cos(1.5 * A))


class Panel:
    """محورين برأس من الناحيتين، و at(x, y) بترجع الموضع على الشاشة."""

    def __init__(self, center_x, bottom=-0.5, top=2.1):
        self.o = RIGHT * center_x + DOWN * 1.35
        style = dict(color=STONE_AXIS, stroke_width=2.2, tip_length=0.17, double=True, shine=False)
        self.axes = VGroup(
            MachArrow(self.at(A - 0.3, 0), self.at(B + 0.3, 0), **style),
            MachArrow(self.at(0, bottom), self.at(0, top), **style),
        )

    def at(self, x, y):
        return self.o + RIGHT * x + UP * y

    def plot(self, func, color, end=B, scale=1.0):
        return ParametricFunction(
            lambda x: self.at(x, scale * func(x)),
            t_range=[A, max(end, A + 0.02), 0.02], color=color, stroke_width=4.5,
        )


def caption(panel, markup):
    return arabic(markup, 28).move_to(RIGHT * panel.o[0] + DOWN * 3.15)


def operator(symbol, name):
    """سهم العملية من الدالة (يمين) للنتيجة (شمال)."""
    arrow = MachArrow(RIGHT * 0.75 + DOWN * 0.6, LEFT * 0.75 + DOWN * 0.6,
                      color=OPS, stroke_width=4)
    return VGroup(
        arrow,
        math(symbol, 40, OPS).next_to(arrow, UP, buff=0.2),
        arabic(name, 26, OPS).next_to(arrow, DOWN, buff=0.25),
    )


def play_scene04(scene, lang):
    say = lang.scene04
    t0 = scene.renderer.time
    existing = list(scene.mobjects)

    question = arabic(say.question, 34).to_edge(UP, buff=0.4)
    student = MachPoint(color=GOLD_LIGHT, radius=0.3).move_to(LEFT * 6.25 + UP * 3.0)
    scene.play(FadeIn(student, scale=0.2), run_time=0.4)
    scene.play(student.express("think", 0.4))
    lang.reveal(scene, question, run_time=1.2)
    set_pace(scene, getattr(say, "pace", 1.0))

    # ============ 1. الشيء: الدوال ============
    wait_until(scene, t0, say.T_OBJ)
    first = arabic(say.first, 38).move_to(UP * 2.15)
    scene.play(student.express("neutral", 0.3))
    lang.reveal(scene, first, run_time=1.1)

    # كذا شكل من الدوال، وبعدين نختار واحدة
    samples = VGroup(*[
        ParametricFunction(lambda x, g=g: RIGHT * x + UP * g(x), t_range=[-1.5, 1.5], color=OBJ, stroke_width=4)
        .move_to(RIGHT * pos + DOWN * 0.8)
        for g, pos in (
            (lambda x: 0.55 * x**2, -4.3),
            (lambda x: 0.45 * x**3 - 0.6 * x, 0.0),
            (lambda x: 0.7 * np.sin(1.5 * x), 4.3),
        )
    ])
    scene.play(LaggedStart(*[Create(c) for c in samples], lag_ratio=0.35), run_time=1.4)

    right, left = Panel(3.7), Panel(-3.7, bottom=-1.35)
    curve = right.plot(f, OBJ)

    wait_until(scene, t0, say.T_DIFF - 1.5)
    scene.play(FadeOut(samples[0], samples[1]), run_time=0.4)
    scene.play(
        ReplacementTransform(samples[2], curve),
        FadeIn(right.axes),
        run_time=0.8,
    )
    f_name = caption(right, say.function)
    scene.play(FadeIn(f_name), run_time=0.2)

    # ============ 2. العملية الأولى: التفاضل (ميل المماس بيرسم المشتقة) ============
    wait_until(scene, t0, say.T_DIFF)
    second = arabic(say.second, 38).move_to(UP * 1.35)
    lang.reveal(scene, second, run_time=1.2)

    action = operator(r"\dfrac{d}{dx}", say.derivative)
    result_name = caption(left, say.slope)
    scene.play(FadeIn(action, shift=LEFT * 0.3), FadeIn(left.axes), FadeIn(result_name), run_time=0.7)

    x = ValueTracker(A)

    def make_tangent():
        a = x.get_value()
        way = normalize(np.array([1, slope(a), 0]))
        p = right.at(a, f(a))
        return VGroup(
            Line(p - way * 0.75, p + way * 0.75, color=IVORY_WHITE, stroke_width=3),
            glow_dot(GOLD_BRIGHT, 0.07).move_to(p),
        )

    def make_derivative():
        a = x.get_value()
        return VGroup(
            left.plot(slope, OPS, end=a),
            glow_dot(GOLD_BRIGHT, 0.07).move_to(left.at(a, slope(a))),
        )

    tangent, derivative = always_redraw(make_tangent), always_redraw(make_derivative)
    scene.play(FadeIn(tangent), FadeIn(derivative), run_time=0.3)
    scene.play(x.animate.set_value(B), run_time=2.8, rate_func=smooth)
    tangent.clear_updaters()
    derivative.clear_updaters()

    # ============ 3. العملية التانية: التكامل (المساحة المتراكمة) ============
    wait_until(scene, t0, say.T_INT)
    third = arabic(say.third, 38).move_to(UP * 1.35)
    scene.play(FadeOut(tangent, derivative, second, action, result_name), run_time=0.6)
    lang.reveal(scene, third, run_time=1.0)

    action = operator(r"\displaystyle\int", say.integral)
    result_name = caption(left, say.area)
    scene.play(FadeIn(action, shift=LEFT * 0.3), FadeIn(result_name), run_time=0.6)

    x.set_value(A + 0.02)

    def make_area():
        xs = np.linspace(A, x.get_value(), 80)
        return Polygon(
            right.at(A, 0), *[right.at(v, f(v)) for v in xs], right.at(xs[-1], 0),
            stroke_width=0, fill_color=OPS, fill_opacity=0.28,
        )

    def make_total():
        a = x.get_value()
        return VGroup(
            left.plot(total, OPS, end=a, scale=0.4),
            glow_dot(GOLD_BRIGHT, 0.07).move_to(left.at(a, 0.4 * total(a))),
        )

    area, accumulated = always_redraw(make_area), always_redraw(make_total)
    scene.add(area, accumulated)
    scene.play(x.animate.set_value(B), run_time=2.8, rate_func=smooth)
    area.clear_updaters()
    accumulated.clear_updaters()

    # ============ 4. نفس الفكرة: شيء وعمليات ============
    wait_until(scene, t0, say.T_SUM)
    scene.play(
        *[FadeOut(m) for m in (first, third, curve, area, accumulated, action,
                               result_name, f_name, right.axes, left.axes)],
        run_time=0.8,
    )
    if getattr(say, "summary", True):   # لو الصوت مفيهوش وقت للخلاصة، مشهد 5 بيقولها
        scene.play(student.express("aha", 0.3))
        show_concept(scene, say.functions, r"f(x),\;g(x),\;\dots", r"\dfrac{d}{dx}\qquad\int", GOLD_BRIGHT,
                     actions_title=say.operations, d=lang.d)

    wait_until(scene, t0, say.T_END - 0.9)
    set_pace(scene)
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in existing], run_time=0.9)