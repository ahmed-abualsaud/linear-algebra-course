from manim import *

from channel.thumbnails_examples import *

# ---------------- Quick settings ----------------
TITLE_LINE1 = "Adding and Scaling"
TITLE_LINE2 = "Vectors"
BADGE_TEXT = "Linear Algebra • Episode 07"


class Episode07ThumbnailEN(Scene):
    def construct(self):
        build_vector_examples_rules(
            self, ltr=True,
            line1=TITLE_LINE1, line2=TITLE_LINE2, badge_text=BADGE_TEXT,
            line1_width=4.8, line2_width=3.8, badge_width=3.9,
        )