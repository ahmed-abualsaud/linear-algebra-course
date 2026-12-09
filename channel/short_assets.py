import html
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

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


def _tint_white(hex_color, amount=0.72):
    """مزج لون التمييز مع الأبيض لعمل قمة تدرج متناسقة زي الـ Thumbnail."""
    h = str(hex_color).strip()
    if h.startswith("#") and len(h) == 7:
        r = int(int(h[1:3], 16) * (1 - amount) + 255 * amount)
        g = int(int(h[3:5], 16) * (1 - amount) + 255 * amount)
        b = int(int(h[5:7], 16) * (1 - amount) + 255 * amount)
        return f"#{r:02X}{g:02X}{b:02X}"
    return "#FFFFFF"


def _split_balanced(line):
    """تقسيم السطر الطويل لجزئين متوازنين في الطول عند المسافات."""
    words = line.split()
    if len(words) < 2:
        return [line]
    best_i, best_diff = 1, float("inf")
    for i in range(1, len(words)):
        diff = abs(len(" ".join(words[:i])) - len(" ".join(words[i:])))
        if diff < best_diff:
            best_diff = diff
            best_i = i
    return [" ".join(words[:best_i]), " ".join(words[best_i:])]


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


def glow_text(txt, size=24, color_a="#FFFFFF", color_b=GOLD_LIGHT, glow=None, max_w=3.8, buff=0.14):
    """نص متدرج بتوهج خارجي (بنفس ستايل الـ Thumbnail)، مع تقسيم لسطرين كحد أقصى وتوسيط تلقائي."""
    txt = txt.replace("\\n", "\n")
    raw_lines = [ln.strip() for ln in txt.split("\n") if ln.strip()] or [""]
    glow_col = glow or color_b

    def render_parts(ln, can_split=True):
        unscaled = MarkupText(f"<b>{html.escape(ln)}</b>", font="Cairo", font_size=size, color=color_b)
        if can_split and len(ln.split()) >= 2 and unscaled.width > max_w * 1.12:
            out = []
            for part in _split_balanced(ln):
                out.extend(render_parts(part, can_split=False))
            return out

        ref = unscaled.copy()
        if ref.width > max_w:
            ref.scale(max_w / ref.width)

        try:
            from channel.thumbnails import solid_text
            target_w = min(ref.width * 1.06, max_w)
            m = solid_text(ln, target_w, color_a=color_a, color_b=color_b, glow=glow_col)
            # لو solid_text كسرت السطر جواها (ارتفاع السطرين > 0.65)، نقسمه مرة واحدة فقط ونوسطه
            if can_split and len(ln.split()) >= 2 and m.height > 0.65:
                out = []
                for part in _split_balanced(ln):
                    out.extend(render_parts(part, can_split=False))
                return out
            return [m]
        except Exception:
            bg = ref.copy().set_stroke(glow_col, width=7, opacity=0.22).set_fill(opacity=0)
            return [VGroup(bg, ref)]

    mobs = []
    for ln in raw_lines:
        mobs.extend(render_parts(ln))
    return mobs[0] if len(mobs) == 1 else VGroup(*mobs).arrange(DOWN, buff=buff)


def boxed(mob, color, pad_x=0.25, pad_y=0.14, corner=0.14, stroke_width=1.8):
    rect_h = mob.height + 2 * pad_y
    radius = (rect_h / 2) if corner is None else corner
    rect = RoundedRectangle(
        corner_radius=radius,
        width=mob.width + 2 * pad_x,
        height=rect_h,
        stroke_color=color,
        stroke_width=stroke_width,
        fill_color=BG_CARD,
        fill_opacity=0.92,
    ).move_to(mob)
    return VGroup(rect, mob)


def footer_pill(txt, width=3.0, with_arrow=True):
    """شريط الدعوة بنفس ستايل الصورة المصغرة: نص متدرج (أبيض ← ذهبي) بتوهج + سهم، جوه كبسولة بحد تيل."""
    clean = txt.replace("↙", "").strip()
    try:
        from channel.thumbnails import solid_text
        t = solid_text(clean, width, color_a="#FFFFFF", color_b=GOLD_LIGHT, glow=GOLD_LIGHT)
    except Exception:
        t = ar(clean, 16, TEAL, True, 3.6)
    arrow = Arrow([0.12, 0.12, 0], [-0.12, -0.12, 0], buff=0, color=GOLD_LIGHT, stroke_width=5.0,
                  max_tip_length_to_length_ratio=0.5)
    body = VGroup(t, arrow).arrange(LEFT, buff=0.2) if with_arrow else VGroup(t)
    pill = RoundedRectangle(corner_radius=0.2, width=body.width + 0.6, height=body.height + 0.34,
                            stroke_color=TEAL, stroke_width=2.4, fill_color=BG_CARD, fill_opacity=0.92)
    body.move_to(pill)
    return VGroup(pill, body)


class ShortHook(Scene):
    def construct(self):
        kicker_txt = os.environ.get("SHORT_KICKER", "الجبر الخطي · MACH-MATH")
        title_txt = os.environ.get("SHORT_TITLE", "")
        footer_txt = os.environ.get("SHORT_FOOTER", "شاهد الحلقة كاملة من الرابط بالأسفل ↙")
        accent = os.environ.get("SHORT_ACCENT", COPPER_TERRA)

        kicker = None
        if kicker_txt.strip():
            kicker_top = _tint_white(accent, 0.72)
            k_mob = glow_text(
                kicker_txt, size=17, color_a=kicker_top, color_b=accent, glow=accent, max_w=3.3
            )
            kicker = boxed(k_mob, accent, pad_x=0.28, pad_y=0.11, corner=None, stroke_width=2.4)

        title = None
        if title_txt.strip():
            title = glow_text(
                title_txt, size=28, color_a="#FFFFFF", color_b=GOLD_LIGHT, glow=GOLD_LIGHT, max_w=3.9, buff=0.12
            )
            if title.height > 0.90:
                title.scale(0.90 / title.height)
            title.move_to([0, 2.02, 0])
            rule = Line(LEFT * 1.4, RIGHT * 1.4, color=accent, stroke_width=2.0).next_to(title, DOWN, buff=0.16)
            if rule.get_y() < 1.44:
                shift_up = 1.44 - rule.get_y()
                title.shift(UP * shift_up)
                rule.shift(UP * shift_up)
            self.add(title, rule)

        if kicker is not None:
            kicker.move_to([0, 2.75, 0])
            if title is not None and kicker.get_bottom()[1] - title.get_top()[1] < 0.20:
                kicker.next_to(title, UP, buff=0.20)
            self.add(kicker)

        if footer_txt.strip():
            foot = footer_pill(footer_txt).move_to([0, -1.85, 0])
            self.add(foot)


class ShortOutro(Scene):
    def construct(self):
        from channel.identity import _get_luminous_point
        from common.mobjects.card import MachCard

        self.camera.background_color = BLACK
        accent = os.environ.get("SHORT_ACCENT", COPPER_TERRA)
        brand_txt = os.environ.get("SHORT_BRAND", "MACH - MATH")
        card_title = os.environ.get("SHORT_CARD_TITLE", "").strip() or None
        top_txt = os.environ.get("SHORT_OUTRO_TOP", "لو عجبتك الفكرة ..")
        main_txt = os.environ.get("SHORT_OUTRO_MAIN", "شاهد الحلقة كاملة الآن!")
        sub_txt = os.environ.get("SHORT_OUTRO_SUB", "")
        cta_txt = os.environ.get("SHORT_CTA", "اضغط على الفيديو المرتبط هنا")

        # 1. النقطة الضوئية في الأعلى واسم القناة (0.35 ثانية)
        point = _get_luminous_point([0, 4.3, 0])
        brand = ar(brand_txt, 22, GOLD_LIGHT, True, 3.2).move_to([0, 2.05, 0]) if brand_txt.strip() else VMobject()
        self.play(
            point.animate.move_to([0, 3.0, 0]),
            FadeIn(brand, shift=UP * 0.06),
            run_time=0.35,
            rate_func=rate_functions.ease_out_cubic,
        )

        # 2. بطاقة MACH-MATH الزجاجية بتوهجها وانعكاسها (0.60 ثانية)
        items = [ar(top_txt, 22, accent, True, 3.2), ar(main_txt, 26, GOLD_BRIGHT, True, 3.2)]
        if sub_txt.strip():
            items.append(ar(sub_txt, 17, LABEL_MUTED, False, 3.2, buff=0.1))
        body = VGroup(*items).arrange(DOWN, buff=0.18)

        card_h = max(2.35, body.height + (1.1 if card_title else 0.65))
        card = MachCard(
            width=3.85,
            height=card_h,
            center=[0, 0.22, 0],
            title=f"<b>{html.escape(card_title)}</b>" if card_title else None,
            show_divider=(card_title is not None),
            content=body,
            accent_color=GOLD_LIGHT,
            title_color=GOLD_LIGHT,
            title_font_size=20,
            reflection_offset=0.22,
            reflection_opacity=0.32,
        )
        self.play(card.construct(run_time=0.60, show_reflection=True, illuminate_glass=True))

        # 3. زرار الدعوة والسهم المرتفع في المنطقة الآمنة (0.35 ثانية)
        cta = footer_pill(cta_txt, width=2.9, with_arrow=False).move_to([0, -1.80, 0])    # نفس ستايل الفوتر (السهم الأنيميشن تحته)
        arr = Arrow(
            cta.get_bottom() + LEFT * 0.28 + DOWN * 0.04,
            cta.get_bottom() + LEFT * 0.75 + DOWN * 0.45,
            buff=0, color=GOLD_LIGHT, stroke_width=5.0, max_tip_length_to_length_ratio=0.35,
        )
        self.play(FadeIn(cta, shift=UP * 0.08), GrowArrow(arr), run_time=0.35)

        # 4. نبضة سهم واحدة خاطفة وسريعة ثم إغلاق (0.40 + 0.20 ثانية)
        self.play(arr.animate.shift(DOWN * 0.10 + LEFT * 0.10), run_time=0.20, rate_func=smooth)
        self.play(arr.animate.shift(UP * 0.10 + RIGHT * 0.10), run_time=0.20, rate_func=smooth)
        self.wait(0.20)
        # إجمالي زمن الشاشة = 1.9 ثانية بالتمام!