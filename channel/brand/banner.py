"""
البانر:  PYTHONPATH=. manim -s channel/brand/banner.py BannerScene
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *
import numpy as np
from PIL import Image

from common.geometry.arrows import MachArrow
from channel.brand.logo import COPPER, CREAM, emblem_mask, luminous
from channel.brand.well import Well, ramp, scene_light, pulled_title, blur
from channel.latex import mach_math_template
from channel.palette import GOLD_LIGHT, GOLD_MUTED, IVORY_WHITE

config.pixel_width, config.pixel_height = 2560, 1440
config.background_color = BLACK


def at(px):
    """من بكسل في الصورة لإحداثيات مانيم."""
    return np.array([(px[0] / 2560 - 0.5) * config.frame_width, (0.5 - px[1] / 1440) * config.frame_height, 0])


def tex(string, size, color):
    return MathTex(string, tex_template=mach_math_template, font_size=size, color=color)


def background(well):
    """صورة البنر، ومعاها أماكن معادلات المستوى المماس."""
    image = ramp(scene_light(well, dust=False))
    letters, threads, emblems, places = pulled_title(well, size=124, arc=1500, pull=0.55, emblem=lambda w, h, i: emblem_mask(w, h, taper=(0.0, 0.55)[i]), turn=(8, 0), stretch=(1.0, 1.18),
                                                  shift=(0.0, 0.06))
    image = np.clip(image + threads[..., None] * np.array(ManimColor(GOLD_LIGHT).to_rgb()) * 0.9, 0, 1)
    # ظل ناعم ورا الاسم عشان الشبكة ما تزاحموش، وبعدين وهج، وبعدين الحروف نفسها
    image *= 1 - 0.93 * np.clip(blur(letters, 24) * 3.6, 0, 1)[..., None]
    image += blur(letters, 12)[..., None] * np.array(ManimColor(GOLD_MUTED).to_rgb()) * 0.9
    y = np.arange(1440.0)[:, None] * np.ones((1, 2560))
    t = np.clip((y - 528) / 200, 0, 1)[..., None]
    colour = (1 - t) * np.array(CREAM) / 255 + t * np.array(COPPER) / 255     # كريمي فوق ونحاسي ناحية النقطة
    share = np.clip(emblems / np.maximum(letters, 1e-6), 0, 1)[..., None]      # اللوجو نحاسي صافي
    colour = colour * (1 - share) + np.array(COPPER) / 255 * share
    image = image * (1 - letters[..., None]) + colour * letters[..., None]
    picture = (np.clip(image, 0, 1) * 255).astype(np.uint8)
    picture = well.paint_network(picture, [[well.under(*p) for p in column] for column in NETWORK])
    picture, marks = well.paint_tangent(picture, *well.under(1870, 785), half=0.4)
    return add_points(well, picture, places), marks


def add_points(well, picture, places):
    """نقطة اللوجو في قلب البئر، ونقطة صغيرة في قاع كل M."""
    page = Image.fromarray(picture).convert("RGBA")
    for size, centre in [(420, well.project(well.mass)[0])] + [(170, p) for p in places]:
        layer = luminous(size)
        page.alpha_composite(layer, (int(centre[0] - size / 2), int(centre[1] - size / 2)))
    return np.array(page.convert("RGB"))


class BannerScene(Scene):
    def construct(self):
        well = Well(throat=1.65)                  # وسع فتحة البئر: على قد الاسم اللي بيشده
        image, marks = background(well)
        picture = ImageMobject(image)
        picture.height = config.frame_height
        self.add(picture)
        self.add(neural_label(), tangent_arrows(marks), tangent_labels(marks), subtitle(), symbols())


NETWORK = (                              # أماكن العقد على الشاشة، وبتتفرد على السطح
    [(580, 660), (558, 765), (585, 870)],
    [(660, 625), (645, 725), (655, 830), (690, 905)],
    [(755, 735), (775, 835)],
)


def neural_label():
    return tex(r"\sigma(W\mathbf{x}+\mathbf{b})", 30, IVORY_WHITE).move_to(at((665, 552)))


def tangent_arrows(marks):
    """أسهم القناة (MachArrow) على المستوى المماس: الأساس، والعمود، و v."""
    def arrow(end, color, width, head):
        return MachArrow(at(marks["p"]), at(marks[end]), color=color, stroke_width=width, tip_length=head)

    copper = "#%02X%02X%02X" % COPPER
    return VGroup(
        arrow("e1", IVORY_WHITE, 3.0, 0.17),
        arrow("e2", IVORY_WHITE, 3.0, 0.17),
        arrow("n", IVORY_WHITE, 3.5, 0.2),
        arrow("v", copper, 4.5, 0.17),
        Dot(at(marks["p"]), radius=0.045, color=GOLD_LIGHT),
    )


def tangent_labels(marks):
    """معادلات المستوى المماس، كل واحدة جنب اللي بتسميه."""
    def put(string, size, color, point, shift):
        return tex(string, size, color).move_to(at(point + np.array(shift)))

    return VGroup(
        put(r"\hat{\mathbf{n}}", 32, IVORY_WHITE, marks["n"], (0, -34)),
        put(r"\mathbf{v}", 34, "#%02X%02X%02X" % COPPER, marks["v"], (2, -34)),
        put(r"T_p\mathcal{M}", 30, IVORY_WHITE, marks["corner"], (88, 46)),
    )


def subtitle():
    copper = "#%02X%02X%02X" % COPPER

    def word(head, tail):
        text = MarkupText(
            f'<span foreground="{copper}">{head}</span><span foreground="{IVORY_WHITE}">{tail}</span>',
            font="Serif", weight=BOLD, font_size=100)
        return text.scale(16 / 100)

    bar = Line(UP * 0.13, DOWN * 0.13).set_stroke(copper, 2, 0.8)
    row = VGroup(word("MACH", "ine learning"), bar, word("MATH", "ematics")).arrange(RIGHT, buff=0.28)
    shade = BackgroundRectangle(row, color=BLACK, fill_opacity=0.55, buff=0.12).round_corners(0.15)
    return VGroup(shade, row).move_to(at((1280, 898)))


def symbols():
    """رموز خافتة في الأطراف، كل واحد له مكانه من غير ما يركب على التاني."""
    places = {
        r"\mathbf{A}\mathbf{x}=\lambda\mathbf{x}": (170, 190), r"\int_a^b f(x)\,dx": (380, 370),
        r"\det(\mathbf{A})": (150, 560), r"P(A\mid B)": (260, 1140), r"H(X)=-\sum p\log p": (520, 1300),
        r"\lim_{x\to 0}\frac{\sin x}{x}=1": (720, 190), r"\mathbb{R}^n": (1280, 120),
        r"\frac{\partial f}{\partial x}": (1780, 180), r"\mathbb{E}[X]": (2150, 330),
        r"\oint_{\partial\Omega}": (2400, 170), r"\frac{dy}{dx}=f(x,y)": (2330, 560),
        r"R^{\rho}{}_{\sigma\mu\nu}": (2300, 1120), r"\mathcal{O}(h^p)": (1950, 1300),
        r"\forall x\in M": (1280, 1340),
    }
    return VGroup(*[tex(s, 26, GOLD_MUTED).move_to(at(p)).set_opacity(0.6) for s, p in places.items()])