from manim import *

from channel.thumbnails_shorts import *


class Short01ThumbnailAR(Scene):
    def construct(self):
        build_short_scalar_key(
            self,
            badge="الجبر الخطي · القوة الخفية",
            lines=[("إزاي رقم واحد يتحكم", 3.9), ("في المتجه بالكامل؟", 3.8)],
            accent="#FF7043",
        )