from manim import *

from channel.thumbnails_shorts import *


class Short05ThumbnailAR(Scene):
    def construct(self):
        build_short_balloon(
            self,
            badge='الجبر الخطي · سكون الفضاء',
            lines=[('ماذا لو كان الفضاء', 3.6), ('ينتفخ لوحده كالبالونة؟', 3.9)],
            accent='#FF7043',
        )