import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # فولدر video (عشان shared)

from manim import *

from script import SCRIPT
from shared.thumbnail import build_linear_algebra


class Episode01ThumbnailAR(Scene):
    def construct(self):
        build_linear_algebra(self, SCRIPT)