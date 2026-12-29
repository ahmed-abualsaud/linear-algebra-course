from manim import *
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, COPPER_TERRA, STONE_AXIS, TEAL
from channel.latex import mach_math_template
from channel.point import MachPoint
from common.geometry.arrows import MachArrow
from common.geometry.grid import LightGrid
from common.geometry.hops import hops
from common.geometry.number_line import arrow_number_line
from common.geometry.vectors import MachVector
from common.mobjects.concept import arabic
from common.mobjects.effects import wait_until, glow, glow_dot, hop



def math(tex, size=40, color=IVORY_WHITE):
    return MathTex(tex, tex_template=mach_math_template, font_size=size, color=color)


def f(x):
    return 0.04 * x**3 - 0.5 * x + 1.8


def play_scene01(scene, lang):
    say = lang.scene01
    t0 = scene.renderer.time
    existing = list(scene.mobjects)  # فريم الإنترو وغيره يفضل مكانه

    # ============ 1. الخطّاف: فضاء بيتحوّل تحويلة خطية ============
    o = DOWN * 1.0

    def to_point(x, y):
        return o + RIGHT * x + UP * y

    def make_axis(start, end):
        return MachArrow(start, end, color=IVORY_WHITE, stroke_width=2,
                         tip_length=0.18, double=True, shine=False)

    grid = LightGrid(to_point)
    axes = VGroup(
        make_axis(to_point(-6.8, 0), to_point(6.8, 0)),
        make_axis(to_point(0, -2.8), to_point(0, 4.7)),
    )
    axes.set_z_index(-1)
    plane = VGroup(grid, axes)
    vec_a = MachVector(o, to_point(2, 0), color=COPPER_TERRA, stroke_width=6, tip_length=0.3)
    vec_b = MachVector(o, to_point(0, 1), color=TEAL, stroke_width=6, tip_length=0.3)
    question = arabic(say.question, 56, IVORY_WHITE).shift(UP * 1.8)
    question.set_z_index(10)
    # ضل ناعم ورا السؤال يهدّي الخطوط اللي تحته
    shade = VGroup(*[
        RoundedRectangle(width=question.width + 0.3 + pad, height=question.height + 0.15 + pad,
                         corner_radius=0.3 + pad / 4, stroke_width=0,
                         fill_color=BLACK, fill_opacity=0.3)
        for pad in np.linspace(0, 0.9, 7)
    ]).move_to(question).set_z_index(5)

    # "سلام عليكم": النقطة (نقطة الأصل نفسها) بتنوّر وبعدين تطير لركنها
    guide = MachPoint(color=GOLD_LIGHT, radius=0.42).move_to(o)
    scene.play(grid.spread(), FadeIn(axes), FadeIn(guide, scale=0.1), run_time=1.2)
    tips = (to_point(2, 0), to_point(0, 1))
    for vec in (vec_a, vec_b):
        vec.put_start_and_end_on(o, o)
    scene.play(
        guide.fly_to(RIGHT * 5.5 + DOWN * 2.3, arc=1.2),
        vec_a.animate_to(end=tips[0]), vec_b.animate_to(end=tips[1]),
        run_time=0.9,
    )
    scene.play(FadeIn(shade), guide.express("ask", 0.2), run_time=0.2)
    lang.reveal(scene, question, run_time=1.2)

    matrix = [[1, 0.8], [0, 1]]
    # محور x مابيتغيرش تحت الـ shear، ومحور y بيميل مع الشبكة
    y_axis_end = to_point(0.8 * 4.7, 4.7)
    y_axis_start = to_point(-0.8 * 2.8, -2.8)
    scene.play(
        *grid.transform(matrix),
        axes[1].animate_to(start=y_axis_start, end=y_axis_end),
        vec_b.animate_to(end=to_point(0.8, 1)),
        guide.express("think", 1.0),
        run_time=1.0,
        rate_func=smooth,
    )

    # ============ 2. علم الحساب: قفزات على خط الأعداد ============
    wait_until(scene, t0, say.T_ARITHMETIC)
    line = arrow_number_line(-6, 6, 12).shift(DOWN * 0.6)
    title = arabic(say.arithmetic, 34, COPPER_TERRA).move_to(UP * 1.9)

    scene.play(
        FadeOut(plane, vec_a, vec_b, shade, guide),
        question.animate.scale(0.65).to_edge(UP, buff=0.45),
        run_time=0.7,
    )
    scene.play(Create(line), FadeIn(title, shift=DOWN * 0.2), run_time=0.9)
    dot = glow_dot(GOLD_BRIGHT).move_to(line.n2p(0))
    scene.play(FadeIn(dot, scale=2), run_time=0.3)
    hop_a = hop(scene, dot, line, 0, 2, GOLD_BRIGHT, "+2", run_time=0.7)
    hop_b = hop(scene, dot, line, 2, 5, COPPER_TERRA, "+3", run_time=0.8)

    # ============ 3. نفس الخط بقى محور: التفاضل والتكامل ============
    wait_until(scene, t0, say.T_CALCULUS)
    scene.play(
        FadeOut(hop_a, hop_b, dot),
        line.animate.shift(DOWN * 1.0),
        Transform(title, arabic(say.calculus, 34, GOLD_BRIGHT).move_to(UP * 1.9)),
        run_time=0.8,
    )
    origin = line.n2p(0)

    def point(x, y):
        return origin + RIGHT * x + UP * y

    y_axis = MachArrow(point(0, -0.6), point(0, 3.0), color=STONE_AXIS,
                       stroke_width=2.5, tip_length=0.2, shine=False, double=True)
    curve = ParametricFunction(
        lambda x: point(x, f(x)), t_range=[-4.3, 4.3], color=COPPER_TERRA, stroke_width=4
    )
    curve_glow = glow(curve, COPPER_TERRA)
    zero = line.numbers[6]
    y_axis.put_start_and_end_on(origin, origin)
    scene.play(
        y_axis.animate_to(start=point(0, -1.1), end=point(0, 3.0)),
        zero.animate.shift(LEFT * 0.22),
        run_time=0.5,
    )
    scene.play(Create(curve), FadeIn(curve_glow), run_time=0.9)

    x = ValueTracker(-3.5)

    def make_tangent():
        a = x.get_value()
        direction = normalize(np.array([1, 0.12 * a**2 - 0.5, 0]))
        p = point(a, f(a))
        seg = Line(p - direction * 1.1, p + direction * 1.1, color=IVORY_WHITE, stroke_width=3)
        return VGroup(seg, glow_dot(GOLD_BRIGHT, 0.07).move_to(p))

    tangent = always_redraw(make_tangent)
    derivative = math(r"\frac{df}{dx}", 44, IVORY_WHITE).move_to(LEFT * 5.3 + UP * 2.3)
    scene.play(FadeIn(tangent), FadeIn(derivative), run_time=0.3)
    scene.play(x.animate.set_value(3.5), run_time=1.6, rate_func=smooth)
    tangent.clear_updaters()

    # المساحة بتتملي من الشمال لليمين
    right = ValueTracker(-3.49)

    def make_area():
        xs = np.linspace(-3.5, right.get_value(), 60)
        return Polygon(
            point(xs[0], 0),
            *[point(v, f(v)) for v in xs],
            point(xs[-1], 0),
            stroke_width=0,
            fill_color=[COPPER_TERRA, GOLD_BRIGHT],
            fill_opacity=0.35,
        )

    area = always_redraw(make_area)
    integral = math(r"\int f(x)\,dx", 44, GOLD_BRIGHT).move_to(RIGHT * 5.0 + UP * 2.3)
    scene.add(area)
    scene.play(
        right.animate.set_value(3.5),
        FadeIn(integral),
        FadeOut(tangent),
        run_time=1.0,
    )
    area.clear_updaters()

    # ============ 4. ننسى الجبر الخطي ============
    wait_until(scene, t0, say.T_FORGET)
    scene.play(FadeOut(question, shift=UP * 0.6), run_time=1.0)

    # ============ 5. نرجع للأصل: علم الحساب ============
    wait_until(scene, t0, say.T_ENTRY)
    scene.play(
        FadeOut(area, derivative, integral, curve_glow),
        Uncreate(curve),
        FadeOut(y_axis, target_position=origin, scale=0.1),
        run_time=1.0,
    )
    zero.shift(RIGHT * 0.22)  # المحور الرأسي اختفى، فالصفر يرجع مكانه

    # ============ 6. بديهي: ٣ × ٤ بالنقط وعلى خط الأعداد مع بعض ============
    d = lang.d
    side_line, side_dots = RIGHT * d * 3.35, LEFT * d * 3.6        # الخط في ناحية والنقط في التانية
    counting = arrow_number_line(0, 12, 6.0, font_size=22).move_to(side_line + DOWN * 1.15)
    ops = VGroup(*[math(s, 60, GOLD_LIGHT) for s in ("+", "-", r"\times", r"\div")])
    ops.arrange(RIGHT, buff=1.2).move_to(UP * 1.35)
    scene.play(
        ReplacementTransform(line, counting),
        Transform(title, arabic(say.arithmetic, 48, COPPER_TERRA).move_to(UP * 2.6)),
        run_time=1.0,
    )

    colors = (GOLD_BRIGHT, GOLD_LIGHT, COPPER_TERRA)
    rows = VGroup(
        *[
            VGroup(*[glow_dot(c, 0.11, core=c) for _ in range(4)]).arrange(RIGHT, buff=0.22)
            for c in colors
        ]
    ).arrange(DOWN, buff=0.22)
    rows.scale(0.85).move_to(side_dots + DOWN * 0.55)
    by_dots = math(r"3 \times 4 = 12", 48).move_to(side_dots + DOWN * 2.6)
    by_line = math("4 + 4 + 4 = 12", 40).move_to(side_line + DOWN * 2.6)

    walker = glow_dot(GOLD_BRIGHT).move_to(counting.n2p(0))
    fours, jumping = hops(walker, counting, (0, 4, 8, 12), colors, ("+4",) * 3, 2.4)
    scene.add(fours, walker)
    # كل صف نقط بيطلع مع القفزة اللي بلونه
    scene.play(
        jumping,
        LaggedStart(
            *[LaggedStart(*[GrowFromCenter(p) for p in row], lag_ratio=0.2) for row in rows],
            lag_ratio=1.0, run_time=2.4,
        ),
        LaggedStart(*[FadeIn(op, scale=2.2) for op in ops], lag_ratio=0.35, run_time=2.4),
    )
    scene.play(Write(by_dots), Write(by_line), run_time=0.7)

    # ============ 7. اقلبها: ٤ × ٣ ============
    wait_until(scene, t0, say.T_OBVIOUS)
    scene.play(FadeOut(fours), walker.animate.move_to(counting.n2p(0)), run_time=0.4)
    threes, jumping = hops(walker, counting, (0, 3, 6, 9, 12), (GOLD_BRIGHT,) * 4, ("+3",) * 4, 2.0)
    scene.add(threes, walker)
    scene.play(
        Rotate(rows, PI / 2, run_time=1.6, rate_func=smooth),
        jumping,
        TransformMatchingShapes(by_dots, math(r"4 \times 3 = 12", 48).move_to(by_dots), run_time=1.0),
        TransformMatchingShapes(by_line, math("3 + 3 + 3 + 3 = 12", 40).move_to(by_line), run_time=1.0),
    )

    wait_until(scene, t0, say.T_END - 0.9)
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in existing], run_time=0.9)