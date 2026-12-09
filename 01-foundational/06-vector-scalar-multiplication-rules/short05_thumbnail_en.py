from manim import *

from channel.thumbnails_shorts import *


class Short05ThumbnailEN(Scene):
    def construct(self):
        build_short_balloon(
            self,
            badge='Linear Algebra • Calm Space',
            lines=[('What If Space', 3.0), ('Kept Inflating?', 3.3)],
            accent='#FF7043',
        )