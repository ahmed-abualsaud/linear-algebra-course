"""قفزات على خط الأعداد كحركة واحدة. مكانها: common/geometry/hops.py"""

from manim import *
import numpy as np

from common.mobjects.concept import math


def hops(dot, line, stops, colors, labels, run_time, font_size=30):
    """
    سلسلة قفزات في حركة واحدة: stops = (0, 2, 5) يعني قفزتين.
    بترجع (الأقواس والكتابة، الأنيميشن)، فأكتر من حاجة تتحرك في نفس اللحظة.
    """
    arcs, texts = [], []
    for start, end, color, label in zip(stops, stops[1:], colors, labels):
        way = 1 if end > start else -1          # القوس دايماً فوق الخط
        arc = ArcBetweenPoints(line.n2p(start), line.n2p(end), angle=-way * PI * 0.7)
        arcs.append(arc.set_stroke(color, width=4))
        texts.append(math(label, font_size, color).next_to(arc, UP, buff=0.08))
    whole = [arc.copy() for arc in arcs]
    group = VGroup(*arcs, *texts)

    def update(_, alpha):
        for i, (arc, text) in enumerate(zip(arcs, texts)):
            t = smooth(np.clip(alpha * len(arcs) - i, 0, 1))
            arc.pointwise_become_partial(whole[i], 0, t)
            arc.set_stroke(opacity=1 if t > 0 else 0)
            text.set_opacity(t)
            if t > 0:
                dot.move_to(whole[i].point_from_proportion(t))

    update(group, 0)
    return group, UpdateFromAlphaFunc(group, update, run_time=run_time, rate_func=linear)