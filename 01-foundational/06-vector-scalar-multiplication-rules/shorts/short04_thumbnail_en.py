from manim import *

from channel.thumbnails_shorts import *


class Short04ThumbnailEN(Scene):
    def construct(self):
        build_short_sphere(
            self,
            badge='Linear Algebra • Geometric Puzzle',
            lines=[("Why Can't You Build a", 3.8), ('Vector Space on a Sphere?', 3.9)],
            accent='#FF7043',
        )