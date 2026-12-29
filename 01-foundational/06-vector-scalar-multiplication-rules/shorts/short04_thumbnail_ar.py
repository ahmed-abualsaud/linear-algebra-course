from manim import *

from channel.thumbnails_shorts import *


class Short04ThumbnailAR(Scene):
    def construct(self):
        build_short_sphere(
            self,
            badge='الجبر الخطي · لغز هندسي',
            lines=[('ليه مستحيل تبني فضاء', 3.85), ('متجهات على سطح كرة؟', 3.8)],
            accent='#FF7043',
        )