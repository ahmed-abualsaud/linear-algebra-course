from manim import *

from channel.thumbnails_shorts import *


class Short02ThumbnailEN(Scene):
    def construct(self):
        build_short_algebra(
            self,
            badge='Linear Algebra • Beyond the Equation',
            lines=[('The Algebra Secret', 3.4), ('of Stretching Vectors!', 3.8)],
            accent="#FF7043",
        )