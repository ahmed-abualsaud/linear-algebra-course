"""شبكة الإحداثيات الموحدة: خطوط رئيسية وفرعية بتتلاشى ناحية الأطراف."""

import numpy as np
from manim import *

from channel.palette import TEAL, TEAL_MUTED


def _line(a, b, color, width, opacity, fade):
    line = Line(a, b)
    if fade:
        line.set_sheen_direction(normalize(np.array(b) - np.array(a)))
        line.set_stroke([color] * 3, width, [opacity * 0.3, opacity, opacity * 0.3])
    else:
        line.set_stroke(color, width, opacity)
    return line


def make_grid(
    to_point,            # دالة (x, y) -> موضع على الشاشة
    x_range,
    y_range,
    color=TEAL,
    minor_color=TEAL_MUTED,
    width=2.2,
    opacity=0.95,
    subdivisions=2,      # 1 = من غير خطوط فرعية
    fade=True,
):
    """بترجع VGroup: الخطوط الفرعية الأول وفوقها الرئيسية (من غير خطي المحورين)."""
    minor, major = VGroup(), VGroup()
    n = max(1, subdivisions)

    for axis, (low, high) in enumerate((x_range, y_range)):
        for k in range(int(np.ceil(low * n)), int(np.floor(high * n)) + 1):
            if k == 0:
                continue
            v = k / n
            if axis == 0:
                a, b = to_point(v, y_range[0]), to_point(v, y_range[1])
            else:
                a, b = to_point(x_range[0], v), to_point(x_range[1], v)
            if k % n == 0:
                major.add(_line(a, b, color, width, opacity, fade))
            else:
                minor.add(_line(a, b, minor_color, width * 0.55, opacity * 0.7, fade))

    return VGroup(*minor, *major)


# ==============================================================
# شبكة النور: ستايل MACH-MATH للمستوى اللي بيحصل عليه تحويلات
# رئيسي متصل + بيني متقطع + نقط على الأعداد الصحيحة، والنور من نقطة الأصل
# ==============================================================
LIGHT_LINE = "#A46F3B"  # برونزي غامق
LIGHT_DOT = "#FFF9D2"
_LEVELS = 12


def _glow_level(x, y, radius):
    """من 0 (بعيد) لـ 1 (عند نقطة الأصل)."""
    return float(np.exp(-((0.8 * x) ** 2 + y ** 2) / radius ** 2))


class LightGrid(VGroup):
    """
    to_point(x, y): موضع على الشاشة قبل أي تحويل.
    الشرط المتقاربة في الإضاءة متجمعة في object واحد عشان الرندر يبقى سريع.
    """

    def __init__(self, to_point, x_range=(-12, 12), y_range=(-8, 8),
                 radius=4.6, major_width=1.6, minor_width=1.0, **kwargs):
        super().__init__(**kwargs)
        self.to_point = to_point
        self.origin = to_point(0, 0)

        # [مستوى الإضاءة][رئيسي / بيني]
        buckets = [[VMobject(), VMobject()] for _ in range(_LEVELS)]

        def add_line(a, b, is_major):
            a, b = np.array(a, float), np.array(b, float)
            length = np.linalg.norm(b - a)
            on, step = (0.34, 0.34) if is_major else (0.08, 0.17)
            s = 0.0
            while s < length - 1e-6:
                p = a + (b - a) * s / length
                q = a + (b - a) * min(s + on, length) / length
                level = int(_glow_level(*(p + q) / 2, radius) * (_LEVELS - 1) + 0.5)
                start, end = to_point(*p), to_point(*q)
                mob = buckets[level][0 if is_major else 1]
                mob.start_new_path(start)
                mob.add_line_to(end)
                s += step

        for axis, (low, high) in enumerate((x_range, y_range)):
            other = y_range if axis == 0 else x_range
            for k in range(2 * low, 2 * high + 1):
                if k == 0:
                    continue
                v = k / 2
                ends = [(v, other[0]), (v, other[1])] if axis == 0 else [(other[0], v), (other[1], v)]
                add_line(*ends, k % 2 == 0)

        # من الأقرب للأبعد
        self.line_levels = VGroup()
        for level in reversed(range(_LEVELS)):
            light = 0.18 + 0.82 * level / (_LEVELS - 1)
            major, minor = buckets[level]
            major.set_stroke(LIGHT_LINE, major_width, 0.85 * light).set_fill(opacity=0)
            minor.set_stroke(LIGHT_LINE, minor_width, 0.55 * light).set_fill(opacity=0)
            self.line_levels.add(VGroup(major, minor))

        self.dots = VGroup()
        self.coords = []
        rings = [VGroup() for _ in range(_LEVELS)]
        for i in range(x_range[0], x_range[1] + 1):
            for j in range(y_range[0], y_range[1] + 1):
                f = _glow_level(i, j, radius)
                dot = VGroup(
                    Dot(radius=0.06, color=LIGHT_DOT).set_opacity(0.07 * f),
                    Dot(radius=0.026, color=LIGHT_DOT).set_opacity(0.12 + 0.55 * f),
                ).move_to(to_point(i, j))
                self.dots.add(dot)
                self.coords.append((i, j))
                rings[int(f * (_LEVELS - 1) + 0.5)].add(dot)
        self.dot_levels = VGroup(*reversed(rings))

        self.add(self.line_levels, self.dots)
        self.set_z_index(-2)  # الشبكة خلفية دايماً، حتى وهي بتتحرك

    def spread(self, run_time=1.4):
        """النور بينتشر من نقطة الأصل لبرة."""
        steps = [
            AnimationGroup(FadeIn(lines), *([FadeIn(dots)] if len(dots) else []))
            for lines, dots in zip(self.line_levels, self.dot_levels)
        ]
        return LaggedStart(*steps, lag_ratio=0.12, run_time=run_time)

    def transform(self, matrix):
        """
        أنيميشنز التحويل الخطي: الخطوط بتتحوّل، والنقط بتتحرك من غير ما شكلها يتمط.
        استخدمها كده: scene.play(*grid.transform(M), run_time=2)
        """
        m = np.identity(3)
        m[:2, :2] = matrix
        moves = [
            dot.animate.move_to(self.origin + m @ (dot.get_center() - self.origin))
            for dot in self.dots
        ]
        return [ApplyMatrix(matrix, self.line_levels, about_point=self.origin), *moves]