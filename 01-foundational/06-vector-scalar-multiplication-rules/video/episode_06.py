from manim import *

# استيراد الإنترو والأوترو والفريم
from common.identity import IntroScene, OutroScene

# استيراد المشاهد مباشرة
from scene01_story import play_scene01
from scene02_scalar_key import play_scene02
from scene03_algebra import play_scene03
from scene04_closure import play_scene04
from scene05_structure import play_scene05
from scene06_scale import play_scene06
from scene07_split import play_scene07
from scene08_stillness import play_scene08
from scene09_outro import play_scene09


class Episode06(ThreeDScene):
    def construct(self):
        # ---------------- SECTION 1: INTRO ----------------
        self.next_section("01_intro")
        IntroScene.construct(self)

        # ---------------- SECTION 2: SCENE 01 ----------------
        self.next_section("02_story")
        play_scene01(self)

        # ---------------- SECTION 3: SCENE 02 ----------------
        self.next_section("03_scalar_key")
        play_scene02(self)

        # ---------------- SECTION 4: SCENE 03 ----------------
        self.next_section("04_algebra")
        play_scene03(self)

        # ---------------- SECTION 5: SCENE 04 ----------------
        self.next_section("05_closure")
        play_scene04(self)

        # ---------------- SECTION 6: SCENE 05 ----------------
        self.next_section("06_structure")
        play_scene05(self)

        # ---------------- SECTION 7: SCENE 06 ----------------
        self.next_section("07_scale")
        play_scene06(self)

        # ---------------- SECTION 8: SCENE 07 ----------------
        self.next_section("08_split")
        play_scene07(self)

        # ---------------- SECTION 9: SCENE 08 ----------------
        self.next_section("09_stillness")
        play_scene08(self)

        # ---------------- SECTION 10: SCENE 09 ----------------
        self.next_section("10_conclusion")
        play_scene09(self)

        # ---------------- SECTION 11: OUTRO ----------------
        self.next_section("11_outro")
        OutroScene.construct(self)