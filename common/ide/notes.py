"""مربع الكلام والملخص (أسفل يمين)."""
from manim import DOWN, ORIGIN, FadeIn, FadeOut, VGroup

from .panel import CENTERS, H_BOTTOM, W


class Notes:
    def __init__(self, scene, offset=ORIGIN):
        self.scene, self.group = scene, VGroup()
        self.pos = CENTERS["notes"] + DOWN * 0.1 + offset  # تحت شريط التاب

    def show(self, *mobs):
        new = VGroup(*mobs).arrange(DOWN, buff=0.18)
        if new.width > W - 0.4:
            new.scale_to_fit_width(W - 0.4)
        if new.height > H_BOTTOM - 0.75:
            new.scale_to_fit_height(H_BOTTOM - 0.75)
        new.move_to(self.pos)
        self.scene.play(FadeOut(self.group), FadeIn(new), run_time=0.6)
        self.group = new