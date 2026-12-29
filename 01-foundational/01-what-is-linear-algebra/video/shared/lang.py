"""اللي بيختلف بين اللغات: النصوص، التوقيتات، واتجاه القراءة."""

from types import SimpleNamespace

import numpy as np
from manim import *

from common.mobjects.reveal import spark_reveal, make_spark

Words = SimpleNamespace  # نصوص وتوقيتات مشهد واحد


class Lang(SimpleNamespace):
    """rtl=True للعربي. d = +1 عربي و -1 إنجليزي (لقلب المواضع الأفقية)."""

    def __init__(self, rtl, **scenes):
        super().__init__(rtl=rtl, d=1 if rtl else -1, **scenes)

    def reveal(self, scene, text, run_time=1.8, soft=0.35):
        """الشرارة بتكشف النص في اتجاه قراءته."""
        if self.rtl:
            return spark_reveal(scene, text, run_time=run_time)

        start_x, end_x = text.get_left()[0] - 0.08, text.get_right()[0] + soft
        y = text.get_y()
        spark = make_spark().move_to([start_x, y, 0])

        def update(group, alpha):
            label, light = group
            x = interpolate(start_x, end_x, alpha)
            light.move_to([x, y, 0])
            for glyph in label:
                glyph.set_fill(opacity=np.clip((x - glyph.get_x()) / soft, 0.0, 1.0))

        text.set_fill(opacity=0)
        scene.add(text, spark)
        scene.play(UpdateFromAlphaFunc(VGroup(text, spark), update), run_time=run_time, rate_func=linear)
        text.set_fill(opacity=1)
        scene.play(FadeOut(spark, scale=2), run_time=0.2)