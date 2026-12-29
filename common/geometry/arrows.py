"""
أساس كل الأسهم والمحاور: سمك ثابت ورأس ثابت مهما السهم طال أو قصر.
شكل الرأس مأخوذ من سهم النشاب: مشقوق، بحافة عاجية ولمعة على العود.
"""

import numpy as np
from manim import *

from channel.palette import COPPER_TERRA, IVORY_WHITE

# نسب رأس سهم النشاب (بالنسبة لطول الرأس)
HALF_WIDTH = 0.46
NOTCH = 0.77


class MachArrow(VGroup):
    """
    السهم متعرّف بطرفيه (spine خط مخفي). أي تحويل بيحرك الطرفين،
    وبعدها الشكل بيترسم من جديد بنفس السمك ونفس حجم الرأس.
    """

    def __init__(
        self,
        start=ORIGIN,
        end=RIGHT,
        color=COPPER_TERRA,
        stroke_width=4.0,
        tip_length=0.26,
        tip_angle=None,
        show_pivot=False,
        pivot_radius=0.045,
        double=False,      # رأس في الطرفين (للمحاور)
        shaft=True,        # False = رأس بس
        fletch=False,      # ريش في الذيل زي سهم النشاب
        shine=True,
        shrink=True,       # صغّر الرأس لما السهم يبقى أقصر منه
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.thickness = stroke_width
        self.tip_length = tip_length
        self.half_ratio = HALF_WIDTH if tip_angle is None else np.tan(tip_angle) * 0.72
        self.pivot_radius = pivot_radius
        self.double, self.has_shaft, self.shrink = double, shaft, shrink

        self.spine = Line(np.array(start, dtype=float), np.array(end, dtype=float))
        self.spine.set_stroke(opacity=0)
        self.line = VMobject().set_stroke(color, stroke_width)
        self.shine = VMobject().set_stroke(IVORY_WHITE, stroke_width * 0.22, opacity=0.65 if shine else 0)
        self.fletching = VGroup(*[self._face(color) for _ in range(2 if fletch else 0)])
        self.tip = self._make_head(color)
        self.tail_tip = self._make_head(color) if double else VGroup()
        self.add(self.spine, self.line, self.shine, self.fletching, self.tip, self.tail_tip)

        self.pivot = None
        if show_pivot:
            self.pivot = self._make_pivot(color)
            self.add(self.pivot)

        self.redraw()
        self.add_updater(lambda m: m.redraw())

    # ---------------- أجزاء قابلة للتغيير في 3D ----------------
    def _face(self, color):
        face = VMobject().set_fill(color, opacity=1.0)
        return face.set_stroke(IVORY_WHITE, width=0.9, opacity=0.8)

    def _make_head(self, color):
        return VGroup(self._face(color))

    def _make_pivot(self, color):
        return Dot(radius=self.pivot_radius, color=color)

    def _normals(self, u):
        n = np.cross(OUT, u)
        length = np.linalg.norm(n)
        return [n / length if length > 1e-6 else UP]

    # ---------------- الرسم ----------------
    def _draw_head(self, head, point, u, size):
        for face, n in zip(head, self._normals(u)):
            w = n * size * self.half_ratio
            face.set_points_as_corners(
                [point, point - u * size + w, point - u * size * NOTCH,
                 point - u * size - w, point]
            )

    def redraw(self):
        a, b = self.spine.get_start(), self.spine.get_end()
        vector = b - a
        length = np.linalg.norm(vector)
        u = vector / length if length > 1e-8 else RIGHT

        size = self.tip_length
        if self.shrink:
            heads = 2 if self.double else 1
            size = min(size, length / heads * 0.7)

        head_base = u * size * NOTCH * 0.95
        tail = a + head_base if self.double else a
        front = b - head_base
        if not self.has_shaft or length < 1e-8:
            tail = front = a

        self.spine.set_stroke(opacity=0)  # يفضل مخفي حتى بعد set_opacity
        self.line.set_points_as_corners([tail, front])
        self.shine.set_points_as_corners([tail, front])
        self.line.stroke_width = self.thickness
        self.shine.stroke_width = self.thickness * 0.22

        self._draw_head(self.tip, b, u, size)
        if self.double:
            self._draw_head(self.tail_tip, a, -u, size)

        for face, sign in zip(self.fletching, (1, -1)):
            w = self._normals(u)[0] * sign * size * 0.55
            face.set_points_as_corners(
                [a + u * size * 1.5, a + u * size * 0.95 + w, a + u * size * 0.15 + w,
                 a + u * size * 0.7, a + u * size * 1.5]
            )

        if self.pivot is not None:
            self.pivot.scale(2 * self.pivot_radius / max(self.pivot.width, 1e-6))
            self.pivot.move_to(a)
        return self

    # ---------------- الطرفين والتحويلات ----------------
    @property
    def start(self):
        return self.spine.get_start()

    @property
    def end(self):
        return self.spine.get_end()

    def get_start(self):
        return self.spine.get_start()

    def get_end(self):
        return self.spine.get_end()

    def put_start_and_end_on(self, start, end):
        self.spine.set_points_as_corners(
            [np.array(start, dtype=float), np.array(end, dtype=float)]
        )
        return self.redraw()

    def apply_points_function_about_point(self, *args, **kwargs):
        # scale / stretch / rotate / ApplyMatrix كلهم بيعدوا من هنا
        super().apply_points_function_about_point(*args, **kwargs)
        if hasattr(self, "pivot"):
            self.redraw()
        return self

    def animate_to(self, start=None, end=None):
        """أنيميشن تغيير الطرفين: الرأس ثابت في كل فريم، حتى وهو بيلف."""
        a0, b0 = self.start.copy(), self.end.copy()
        a1 = a0 if start is None else np.array(start, dtype=float)
        b1 = b0 if end is None else np.array(end, dtype=float)
        return UpdateFromAlphaFunc(
            self,
            lambda m, t: m.put_start_and_end_on(a0 + (a1 - a0) * t, b0 + (b1 - b0) * t),
        )


class MachHead(MachArrow):
    """رأس سهم بس (للمحاور): حجمه ثابت مهما المحور اتمدد."""

    def __init__(self, point, direction, color, tip_length=0.2, **kwargs):
        u = np.array(direction, dtype=float)
        u /= np.linalg.norm(u)
        point = np.array(point, dtype=float)
        super().__init__(
            point - u * 0.5, point, color=color, tip_length=tip_length,
            shaft=False, shine=False, shrink=False, **kwargs,
        )


class _Crossed:
    """رأس مجسم من وجهين متعامدين عشان يبان من أي زاوية كاميرا."""

    def _make_head(self, color):
        return VGroup(self._face(color), self._face(color))

    def _normals(self, u):
        ref = RIGHT if abs(u[2]) > 0.9 else OUT
        p1 = np.cross(u, ref)
        p1 /= np.linalg.norm(p1)
        return [p1, np.cross(u, p1)]


class MachArrow3D(_Crossed, MachArrow):
    def _make_pivot(self, color):
        return Dot3D(radius=self.pivot_radius, color=color)


class MachHead3D(_Crossed, MachHead):
    pass