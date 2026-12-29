from manim import *

from channel.thumbnails_shorts import *


class Short06ThumbnailAR(Scene):
    def construct(self):
        build_short_zeros(
            self,
            badge='الجبر الخطي · خدعة نقطة الأصل',
            lines=[('نفس الصفر.. بس المعنى', 3.7), ('الهندسي مختلف تماماً!', 3.6)],
            labels=('نقطة الأصل', 'انهيار المتجه'),
            rtl=True,
            accent='#FF7043',
        )