"""فكرة "شيء + عمليات": الألوان والنصوص والدايرتين المشتركين بين مشاهد المقارنة."""

from manim import *

from channel.palette import GOLD_LIGHT, IVORY_WHITE, COPPER_TERRA, STONE_AXIS
from channel.latex import mach_math_template
from common.mobjects.effects import glow_dot

OBJ = COPPER_TERRA  # الشيء اللي بندرسه
OPS = GOLD_LIGHT    # العمليات اللي بنطبقها عليه


def obj(word):
    return f'<span foreground="{OBJ}">{word}</span>'


def ops(word):
    return f'<span foreground="{OPS}">{word}</span>'


def arabic(markup, size, color=IVORY_WHITE):
    return MarkupText(markup, font="Cairo", weight=BOLD, font_size=size, color=color)


def math(tex, size=48, color=IVORY_WHITE):
    return MathTex(tex, tex_template=mach_math_template, font_size=size, color=color)


def concept_node(title, detail, color, x):
    ring = Circle(radius=1.35, color=color, stroke_width=3).set_fill(color, 0.07)
    inside = VGroup(arabic(title, 38, color), detail).arrange(DOWN, buff=0.25)
    if inside.width > 2.05:          # الكلمة الطويلة (Operations) ما تلمسش الدايرة
        inside.scale_to_fit_width(2.05)
    return VGroup(ring, inside.move_to(ring)).move_to(RIGHT * x + DOWN * 0.3)


def show_concept(scene, thing_title, thing_tex, ops_tex, dot_color, actions_title="العمليات", d=1,
                 shift=ORIGIN):
    """d=1 عربي (الشيء يمين)، d=-1 إنجليزي (الشيء شمال). shift: لو فيه كلام فوق الدايرتين."""
    thing = concept_node(thing_title, math(thing_tex, 34), OBJ, 2.7 * d)
    actions = concept_node(actions_title, math(ops_tex, 36), OPS, -2.7 * d)
    VGroup(thing, actions).shift(shift)
    link = link_between(actions, thing, d)
    scene.play(GrowFromCenter(thing), GrowFromCenter(actions), run_time=0.9)
    scene.play(Create(link), run_time=0.5)
    pulse = glow_dot(dot_color, 0.07).move_to(link.get_start())
    scene.play(MoveAlongPath(pulse, link), run_time=0.9)
    scene.play(FadeOut(pulse), Indicate(thing, color=OBJ, scale_factor=1.08), run_time=0.8)
    return VGroup(thing, actions, link)


def link_between(actions, thing, d=1):
    ends = (actions.get_right(), thing.get_left()) if d > 0 else (actions.get_left(), thing.get_right())
    return Line(*ends, color=STONE_AXIS, stroke_width=3)


def bridge_layout(title="الجبر الخطي", mark="؟", d=1):
    """
    آخر كادر في المشهد السادس = أول كادر في السابع (انتقال من غير قطع).
    الأسماء "lg-..." هي اللي بيها المشهد السابع بيلاقي العناصر.
    """
    title = arabic(title, 46).to_edge(UP, buff=0.6)
    thing = concept_node(mark, math(r"\cdots", 34), OBJ, 2.7 * d)
    actions = concept_node(mark, math(r"\cdots", 34), OPS, -2.7 * d)
    link = link_between(actions, thing, d)
    parts = title, thing, actions, link
    for part, name in zip(parts, ("lg-title", "lg-thing", "lg-actions", "lg-link")):
        part.name = name
    return parts