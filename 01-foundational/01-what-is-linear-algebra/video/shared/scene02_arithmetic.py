from manim import *
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, COPPER_TERRA, STONE_AXIS
from common.geometry.hops import hops
from common.geometry.number_line import arrow_number_line
from common.mobjects.concept import OBJ, OPS, obj, ops, arabic, math
from common.mobjects.pace import set_pace
from common.mobjects.effects import wait_until, glow_dot
from shared.scene02_voices import voices


LINE_LENGTH = 8.0
Y_SUM, Y_TIMES = -0.6, -2.75     # خط الجمع والطرح، وتحته خط الضرب والقسمة


def play_scene02(scene, lang):
    say = lang.scene02
    t0 = scene.renderer.time
    existing = list(scene.mobjects)

    # ============ 1. السؤال ============
    question = arabic(say.question, 56)
    lang.reveal(scene, question, run_time=1.4)

    # ============ 2. الإجابة: الشيء ============
    wait_until(scene, t0, say.T_ANSWER)
    scene.play(question.animate.scale(0.6).to_edge(UP, buff=0.4), run_time=0.7)
    first = arabic(say.first, 40).move_to(UP * 2.15)
    lang.reveal(scene, first, run_time=1.4)

    # ============ 3. الأعداد بتطلع من الجملة وتقعد على الخطين ============
    wait_until(scene, t0, say.T_NUMBERS)
    lines = [arrow_number_line(0, 10, LINE_LENGTH).shift(UP * y) for y in (Y_SUM, Y_TIMES)]
    numbers = [line.numbers for line in lines]
    for line, ticks in zip(lines, numbers):
        line.remove(ticks)
    source = first.get_left() + RIGHT * 0.8
    scene.play(*[Create(line) for line in lines], run_time=0.8)
    scene.play(
        *[LaggedStart(*[FadeIn(n, target_position=source, scale=2) for n in ticks], lag_ratio=0.08)
          for ticks in numbers],
        run_time=1.4,
    )
    for line, ticks in zip(lines, numbers):
        line.add(ticks)
    top, bottom = lines

    # ============ 4. الإجابة: العمليات ============
    wait_until(scene, t0, say.T_OPS)
    second = arabic(say.second, 40).move_to(UP * 1.35)
    lang.reveal(scene, second, run_time=1.2)

    # خانتين جنب كل خط: جمع وطرح فوق، وضرب وقسمة تحت
    chips = VGroup(*[
        VGroup(math(sign, 42, STONE_AXIS), arabic(name, 22, STONE_AXIS)).arrange(DOWN, buff=0.12)
        for sign, name in zip(("+", "-", r"\times", r"\div"), say.names)
    ])
    for i, chip in enumerate(chips):
        chip.move_to(RIGHT * lang.d * (6.25 - 1.2 * (i % 2)) + UP * (Y_SUM if i < 2 else Y_TIMES))
    scene.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.2), run_time=0.6)

    def light(i):
        return chips[i].animate.set_color(OPS).scale(1.2)

    def dim(i):
        return chips[i].animate.set_color(STONE_AXIS).scale(1 / 1.2)

    def equation(tex, y):
        return math(tex, 40).move_to(LEFT * lang.d * 5.75 + UP * y)

    dot_a = glow_dot(GOLD_BRIGHT).move_to(top.n2p(0))
    dot_b = glow_dot(GOLD_BRIGHT).move_to(bottom.n2p(0))

    # ---------- الجولة الأولى مع بعض: ٢ + ٣  و  ٣ × ٢ ----------
    wait_until(scene, t0, say.T_ADD)
    scene.play(light(0), light(2), FadeIn(dot_a, scale=2), FadeIn(dot_b, scale=2), run_time=0.3)
    pace = getattr(say, "demo_time", 1.5)       # مدة الجولة: أكبر = أبطأ
    added, adding = hops(dot_a, top, (0, 2, 5), (GOLD_BRIGHT, OBJ), ("+2", "+3"), pace)
    timed, timing = hops(dot_b, bottom, (0, 2, 4, 6), (GOLD_BRIGHT,) * 3, ("+2",) * 3, pace)
    scene.add(added, timed, dot_a, dot_b)
    scene.play(adding, timing)
    eq_a, eq_b = equation("2 + 3 = 5", Y_SUM), equation(r"3 \times 2 = 6", Y_TIMES)
    scene.play(FadeIn(eq_a, shift=UP * 0.2), FadeIn(eq_b, shift=UP * 0.2), run_time=0.3)

    # ---------- الجولة التانية مع بعض: ٥ − ٣  و  ٦ ÷ ٣ ----------
    wait_until(scene, t0, say.T_SUB)
    scene.play(
        FadeOut(added, timed, dot_b), dim(0), dim(2), light(1), light(3), run_time=0.4
    )
    taken, taking = hops(dot_a, top, (5, 2), (OBJ,), ("-3",), 0.6 * pace)
    whole = Line(bottom.n2p(0), bottom.n2p(6), stroke_width=9, color=GOLD_BRIGHT)
    scene.add(taken, dot_a)
    scene.play(taking, Create(whole, run_time=0.6 * pace))
    parts = VGroup(*[
        Line(bottom.n2p(a), bottom.n2p(a + 2), stroke_width=9, color=c)
        for a, c in zip((0, 2, 4), (OBJ, GOLD_BRIGHT, OPS))
    ])
    labels = VGroup(*[math("2", 30, p.get_color()).next_to(p, UP, buff=0.45) for p in parts])
    scene.remove(whole)
    scene.add(parts)
    scene.play(
        *[p.animate.shift(UP * 0.3 + RIGHT * 0.12 * (i - 1)) for i, p in enumerate(parts)],
        FadeIn(labels),
        run_time=0.6,
    )
    # نتايج الجولة الأولى تفضل ظاهرة لحد ما التانية تحل محلها
    old = (eq_a, eq_b)
    eq_a, eq_b = equation("5 - 3 = 2", Y_SUM), equation(r"6 \div 3 = 2", Y_TIMES)
    scene.play(*[FadeOut(e, shift=UP * 0.2) for e in old],
               FadeIn(eq_a, shift=UP * 0.2), FadeIn(eq_b, shift=UP * 0.2), run_time=0.3)

    # ============ 5. كل واحد هيقولها بطريقته، وتحتهم نفس الفكرة (لقطة واحدة) ============
    set_pace(scene, getattr(say, "pace", 1.0))     # من هنا لآخر المشهد
    wait_until(scene, t0, say.T_OWN)
    scene.play(
        FadeOut(question, first, second, top, bottom, parts, labels, taken, dot_a, eq_a, eq_b, chips,
                shift=DOWN * 0.3),
        run_time=0.7,
    )
    shot = voices(say, lang.d)
    shot.enter(scene)

    # ============ 6. "ونفس الكلام": التلات جمل بيصبوا في شيء وعمليات ============
    wait_until(scene, t0, say.T_SAME)
    shot.flow(scene)

    wait_until(scene, t0, say.T_END - 0.9)
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in existing], run_time=0.9)
    wait_until(scene, t0, say.T_END - 0.17)        # المشهد التالت يبدأ على صوته بالظبط
    set_pace(scene)