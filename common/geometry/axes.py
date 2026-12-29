"""محاور 2D الزجاجية."""

from manim import *

from .arrows import MachHead
from .grid import make_grid

from channel.palette import (
    STONE_AXIS,
    TEAL,
    TEAL_MUTED,
    TEAL_GRID,
    BG_CARD_TEAL,
)


class MachAxes(Axes):
    """
    نظام الإحداثيات الهندسي الرسمي لقناة MACH-MATH.

    يحتوي على:

    - محور X بمحاذاة أفقية.
    - محور Y بمحاذاة رأسية.
    - رأس سهم في كلا طرفي كل محور.
    - Grid داخلي بدون borders خارجية.
    - Ticks وأرقام على المحاور.
    - خلفية زجاجية خفيفة.
    - ألوان متوافقة مع هوية MACH-MATH.
    """

    def __init__(
        self,
        x_range=[-4, 4, 1],
        y_range=[-4, 4, 1],
        x_length=4.6,
        y_length=4.6,
        color=STONE_AXIS,
        stroke_width=1.5,
        font_size=16,
        **kwargs
    ):

        # ==========================================================
        # 1. الـAxes الأساسي
        # ==========================================================

        axis_config = {
            "color": color,
            "stroke_width": stroke_width,
            "include_tip": False,
            "tick_size": 0,
        }

        super().__init__(
            x_range=x_range,
            y_range=y_range,
            x_length=x_length,
            y_length=y_length,
            axis_config=axis_config,
            **kwargs
        )

        # ==========================================================
        # 2. الخلفية الزجاجية
        # ==========================================================

        self.glass = Rectangle(
            width=self.x_length,
            height=self.y_length,
            stroke_color=TEAL_MUTED,
            stroke_width=0.8,
            stroke_opacity=0.25,
            fill_color=BG_CARD_TEAL,
            fill_opacity=0.72,
        )

        self.glass.move_to(
            self.get_center()
        )

        self.glass_inner = Rectangle(
            width=self.x_length - 0.08,
            height=self.y_length - 0.08,
            stroke_color=TEAL,
            stroke_width=0.4,
            stroke_opacity=0.08,
            fill_color=TEAL_GRID,
            fill_opacity=0.10,
        )

        self.glass_inner.move_to(
            self.get_center()
        )

        # ==========================================================
        # 3. الشبكة
        # ==========================================================

        x_min, x_max = self.x_range[0], self.x_range[1]
        y_min, y_max = self.y_range[0], self.y_range[1]
        x_step, y_step = self.x_range[2], self.y_range[2]

        self.grid = make_grid(
            self.c2p,
            (self.x_range[0], self.x_range[1]),
            (self.y_range[0], self.y_range[1]),
            width=1.4,
            opacity=0.75,
        )

        # ==========================================================
        # 4. رؤوس الأسهم
        # ==========================================================

        self.arrowheads = VGroup()

        self.arrowheads.add(
            MachHead(self.c2p(x_min, 0), LEFT, color, tip_length=0.18),
            MachHead(self.c2p(x_max, 0), RIGHT, color, tip_length=0.18),
            MachHead(self.c2p(0, y_min), DOWN, color, tip_length=0.18),
            MachHead(self.c2p(0, y_max), UP, color, tip_length=0.18),
        )

        # ==========================================================
        # 5. التدرج
        # ==========================================================

        self.ticks = VGroup()

        # ----------------------------------------------------------
        # X ticks
        # ----------------------------------------------------------

        x = x_min

        while x <= x_max + 1e-6:

            if abs(x) > 1e-6:

                pt = self.c2p(x, 0)

                tick = Line(
                    pt + UP * 0.07,
                    pt + DOWN * 0.07,
                    color=color,
                    stroke_width=1.15,
                    stroke_opacity=0.9,
                )

                self.ticks.add(tick)

            x += x_step

        # ----------------------------------------------------------
        # Y ticks
        # ----------------------------------------------------------

        y = y_min

        while y <= y_max + 1e-6:

            if abs(y) > 1e-6:

                pt = self.c2p(0, y)

                tick = Line(
                    pt + LEFT * 0.07,
                    pt + RIGHT * 0.07,
                    color=color,
                    stroke_width=1.15,
                    stroke_opacity=0.9,
                )

                self.ticks.add(tick)

            y += y_step

        # ==========================================================
        # 6. الأرقام
        # ==========================================================

        self.numbers = VGroup()

        # ----------------------------------------------------------
        # أرقام X
        # ----------------------------------------------------------

        x = x_min

        while x <= x_max + 1e-6:

            pt = self.c2p(x, 0)

            num = MathTex(
                str(int(x)) if x.is_integer() else str(x),
                font_size=font_size,
                color=color,
            )

            num.next_to(
                pt,
                DOWN,
                buff=0.16,
            )

            self.numbers.add(num)

            x += x_step

        # ----------------------------------------------------------
        # أرقام Y
        # ----------------------------------------------------------

        y = y_min

        while y <= y_max + 1e-6:

            # الصفر مش محتاج يتكرر عند تقاطع المحورين
            if abs(y) > 1e-6:

                pt = self.c2p(0, y)

                num = MathTex(
                    str(int(y)) if y.is_integer() else str(y),
                    font_size=font_size,
                    color=color,
                )

                num.next_to(
                    pt,
                    LEFT,
                    buff=0.16,
                )

                self.numbers.add(num)

            y += y_step

        # ==========================================================
        # 7. ترتيب الطبقات
        # ==========================================================

        # الزجاج في الخلف
        self.add_to_back(
            self.glass
        )

        self.add_to_back(
            self.glass_inner
        )

        # الشبكة فوق الزجاج
        self.add_to_back(
            self.grid
        )

        # الـAxes الأصلية فوق الشبكة
        # ثم نضيف الـticks والأرقام والأسهم
        self.add(
            self.ticks,
            self.arrowheads,
            self.numbers,
        )




    def animate_creation(self, scene):

        # 1. الزجاج
        scene.play(
            FadeIn(
                VGroup(
                    self.glass,
                    self.glass_inner,
                ),
                scale=0.96,
            ),
            run_time=0.4,
        )

        # 2. الشبكة
        scene.play(
            LaggedStart(
                *[
                    Create(line)
                    for line in self.grid
                ],
                lag_ratio=0.04,
            ),
            run_time=1.0,
            rate_func=smooth,
        )

        # 3. المحاور
        origin = self.c2p(0, 0)

        self.x_axis.save_state()
        self.y_axis.save_state()

        self.x_axis.stretch(
            0.01,
            dim=0,
            about_point=origin,
        )

        self.y_axis.stretch(
            0.01,
            dim=1,
            about_point=origin,
        )

        scene.play(
            Restore(self.x_axis),
            Restore(self.y_axis),
            run_time=0.9,
            rate_func=smooth,
        )

        # 4. رؤوس الأسهم
        scene.play(
            LaggedStart(
                *[
                    FadeIn(
                        tip,
                        scale=0.4,
                    )
                    for tip in self.arrowheads
                ],
                lag_ratio=0.10,
            ),
            run_time=0.35,
        )

        # 5. الـ Ticks
        scene.play(
            LaggedStart(
                *[
                    GrowFromCenter(tick)
                    for tick in self.ticks
                ],
                lag_ratio=0.035,
            ),
            run_time=0.55,
        )

        # 6. الأرقام
        scene.play(
            LaggedStart(
                *[
                    FadeIn(
                        number,
                        shift=UP * 0.06,
                    )
                    for number in self.numbers
                ],
                lag_ratio=0.035,
            ),
            run_time=0.55,
        )