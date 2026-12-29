from manim import *

from channel.thumbnails_examples import *

# ---------------- إعدادات سريعة ----------------
TITLE_LINE1 = "أمثلة على"
TITLE_LINE2 = "الجمع والضرب"
BADGE_TEXT = "الجبر الخطي • الحلقة 07"


class Episode07Thumbnail(Scene):
    def construct(self):
        build_vector_examples_rules(
            self, ltr=False,
            line1=TITLE_LINE1, line2=TITLE_LINE2, badge_text=BADGE_TEXT,
            line1_width=2.9, line2_width=5.4,
        )