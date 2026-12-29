"""محرر الكود بشكل VS Code: تاب الملف، المسار، أرقام السطور، السطر الحالي، وتلوين الكود."""
from manim import LEFT, RIGHT, Rectangle, VGroup

from .code_pane import CodePane
from .panel import ACTIVITY_W, TAB_H, W, _at, _rect
from .theme import ACTIVE_LINE, CORAL, DIM, EDITOR, GOLD_LIGHT, TXT, mono, syntax_colors


class IDE(CodePane):
    INDENT = ACTIVITY_W + 0.55
    TOP, ROWS = 0.88, 17    # مسافة تحت سطر المسار

    def __init__(self, scene, filename="main.py", rows=None):
        super().__init__(scene, "ide", rows)
        self.number = 0
        name = mono(filename, 10.5, TXT)
        tab_w = name.width + 0.75
        tab = _rect("ide", ACTIVITY_W, 0.02, tab_w, TAB_H, EDITOR)
        accent = _rect("ide", ACTIVITY_W, 0.02, tab_w, 0.035, GOLD_LIGHT)
        py = mono("py", 9, CORAL).move_to(_at("ide", ACTIVITY_W + 0.2, 0.2))
        name.move_to(_at("ide", ACTIVITY_W + 0.38 + name.width / 2, 0.2))
        close = mono("×", 11, DIM).move_to(_at("ide", ACTIVITY_W + tab_w - 0.16, 0.19))
        crumbs = mono(f"linear-algebra-course > {filename}", 8.5, DIM)
        crumbs.move_to(_at("ide", ACTIVITY_W + 0.18 + crumbs.width / 2, 0.5))
        self.header = VGroup(tab, accent, py, name, close, crumbs)
        self.cursor_line = Rectangle(width=W - ACTIVITY_W - 0.08, height=self.STEP, stroke_width=0,
                                     fill_color=ACTIVE_LINE, fill_opacity=0.55)
        self.cursor_line.move_to([self.left - 0.52, self.top, 0], aligned_edge=LEFT)
        scene.add(self.header, self.cursor_line)

    def decorate(self, y):
        self.number += 1
        self.cursor_line.set_y(y)
        num = mono(str(self.number), 10, DIM)
        if self.lines:                       # رقم السطر الحالي بس هو المنوّر
            self.lines[-1][0].set_color(DIM)
        num.set_color(GOLD_LIGHT)
        return VGroup(num.move_to([self.left - 0.2, y, 0], aligned_edge=RIGHT))

    def paint(self, line, text, color):
        colors = syntax_colors(text)
        glyphs = line.submobjects
        if len(glyphs) != len(colors):       # نسخ Manim اللي بتعدّ المسافات كحروف
            it = iter(colors)
            colors = [TXT if ch.isspace() else next(it, TXT) for ch in text]
        for glyph, c in zip(glyphs, colors):
            glyph.set_color(c)