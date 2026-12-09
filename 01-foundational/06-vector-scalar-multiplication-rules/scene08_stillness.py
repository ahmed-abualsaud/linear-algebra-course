import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT,
    GOLD_BRIGHT,
    GOLD_MUTED,
    COPPER_TERRA,
    IVORY_WHITE,
    STONE_AXIS,
    TEAL,
)
from common.mobjects.card import MachCard
from common.mobjects.fabric3d import LoweredFabric3D, make_window, SwirlFabric, _NoZoom
from episode_06_common import (
    _ar, _tex, _boxed, _chip, _fit, _Cap, _wait_until,
    _hud, _scr, ring_pulse, LiveNumber, PlaneThread, ConditionsSidebar,
    play_chapter_title, mt, _card, check_icon, warn_icon, lock_icon,
)

# الحلقة 06 — المشهد 8: سكون الفضاء   [الشرط الخامس: 1v = v]
#   الفكرة: نسيج الفضاء لازم يكون ساكن: v ما يتمددش ولا ينكمش ولا ينهار ولا يلف في دوامات من نفسه.
#   1) ثلاث اختبارات فاشلة (تمدد ذاتي / انهيار / دوامات)  2) الساكن + أي تغيير لازم يكون مقصود (×2 بإيدي)
#   3) الصيغة 1v = v  4) المخالف 1v = 3v (فضاء بيتنفخ لوحده)  5) الاسم (شرط المحايد / سكون الفضاء)
#   FAST=1  → معاينة سريعة

FAST = bool(os.environ.get("FAST"))

PHI = 28 * DEGREES
THETA = -90 * DEGREES

S = 0.65
Q0 = (2.0, 2.0)
FC = np.array([2.2, -0.75, 0.0])

X0 = -3.0
LQ = 1.0                    # طول v = خلية شبكة واحدة بالظبط (التيكات تقع على الخطوط الرأسية للشبكة)
QV = 3.0                    # خط المتجه = خط أفقي حقيقي من خطوط الشبكة

VCOL = COPPER_TERRA
CCOL = TEAL
ERR = "#C0443A"
OKC = TEAL

CARD_C = (3.9, -0.35)
CARD_W, CARD_H = 4.0, 5.3

T = {
    "open": 4.0,            # فتح النافذة بعد عنوان المشهد (4.0s)
    "idea": 12.6,           # "طيب، هنعرف ده إزاي؟ اللي هنعمله..."
    "idea_v": 17.5,         # "وهنسميه v"
    "t1": 22.0,             # "وهنشوف هل الجزء ده بيتمدد أو بينكمش لوحده..."
    "t2": 31.0,             # "وهل مثلاً بينهار في نقطة معينة ولا لأ؟"
    "t3": 36.0,             # "أو بيلف في دوامات ولا لأ؟"
    "t_fail": 40.2,         # "لو لقيت الفضاء فيه أي حاجة من دي، منقدرش نعتبره فضاء متجهات"
    "calm": 46.0,           # "لأنه المفروض يكون فضاء ساكن مش بيتحرك..."
    "intent": 53.5,         # "وأي عملية تمدد أو انكماش أو انهيار المفروض تكون مقصودة..."
    "formula_q": 70.0,      # "طيب، إحنا إزاي هنصيغ شرط سكون وثبات الفضاء بطريقة رياضية؟"
    "formula": 77.2,        # "الحقيقة إن الصياغة الرياضية هتكون بالشكل ده: 1v = v"
    "formula_test": 84.4,   # "الشرط ده معناه إنك لو أخدت جزء أو متجه معين v..."
    "formula_x1": 92.0,     # "بعدين ضربت المتجه ده في الرقم واحد، يعني بقى 1v"
    "formula_keep": 96.8,   # "فلازم المتجه يفضل v زي ما هو، بدون أي تغير..."
    "counter": 104.8,       # "وعشان تفهم ليه تم صياغته بالشكل ده، تخيل فضاء بيتحرك باستمرار..."
    "counter_eq": 110.5,    # "وفقاً للصيغة دي: 1v = 3v"
    "counter_grow": 116.8,  # "هتلاقيه بيتمدد لوحده دايماً حتى لو محاولتش تمدد الخيط"
    "counter_balloon": 128.0,# "لأن نسيج الفضاء بيتمدد باستمرار شبه البالونة اللي بتتنفخ لوحدها"
    "counter_loop": 135.2,  # "هتلاقي الفضاء نفسه بيمط المتجه 3 مرات من طوله الحالي بدون توقف"
    "name": 145.5,          # "والاسم الرياضي لشرط السكون ده هو شرط المحايد في الضرب القياسي"
    "name_alias": 152.0,    # "وإنت تقدر تسميه شرط سكون الفضاء"
    "bridge": 155.2,        # تنظيف وقفل النافذة مع نهاية الصمت (159.0)
    "end": 159.0,
}


def W(qx, qy):
    return ((qx - Q0[0]) * S, (qy - Q0[1]) * S)


def halo(m, w=5.0):
    m.set_stroke(BLACK, w, background=True)
    return m


def mtc(*parts, size=34, color=IVORY_WHITE):
    table = {"c": CCOL, r"\mathbf{v}": VCOL}
    colors = {i: table[p] for i, p in enumerate(parts) if p in table}
    return mt(*parts, size=size, colors=colors, color=color)


def play_scene08(scene):
    scene.set_camera_orientation(phi=0, theta=THETA)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, x=-2.2, max_w=6.9, wrap=True)

    fab = SwirlFabric(center=W(X0, QV), dense=(*W(X0, QV), 5.5, 0.16), nx=17, ny=9, nz=3, pitch=S, zs=[-3, -2, -1, 0], samples=18 if FAST else 30,
                          focus=0.5, spread=3.0, edge_w=10.0, edge_pow=2.5, center_dip=0.0)
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.9)
    fab.edge_k.set_value(2.2)
    win = _hud(scene, make_window(), z=50)

    def P3(qx, qy, lift=0.0):
        return fab.point(*W(qx, qy), lift)

    def SC(qx, qy):
        return _scr(scene, P3(qx, qy))

    def R3(qx, qy, lift=0.0):
        return fab.point_nz(*W(qx, qy), lift)

    def RC(qx, qy):
        return _scr(scene, R3(qx, qy))

    # ==========================================================
    # أ) العنوان في أول 4 ثواني ثم النافذة ثم الشريط الجانبي (0.0 -> 12.6)
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل الثامن", "سكون الفضاء",
        k_in=0.5, t_in=0.7, hold=1.6, t_out=0.8,
    )

    _wait_until(scene, t0, T["open"])
    scene.camera.frame_center = FC
    scene.set_camera_orientation(phi=48 * DEGREES, theta=-100 * DEGREES)
    scene.add(fab, win)
    scene.bring_to_front(title)
    scene.wait(0.1)
    fab._rebuild()
    scene.move_camera(
        phi=PHI, theta=THETA,
        added_anims=[
            win.k.animate.set_value(1.0),
            fab.edge_k.animate.set_value(1.0),
            title.animate.move_to([win.FULL_W / 2 - 0.22, win.FULL_H / 2 - 0.26, 0], aligned_edge=UR),
        ],
        run_time=2.5,
    )

    sb = ConditionsSidebar(scene, active=4)
    scene.add(sb)
    cap.set("خامس وآخر شرط: نسيج الفضاء لازم يكون ثابت ومش بيتحرك", GOLD_BRIGHT,
            extra=[sb.vis.animate.set_value(1.0), sb.tagv.animate.set_value(1.0)], run_time=1.0)
    scene.wait(3.2)
    scene.play(sb.tagv.animate.set_value(0.0), run_time=0.7)

    # ---------- المتجه v وأدواته ----------
    LV = ValueTracker(1.0)
    ANG = ValueTracker(0.0)
    hard = ValueTracker(0.0)
    one = ValueTracker(1.0)
    xv0, yv0 = W(X0, QV)
    thG = PlaneThread(_NoZoom(fab), one, (xv0, yv0), (LQ * S, 0.0), VCOL, gain=0.42, width=3.0)
    thV = PlaneThread(fab, LV, (xv0, yv0), (LQ * S, 0.0), VCOL, width=4.6, tip_len=0.26, tip_w=0.18)
    thG.set_z_index(10)
    thV.set_z_index(12)

    def upd_V(m):
        a = float(ANG.get_value())
        m.dx, m.dy = LQ * S * np.cos(a), LQ * S * np.sin(a)
        h = float(hard.get_value())
        m.cbox[0] = interpolate_color(ManimColor(VCOL), ManimColor(ERR), h)
        m.update_geometry()

    thV.add_updater(upd_V)
    thG.add_updater(lambda m: m.update_geometry())
    scene.add(thG, thV)

    def tick(qx, h=0.2):
        ln = VMobject().set_points_as_corners([R3(qx, QV - h, 0.02), R3(qx, QV + h, 0.02)])
        ln.set_fill(opacity=0)
        ln.set_stroke(IVORY_WHITE, 2.4, 0.9)
        ln.set_z_index(9)
        return ln

    xs_r = np.linspace(X0, X0 + 9 * LQ, 50)
    rail = VMobject().set_points_as_corners(np.array([R3(x, QV, 0.015) for x in xs_r]))
    rail.set_fill(opacity=0)
    rail.set_stroke(IVORY_WHITE, 2.8, 0.85)
    rail.set_z_index(8)
    ruler_ticks = [tick(X0 + k * LQ) for k in range(10)]
    ruler = VGroup(rail, *ruler_ticks)
    nums = VGroup(*[halo(_tex(str(k), 28, IVORY_WHITE), 7.0).move_to(RC(X0 + k * LQ, QV) + np.array([0.0, -0.36, 0]))
                    for k in range(10)])
    _hud(scene, nums, z=100)
    ruler_lab = _hud(scene, _fit(_ar("الطول بوحدة v", 18, STONE_AXIS, True), 2.4)
                     .move_to(RC(X0 + 4.5 * LQ, QV) + np.array([0.0, -0.82, 0])), z=100)

    rail_x = np.linspace(X0, X0 + 9 * LQ, 160)
    ruler_state = [None]

    def ruler_upd(m):
        key = round(float(fab.sw.get_value()), 3)
        if key == ruler_state[0]:
            return
        ruler_state[0] = key
        rail.set_points_as_corners(np.array([R3(x, QV, 0.015) for x in rail_x]))
        for k, tk in enumerate(ruler_ticks):
            qx = X0 + k * LQ
            tk.set_points_as_corners([R3(qx, QV - 0.2, 0.02), R3(qx, QV + 0.2, 0.02)])
            nums[k].move_to(RC(qx, QV) + np.array([0.0, -0.36, 0]))

    ruler_holder = Mobject()
    ruler_holder.add_updater(ruler_upd)
    scene.add(ruler_holder)

    stat = [None]

    def status(txt, col, icon=None, rt=0.6):
        parts = [_ar(txt, 22, col, True)]
        if icon is not None:
            parts.insert(0, icon)
        g = _boxed(VGroup(*parts).arrange(LEFT, buff=0.15), col, 0.24, 0.1).move_to([-1.9, 2.5, 0])
        _fit(g, 6.6)
        _hud(scene, g, z=100)
        anims = [FadeIn(g, shift=UP * 0.08)]
        if stat[0] is not None:
            anims.append(FadeOut(stat[0]))
        stat[0] = g
        scene.play(*anims, run_time=rt)

    def step_chip(parts, col, q_mid, dy=0.62):
        mob = _boxed(halo(mtc(*parts, size=30, color=col)), col, 0.14, 0.06)
        mob.move_to(RC(q_mid, QV) + np.array([0.0, dy, 0]))
        _hud(scene, mob, z=100)
        for g in mob:
            g.set_opacity(0)
        return mob

    # ==========================================================
    # ب) الفكرة (12.6 -> 22.0)
    # ==========================================================
    _wait_until(scene, t0, T["idea"])
    cap.set("هنعرف ده إزاي؟ نمسك جزء من أي مكان داخل نسيج الفضاء", GOLD_LIGHT, run_time=0.7)
    v_lab = _hud(scene, halo(mtc(r"\mathbf{v}", size=40)).move_to(SC(X0, QV) + np.array([-0.3, 0.12, 0])), z=100)
    thV.vis.set_value(0.0)
    thG.vis.set_value(0.0)
    scene.play(FadeIn(ruler), FadeIn(nums), FadeIn(ruler_lab), run_time=1.2)

    _wait_until(scene, t0, T["idea_v"])
    cap.set("وهنسمي الجزء ده v", VCOL, run_time=0.7)
    scene.play(thV.vis.animate.set_value(1.0), FadeIn(v_lab, shift=UP * 0.1), run_time=1.0)

    # ==========================================================
    # ج) ثلاث اختبارات فاشلة ← ثم السكون (22.0 -> 53.5)
    # ==========================================================
    _wait_until(scene, t0, T["t1"])
    cap.set("هل الجزء ده بيتمدد أو بينكمش لوحده من غير تدخل خارجي؟", GOLD_LIGHT, run_time=0.7)
    status("اختبار 1: هل بيتمدد أو بينكمش لوحده؟", GOLD_LIGHT)
    scene.play(thG.vis.animate.set_value(1.0), run_time=0.5)
    rg, rk = ring_pulse(scene, fab, (xv0, yv0), ERR, r_max=1.4, w=4.5)
    scene.play(rk.animate.set_value(1.0), fab.zm.animate.set_value(2.5), fab.lat.animate.set_value(1.2),
               hard.animate.set_value(1.0), run_time=1.5, rate_func=smooth)
    rg.clear_updaters()
    scene.remove(rg)
    scene.play(fab.zm.animate.set_value(0.5), fab.lat.animate.set_value(-0.8), run_time=1.0, rate_func=smooth)
    scene.play(fab.zm.animate.set_value(1.0), fab.lat.animate.set_value(0.0), hard.animate.set_value(0.0),
               run_time=1.0, rate_func=smooth)

    _wait_until(scene, t0, T["t2"])
    cap.set("وهل مثلًا بينهار في نقطة معينة ولا لأ؟", GOLD_LIGHT, run_time=0.6)
    status("اختبار 2: هل بينهار في نقطة؟", GOLD_LIGHT, rt=0.5)
    scene.play(LV.animate.set_value(0.0), fab.zm.animate.set_value(0.1), fab.lat.animate.set_value(-2.5),
               hard.animate.set_value(1.0), run_time=1.6, rate_func=rate_functions.ease_in_cubic)
    rg, rk = ring_pulse(scene, fab, (xv0, yv0), ERR, r_max=0.8, w=5.0)
    scene.play(rk.animate.set_value(1.0), run_time=0.7, rate_func=rate_functions.ease_out_cubic)
    rg.clear_updaters()
    scene.remove(rg)
    scene.play(LV.animate.set_value(1.0), fab.zm.animate.set_value(1.0), fab.lat.animate.set_value(0.0),
               hard.animate.set_value(0.0), run_time=1.0, rate_func=smooth)

    _wait_until(scene, t0, T["t3"])
    cap.set("أو بيلف في دوامات ولا لأ؟", GOLD_LIGHT, run_time=0.6)
    status("اختبار 3: هل بيلف في دوامات؟", GOLD_LIGHT, rt=0.5)
    scene.play(FadeOut(VGroup(ruler_lab, v_lab)), hard.animate.set_value(1.0), run_time=0.5)
    scene.play(fab.sw.animate.set_value(3.4), run_time=2.2, rate_func=smooth)

    _wait_until(scene, t0, T["t_fail"])
    cap.set("لو لقيت أي حاجة من دي.. منقدرش نعتبره فضاء متجهات!", ERR, run_time=0.7)
    status("بيتحرك لوحده!.. الفضاء ده مش فضاء متجهات", ERR, warn_icon(ERR, 1.1))

    _wait_until(scene, t0, T["calm"])
    scene.play(fab.sw.animate.set_value(0.0), hard.animate.set_value(0.0),
               FadeIn(VGroup(ruler_lab, v_lab)), run_time=1.6, rate_func=smooth)
    cap.set("المفروض يكون فضاء ساكن مش بيتحرك عشان يحقق الشرط ده", OKC, run_time=0.7)
    status("ساكن.. v ثابت في مكانه", OKC, check_icon(OKC, 1.1))
    rgc, rkc = ring_pulse(scene, fab, (xv0, yv0), OKC, r_max=0.8, w=4.0)
    scene.play(rkc.animate.set_value(1.0), run_time=1.1, rate_func=rate_functions.ease_out_cubic)
    rgc.clear_updaters()
    scene.remove(rgc)

    # ==========================================================
    # د) التغيير لازم يكون مقصود (تمدد / انكماش / انهيار) (53.5 -> 70.0)
    # ==========================================================
    _wait_until(scene, t0, T["intent"])
    cap.set("أي تمدد أو انكماش أو انهيار لازم يكون مقصود.. بتفاعل v مع الضرب في رقم قياسي", GOLD_BRIGHT, run_time=0.7)
    chip_x2 = step_chip((r"\times", "2"), CCOL, X0 + 1.0 * LQ)
    status("تغيير مقصود بتفاعل v مع الرقم القياسي", GOLD_BRIGHT, check_icon(OKC, 1.1))
    scene.play(LV.animate.set_value(2.0), chip_x2.animate.set_opacity(1.0), run_time=1.8, rate_func=smooth)
    scene.play(FadeOut(chip_x2), LV.animate.set_value(0.5), run_time=1.6, rate_func=smooth)
    scene.play(LV.animate.set_value(0.0), run_time=1.5, rate_func=smooth)
    scene.play(LV.animate.set_value(1.0), run_time=1.4, rate_func=smooth)

    # ==========================================================
    # هـ) الصيغة 1v = v (70.0 -> 104.8)
    # ==========================================================
    _wait_until(scene, t0, T["formula_q"])
    cap.set("إزاي نصيغ شرط سكون وثبات الفضاء بطريقة رياضية؟", GOLD_BRIGHT, run_time=0.7)
    card = MachCard(width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0], title="سكون الفضاء", title_font_size=20)
    scene.camera.add_fixed_in_frame_mobjects(card)
    scene.play(card.animate_shell(run_time=1.2))
    ROW_Y = (1.15, 0.2, -0.7, -1.6)
    X_ROW = CARD_C[0]

    def rowp(m, i, w=3.4):
        _fit(m, w)
        m.move_to([X_ROW, ROW_Y[i], 0])
        return m

    _wait_until(scene, t0, T["formula"])
    cap.set("الصياغة الرياضية هتكون بالشكل ده: 1v = v", GOLD_BRIGHT, run_time=0.7)
    r1 = rowp(mtc("1", r"\mathbf{v}", "=", r"\mathbf{v}", size=60), 0)
    r1[0].set_color(CCOL)
    _hud(scene, r1, z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in r1], lag_ratio=0.2), run_time=1.8)

    _wait_until(scene, t0, T["formula_test"])
    cap.set("لو أخدت متجه معين من الفضاء وسمّيته v", OKC, run_time=0.7)
    scene.play(Indicate(thV, color=GOLD_BRIGHT), run_time=1.2)

    _wait_until(scene, t0, T["formula_x1"])
    chip_x1 = step_chip((r"\times", "1"), CCOL, X0 + 0.5 * LQ)
    scene.play(chip_x1.animate.set_opacity(1.0), run_time=0.6)
    rg1, rk1 = ring_pulse(scene, fab, W(X0 + LQ, QV), OKC, r_max=0.6, w=4.5)
    scene.play(rk1.animate.set_value(1.0), run_time=1.0, rate_func=rate_functions.ease_out_cubic)
    rg1.clear_updaters()
    scene.remove(rg1)

    _wait_until(scene, t0, T["formula_keep"])
    cap.set("لازم يفضل v زي ما هو.. بدون أي تغير في طوله أو اتجاهه", OKC, run_time=0.7)
    ok_row = _hud(scene, VGroup(check_icon(OKC, 1.2), _fit(_ar("الطول والاتجاه ما اتغيروش", 19, OKC, True), 2.8))
                  .arrange(LEFT, buff=0.18).move_to([X_ROW, ROW_Y[1] - 0.1, 0]), z=100)
    scene.play(FadeIn(ok_row, shift=UP * 0.08), run_time=0.9)
    scene.wait(2.5)
    scene.play(FadeOut(chip_x1), run_time=0.5)

    # ==========================================================
    # و) المخالف: 1v = 3v (فضاء بيتنفخ لوحده) (104.8 -> 145.5)
    # ==========================================================
    _wait_until(scene, t0, T["counter"])
    cap.set("تخيل فضاء بيتحرك باستمرار وفقًا للصيغة: 1v = 3v", ERR, run_time=0.7)

    _wait_until(scene, t0, T["counter_eq"])
    rb1 = rowp(mtc("1", r"\mathbf{v}", "=", "3", r"\mathbf{v}", size=60), 2)
    rb1[0].set_color(CCOL)
    rb1[3].set_color(ERR)
    _hud(scene, rb1, z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in rb1], lag_ratio=0.15), run_time=1.6)

    _wait_until(scene, t0, T["counter_grow"])
    cap.set("أي خيط في النسيج هيتمدد لوحده دايمًا.. حتى لو محاولتش تمده", ERR, run_time=0.7)
    scene.play(hard.animate.set_value(1.0), run_time=0.5)
    chip_a = step_chip((r"\times", "3"), ERR, X0 + 1.5 * LQ)
    scene.play(chip_a.animate.set_opacity(1.0), fab.zm.animate.set_value(3.0), fab.lat.animate.set_value(2.0),
               run_time=2.2, rate_func=smooth)

    _wait_until(scene, t0, T["counter_balloon"])
    cap.set("نسيج الفضاء بيتمدد باستمرار شبه البالونة اللي بتتنفخ لوحدها", ERR, run_time=0.7)
    scene.play(FadeOut(chip_a), run_time=0.3)
    chip_b = step_chip((r"\times", "3"), ERR, X0 + 4.5 * LQ)
    rg2, rk2 = ring_pulse(scene, fab, (xv0, yv0), ERR, r_max=0.8, w=4.0)
    scene.play(chip_b.animate.set_opacity(1.0), fab.zm.animate.set_value(9.0), fab.lat.animate.set_value(3.0),
               rk2.animate.set_value(1.0), run_time=3.0, rate_func=rate_functions.ease_in_cubic)
    rg2.clear_updaters()
    scene.remove(rg2)

    _wait_until(scene, t0, T["counter_loop"])
    cap.set("الفضاء بيمط المتجه 3 مرات من طوله الحالي بدون توقف!", ERR, run_time=0.7)
    dots = _hud(scene, _ar("وبعدين 27 .. وبعدين 81 ..", 20, ERR, True).move_to(RC(X0 + 6.5 * LQ, QV) + np.array([0.0, -1.45, 0])),
                z=100)
    scene.play(FadeIn(dots, shift=UP * 0.08), run_time=0.8)
    strike = _hud(scene, Line(rb1.get_left() + LEFT * 0.12, rb1.get_right() + RIGHT * 0.12, color=ERR, stroke_width=5), z=100)
    bad_row = _hud(scene, VGroup(warn_icon(ERR, 1.2), _fit(_ar("الفضاء ده مش ساكن", 19, ERR, True), 2.6))
                   .arrange(LEFT, buff=0.18).move_to([X_ROW, ROW_Y[3] + 0.0, 0]), z=100)
    scene.play(Create(strike), FadeIn(bad_row, shift=UP * 0.08), run_time=1.0)

    # ==========================================================
    # ز) الاسم + تنظيف مع نهاية الكلام (145.5 -> 159.0)
    # ==========================================================
    _wait_until(scene, t0, T["name"])
    for m in (thV, thG, ruler_holder):
        m.clear_updaters()
    scene.play(FadeOut(Group(thV, thG, ruler, nums, ruler_lab, v_lab, chip_b, dots, strike, bad_row, ok_row, r1, rb1,
                             card, stat[0])), fab.zm.animate.set_value(1.0), fab.lat.animate.set_value(0.0), run_time=1.0)
    cap.set("الاسم الرياضي: شرط المحايد في الضرب القياسي", GOLD_BRIGHT, run_time=0.7)
    card_g = _card(scene, width=9.2, height=4.4, center=[-1.3, 0.7, 0], title="شرط سكون الفضاء", title_font_size=20)
    scene.play(card_g.animate_shell(run_time=1.1, show_reflection=False))
    f_big = mtc("1", r"\mathbf{v}", "=", r"\mathbf{v}", size=80)
    f_big[0].set_color(CCOL)
    f_big.move_to([-1.3, 1.35, 0])
    _hud(scene, f_big, z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in f_big], lag_ratio=0.2), run_time=1.5)
    sr_f = _hud(scene, SurroundingRectangle(f_big, color=GOLD_BRIGHT, buff=0.2, corner_radius=0.12, stroke_width=2.4), z=100)
    nm1 = _hud(scene, _chip("شرط المحايد في الضرب القياسي", GOLD_BRIGHT, 24, pad_x=0.25, pad_y=0.12).move_to([-1.3, 0.2, 0]), z=100)
    scene.play(Create(sr_f), FadeIn(nm1, shift=UP * 0.1), run_time=0.9)

    _wait_until(scene, t0, T["name_alias"])
    cap.set("وإنت تقدر تسميه: شرط سكون الفضاء", GOLD_LIGHT, run_time=0.7)
    nm2 = _hud(scene, _chip("وتقدر تسميه: شرط سكون الفضاء", GOLD_LIGHT, 22, pad_x=0.25, pad_y=0.12).move_to([-1.3, -0.65, 0]), z=100)
    scene.play(FadeIn(nm2, shift=UP * 0.1), run_time=0.8)

    # ==========================================================
    # ح) جسر + تنظيف
    # ==========================================================
    _wait_until(scene, t0, T["bridge"])
    scene.play(FadeOut(Group(card_g, f_big, sr_f, nm1, nm2)), sb.prog.animate.set_value(5.0), run_time=0.7)
    cap.clear(run_time=0.6)

    others = [m for m in scene.mobjects if m not in (fab, win)]
    for m in others:
        m.clear_updaters()
    scene.move_camera(
        phi=0, theta=-90 * DEGREES,
        added_anims=[win.k.animate.set_value(0.0), fab.fo.animate.set_value(0.0), FadeOut(Group(*others))],
        run_time=1.5,
    )
    scene.play(FadeOut(win), run_time=0.4)
    scene.clear()
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    _wait_until(scene, t0, T["end"])



class Dev(ThreeDScene):
    def construct(self):
        play_scene08(self)