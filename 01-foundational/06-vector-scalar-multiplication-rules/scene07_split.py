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
from common.mobjects.fabric3d import make_window, SwirlFabric
from episode_06_common import (
    _ar, _tex, _boxed, _chip, _fit, _Cap, _wait_until,
    _hud, _scr, ring_pulse, LiveNumber, PlaneThread, ConditionsSidebar,
    play_chapter_title, mt, _card, check_icon, warn_icon, lock_icon,
)

# الحلقة 06 — المشهد 7: القدرة على التقسيم   [الشرط الرابع: (c + d)u = cu + du]
#   الفكرة: نوصل u لـ 5u بطريقتين: (1) خطوة واحدة ×(2+3)   (2) نسخة ×2 + نسخة ×3 ورا بعض.
#   نسيج متجانس: الاتنين يوصلوا لنفس النقطة f.
#   نسيج مرونته بتتغير على طول الخط: حتة مرخية بعد 3u (الأولى توصل 7u) أو مشدودة (توقف عند 4u).
#   بعدها: منحنى المرونة مقابل المكان ← الاسم والصيغة ← الفرق عن الشرط التالت ← 3e1 = e1+e1+e1.
#   الألوان: u نحاسي ، c تيل (النسخة ×2) ، d ذهبي فاتح (النسخة ×3).
#   FAST=1  → معاينة سريعة

FAST = bool(os.environ.get("FAST"))

PHI = 28 * DEGREES
THETA = -90 * DEGREES

S = 0.65
Q0 = (2.0, 2.0)
FC = np.array([2.2, -0.75, 0.0])

X0 = -3.0                   # بداية الخيوط (إحداثي مستوى)
LQ = 1.0                    # طول u بوحدات المستوى
QA, QB, QC = 5.0, 3.0, 1.0  # الخيوط على خطوط أفقية حقيقية من الشبكة: الخطوة الواحدة ، المجموع ، تجهيز النسخة التانية

UCOL = COPPER_TERRA
CCOL = TEAL
DCOL = GOLD_LIGHT
E1C = "#6FA8FF"
ERR = "#C0443A"
STEEL = "#8FB4D9"
OKC = TEAL
LOOSE = "#FF8A4A"           # حتة مرخية

CARD_C = (3.9, -0.35)
CARD_W, CARD_H = 4.0, 5.3

T = {
    "open": 4.0,              # فتح النافذة بعد عنوان المشهد (4.0s)
    "open_wave": 10.0,        # "ولا فيه حتت مشدودة وحتت تانية مرخية بطبيعتها"
    "idea": 18.8,             # "يعني لو أخدت جزء معين من نسيج الفضاء وسميناه u"
    "idea_test": 23.0,        # "وضربت الجزء ده في رقم قياسي عشان تمطه أو تضغطه"
    "idea_where": 28.0,       # "المفروض استجابة النسيج للتمدد تكون واحدة..."
    "goal": 40.6,             # "تخيل إننا عاوزين نوصل الجزء u ده لخمس أضعاف طوله (5u)"
    "goal_methods": 50.8,     # "وهنجرب نعمل كده بطريقتين مختلفتين"
    "m1": 55.8,               # "الطريقة الأولى هنعملها في خطوة واحدة"
    "m1_go": 59.2,            # "هنمط الجزء u ده دفعة واحدة لحد ما يوصل لـ 5u"
    "m1_f": 66.2,             # "بحيث نهاية الـ 5u تقف عند النقطة f"
    "m2": 71.8,               # "الطريقة التانية، اللي هي طريقة التقسيم"
    "m2_2u": 75.4,            # "هناخد نسخة من u نمطّها مرتين بحيث يبقى طولها 2u"
    "m2_3u": 85.2,            # "وناخد نسخة تانية من u ونمطّها تلات مرات (3u)"
    "m2_join": 93.0,          # "وبعدين نحط الناتجين ورا بعض على نفس الخط (2u + 3u)"
    "m2_check": 100.8,        # "ونشوف هل مجموعهم هيقف عند النقطة f برضو ولا لأ"
    "same": 107.2,            # "لو النسيج متجانس، فالطريقتين لازم يوصلوك لنفس النقطة f"
    "zone": 114.8,            # "لكن تخيل إن النسيج ده مرونته بتتغير من مكان للتاني"
    "zone_normal": 121.6,     # "المنطقة القريبة من البداية، اللي بيتمدد جواها 2u و 3u، عادية"
    "zone_sum_ok": 131.2,     # "فلو جمعناهم على بعض، 2u + 3u، هيطلع مجموعهم سليم = 5u"
    "zone_loose_intro": 140.6,# "لكن أول ما تعدي مسافة 3u... فيه حتة مرخية جداً أو مشدودة"
    "zone_7u": 155.8,         # "فلما تيجي تمد الجزء u دفعة واحدة بمجموع 2 + 3..."
    "zone_7u_pull": 164.0,    # "تلاقي النسيج سحب معاك بزيادة ووصّلك لـ 7u"
    "zone_4u": 172.8,         # "أو وقف بدري عند 4u لو كان النسيج مشدود"
    "zone_neq": 178.6,        # "وساعتها مجموع 2 + 3 في المتجه u مش هيساوي 2u + 3u"
    "cause": 188.0,           # "والسبب في ده إن مرونة النسيج مش متجانسة..."
    "name": 199.0,            # "حطينا الشرط الرابع: شرط توزيع الضرب القياسي على جمع الأعداد"
    "name_alias": 210.6,      # "وإحنا نقدر نسميه ببساطة شرط القدرة على التقسيم"
    "compare": 216.2,         # "وخلي بالك هنا، واوعى تتلخبط بين الشرط ده وشرط الاستقلال عن المقياس"
    "compare_place": 222.8,   # "لأن في الشرط ده أنا بختبر ثبات المرونة في كل مكان"
    "compare_scale": 229.4,   # "أما في شرط الاستقلال عن المقياس، بختبر بغض النظر عن الطول"
    "compare_ant": 238.6,     # "سواء كان بنفس مقياس نملة صغيرة... أو ديناصور عملاق"
    "formula": 252.0,         # "أما بالنسبة للصيغة الرياضية للشرط ده فبيتم صياغتها كده:"
    "formula_legend": 265.2,  # "خلي بالك: u هنا هو المتجه، والـ c والـ d أرقام قياسية"
    "note": 272.2,            # "فاكر في الحلقة الرابعة والخامسة لما كنا بنرسم 3e1 = e1 + e1 + e1"
    "note_right": 287.2,      # "اللي إدانا الحق نقول كده هو الشرط الرابع ده: القدرة على التقسيم"
    "bridge": 297.4,          # جسر لآخر شرط + قفل النافذة (298.0 -> 302.0)
    "end": 302.0,
}


def W(qx, qy):
    return ((qx - Q0[0]) * S, (qy - Q0[1]) * S)


def halo(m, w=5.0):
    m.set_stroke(BLACK, w, background=True)
    return m


def mtc(*parts, size=34, color=IVORY_WHITE):
    table = {"c": CCOL, "d": DCOL, "u": UCOL, r"\mathbf{u}": UCOL, r"\mathbf{e}_1": E1C}
    colors = {i: table[p] for i, p in enumerate(parts) if p in table}
    return mt(*parts, size=size, colors=colors, color=color)


def play_scene07(scene):
    scene.set_camera_orientation(phi=0, theta=THETA)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, x=-2.2, max_w=6.9, wrap=True)

    fab = SwirlFabric(center=W(X0, QA), dense=(*W(X0 + 5.3 * LQ, QA), 2.7, 0.1), nx=17, ny=9, nz=3, pitch=S, zs=[-3, -2, -1, 0], samples=18 if FAST else 30,
                          focus=0.5, spread=3.0, edge_w=10.0, edge_pow=2.5, center_dip=0.0)
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.9)
    fab.edge_k.set_value(2.2)
    win = _hud(scene, make_window(), z=50)

    def P3(qx, qy, lift=0.0):
        return fab.point(*W(qx, qy), lift)

    def SC(qx, qy):
        return _scr(scene, P3(qx, qy))

    # ==========================================================
    # أ) العنوان في أول 4 ثواني ثم النافذة ثم الشريط الجانبي (0.0 -> 18.8)
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل السابع", "القدرة على التقسيم",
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

    sb = ConditionsSidebar(scene, active=3)
    scene.add(sb)
    cap.set("رابع شرط: هل مرونة النسيج متجانسة في كل مكان على طول الخط؟", GOLD_BRIGHT,
            extra=[sb.vis.animate.set_value(1.0), sb.tagv.animate.set_value(1.0)], run_time=1.0)

    _wait_until(scene, t0, T["open_wave"])
    scene.play(sb.tagv.animate.set_value(0.0), run_time=0.7)
    cap.set("ولا فيه حتت مشدودة وحتت تانية مرخية بطبيعتها؟", GOLD_LIGHT, run_time=0.7)
    scene.play(fab.lat.animate.set_value(0.8), run_time=1.6, rate_func=smooth)
    scene.play(fab.lat.animate.set_value(0.0), run_time=1.4, rate_func=smooth)

    # ---------- الخيوط ----------
    LA, LB, LC = ValueTracker(1.0), ValueTracker(1.0), ValueTracker(1.0)
    hard = ValueTracker(0.0)
    hard_col = [LOOSE]
    sx, sy = ValueTracker(X0), ValueTracker(QC)
    xw0 = W(X0, 0.0)[0]
    dirw = (LQ * S, 0.0)

    thA = PlaneThread(fab, LA, (xw0, W(0, QA)[1]), dirw, UCOL, width=4.2, tip_len=0.24, tip_w=0.17)
    thB = PlaneThread(fab, LB, (xw0, W(0, QB)[1]), dirw, CCOL, width=4.2, tip_len=0.24, tip_w=0.17)
    thC = PlaneThread(fab, LC, (xw0, W(0, QC)[1]), dirw, DCOL, width=4.2, tip_len=0.24, tip_w=0.17,
                      start_fn=lambda: W(float(sx.get_value()), float(sy.get_value())))
    for m in (thA, thB, thC):
        m.set_z_index(12)

    def upd_A(m):
        h = float(hard.get_value())
        m.cbox[0] = interpolate_color(ManimColor(UCOL), ManimColor(hard_col[0]), h)
        m.update_geometry()

    thA.add_updater(upd_A)
    thB.add_updater(lambda m: m.update_geometry())
    thC.add_updater(lambda m: m.update_geometry())
    scene.add(thA, thB, thC)

    # مسطرة
    def tick(qx, qy, h=0.2):
        ln = VMobject().set_points_as_corners([P3(qx, qy - h, 0.02), P3(qx, qy + h, 0.02)])
        ln.set_fill(opacity=0)
        ln.set_stroke(IVORY_WHITE, 2.4, 0.9)
        ln.set_z_index(9)
        return ln

    def rail(qy, n=7):
        xs = np.linspace(X0, X0 + n * LQ, 40)
        ln = VMobject().set_points_as_corners(np.array([P3(x, qy, 0.015) for x in xs]))
        ln.set_fill(opacity=0)
        ln.set_stroke(IVORY_WHITE, 2.6, 0.85)
        ln.set_z_index(8)
        return ln

    ruler = VGroup(rail(QA), rail(QB), rail(QC), *[tick(X0 + k * LQ, qy) for qy in (QA, QB, QC) for k in range(8)])
    ruler.set_z_index(9)
    nums = VGroup(*[halo(_tex(str(k), 26, IVORY_WHITE), 7.0).move_to(SC(X0 + k * LQ, QC) + np.array([0.0, -0.36, 0]))
                    for k in range(8)])
    _hud(scene, nums, z=100)
    nums_cap = _hud(scene, _fit(_ar("الطول بوحدة u", 18, IVORY_WHITE, True), 2.4)
                    .move_to(SC(X0 + 3.5 * LQ, QC) + np.array([0.0, -0.8, 0])), z=100)

    # ==========================================================
    # ب) الفكرة: المرونة متجانسة في كل مكان على الخط (18.8 -> 40.6)
    # ==========================================================
    _wait_until(scene, t0, T["idea"])
    cap.set("جزء من نسيج الفضاء.. هنسميه u", UCOL, run_time=0.7)
    u_lab = _hud(scene, halo(mtc("u", size=36)).move_to(SC(X0 + 0.5 * LQ, QA) + np.array([0.0, 0.42, 0])), z=100)
    thA.vis.set_value(0.0)
    scene.play(thA.vis.animate.set_value(1.0), FadeIn(u_lab, shift=UP * 0.1), FadeIn(ruler), FadeIn(nums),
               FadeIn(nums_cap), run_time=1.6)

    _wait_until(scene, t0, T["idea_test"])
    cap.set("وضربنا الجزء ده في رقم قياسي عشان نمطه أو نضغطه", GOLD_LIGHT, run_time=0.7)
    scene.play(LA.animate.set_value(2.0), fab.lat.animate.set_value(0.8), run_time=1.4, rate_func=smooth)
    scene.play(LA.animate.set_value(0.6), fab.lat.animate.set_value(-0.3), run_time=1.3, rate_func=smooth)
    scene.play(LA.animate.set_value(1.0), fab.lat.animate.set_value(0.0), run_time=1.0, rate_func=smooth)

    _wait_until(scene, t0, T["idea_where"])
    cap.set("استجابة النسيج لازم تكون واحدة.. دفعة واحدة أو على خطوات أصغر", GOLD_LIGHT, run_time=0.7)
    for qx in (X0 + 1.0, X0 + 3.0, X0 + 5.0):
        rg, rk = ring_pulse(scene, fab, W(qx, QA), OKC, r_max=0.5, w=4.5)
        scene.play(rk.animate.set_value(1.0), run_time=0.9, rate_func=rate_functions.ease_out_cubic)
        rg.clear_updaters()
        scene.remove(rg)
    scene.play(LA.animate.set_value(2.4), run_time=1.6, rate_func=smooth)
    scene.play(LA.animate.set_value(1.0), run_time=1.4, rate_func=smooth)

    # ==========================================================
    # ج) الهدف: 5u بطريقتين (40.6 -> 55.8)
    # ==========================================================
    _wait_until(scene, t0, T["goal"])
    cap.set("عاوزين نوصل الجزء u لـ 5 أضعاف طوله (5u)", GOLD_BRIGHT, run_time=0.7)
    x5 = X0 + 5 * LQ
    finish = DashedLine(P3(x5, QA + 0.7, 0.03), P3(x5, QC - 0.5, 0.03), color=GOLD_BRIGHT, stroke_width=2.6,
                        dash_length=0.12)
    finish.set_z_index(9)
    f_dot = Dot(radius=0.09, color=GOLD_BRIGHT).move_to(P3(x5, QA + 0.7, 0.03))
    f_dot.set_z_index(13)
    f_lab = _hud(scene, _boxed(halo(mtc("f", size=34, color=GOLD_BRIGHT)), GOLD_BRIGHT, 0.14, 0.06)
                 .move_to(SC(x5, QA + 0.7) + np.array([0.0, 0.34, 0])), z=100)
    for g in f_lab:
        g.set_opacity(0)
    t1 = _hud(scene, _chip("الطريقة الأولى · خطوة واحدة", GOLD_LIGHT, 18, pad_x=0.18, pad_y=0.08)
              .move_to(SC(X0, QA) + np.array([0.6, 0.58, 0])), z=100)
    t2 = _hud(scene, _chip("الطريقة التانية · تقسيم", GOLD_LIGHT, 18, pad_x=0.18, pad_y=0.08)
              .move_to(SC(X0, QB) + np.array([0.55, 0.58, 0])), z=100)
    for m in (t1, t2):
        m.set_opacity(0)
    scene.play(Create(finish), FadeIn(f_dot, scale=0.4), f_lab.animate.set_opacity(1.0), FadeOut(u_lab), run_time=1.6)

    _wait_until(scene, t0, T["goal_methods"])
    cap.set("وهنجرب نعمل كده بطريقتين مختلفتين", GOLD_LIGHT, run_time=0.7)
    scene.play(t1.animate.set_opacity(1.0), t2.animate.set_opacity(1.0), run_time=1.2)

    ro = LiveNumber(lambda: LA.get_value(), size=30, color=IVORY_WHITE, decimals=1, int_slots=1, trim=True, center=True)
    for g_ in ro.submobjects:
        halo(g_, 4.0)
    ro_h = halo(mtc("u", size=28))
    _hud(scene, ro, z=100)
    _hud(scene, ro_h, z=100)
    ro_h.set_opacity(0)
    vis_ro = ValueTracker(0.0)

    def ro_upd(_m):
        v = float(vis_ro.get_value())
        tip = SC(X0 + LQ * float(LA.get_value()), QA)
        ro.vis.set_value(v)
        dfx = abs(tip[0] - SC(x5, QA)[0])
        tt = float(np.clip(1.0 - dfx / 0.5, 0.0, 1.0))
        tt = tt * tt * (3 - 2 * tt)
        ro.org = np.array([tip[0] - 0.1 + 0.55 * tt, tip[1] + 0.30, 0.0])
        xs = [g.get_right()[0] for g in ro.submobjects if g.get_fill_opacity() > 0.05]
        right = max(xs) if xs else tip[0] + 0.5
        ro_h.move_to([right + 0.15, tip[1] + 0.34, 0])
        ro_h.set_opacity(v)

    ro_holder = Mobject()
    ro_holder.add_updater(ro_upd)
    scene.add(ro_holder, ro, ro_h)

    def step_chip(parts, col, q_mid, qy, dy=0.55):
        mob = _boxed(halo(mtc(*parts, size=30, color=col)), col, 0.14, 0.06)
        mob.move_to(SC(q_mid, qy) + np.array([0.0, dy, 0]))
        _hud(scene, mob, z=100)
        for g in mob:
            g.set_opacity(0)
        return mob

    # ==========================================================
    # د) الطريقة الأولى: خطوة واحدة (55.8 -> 71.8)
    # ==========================================================
    _wait_until(scene, t0, T["m1"])
    scene.play(FadeOut(t1), FadeOut(t2), vis_ro.animate.set_value(1.0), run_time=0.8)
    cap.set("الطريقة الأولى: في خطوة واحدة", UCOL, run_time=0.7)

    _wait_until(scene, t0, T["m1_go"])
    cap.set("هنمط u دفعة واحدة لحد ما يوصل لـ 5u", UCOL, run_time=0.7)
    chip5 = step_chip((r"\times", "(", "2", "+", "3", ")"), IVORY_WHITE, X0 + 3 * LQ, QA, dy=0.62)
    chip5[1][2].set_color(CCOL)
    chip5[1][4].set_color(DCOL)
    scene.play(LA.animate.set_value(5.0), fab.lat.animate.set_value(2.0), chip5.animate.set_opacity(1.0),
               run_time=3.4, rate_func=smooth)

    _wait_until(scene, t0, T["m1_f"])
    cap.set("بحيث نهاية الـ 5u تقف عند النقطة f", GOLD_BRIGHT, run_time=0.6)
    rg, rk = ring_pulse(scene, fab, W(x5, QA), GOLD_BRIGHT, r_max=0.6, w=5.0)
    scene.play(rk.animate.set_value(1.0), run_time=0.9, rate_func=rate_functions.ease_out_cubic)
    rg.clear_updaters()
    scene.remove(rg)

    # ==========================================================
    # هـ) الطريقة التانية: تقسيم 2u + 3u (71.8 -> 107.2)
    # ==========================================================
    _wait_until(scene, t0, T["m2"])
    cap.set("الطريقة التانية: طريقة التقسيم", DCOL, run_time=0.7)
    thB.vis.set_value(0.0)
    thC.vis.set_value(0.0)
    scene.play(thB.vis.animate.set_value(1.0), thC.vis.animate.set_value(1.0), run_time=1.0)

    _wait_until(scene, t0, T["m2_2u"])
    cap.set("ناخد نسخة من u نمطّها مرتين (2u)", CCOL, run_time=0.7)
    chip2 = step_chip((r"\times", "2"), CCOL, X0 + 1.0 * LQ, QB)
    scene.play(LB.animate.set_value(2.0), fab.lat.animate.set_value(3.0), chip2.animate.set_opacity(1.0),
               run_time=1.8, rate_func=smooth)

    _wait_until(scene, t0, T["m2_3u"])
    cap.set("ونسخة تانية من u نمطّها 3 مرات (3u)", DCOL, run_time=0.7)
    chip3 = step_chip((r"\times", "3"), DCOL, X0 + 1.5 * LQ, QC)
    scene.play(LC.animate.set_value(3.0), fab.lat.animate.set_value(5.0), chip3.animate.set_opacity(1.0),
               run_time=2.2, rate_func=smooth)

    _wait_until(scene, t0, T["m2_join"])
    cap.set("وبعدين نحط الناتجين ورا بعض على نفس الخط (2u + 3u)", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeOut(chip2), FadeOut(chip3), run_time=0.5)
    scene.play(sx.animate.set_value(X0 + 2 * LQ), sy.animate.set_value(QB), run_time=2.4, rate_func=smooth)
    lab2 = _hud(scene, halo(mtc("2", "u", size=30, color=CCOL)).move_to(SC(X0 + 1.0 * LQ, QB) + np.array([0.0, 0.5, 0])), z=100)
    lab3 = _hud(scene, halo(mtc("3", "u", size=30, color=DCOL)).move_to(SC(X0 + 3.5 * LQ, QB) + np.array([0.0, 0.5, 0])), z=100)
    for m in (lab2, lab3):
        m.set_opacity(0)
    scene.play(lab2.animate.set_opacity(1.0), lab3.animate.set_opacity(1.0), run_time=0.8)

    _wait_until(scene, t0, T["m2_check"])
    cap.set("هل مجموعهم هيقف عند النقطة f برضو ولا لأ؟", GOLD_BRIGHT, run_time=0.7)
    scene.play(Indicate(f_lab, color=GOLD_BRIGHT, scale_factor=1.15), run_time=1.2)

    # ==========================================================
    # و) نفس النقطة f (107.2 -> 114.8)
    # ==========================================================
    _wait_until(scene, t0, T["same"])
    cap.set("لو النسيج متجانس.. الطريقتين لازم يوصلوك لنفس النقطة f بالظبط", OKC, run_time=0.7)
    rgA, rkA = ring_pulse(scene, fab, W(x5, QA), OKC, r_max=0.7, w=5.0)
    rgB, rkB = ring_pulse(scene, fab, W(x5, QB), OKC, r_max=0.7, w=5.0)
    glow = VMobject().set_points_as_corners([P3(x5, QA, 0.04), P3(x5, QB, 0.04)])
    glow.set_fill(opacity=0)
    glow.set_stroke(OKC, 6.0, 0.0)
    glow.set_z_index(13)
    scene.add(glow)
    ok_chip = _hud(scene, _boxed(VGroup(check_icon(OKC, 0.9), _ar("نفس النقطة f", 17, OKC, True)).arrange(LEFT, buff=0.15),
                                 OKC, 0.2, 0.09).move_to(SC(x5, (QA + QB) / 2) + np.array([1.25, 0.0, 0])), z=100)
    for g in ok_chip:
        g.set_opacity(0)
    scene.play(rkA.animate.set_value(1.0), rkB.animate.set_value(1.0), glow.animate.set_stroke(OKC, 6.0, 0.9),
               ok_chip.animate.set_opacity(1.0), run_time=1.5, rate_func=rate_functions.ease_out_cubic)
    for rg_ in (rgA, rgB):
        rg_.clear_updaters()
        scene.remove(rg_)

    card = MachCard(width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0], title="القدرة على التقسيم",
                    title_font_size=20)
    scene.camera.add_fixed_in_frame_mobjects(card)
    scene.play(card.animate_shell(run_time=1.1))
    ROW_Y = (0.55, -0.35, -1.55, -2.4)
    X_ROW = CARD_C[0]

    def rowp(m, i, w=3.4):
        _fit(m, w)
        m.move_to([X_ROW, ROW_Y[i], 0])
        return m

    r1 = rowp(mtc("(", "2", "+", "3", ")", "u", size=44), 0)
    r1[1].set_color(CCOL)
    r1[3].set_color(DCOL)
    r2 = rowp(mtc("=", "5", "u", size=44), 1)
    r2[1].set_color(GOLD_BRIGHT)
    r3 = rowp(mtc("2", "u", "+", "3", "u", "=", "5", "u", size=44), 2)
    r3[0].set_color(CCOL)
    r3[3].set_color(DCOL)
    r3[6].set_color(GOLD_BRIGHT)
    tag1 = _hud(scene, _fit(_ar("خطوة واحدة", 16, STONE_AXIS, True), 1.5).move_to([X_ROW, ROW_Y[0] + 0.55, 0]), z=100)
    tag2 = _hud(scene, _fit(_ar("تقسيم", 16, STONE_AXIS, True), 1.5).move_to([X_ROW, ROW_Y[2] + 0.61, 0]), z=100)
    _hud(scene, VGroup(r1, r2, r3), z=100)
    scene.play(FadeIn(tag1), LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r1], lag_ratio=0.1), run_time=1.1)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r2], lag_ratio=0.15), run_time=0.8)
    scene.play(FadeIn(tag2), LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r3], lag_ratio=0.08), run_time=1.2)

    # ==========================================================
    # ز) نسيج مرونته بتتغير: منطقة عادية ← مرخية (7u) ← مشدودة (4u) (114.8 -> 188.0)
    # ==========================================================
    _wait_until(scene, t0, T["zone"])
    cap.set("لكن تخيل إن مرونة النسيج بتتغير من مكان للتاني على طول الخط!", ERR, run_time=0.7)
    scene.play(FadeOut(VGroup(r1, r2, r3, tag1, tag2)), FadeOut(ok_chip), FadeOut(chip5), FadeOut(lab2), FadeOut(lab3),
               glow.animate.set_stroke(OKC, 6.0, 0.0), thB.vis.animate.set_value(0.0), thC.vis.animate.set_value(0.0),
               LA.animate.set_value(1.0), fab.lat.animate.set_value(3.0), run_time=1.6, rate_func=smooth)

    _wait_until(scene, t0, T["zone_normal"])
    cap.set("المنطقة القريبة من البداية (لحد 3u) خامتها عادية ومنتظمة", OKC, run_time=0.7)
    scene.play(LA.animate.set_value(3.0), run_time=1.8, rate_func=smooth)
    scene.play(LA.animate.set_value(1.0), run_time=1.4, rate_func=smooth)

    rb2 = rowp(mtc("2", "u", "+", "3", "u", "=", "5", "u", size=40), 1)
    rb2[0].set_color(CCOL)
    rb2[3].set_color(DCOL)
    rb2[6].set_color(GOLD_BRIGHT)
    _hud(scene, rb2, z=100)

    _wait_until(scene, t0, T["zone_sum_ok"])
    cap.set("فلو جمعنا 2u + 3u هيطلع مجموعهم سليم وبيساوي 5u بالظبط", OKC, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in rb2], lag_ratio=0.08), run_time=1.2)

    zx0, zx1 = X0 + 3 * LQ, X0 + 7.6 * LQ
    fab.set_zone(W(zx0, QA)[0], W(zx1, QA)[0], W(zx0, QA)[1], 1.3, LOOSE, STEEL, ramp=1.0)

    def unf_upd(_m):
        fab.unf.set_value(W(X0 + LQ * float(LA.get_value()), QA)[0])

    unf_holder = Mobject()
    unf_holder.add_updater(unf_upd)
    scene.add(unf_holder)
    zone_lab = _hud(scene, _fit(_ar("حتة النسيج فيها مرخية جدًا", 18, LOOSE, True), 2.8)
                    .move_to(SC((zx0 + zx1) / 2, QA) + np.array([0.0, -0.62, 0])), z=100)
    zone_lab.set_opacity(0)

    _wait_until(scene, t0, T["zone_loose_intro"])
    cap.set("لكن بعد 3u.. فيه حتة مرخية جدًا أو مشدودة جدًا بطبيعتها!", LOOSE, run_time=0.7)
    scene.play(fab.slack.animate.set_value(1.0), zone_lab.animate.set_opacity(1.0), run_time=2.4, rate_func=smooth)

    _wait_until(scene, t0, T["zone_7u"])
    cap.set("لما تمد u دفعة واحدة بمجموع (2+3) جوه المنطقة البعيدة دي..", LOOSE, run_time=0.7)
    chip5b = step_chip((r"\times", "(", "2", "+", "3", ")"), IVORY_WHITE, X0 + 1.7 * LQ, QA, dy=0.62)
    chip5b[1][2].set_color(CCOL)
    chip5b[1][4].set_color(DCOL)
    scene.play(chip5b.animate.set_opacity(1.0), LA.animate.set_value(3.0), fab.lat.animate.set_value(5.0),
               run_time=2.0, rate_func=smooth)

    _wait_until(scene, t0, T["zone_7u_pull"])
    cap.set("النسيج سحب معاك بزيادة ووصّلك لـ 7u لو كان مرخي!", ERR, run_time=0.7)
    scene.play(LA.animate.set_value(7.0), fab.lat.animate.set_value(6.0), hard.animate.set_value(1.0), run_time=2.4,
               rate_func=rate_functions.ease_in_cubic)
    rg, rk = ring_pulse(scene, fab, W(X0 + 7 * LQ, QA), ERR, r_max=0.6, w=5.0)
    scene.play(rk.animate.set_value(1.0), run_time=0.8, rate_func=rate_functions.ease_out_cubic)
    rg.clear_updaters()
    scene.remove(rg)
    over = VMobject().set_points_as_corners([P3(x5, QA - 0.34, 0.03), P3(X0 + 7 * LQ, QA - 0.34, 0.03)])
    over.set_fill(opacity=0)
    over.set_stroke(ERR, 4.0, 1.0)
    over.set_z_index(13)
    over_chip = _hud(scene, _boxed(VGroup(warn_icon(ERR, 0.9), _ar("زيادة 2u", 18, ERR, True)).arrange(LEFT, buff=0.12),
                                   ERR, 0.14, 0.07).move_to(SC(x5, QA) + np.array([1.3, 0.9, 0])), z=100)
    for g in over_chip:
        g.set_opacity(0)
    rb1 = rowp(mtc("(", "2", "+", "3", ")", "u", "=", "7", "u", size=40), 0)
    rb1[1].set_color(CCOL)
    rb1[3].set_color(DCOL)
    rb1[7].set_color(ERR)
    _hud(scene, rb1, z=100)
    scene.play(Create(over), over_chip.animate.set_opacity(1.0),
               LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in rb1], lag_ratio=0.08), run_time=1.4)

    _wait_until(scene, t0, T["zone_4u"])
    cap.set("أو وقف بدري عند 4u لو كان النسيج مشدود", STEEL, run_time=0.7)
    hard_col[0] = STEEL
    zl2 = _hud(scene, _fit(_ar("حتة النسيج فيها مشدودة جدًا", 18, STEEL, True), 2.8)
               .move_to(SC((zx0 + zx1) / 2, QA) + np.array([0.0, -0.62, 0])), z=100)
    zl2.set_opacity(0)
    scene.play(FadeOut(over), FadeOut(over_chip), FadeOut(chip5b), FadeOut(zone_lab),
               LA.animate.set_value(1.0), fab.lat.animate.set_value(3.0), hard.animate.set_value(0.0),
               fab.slack.animate.set_value(0.0), fab.taut.animate.set_value(1.0), zl2.animate.set_opacity(1.0),
               run_time=1.4, rate_func=smooth)
    scene.play(LA.animate.set_value(4.0), fab.lat.animate.set_value(6.0), hard.animate.set_value(1.0), run_time=1.8,
               rate_func=lambda t: 1 - (1 - t) ** 3.0)
    short = VMobject().set_points_as_corners([P3(X0 + 4 * LQ, QA - 0.34, 0.03), P3(x5, QA - 0.34, 0.03)])
    short.set_fill(opacity=0)
    short.set_stroke(STEEL, 4.0, 1.0)
    short.set_z_index(13)
    short_chip = _hud(scene, _boxed(VGroup(warn_icon(STEEL, 0.9), _ar("ناقصة 1u", 18, STEEL, True)).arrange(LEFT, buff=0.12),
                                    STEEL, 0.14, 0.07).move_to(SC(x5, QA) + np.array([-1.3, 0.9, 0])), z=100)
    for g in short_chip:
        g.set_opacity(0)
    scene.play(Create(short), short_chip.animate.set_opacity(1.0), run_time=0.8)

    _wait_until(scene, t0, T["zone_neq"])
    cap.set("وساعتها (2 + 3)u مش هيساوي 2u + 3u !", ERR, run_time=0.7)
    rb3 = rowp(mtc("(", "2", "+", "3", ")", "u", r"\neq", "2", "u", "+", "3", "u", size=34), 2)
    rb3[1].set_color(CCOL)
    rb3[3].set_color(DCOL)
    rb3[6].set_color(ERR)
    rb3[7].set_color(CCOL)
    rb3[10].set_color(DCOL)
    _hud(scene, rb3, z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in rb3], lag_ratio=0.07), run_time=1.4)
    sr_bad = _hud(scene, SurroundingRectangle(rb3, color=ERR, buff=0.12, corner_radius=0.1, stroke_width=2.2), z=100)
    scene.play(Create(sr_bad), run_time=0.7)

    # ==========================================================
    # ح) السبب: المرونة مقابل المكان (188.0 -> 199.0)
    # ==========================================================
    _wait_until(scene, t0, T["cause"])
    cap.set("والسبب: مرونة النسيج مش متجانسة وبتتغير من مكان للتاني على امتداد الخط", ERR, run_time=0.7)
    scene.play(FadeOut(VGroup(card, rb1, rb2, rb3, sr_bad)), run_time=0.6)
    card2 = MachCard(width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0], title="المرونة على طول الخط",
                     title_font_size=20)
    scene.camera.add_fixed_in_frame_mobjects(card2)
    scene.play(card2.animate_shell(run_time=1.0))

    ox, oy = CARD_C[0] - 1.6, CARD_C[1] - 1.5
    PW, PH = 3.3, 2.2

    def px(x):
        return ox + x / 7.0 * PW

    def py(E):
        return oy + E * PH * 0.5

    ax_x = Line([ox - 0.05, oy, 0], [ox + PW + 0.1, oy, 0], color=STONE_AXIS, stroke_width=1.8)
    ax_y = Line([ox, oy - 0.05, 0], [ox, oy + PH, 0], color=STONE_AXIS, stroke_width=1.8)
    Xs = np.linspace(0.0, 7.0, 60)

    def E_loose(x):
        return np.where(x <= 3.0, 1.0, 1.0 + 0.11 * (x - 3.0) ** 2)

    def E_tight(x):
        return np.where(x <= 3.0, 1.0, 1.0 / (1.0 + 0.45 * (x - 3.0) ** 1.3))

    ideal = VMobject().set_points_as_corners([[px(x), py(1.0), 0] for x in Xs])
    ideal.set_fill(opacity=0)
    ideal.set_stroke(OKC, 3.2, 0.9)
    loose = VMobject().set_points_as_corners([[px(x), py(float(E_loose(x))), 0] for x in Xs])
    loose.set_fill(opacity=0)
    loose.set_stroke(LOOSE, 3.4, 1.0)
    tight = VMobject().set_points_as_corners([[px(x), py(float(E_tight(x))), 0] for x in Xs])
    tight.set_fill(opacity=0)
    tight.set_stroke(STEEL, 3.4, 1.0)
    ylab = _hud(scene, _fit(_ar("المرونة", 17, GOLD_LIGHT, True), 1.2).move_to([ox + 0.35, oy + PH + 0.12, 0]), z=100)
    xlab = _hud(scene, _fit(_ar("المكان على الخط (u)", 16, STONE_AXIS, True), 2.4)
                .move_to([ox + PW / 2, oy - 0.62, 0]), z=100)
    xt = VGroup(*[_tex(str(k), 18, STONE_AXIS).move_to([px(k), oy - 0.27, 0]) for k in range(0, 8)])
    l_ok = _hud(scene, _fit(_ar("متجانس", 16, OKC, True), 1.2).move_to([px(1.2), py(1.0) - 0.3, 0]), z=100)
    l_lo = _hud(scene, _fit(_ar("مرخي", 16, LOOSE, True), 1.0).move_to([px(4.4), py(float(E_loose(4.4))) + 0.5, 0]), z=100)
    l_ti = _hud(scene, _fit(_ar("مشدود", 16, STEEL, True), 1.0).move_to([px(4.9), py(float(E_tight(4.9))) - 0.34, 0]), z=100)
    mk3 = _hud(scene, DashedLine([px(3.0), oy, 0], [px(3.0), py(1.0) + 0.55, 0], color=GOLD_BRIGHT, stroke_width=2.0), z=100)
    mk3_lab = _hud(scene, halo(mtc("3", "u", size=24, color=GOLD_BRIGHT)).move_to([px(3.0), py(1.0) + 0.78, 0]), z=100)
    plot = VGroup(ax_x, ax_y, loose, tight, ideal, xt)
    _hud(scene, plot, z=100)
    scene.play(FadeIn(plot), FadeIn(ylab), FadeIn(xlab), FadeIn(l_ok), FadeIn(l_lo), FadeIn(l_ti), FadeIn(mk3),
               FadeIn(mk3_lab), run_time=1.8)

    # ==========================================================
    # ط) الاسم + التسمية (199.0 -> 216.2)
    # ==========================================================
    _wait_until(scene, t0, T["name"])
    for m in (thA, ro_holder, unf_holder, glow, ro):
        m.clear_updaters()
    scene.play(FadeOut(Group(thA, ruler, nums, nums_cap, finish, f_dot, f_lab, ro, ro_h, ro_holder, zl2,
                             short, short_chip, card2, plot, ylab, xlab, l_ok, l_lo, l_ti, mk3, mk3_lab, glow)),
               fab.taut.animate.set_value(0.0), run_time=1.0)

    cap.set("حطينا الشرط الرابع: شرط توزيع الضرب القياسي على جمع الأعداد القياسية", GOLD_BRIGHT, run_time=0.7)
    card_g = _card(scene, width=9.2, height=4.8, center=[-1.3, 0.7, 0], title="شرط توزيع الضرب على جمع الأعداد القياسية",
                   title_font_size=20)
    scene.play(card_g.animate_shell(run_time=1.1, show_reflection=False))
    nm = _hud(scene, _chip("شرط القدرة على التقسيم", GOLD_BRIGHT, 30, pad_x=0.38, pad_y=0.18).move_to([-1.3, 0.55, 0]), z=100)

    _wait_until(scene, t0, T["name_alias"])
    cap.set("وإحنا نقدر نسميه ببساطة: شرط القدرة على التقسيم", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(nm, scale=0.95), run_time=0.9)

    # ==========================================================
    # ي) ماتلخبطش بينه وبين الشرط التالت (216.2 -> 252.0)
    # ==========================================================
    _wait_until(scene, t0, T["compare"])
    scene.play(FadeOut(nm), run_time=0.7)
    cap.set("خلي بالك: ماتتلخبطش بين الشرط ده وشرط الاستقلال عن المقياس!", GOLD_BRIGHT, run_time=0.7)

    def half(cx, name, col):
        box = _hud(scene, RoundedRectangle(corner_radius=0.18, width=4.0, height=3.5, stroke_color=col, stroke_width=1.8,
                                           fill_color="#14100A", fill_opacity=0.6).move_to([cx, 0.0, 0]), z=100)
        head = _hud(scene, _fit(_ar(name, 20, col, True), 3.4).move_to([cx, 1.4, 0]), z=100)
        return box, head

    boxL, headL = half(-3.45, "الاستقلال عن المقياس", GOLD_LIGHT)
    boxR, headR = half(0.85, "القدرة على التقسيم", GOLD_BRIGHT)
    ant = _hud(scene, VGroup(Line([-4.6, 0.55, 0], [-4.25, 0.55, 0], color=UCOL, stroke_width=6),
                             _ar("نملة", 17, STONE_AXIS, True).move_to([-4.42, 0.88, 0])), z=100)
    dino = _hud(scene, VGroup(Line([-4.6, -0.1, 0], [-2.3, -0.1, 0], color=UCOL, stroke_width=6),
                              _ar("ديناصور", 17, STONE_AXIS, True).move_to([-3.45, 0.22, 0])), z=100)
    txtL = _hud(scene, _fit(_ar("المرونة ثابتة مهما كان طول الجزء", 17, IVORY_WHITE, True), 3.6).move_to([-3.45, -0.95, 0]), z=100)
    line_r = _hud(scene, Line([-0.95, 0.3, 0], [2.65, 0.3, 0], color=UCOL, stroke_width=6), z=100)
    dots_r = VGroup()
    labs_r = VGroup()
    for xx, tt in ((-0.55, "هنا"), (0.85, "هنا"), (2.25, "هناك")):
        dots_r.add(Dot([xx, 0.3, 0], radius=0.09, color=GOLD_BRIGHT))
        labs_r.add(_ar(tt, 17, STONE_AXIS, True).move_to([xx, 0.68, 0]))
    _hud(scene, dots_r, labs_r, z=100)
    txtR = _hud(scene, _fit(_ar("المرونة ثابتة في كل مكان على الخط", 17, IVORY_WHITE, True), 3.6).move_to([0.85, -0.95, 0]), z=100)
    for m_ in (boxL, headL, boxR, headR, ant, dino, txtL, line_r, dots_r, labs_r, txtR):
        m_.shift(UP * 0.5)
    scene.play(FadeIn(Group(boxL, headL, boxR, headR)), run_time=1.0)

    _wait_until(scene, t0, T["compare_place"])
    cap.set("في الشرط ده: بختبر ثبات المرونة في كل مكان داخل النسيج", GOLD_BRIGHT, run_time=0.7)
    scene.play(FadeIn(Group(line_r, dots_r, labs_r, txtR)), run_time=1.4)

    _wait_until(scene, t0, T["compare_scale"])
    cap.set("أما في الاستقلال عن المقياس: بختبر بغض النظر عن طول الجزء", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(Group(ant, dino, txtL)), run_time=1.4)

    _wait_until(scene, t0, T["compare_ant"])
    cap.set("سواء بمقياس نملة صغيرة.. أو بمقياس ديناصور عملاق", GOLD_LIGHT, run_time=0.7)
    scene.play(Indicate(ant, color=GOLD_BRIGHT), run_time=1.2)
    scene.play(Indicate(dino, color=GOLD_BRIGHT), run_time=1.2)

    # ==========================================================
    # ك) الصيغة الرياضية (252.0 -> 272.2)
    # ==========================================================
    _wait_until(scene, t0, T["formula"])
    scene.play(FadeOut(Group(boxL, headL, boxR, headR, ant, dino, txtL, line_r, dots_r, labs_r, txtR)), run_time=0.8)
    cap.set("أما بالنسبة للصيغة الرياضية للشرط ده فبيتم صياغتها كده:", GOLD_BRIGHT, run_time=0.7)
    f_big = mtc("(", "c", "+", "d", ")", "u", "=", "c", "u", "+", "d", "u", size=64)
    f_big.move_to([-1.3, 1.05, 0])
    _hud(scene, f_big, z=100)
    sr_f = _hud(scene, SurroundingRectangle(f_big, color=GOLD_BRIGHT, buff=0.18, corner_radius=0.12, stroke_width=2.4), z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in f_big], lag_ratio=0.1), run_time=2.0)
    scene.play(Create(sr_f), run_time=0.8)

    _wait_until(scene, t0, T["formula_legend"])
    cap.set("خلي بالك: u هو المتجه، و c و d أرقام قياسية", GOLD_LIGHT, run_time=0.7)
    lg_a = VGroup(mtc("u", size=30), _ar("المتجه", 20, STONE_AXIS, True)).arrange(LEFT, buff=0.18)
    lg_b = VGroup(mtc("c", size=30), _ar("و", 20, STONE_AXIS, True), mtc("d", size=30),
                  _ar("أرقام قياسية", 20, STONE_AXIS, True)).arrange(LEFT, buff=0.18)
    legend = _hud(scene, _fit(VGroup(lg_a, lg_b).arrange(LEFT, buff=0.7), 6.6).move_to([-1.3, -0.35, 0]), z=100)
    scene.play(FadeIn(legend, shift=UP * 0.08), run_time=1.0)
    scene.play(Indicate(f_big[5], color=UCOL), Indicate(f_big[1], color=CCOL), Indicate(f_big[3], color=DCOL), run_time=1.2)

    # ==========================================================
    # ل) 3e1 = e1 + e1 + e1 (272.2 -> 297.4)
    # ==========================================================
    _wait_until(scene, t0, T["note"])
    scene.play(FadeOut(VGroup(f_big, sr_f, legend)), run_time=0.7)
    cap.set("فاكر في الحلقة 4 و 5: لما كنا بنرسم 3e1 = e1 + e1 + e1؟", E1C, run_time=0.7)
    r_e = mtc("3", r"\mathbf{e}_1", "=", "(", "1", "+", "1", "+", "1", ")", r"\mathbf{e}_1", "=", r"\mathbf{e}_1", "+",
              r"\mathbf{e}_1", "+", r"\mathbf{e}_1", size=44)
    _fit(r_e, 8.4)
    r_e.move_to([-1.3, 1.25, 0])
    _hud(scene, r_e, z=100)
    arrows = VGroup(*[Arrow([-3.1 + 1.45 * k, 0.05, 0], [-1.75 + 1.45 * k, 0.05, 0], buff=0, color=E1C, stroke_width=6,
                            max_tip_length_to_length_ratio=0.28) for k in range(3)])
    _hud(scene, arrows, z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r_e], lag_ratio=0.05), run_time=2.2)
    scene.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.5), run_time=2.0)

    _wait_until(scene, t0, T["note_right"])
    cap.set("اللي إدانا الحق نقول كده هو الشرط الرابع: القدرة على التقسيم", GOLD_BRIGHT, run_time=0.7)
    sr_e = _hud(scene, SurroundingRectangle(VGroup(*r_e[2:11]), color=GOLD_BRIGHT, buff=0.12, corner_radius=0.1, stroke_width=2.4),
                z=100)
    scene.play(Create(sr_e), run_time=0.9)
    scene.play(Indicate(VGroup(*r_e[12:]), color=E1C), run_time=1.2)
    scene.wait(6.5)
    scene.play(FadeOut(Group(card_g, r_e, arrows, sr_e)), run_time=0.8)

    # ==========================================================
    # م) جسر + تنظيف مع نهاية الصوت (297.4 -> 302.0)
    # ==========================================================
    _wait_until(scene, t0, T["bridge"])
    cap.set("وبكده خلصنا القدرة على التقسيم.. وجاهزين لآخر شرط!", GOLD_BRIGHT,
            extra=[sb.prog.animate.set_value(4.0), sb.tagv.animate.set_value(1.0)], run_time=1.0)
    cap.clear(run_time=0.5)

    others = [m for m in scene.mobjects if m not in (fab, win)]
    for m in others:
        m.clear_updaters()
    scene.move_camera(
        phi=0, theta=-90 * DEGREES,
        added_anims=[win.k.animate.set_value(0.0), fab.fo.animate.set_value(0.0), FadeOut(Group(*others))],
        run_time=1.4,
    )
    scene.play(FadeOut(win), run_time=0.4)
    scene.clear()
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene07(self)