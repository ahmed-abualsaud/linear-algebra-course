"""
لقطة الختام الثابتة: آخر حاجة في كل حلقة، والأوترو بيبدأ من آخر فريم فيها.

    PYTHONPATH=. manim -qk channel/brand/closing.py ClosingAR      (أو ClosingEN / ByeAR / ByeEN)

في آخر أي حلقة:   from channel.brand.closing import play_closing;  play_closing(self, "ar")
                  والوداع القصير:  play_closing(self, "ar", "bye")
(بتخلي الشاشة تختفي، والنقطة تنط وتبتسم وتودّع، وبعدين تثبت.)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *

from channel.palette import GOLD_LIGHT, GOLD_MUTED, IVORY_WHITE
from channel.point import MachPoint

NIGHT = "#0B0904"
WORDS = {
    "next": {"ar": "أشوفكم في الحلقة الجاية", "en": "See you in the next episode"},
    "bye":  {"ar": "مع السلامة", "en": "Goodbye"},
}


def _ground():
    """خلفية القناة: ليل وشبكة خافتة."""
    night = Rectangle(width=config.frame_width + 1, height=config.frame_height + 1)
    night.set_fill(NIGHT, 1).set_stroke(width=0)
    grid = NumberPlane(
        x_range=(-8, 8, 1), y_range=(-5, 5, 1),
        background_line_style={"stroke_color": GOLD_MUTED, "stroke_width": 1, "stroke_opacity": 0.18},
        axis_config={"stroke_opacity": 0},
    )
    return Group(night, grid)


def play_closing(scene, lang="ar", words="next"):
    ground = _ground()
    old = list(scene.mobjects)
    for mob in old:
        mob.clear_updaters()
    scene.play(*[FadeOut(mob) for mob in old], FadeIn(ground), run_time=0.7)
    scene.clear()
    scene.add(ground)

    # alive=False: من غير طفو ولا رمش، عشان آخر فريم يطلع هو هو في كل مرة
    point = MachPoint(color=GOLD_LIGHT, radius=0.8, alive=False).move_to(UP * 0.5)
    font = "Cairo" if lang == "ar" else "DejaVu Sans"      # Cairo: خط العربي في باقي الفيديو
    text = Text(WORDS[words][lang], font=font, color=IVORY_WHITE).scale(0.8).move_to(DOWN * 1.9)
    scene.play(FadeIn(point, scale=0.3), run_time=0.5)
    scene.play(point.hop(height=0.7, run_time=0.75))
    scene.play(point.express("aha", run_time=0.5))
    scene.play(FadeIn(text, shift=UP * 0.2), run_time=0.6)
    scene.wait(1.2)


class ClosingAR(Scene):
    def construct(self):
        play_closing(self, "ar")


class ClosingEN(Scene):
    def construct(self):
        play_closing(self, "en")


class ByeAR(Scene):
    def construct(self):
        play_closing(self, "ar", "bye")


class ByeEN(Scene):
    def construct(self):
        play_closing(self, "en", "bye")