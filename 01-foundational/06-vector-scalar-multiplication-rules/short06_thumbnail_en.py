from manim import *

from channel.thumbnails_shorts import *


class Short06ThumbnailEN(Scene):
    def construct(self):
        build_short_zeros(
            self,
            badge='Linear Algebra • The Origin Trick',
            lines=[('Same Zero .. But', 3.0), ('Totally Different Meaning!', 3.9)],
            labels=('The Origin', 'The Collapse'),
            rtl=False,
            accent='#FF7043',
        )