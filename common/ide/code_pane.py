"""الأساس المشترك للمحرر والتيرمنال: كتابة سطر سطر مع scroll."""
import numpy as np
from manim import (
    LEFT, RIGHT, UP, AddTextLetterByLetter, FadeIn, FadeOut, Rectangle, VGroup,
    VectorizedPoint,
)

from .panel import ACTIVITY_W, CENTERS, HEIGHT, W
from .theme import TXT, mono


class CodePane:
    STEP, SIZE = 0.232, 12.5
    TOP, INDENT, ROWS = 0.7, ACTIVITY_W + 0.18, 18

    def __init__(self, scene, key, rows=None):
        self.scene, self.rows, self.lines = scene, rows or self.ROWS, []
        c = CENTERS[key]
        self.left = c[0] - W / 2 + self.INDENT
        self.top = c[1] + HEIGHT[key] / 2 - self.TOP
        self.right = c[0] + W / 2 - 0.15
        self.char_w = mono("M" * 20, self.SIZE).width / 20

    # تخصصها كل نافذة
    def decorate(self, y):
        """عناصر جنب السطر (رقم السطر مثلاً) أو تحديد السطر الحالي."""
        return VGroup()

    def paint(self, line, text, color):
        line.set_color(color)

    def type(self, text, color=TXT, instant=False):
        if len(self.lines) == self.rows:
            first = self.lines.pop(0)
            self.scene.play(FadeOut(first),
                            *[m.animate.shift(UP * self.STEP) for m in self.lines],
                            run_time=0.15)
        y = self.top - len(self.lines) * self.STEP
        extra = self.decorate(y)
        self.scene.add(extra)
        body = text.strip()
        line = VectorizedPoint([self.left, y, 0])
        if body:
            line = mono(body, self.SIZE, TXT)
            self.paint(line, body, color)
            indent = (len(text) - len(text.lstrip())) * self.char_w
            max_w = self.right - self.left - indent
            if line.width > max_w:
                line.scale_to_fit_width(max_w)
            line.move_to([self.left + indent, y, 0], aligned_edge=LEFT)
            if instant:
                self.scene.play(FadeIn(line), run_time=0.2)
            else:
                self.scene.play(AddTextLetterByLetter(line, time_per_char=0.025))
        # رقم السطر والكود مجموعة واحدة عشان يتحركوا مع بعض
        self.scene.remove(extra, line)
        group = VGroup(extra, line)
        self.scene.add(group)
        self.lines.append(group)

    def block(self, texts, **kw):
        for t in texts:
            self.type(t, **kw)