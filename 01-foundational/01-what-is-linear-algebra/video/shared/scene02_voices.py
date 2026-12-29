"""
آخر لقطة في المشهد الثاني: تلات ناس كل واحد بيقولها بطريقته،
والتلاتة بيصبوا في نفس الفكرة: شيء + عمليات. كله بيظهر مع بعض.
"""

import re
from types import SimpleNamespace

from manim import *

from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, TEAL, STONE_AXIS
from channel.point import MachPoint
from common.mobjects.concept import OBJ, OPS, arabic, math, concept_node, link_between
from common.mobjects.effects import glow_dot

SPREAD, BUBBLE_Y, FACE_Y = 4.65, 2.62, 1.12
BUBBLE_W, BUBBLE_H = 4.3, 1.45
HUB = DOWN * 0.12


def two_lines(markup):
    """
    الجملة على سطرين متوازنين (ويفضّل الكسر بعد الفاصلة) من غير ما نكسر الـ span.
    المقارنة بطول الحروف، عشان تشتغل للعربي والإنجليزي من غير ما نعدل السكريبت.
    """
    words = [""]
    for opening, inside, plain in re.findall(r"(<span[^>]*>)(.*?)</span>|([^<]+)", markup):
        for i, piece in enumerate((inside or plain).split(" ")):
            if i:
                words.append("")
            if piece:
                words[-1] += f"{opening}{piece}</span>" if opening else piece
    bare = [re.sub(r"<[^>]*>", "", w) for w in words]

    def cost(i):
        longest = max(len(" ".join(bare[:i])), len(" ".join(bare[i:])))
        return longest - (6 if bare[i - 1].endswith(("،", ",")) else 0)

    cut = min(range(1, len(words)), key=cost)
    return " ".join(words[:cut]) + "\n" + " ".join(words[cut:])


def bubbles_for(phrases, xs, tones):
    """التلات فقاعات بنفس حجم الخط."""
    texts = [arabic(two_lines(t), 25) for t in phrases]
    fit = min(1.0, (BUBBLE_W - 0.45) / max(t.width for t in texts))
    shown = VGroup()
    for text, x, tone in zip(texts, xs, tones):
        box = RoundedRectangle(width=BUBBLE_W, height=BUBBLE_H, corner_radius=0.32).move_to([x, BUBBLE_Y, 0])
        base = box.get_bottom()
        tail = Polygon(base + LEFT * 0.16, base + DOWN * 0.24, base + RIGHT * 0.16)
        shape = Union(box, tail).set_stroke(tone, 2, 0.6).set_fill(tone, 0.055)
        shown.add(VGroup(shape, text.scale(fit).move_to(box)))
    return shown


def thread(start, end, color, opacity=0.4):
    """خيط ناعم نازل من فوق لتحت."""
    bend = DOWN * 0.5 * (start[1] - end[1])
    return CubicBezier(start, start + bend, end - bend, end).set_stroke(color, 2.2, opacity)


def voices(say, d):
    xs = (d * SPREAD, 0.0, -d * SPREAD)                       # بترتيب القراءة
    tones = (GOLD_LIGHT, TEAL, IVORY_WHITE)
    bubbles = bubbles_for(say.phrases, xs, tones)
    faces = [MachPoint(c, radius=0.23).shift([x, FACE_Y, 0]) for x, c in zip(xs, tones)]

    thing = concept_node(say.numbers, math(r"1,\;2,\;3,\;\dots", 34), OBJ, 2.7 * d)
    actions = concept_node(say.operations, math(r"+\;\; -\;\; \times\;\; \div", 36), OPS, -2.7 * d)
    VGroup(thing, actions).shift(DOWN * 1.65)
    link = link_between(actions, thing, d)

    threads = VGroup(*[thread(np.array([x, FACE_Y - 0.38, 0]), HUB, c, 0.35) for x, c in zip(xs, tones)])
    forks = VGroup(*[thread(HUB, node[0].get_top(), color, 0.6) for node, color in ((thing, OBJ), (actions, OPS))])
    hub = VGroup(
        Circle(radius=0.16).set_stroke(GOLD_BRIGHT, 2, 0.8).set_fill(BLACK, 1),
        Dot(radius=0.055, color=GOLD_BRIGHT),
    ).move_to(HUB)

    def enter(scene, run_time=1.4):
        scene.play(
            *[FadeIn(b, shift=DOWN * 0.2) for b in bubbles],
            *[FadeIn(f) for f in faces],
            *[Create(t) for t in threads], *[Create(f) for f in forks],
            FadeIn(hub, scale=0.5),
            GrowFromCenter(thing), GrowFromCenter(actions), Create(link),
            run_time=run_time,
        )

    def flow(scene):
        """الكلام بينزل من التلاتة، يتجمع، ويتفرز: شيء وعمليات."""
        words = [glow_dot(GOLD_BRIGHT, 0.06).move_to(t.get_start()) for t in threads]
        scene.play(*[MoveAlongPath(w, t) for w, t in zip(words, threads)], run_time=1.3)
        parts = [glow_dot(color, 0.075).move_to(HUB) for color in (OBJ, OPS)]
        scene.remove(*words)
        scene.play(Flash(HUB, color=GOLD_BRIGHT, line_length=0.18, flash_radius=0.26), run_time=0.5)
        scene.play(*[MoveAlongPath(p, f) for p, f in zip(parts, forks)], run_time=0.9)
        scene.remove(*parts)
        scene.play(
            Indicate(thing, color=OBJ, scale_factor=1.08), Indicate(actions, color=OPS, scale_factor=1.08),
            *[f.express("aha", 0.5) for f in faces],
            run_time=1.0,
        )
        pulse = glow_dot(GOLD_BRIGHT, 0.07).move_to(link.get_start())
        scene.play(MoveAlongPath(pulse, link), run_time=1.0)
        scene.remove(pulse)

    return SimpleNamespace(enter=enter, flow=flow, faces=faces)