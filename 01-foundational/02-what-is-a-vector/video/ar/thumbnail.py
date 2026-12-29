from manim import *

import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.thumbnail import *

TITLE_LINE1 = "ما هو"
TITLE_LINE2 = "المتجه؟"
BADGE_TEXT = "الجبر الخطي • الحلقة 02"


class Episode02Thumbnail(Scene):
    def construct(self):
        build_what_is_vector(
            self, ltr=False,
            line1=TITLE_LINE1, line2=TITLE_LINE2, badge_text=BADGE_TEXT,
            line1_width=2.4, line2_width=4.2,
        )