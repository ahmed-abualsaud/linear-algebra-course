"""مؤثرات قابلة لإعادة الاستخدام. مكانها: common/mobjects/effects.py"""

from manim import *


def wait_until(scene, start, t):
    """استنى لحد الثانية t من بداية المشهد (من غير ما تجمع الأزمنة بإيدك)."""
    remaining = start + t - scene.renderer.time
    if remaining > 1 / config.frame_rate:
        scene.wait(remaining)


def glow(mob, color, layers=((16, 0.06), (10, 0.12), (6, 0.22))):
    """هالة ضوئية حوالين أي خط أو منحنى."""
    return VGroup(
        *[
            mob.copy().set_fill(opacity=0).set_stroke(color, width=w, opacity=o)
            for w, o in layers
        ]
    )


def glow_dot(color, radius=0.09, core=WHITE):
    halo = [
        Dot(radius=radius * k, color=color, fill_opacity=o)
        for k, o in ((3.5, 0.07), (2.4, 0.14), (1.6, 0.28))
    ]
    return VGroup(*halo, Dot(radius=radius, color=core)).set_z_index(5)


def hop(scene, dot, line, start, end, color, label, run_time=0.8):
    """قفزة على خط الأعداد بتسيب قوس وراها."""
    arc = ArcBetweenPoints(line.n2p(start), line.n2p(end), angle=-PI * 0.75)
    arc.set_stroke(color, width=4)
    text = MathTex(label, color=color, font_size=34).next_to(arc, UP, buff=0.12)
    scene.play(
        MoveAlongPath(dot, arc),
        Create(arc),
        FadeIn(text, shift=UP * 0.15),
        run_time=run_time,
    )
    return VGroup(arc, text)