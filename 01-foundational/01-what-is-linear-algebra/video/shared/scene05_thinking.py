from manim import *
from channel.palette import GOLD_BRIGHT, IVORY_WHITE, STONE_AXIS
from common.mobjects.effects import wait_until, glow_dot
from common.mobjects.concept import OBJ, OPS, obj, ops, arabic, math, concept_node


X_NAME, X_THING, X_OPS, X_LIST = 4.8, 1.6, -1.8, -4.9
ROW_A, ROW_C = 0.75, -2.0


class Row:
    """علم واحد: اسمه، ودايرة الشيء، ودايرة العمليات."""

    def __init__(self, d, y, name, thing, actions, thing_tex, ops_tex):
        self.d = d
        self.name = fit(arabic(name, 32), 3.6).move_to(RIGHT * d * X_NAME + UP * y)
        self.thing = concept_node(thing, math(thing_tex, 34), OBJ, 0).scale(0.76)
        self.thing.move_to(RIGHT * d * X_THING + UP * y)
        self.ops = concept_node(actions, math(ops_tex, 36), OPS, 0).scale(0.76)
        self.ops.move_to(RIGHT * d * X_OPS + UP * y)
        ends = (self.ops.get_right(), self.thing.get_left()) if d > 0 else (self.ops.get_left(), self.thing.get_right())
        self.link = Line(*ends, color=STONE_AXIS, stroke_width=3)

    def appear(self, scene):
        scene.play(FadeIn(self.name, shift=LEFT * 0.3 * self.d), GrowFromCenter(self.thing), run_time=0.8)
        scene.play(Create(self.link), GrowFromCenter(self.ops), run_time=0.7)


def fit(mob, width):
    """يصغّر النص بس لو أعرض من مكانه (الإنجليزي أطول)."""
    return mob if mob.width <= width else mob.scale_to_fit_width(width)


def column(x, color):
    return RoundedRectangle(
        width=2.6, height=5.85, corner_radius=0.45, stroke_color=color, stroke_width=2,
        stroke_opacity=0.55, fill_color=color, fill_opacity=0.06,
    ).move_to(RIGHT * x + DOWN * 0.62).set_z_index(-1)


def names(lines, x, y):
    return VGroup(*[arabic(t, 28, OPS) for t in lines]).arrange(DOWN, buff=0.2).move_to(RIGHT * x + UP * y)


def play_scene05(scene, lang):
    say = lang.scene05
    t0 = scene.renderer.time
    existing = list(scene.mobjects)

    d = lang.d
    arithmetic = Row(d, ROW_A, say.arithmetic, say.numbers, say.operations, r"1,\;2,\;3", r"+\;-\;\times\;\div")
    calculus = Row(d, ROW_C, say.calculus, say.functions, say.operations, r"f(x)", r"\dfrac{d}{dx}\quad\int")

    # ============ 1. الإجابتين ============
    arithmetic.appear(scene)
    wait_until(scene, t0, say.T_SECOND)
    calculus.appear(scene)

    # ============ 2. شبه بعض ============
    wait_until(scene, t0, say.T_SAME)
    same = arabic(say.same, 40).to_edge(UP, buff=0.45)
    lang.reveal(scene, same, run_time=1.2)
    # نبضتين في نفس اللحظة على السطرين
    pulses = [glow_dot(GOLD_BRIGHT, 0.07).move_to(r.link.get_start()) for r in (arithmetic, calculus)]
    scene.play(
        *[MoveAlongPath(p, r.link) for p, r in zip(pulses, (arithmetic, calculus))], run_time=1.0
    )
    scene.play(*[FadeOut(p, scale=2) for p in pulses], run_time=0.3)

    # ============ 3. النمط: عمودين ============
    wait_until(scene, t0, say.T_PATTERN)
    thing_col, ops_col = column(d * X_THING, OBJ), column(d * X_OPS, OPS)
    thing_head = arabic(say.thing_head, 34, OBJ).move_to(RIGHT * d * X_THING + UP * 2.8)
    ops_head = arabic(say.ops_head, 34, OPS).move_to(RIGHT * d * X_OPS + UP * 2.8)
    scene.play(FadeOut(same, shift=UP * 0.2), run_time=0.4)
    scene.play(FadeIn(thing_col, shift=UP * 0.2), FadeIn(thing_head, shift=DOWN * 0.2), run_time=0.9)
    scene.wait(0.6)
    scene.play(FadeIn(ops_col, shift=UP * 0.2), FadeIn(ops_head, shift=DOWN * 0.2), run_time=0.9)

    def dim(node):
        """set_opacity كان بيملا الدايرة، فبنخفت الإطار والتعبئة والنص كل واحد لوحده."""
        ring, inside = node
        return [ring.animate.set_stroke(opacity=0.25).set_fill(opacity=0.02), inside.animate.set_opacity(0.25)]

    def dim_column(col, head):
        return [col.animate.set_fill(opacity=0.02).set_stroke(opacity=0.12), head.animate.set_opacity(0.3)]

    def light_column(col, head):
        return [col.animate.set_fill(opacity=0.06).set_stroke(opacity=0.55), head.animate.set_opacity(1)]

    # ============ 4. الشيء: الأعداد ثم الدوال ============
    wait_until(scene, t0, say.T_THING)
    scene.play(*dim_column(ops_col, ops_head), *dim(arithmetic.ops), *dim(calculus.ops), run_time=0.5)
    for row in (arithmetic, calculus):
        scene.play(Indicate(row.thing, color=GOLD_BRIGHT, scale_factor=1.14), run_time=1.0)
        scene.wait(1.3)

    # ============ 5. العمليات ============
    def restore(node):
        """يرجع الدايرة لشكلها الأصلي (التعبئة خفيفة والنص كامل)."""
        ring, inside = node
        return [ring.animate.set_stroke(opacity=1).set_fill(opacity=0.07), inside.animate.set_opacity(1)]

    wait_until(scene, t0, say.T_OPS_A)
    scene.play(
        *light_column(ops_col, ops_head), *dim_column(thing_col, thing_head),
        *dim(arithmetic.thing), *dim(calculus.thing), *restore(arithmetic.ops), run_time=0.6,
    )
    list_a = names(say.list_a, d * X_LIST, ROW_A)
    scene.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.3 * d) for l in list_a], lag_ratio=0.5), run_time=1.2)
    symbols = arithmetic.ops[1][1][0]
    scene.play(
        LaggedStart(*[Indicate(s, color=GOLD_BRIGHT, scale_factor=1.6) for s in symbols], lag_ratio=0.6),
        run_time=2.0,
    )

    wait_until(scene, t0, say.T_OPS_C)
    scene.play(*restore(calculus.ops), run_time=0.5)
    list_c = names(say.list_c, d * X_LIST, ROW_C)
    scene.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.3 * d) for l in list_c], lag_ratio=0.5), run_time=1.2)
    scene.play(Indicate(calculus.ops[1][1], color=GOLD_BRIGHT, scale_factor=1.25), run_time=1.2)

    # ============ 6. الصورة كاملة ============
    scene.play(
        *light_column(thing_col, thing_head),
        *restore(arithmetic.thing), *restore(calculus.thing),
        run_time=0.8,
    )

    wait_until(scene, t0, say.T_END - 0.9)
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in existing], run_time=0.9)