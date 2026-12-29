from manim import *

import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.thumbnail import *

TITLE_LINE1 = "What is a"
TITLE_LINE2 = "Vector?"
BADGE_TEXT = "Linear Algebra • Episode 02"


class Episode02ThumbnailEN(Scene):
    def construct(self):
        build_what_is_vector(
            self, ltr=True,
            line1=TITLE_LINE1, line2=TITLE_LINE2, badge_text=BADGE_TEXT,
            line1_width=4.0, line2_width=3.4, badge_width=3.9,
        )