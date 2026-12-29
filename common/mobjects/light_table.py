"""
جدول من نور: جسم زجاجي بانعكاس ولمعة بتلف (من MachTable) وفواصل ونقط نور جواه.
العمود 0 على اليمين (عربي)، أو على الشمال مع rtl=False.
"""

from manim import *
import numpy as np

from common.mobjects.tables import MachTable

LINE = "#A46F3B"
DOT = "#FFF9D2"
PAD = 0.14        # المسافة بين الفواصل وإطار الزجاج


class LightTable:
    def __init__(self, col_widths, row_heights, top=2.0, rtl=True):
        right = sum(col_widths) / 2
        self.xs = right - np.concatenate([[0], np.cumsum(col_widths)])
        if not rtl:  # الإنجليزي: العمود 0 على الشمال
            self.xs = -self.xs
        self.ys = top - np.concatenate([[0], np.cumsum(row_heights)])

    def center(self, row, col):
        return np.array([
            (self.xs[col] + self.xs[col + 1]) / 2,
            (self.ys[row] + self.ys[row + 1]) / 2,
            0.0,
        ])

    def cells(self, col, first, last, color):
        """إضاءة خفيفة لعمود من صف لصف."""
        width = abs(self.xs[col] - self.xs[col + 1])
        height = self.ys[first] - self.ys[last + 1]
        box = RoundedRectangle(width=width - 0.14, height=height - 0.14, corner_radius=0.22)
        box.set_stroke(color, 2, 0.55).set_fill(color, 0.07)
        box.move_to([(self.xs[col] + self.xs[col + 1]) / 2, self.ys[first] - height / 2, 0])
        return box.set_z_index(-1)

    def panel(self, last_row):
        """
        جسم الجدول من أول صف لحد last_row: إطار وزجاج وانعكاس ولمعة.
        اظهره بـ panel.construct(run_time)، وكبّره بـ grow(panel, last_row).
        """
        width = abs(self.xs[0] - self.xs[-1]) + 2 * PAD
        height = self.ys[0] - self.ys[last_row + 1] + 2 * PAD
        panel = MachTable(1, 1, width=width, height=height, border_opacity=0.6, border_width=2.0,
                          shimmer_speed=11.0, shimmer_radius=0.03, reflection_offset=0.1,
                          # من غير حشو غامق: لون خفيف بس. الحشو المعتم كان بيغطي على
                          # الخطوط والكلام لما مانيم يعيد رسمه فوقهم
                          fill_opacity=0.0, glass_opacity=0.045)
        panel.shift([(self.xs[0] + self.xs[-1]) / 2, (self.ys[0] + self.ys[last_row + 1]) / 2, 0])
        for part in (panel.floor_reflection_group, panel.table, panel.glass):
            part.set_z_index(-5)
        # اللمعة بتتحرك كل فريم، فلازم تبقى برة جسم الجدول: لو جواه، مانيم
        # بيعيد رسم الزجاج فوق الكلام، والعناصر تبان بتنور وتطفي
        panel.remove(panel.light_group)
        return panel

    def grow(self, panel, last_row):
        """يمدّ الزجاج لصف جديد (اللمعة بتمشي على الإطار الجديد لوحدها)."""
        target = self.panel(last_row)
        return AnimationGroup(
            Transform(panel.floor_reflection_group, target.floor_reflection_group),
            Transform(panel.table, target.table),
            Transform(panel.glass, target.glass),
        )

    def rows(self, first, last):
        """الفواصل ونقط التقاطع للصفوف من first لـ last، عشان ترسمها على مراحل."""
        left, right = self.xs[-1], self.xs[0]
        levels = list(range(max(first, 1), last + 1))       # الإطار الخارجي من الـ panel
        lines = VGroup()
        for i in levels:
            color, width, opacity = (DOT, 2.2, 0.85) if i == 1 else (LINE, 1.8, 0.65)
            lines.add(Line([right, self.ys[i], 0], [left, self.ys[i], 0])
                      .set_stroke(color, width, opacity))
        for x in self.xs[1:-1]:
            lines.add(Line([x, self.ys[first], 0], [x, self.ys[last + 1], 0]).set_stroke(LINE, 1.8, 0.65))
        dots = VGroup(*[
            VGroup(Dot([x, self.ys[i], 0], radius=0.075, color=DOT, fill_opacity=0.18),
                   Dot([x, self.ys[i], 0], radius=0.028, color=DOT))
            for x in self.xs[1:-1] for i in levels
        ])
        return lines.set_z_index(-2), dots.set_z_index(-2)

    @staticmethod
    def draw(lines, dots, run_time=1.4):
        return AnimationGroup(
            LaggedStart(*[GrowFromCenter(l) for l in lines], lag_ratio=0.08),
            LaggedStart(*[FadeIn(d, scale=2.5) for d in dots], lag_ratio=0.04),
            run_time=run_time,
        )