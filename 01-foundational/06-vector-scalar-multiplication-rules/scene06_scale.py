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
from common.mobjects.fabric3d import SwirlFabric, make_window
from episode_06_common import (
    _ar, _tex, _boxed, _chip, _fit, _Cap, _wait_until,
    _hud, _scr, ring_pulse, LiveNumber, PlaneThread, ConditionsSidebar,
    play_chapter_title, mt, _card, check_icon, warn_icon, lock_icon,
)

# الحلقة 06 — المشهد 6: الاستقلال عن المقياس   [الشرط التالت: c(dh) = (cd)h]
#   الفكرة: جزء h من النسيج نمطه لـ 6h بطريقتين: (1) ×2 وبعدين ×3  (2) ×6 مرة واحدة.
#   نسيج سليم: الطريقتين يوصلوا لنفس النقطة 6h.   نسيج بيتصلّب مع الطول: الأولى بتقف عند 5h.
#   بعدها: السبب (منحنى المرونة) ← الاسم والصيغة ← التطبيق على v وإدخال c في المركبات.
#   الألوان: c = تيل ، d = ذهبي فاتح ، h = نحاسي ، e1/e2 زي المشهد 3.
#   FAST=1  → معاينة سريعة

FAST = bool(os.environ.get("FAST"))

PHI = 28 * DEGREES
THETA = -90 * DEGREES

S = 0.65                    # وحدة المستوى (زي المشهد 3)
Q0 = (2.0, 2.0)
FC = np.array([2.2, -0.75, 0.0])

X0 = -3.0                   # بداية الخيطين (إحداثي مستوى) — عدد صحيح ← على خط رأسي من الشبكة
LQ = 1.0                    # طول h بوحدات المستوى = خلية واحدة من الشبكة
QA, QB = 4.0, 1.0           # الخيطين على خطين أفقيين حقيقيين من الشبكة

CCOL = TEAL
DCOL = GOLD_LIGHT
HCOL = COPPER_TERRA
E1C = "#6FA8FF"
E2C = "#E58BBF"
ERR = "#C0443A"
STEEL = "#8FB4D9"           # لون النسيج لما بيتصلّب
OKC = TEAL

CARD_C = (3.9, -0.35)
CARD_W, CARD_H = 4.0, 5.3

T = {
    "open": 4.0,          # فتح النافذة بعد عنوان المشهد (4.0s)
    "idea": 14.8,         # "يعني لو أخدت جزء معين من نسيج الفضاء وسمينا الجزء ده h"
    "idea_stretch": 19.5, # "وضربت الجزء ده في رقم قياسي عشان تمطه أو تضغطه"
    "idea_len": 24.6,     # "المفروض استجابة النسيج للمط تكون واحدة، سواء قصير أو طويل"
    "goal": 33.2,         # "تخيل إننا عاوزين نوصل الجزء h ده لست أضعاف طوله (6h)"
    "goal_methods": 43.2, # "وهنجرب نعمل ده بطريقتين مختلفتين"
    "m1": 48.0,           # "الطريقة الأولى هتتم على خطوتين"
    "m1_x2": 51.0,        # "الأول هنمط الجزء h مرتين، بحيث يبقى طوله 2h"
    "m1_x3": 57.5,        # "وبعدين هنمسك الـ 2h ونمطها تلات مرات كمان"
    "m2": 64.0,           # "الطريقة التانية هتتم على خطوة واحدة"
    "m2_x6": 67.2,        # "الأول هنرجع للجزء الأصلي h من البداية، ونمطها ست مرات على طول"
    "same": 75.8,         # "لو النسيج بيحقق الشرط، فالطريقتين دول لازم يدوك نفس الطول (6h)"
    "stiff": 84.4,        # "لكن تخيل إن النسيج ده عامل زي الأستيك، بس الأستيك ده غريب شوية..."
    "stiff_2h": 97.2,     # "فهتلاقي إنك لما مطّيت h مرتين وصلت بسهولة لـ 2h"
    "stiff_5h": 103.2,    # "لكن لما جيت تمط 2h لتلات مرات، لقيت النسيج بيقاومك... لـ 5h بس"
    "stiff_neq": 112.8,   # "يعني تلاتة في طول الحتة اللي هي 2h مبقاش بيساوي..."
    "cause": 123.2,       # "والسبب في ده هو إن مرونة النسيج اتغيرت بمجرد ما كبر من h لـ 2h"
    "name": 131.2,        # "وعشان نضمن إن الخلل ده مبيحصلش، بنفرض الشرط التالت..."
    "name_alias": 142.2,  # "وإحنا نقدر نسميه شرط الاستقلال عن المقياس"
    "name_eq": 147.4,     # "وبيتم صياغة الشرط ده رياضياً بالشكل ده:" (+ وقفة 151.2)
    "name_legend": 160.4, # "وخلي بالك: c و d هنا دي عبارة عن أرقام قياسية"
    "apply": 167.0,       # "ولو رجعنا بقى لمتجهنا القديم v وحاولنا نطبق الشرط ده عليه"
    "apply_1": 173.0,     # "وافترضنا إن d بتساوي v1 و h بتساوي e1"
    "apply_1_eq": 178.5,  # "هنقدر نكتب الصيغة دي:" (+ وقفة 181.0)
    "apply_2": 191.2,     # "ولو افترضنا إن d بتساوي v2 و h بتساوي e2"
    "apply_2_eq": 196.5,  # "هنقدر نكتب الصيغة دي:" (+ وقفة 198.8)
    "apply_sub": 208.0,   # "عوّض بقى بالصيغتين دول في الصيغة اللي وصلنا لها في آخر المشهد اللي فات"
    "apply_comp": 216.5,  # "فهنقدر إن إحنا نضرب الرقم c في مركبات المتجه v، اللي هما v1 و v2"
    "apply_unlock": 224.4,# "وبسبب الشرط ده، أخيراً قدرنا ندخّل الرقم القياسي ونضربه مباشرة..."
    "bridge": 231.2,      # جسر للشرط الرابع + قفل النافذة (231.8 -> 235.0)
    "end": 235.0,
}


def W(qx, qy):
    return ((qx - Q0[0]) * S, (qy - Q0[1]) * S)


def halo(m, w=5.0):
    m.set_stroke(BLACK, w, background=True)
    return m


def mtc(*parts, size=34, color=IVORY_WHITE):
    """MathTex بتلوين تلقائي: c تيل ، d ذهبي ، h نحاسي ، v نحاسي ، e1/e2 أزرق/وردي."""
    table = {"c": CCOL, "d": DCOL, "h": HCOL, r"\mathbf{h}": HCOL, r"\mathbf{v}": HCOL,
             r"\mathbf{e}_1": E1C, r"\mathbf{e}_2": E2C, "v_1": E1C, "v_2": E2C,
             "w": "#FF5A4A", "u": GOLD_LIGHT}
    colors = {i: table[p] for i, p in enumerate(parts) if p in table}
    return mt(*parts, size=size, colors=colors, color=color)


def play_scene06(scene):
    scene.set_camera_orientation(phi=0, theta=THETA)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, x=-2.2, max_w=6.9, wrap=True)

    fab = SwirlFabric(center=W(X0, QA), nx=17, ny=9, nz=3, pitch=S, zs=[-3, -2, -1, 0], samples=18 if FAST else 30,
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
    # أ) العنوان في أول 4 ثواني ثم النافذة ثم الشريط الجانبي (0.0 -> 14.8)
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل السادس", "الاستقلال عن المقياس",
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

    sb = ConditionsSidebar(scene, active=2)
    scene.add(sb)
    cap.set("تالت شرط: مرونة النسيج متتغيرش على حسب طول الجزء", GOLD_BRIGHT,
            extra=[sb.vis.animate.set_value(1.0), sb.tagv.animate.set_value(1.0)], run_time=1.0)
    scene.wait(2.2)
    scene.play(sb.tagv.animate.set_value(0.0), run_time=0.7)
    scene.play(fab.lat.animate.set_value(0.8), run_time=1.4, rate_func=smooth)
    scene.play(fab.lat.animate.set_value(0.0), run_time=1.2, rate_func=smooth)

    # ==========================================================
    # ب) الفكرة: خيط h والمرونة (14.8 -> 33.2)
    # ==========================================================
    _wait_until(scene, t0, T["idea"])
    LA, LB = ValueTracker(1.0), ValueTracker(1.0)
    hard = ValueTracker(0.0)
    xw0 = W(X0, 0.0)[0]
    dirw = (LQ * S, 0.0)

    thA = PlaneThread(fab, LA, (xw0, W(0, QA)[1]), dirw, HCOL, width=4.2, tip_len=0.24, tip_w=0.17)
    thB = PlaneThread(fab, LB, (xw0, W(0, QB)[1]), dirw, HCOL, width=4.2, tip_len=0.24, tip_w=0.17)
    thA.set_z_index(12)
    thB.set_z_index(12)

    def upd_A(m):
        h = float(hard.get_value())
        m.cbox[0] = interpolate_color(ManimColor(HCOL), ManimColor(STEEL), h)
        m.stroke_w = 4.2 + 1.6 * h
        m.update_geometry()

    thA.add_updater(upd_A)
    thB.add_updater(lambda m: m.update_geometry())
    scene.add(thA, thB)

    def tick(qx, qy, h=0.2):
        ln = VMobject().set_points_as_corners([P3(qx, qy - h, 0.02), P3(qx, qy + h, 0.02)])
        ln.set_fill(opacity=0)
        ln.set_stroke(IVORY_WHITE, 2.4, 0.9)
        ln.set_z_index(9)
        return ln

    def rail(qy):
        xs = np.linspace(X0, X0 + 6 * LQ, 40)
        ln = VMobject().set_points_as_corners(np.array([P3(x, qy, 0.015) for x in xs]))
        ln.set_fill(opacity=0)
        ln.set_stroke(IVORY_WHITE, 2.6, 0.85)
        ln.set_z_index(8)
        return ln

    ruler = VGroup(rail(QA), rail(QB), *[tick(X0 + k * LQ, qy) for qy in (QA, QB) for k in range(7)])
    ruler.set_z_index(9)
    nums = VGroup(*[halo(_tex(str(k), 26, IVORY_WHITE), 7.0).move_to(SC(X0 + k * LQ, QB) + np.array([0.0, -0.36, 0]))
                    for k in range(7)])
    _hud(scene, nums, z=100)
    nums_cap = _hud(scene, _fit(_ar("الطول بوحدة h", 18, IVORY_WHITE, True), 2.4)
                    .move_to(SC(X0 + 3 * LQ, QB) + np.array([0.0, -0.8, 0])), z=100)

    h_lab = _hud(scene, halo(mtc("h", size=36)).move_to(SC(X0 + 0.5 * LQ, QB) + np.array([0.0, 0.42, 0])), z=100)
    br = VMobject().set_points_as_corners([P3(X0, QB + 0.38, 0.02), P3(X0, QB + 0.3, 0.02),
                                           P3(X0 + LQ, QB + 0.3, 0.02), P3(X0 + LQ, QB + 0.38, 0.02)])
    br.set_fill(opacity=0)
    br.set_stroke(HCOL, 2.2, 0.9)
    br.set_z_index(10)

    cap.set("جزء من نسيج الفضاء.. هنسميه h", HCOL, run_time=0.7)
    thB.vis.set_value(0.0)
    scene.play(thB.vis.animate.set_value(1.0), FadeIn(h_lab, shift=UP * 0.1), Create(br), run_time=1.4)
    scene.play(FadeIn(ruler), FadeIn(nums), FadeIn(nums_cap), run_time=1.0)

    _wait_until(scene, t0, T["idea_stretch"])
    cap.set("وضربناه في رقم قياسي عشان نمطه أو نضغطه", GOLD_LIGHT, run_time=0.7)
    scene.play(LB.animate.set_value(2.2), fab.lat.animate.set_value(1.0), FadeOut(br), FadeOut(h_lab),
               run_time=1.4, rate_func=smooth)
    scene.play(LB.animate.set_value(0.6), fab.lat.animate.set_value(-0.4), run_time=1.4, rate_func=smooth)
    scene.play(LB.animate.set_value(1.0), fab.lat.animate.set_value(0.0), run_time=1.1, rate_func=smooth)

    _wait_until(scene, t0, T["idea_len"])
    cap.set("المفروض الاستجابة واحدة.. سواء الجزء اللي اخترته قصير أو طويل", GOLD_LIGHT, run_time=0.7)
    scene.play(LB.animate.set_value(3.5), fab.lat.animate.set_value(1.8), run_time=2.2, rate_func=smooth)
    scene.play(LB.animate.set_value(1.0), fab.lat.animate.set_value(0.0), run_time=1.8, rate_func=smooth)

    # ==========================================================
    # ج) الهدف: 6h بطريقتين (33.2 -> 48.0)
    # ==========================================================
    _wait_until(scene, t0, T["goal"])
    cap.set("عاوزين نوصل الجزء h لـ 6 أضعاف طوله (6h)", GOLD_BRIGHT, run_time=0.7)
    thA.vis.set_value(0.0)
    scene.play(thA.vis.animate.set_value(1.0), run_time=0.9)

    x6 = X0 + 6 * LQ
    finish = DashedLine(P3(x6, QA + 0.85, 0.03), P3(x6, QB - 0.85, 0.03), color=GOLD_BRIGHT, stroke_width=2.6,
                        dash_length=0.12)
    finish.set_z_index(9)
    fin_lab = _hud(scene, _boxed(halo(mtc("6", "h", size=34, color=GOLD_BRIGHT)), GOLD_BRIGHT, 0.14, 0.06)
                   .move_to(SC(x6, QA + 0.85) + np.array([0.0, 0.34, 0])), z=100)
    for m in fin_lab:
        m.set_opacity(0)

    badge1 = _hud(scene, VGroup(Circle(radius=0.17, stroke_width=2.2, stroke_color=GOLD_LIGHT, fill_color="#14100A",
                                       fill_opacity=0.95), _tex("1", 22, GOLD_LIGHT))
                  .move_to(SC(X0, QA) + np.array([-0.42, 0.0, 0])), z=100)
    badge2 = _hud(scene, VGroup(Circle(radius=0.17, stroke_width=2.2, stroke_color=GOLD_LIGHT, fill_color="#14100A",
                                       fill_opacity=0.95), _tex("2", 22, GOLD_LIGHT))
                  .move_to(SC(X0, QB) + np.array([-0.42, 0.0, 0])), z=100)
    for b in (badge1, badge2):
        for g in b:
            g.set_opacity(0)
    t1 = _hud(scene, _chip("الطريقة الأولى · على خطوتين", GOLD_LIGHT, 20, pad_x=0.2, pad_y=0.1)
              .move_to(SC(X0, QA) + np.array([1.45, 0.62, 0])), z=100)
    t2 = _hud(scene, _chip("الطريقة التانية · خطوة واحدة", GOLD_LIGHT, 20, pad_x=0.2, pad_y=0.1)
              .move_to(SC(X0, QB) + np.array([1.5, 0.62, 0])), z=100)
    for m in (t1, t2):
        m.set_opacity(0)

    scene.play(Create(finish), fin_lab.animate.set_opacity(1.0), run_time=1.6)

    _wait_until(scene, t0, T["goal_methods"])
    cap.set("وهنجرب نعمل ده بطريقتين مختلفتين", GOLD_LIGHT, run_time=0.7)
    scene.play(badge1.animate.set_opacity(1.0), badge2.animate.set_opacity(1.0),
               t1.animate.set_opacity(1.0), t2.animate.set_opacity(1.0), run_time=1.4)

    def make_readout(tr, col):
        ln = LiveNumber(lambda: tr.get_value(), size=30, color=col, decimals=1, int_slots=1, trim=True, center=True)
        for g_ in ln.submobjects:
            halo(g_, 4.0)
        hh = halo(mtc("h", size=28))
        _hud(scene, ln, z=100)
        _hud(scene, hh, z=100)
        hh.set_opacity(0)
        return ln, hh

    roA, hA = make_readout(LA, IVORY_WHITE)
    roB, hB = make_readout(LB, IVORY_WHITE)
    vis_ro = ValueTracker(0.0)

    def ro_upd(_m):
        v = float(vis_ro.get_value())
        for tr, qy, ro, hh, dy in ((LA, QA, roA, hA, 0.34), (LB, QB, roB, hB, 0.34)):
            tip = SC(X0 + LQ * float(tr.get_value()), qy)
            ro.vis.set_value(v)
            ro.org = np.array([tip[0] - 0.08, tip[1] + dy - 0.1, 0.0])
            xs = [g.get_right()[0] for g in ro.submobjects if g.get_fill_opacity() > 0.05]
            right = max(xs) if xs else tip[0] + 0.1
            hh.move_to([right + 0.15, tip[1] + dy + 0.02, 0])
            hh.set_opacity(v)

    ro_holder = Mobject()
    ro_holder.add_updater(ro_upd)
    scene.add(ro_holder, roA, roB, hA, hB)

    def step_chip(txt_parts, col, q_mid, qy):
        mob = _boxed(halo(mtc(*txt_parts, size=32, color=col)), col, 0.16, 0.07)
        mob.move_to(SC(q_mid, qy) + np.array([0.0, 0.88, 0]))
        _hud(scene, mob, z=100)
        for g in mob:
            g.set_opacity(0)
        return mob

    # ==========================================================
    # د) الطريقة الأولى: ×2 وبعدين ×3 (48.0 -> 64.0)
    # ==========================================================
    _wait_until(scene, t0, T["m1"])
    scene.play(FadeOut(t1), FadeOut(t2), vis_ro.animate.set_value(1.0), run_time=0.8)
    cap.set("الطريقة الأولى: على خطوتين", GOLD_LIGHT, run_time=0.7)

    _wait_until(scene, t0, T["m1_x2"])
    cap.set("الأول نمط h مرتين.. يبقى طوله 2h", DCOL, run_time=0.7)
    chip2 = step_chip((r"\times", "2"), DCOL, X0 + 1.5 * LQ, QA)
    chip2[1][1].set_color(DCOL)
    scene.play(LA.animate.set_value(2.0), fab.lat.animate.set_value(1.0), chip2.animate.set_opacity(1.0),
               run_time=2.0, rate_func=smooth)

    _wait_until(scene, t0, T["m1_x3"])
    cap.set("وبعدين نمسك الـ 2h ونمطها 3 مرات كمان", CCOL, run_time=0.7)

    def make_grab(k):
        g = VMobject().set_points_as_corners([P3(X0 + 2 * k * LQ, QA - 0.34, 0.02), P3(X0 + 2 * k * LQ, QA - 0.42, 0.02),
                                              P3(X0 + 2 * (k + 1) * LQ, QA - 0.42, 0.02),
                                              P3(X0 + 2 * (k + 1) * LQ, QA - 0.34, 0.02)])
        g.set_fill(opacity=0)
        g.set_stroke(GOLD_BRIGHT, 2.6, 1.0)
        g.set_z_index(10)
        return g

    grab, grab2, grab3 = make_grab(0), make_grab(1), make_grab(2)
    grab_lab = _hud(scene, halo(mtc("2", "h", size=30, color=GOLD_BRIGHT)).move_to(SC(X0 + LQ, QA) + np.array([0.0, -0.5, 0])),
                    z=100)
    grab_lab.set_opacity(0)
    scene.play(Create(grab), grab_lab.animate.set_opacity(1.0), FadeOut(chip2), run_time=0.9)
    chip3 = step_chip((r"\times", "3"), CCOL, X0 + 4 * LQ, QA)
    scene.play(LA.animate.set_value(6.0), fab.lat.animate.set_value(3.0), chip3.animate.set_opacity(1.0),
               Succession(Wait(0.9), Create(grab2, run_time=0.9), Wait(0.1), Create(grab3, run_time=0.9)),
               run_time=3.2, rate_func=smooth)

    # ==========================================================
    # هـ) الطريقة التانية: ×6 مرة واحدة (64.0 -> 75.8)
    # ==========================================================
    _wait_until(scene, t0, T["m2"])
    cap.set("الطريقة التانية: على خطوة واحدة", HCOL, run_time=0.7)

    _wait_until(scene, t0, T["m2_x6"])
    cap.set("نرجع للجزء الأصلي h من البداية.. ونمطها ×6 على طول", HCOL, run_time=0.7)
    chip6 = step_chip((r"\times", "6"), IVORY_WHITE, X0 + 3 * LQ, QB)
    chip6[1][1].set_color(GOLD_BRIGHT)
    scene.play(LB.animate.set_value(6.0), fab.lat.animate.set_value(5.0), chip6.animate.set_opacity(1.0),
               run_time=3.2, rate_func=smooth)

    # ==========================================================
    # و) نفس النقطة: الطريقتين يتطابقوا (75.8 -> 84.4)
    # ==========================================================
    _wait_until(scene, t0, T["same"])
    cap.set("لو النسيج بيحقق الشرط.. الطريقتين لازم يدوك نفس الطول (6h)", OKC, run_time=0.7)
    rgA, rkA = ring_pulse(scene, fab, W(x6, QA), OKC, r_max=0.7, w=5.0)
    rgB, rkB = ring_pulse(scene, fab, W(x6, QB), OKC, r_max=0.7, w=5.0)
    glow = VMobject().set_points_as_corners([P3(x6, QA, 0.04), P3(x6, QB, 0.04)])
    glow.set_fill(opacity=0)
    glow.set_stroke(OKC, 6.0, 0.0)
    glow.set_z_index(13)
    scene.add(glow)
    ok_chip = _hud(scene, _boxed(VGroup(check_icon(OKC, 0.9), _ar("نفس النقطة", 17, OKC, True)).arrange(LEFT, buff=0.15),
                                 OKC, 0.2, 0.09).move_to(SC(x6, (QA + QB) / 2) + np.array([1.15, 0.0, 0])), z=100)
    for g in ok_chip:
        g.set_opacity(0)
    scene.play(rkA.animate.set_value(1.0), rkB.animate.set_value(1.0), glow.animate.set_stroke(OKC, 6.0, 0.9),
               ok_chip.animate.set_opacity(1.0), run_time=1.6, rate_func=rate_functions.ease_out_cubic)
    for rg in (rgA, rgB):
        rg.clear_updaters()
        scene.remove(rg)

    card = MachCard(width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0], title="الاستقلال عن المقياس",
                    title_font_size=20)
    scene.camera.add_fixed_in_frame_mobjects(card)
    scene.play(card.animate_shell(run_time=1.2))
    ROW_Y = (0.55, -0.6, -1.5, -2.2)
    X_ROW = CARD_C[0]

    def rowp(m, i, w=3.4):
        _fit(m, w)
        m.move_to([X_ROW, ROW_Y[i], 0])
        return m

    r1 = rowp(mtc("3", "(", "2", "h", ")", size=44), 0)
    r2 = rowp(mtc("=", "(", "3", r"\times", "2", ")", "h", size=40), 1)
    r3 = rowp(mtc("=", "6", "h", size=44), 2)
    r3[1].set_color(GOLD_BRIGHT)
    r1[0].set_color(CCOL); r1[2].set_color(DCOL)
    r2[2].set_color(CCOL); r2[4].set_color(DCOL)
    tag1 = _hud(scene, _fit(_ar("على خطوتين", 16, STONE_AXIS, True), 1.5).move_to([X_ROW, ROW_Y[0] + 0.5, 0]), z=100)
    tag2 = _hud(scene, _fit(_ar("خطوة واحدة", 16, STONE_AXIS, True), 1.5).move_to([X_ROW, ROW_Y[1] + 0.48, 0]), z=100)
    _hud(scene, VGroup(r1, r2, r3), z=100)
    scene.play(FadeIn(tag1), LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r1], lag_ratio=0.12), run_time=1.3)
    scene.play(FadeIn(tag2), LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r2], lag_ratio=0.1), run_time=1.4)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r3], lag_ratio=0.18), run_time=0.9)

    # ==========================================================
    # ز) نسيج بيتصلّب: الأولى بتقف عند 5h (84.4 -> 123.2)
    # ==========================================================
    _wait_until(scene, t0, T["stiff"])
    cap.set("تخيل النسيج زي أستيك غريب.. مرونته بتقل وبيتصلّب كل ما طوله يزيد!", ERR, run_time=0.9)
    scene.play(FadeOut(VGroup(r1, r2, r3, tag1, tag2)), FadeOut(ok_chip), glow.animate.set_stroke(OKC, 6.0, 0.0),
               FadeOut(chip3), FadeOut(chip6), FadeOut(grab), FadeOut(grab2), FadeOut(grab3), FadeOut(grab_lab),
               LA.animate.set_value(1.0), LB.animate.set_value(1.0), fab.lat.animate.set_value(0.0),
               run_time=1.8, rate_func=smooth)
    chip6b = step_chip((r"\times", "6"), IVORY_WHITE, X0 + 3 * LQ, QB)
    chip6b[1][1].set_color(GOLD_BRIGHT)
    scene.play(LB.animate.set_value(6.0), fab.lat.animate.set_value(3.0), chip6b.animate.set_opacity(1.0),
               run_time=2.4, rate_func=smooth)

    _wait_until(scene, t0, T["stiff_2h"])
    cap.set("لما مطّيت h مرتين.. وصلت بسهولة لـ 2h", DCOL, run_time=0.7)
    chip2b = step_chip((r"\times", "2"), DCOL, X0 + 1.5 * LQ, QA)
    scene.play(LA.animate.set_value(2.0), fab.lat.animate.set_value(1.0), chip2b.animate.set_opacity(1.0),
               run_time=1.6, rate_func=smooth)
    scene.play(FadeOut(chip2b), run_time=0.4)

    _wait_until(scene, t0, T["stiff_5h"])
    cap.set("لكن لما جيت تمط 2h لـ 3 مرات.. النسيج بيقاومك!", ERR, run_time=0.7)
    chip3b = step_chip((r"\times", "3"), CCOL, X0 + 3.5 * LQ, QA)
    scene.play(chip3b.animate.set_opacity(1.0), run_time=0.5)
    scene.play(LA.animate.set_value(5.0), fab.lat.animate.set_value(4.0), hard.animate.set_value(1.0), run_time=3.8,
               rate_func=lambda t: 1 - (1 - t) ** 3.2)
    for _ in range(3):
        rg, rk = ring_pulse(scene, fab, W(X0 + 5 * LQ, QA), ERR, r_max=0.55, w=4.5)
        scene.play(rk.animate.set_value(1.0), run_time=0.5, rate_func=rate_functions.ease_out_cubic)
        rg.clear_updaters()
        scene.remove(rg)

    gap = VMobject().set_points_as_corners([P3(X0 + 5 * LQ, QA - 0.34, 0.03), P3(X0 + 6 * LQ, QA - 0.34, 0.03)])
    gap.set_fill(opacity=0)
    gap.set_stroke(ERR, 4.0, 1.0)
    gap.set_z_index(13)
    gap_chip = _hud(scene, _boxed(VGroup(warn_icon(ERR, 0.9), _ar("ناقصة 1h", 18, ERR, True)).arrange(LEFT, buff=0.12),
                                  ERR, 0.14, 0.07).move_to(SC(X0 + 6 * LQ, QA) + np.array([1.2, -0.02, 0])), z=100)
    for g in gap_chip:
        g.set_opacity(0)
    glow.set_stroke(ERR, 6.0, 0.0)
    scene.play(Create(gap), gap_chip.animate.set_opacity(1.0), glow.animate.set_stroke(ERR, 5.0, 0.55), run_time=1.1)

    _wait_until(scene, t0, T["stiff_neq"])
    cap.set("ما اتمددش غير لـ 5h بس بدل 6h!", ERR, run_time=0.7)
    rb1 = rowp(mtc("3", "(", "2", "h", ")", "=", "5", "h", size=40), 0)
    rb1[6].set_color(ERR); rb1[0].set_color(CCOL); rb1[2].set_color(DCOL)
    rb2 = rowp(mtc("(", "2", r"\times", "3", ")", "h", "=", "6", "h", size=40), 1)
    rb2[7].set_color(GOLD_BRIGHT); rb2[1].set_color(DCOL); rb2[3].set_color(CCOL)
    rb3 = rowp(mtc("3", "(", "2", "h", ")", r"\neq", "(", "2", r"\times", "3", ")", "h", size=34), 2)
    rb3[5].set_color(ERR); rb3[0].set_color(CCOL); rb3[2].set_color(DCOL); rb3[7].set_color(DCOL); rb3[9].set_color(CCOL)
    _hud(scene, VGroup(rb1, rb2, rb3), z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in rb1], lag_ratio=0.08), run_time=1.3)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in rb2], lag_ratio=0.08), run_time=1.3)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in rb3], lag_ratio=0.08), run_time=1.5)
    sr_bad = _hud(scene, SurroundingRectangle(rb3, color=ERR, buff=0.12, corner_radius=0.1, stroke_width=2.2), z=100)
    scene.play(Create(sr_bad), run_time=0.7)

    # ==========================================================
    # ح) السبب: المرونة اتغيرت مع الطول (منحنى) (123.2 -> 131.2)
    # ==========================================================
    _wait_until(scene, t0, T["cause"])
    cap.set("والسبب: مرونة النسيج اتغيرت بمجرد ما طول الجزء كبر من h لـ 2h", ERR, run_time=0.7)
    scene.play(FadeOut(VGroup(rb1, rb2, rb3, sr_bad)), run_time=0.6)

    ox, oy = CARD_C[0] - 1.6, CARD_C[1] - 1.5
    PW, PH = 3.3, 2.2

    def px(L):
        return ox + (L - 1.0) / 5.0 * PW

    def py(E):
        return oy + E * PH * 0.78

    ax_x = Line([ox - 0.05, oy, 0], [ox + PW + 0.1, oy, 0], color=STONE_AXIS, stroke_width=1.8)
    ax_y = Line([ox, oy - 0.05, 0], [ox, oy + PH, 0], color=STONE_AXIS, stroke_width=1.8)
    Ls = np.linspace(1.0, 6.0, 60)

    def E_bad(L):
        return np.where(L <= 2.0, 1.0, 1.0 / (1.0 + 0.55 * (L - 2.0) ** 1.4))

    ideal = VMobject().set_points_as_corners([[px(L), py(1.0), 0] for L in Ls])
    ideal.set_fill(opacity=0)
    ideal.set_stroke(OKC, 3.2, 0.9)
    bad = VMobject().set_points_as_corners([[px(L), py(float(E_bad(L))), 0] for L in Ls])
    bad.set_fill(opacity=0)
    bad.set_stroke(ERR, 3.6, 1.0)
    ylab = _hud(scene, _fit(_ar("المرونة", 17, GOLD_LIGHT, True), 1.2).move_to([ox + 0.35, oy + PH + 0.12, 0]), z=100)
    xlab = _hud(scene, _fit(_ar("طول الجزء (h)", 16, STONE_AXIS, True), 2.0).move_to([ox + PW / 2, oy - 0.62, 0]), z=100)
    xt = VGroup(*[_tex(str(k), 18, STONE_AXIS).move_to([px(k), oy - 0.27, 0]) for k in range(1, 7)])
    l_ok = _hud(scene, _fit(_ar("نسيج سليم", 16, OKC, True), 1.4).move_to([px(5.1), py(1.0) + 0.27, 0]), z=100)
    l_bad = _hud(scene, _fit(_ar("نسيج بيتصلّب", 16, ERR, True), 1.5).move_to([px(5.1), py(float(E_bad(5.0))) + 0.42, 0]), z=100)
    Lp = ValueTracker(1.0)
    dot = Dot(radius=0.09, color=GOLD_BRIGHT)
    dot.add_updater(lambda m: m.move_to([px(float(Lp.get_value())), py(float(E_bad(np.array(float(Lp.get_value()))))), 0]))
    plot = VGroup(ax_x, ax_y, ideal, bad, xt)
    _hud(scene, plot, z=100)
    _hud(scene, dot, z=101)
    scene.play(FadeIn(plot), FadeIn(ylab), FadeIn(xlab), FadeIn(l_ok), FadeIn(l_bad), FadeIn(dot), run_time=1.3)
    scene.play(Lp.animate.set_value(2.0), run_time=1.2, rate_func=smooth)
    mk2 = _hud(scene, Line([px(2.0), oy - 0.05, 0], [px(2.0), py(1.0) + 0.1, 0], color=GOLD_BRIGHT, stroke_width=2.0), z=100)
    scene.play(Create(mk2), run_time=0.5)
    scene.play(Lp.animate.set_value(5.0), run_time=2.2, rate_func=smooth)
    dot.clear_updaters()

    # ==========================================================
    # ط) الاسم والصيغة (131.2 -> 167.0)
    # ==========================================================
    _wait_until(scene, t0, T["name"])
    for m in (thA, thB, glow, ro_holder):
        m.clear_updaters()
    vis_ro.set_value(0.0)
    scene.play(FadeOut(Group(thA, thB, ruler, nums, nums_cap, finish, fin_lab, badge1, badge2, gap, gap_chip, card,
                             roA, roB, hA, hB, glow, chip3b, chip6b, plot, ylab, xlab, l_ok, l_bad, dot, mk2)),
               run_time=1.0)
    for m in (roA, roB):
        m.clear_updaters()

    cap.set("بنفرض الشرط التالت: شرط التوافق مع ضرب الأعداد القياسية", GOLD_BRIGHT, run_time=0.7)
    card_g = _card(scene, width=9.2, height=4.8, center=[-1.3, 0.7, 0], title="شرط التوافق مع ضرب الأعداد القياسية",
                   title_font_size=20)
    scene.play(card_g.animate_shell(run_time=1.1, show_reflection=False))

    f_big = mtc("c", "(", "d", "h", ")", "=", "(", "c", "d", ")", "h", size=64)
    f_big.move_to([-1.3, 1.35, 0])
    _hud(scene, f_big, z=100)
    sr_f = _hud(scene, SurroundingRectangle(f_big, color=GOLD_BRIGHT, buff=0.18, corner_radius=0.12, stroke_width=2.4), z=100)
    lg_a = VGroup(mtc("h", size=30), _ar("المتجه", 20, STONE_AXIS, True)).arrange(LEFT, buff=0.18)
    lg_b = VGroup(mtc("c", size=30), _ar("و", 20, STONE_AXIS, True), mtc("d", size=30),
                  _ar("أرقام قياسية", 20, STONE_AXIS, True)).arrange(LEFT, buff=0.18)
    legend = _hud(scene, _fit(VGroup(lg_a, lg_b).arrange(LEFT, buff=0.7), 6.6).move_to([-1.3, 0.2, 0]), z=100)
    nm = _hud(scene, VGroup(_chip("شرط الاستقلال عن المقياس", GOLD_BRIGHT, 24, pad_x=0.25, pad_y=0.12)).move_to([-1.3, -0.85, 0]), z=100)

    _wait_until(scene, t0, T["name_alias"])
    cap.set("وإحنا نقدر نسميه: شرط الاستقلال عن المقياس", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(nm, shift=UP * 0.1), run_time=0.9)

    _wait_until(scene, t0, T["name_eq"])
    cap.set("وبيتم صياغة الشرط ده رياضيًا بالشكل ده:", GOLD_BRIGHT, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in f_big], lag_ratio=0.12), run_time=2.0)
    scene.play(Create(sr_f), run_time=0.8)

    _wait_until(scene, t0, T["name_legend"])
    cap.set("خلي بالك: c و d هنا أرقام قياسية.. و h هو المتجه", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(legend, shift=UP * 0.08), run_time=0.9)
    scene.play(Indicate(f_big[0], color=CCOL), Indicate(f_big[2], color=DCOL), run_time=1.0)

    # ==========================================================
    # ي) التطبيق على v: ندخّل c في المركبات (167.0 -> 231.2)
    # ==========================================================
    _wait_until(scene, t0, T["apply"])
    scene.play(FadeOut(VGroup(f_big, sr_f, legend, nm)), run_time=0.7)
    cap.set("نرجع لمتجهنا القديم v ونطبّق الشرط عليه", GOLD_LIGHT, run_time=0.7)

    a1 = mtc("c", "(", "v_1", r"\mathbf{e}_1", ")", "=", "(", "c", "v_1", ")", r"\mathbf{e}_1", size=46)
    a2 = mtc("c", "(", "v_2", r"\mathbf{e}_2", ")", "=", "(", "c", "v_2", ")", r"\mathbf{e}_2", size=46)
    a1.move_to([-1.3, 1.85, 0])
    a2.move_to([-1.3, 1.05, 0])
    _hud(scene, VGroup(a1, a2), z=100)

    _wait_until(scene, t0, T["apply_1"])
    cap.set("لو افترضنا إن d = v1 و h = e1", GOLD_LIGHT, run_time=0.7)

    _wait_until(scene, t0, T["apply_1_eq"])
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in a1], lag_ratio=0.1), run_time=2.2)

    _wait_until(scene, t0, T["apply_2"])
    cap.set("ولو افترضنا إن d = v2 و h = e2", GOLD_LIGHT, run_time=0.7)

    _wait_until(scene, t0, T["apply_2_eq"])
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in a2], lag_ratio=0.1), run_time=2.2)

    _wait_until(scene, t0, T["apply_sub"])
    cap.set("عوّض بالصيغتين دول في صيغة cv من آخر المشهد اللي فات", GOLD_LIGHT, run_time=0.7)
    ch1 = mtc("c", r"\mathbf{v}", "=", "c", "(", "u", "+", "w", ")", "=", "c", "u", "+", "c", "w", size=36)
    ch2 = mtc("=", "c", "(", "v_1", r"\mathbf{e}_1", ")", "+", "c", "(", "v_2", r"\mathbf{e}_2", ")",
              "=", "(", "c", "v_1", ")", r"\mathbf{e}_1", "+", "(", "c", "v_2", ")", r"\mathbf{e}_2", size=36)
    _fit(ch1, 8.0)
    _fit(ch2, 8.4)
    ch1.move_to([-1.3, 0.25, 0])
    ch2.move_to([-1.3, -0.5, 0])
    _hud(scene, VGroup(ch1, ch2), z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.06) for p in ch1], lag_ratio=0.06), run_time=2.2)

    _wait_until(scene, t0, T["apply_comp"])
    cap.set("فهنقدر نضرب c في مركبات المتجه v (اللي هما v1 و v2)", GOLD_BRIGHT, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.06) for p in ch2], lag_ratio=0.05), run_time=2.6)

    _wait_until(scene, t0, T["apply_unlock"])
    cap.set("وبسبب الشرط ده.. أخيرًا ندخّل c ونضربه مباشرة في مركبات المتجه!", GOLD_BRIGHT, run_time=0.7)
    fin_box = _hud(scene, SurroundingRectangle(VGroup(*ch2[13:]), color=GOLD_BRIGHT, buff=0.12, corner_radius=0.1, stroke_width=2.6), z=100)
    unlock = _hud(scene, VGroup(check_icon(OKC, 1.4), _ar("c دخل جوه المركبات", 20, OKC, True)).arrange(LEFT, buff=0.2)
                  .move_to([-1.3, -1.25, 0]), z=100)
    scene.play(Create(fin_box), FadeIn(unlock, shift=UP * 0.08), run_time=1.2)
    scene.wait(3.9)
    scene.play(FadeOut(Group(card_g, a1, a2, ch1, ch2, fin_box, unlock)), run_time=0.8)

    # ==========================================================
    # ك) جسر + تنظيف مع نهاية الكلام (231.2 -> 235.0)
    # ==========================================================
    _wait_until(scene, t0, T["bridge"])
    cap.set("وجاهزين دلوقتي للشرط الرابع!", GOLD_BRIGHT,
            extra=[sb.prog.animate.set_value(3.0), sb.tagv.animate.set_value(1.0)], run_time=1.0)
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
        play_scene06(self)