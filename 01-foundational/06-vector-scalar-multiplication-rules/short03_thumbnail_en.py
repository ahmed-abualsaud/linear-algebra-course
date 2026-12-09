from manim import *

from channel.thumbnails_shorts import *


class Short03ThumbnailEN(Scene):
    def construct(self):
        build_short_fabric(
            self,
            badge='Linear Algebra • Strangest Rule',
            lines=[('Disaster If Space', 3.3), ('Behaved Like Fabric!', 3.8)],
            labels=('Cotton thread', 'Wool thread'),
            accent="#FF7043",
        )