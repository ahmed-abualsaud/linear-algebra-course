from manim import *

from channel.thumbnails_shorts import *


class Short03ThumbnailAR(Scene):
    def construct(self):
        build_short_fabric(
            self,
            badge='الجبر الخطي • أغرب شرط رياضي',
            lines=[('كارثة لو الفضاء', 3.2), ('اتصرف زي القماش ده!', 3.9)],
            labels=('خيط قطن', 'خيط صوف'),
            accent="#FF7043",
        )