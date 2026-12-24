from manim import *

# استيراد الإنترو والأوترو (زي الحلقة 06)
from channel.identity import IntroScene, OutroScene

from scene01_what_we_do import play_scene01
from scene02_linear_combination import play_scene02
from scene03_geometric_2d import play_scene03
from scene04_four_d import play_scene04
from scene05_polynomials import play_scene05
from scene06_line_test import play_scene06
from scene07_odot_test import play_scene07
from scene08_reality import play_scene08
from scene09_conclusion import play_scene09


class Episode07(ThreeDScene):
    def construct(self):
        self.next_section("01_intro")
        IntroScene.construct(self)

        self.next_section("02_what_we_do")      # الفصل 1
        play_scene01(self)

        self.next_section("03_linear_combination")   # الفصل 2
        play_scene02(self)

        self.next_section("04_geometric_2d")     # الفصل 3
        play_scene03(self)

        self.next_section("05_four_d")           # الفصل 4
        play_scene04(self)

        self.next_section("06_polynomials")      # الفصل 5
        play_scene05(self)

        self.next_section("07_line_test")        # الفصل 6
        play_scene06(self)

        self.next_section("08_odot_test")        # الفصل 7
        play_scene07(self)

        self.next_section("09_reality")          # الفصل 8
        play_scene08(self)

        self.next_section("10_conclusion")       # الفصل 9
        play_scene09(self)

        self.next_section("99_outro")
        OutroScene.construct(self)