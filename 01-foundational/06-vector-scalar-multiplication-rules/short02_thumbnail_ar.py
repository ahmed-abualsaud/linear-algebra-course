from manim import *

from channel.thumbnails_shorts import *


class Short02ThumbnailAR(Scene):
    def construct(self):
        build_short_algebra(
            self,
            badge='الجبر الخطي • ما وراء المعادلة',
            lines=[('السر الجبري لتمدد', 3.6), ('وانكماش المتجهات!', 3.8)],
            accent="#FF7043",
        )