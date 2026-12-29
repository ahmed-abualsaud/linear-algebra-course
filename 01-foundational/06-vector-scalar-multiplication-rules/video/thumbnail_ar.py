from manim import *

from channel.thumbnails_crossbow import *

# ---------------- إعدادات سريعة ----------------
TITLE_LINE1 = "ضرب المتجهات"
TITLE_LINE2 = "في رقم قياسي"
BADGE_TEXT = "الجبر الخطي • الحلقة 06"


class Episode06Thumbnail(Scene):
    def construct(self):
        # RTL: الخيط والشرايح على الشمال، والعنوان والمعادلة على اليمين
        build_scalar_multiplication(
            self, ltr=False,
            line1=TITLE_LINE1, line2=TITLE_LINE2, badge_text=BADGE_TEXT,
            line1_width=3.6, line2_width=5.4,
        )