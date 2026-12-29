"""يسرّع أو يبطّأ حركات المشهد عشان تلحق الصوت. مكانها: common/mobjects/pace.py"""

from manim import Scene, Wait


def set_pace(scene, pace=1.0):
    """
    كل الحركات بعد السطر ده مدتها بتتضرب في pace (0.6 = أسرع، 1 = عادي).
    الانتظار (wait و wait_until) مابيتأثرش.
    """
    def compile_animations(*args, **kwargs):
        animations = Scene.compile_animations(scene, *args, **kwargs)
        for animation in animations:
            if not isinstance(animation, Wait):
                animation.run_time *= pace
        return animations

    scene.compile_animations = compile_animations