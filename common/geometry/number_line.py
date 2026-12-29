"""خط الأعداد."""

from manim import *

from .arrows import MachHead

from channel.palette import (
    STONE_AXIS,
)


class MachNumberLine(VGroup):
    """
    خط الأعداد الرسمي لقناة MACH-MATH:
    - متماثل تماماً من -3 إلى +3.
    - أسهم رشيقة متماثلة في الطرفين.
    - تدرج وأرقام واضحة.
    """

    def __init__(
        self,
        length=7.4,
        color=STONE_AXIS,
        stroke_width=1.4,
        font_size=24,
        **kwargs
    ):
        super().__init__(**kwargs)

        self.axis = NumberLine(
            x_range=[-3.8, 3.8, 1],
            length=length,
            color=color,
            stroke_width=stroke_width,
            include_tip=False,
            include_numbers=False,
            include_ticks=False,
        )

        self.add(self.axis)

        # رأسين بنفس تصميم الأسهم
        self.arrowheads = VGroup(
            MachHead(self.axis.get_left(), LEFT, color, tip_length=0.18),
            MachHead(self.axis.get_right(), RIGHT, color, tip_length=0.18),
        )
        self.add(self.arrowheads)

        # ==========================================================
        # التدرج والأرقام
        # ==========================================================

        self.ticks_group = VGroup()
        self.numbers_group = VGroup()

        for val in range(-3, 4):

            pt = self.axis.n2p(val)

            tick = Line(
                pt + UP * 0.08,
                pt + DOWN * 0.08,
                color=color,
                stroke_width=stroke_width,
            )

            self.ticks_group.add(tick)

            num = MathTex(
                str(val),
                font_size=font_size,
                color=color,
            )

            num.next_to(
                tick,
                DOWN,
                buff=0.15,
            )

            self.numbers_group.add(num)

        self.add(
            self.ticks_group,
            self.numbers_group,
        )

    def n2p(self, value):
        """موضع العدد على الخط، صح حتى بعد التحريك أو التمدد."""
        return self.axis.n2p(value)


def arrow_number_line(x_min, x_max, length, font_size=26, color=None, **kwargs):
    """خط أعداد بأي مدى، برأس السهم المشقوق من الناحيتين. line.n2p(x) و line.numbers متاحين."""
    color = color or STONE_AXIS
    line = NumberLine(
        x_range=[x_min, x_max, 1], length=length, color=color,
        include_numbers=True, font_size=font_size, include_tip=False, **kwargs,
    )
    for value, way in ((x_min, LEFT), (x_max, RIGHT)):
        end = line.n2p(value)
        line.add(
            Line(end, end + way * 0.15, color=color, stroke_width=2),
            MachHead(end + way * 0.3, way, color, tip_length=0.2),
        )
    return line