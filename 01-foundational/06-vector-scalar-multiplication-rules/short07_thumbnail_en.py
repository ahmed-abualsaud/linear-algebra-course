from manim import *

from channel.thumbnails_shorts import *


class Short07ThumbnailEN(Scene):
    def construct(self):
        build_short_rules(
            self,
            badge='Linear Algebra • A Pro Trap',
            lines=[('Two Rules Everyone', 3.4), ('Mixes Up in Vector Scaling!', 3.9)],
            labels=('Divisibility', 'Scale Independence'),
            rtl=False,
            accent='#FF7043',
        )