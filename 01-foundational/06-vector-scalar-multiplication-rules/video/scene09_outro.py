import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD,
    GOLD_LIGHT,
    GOLD_BRIGHT,
    GOLD_MUTED,
    BRONZE,
    COPPER_TERRA,
    IVORY_WHITE,
    LABEL_MUTED,
    STONE_AXIS,
    TEAL,
)

from episode_06_common import (
    _ar, _boxed, _chip, _fit, _Cap, _wait_until, _hud, play_chapter_title,
)

# الحلقة 06 — المشهد 9: الخاتمة
#   1) العشر قواعد بفصليهم (الجمع 1-5 / الضرب 6-10)   2) الحلقة الجاية: أمثلة عملية واختبار "متجه ولا لأ؟"
#   3) الجبر المجرد: الزمرة (Group) والحقل (Field) → فضاء المتجهات   4) سلسلة مستقبلية   5) سلام
#   كل العناصر HUD ثابتة على الشاشة (من غير نسيج) — كل مرحلة بتتمسح بالكامل قبل اللي بعدها.

FAST = bool(os.environ.get("FAST"))

ADD_C = GOLD_LIGHT         # فصل الجمع + الزمرة (#F7DC6F ذهبي منوّر)
MUL_C = TEAL               # فصل الضرب + الحقل (#4FA7A0 تيل)
VEC_C = COPPER_TERRA       # فضاء المتجهات + الجذور (#FF7043 نحاسي)
ALG_C = BRONZE             # الجبر المجرد + السلسلة (#FFD54F برونزي دافي)
BG_CARD = "#14100A"

T = {
    "ten": 4.0,           # "وبكده نكون خلصنا قصة العشر قواعد كلها بالفصلين بتوعها" (4.5s)
    "ten_ch1": 9.8,       # "فصل قواعد الجمع"
    "ten_ch2": 11.8,      # "وفصل قواعد الضرب في رقم قياسي"
    "next": 15.2,         # "وإن شاء الله في الحلقة الجاية هنبدأ نحل أمثلة عملية..."
    "next_ops": 19.5,     # "ونشوف إزاي بنطبق عملية الجمع وعملية الضرب..."
    "deep": 26.0,         # "لكن قبل ما أختم، عايز أقول لك على حاجة مهمة"
    "deep_got": 30.8,     # "إنت دلوقتي خلاص استوعبت المعنى الهندسي والحدسي للقواعد العشر"
    "roots": 36.2,        # "لكن لو حابب تغوص أكتر في الجذور المجردة للقواعد دي..."
    "roots_origin": 43.0, # "في أصول الرياضيات نفسها"
    "algebra": 50.2,      # "الفرع ده اسمه الجبر المجرد، أو الـ Abstract Algebra"
    "alg_two": 56.0,      # "وفي الفرع ده إحنا بندرس كائنين أساسيين اتبنى عليهم فضاء المتجهات كله"
    "group": 63.2,        # "أول كائن اسمه الزمرة، أو الـ Group..."
    "field": 75.0,        # "وتاني كائن اسمه الحقل..."
    "vec_built": 84.0,    # "وبنستخدمه عشان نقدر نقيس ونوصف بيه البنية الرياضية دي"
    "series": 90.8,       # "وإن كان في العمر بقية إن شاء الله، هيكون فيه سلسلة متخصصة..."
    "series_after": 103.0,# "لكن بعد ما نخلص الكورسات التأسيسية بإذن الله"
    "end_ep": 108.5,      # "وبكده نكون وصلنا لنهاية الحلقة"
    "bye": 112.0,         # "وأشوفكم الحلقة الجاية بإذن الله"
    "salam": 115.0,       # "سلام عليكم"
    "end": 120.0,
}


def _node(n, color, x, y):
    halo = Circle(radius=0.46, stroke_width=0, fill_color=color, fill_opacity=0.16)
    ring = Circle(radius=0.34, stroke_width=2.6, stroke_color=color, fill_color=BG_CARD, fill_opacity=0.95)
    num = _ar(str(n), 24, color, True)
    g = VGroup(halo, ring, num)
    g.move_to([x, y, 0])
    return g


RULE_NAMES = ["الإغلاق", "المحايد", "المعكوس", "الإبدال", "الدمج",
              "الإغلاق", "المحايد", "التوافق", "التوزيع على الأعداد", "التوزيع على المتجهات"]


def _name_box(txt, color):
    t = _fit(_ar(txt, 28, color, True), 3.6)
    w = max(t.width + 0.8, 2.6)
    rect = RoundedRectangle(corner_radius=0.16, width=w, height=t.height + 0.44, stroke_color=color,
                            stroke_width=1.8, fill_color=BG_CARD, fill_opacity=0.9)
    t.move_to(rect)
    return VGroup(rect, t)


def _bracket(x_a, x_b, y, color):
    """قوس أفقي مفتوح لتحت (خط + سنين صغيرين)."""
    pts = [[x_a, y + 0.14, 0], [x_a, y, 0], [x_b, y, 0], [x_b, y + 0.14, 0]]
    m = VMobject().set_points_as_corners(pts)
    m.set_stroke(color, 2.4, 0.9)
    m.set_fill(opacity=0)
    return m


def _poly(pts, color, w=2.2, op=0.85):
    m = VMobject().set_points_as_corners([np.array(p, dtype=float) for p in pts])
    m.set_stroke(color, w, op)
    m.set_fill(opacity=0)
    return m


def play_scene09(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, max_w=10.4, wrap=True)

    # ==========================================================
    # أ) العنوان في أول 4 ثواني (0.0 -> 4.0)
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل التاسع", "الخاتمة",
        k_in=0.5, t_in=0.7, hold=1.6, t_out=0.8,
    )
    _wait_until(scene, t0, T["ten"])

    # ==========================================================
    # ب) العشر قواعد بفصليهم + أسماء القواعد الـ 10 (4.0 -> 15.2)
    # ==========================================================
    ny = 1.95
    xs = [4.5 - i * 1.0 for i in range(10)]
    nodes = [_node(i + 1, ADD_C if i < 5 else MUL_C, xs[i], ny) for i in range(10)]
    _hud(scene, *nodes)
    spine = _hud(scene, Line([xs[0], ny, 0], [xs[-1], ny, 0], color=STONE_AXIS, stroke_width=2.0), z=90)
    br1 = _hud(scene, _bracket(xs[0] + 0.4, xs[4] - 0.4, 1.22, ADD_C))
    br2 = _hud(scene, _bracket(xs[5] + 0.4, xs[9] - 0.4, 1.22, MUL_C))
    lab1 = _hud(scene, _fit(_ar("فصل قواعد الجمع", 24, ADD_C, True), 4.0).move_to([(xs[0] + xs[4]) / 2, 0.78, 0]))
    lab2 = _hud(scene, _fit(_ar("فصل قواعد الضرب في رقم قياسي", 24, MUL_C, True), 4.2).move_to([(xs[5] + xs[9]) / 2, 0.78, 0]))

    def _rule_pill(num, txt, col):
        t = _fit(_ar(f"{num} · {txt}", 19, col, True), 3.6)
        return _boxed(t, col, pad_x=0.22, pad_y=0.07, corner=0.12)

    chips1 = VGroup(*[_rule_pill(i + 1, RULE_NAMES[i], ADD_C) for i in range(5)]).arrange(DOWN, buff=0.09)
    chips2 = VGroup(*[_rule_pill(i + 1, RULE_NAMES[i], MUL_C) for i in range(5, 10)]).arrange(DOWN, buff=0.09)
    chips1.next_to(lab1, DOWN, buff=0.24)
    chips2.next_to(lab2, DOWN, buff=0.24)
    _hud(scene, chips1, chips2)

    cap.set("وبكده نكون خلصنا قصة العشر قواعد كلها بالفصلين بتوعها", ALG_C, run_time=0.6)
    scene.play(FadeIn(spine), run_time=0.3)
    scene.play(LaggedStart(*[FadeIn(n, scale=0.8) for n in nodes], lag_ratio=0.09), run_time=1.6)
    scene.play(LaggedStart(*[n[0].animate.set_fill(opacity=0.45) for n in nodes], lag_ratio=0.06), run_time=0.8)
    scene.play(*[n[0].animate.set_fill(opacity=0.18) for n in nodes], run_time=0.4)

    _wait_until(scene, t0, T["ten_ch1"])
    cap.set("فصل قواعد الجمع (1-5).. وفصل قواعد الضرب في رقم قياسي (6-10)", GOLD_BRIGHT,
            extra=[Create(br1), FadeIn(lab1, shift=UP * 0.1)], run_time=0.6)
    scene.play(
        *[n[0].animate.set_fill(opacity=0.45) for n in nodes[:5]],
        LaggedStart(*[FadeIn(ch, shift=UP * 0.08) for ch in chips1], lag_ratio=0.14),
        run_time=1.1,
    )

    _wait_until(scene, t0, T["ten_ch2"])
    scene.play(Create(br2), FadeIn(lab2, shift=UP * 0.1),
               *[n[0].animate.set_fill(opacity=0.18) for n in nodes[:5]],
               *[n[0].animate.set_fill(opacity=0.45) for n in nodes[5:]], run_time=0.6)
    scene.play(LaggedStart(*[FadeIn(ch, shift=UP * 0.08) for ch in chips2], lag_ratio=0.14), run_time=1.1)
    scene.play(*[n[0].animate.set_fill(opacity=0.18) for n in nodes[5:]], run_time=0.4)

    # ==========================================================
    # ج) الحلقة الجاية: أمثلة عملية (15.2 -> 26.0)
    # ==========================================================
    _wait_until(scene, t0, T["next"])
    cap.set("في الحلقة الجاية هنبدأ نحل أمثلة عملية ونطبق العمليتين مع بعض", GOLD_BRIGHT,
            extra=[FadeOut(VGroup(*nodes, spine, br1, br2, lab1, lab2, chips1, chips2))], run_time=0.7)
    ex = _chip("الحلقة الجاية", VEC_C, 28, pad_x=0.45, pad_y=0.16).move_to([0, 1.9, 0])
    ca = _chip("عملية الجمع", ADD_C, 26, pad_x=0.35, pad_y=0.16)
    cm = _fit(_chip("عملية الضرب في رقم قياسي", MUL_C, 26, pad_x=0.35, pad_y=0.16), 4.6)
    plus = _ar("+", 40, ALG_C, True)
    GAP = 0.9
    D = max(ca.width, cm.width) / 2 + plus.width / 2 + GAP
    ca.move_to([D, 0.1, 0])
    cm.move_to([-D, 0.1, 0])
    plus.move_to([0, 0.1, 0])
    ytop = ex.get_bottom()[1]
    ymid = (ytop + ca.get_top()[1]) / 2
    l1 = _poly([[0, ytop, 0], [0, ymid, 0], [ca.get_center()[0], ymid, 0], [ca.get_center()[0], ca.get_top()[1], 0]], ADD_C)
    l2 = _poly([[0, ytop, 0], [0, ymid, 0], [cm.get_center()[0], ymid, 0], [cm.get_center()[0], cm.get_top()[1], 0]], MUL_C)
    flow = VGroup(ex, ca, plus, cm, l1, l2)
    _hud(scene, ex, ca, plus, cm, l1, l2)
    scene.play(FadeIn(ex, shift=UP * 0.1), run_time=0.8)

    _wait_until(scene, t0, T["next_ops"])
    scene.play(Create(l1), FadeIn(ca, shift=UP * 0.1), run_time=0.9)
    scene.play(Create(l2), FadeIn(cm, shift=UP * 0.1), FadeIn(plus), run_time=0.9)
    scene.play(Indicate(plus, color=ALG_C, scale_factor=1.2), run_time=1.0)

    # ==========================================================
    # د) الغوص أعمق: الجبر المجرد (26.0 -> 90.8)
    # ==========================================================
    _wait_until(scene, t0, T["deep"])
    cap.set("لكن قبل ما أختم.. عايز أقول لك على حاجة مهمة", LABEL_MUTED,
            extra=[FadeOut(flow)], run_time=0.8)

    _wait_until(scene, t0, T["deep_got"])
    cap.set("إنت دلوقتي خلاص استوعبت المعنى الهندسي والحدسي للقواعد العشر", ADD_C, run_time=0.7)
    got_box = _hud(scene, _boxed(
        VGroup(_ar("القواعد العشر ✓", 28, MUL_C, True),
               _ar("المعنى الهندسي والحدسي", 21, LABEL_MUTED, False)).arrange(DOWN, buff=0.1),
        MUL_C, 0.45, 0.18).move_to([0, 1.45, 0]))
    scene.play(FadeIn(got_box, shift=UP * 0.1), run_time=0.9)

    _wait_until(scene, t0, T["roots"])
    cap.set("لكن لو حابب تغوص أكتر في الجذور المجردة للقواعد دي..", VEC_C, run_time=0.7)
    roots_box = _hud(scene, _boxed(
        VGroup(_ar("الجذور المجردة", 28, VEC_C, True),
               _ar("اتبنت منين في أصول الرياضيات؟", 21, ALG_C, False)).arrange(DOWN, buff=0.1),
        VEC_C, 0.45, 0.18).move_to([0, -0.55, 0]))
    root_ar = _hud(scene, Arrow(got_box.get_bottom(), roots_box.get_top(), buff=0.14, color=VEC_C, stroke_width=4.0))
    scene.play(GrowArrow(root_ar), FadeIn(roots_box, shift=DOWN * 0.1), run_time=1.0)

    _wait_until(scene, t0, T["roots_origin"])
    cap.set("وتشوف هي اتبنت منين في أصول الرياضيات نفسها", ALG_C, run_time=0.7)
    scene.play(Indicate(roots_box, color=VEC_C), run_time=1.2)

    _wait_until(scene, t0, T["algebra"])
    top = _boxed(VGroup(_ar("الجبر المجرد", 30, ALG_C, True),
                        _ar("Abstract Algebra", 20, LABEL_MUTED, False)).arrange(DOWN, buff=0.1),
                 ALG_C, 0.4, 0.16)
    top.move_to([0, 2.55, 0])

    def _card_box(name, en, l1, l2, color, x):
        body = VGroup(_ar(name, 30, color, True), _ar(en, 20, LABEL_MUTED, False),
                      _fit(_ar(l1, 21, IVORY_WHITE, False), 4.2), _fit(_ar(l2, 21, IVORY_WHITE, False), 4.2)
                      ).arrange(DOWN, buff=0.1)
        return _boxed(body, color, 0.4, 0.22).move_to([x, 0.15, 0])

    grp = _card_box("الزمرة", "Group", "جوهر البنية الرياضية", "لقواعد الجمع لوحدها", ADD_C, 3.0)
    fld = _card_box("الحقل", "Field", "قاموس الأرقام القياسية", "وقواعدها اللي بنقيس بيها", MUL_C, -3.0)
    base = _chip("فضاء المتجهات", VEC_C, 26, pad_x=0.38, pad_y=0.14).move_to([0, -1.6, 0])
    gtop = grp.get_top()[1]
    btop = top.get_bottom()[1]
    mid = (btop + gtop) / 2
    c1 = _poly([[0, btop, 0], [0, mid, 0], [3.0, mid, 0], [3.0, gtop, 0]], ADD_C)
    c2 = _poly([[0, btop, 0], [0, mid, 0], [-3.0, mid, 0], [-3.0, gtop, 0]], MUL_C)
    gb = grp.get_bottom()[1]
    by = base.get_center()[1]
    bh = base.width / 2
    d1 = _poly([[3.0, gb, 0], [3.0, by, 0], [bh, by, 0]], ADD_C)
    d2 = _poly([[-3.0, gb, 0], [-3.0, by, 0], [-bh, by, 0]], MUL_C)
    _hud(scene, top, grp, fld, base, c1, c2, d1, d2)

    cap.set("فده بياخدنا لفرع متقدم وجميل جداً: الجبر المجرد", ALG_C,
            extra=[FadeOut(VGroup(got_box, root_ar, roots_box)), FadeIn(top, shift=DOWN * 0.1)], run_time=1.0)

    _wait_until(scene, t0, T["alg_two"])
    cap.set("بندرس فيه كائنين أساسيين اتبنى عليهم فضاء المتجهات كله", LABEL_MUTED, run_time=0.7)
    scene.play(Create(c1), Create(c2), run_time=0.9)

    _wait_until(scene, t0, T["group"])
    cap.set("أول كائن: الزمرة (Group) ← جوهر البنية لقواعد الجمع لوحدها", ADD_C,
            extra=[FadeIn(grp, shift=UP * 0.1)], run_time=0.9)
    scene.wait(2.5)
    scene.play(Indicate(grp, color=ADD_C), run_time=1.0)

    _wait_until(scene, t0, T["field"])
    cap.set("تاني كائن: الحقل (Field) ← قاموس الأرقام القياسية وقواعدها", MUL_C,
            extra=[FadeIn(fld, shift=UP * 0.1)], run_time=0.9)

    _wait_until(scene, t0, T["vec_built"])
    cap.set("بنقيس ونوصف بيه البنية الرياضية.. ومنهم اتبنى فضاء المتجهات", VEC_C,
            extra=[Create(d1), Create(d2), FadeIn(base, shift=UP * 0.1)], run_time=1.1)

    # ==========================================================
    # هـ) السلسلة المستقبلية (90.8 -> 108.5)
    # ==========================================================
    _wait_until(scene, t0, T["series"])
    series = _boxed(VGroup(_ar("سلسلة الجبر المجرد", 32, ALG_C, True),
                           _ar("شرح بصري مبسط للكائنات الرياضية", 22, LABEL_MUTED, False)).arrange(DOWN, buff=0.14),
                    ALG_C, 0.5, 0.26).move_to([0, 0.75, 0])
    _hud(scene, series)
    cap.set("وإن كان في العمر بقية إن شاء الله، هتكون فيه سلسلة متخصصة في القناة", GOLD_BRIGHT,
            extra=[FadeOut(VGroup(top, grp, fld, base, c1, c2, d1, d2)), FadeIn(series, shift=UP * 0.1)], run_time=1.0)

    _wait_until(scene, t0, T["series_after"])
    after_chip = _hud(scene, _chip("المرحلة الحالية: استكمال الكورسات التأسيسية", MUL_C, 22, pad_x=0.35, pad_y=0.14)
                      .move_to([0, -0.75, 0]))
    cap.set("لكن بعد ما نخلص الكورسات التأسيسية بإذن الله", ADD_C,
            extra=[FadeIn(after_chip, shift=UP * 0.1)], run_time=0.8)

    # ==========================================================
    # و) سلام + قفل الحلقة (108.5 -> 120.0)
    # ==========================================================
    _wait_until(scene, t0, T["end_ep"])
    cap.set("وبكده نكون وصلنا لنهاية الحلقة", LABEL_MUTED,
            extra=[FadeOut(VGroup(series, after_chip))], run_time=0.7)

    _wait_until(scene, t0, T["bye"])
    bye = _hud(scene, _fit(_ar("وأشوفكم الحلقة الجاية بإذن الله", 40, IVORY_WHITE, True), 11.0).move_to([0, 0.45, 0]))
    cap.clear(run_time=0.5)
    scene.play(FadeIn(bye, shift=UP * 0.12), run_time=0.8)

    _wait_until(scene, t0, T["salam"])
    salam_txt = _hud(scene, _ar("سلام عليكم", 36, ALG_C, True).move_to([0, -0.55, 0]))
    scene.play(FadeIn(salam_txt, shift=UP * 0.1), run_time=0.6)
    scene.wait(1.8)
    scene.play(FadeOut(bye), FadeOut(salam_txt), FadeOut(title), run_time=1.2)
    scene.clear()
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene09(self)