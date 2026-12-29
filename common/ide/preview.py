"""معاينة سريعة للشكل:  manim -pqm common/split_screen/preview.py Preview"""
from manim import FadeIn, ThreeDScene

from common.ide import IDE, Notes, Space, Terminal, ar, layout


class Preview(ThreeDScene):
    def construct(self):
        self.play(FadeIn(layout()))
        ide, term = IDE(self, "vectors.py"), Terminal(self)
        ide.block(["import numpy as np", "", "# two vectors", "u = np.array([2, 1, 3])",
                   "v = np.array([1, 4, 2])", 'print("u + v =", u + v)'])
        term.command("python vectors.py")
        term.output(["u + v = [3 5 5]"])
        space = Space(self, [(2, 1, 3), (1, 4, 2), (3, 5, 5)], ["e1", "e2", "e3"])
        u, v, s = (2, 1, 3), (1, 4, 2), (3, 5, 5)
        self.play(*space.show(space.axes))
        space.orbit(10)
        self.play(space.grow(space.arrow((0, 0, 0), u, "#FF7043")), *space.show(space.dot(u, "#FF7043", "u")))
        self.play(space.grow(space.arrow(u, s, "#FFFFFF")), *space.show(space.dot(v, "#4FA7A0", "v")))
        self.play(space.grow(space.arrow((0, 0, 0), s)), *space.show(space.dot(s, "#F7DC6F", "u+v")))
        self.wait(2)
        space.stop_orbit()
        self.play(*space.view(theta=90, phi=60), run_time=3)
        self.play(*space.view(theta=0, phi=8, r=3.2), run_time=3)
        self.play(*space.view(theta=35, phi=22, r=4), run_time=3)
        space.orbit(10)
        Notes(self).show(ar("جمع مركبة بمركبة", 28, "#F7DC6F", True), ar("(3, 5, 5)", 24, "#FF7043"))
        self.wait(2)