from manim import *

from channel.thumbnails_shorts import *


class Short01ThumbnailEN(Scene):
    def construct(self):
        build_short_scalar_key(
            self,
            badge="Linear Algebra · The Hidden Power",
            lines=[("How One Number Controls", 4.0), ("the Whole Vector?", 3.6)],
            accent="#FF7043",
        )