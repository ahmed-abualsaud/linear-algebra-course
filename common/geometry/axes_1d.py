"""محور البعد الواحد."""

import numpy as np
from manim import *

from .arrows import MachHead

from channel.palette import (
    GOLD_LIGHT,
    GOLD_BRIGHT,
    IVORY_WHITE,
)


class MachAxes1D(VGroup):
    """
    نظام الإحداثيات في بُعد واحد (1D) الرسمي لقناة MACH-MATH.
    
    مصمم خصيصاً للتحول السينمائي السلس إلى MachAxes2D (2D):
    - محور X متصل ولامع بأسهم متماثلة في الطرفين.
    - تدريج رئيسي وفرعي (Major & Minor Ticks) متطابق مع النسخة ثنائية الأبعاد.
    - أرقام التدريج مع تمييز نقطة الأصل (0) بنقطة ذهبية مشعة.
    - دالة تحويل إحداثيات ديناميكية c2p(x) تتبع الـ shift و move_to بدقة 100%.
    """

    def __init__(
        self,
        center=ORIGIN,
        x_length=7.2,
        grid_step=0.55,

        # Coordinate range
        x_range=None,

        # Main axis
        axis_color=GOLD_LIGHT,
        axis_width=2.2,
        axis_opacity=0.90,

        # Major tick marks
        show_ticks=True,
        tick_length=0.09,
        tick_width=1.5,
        tick_color=GOLD_LIGHT,
        tick_opacity=0.90,

        # Minor tick marks
        show_minor_ticks=True,
        minor_ticks_per_interval=9,
        minor_tick_length=0.045,
        minor_tick_width=1.0,
        minor_tick_color=GOLD_LIGHT,
        minor_tick_opacity=0.70,

        # Numeric labels
        show_numbers=True,
        number_color=IVORY_WHITE,
        number_font_size=17,
        number_opacity=0.92,
        number_buff=0.14,
        show_zero_label=True,
        zero_color=GOLD_BRIGHT,

        # Origin
        show_origin=True,
        origin_radius=0.075,
        origin_color=GOLD_BRIGHT,

        # X axis label
        show_axis_label=True,
        axis_label_color=GOLD_BRIGHT,
        axis_label_font_size=24,
        axis_label_buff=0.20,

        **kwargs,
    ):
        super().__init__(**kwargs)

        self.center = np.array(center, dtype=float)
        self.x_length = float(x_length)
        self.grid_step = float(grid_step)

        if self.x_length <= 0:
            raise ValueError("x_length must be greater than zero.")
        if self.grid_step <= 0:
            raise ValueError("grid_step must be greater than zero.")

        cx, cy, cz = self.center

        # ----------------------------------------------------------
        # 1. حساب النطاق (Range)
        # ----------------------------------------------------------
        if x_range is None:
            half_x_steps = int(np.floor(self.x_length / (2 * self.grid_step) + 1e-8))
            self.x_range = (-half_x_steps, half_x_steps)
        else:
            self.x_range = (x_range[0], x_range[1])

        self.x_min = cx + self.x_range[0] * self.grid_step
        self.x_max = cx + self.x_range[1] * self.grid_step
        self.x_length = self.x_max - self.x_min

        self.axis_line = VGroup()
        self.ticks = VGroup()
        self.minor_ticks = VGroup()
        self.labels = VGroup()
        self.origin = VGroup()
        self.axis_label = VGroup()

        # ----------------------------------------------------------
        # 2. خط المحور X ورؤوس الأسهم المتماثلة
        # ----------------------------------------------------------
        self.x_axis = Line(
            [self.x_min, cy, cz],
            [self.x_max, cy, cz],
            color=axis_color,
            stroke_width=axis_width,
            stroke_opacity=axis_opacity,
            buff=0,
        )

        def make_arrowhead(tip, direction):
            head = MachHead(tip, direction, axis_color, tip_length=0.2)
            head.tip.set_fill(opacity=axis_opacity)
            return head

        self.arrowheads = VGroup(
            make_arrowhead([self.x_min, cy, cz], LEFT),
            make_arrowhead([self.x_max, cy, cz], RIGHT),
        )

        self.axis_line.add(self.x_axis, self.arrowheads)
        self._x_ends = ((self.x_min - cx) / self.grid_step, (self.x_max - cx) / self.grid_step)

        # ----------------------------------------------------------
        # 3. اسم المحور X
        # ----------------------------------------------------------
        if show_axis_label:
            self.x_label = MathTex(
                "X",
                color=axis_label_color,
                font_size=axis_label_font_size,
            )
            self.x_label.move_to(
                np.array([self.x_max, cy, cz]) + RIGHT * axis_label_buff
            )
            self.axis_label.add(self.x_label)

        # ----------------------------------------------------------
        # 4. التدريج الرئيسي والأرقام (Major Ticks & Numbers)
        # ----------------------------------------------------------
        x_start = int(np.ceil(self.x_range[0]))
        x_end = int(np.floor(self.x_range[1]))

        for i in range(x_start, x_end + 1):
            point = cx + i * self.grid_step * RIGHT + cy * UP + cz * OUT

            if show_ticks:
                self.ticks.add(
                    Line(
                        point + UP * tick_length / 2,
                        point + DOWN * tick_length / 2,
                        color=tick_color,
                        stroke_width=tick_width,
                        stroke_opacity=tick_opacity,
                    )
                )

            if show_numbers and i != 0:
                label = Text(
                    str(i),
                    font_size=number_font_size,
                    color=number_color,
                ).set_opacity(number_opacity)
                label.next_to(point, DOWN, buff=number_buff)
                self.labels.add(label)

        # رقم الصفر
        if show_numbers and show_zero_label:
            zero = Text("0", font_size=number_font_size, color=zero_color)
            zero.next_to(np.array([cx, cy, cz]), DOWN + LEFT, buff=number_buff)
            self.labels.add(zero)

        # ----------------------------------------------------------
        # 5. التدريج الفرعي (Minor Ticks)
        # ----------------------------------------------------------
        if show_minor_ticks and minor_ticks_per_interval > 0:
            sub = minor_ticks_per_interval + 1
            for i in range(x_start, x_end):
                for j in range(1, sub):
                    x_coord = i + j / sub
                    point = cx + x_coord * self.grid_step * RIGHT + cy * UP + cz * OUT
                    self.minor_ticks.add(
                        Line(
                            point + UP * minor_tick_length / 2,
                            point + DOWN * minor_tick_length / 2,
                            color=minor_tick_color,
                            stroke_width=minor_tick_width,
                            stroke_opacity=minor_tick_opacity,
                        )
                    )

        # ----------------------------------------------------------
        # 6. نقطة الأصل (Origin Dot)
        # ----------------------------------------------------------
        self.origin_dot = Dot(
            self.center,
            radius=origin_radius,
            color=origin_color,
        )
        if not show_origin:
            self.origin_dot.set_opacity(0)
        self.origin.add(self.origin_dot)

        # ----------------------------------------------------------
        # 7. التجميع وترتيب الطبقات
        # ----------------------------------------------------------
        self.add(
            self.axis_line,
            self.minor_ticks,
            self.ticks,
            self.labels,
            self.origin,
            self.axis_label,
        )

    # --------------------------------------------------------------
    # دالة تحويل الإحداثيات الذكية (Dynamic c2p & Origin)
    # --------------------------------------------------------------
    def get_origin(self):
        """إرجاع الموضع الحقيقي الحالي لنقطة الأصل، حتى بعد التحريك أو التمدد"""
        return self.c2p(0)

    def c2p(self, x):
        """تحويل إحداثي البعد الواحد x إلى موضع المشهد الفعلي"""
        a, b = self._x_ends
        start, end = self.x_axis.get_start(), self.x_axis.get_end()
        return start + (end - start) * ((x - a) / (b - a))

    # --------------------------------------------------------------
    # تحديث self.center عند استخدام shift أو move_to تلقائياً
    # --------------------------------------------------------------
    def shift(self, *vectors):
        super().shift(*vectors)
        if hasattr(self, "origin_dot"):
            self.center = self.origin_dot.get_center()
        return self

    def move_to(self, point_or_mobject, **kwargs):
        super().move_to(point_or_mobject, **kwargs)
        if hasattr(self, "origin_dot"):
            self.center = self.origin_dot.get_center()
        return self

    # --------------------------------------------------------------
    # أنيميشن الظهور
    # --------------------------------------------------------------
    def animate_creation(self, scene, run_time=1.5):
        anims = [
            Create(self.axis_line),
            Create(self.minor_ticks),
            Create(self.ticks),
            FadeIn(self.labels, shift=UP * 0.05),
            FadeIn(self.origin, scale=0.7),
        ]
        if len(self.axis_label) > 0:
            anims.append(FadeIn(self.axis_label, shift=LEFT * 0.08))

        scene.play(
            AnimationGroup(*anims, lag_ratio=0.15),
            run_time=run_time,
        )