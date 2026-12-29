from manim import *
import numpy as np
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, STONE_AXIS, TEAL
from channel.point import MachPoint, stretch_into_vector
from common.geometry.grid import LightGrid
from common.geometry.vectors import MachVector
from common.mobjects.pace import set_pace
from common.mobjects.effects import wait_until, glow_dot
from common.mobjects.concept import OBJ, OPS, obj, ops, arabic, math, bridge_layout
from shared.scene07_apps import ai_world, card, graphics_world, search_world


O = DOWN * 1.0


def at(x, y):
    return O + RIGHT * x + UP * y


def vector(start, end, color, **kwargs):
    kwargs.setdefault("stroke_width", 6)
    kwargs.setdefault("tip_length", 0.3)
    return MachVector(start, end, color=color, **kwargs)


def caption(markup, size=40):
    text = arabic(markup, size).to_edge(UP, buff=0.4).set_z_index(10)
    return text.set_stroke(BLACK, width=8, background=True)


def grow(vec):
    """السهم يطلع من أوله، ورأسه بحجمه الثابت."""
    start, end = vec.start.copy(), vec.end.copy()
    vec.put_start_and_end_on(start, start)
    return vec.animate_to(end=end)


def play_scene07(scene, lang):
    say = lang.scene07
    t0 = scene.renderer.time
    # لو المشهد السادس سلّمنا عناصره، نكمل عليها من غير قطع
    handed = {m.name: m for m in scene.mobjects if m.name.startswith("lg-")}
    existing = [m for m in scene.mobjects if m.name not in handed]

    # ============ 1. أيوه، فيه حاجة بندرسها ============
    names = ("lg-title", "lg-thing", "lg-actions", "lg-link", "lg-guide")
    if all(n in handed for n in names):
        title, thing, actions, link, guide = (handed[n] for n in names)
        scene.wait(1.0)
    else:
        # المشهد لوحده: أول فريم هو آخر فريم في المشهد السادس، من غير ما يترسم تاني
        title, thing, actions, link = bridge_layout(say.linear, say.mark, d=lang.d)
        guide = MachPoint(color=GOLD_LIGHT, radius=0.38).move_to(DOWN * 2.6)
        scene.add(title, thing, actions, link, guide)
        scene.wait(1.0)
    scene.play(guide.express("aha", 0.25))
    scene.play(guide.hop(height=0.5))

    # ============ 2. اسمها المتجه: النقطة بتتمط وتبقى سهم ============
    wait_until(scene, t0, say.T_NAME)
    grid = LightGrid(at)
    scene.play(
        FadeOut(title, thing, actions, link),
        guide.express("neutral", 0.4),
        guide.fly_to(at(0, 0), arc=0.6),
        run_time=1.0,
    )
    scene.play(grid.spread(), run_time=1.0)

    tip = at(3, 1.5)
    v = vector(at(0, 0), tip, OBJ, stroke_width=8, tip_length=0.38)
    me = caption(say.i_am, 40).move_to(tip + UP * 1.35)
    name = caption(say.name, 46)
    stretch_into_vector(scene, guide, v, says=me, hold=1.4)
    scene.play(FadeIn(name, shift=DOWN * 0.2), run_time=0.6)

    # النقطة ترجع تطلع من رأس السهم وتقعد على جنب
    guide.move_to(tip)
    scene.play(FadeIn(guide, scale=0.1), run_time=0.3)
    scene.play(guide.fly_to(RIGHT * 5.7 + DOWN * 2.7, arc=0.8), run_time=0.9)

    # ============ 3. وليه عملياته ============
    wait_until(scene, t0, say.T_OPS)
    set_pace(scene, getattr(say, "pace", 1.0))     # العمليات والتطبيقات
    heading = caption(say.heading)
    scene.play(ReplacementTransform(name, heading), run_time=0.6)

    w = vector(tip, at(2, 3.5), TEAL)
    total = vector(at(0, 0), at(2, 3.5), OPS)
    plus = arabic(say.add, 34).move_to(at(-0.4, 2.3)).set_stroke(BLACK, 8, background=True)
    scene.play(grow(w), run_time=0.7)
    scene.play(grow(total), FadeIn(plus), run_time=0.8)

    times = arabic(say.times, 34).move_to(at(4.2, 0.7)).set_stroke(BLACK, 8, background=True)
    scene.play(FadeOut(w, total), run_time=0.4)      # "جمع" تفضل لآخر العمليات
    scene.play(v.animate_to(end=at(5.1, 2.55)), FadeIn(times), guide.express("think", 0.5), run_time=0.9)
    scene.play(v.animate_to(end=tip), run_time=0.7)

    # ============ 4. بتشغّل إيه النهاردة؟ التلاتة في لقطة واحدة ============
    wait_until(scene, t0, getattr(say, "T_SHOW", say.T_AI))
    d, X = lang.d, 4.55
    places = (d * X, 0.0, -d * X)                    # ذكاء، رسومات، بحث (بترتيب القراءة)
    cards = [card(x, t) for x, t in zip(places, (say.ai, say.graphics, say.search))]
    worlds = [
        ai_world(places[0], d, say.words[2]),
        graphics_world(places[1]),
        search_world(places[2], d, say.words, say.asked),
    ]
    frames = VGroup(*[c.frame for c in cards])
    titles = VGroup(*[c.title for c in cards]).set_opacity(0.45)
    rules = VGroup(*[c.rule for c in cards])

    # السهم نفسه بينقسم تلاتة، وكل نسخة بتتحول لعالم (نسخ من غير updater)
    def ghost(mob):
        if isinstance(mob, MachVector):
            return VGroup(mob.line.copy(), mob.tip[0].copy())
        return mob.copy()

    copies = [ghost(v) for _ in worlds]
    shapes = [ghost(w.arrow) for w in worlds]
    scene.remove(v)
    scene.add(*copies)
    scene.play(
        FadeOut(grid, plus, times, heading), guide.express("neutral", 0.3),
        guide.fly_to(DOWN * 3.1, arc=0.3),
        FadeIn(frames), FadeIn(titles), FadeIn(rules),
        *[ReplacementTransform(c, s) for c, s in zip(copies, shapes)],
        *[FadeIn(w.parts) for w in worlds[1:2]],
        run_time=1.0,
    )
    scene.remove(*shapes)
    scene.add(*[w.arrow for w in worlds])

    # التلاتة بيتحركوا مع بعض
    worlds[1].start(scene)
    scene.play(
        *[a for w in worlds for a in w.enter],
        FadeIn(worlds[0].parts[2]), FadeIn(worlds[0].parts[3]), FadeIn(worlds[2].parts[:5]),
        run_time=1.2,
    )
    worlds[0].start(scene)

    # كل كارت بينوّر مع اسمه في الصوت
    def light(i):
        return [titles[i].animate.set_opacity(1).set_color(OPS),
                frames[i].animate.set_stroke(width=3, opacity=0.9)]

    wait_until(scene, t0, say.T_AI)
    scene.play(*light(0), run_time=0.4)
    wait_until(scene, t0, say.T_GFX)
    scene.play(*light(1), run_time=0.4)
    wait_until(scene, t0, say.T_SEARCH)
    scene.play(*light(2), run_time=0.3)
    worlds[2].match(scene, guide)

    # ============ 5. الحلقة الجاية ============
    set_pace(scene)
    wait_until(scene, t0, say.T_NEXT)
    for world in worlds:
        world.stop()
    shown = [m for w in worlds for m in (w.parts, w.arrow, w.extra)]
    scene.play(FadeOut(frames, titles, rules, *shown), guide.express("neutral", 0.3), run_time=0.7)
    scene.remove(*[m for w in worlds for m in w.parts], *shown)
    last = vector(O + LEFT * 1.8 + DOWN * 0.6, O + RIGHT * 1.8 + UP * 1.2, OBJ, stroke_width=9, tip_length=0.45)
    question = arabic(say.question, 60).move_to(UP * 2.2)
    soon = arabic(say.soon, 30, STONE_AXIS).move_to(DOWN * 2.7)
    scene.play(grow(last), run_time=0.9)
    scene.play(FadeIn(question, shift=DOWN * 0.3), guide.fly_to(RIGHT * 3.0 + UP * 0.4, arc=1.0), run_time=1.0)
    scene.play(guide.express("ask", 0.4))
    scene.play(FadeIn(soon), run_time=0.5)

    wait_until(scene, t0, say.T_END - 1.0)
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in existing], run_time=1.0)