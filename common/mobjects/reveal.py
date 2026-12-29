"""تأثيرات كشف قابلة لإعادة الاستخدام. مكانها: common/mobjects/reveal.py"""

from manim import *
from channel.palette import GOLD_LIGHT, GOLD_BRIGHT


def make_spark():
    """ريشة النور المتوهجة."""
    return VGroup(
        Circle(radius=0.18, stroke_width=0, fill_color=GOLD_LIGHT, fill_opacity=0.25),
        Circle(radius=0.08, stroke_width=0, fill_color=GOLD_BRIGHT, fill_opacity=0.60),
        Dot(radius=0.030, color=WHITE),
    ).set_z_index(40)


def spark_reveal(scene, text, run_time=1.8, soft=0.35):
    """شرارة تكشف نصاً عربياً من اليمين لليسار بحافة ناعمة."""
    start_x = text.get_right()[0] + 0.08
    end_x = text.get_left()[0] - soft
    y = text.get_y()
    spark = make_spark().move_to([start_x, y, 0])

    def update(group, alpha):
        label, light = group
        x = interpolate(start_x, end_x, alpha)
        light.move_to([x, y, 0])
        for glyph in label:
            opacity = np.clip((glyph.get_x() - x) / soft, 0.0, 1.0)
            glyph.set_fill(opacity=opacity)

    text.set_fill(opacity=0)
    scene.add(text, spark)
    scene.play(
        UpdateFromAlphaFunc(VGroup(text, spark), update),
        run_time=run_time,
        rate_func=linear,
    )
    scene.play(FadeOut(spark, scale=1.6), run_time=0.3)
    text.set_fill(opacity=1)