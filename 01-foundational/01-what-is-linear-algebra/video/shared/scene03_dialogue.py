from manim import *
import numpy as np
from channel.point import MachPoint
from common.mobjects.dialogue import speech_bubble, show_bubble
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, COPPER_TERRA, STONE_AXIS, TEAL
from channel.latex import mach_math_template
from common.mobjects.effects import wait_until, glow
from common.mobjects.blob import memory_blob



def math(tex, size=40, color=GOLD_LIGHT):
    return MathTex(tex, tex_template=mach_math_template, font_size=size, color=color)


def memory_sketch(center):
    """ذكرى التفاضل والتكامل: الدالة (نحاسي) والعمليتين (دهبي)، زي ألوان مشهد الحساب."""
    def point(x):
        return center + RIGHT * x + UP * (0.09 * x**3 - 0.34 * x - 0.15)

    curve = ParametricFunction(point, t_range=[-2.1, 2.1], color=COPPER_TERRA, stroke_width=4)
    area = Polygon(
        *[point(x) for x in np.linspace(-1.3, 0.2, 30)],
        center + RIGHT * 0.2 + DOWN * 0.95, center + LEFT * 1.3 + DOWN * 0.95,
        stroke_width=0, fill_color=COPPER_TERRA, fill_opacity=0.22,
    )
    a = 1.45
    way = normalize(np.array([1, 0.27 * a**2 - 0.34, 0]))
    tangent = Line(point(a) - way * 0.6, point(a) + way * 0.6, color=IVORY_WHITE, stroke_width=3)
    touch = Dot(point(a), radius=0.07, color=GOLD_BRIGHT)
    derivative = math(r"\frac{df}{dx}", 34).move_to(center + RIGHT * 2.75 + DOWN * 0.45)
    integral = math(r"\int", 52).move_to(center + LEFT * 2.0 + UP * 0.55)
    return curve, area, VGroup(tangent, touch), derivative, integral


def play_scene03(scene, lang):
    say = lang.scene03
    t0 = scene.renderer.time
    existing = list(scene.mobjects)

    home = RIGHT * 2.6 + DOWN * 1.5
    student = MachPoint(color=GOLD_LIGHT, radius=0.55).move_to(LEFT * 2.6 + DOWN * 1.5)
    # السائل متعرّف في مكانه النهائي عشان البالونة تتحسب صح، وبعدين يدخل طاير من برة
    asker = MachPoint(color=TEAL, radius=0.55).move_to(home)

    box, dots, text = speech_bubble(
        lines_text=say.bubble,
        anchor_head=asker[0],
        color=STONE_AXIS,
        font_size=23,
        shift=RIGHT * 0.85,
    )

    asker.move_to(RIGHT * 8.5 + DOWN * 0.5)
    scene.add(asker)
    scene.play(FadeIn(student, scale=0.2), asker.fly_to(home, arc=1.3), run_time=1.2)

    # ---------- السؤال ----------
    wait_until(scene, t0, say.T_ASK)
    scene.play(asker.express("ask", 0.4))
    show_bubble(scene, box, dots, text, run_time=1.9)

    # ---------- بيفتكر: سحابة ذاكرة ضبابية ----------
    wait_until(scene, t0, say.T_THINK)
    center = LEFT * 3.0 + UP * 1.75
    curve, area, tangent, derivative, integral = memory_sketch(center)
    memory = VGroup(curve, area, tangent, derivative, integral)
    cloud = memory_blob(memory, GOLD_LIGHT)

    # فقاعات صغيرة طالعة من راسه لحد الـ blob
    start, end = student[0].get_top() + UP * 0.22, cloud[1].get_bottom() + DOWN * 0.18
    trail = VGroup(*[
        Circle(radius=r, color=GOLD_LIGHT, stroke_width=2).set_fill(GOLD_LIGHT, 0.07)
        .move_to(interpolate(start, end, a))
        for r, a in ((0.07, 0.0), (0.11, 0.45), (0.16, 0.95))
    ])
    scene.play(
        student.express("think"),
        LaggedStart(*[GrowFromCenter(c) for c in trail], lag_ratio=0.4),
        run_time=0.7,
    )
    haze = glow(curve, COPPER_TERRA, layers=((34, 0.03), (22, 0.05), (12, 0.08)))

    # تفاصيل مشوشة: كل حاجة بتظهر خافتة ومش في مكانها بالظبط
    offsets = (UP * 0.12, DOWN * 0.15, LEFT * 0.2, RIGHT * 0.25 + DOWN * 0.1, LEFT * 0.2 + UP * 0.2)
    for part, offset in zip(memory, offsets):
        part.save_state()
        part.shift(offset)
    area.set_fill(opacity=0.06)
    for part in (curve, tangent, derivative, integral):
        part.fade(0.7)

    # الفقاعة الأول لحد ما توصل لحجمها، وبعدين الذكرى بتظهر جواها
    scene.play(GrowFromCenter(cloud), run_time=0.7)
    scene.play(FadeIn(haze), *[FadeIn(p, scale=0.8) for p in memory], run_time=0.6)

    # ---------- الصورة بتوضح ----------
    wait_until(scene, t0, say.T_CLEAR)
    scene.play(
        LaggedStart(*[Restore(p) for p in memory], lag_ratio=0.2),
        FadeOut(haze),
        run_time=1.0,
    )
    # افتكر!
    # الفقاعة بتنوّر مع الفهم
    # بنغير اللون والسمك بس من غير ما نلمس الشكل، عشان التموج يفضل متصل
    def brighten(body, a):
        body.set_fill(opacity=interpolate(0.07, 0.13, a)).set_stroke(width=interpolate(2.5, 4, a))

    scene.play(student.express("aha", 0.2), UpdateFromAlphaFunc(cloud[1], brighten))
    scene.play(student.hop(height=0.35, run_time=0.6))

    wait_until(scene, t0, say.T_END - 0.8)
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in existing], run_time=0.8)