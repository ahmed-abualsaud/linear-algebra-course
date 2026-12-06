import html
import os
from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 4.5
config.frame_height = 8.0
config.frame_rate = 60

GOLD_BRIGHT = "#FFF9D2"
GOLD_LIGHT = "#F7DC6F"
COPPER_TERRA = "#FF7043"
TEAL = "#4FA7A0"
LABEL_MUTED = "#DCD6CD"
BG_CARD = "#14100A"


def ar(txt, size=24, color=GOLD_BRIGHT, bold=False, max_w=3.8, buff=0.14):
    txt = txt.replace("\\n", "\n")
    lines = [ln.strip() for ln in txt.split("\n") if ln.strip()] or [""]
    mobs = []
    for ln in lines:
        safe = html.escape(ln)
        body = f"<b>{safe}</b>" if bold else safe
        m = MarkupText(body, font="Cairo", font_size=size, color=color)
        if m.width > max_w:
            m.scale(max_w / m.width)
        mobs.append(m)
    return mobs[0] if len(mobs) == 1 else VGroup(*mobs).arrange(DOWN, buff=buff)


def boxed(mob, color, pad_x=0.25, pad_y=0.14, corner=0.14):
    rect = RoundedRectangle(
        corner_radius=corner,
        width=mob.width + 2 * pad_x,
        height=mob.height + 2 * pad_y,
        stroke_color=color,
        stroke_width=1.8,
        fill_color=BG_CARD,
        fill_opacity=0.92,
    ).move_to(mob)
    return VGroup(rect, mob)


class ShortHook(Scene):
    def construct(self):
        kicker_txt = os.environ.get("SHORT_KICKER", "الجبر الخطي · MACH-MATH")
        title_txt = os.environ.get("SHORT_TITLE", "")
        footer_txt = os.environ.get("SHORT_FOOTER", "شاهد الحلقة كاملة من الرابط بالأسفل ↙")
        accent = os.environ.get("SHORT_ACCENT", COPPER_TERRA)

        if kicker_txt.strip():
            kicker = boxed(ar(kicker_txt, 17, accent, True, 3.3), accent, 0.2, 0.08, 0.1).move_to([0, 2.75, 0])
            self.add(kicker)
        if title_txt.strip():
            title = ar(title_txt, 28, GOLD_BRIGHT, True, 3.9, buff=0.12).move_to([0, 2.02, 0])
            rule = Line(LEFT * 1.4, RIGHT * 1.4, color=accent, stroke_width=2.0).move_to([0, 1.52, 0])
            self.add(title, rule)
        if footer_txt.strip():
            foot = boxed(ar(footer_txt, 16, TEAL, True, 3.6), TEAL, 0.22, 0.09, 0.1).move_to([0, -1.85, 0])
            self.add(foot)


class ShortOutro(Scene):
    def construct(self):
        self.camera.background_color = BLACK
        accent = os.environ.get("SHORT_ACCENT", COPPER_TERRA)
        brand_txt = os.environ.get("SHORT_BRAND", "MACH - MATH")
        top_txt = os.environ.get("SHORT_OUTRO_TOP", "لو عجبتك الفكرة..")
        main_txt = os.environ.get("SHORT_OUTRO_MAIN", "شاهد الحلقة كاملة الآن!")
        sub_txt = os.environ.get("SHORT_OUTRO_SUB", "")
        cta_txt = os.environ.get("SHORT_CTA", "اضغط على الفيديو المرتبط هنا")

        orb = VGroup(
            Dot(radius=0.38, color=GOLD_LIGHT).set_opacity(0.14),
            Dot(radius=0.22, color=GOLD_LIGHT).set_opacity(0.32),
            Dot(radius=0.10, color=GOLD_BRIGHT),
        ).move_to([0, 2.65, 0])
        brand = ar(brand_txt, 20, GOLD_LIGHT, True, 3.0).move_to([0, 2.05, 0])

        items = [ar(top_txt, 22, accent, True, 3.3), ar(main_txt, 26, GOLD_BRIGHT, True, 3.3)]
        if sub_txt.strip():
            items.append(ar(sub_txt, 17, LABEL_MUTED, False, 3.3, buff=0.1))
        body = VGroup(*items).arrange(DOWN, buff=0.18)

        rect = RoundedRectangle(
            corner_radius=0.18,
            width=3.85,
            height=body.height + 0.7,
            stroke_color=GOLD_LIGHT,
            stroke_width=2.0,
            fill_color=BG_CARD,
            fill_opacity=0.95,
        ).move_to([0, 0.35, 0])
        body.move_to(rect)
        glow = Ellipse(width=3.2, height=0.22, stroke_width=0, fill_color=GOLD_LIGHT, fill_opacity=0.22)
        glow.next_to(rect, DOWN, buff=0.04)
        card = VGroup(glow, rect, body)

        cta = boxed(ar(cta_txt, 18, TEAL, True, 3.2), TEAL, 0.24, 0.11, 0.12).move_to([0, -1.5, 0])
        arr = Arrow(
            cta.get_bottom() + LEFT * 0.35 + DOWN * 0.05,
            cta.get_bottom() + LEFT * 0.95 + DOWN * 0.65,
            buff=0, color=GOLD_LIGHT, stroke_width=5.0, max_tip_length_to_length_ratio=0.35,
        )

        self.play(FadeIn(orb, scale=0.7), FadeIn(brand, shift=UP * 0.1), run_time=0.5)
        self.play(FadeIn(card, shift=UP * 0.15), run_time=0.6)
        self.play(FadeIn(cta, shift=UP * 0.1), GrowArrow(arr), run_time=0.5)
        for _ in range(2):
            self.play(arr.animate.shift(DOWN * 0.12 + LEFT * 0.12), run_time=0.45, rate_func=smooth)
            self.play(arr.animate.shift(UP * 0.12 + RIGHT * 0.12), run_time=0.45, rate_func=smooth)
        self.wait(0.4)
