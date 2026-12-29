"""فضاء الـ IDE: نفس MachSpace بس محبوس جوه لوحة المعاينة وبخطوط الـ IDE."""
import numpy as np

from common.geometry.space3d import ORIGIN3, MachSpace

from .panel import CENTERS, H, TAB_H, W
from .theme import GOLD_LIGHT, ar, mono


class Space(MachSpace):
    def __init__(self, scene, extent, names, theta=35, phi=22, r=4.0):
        c = np.array(CENTERS["space"], dtype=float)
        clip = (c[:2] + [-W / 2 + 0.06, -H / 2 + 0.04],          # تحت التاب
                c[:2] + [W / 2 - 0.04, H / 2 - TAB_H - 0.04])
        super().__init__(scene, extent, names, theta=theta, phi=phi, r=r,
                         center=c + [0, -0.15, 0], width=W, height=H, clip=clip)

    def axis_text(self, name):
        return ar(name, 18, GOLD_LIGHT)

    def value_text(self, label, size, color):
        return mono(label, size, color)