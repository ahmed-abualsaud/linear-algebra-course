"""التيرمنال: prompt بهوية القناة، مؤشر كتابة، وخط جانبي للنتيجة."""
from manim import RIGHT, Rectangle, VGroup

from .code_pane import CodePane
from .theme import CORAL, DIM, GOLD_LIGHT, TEAL, TXT

USER, ARROW = "mach-math", "❯"


class Terminal(CodePane):
    TOP, ROWS = 0.72, 6

    def __init__(self, scene, rows=None):
        super().__init__(scene, "term", rows)
        self.is_output = False
        self.cursor = Rectangle(width=0.085, height=0.17, stroke_width=0,
                                fill_color=GOLD_LIGHT, fill_opacity=0.9)

    def decorate(self, y):
        """شريط رفيع على شمال سطور النتيجة، بيتحرك معاها في الـ scroll."""
        if not self.is_output:
            return VGroup()
        bar = Rectangle(width=0.035, height=self.STEP, stroke_width=0,
                        fill_color=DIM, fill_opacity=0.7)
        return VGroup(bar.move_to([self.left - 0.09, y, 0]))

    def paint(self, line, text, color):
        line.set_color(color)
        if not text.startswith(f"{USER} {ARROW}"):
            return
        # ألوان الـ prompt: اسم القناة، ثم السهم، ثم الأمر
        colors = [TEAL] * len(USER) + [CORAL]
        glyphs = line.submobjects
        if len(glyphs) == len(text):          # نسخ Manim اللي بتعدّ المسافات كحروف
            colors = [TEAL] * len(USER) + [TXT, CORAL]
        for glyph, c in zip(glyphs, colors):
            glyph.set_color(c)

    def type(self, text, color=TXT, instant=False):
        self.scene.remove(self.cursor)
        super().type(text, color, instant)
        line = self.lines[-1][1]
        self.cursor.next_to(line, RIGHT, buff=0.06).set_y(self.top - (len(self.lines) - 1) * self.STEP)
        if self.cursor.get_right()[0] > self.right:
            self.cursor.align_to([self.right, 0, 0], RIGHT)
        self.scene.add(self.cursor)

    def command(self, cmd):
        self.is_output = False
        self.type(f"{USER} {ARROW} {cmd}", GOLD_LIGHT)

    def output(self, lines, color=TXT):
        self.is_output = True
        self.block(lines, color=color, instant=True)
        self.is_output = False