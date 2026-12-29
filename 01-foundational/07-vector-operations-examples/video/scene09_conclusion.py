import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C, ODOT_C,
    glow_dot, pulse_ring, check_icon,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, mt,
    play_chapter_title,
)
from scene01_what_we_do import _node, _icon_lincomb, _icon_4d, _icon_poly, _icon_tester

# الحلقة 07 — الفصل 9: الخاتمة والتمهيد للحلقة الثامنة (Python & AI)
#   1) ملخص الرحلة: 4 بطاقات بخط تقدّم.
#   2) اللي طبقناه النهارده: الدوائر الأربع بعلامة ✓ واحدة واحدة.
#   3) الصيغة (1−α)u + αv بتتحوّل لشاشة كود Terminal داكنة (Python + NumPy).
#   4) ترويج الحلقة 8 + الوداع.

T = {
    "title_end": 3.5,    # نهاية عنوان الفصل
    "recap": 4.4,        # "وبكده نكون خلصنا الأساس النظري والهندسي"
    "c1": 5.2,
    "c2": 7.3,
    "c3": 9.5,
    "c4": 11.8,          # الحلقة 7: تطبيقات
    "applied": 15.8,     # "وكمان طبقناهم بإيدينا على المتجهات"
    "ck2": 19.6,         # "وعلى الأبعاد العليا اللي هي الـ 4D"
    "ck3": 22.8,         # "وعلى كثيرات الحدود"
    "ck4": 25.2,         # "واختبرنا بيهم القواعد العشر"
    "but": 29.8,         # "لكن عشان المعلومة تثبت.. مش هينفع نسيبها مجرد معادلات"
    "code": 37.2,        # "عشان كده في الحلقة الجاية.. عملياً بلغة بايثون"
    "type": 40.5,        # كتابة الكود حرف حرف
    "link": 54.9,        # "ونشوف إزاي مجرد عمليتين بساط.. هما الأساس"
    "promo": 62.5,       # ترويج الحلقة الثامنة
    "bye": 68.0,         # "وأشوفكم الحلقة الجاية بإذن الله"
    "end": 77.2,         # نهاية التسجيل (01:17.2)
}

MONO = "monospace"


def _recap_card(scene, num, title, sub, color, x, y=0.6, w=2.9, h=2.7):
    rect = RoundedRectangle(corner_radius=0.2, width=w, height=h, stroke_color=color, stroke_width=2.0,
                            fill_color=BG_CARD, fill_opacity=0.95)
    bar = Rectangle(width=w - 0.5, height=0.05, stroke_width=0, fill_color=color, fill_opacity=0.9)
    bar.move_to(rect.get_top() + DOWN * 0.22)
    n = _fit(_ar(num, 46, color, True), w - 0.8).move_to(rect.get_center() + UP * 0.62)
    t = _fit(_ar(title, 26, IVORY_WHITE, True), w - 0.5).move_to(rect.get_center() + DOWN * 0.18)
    s = _fit(_ar(sub, 18, STONE_AXIS, True), w - 0.5).move_to(rect.get_center() + DOWN * 0.78)
    g = VGroup(rect, bar, n, t, s).move_to([x, y, 0])
    _hud(scene, g, z=50)
    return g


def _code_line(txt, size=26, tokens=None):
    t = Text(txt, font=MONO, font_size=size, color=IVORY_WHITE, t2c=tokens or {})
    return t


def play_scene09(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.3)

    title = play_chapter_title(scene, "الفصل التاسع", "الخاتمة\nوتمهيد للحلقة الثامنة",
                               hold=1.3, k_in=0.5, t_in=0.8, t_out=0.9)

    def _pulse(mobs, color=GOLD_LIGHT, sf=1.18, run=0.6):
        scene.play(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run)

    # ==========================================================
    # 1) ملخص الرحلة (4.2s → 15.5s)
    # ==========================================================
    _wait_until(scene, t0, T["title_end"])
    xs = (4.8, 1.6, -1.6, -4.8)       # عربي: الأولى على اليمين
    specs = (
        ("1", "الجبر الخطي", "ما هو؟ ولماذا؟", GOLD_LIGHT),
        ("2 – 4", "المتجه والأساس", "الإحداثيات والقوائم", COPPER_TERRA),
        ("5 – 6", "القواعد العشر", "الجمع + الضرب القياسي", TEAL),
        ("7", "التطبيقات", "أمثلة واختبارات", GOLD_BRIGHT),
    )
    cards = [_recap_card(scene, *sp, x) for sp, x in zip(specs, xs)]
    rail = _hud(scene, Line([5.9, -1.3, 0], [-5.9, -1.3, 0], color=STONE_AXIS, stroke_width=2.4, stroke_opacity=0.7),
                z=40)
    PROG_C = "#FFB000"
    rail_on = _hud(scene, Line([5.9, -1.3, 0], [5.9 - 0.001, -1.3, 0], color=PROG_C, stroke_width=6.0), z=41)
    ticks = [_hud(scene, Line([x, 0.6 - 1.35, 0], [x, -1.3 + 0.2, 0], color=sp[3], stroke_width=3.0), z=45)
             for x, sp in zip(xs, specs)]
    nodes = []
    for x, sp in zip(xs, specs):
        nd = _hud(scene, VGroup(Circle(radius=0.2, stroke_color=sp[3], stroke_width=2.6, fill_color=BG_CARD,
                                       fill_opacity=1.0),
                                Dot(radius=0.07, color=sp[3])).move_to([x, -1.3, 0]), z=60)
        nodes.append(nd)
    scene.play(Create(rail), FadeIn(VGroup(*nodes)), run_time=0.8)
    scene.add(rail_on)

    _wait_until(scene, t0, T["recap"])
    cap.set("خلصنا الأساس النظري والهندسي لأهم عمليتين في الجبر الخطي", GOLD_LIGHT, run_time=0.6)
    for k, (key, c) in enumerate(zip(("c1", "c2", "c3", "c4"), cards)):
        _wait_until(scene, t0, T[key])
        tgt = xs[k]
        scene.play(FadeIn(c, shift=DOWN * 0.2), FadeIn(ticks[k]),
                   rail_on.animate.put_start_and_end_on([5.9, -1.3, 0], [tgt, -1.3, 0]),
                   run_time=0.8)
        if k == 3:
            scene.play(c[0].animate.set_stroke(GOLD_BRIGHT, 3.2), run_time=0.3)
        _pulse([c], specs[k][3], 1.06, run=0.6)

    # ==========================================================
    # 2) اللي طبقناه النهارده: الدوائر الأربع ✓ (15.8s → 28.3s)
    # ==========================================================
    _wait_until(scene, t0, T["applied"])
    cap.clear(extra=[FadeOut(VGroup(*cards, *ticks, rail, rail_on, *nodes))], run_time=0.6)
    cap.set("وطبقناهم بإيدينا..", GOLD_LIGHT, run_time=0.55)
    xs2 = (-4.7, -1.65, 1.65, 4.7)
    ys = 0.2
    n1 = _hud(scene, _node(_icon_lincomb(), "المتجهات في 2D", COPPER_TERRA, xs2[0], ys), z=80)
    n2 = _hud(scene, _node(_icon_4d(), "الأبعاد العليا", GOLD_BRIGHT, xs2[1], ys), z=80)
    n3 = _hud(scene, _node(_icon_poly(), "كثيرات الحدود", COPPER_TERRA, xs2[2], ys), z=80)
    n4 = _hud(scene, _node(_icon_tester(), "اختبار القواعد العشر", TEAL, xs2[3], ys), z=80)
    nds = [n1, n2, n3, n4]
    scene.play(LaggedStart(*[FadeIn(n, shift=UP * 0.15) for n in nds], lag_ratio=0.15), run_time=1.0)
    oks = []

    for k, key in enumerate((None, "ck2", "ck3", "ck4")):
        if key:
            _wait_until(scene, t0, T[key])
        ic = _hud(scene, check_icon(TEAL, 1.6).move_to(np.array([xs2[k], ys + 1.0, 0.0])), z=90)
        oks.append(ic)
        scene.play(FadeIn(ic, scale=1.5), nds[k][1].animate.set_stroke(TEAL, 3.4), run_time=0.5)
        _pulse([nds[k]], TEAL, 1.12, run=0.6)
    cap.set("وعلى الأبعاد العليا.. وعلى كثيرات الحدود.. واختبرنا بيهم القواعد العشر", TEAL, run_time=0.6)

    _wait_until(scene, t0, T["but"])
    f = _hud(scene, mt(r"\mathbf{u}_{new}", "=", r"(1-\alpha)", r"\mathbf{u}_{old}", "+", r"\alpha", r"\mathbf{v}",
                       size=44, colors={0: GOLD_BRIGHT, 2: SCALE_C, 3: U_C, 5: SCALE_C, 6: W_C})
             .scale(1.35).move_to([0, 0.5, 0]), z=110)
    cap.set("لكن عشان المعلومة تثبت.. مش هينفع نسيبها معادلات على الشاشة!", COPPER_TERRA,
            extra=[FadeOut(VGroup(*nds, *oks)), FadeIn(f, shift=DOWN * 0.12)], run_time=0.7)

    # ==========================================================
    # 3) من الصيغة للكود (37.2s → 62.0s)
    # ==========================================================
    _wait_until(scene, t0, T["code"])
    cap.set("الحلقة الجاية: نطبق كل ده بلغة Python على أمثلة ذكاء اصطناعي", GOLD_BRIGHT,
            extra=[f.animate.scale(1 / 1.35).move_to([0, 2.55, 0])], run_time=0.8)

    # الـ Terminal
    TW, TH = 10.2, 4.5
    TC = np.array([0.0, -0.45, 0.0])
    body = RoundedRectangle(corner_radius=0.22, width=TW, height=TH, stroke_color=STONE_AXIS, stroke_width=1.8,
                            fill_color="#0C0A07", fill_opacity=0.97).move_to(TC)
    bar = RoundedRectangle(corner_radius=0.22, width=TW, height=0.55, stroke_width=0, fill_color="#1A1610",
                           fill_opacity=1.0).move_to(TC + UP * (TH / 2 - 0.275))
    bar_fix = Rectangle(width=TW, height=0.28, stroke_width=0, fill_color="#1A1610", fill_opacity=1.0) \
        .move_to(TC + UP * (TH / 2 - 0.55 + 0.14))
    dots = VGroup(*[Dot(radius=0.075, color=c).move_to(TC + np.array([-TW / 2 + 0.4 + 0.28 * i, TH / 2 - 0.275, 0]))
                    for i, c in enumerate((ERR_RED, GOLD_BRIGHT, TEAL))])
    fname = _tex(r"\mathtt{lerp.py}", 24, STONE_AXIS).move_to(TC + UP * (TH / 2 - 0.275))
    badge_py = _chip("Python", GOLD_LIGHT, 20, pad_x=0.22, pad_y=0.08).move_to(TC + np.array([TW / 2 - 2.35, TH / 2 - 0.275, 0]))
    badge_np = _chip("NumPy", TEAL, 20, pad_x=0.22, pad_y=0.08).move_to(TC + np.array([TW / 2 - 0.95, TH / 2 - 0.275, 0]))
    term = VGroup(body, bar, bar_fix, dots, fname, badge_py, badge_np)
    _hud(scene, term, z=70)

    kw = "#E58BBF"
    LINES = (
        ("import numpy as np", {"import": kw, "as": kw, "numpy": GOLD_LIGHT, "np": GOLD_LIGHT}),
        ("", {}),
        ("u_old = np.array([1.0, 2.0])", {"np": GOLD_LIGHT, "array": BASE_C, "1.0": TEAL, "2.0": TEAL}),
        ("v     = np.array([3.0, 1.0])", {"np": GOLD_LIGHT, "array": BASE_C, "3.0": TEAL, "1.0": TEAL}),
        ("alpha = 0.3", {"0.3": TEAL}),
        ("", {}),
        ("u_new = (1 - alpha) * u_old + alpha * v", {}),
        ("print(u_new)", {"print": BASE_C}),
    )
    code = VGroup()
    x_left = TC[0] - TW / 2 + 0.55
    y = TC[1] + TH / 2 - 0.88
    for txt, tok in LINES:
        t = _code_line(txt if txt else " ", 24, tok)
        t.move_to([x_left + t.width / 2, y, 0])
        code.add(t)
        y -= 0.42 if txt != LINES[6][0] else 0.52
    _hud(scene, code, z=72)

    scene.play(FadeIn(term, shift=UP * 0.2), run_time=0.8)

    _wait_until(scene, t0, T["type"])
    cap.clear(run_time=0.4)
    for t in code:
        if t.text.strip():
            scene.play(AddTextLetterByLetter(t, time_per_char=0.035), run_time=max(0.3, 0.035 * len(t.text)))
        else:
            scene.add(t)

    # ---------- ربط الصيغة بالكود ----------
    _wait_until(scene, t0, T["link"])
    hl = _hud(scene, SurroundingRectangle(code[6], color=GOLD_BRIGHT, buff=0.06, corner_radius=0.07, stroke_width=2.4),
              z=75)
    xr = TC[0] + TW / 2 + 0.45
    corners = [f.get_right() + RIGHT * 0.2, np.array([xr, f.get_center()[1], 0.0]),
               np.array([xr, hl.get_center()[1], 0.0]), hl.get_right() + RIGHT * 0.02]
    _path = VMobject().set_points_as_corners(corners)
    link = _hud(scene, DashedVMobject(_path, num_dashes=40, dashed_ratio=0.55).set_color(GOLD_BRIGHT)
                .set_stroke(width=2.2), z=75)
    out = _hud(scene, _boxed(_tex(r"\mathtt{[\,1.6\ \ 1.7\,]}", 30, TEAL), TEAL, 0.24, 0.08)
               .move_to([TC[0] + TW / 2 - 1.6, code[7].get_center()[1], 0]), z=76)
    scene.play(Create(hl), Create(link), run_time=0.9)
    scene.play(FadeIn(out, scale=0.9), run_time=0.7)
    cap.set("عمليتين بسيطتين بس: جمع وضرب في رقم قياسي.. أساس خوارزميات ذكية!", GOLD_BRIGHT, run_time=0.6)
    _wait_until(scene, t0, 59.5)
    _pulse([f, out], GOLD_BRIGHT, 1.06, run=0.7)

    # ==========================================================
    # 4) ترويج الحلقة 8 (62.5s → 77.2s)
    # ==========================================================
    _wait_until(scene, t0, T["promo"])
    cap.clear(extra=[FadeOut(VGroup(term, code, f, hl, link, out))], run_time=0.8)
    k = _hud(scene, _fit(_ar("الحلقة القادمة", 26, COPPER_TERRA, True), 6.0).move_to([0, 1.5, 0]), z=110)
    rule = _hud(scene, Line(LEFT * 1.6, RIGHT * 1.6, color=GOLD_MUTED, stroke_width=2.0).move_to([0, 1.0, 0]), z=110)
    t8 = _hud(scene, _fit(_ar("الحلقة الثامنة", 58, IVORY_WHITE, True), 11.0).move_to([0, 0.35, 0]), z=110)
    t8b = _hud(scene, _fit(_ar("تطبيق عملي بالـ Python — مثال ذكاء اصطناعي!", 34, GOLD_LIGHT, True), 11.5)
               .move_to([0, -0.55, 0]), z=110)
    b1 = _hud(scene, _chip("Python", GOLD_LIGHT, 22).move_to([-1.1, -1.55, 0]), z=110)
    b2 = _hud(scene, _chip("NumPy", TEAL, 22).move_to([1.1, -1.55, 0]), z=110)
    scene.play(FadeIn(k, shift=DOWN * 0.12), run_time=0.5)
    scene.play(Create(rule), FadeIn(t8, shift=UP * 0.15), run_time=0.7)
    scene.play(FadeIn(t8b, shift=UP * 0.12), FadeIn(b1, shift=UP * 0.1), FadeIn(b2, shift=UP * 0.1), run_time=0.8)

    _pulse([b1], GOLD_LIGHT, 1.2, run=0.7)
    _pulse([b2], TEAL, 1.2, run=0.7)

    _wait_until(scene, t0, T["bye"])
    cap.set("وأشوفكم الحلقة الجاية بإذن الله", GOLD_BRIGHT, run_time=0.6)

    # ---------- إقفال (جوه الـ 4.6 ثانية صمت الأخيرة) ----------
    _wait_until(scene, t0, 73.5)
    cap.clear(extra=[FadeOut(VGroup(k, rule, t8, t8b, b1, b2, title))], run_time=1.3)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene09(self)