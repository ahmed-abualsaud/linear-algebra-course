from manim import *

from channel.thumbnails_shorts import *


class Short07ThumbnailAR(Scene):
    def construct(self):
        build_short_rules(
            self,
            badge='الجبر الخطي · فخ للمحترفين',
            lines=[('قاعدتين الكل بيتلغبط', 3.7), ('بينهم في ضرب المتجهات!', 3.9)],
            labels=('القدرة على التقسيم', 'الاستقلال عن المقياس'),
            rtl=True,
            accent='#FF7043',
        )