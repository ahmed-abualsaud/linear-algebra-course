import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C,
    Plane2D, arrow2, live_arrow, glow_dot, pulse_ring, check_icon, cross_icon, magnifier_icon, warn_icon,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, mt,
    play_chapter_title,
)

# الحلقة 07 — الفصل 6: الاختبار الأول — فخ الخط اللي مش معدي بنقطة الأصل
#   L : y = x + 2   ← جهاز كشف القواعد (3 اختبارات) ← الخط بيفشل في كلهم.
#   لقطة إضافية: الخط بينزل لتحت لحد ما يعدي بالأصل فالنقاط الطايرة بترجع عليه والاختبارات بتنجح.

T = {
    "title_end": 3.6,    # نهاية عنوان الفصل وبداية ظهور المستوى واللوحة
    "intro": 8.0,        # "وندخل في اختبار كشف المتجهات المزيفة"
    "recall": 15.5,      # "إن أي فضاء بيحقق العشر قواعد.. ولو قاعدة واحدة وقعت"
    "line": 37.2,        # "عبارة عن خط مستقيم.. y = x + 2.. بالرمز L"
    "problem": 58.5,     # "المشكلة هي إن الخط مش معدي على نقطة الأصل (0,0)"
    "ask": 68.8,         # "فالسؤال هنا: هل الخط ده نقدر نعتبره فضاء متجهات؟"
    "aside": 76.5,       # "إنت هنا طبعاً ممكن تقولي استنى ما تكملش.. محورين لبُعد واحد؟"
    "aside_end": 106.2,  # "والإجابة المباشرة.. إن مفيش حاجة تمنعك"
    "device": 137.5,     # "طيب يلا بينا نكمل ونشغّل جهاز كشف القواعد"
    "t1": 151.2,         # "وخلينا نجرب ونشوف هل النقطة (0,0) موجودة جوه الخط؟"
    "t1_fail": 157.7,    # "عوض بـ x تساوي 0 هتلاقي y بتساوي 2.. مش موجودة"
    "t2": 171.0,         # "طيب تعالى دلوقتي نختبر شرط الإغلاق الجمعي"
    "t2_sum": 188.0,     # "اجمعهم بقى على بعض.. هيطلع الناتج (1,5)"
    "t2_fail": 199.0,    # "بص كده على النقطة (1,5).. طارت برا الخط تماماً"
    "t3": 212.3,         # "ونفس الكارثة هتحصل لو جربت شرط الإغلاق الضربي"
    "t3_fail": 223.8,    # "هتطلع (0,4).. برضو نطّت برا الخط"
    "verdict": 231.5,    # "وبكده الخط ده يكون فشل في الاختبار"
    "why": 237.6,        # "والسبب الحقيقي هو إنه ما احتواش نقطة الأصل"
    "slide": 242.4,      # "عشان كده أي خط أو مستوى.. لازم يكون بيعدي على نقطة الأصل"
    "slide_end": 247.5,  # لحظة وصول الخط لنقطة الأصل
    "end": 257.2,        # نهاية التسجيل (04:17.2)
}

ORG = (-4.0, -0.2)
UNIT = 0.54
CARD_C = (3.2, -0.4)
CARD_W, CARD_H = 6.0, 5.7
ROW_X = CARD_C[0]
LC = COPPER_TERRA
L_, R_ = "\u2066", "\u2069"      # عزل الرياضيات داخل النص العربي


def _tag(txt, color, size=24):
    m = _tex(txt, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


def play_scene06(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.25, x=-3.2, max_w=6.2, wrap=True)

    title = play_chapter_title(scene, "الفصل السادس", "الاختبار الأول\nفخ الخط الذي لا يمر بنقطة الأصل",
                               hold=1.4, k_in=0.5, t_in=0.8, t_out=0.9)

    def _pulse(mobs, color=GOLD_LIGHT, sf=1.18, run=0.9):
        scene.play(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run)

    def _cycle(key, steps, gap=2.6):
        """يملا الفترات الطويلة بإبراز متتابع للعناصر المتكلَّم عنها من غير ما يعدّي until."""
        until = T[key] if isinstance(key, str) else key
        i = 0
        while scene.time - t0 < until - 1.4 and i < 2:
            mobs, col, sf = steps[i % len(steps)]
            _pulse(mobs, col, sf)
            if scene.time - t0 < until - gap - 0.1:
                scene.wait(gap)
            i += 1
        _wait_until(scene, t0, until)

    plane = Plane2D(ORG, UNIT, xr=(-5, 6), yr=(-3, 6), label_step=2, show_zero_label=False)
    _hud(scene, plane, z=1)
    P = plane.P
    card = _card(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                 title="جهاز كشف القواعد", title_font_size=20)

    b = ValueTracker(2.0)     # الخط: y = x + b

    def line_pts():
        bb = b.get_value()
        x0, x1 = max(-4.6, -2.9 - bb), min(4.8, 5.9 - bb)
        return P(x0, x0 + bb), P(x1, x1 + bb)

    line_core = Line(*line_pts(), color=LC, stroke_width=6.0)
    line_glow = Line(*line_pts(), color=LC, stroke_width=18, stroke_opacity=0.2)
    for m in (line_core, line_glow):
        m.add_updater(lambda mm: mm.put_start_and_end_on(*line_pts()))
    L = VGroup(line_glow, line_core)
    _hud(scene, L, z=6)

    # ---------- جهاز الاختبار (3 صفوف) ----------
    ROWS = (
        ("وجود نقطة الأصل", r"\mathbf{0}\in L\ ?", 1.0),
        ("الإغلاق الجمعي", r"\mathbf{u}+\mathbf{v}\in L\ ?", -0.2),
        ("الإغلاق الضربي", r"c\,\mathbf{u}\in L\ ?", -1.4),
    )
    rows, slots = [], []
    for name, sub, y in ROWS:
        rect = RoundedRectangle(corner_radius=0.16, width=5.4, height=0.95, stroke_color=STONE_AXIS, stroke_width=1.6,
                                fill_color=BG_CARD, fill_opacity=0.9).move_to([ROW_X, y, 0])
        lab = _fit(_ar(name, 24, IVORY_WHITE, True), 2.6).move_to([ROW_X + 1.2, y + 0.17, 0])
        sb = _fit(_tex(sub, 26, GOLD_LIGHT), 2.4).move_to([ROW_X + 1.2, y - 0.2, 0])
        g = VGroup(rect, lab, sb)
        _hud(scene, g, z=100)
        rows.append(g)
        slots.append(np.array([ROW_X - 2.25, y, 0.0]))

    def pending():
        return Circle(radius=0.13, stroke_color=STONE_AXIS, stroke_width=2.4, fill_opacity=0)

    status = [None, None, None]

    def put_icon(i, ic, anim_in=True):
        ic.move_to(slots[i])
        _hud(scene, ic, z=120)
        status[i] = ic
        return ic

    _wait_until(scene, t0, T["title_end"])
    scene.play(FadeIn(plane, shift=UP * 0.1), card.animate_shell(run_time=1.2, show_reflection=False), run_time=1.2)

    # لوحة القواعد العشر: كل لوحة = قاعدة من قواعد فضاء المتجهات
    RULES = (                                   # (الاسم، هل الخط L يحققها؟)
        ("الإغلاق الجمعي", False), ("الإبدال", True), ("التجميع", True), ("المتجه الصفري", False),
        ("المعكوس الجمعي", False), ("الإغلاق الضربي", False), ("توزيع المتجهات", True),
        ("توزيع الأعداد", True), ("دمج الضرب", True), ("الواحد", True),
    )
    PW, PH = 0.84, 0.8

    def _plate(k, name):
        glow = RoundedRectangle(corner_radius=0.13, width=PW + 0.06, height=PH + 0.06, stroke_color=STONE_AXIS,
                                stroke_width=6, fill_opacity=0).set_stroke(opacity=0.0)
        base = RoundedRectangle(corner_radius=0.12, width=PW, height=PH, stroke_color=STONE_AXIS, stroke_width=1.8,
                                fill_color="#15100A", fill_opacity=0.96)
        inset = RoundedRectangle(corner_radius=0.09, width=PW - 0.12, height=PH - 0.12, stroke_color="#000000",
                                 stroke_width=1.2, fill_opacity=0).set_stroke(opacity=0.55)
        hl = Line([-PW / 2 + 0.16, PH / 2 - 0.035, 0], [PW / 2 - 0.16, PH / 2 - 0.035, 0], color=IVORY_WHITE,
                  stroke_width=1.4).set_stroke(opacity=0.22)
        num = _tex(str(k + 1), 17, STONE_AXIS).move_to([-PW / 2 + 0.17, PH / 2 - 0.17, 0])
        words = name.split(" ")
        lines = VGroup(*[_ar(w, 12, IVORY_WHITE, True) for w in words]).arrange(DOWN, buff=0.04)
        lines = _fit(lines, PW - 0.22).move_to([0, -0.12, 0])
        return VGroup(glow, base, inset, hl, num, lines)

    sqs = VGroup(*[_plate(k_, n_) for k_, (n_, _ok) in enumerate(RULES)])
    for k_, g_ in enumerate(sqs):
        g_.move_to([ROW_X + (k_ % 5 - 2) * 1.04, 1.1 - (k_ // 5) * 1.0, 0])
    _hud(scene, sqs, z=100)
    scene.play(LaggedStart(*[FadeIn(g_, shift=UP * 0.1) for g_ in sqs], lag_ratio=0.08), run_time=1.0)
    _cycle("intro", [([sqs], GOLD_LIGHT, 1.04)])
    cap.set("نقلب الآية.. تحدي كشف المتجهات المزيفة!", GOLD_LIGHT)

    _cycle("recall", [([sqs], GOLD_LIGHT, 1.04)])
    cap.set("أي فضاء بيحقق العشر قواعد = فضاء متجهات.. ولو قاعدة واحدة وقعت، لأ", TEAL)

    badges = VGroup()

    def _judge(k_):
        """يلوّن اللوحة k_: تيل لو الخط L بيحقق القاعدة، أحمر لو لأ (مع علامة ✓ / ✗)."""
        ok = RULES[k_][1]
        col = TEAL if ok else ERR_RED
        pl = sqs[k_]
        icon = check_icon(col, 0.55) if ok else cross_icon(col, 0.5, 3.0)
        icon.move_to(pl[1].get_center() + np.array([PW / 2 - 0.2, PH / 2 - 0.2, 0]))
        _hud(scene, icon, z=101)
        badges.add(icon)
        scene.play(pl[1].animate.set_stroke(col, 2.4).set_fill(col, 0.2),
                   pl[0].animate.set_stroke(col, 6, 0.26),
                   pl[4].animate.set_color(col), FadeIn(icon, scale=1.6), run_time=0.4)

    # ==========================================================
    # الخط L
    # ==========================================================
    _cycle("line", [([sqs], GOLD_LIGHT, 1.04)])
    scene.add(L)
    scene.play(Create(line_core), FadeIn(line_glow), run_time=1.6)
    t_L = _hud(scene, VGroup(_tex("L", 34, LC), _tex(r":\ y=x+2", 30, IVORY_WHITE)).arrange(RIGHT, buff=0.12)
               .move_to(P(1.8, 3.8)), z=20)
    _tw = t_L.width
    t_L.add_updater(lambda m: m.move_to(P(1.8, 1.8 + b.get_value()) + np.array([0.3 + _tw / 2, -0.1, 0.0])))
    t_L[0].set_stroke("#000000", 4, background=True)
    t_L[1].set_stroke("#000000", 4, background=True)
    cap.set("الجزء اللي هنختبره: خط مستقيم  %sy = x + 2%s  ونرمز له بالرمز %sL%s" % (L_, R_, L_, R_), LC,
            extra=[FadeIn(t_L, shift=UP * 0.1)])
    _wait_until(scene, t0, 47.0)   # "نرمز للمجموعة دي بالرمز L"
    _pulse([t_L], LC, 1.25, run=0.9)

    # ---------- المشكلة: مش معدي بالأصل ----------
    _wait_until(scene, t0, T["problem"])
    org_ring = _hud(scene, DashedVMobject(Circle(radius=0.2, color=IVORY_WHITE, stroke_width=2.4), num_dashes=14)
                    .move_to(P(0, 0)), z=15)
    org_dot = _hud(scene, Dot(P(0, 0), radius=0.06, color=IVORY_WHITE), z=16)
    org_tag = _hud(scene, _tag("(0,0)", IVORY_WHITE, 24).move_to(P(0, 0) + DR * 0.5), z=16)
    icp = _hud(scene, glow_dot(P(0, 2), LC), z=16)
    icp_tag = _hud(scene, _tag("(0,2)", LC, 24).move_to(P(0, 2) + UL * 0.5), z=16)
    up_arr = _hud(scene, arrow2(P(0.0, 0.25), P(0.0, 1.8), GOLD_LIGHT, width=3.0, tip=0.14), z=14)
    up_arr.set_stroke(opacity=0.8)
    cap.set("الخط مش معدي على %s(0,0)%s.. هو مترحّل لفوق خطوتين!" % (L_, R_), ERR_RED,
            extra=[FadeIn(org_ring), FadeIn(org_dot), FadeIn(org_tag), FadeIn(icp), FadeIn(icp_tag),
                   GrowFromPoint(up_arr, P(0, 0.25))])
    pulse_ring(scene, P(0, 0), ERR_RED, r=0.8, run_time=0.8)
    _cycle("ask", [([org_ring, org_tag], IVORY_WHITE, 1.5), ([icp, icp_tag], LC, 1.5), ([up_arr], GOLD_LIGHT, 1.2)])

    cap.set("السؤال: هل الخط ده نقدر نعتبره فضاء متجهات؟", GOLD_BRIGHT, extra=[FadeOut(up_arr)])

    def _leg(col, txt):
        box = RoundedRectangle(corner_radius=0.05, width=0.26, height=0.2, stroke_color=col, stroke_width=2.0,
                               fill_color=col, fill_opacity=0.25)
        return VGroup(box, _fit(_ar(txt, 19, IVORY_WHITE, True), 1.9)).arrange(LEFT, buff=0.12)

    legend = VGroup(_leg(TEAL, "الخط بيحققها"), _leg(ERR_RED, "الخط مبيحققهاش")).arrange(RIGHT, buff=0.5)
    legend.move_to([ROW_X, -0.6, 0])
    _hud(scene, legend, z=100)
    scene.play(FadeIn(legend, shift=UP * 0.1), run_time=0.6)
    for k_ in range(10):
        if scene.time - t0 > T["aside"] - 0.5:
            for kk in range(k_, 10):
                _judge(kk)
            break
        _judge(k_)
        scene.wait(0.15)
    _wait_until(scene, t0, T["aside"])

    # ---------- استطراد: محورين لفضاء بُعد واحد ----------
    asd = _hud(scene, _boxed(_fit(_ar("ليه شبكة بمحورين لفضاء بُعده 1؟", 24, GOLD_LIGHT, True), 5.0),
                             GOLD_LIGHT, 0.24, 0.08).move_to([ROW_X, -0.9, 0]), z=110)
    cap.set("ممكن تسأل: إزاي نوصف فضاء بُعد واحد بشبكة محورين؟", GOLD_LIGHT, extra=[FadeIn(asd, shift=UP * 0.1), FadeOut(legend)])

    _wait_until(scene, t0, 85.0)   # "اللي هما x و y"
    _pulse([plane.axes], BASE_C, 1.04, run=0.8)
    _wait_until(scene, t0, 90.0)   # "الخط المستقيم L"
    _pulse([t_L], LC, 1.25, run=0.8)

    # ---- متجهات الأساس بتترص على الخط L نفسه (زي الحلقة 5) ----
    A_C, B_C = W_C, BASE_C

    def _seg(i, col):
        return arrow2(P(i, 2 + i), P(i + 1, 3 + i), col, width=7.0, tip=0.22)

    e_arr = _seg(0, GOLD_BRIGHT)
    e_tag = _tag(r"\mathbf{e}", GOLD_BRIGHT, 34).move_to(P(0.5, 2.5) + DR * 0.28)
    stack_a = VGroup(*[_seg(i, A_C) for i in range(3)])
    stack_b = VGroup(*[_seg(-i - 1, B_C) for i in range(2)])
    lab_a = _tag(r"3\,\mathbf{e}", A_C, 30).move_to(P(2.0, 4.0) + UL * 0.42)
    lab_b = _tag(r"-2\,\mathbf{e}", B_C, 30).move_to(P(-1.0, 1.0) + UL * 0.42)
    _hud(scene, VGroup(e_arr, e_tag, stack_a, stack_b, lab_a, lab_b), z=32)
    for m_ in (e_arr, e_tag, stack_a, stack_b, lab_a, lab_b):
        scene.remove(m_)

    _wait_until(scene, t0, 94.0)   # "نفس فكرة متجه الوحدة.. على خط الأعداد في الحلقة الخامسة"
    cap.set("زي الحلقة الخامسة: متجهات الأساس بتترص على الخط نفسه", GOLD_LIGHT)
    scene.play(GrowArrow(e_arr), Indicate(icp, scale_factor=1.6, color=GOLD_BRIGHT), run_time=0.9)
    scene.play(FadeIn(e_tag, shift=UP * 0.1), run_time=0.45)
    scene.play(LaggedStart(*[TransformFromCopy(e_arr, a_, path_arc=0.5) for a_ in stack_a], lag_ratio=0.3), run_time=1.8)
    scene.play(FadeIn(lab_a, shift=UP * 0.1), FadeOut(e_tag), run_time=0.5)
    scene.play(LaggedStart(*[TransformFromCopy(e_arr, b_, path_arc=-0.5) for b_ in stack_b], lag_ratio=0.3), run_time=1.6)
    scene.play(FadeIn(lab_b, shift=UP * 0.1), run_time=0.5)
    _wait_until(scene, t0, T["aside_end"])

    asd2 = _hud(scene, _boxed(_fit(_ar("مفيش مانع: عدد المحاور ≥ عدد أبعاد الفضاء", 24, COPPER_TERRA, True), 5.2),
                              COPPER_TERRA, 0.24, 0.08).move_to([ROW_X, -1.7, 0]), z=110)
    demo = VGroup(e_arr, stack_a, stack_b, lab_a, lab_b)
    cap.set("مفيش حاجة تمنع.. المهم المحاور تغطي أبعاد الفضاء", TEAL,
            extra=[FadeIn(asd2, shift=UP * 0.1), FadeOut(demo)])
    _cycle("device", [([asd2], COPPER_TERRA, 1.06), ([asd], GOLD_LIGHT, 1.06), ([t_L], LC, 1.25)])

    # ==========================================================
    # جهاز كشف القواعد
    # ==========================================================
    cap.clear(extra=[FadeOut(VGroup(asd, asd2, sqs, badges))], run_time=0.6)
    scene.play(LaggedStart(*[FadeIn(r, shift=LEFT * 0.2) for r in rows], lag_ratio=0.25), run_time=1.4)
    for i in range(3):
        put_icon(i, pending())
        status[i].set_stroke(opacity=0.0)
    scene.play(*[status[i].animate.set_stroke(opacity=1.0) for i in range(3)], run_time=0.5)
    cap.set("نشغّل جهاز كشف القواعد ونجرّب الاختبارات واحد واحد", GOLD_BRIGHT)
    _wait_until(scene, t0, 145.0)  # "شرط وجود نقطة الأصل أو المحايد الجمعي"
    _pulse([rows[0]], GOLD_BRIGHT, 1.05, run=0.9)

    # ---------- اختبار 1: نقطة الأصل ----------
    _wait_until(scene, t0, T["t1"])
    mag = _hud(scene, magnifier_icon(GOLD_BRIGHT, 2.2).move_to(slots[0]), z=125)
    scene.play(FadeOut(status[0]), FadeIn(mag), rows[0][0].animate.set_stroke(GOLD_BRIGHT, 2.4), run_time=0.6)
    scene.play(mag.animate.shift(P(0, 0) - mag[0].get_center()), run_time=1.6, rate_func=smooth)   # مركز العدسة = نقطة الأصل بالظبط
    cap.set("هل النقطة %s(0,0)%s جوه الخط؟" % (L_, R_), GOLD_BRIGHT)

    _wait_until(scene, t0, T["t1_fail"])
    sub1 = _hud(scene, _boxed(mt("x", "=", "0", r"\;\Rightarrow\;", "y", "=", "2", r"\neq", "0", size=30,
                                 colors={2: IVORY_WHITE, 6: LC, 8: ERR_RED}), ERR_RED, 0.24, 0.08)
                .move_to([ROW_X, -2.4, 0]), z=110)
    gap0 = _hud(scene, DashedLine(P(0, 0.22), P(0, 1.85), color=ERR_RED, stroke_width=3.0, dash_length=0.1), z=15)
    scene.play(FadeIn(sub1, shift=UP * 0.1), Create(gap0), run_time=1.0)
    x1 = _hud(scene, cross_icon(ERR_RED, 2.0, 6.0).move_to(slots[0]), z=125)
    scene.play(FadeOut(mag), FadeIn(x1, scale=1.4), rows[0][0].animate.set_stroke(ERR_RED, 2.4),
               org_ring.animate.set_color(ERR_RED), run_time=0.7)
    status[0] = x1
    cap.set("عوّض بـ x يساوي 0 هتلاقي y يساوي 2.. يعني %s(0,0)%s مش موجودة!" % (L_, R_), ERR_RED)
    _cycle("t2", [([sub1], ERR_RED, 1.06), ([gap0], ERR_RED, 1.2), ([org_ring], ERR_RED, 1.5)])

    # ---------- اختبار 2: الإغلاق الجمعي ----------
    ku, kv = ValueTracker(1.0), ValueTracker(1.0)
    pa, pb = glow_dot(P(0, 2), U_C), glow_dot(P(1, 3), W_C)
    ta = _tag("u=(0,2)", U_C, 24).move_to(P(0, 2) + LEFT * 1.3 + UP * 0.05)
    tb = _tag("v=(1,3)", W_C, 24).move_to(P(1, 3) + RIGHT * 0.85 + DOWN * 0.15)
    for m in (pa, pb, ta, tb):
        _hud(scene, m, z=17)
    a_u = _hud(scene, live_arrow(plane, U_C, (0, 2), ku, width=6.0), z=10)
    a_v = _hud(scene, live_arrow(plane, W_C, (1, 3), kv, width=6.0), z=10)
    scene.play(FadeOut(VGroup(sub1, gap0, icp, icp_tag, org_tag)),
               rows[1][0].animate.set_stroke(GOLD_BRIGHT, 2.4), run_time=0.5)

    _wait_until(scene, t0, 176.5)   # "خد أي نقطتين على الخط، وليكن النقطة (0,2) و (1,3)"
    scene.play(GrowFromPoint(a_u, P(0, 0)), GrowFromPoint(a_v, P(0, 0)), FadeIn(pa), FadeIn(pb), FadeIn(ta), FadeIn(tb),
               run_time=1.2)
    cap.set("نختار نقطتين على الخط: %s(0,2)%s و %s(1,3)%s .. والاتنين بيحققوا المعادلة" % (L_, R_, L_, R_), GOLD_LIGHT)
    _cycle("t2_sum", [([pa, ta], U_C, 1.3), ([pb, tb], W_C, 1.3), ([t_L], LC, 1.25)])

    one = ValueTracker(1.0)
    slide = ValueTracker(0.0)
    a_v2 = _hud(scene, live_arrow(plane, W_C, (1, 3), one, start=lambda: (0.0, 2.0 * slide.get_value()),
                                  width=5.0), z=9)
    a_v2.set_opacity(0.9)
    scene.add(a_v2)
    scene.play(a_v.animate.set_opacity(0.3), slide.animate.set_value(1.0), run_time=1.6, rate_func=smooth)
    a_s = _hud(scene, arrow2(P(0, 0), P(1, 5), H_C, width=8.0), z=12)
    t_s = _hud(scene, _tag("u+v=(1,5)", H_C, 26).move_to(P(1.85, 5.8)), z=18)
    d_s = _hud(scene, glow_dot(P(1, 5), H_C, 0.1), z=18)
    scene.play(GrowFromPoint(a_s, P(0, 0)), run_time=1.1)
    scene.play(FadeIn(d_s), FadeIn(t_s), run_time=0.4)
    cap.set("نجمع الإحداثيات: 0 مع 1 يساوي 1.. و 2 مع 3 يساوي 5.. فالناتج %s(1,5)%s" % (L_, R_), H_C)
    _cycle("t2_fail", [([a_s, d_s, t_s], H_C, 1.2), ([pa, ta], U_C, 1.3), ([pb, tb], W_C, 1.3)])

    gap2 = _hud(scene, DashedLine(P(1, 3.15), P(1, 4.85), color=ERR_RED, stroke_width=3.2, dash_length=0.1), z=15)
    out2 = _hud(scene, _boxed(_fit(_ar("ارتفاع الخط هنا 3.. مش 5", 22, ERR_RED, True), 3.0), ERR_RED, 0.16, 0.06)
                .move_to(P(3.9, 1.2)), z=18)
    x2 = _hud(scene, cross_icon(ERR_RED, 2.0, 6.0).move_to(slots[1]), z=125)
    scene.play(Create(gap2), FadeIn(out2, shift=UP * 0.1), run_time=0.9)
    pulse_ring(scene, P(1, 5), ERR_RED, r=1.0, run_time=0.8,
               extra=(FadeIn(x2, scale=1.4), rows[1][0].animate.set_stroke(ERR_RED, 2.4), FadeOut(status[1])))
    status[1] = x2
    cap.set("النقطة %s(1,5)%s طارت برا الخط تمامًا!" % (L_, R_), ERR_RED)
    _cycle("t3", [([gap2], ERR_RED, 1.3), ([out2], ERR_RED, 1.06), ([d_s, t_s], H_C, 1.3)])

    # ---------- اختبار 3: الإغلاق الضربي ----------
    cap.set("الإغلاق الضربي: نضرب النقطة %s(0,2)%s في الرقم القياسي 2" % (L_, R_), SCALE_C,
            extra=[FadeOut(VGroup(a_v, a_v2, a_s, t_s, d_s, pb, tb, gap2, out2)),
                   rows[2][0].animate.set_stroke(GOLD_BRIGHT, 2.4)])
    sc_tag = _hud(scene, _boxed(mt(r"\times", "2", size=34, colors={1: SCALE_C}), SCALE_C, 0.24, 0.08)
                  .move_to(P(-1.4, 3.0)), z=40)

    _wait_until(scene, t0, 218.5)   # "يعني جرّب مثلاً تضرب النقطة (0,2) في الرقم القياسي 2"
    scene.play(FadeIn(sc_tag, shift=DOWN * 0.1), run_time=0.5)
    scene.play(ku.animate.set_value(2.0), ta.animate.move_to(P(0, 2) + RIGHT * 0.82 + DOWN * 0.2), run_time=1.8,
               rate_func=smooth)

    _wait_until(scene, t0, T["t3_fail"])
    d4 = _hud(scene, glow_dot(P(0, 4), H_C, 0.1), z=18)
    t4 = _hud(scene, _tag("(0,4)", H_C, 26).move_to(P(0, 4) + RIGHT * 0.55 + UP * 0.12), z=18)
    gap3 = _hud(scene, DashedLine(P(0, 2.15), P(0, 3.85), color=ERR_RED, stroke_width=3.2, dash_length=0.1), z=15)
    x3 = _hud(scene, cross_icon(ERR_RED, 2.0, 6.0).move_to(slots[2]), z=125)
    scene.play(FadeIn(d4), FadeIn(t4), Create(gap3), run_time=0.8)
    pulse_ring(scene, P(0, 4), ERR_RED, r=1.0, run_time=0.8,
               extra=(FadeIn(x3, scale=1.4), rows[2][0].animate.set_stroke(ERR_RED, 2.4), FadeOut(status[2])))
    status[2] = x3
    cap.set("%s(0,4)%s كمان نطّت برا الخط!" % (L_, R_), ERR_RED)
    _cycle("verdict", [([gap3], ERR_RED, 1.3), ([d4, t4], H_C, 1.3), ([x3], ERR_RED, 1.3)])

    # ---------- الحكم ----------
    verdict = _hud(scene, _boxed(_fit(_ar("L مش فضاء متجهات", 30, ERR_RED, True), 3.6), ERR_RED, 0.28, 0.12)
                   .move_to([ROW_X, -2.4, 0]), z=110)
    wi = _hud(scene, warn_icon(ERR_RED, 1.2).move_to([ROW_X - 2.4, -2.4, 0]), z=112)
    cap.set("الخط ده فشل في الاختبار.. مستحيل نعتبره فضاء متجهات", ERR_RED,
            extra=[FadeIn(verdict, scale=0.92), FadeIn(wi)])

    _cycle("why", [([verdict], ERR_RED, 1.06), ([wi], ERR_RED, 1.2), ([x1, x2, x3], ERR_RED, 1.2)])
    cap.set("والسبب الحقيقي: إنه ما احتواش نقطة الأصل!", GOLD_BRIGHT, extra=[Indicate(org_ring, color=ERR_RED, scale_factor=1.6)])
    pulse_ring(scene, P(0, 0), ERR_RED, r=1.0, run_time=0.9)
    _wait_until(scene, t0, T["slide"])

    # ==========================================================
    # إضافة بصرية: نزّل الخط لحد الأصل ← كل حاجة بتتصلح
    # ==========================================================
    cap.set("لو نزّلنا الخط لحد ما يعدي بالأصل.. كل الاختبارات بتنجح", TEAL,
            extra=[FadeOut(VGroup(a_u, ta, sc_tag, d4, t4, verdict, wi, gap3))])
    # نقط حية بتتبع b: A=(0,b) ، B=(1,1+b) ، S=(1,1+2b) ، C=(0,2b)
    pts = [
        (lambda: (0.0, b.get_value()), U_C),
        (lambda: (1.0, 1.0 + b.get_value()), W_C),
        (lambda: (1.0, 1.0 + 2 * b.get_value()), H_C),
        (lambda: (0.0, 2 * b.get_value()), H_C),
    ]
    live = VGroup()
    for fn, col in pts:
        d = glow_dot(P(*fn()), col, 0.08)
        d.add_updater(lambda m, fn=fn: m.move_to(P(*fn())))
        _hud(scene, d, z=18)
        live.add(d)
    gaps = VGroup()
    for fa, fb in (((lambda: (1.0, 1.0 + b.get_value())), (lambda: (1.0, 1.0 + 2 * b.get_value()))),
                   ((lambda: (0.0, b.get_value())), (lambda: (0.0, 2 * b.get_value())))):
        g = Line(P(*fa()), P(*fb()) + np.array([0, 1e-3, 0]), color=ERR_RED, stroke_width=3.2)

        def upd(m, fa=fa, fb=fb):
            s_, e_ = P(*fa()), P(*fb())
            if np.linalg.norm(e_ - s_) < 1e-3:
                e_ = s_ + np.array([0, 1e-3, 0])
            m.put_start_and_end_on(s_, e_)
            ok = b.get_value() < 0.03
            m.set_color(TEAL if ok else ERR_RED)
            m.set_stroke(opacity=0.0 if ok else 1.0)

        g.add_updater(upd)
        _hud(scene, g, z=15)
        gaps.add(g)
    scene.play(FadeOut(pa), FadeIn(live), FadeIn(gaps), run_time=0.6)
    scene.play(b.animate.set_value(0.0), run_time=3.5, rate_func=smooth)

    # الاختبارات تنجح
    _wait_until(scene, t0, T["slide_end"])
    oks = [_hud(scene, check_icon(TEAL, 2.2).move_to(slots[i]), z=125) for i in range(3)]
    t_L2 = _hud(scene, VGroup(_tex("L", 34, TEAL), _tex(r":\ y=x", 30, IVORY_WHITE)).arrange(RIGHT, buff=0.12)
                .move_to(P(2.6, 2.6) + ORIGIN), z=20)
    t_L2.move_to(P(2.6, 2.6) + np.array([0.3 + t_L2.width / 2, -0.3, 0.0]))
    scene.play(
        *[FadeOut(status[i]) for i in range(3)], *[FadeIn(o, scale=1.4) for o in oks],
        *[r[0].animate.set_stroke(TEAL, 2.4) for r in rows],
        org_ring.animate.set_color(TEAL), FadeOut(t_L), FadeIn(t_L2),
        L.animate.set_color(TEAL), run_time=1.0)
    pulse_ring(scene, P(0, 0), TEAL, r=1.1, run_time=0.9)
    fin = _hud(scene, _boxed(_fit(_ar("أي خط أو مستوى لازم يعدّي بنقطة الأصل %s(0,0)%s" % (L_, R_), 26, TEAL, True), 4.6),
                             TEAL, 0.26, 0.1).move_to([ROW_X, -2.4, 0]), z=110)
    cap.set("أي فضاء متجهات جزئي لازم يحتوي نقطة الأصل %s(0,0)%s" % (L_, R_), TEAL, extra=[FadeIn(fin, shift=UP * 0.1)])

    # ---------- إقفال (جوه الـ 3.4 ثانية صمت الأخيرة) ----------
    _wait_until(scene, t0, T["end"] - 3.2)
    for m in (line_core, line_glow, t_L, *live, *gaps):
        m.clear_updaters()
    gone = VGroup(plane, card, L, t_L2, org_ring, org_dot, *rows, *oks, live, gaps, fin, title)
    cap.clear(extra=[FadeOut(gone)], run_time=1.2)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene06(self)