import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # فولدر video (عشان shared)

from manim import *

from script import SCRIPT
from shared.scene01_hook import play_scene01
from shared.scene02_arithmetic import play_scene02
from shared.scene03_dialogue import play_scene03
from shared.scene04_calculus import play_scene04
from shared.scene05_thinking import play_scene05
from shared.scene06_comparison import play_scene06
from shared.scene07_master_table import play_scene07


class Scene01(Scene):
    def construct(self):
        play_scene01(self, SCRIPT)


class Scene02(Scene):
    def construct(self):
        play_scene02(self, SCRIPT)


class Scene03(Scene):
    def construct(self):
        play_scene03(self, SCRIPT)


class Scene04(Scene):
    def construct(self):
        play_scene04(self, SCRIPT)


class Scene05(Scene):
    def construct(self):
        play_scene05(self, SCRIPT)


class Scene06(Scene):
    def construct(self):
        play_scene06(self, SCRIPT)


class Scene07(Scene):
    def construct(self):
        play_scene07(self, SCRIPT)


class Episode01EN(Scene):
    def construct(self):
        for play in (
            play_scene01,
            play_scene02,
            play_scene03,
            play_scene04,
            play_scene05,
            play_scene06,
            play_scene07
        ):
            play(self, SCRIPT)