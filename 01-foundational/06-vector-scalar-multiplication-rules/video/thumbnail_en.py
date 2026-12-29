from manim import *

from channel.thumbnails_crossbow import *

# ---------------- Quick settings ----------------
TITLE_LINE1 = "Multiplying Vectors"
TITLE_LINE2 = "by a Scalar"
BADGE_TEXT = "Linear Algebra • Episode 06"


class Episode06ThumbnailEN(Scene):
    def construct(self):
        # LTR: text and equation on the left, the thread and scalar chips on the right
        build_scalar_multiplication(
            self, ltr=True,
            line1=TITLE_LINE1, line2=TITLE_LINE2, badge_text=BADGE_TEXT,
            line1_width=4.8, line2_width=4.4, badge_width=3.9,
        )