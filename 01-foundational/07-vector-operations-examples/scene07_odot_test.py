import os
import re

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from common.mobjects.fabric3d import SwirlFabric, make_window
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C, ODOT_C,
    PlaneThread, glow_dot, pulse_ring, check_icon, cross_icon, warn_icon, lock_icon, tester_row,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, mt, LiveNumber,
    play_chapter_title,
)

# الحلقة 07 — الفصل 7: الاختبار الثاني — تغيير قانون الضرب!
#   الفضاء: ℝ² بالجمع العادي ، لكن الضرب القياسي المعدّل:  c ⊙ [x y] = [c²x c²y]
#   جهاز كشف القواعد (5 شروط للضرب): نجح في الإغلاق / الاستقلال عن البنية / المقياس / سكون الفضاء ...
#   وفشل في القدرة على التقسيم (25v ≠ 13v) و (-1)⊙v = v.

FAST = bool(os.environ.get("FAST"))

T = {
    "title_end": 3.6,    # نهاية عنوان الفصل وفتح النافذة
    "setup": 8.0,        # "هنرجع تاني لنفس فضاء المتجهات ثنائي الأبعاد"
    "plus_ok": 16.8,     # "أنا هخلي فضاء المتجهات يحقق شروط عملية الجمع"
    "define": 25.1,      # "لكن أنا المرة دي هغير حاجة واحدة بس.. قانون ضرب قياسي جديد"
    "formula": 40.3,     # "هربع الـ c الأول وبعدين أضربها في مركبات المتجه"
    "device": 58.0,      # "دلوقتي يلا نشوف هل التعريف الغريب ده هينجح"
    "t1": 68.9,          # "أولاً، شرط البقاء في نفس الفضاء.. الإغلاق الضربي"
    "t2": 86.1,          # "ثانياً، شرط الاستقلال عن البنية"
    "t3": 160.8,         # "خلينا دلوقتي نجرب شرط الاستقلال عن المقياس"
    "t3b": 186.4,        # "ولو ضربت في 6 على طول، هيديك 6² في v"
    "t3ok": 195.5,       # "أهو حتى شوف الاختبار ده هو كمان نجح"
    "t3s": 200.6,        # "طيب خلينا نجرب شرط سكون الفضاء"
    "t4": 223.8,         # "تخيل لحد دلوقتي 9 قواعد من أصل 10 نجحوا"
    "t4a": 256.8,        # "جرّب بقى تمط المتجه v بمقدار (2+3) دفعة واحدة = 25v"
    "t4b": 270.0,        # "لكن لو قسمتها على مرتين.. 4v + 9v = 13v"
    "t4x": 284.0,        # "طبعاً 25v مش بتساوي 13v"
    "minus": 289.3,      # "وفوق ده كله، جرّب تعكس المتجه وتضرب في -1"
    "verdict": 306.4,    # "وبكده قاعدة واحدة بس لما اتكسرت"
    "warp": 314.3,       # "وفيه حتت مرخية بطبيعتها بتمط النسيج"
    "end": 326.7,        # نهاية التسجيل (05:26.7)
}

S = 0.62                       # طول وحدة الإحداثيات
ZF = 1.0 / 9.0                 # خط شبكة كل 9 وحدات → 9 و18 و27 و36 على خطوط الشبكة
PHI, THETA = 10 * DEGREES, -90 * DEGREES
FC = np.array([5.18, 0.93, 0.0])    # الكاميرا بتبص يمين → نقطة الأصل تقع على الشمال
CARD_C = (3.2, -0.5)
CARD_W, CARD_H = 6.0, 6.0
ROW_X = CARD_C[0]
L_, R_ = "\u2066", "\u2069"
RY = (1.22, 0.30, -0.62, -1.54, -2.46)        # الصفوف الخمسة بترتيب CONDITIONS
VCOL = U_C

BM = lambda a, b: r"\begin{bmatrix}" + str(a) + r"\\" + str(b) + r"\end{bmatrix}"


def _tag(txt, color, size=24):
    m = _tex(txt, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


def _halo(m, w=5.0):
    m.set_stroke("#000000", w, background=True)
    return m


def _scr(scene, p):
    q = scene.camera.project_points(np.array([p], dtype=float))[0]
    return np.array([q[0], q[1], 0.0])


def _row_note(scene, row, slot, txt):
    """جملة صغيرة على شمال اسم الشرط (على نفس السطر) ، من غير ما توصل لعلامة الصح."""
    name = max(row.submobjects[1:], key=lambda m: m.get_center()[1])   # الاسم = أعلى عنصر جوه الصف
    slot_x = (slot.get_center() if hasattr(slot, "get_center") else np.array(slot))[0]
    gap = 0.10
    max_w = name.get_left()[0] - gap - (slot_x + 0.50)                 # 0.50 = مساحة علامة الصح
    note = _fit(_ar(txt, 13, GOLD_LIGHT, True), max_w)
    note.next_to(name, LEFT, buff=gap)
    _hud(scene, note, z=name.z_index)
    row.add(note)                                                      # بتظهر وتختفي مع الصف


def play_scene07(scene):
    scene.set_camera_orientation(phi=0, theta=THETA)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.0, x=-3.35, max_w=5.5, wrap=True)
    _set = cap.set

    def set_cap(txt, *a, **k):
        # المسافات جوه المعادلة تبقى غير قابلة للكسر، وإلا لف السطر يقطعها ويلخبط الاتجاه
        txt = re.sub("\u2066.*?\u2069", lambda m: m[0].replace(" ", "\u00a0"), txt)
        return _set(txt, *a, **k)

    cap.set = set_cap

    fab = SwirlFabric(center=(0.0, 0.0), nx=23, ny=9, nz=3, pitch=S, zs=[-3, -2, -1, 0], samples=18 if FAST else 30,
                      focus=0.5, spread=3.0, edge_w=10.0, edge_pow=2.5, center_dip=0.0)
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.9)
    fab.edge_k.set_value(2.2)
    win = _hud(scene, make_window(), z=50)

    XU = [S]
    YU = [S]      # طول وحدة x على النسيج (بيتغيّر لكل اختبار عشان الأرقام تقع على خطوط الشبكة من غير تصغير)

    def W(qx, qy):
        return (qx * XU[0], qy * YU[0])

    def P3(qx, qy, lift=0.0):
        return fab.point(*W(qx, qy), lift)

    def SC(qx, qy):
        return _scr(scene, P3(qx, qy))

    title = play_chapter_title(scene, "الفصل السابع", "الاختبار الثاني\nتغيير قانون الضرب!",
                               hold=1.4, k_in=0.5, t_in=0.8, t_out=0.9)

    def _pulse(mobs, color=GOLD_LIGHT, sf=1.18, run=0.9):
        scene.play(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run)

    # ---------- أدوات النسيج ----------
    def thread(tr, start_q, dir_q, color, width=5.0, gain=1.0, vis=1.0, z=12, **kw):
        sx, sy = W(*start_q)
        th = PlaneThread(fab, tr, (sx, sy), (dir_q[0] * XU[0], dir_q[1] * YU[0]), color, gain=gain, vis=vis, width=width, **kw)
        th.set_z_index(z)
        th.add_updater(lambda m: m.update_geometry())
        scene.add(th)
        return th

    def drops(getq, th, color, z=4):
        """خطين متقطّعين من راس الخيط على المحورين (على النسيج) ، شفافية 35% وبيتبعوا الخيط."""
        g = VGroup(DashedLine(ORIGIN, RIGHT, color=color), DashedLine(ORIGIN, RIGHT, color=color))

        def _dl(a, b):
            if np.linalg.norm(b - a) < 0.02:
                b = a + np.array([0.02, 0.0, 0.0])
            return DashedLine(a, b, dash_length=0.1, dashed_ratio=0.55, color=color, stroke_width=2.8)

        def upd(m):
            qx, qy = getq()
            tip = SC(qx, qy)
            m[0].become(_dl(SC(qx, 0.0), tip))
            m[1].become(_dl(SC(0.0, qy), tip))
            m.set_opacity(0.35 * float(th.vis.get_value()) * th.gain)

        g.add_updater(upd)
        g.update()
        _hud(scene, g, z=z)
        scene.add(g)
        return g

    def make_axes(x_max=7.2, y_max=6.5):
        ax = VMobject()
        ay = VMobject()
        key = [None]

        def build(_m=None):
            kk = round(float(fab.zm.get_value()) * XU[0] / S, 4)
            ky = round(YU[0] / S, 4)
            if (kk, ky) == key[0]:
                return
            key[0] = (kk, ky)
            ys = np.linspace(-1.2, y_max, 40) * S / YU[0]
            xs = np.linspace(-1.6, x_max, 90) * S / max(kk * S, 1e-3)
            ax.set_points_as_corners(np.array([P3(x, 0.0, 0.02) for x in xs]))
            ay.set_points_as_corners(np.array([P3(0.0, y, 0.02) for y in ys]))
            for a in (ax, ay):
                a.set_fill(opacity=0)
                a.set_stroke(IVORY_WHITE, 2.4, 0.75)

        g = VGroup(ax, ay)
        g.set_z_index(8)
        g.add_updater(build)
        build()
        return g

    def tick_labels(xs, ys, size=24):
        labs = VGroup()
        for n in xs:
            lb = _halo(_tex(str(n), size, "#6FA8FF" if n else VCOL))
            p = SC(n, 0.0)
            lb.move_to([p[0] - (0.17 if n == 0 else 0.0), p[1] - 0.25, 0])
            labs.add(lb)
        for n in ys:
            lb = _halo(_tex(str(n), size, "#E58BBF"))
            p = SC(0.0, n)
            lb.move_to([p[0] - 0.24, p[1], 0])
            labs.add(lb)
        return labs

    card = _card(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                 title="فضاء ℝ² — لكن بضرب معدّل", title_font_size=20)

    _wait_until(scene, t0, T["title_end"])
    scene.camera.frame_center = FC
    scene.set_camera_orientation(phi=48 * DEGREES, theta=-100 * DEGREES)
    scene.add(fab, win)
    scene.bring_to_front(title)
    scene.wait(0.1)
    fab._rebuild()
    scene.move_camera(
        phi=PHI, theta=THETA,
        added_anims=[win.k.animate.set_value(1.0), fab.edge_k.animate.set_value(1.0),
                     card.animate_shell(run_time=1.2, show_reflection=False)],
        run_time=2.6,
    )
    axes = make_axes()
    scene.add(axes)
    labs1 = _hud(scene, tick_labels(range(0, 7), range(1, 6)), z=100)
    scene.play(FadeIn(axes), FadeIn(labs1), run_time=0.8)

    # ==========================================================
    # التعريف
    # ==========================================================
    _wait_until(scene, t0, T["setup"])
    cap.set("نرجع لفضاء ℝ² كله — بنقطة الأصل وبالجمع العادي", GOLD_LIGHT)
    kn = ValueTracker(0.04)    # ضرب عادي (مرجع) — بيطلع تدريجي
    ko = ValueTracker(1.0)     # ضرب ⊙ (= c²)
    a_v = thread(kn, (0, 0), (1, 1), VCOL, width=5.0, z=12)
    d_v = drops(lambda: (kn.get_value(), kn.get_value()), a_v, VCOL)
    t_v = _hud(scene, _tag("v=(1,1)", VCOL, 24).move_to(SC(1, 1) + RIGHT * 0.78 + DOWN * 0.08), z=7)
    set_chip = _hud(scene, _boxed(mt(r"\mathbb{R}^2", "=", r"\{", BM("x", "y"), r"\}", size=34,
                                     colors={0: BASE_C}), BASE_C, 0.26, 0.09).move_to([ROW_X, 0.95, 0]), z=110)
    scene.play(kn.animate.set_value(1.0), FadeIn(set_chip, shift=UP * 0.1), run_time=2.2, rate_func=smooth)
    scene.play(FadeIn(t_v), run_time=0.5)

    _wait_until(scene, t0, T["plus_ok"])
    plus = _hud(scene, _boxed(mt(r"\mathbf{u}", "+", r"\mathbf{w}", r"\;\checkmark", size=34,
                                 colors={0: U_C, 2: W_C, 3: TEAL}), TEAL, 0.26, 0.1)
                .move_to([ROW_X, -0.33, 0]), z=110)
    cap.set("الجمع بيشتغل سليم 100%", TEAL, extra=[FadeIn(plus, shift=UP * 0.1)])

    _wait_until(scene, t0, T["define"])
    cap.set("لكن هغيّر حاجة واحدة بس: هخترع قانون ضرب قياسي جديد", ODOT_C)

    _wait_until(scene, t0, T["formula"])
    d = _hud(scene, _boxed(mt("c", r"\,", BM("x", "y"), "=", BM("c^2x", "c^2y"), size=34,
                              colors={0: SCALE_C, 1: ODOT_C, 4: ODOT_C}), ODOT_C, 0.26, 0.09)
             .move_to([ROW_X, -1.6, 0]), z=110)
    scene.play(FadeIn(d, scale=0.92), run_time=1.0)
    cap.set("لما أضرب في c: بربّع الـ c الأول وبعدين أضربها في المركبات", ODOT_C)
    _wait_until(scene, t0, 50.8)   # "تساوي c² x و c² y"
    _pulse([d[1][0], d[1][4]], ODOT_C, 1.25, run=0.9)
    _wait_until(scene, t0, T["device"])

    # ---------- جهاز الاختبار ----------
    SPECS = (
        ("الحفاظ على الهوية", r"c\mathbf{v}\in V"),
        ("الاستقلال عن البنية", r"c(\mathbf{u}+\mathbf{w})=c\mathbf{u}+c\mathbf{w}"),
        ("الاستقلال عن المقياس", r"c(d\mathbf{h})=(cd)\mathbf{h}"),
        ("سكون الفضاء", r"1\mathbf{v}=\mathbf{v}"),
        ("القدرة على التقسيم", r"(c+d)\mathbf{v}=c\mathbf{v}+d\mathbf{v}"),
    )
    rows, slots = [], []
    for (name, fm), y in zip(SPECS, RY):
        g, sl = tester_row(scene, name, fm, ROW_X, y, w=5.4, h=0.82, name_size=18, formula_size=20, fit_w=3.3)
        rows.append(g)
        slots.append(sl)
    _row_note(scene, rows[0], slots[0], "(البقاء في نفس الفضاء)")
    icons = [None] * 5
    cap.set("نشوف هل التعريف الغريب ده ينجح في اختبار قواعد الضرب؟", GOLD_BRIGHT,
            extra=[FadeOut(VGroup(d, plus, set_chip))])
    scene.play(LaggedStart(*[FadeIn(r, shift=LEFT * 0.2) for r in rows], lag_ratio=0.18), run_time=1.5)

    def mark(i, ok, extra=()):
        ic = _hud(scene, (check_icon(TEAL, 1.9) if ok else cross_icon(ERR_RED, 1.9, 6.0)).move_to(slots[i]), z=125)
        scene.play(FadeIn(ic, scale=1.4), rows[i][0].animate.set_stroke(TEAL if ok else ERR_RED, 2.4), *extra,
                   run_time=0.6)
        icons[i] = ic

    def focus(i):
        return rows[i][0].animate.set_stroke(GOLD_BRIGHT, 2.4)

    # ---------- 1) الإغلاق ----------
    _wait_until(scene, t0, T["t1"])
    cap.set("أولًا الإغلاق: نضرب v في 2", GOLD_LIGHT, extra=[focus(0)])
    a_o = thread(ko, (0, 0), (1, 1), ODOT_C, width=6.0, vis=0.0, z=14)
    d_o = drops(lambda: (ko.get_value(), ko.get_value()), a_o, ODOT_C, z=7)
    two = ValueTracker(2.0)
    a_n = thread(two, (0, 0), (1, 1), W_C, width=3.0, gain=0.6, vis=0.0, z=10)
    n_tag = _hud(scene, _fit(_ar("2v ضرب عادي", 20, W_C, True), 1.6).move_to(SC(3.6, 1.5)), z=7)
    scene.play(a_n.vis.animate.set_value(1.0), FadeIn(n_tag), run_time=0.7)
    scene.play(a_o.vis.animate.set_value(1.0), a_v.vis.animate.set_value(0.35), run_time=0.4)
    scene.play(ko.animate.set_value(4.0), run_time=1.6, rate_func=smooth)
    t_o = _hud(scene, _tag(r"2\mathbf{v}=(4,4)", ODOT_C, 26).move_to(SC(4, 4) + RIGHT * 1.12 + UP * 0.05), z=9)
    d44 = _hud(scene, glow_dot(SC(4, 4), ODOT_C), z=12)
    scene.play(FadeIn(t_o), FadeIn(d44), run_time=0.5)

    _wait_until(scene, t0, 77.3)   # "الناتج لسه متجه في الفضاء ثنائي الأبعاد"
    cap.set("الناتج لسه زوج مرتب في ℝ² — عدّى", TEAL)
    mark(0, True)

    # ---------- 2) الاستقلال عن البنية (86.1s → 159.4s) ----------
    _wait_until(scene, t0, T["t2"])
    cap.set("ثانيًا الاستقلال عن البنية: %su = (1, 2)%s و %sw = (3, 1)%s و %sc = 2%s" % (L_, R_, L_, R_, L_, R_), GOLD_LIGHT, extra=[
        focus(1), FadeOut(VGroup(t_o, d44, n_tag, labs1, t_v)),
        a_o.vis.animate.set_value(0.0), a_n.vis.animate.set_value(0.0), a_v.vis.animate.set_value(0.0)])
    XU[0] = YU[0] = S / 2          # خط شبكة كل وحدتين: 4 و8 و12 و16 على الخطوط
    labs_s = _hud(scene, tick_labels((0, 4, 8, 12, 16), (4, 8, 12)), z=100)
    scene.play(FadeIn(labs_s), run_time=0.5)
    K_u, K_w, K_s, K_a, K_b = (ValueTracker(0.05) for _ in range(5))
    th_u = thread(K_u, (0, 0), (1, 2), TEAL, width=5.5, z=12, vis=0.0)
    th_w = thread(K_w, (1, 2), (3, 1), COPPER_TERRA, width=5.5, z=12, vis=0.0)
    th_s = thread(K_s, (0, 0), (4, 3), GOLD_LIGHT, width=6.0, z=13, vis=0.0)
    tg_u = _hud(scene, _tag(r"\mathbf{u}=(1,2)", TEAL, 24), z=9)
    tg_u.move_to(SC(0, 2) + LEFT * 0.9).align_to(SC(0, 2) + LEFT * 0.34, RIGHT)
    tg_w = _hud(scene, _tag(r"\mathbf{w}=(3,1)", COPPER_TERRA, 24).move_to(SC(3.0, 2.7) + UP * 0.34), z=9)

    _wait_until(scene, t0, 102.3)  # "خلينا نفترض المتجه u بيساوي (1 و 2)"
    th_u.vis.set_value(1.0)
    scene.play(K_u.animate.set_value(1.0), run_time=0.9, rate_func=smooth)
    scene.play(FadeIn(tg_u), run_time=0.35)

    _wait_until(scene, t0, 106.6)  # "والمتجه w بيساوي (3 و 1)"
    th_w.vis.set_value(1.0)
    scene.play(K_w.animate.set_value(1.0), run_time=1.0, rate_func=smooth)
    scene.play(FadeIn(tg_w), run_time=0.4)

    _wait_until(scene, t0, 114.9)  # "لو جمعناهم الأول هيدونا (4 و 3)"
    th_s.vis.set_value(1.0)
    scene.play(K_s.animate.set_value(1.0), th_u.vis.animate.set_value(0.4), th_w.vis.animate.set_value(0.4),
               run_time=1.0, rate_func=smooth)
    tg_s = _hud(scene, _tag(r"\mathbf{u}+\mathbf{w}=(4,3)", GOLD_LIGHT, 24).move_to(SC(4, 3) + RIGHT * 1.0 + DOWN * 0.05), z=9)
    cap.set("لو جمعناهم الأول: %s(4, 3)%s.. وبعدين نضرب في 2: %s2² × (4, 3) = (16, 12)%s" % (L_, R_, L_, R_), GOLD_LIGHT,
            extra=[FadeIn(tg_s)])

    _wait_until(scene, t0, 121.3)  # "في 2.. 2² بـ 4.. هتطلع (16 و 12)"
    scene.play(K_s.animate.set_value(4.0), FadeOut(tg_s), th_u.vis.animate.set_value(0.0), th_w.vis.animate.set_value(0.0),
               FadeOut(VGroup(tg_u, tg_w)), run_time=1.8, rate_func=smooth)
    tg_res = _hud(scene, _tag(r"2(\mathbf{u}+\mathbf{w})=(16,12)", GOLD_BRIGHT, 24), z=9)
    tg_res.move_to(SC(16, 12)).align_to(SC(16, 12) + LEFT * 0.12, RIGHT).shift(UP * 0.34)
    d_res = _hud(scene, glow_dot(SC(16, 12), GOLD_BRIGHT), z=12)
    scene.play(FadeIn(tg_res), FadeIn(d_res), run_time=0.5)
    _wait_until(scene, t0, 128.3)  # "هتطلع (16 و 12)"
    _pulse([th_s, tg_res], GOLD_BRIGHT, 1.12, run=0.8)

    _wait_until(scene, t0, 132.4)  # "طيب خلينا نضرب كل متجه لوحده الأول"
    th_a = thread(K_a, (0, 0), (1, 2), TEAL, width=6.0, z=14, vis=0.0)
    cap.set("ولو ضربنا كل متجه لوحده الأول: %s2² × u = (4, 8)%s و %s2² × w = (12, 4)%s" % (L_, R_, L_, R_), TEAL,
            extra=[th_s.vis.animate.set_value(0.35)])

    _wait_until(scene, t0, 137.8)  # "عندك 4 في (1 و 2) تدينا (4 و 8)"
    th_a.vis.set_value(1.0)
    scene.play(K_a.animate.set_value(4.0), run_time=1.3, rate_func=smooth)
    tg_a = _hud(scene, _tag(r"2\mathbf{u}=(4,8)", TEAL, 24), z=9)
    tg_a.move_to(SC(4, 8) + UP * 0.34).align_to(SC(0, 8) + RIGHT * 0.12, LEFT)
    scene.play(FadeIn(tg_a), run_time=0.35)

    _wait_until(scene, t0, 142.6)  # "و 4 في (3 و 1) تدينا (12 و 4)"
    th_b = thread(K_b, (4, 8), (3, 1), COPPER_TERRA, width=6.0, z=14)
    scene.play(K_b.animate.set_value(4.0), run_time=1.5, rate_func=smooth)
    tg_b = _hud(scene, _tag(r"2\mathbf{w}=(12,4)", COPPER_TERRA, 24).move_to(SC(10, 10) + UP * 0.34), z=9)
    scene.play(FadeIn(tg_b), run_time=0.4)

    _wait_until(scene, t0, 148.3)  # "لما نجمعهم على بعض هيطلع لنا برضو (16 و 12)"
    pulse_ring(scene, SC(16, 12), TEAL, r=0.9, run_time=0.8)
    cap.set("اجمعهم: برضو %s(16, 12)%s.. الاستقلال عن البنية نجح!" % (L_, R_), TEAL)
    _wait_until(scene, t0, 153.6)  # "يعني شرط الاستقلال عن البنية نجح وعدّى"
    mark(1, True)
    _wait_until(scene, t0, 158.8)
    scene.play(FadeOut(VGroup(labs_s, tg_a, tg_b, tg_res, d_res)),
               *[t.vis.animate.set_value(0.0) for t in (th_s, th_a, th_b)], run_time=0.8)
    for th_ in (th_u, th_w, th_s, th_a, th_b):
        th_.clear_updaters()
        scene.remove(th_)
    YU[0] = S

    # ---------- 3) الاستقلال عن المقياس (160.8s → 199.3s) ----------
    _wait_until(scene, t0, T["t3"])
    cap.set("ثالثًا الاستقلال عن المقياس: نضرب في 2 وبعدين في 3", GOLD_LIGHT, extra=[focus(2)])
    XU[0] = S * ZF          # خط شبكة كل 9 وحدات: 9 و18 و27 و36 بالظبط على الخطوط
    labs3 = _hud(scene, tick_labels((0, 9, 18, 27, 36), ()), z=100)
    scene.play(FadeIn(labs3), run_time=0.5)
    ruler_lab = _hud(scene, _fit(_ar("الطول بوحدة v", 18, STONE_AXIS, True), 2.0)
                     .move_to(SC(18, 0) + np.array([0.0, -0.78, 0])), z=100)
    scene.play(FadeIn(ruler_lab), run_time=0.4)
    RA, RB, RC_ = 5, 3, 1          # صفوف الخيوط (إحداثي y)

    def tg(x, row, dx=0.0, dy=0.0):
        p = SC(x, row)
        return np.array([p[0] + dx, p[1] + dy, 0.0])

    L_a, L_b, L_c = ValueTracker(0.05), ValueTracker(0.05), ValueTracker(0.05)
    l_a = _hud(scene, mt("3", r"\,", r"\mathbf{v}", size=28, colors={0: SCALE_C, 1: ODOT_C, 2: U_C})
               .move_to(tg(0, RA, 0, -0.32)).align_to(tg(0, RA) + RIGHT * 0.3, LEFT), z=9)
    b_a = thread(L_a, (0, RA), (1, 0), ODOT_C, width=5.5, vis=0.0)

    _wait_until(scene, t0, 171.8)  # "وليكن v مثلاً في 2 وبعدين في 3"
    b_a.vis.set_value(1.0)
    scene.play(L_a.animate.set_value(9.0), FadeIn(l_a), run_time=1.1, rate_func=smooth)
    t_a = _hud(scene, _tex(r"9\mathbf{v}", 26, ODOT_C).move_to(tg(9, RA, 0.0, 0.34)), z=9)
    scene.play(FadeIn(t_a), run_time=0.4)

    _wait_until(scene, t0, 178.3)  # "2 تربيع في 3 تربيع في v يعني بيساوي 36v"
    l_b = _hud(scene, mt("2", r"\,", "(", "3", r"\,", r"\mathbf{v}", ")", size=28,
                         colors={0: SCALE_C, 1: ODOT_C, 3: SCALE_C, 4: ODOT_C, 5: U_C})
               .move_to(tg(0, RB, 0, -0.34)).align_to(tg(0, RB) + RIGHT * 0.3, LEFT), z=9)
    b_b = thread(L_b, (0, RB), (1, 0), GOLD_BRIGHT, width=6.0, vis=0.0)
    b_b.vis.set_value(1.0)
    scene.play(L_b.animate.set_value(36.0), FadeIn(l_b), run_time=1.6, rate_func=smooth)
    t_b = _hud(scene, _tex(r"(2^2\times 3^2)\mathbf{v}=36\mathbf{v}", 26, GOLD_BRIGHT)
               .move_to(tg(36, RB, 0, 0.34)).align_to(tg(36, RB) + RIGHT * 0.08, RIGHT), z=9)
    scene.play(FadeIn(t_b), run_time=0.5)

    _wait_until(scene, t0, T["t3b"])   # "ولو ضربت في 6 على طول"
    l_c = _hud(scene, mt("6", r"\,", r"\mathbf{v}", size=28, colors={0: SCALE_C, 1: ODOT_C, 2: U_C})
               .move_to(tg(0, RC_, 0, -0.32)).align_to(tg(0, RC_) + RIGHT * 0.3, LEFT), z=9)
    b_c = thread(L_c, (0, RC_), (1, 0), TEAL, width=6.0, vis=0.0)
    b_c.vis.set_value(1.0)
    scene.play(L_c.animate.set_value(36.0), FadeIn(l_c), run_time=1.6, rate_func=smooth)
    t_c = _hud(scene, _tex(r"6^2\mathbf{v}=36\mathbf{v}", 26, TEAL).move_to(tg(36, RC_, 0, -0.36)).align_to(tg(36, RC_) + RIGHT * 0.08, RIGHT), z=9)
    scene.play(FadeIn(t_c), run_time=0.4)
    cap.set("لو ضربنا في 6 على طول: نحصل على %s36v%s برضو" % (L_, R_), TEAL)

    _wait_until(scene, t0, T["t3ok"])  # "أهو حتى شوف الاختبار ده هو كمان نجح"
    guide = _hud(scene, DashedLine(tg(36, RB, 0, -0.08), tg(36, RC_, 0, 0.08), color=TEAL, stroke_width=2.6,
                                   dash_length=0.1), z=10)
    scene.play(Create(guide), run_time=0.6)
    pulse_ring(scene, (tg(36, RB) + tg(36, RC_)) / 2, TEAL, r=0.9, run_time=0.8)
    cap.set("نفس النقطة بالظبط — الاختبار ده كمان نجح!", TEAL)
    mark(2, True)
    scene.play(FadeOut(VGroup(l_a, t_a, l_b, t_b, l_c, t_c, guide, labs3, ruler_lab)),
               L_a.animate.set_value(0.05), L_b.animate.set_value(0.05), L_c.animate.set_value(0.05),
               run_time=0.8)
    for th_ in (b_a, b_b, b_c):
        th_.clear_updaters()
        scene.remove(th_)
    XU[0] = S

    # ---------- 4) سكون الفضاء (200.6s → 221.9s) ----------
    _wait_until(scene, t0, T["t3s"])
    cc = ValueTracker(2.0)
    ko.add_updater(lambda m: m.set_value(cc.get_value() ** 2))
    scene.add(ko)
    c_lab = _hud(scene, _fit(_ar("c =", 26, SCALE_C, True), 0.8).move_to([-3.45, 2.6, 0]), z=60)
    c_num = _hud(scene, LiveNumber(lambda: cc.get_value(), size=34, color=SCALE_C, decimals=2, int_slots=1, trim=True,
                                   origin=(-3.0, 2.51)), z=60)
    scene.add(c_num)
    cap.set("رابعًا سكون الفضاء: لو ضربنا v في 1.. واحد تربيع بيساوي 1", GOLD_LIGHT)
    scene.play(FadeIn(VGroup(labs1, t_v, c_lab)), c_num.vis.animate.set_value(1.0), a_v.vis.animate.set_value(0.35),
               a_o.vis.animate.set_value(1.0), focus(3), run_time=0.9)

    _wait_until(scene, t0, 211.1)  # "لو ضربنا في 1.. فعندك 1² بـ 1"
    scene.play(cc.animate.set_value(1.0), run_time=2.0, rate_func=smooth)
    pulse_ring(scene, SC(1, 1), TEAL, r=0.9, run_time=0.8)

    _wait_until(scene, t0, 218.2)  # "وبكده الشرط ده نجح هو كمان في الاختبار"
    cap.set("v فضل زي ما هو! عدّى برضو", TEAL)
    mark(3, True)

    # ---------- 5) القدرة على التقسيم (223.8s → 305.4s) ----------
    _wait_until(scene, t0, T["t4"])
    ko.clear_updaters()
    cap.set("يعني لحد دلوقتي 9 قواعد من أصل 10 نجحوا!", TEAL, extra=[
        FadeOut(VGroup(labs1, t_v, c_lab)), c_num.vis.animate.set_value(0.0),
        a_v.vis.animate.set_value(0.0), a_o.vis.animate.set_value(0.0)])

    _wait_until(scene, t0, 233.8)  # "بص معايا كده على آخر شرط معانا، وهو شرط القدرة على التقسيم"
    cap.set("طب فين المشكلة؟ آخر شرط: القدرة على التقسيم", GOLD_BRIGHT, extra=[focus(4)])
    _wait_until(scene, t0, T["t4a"])

    ZF4 = 1.0 / 5.0
    XU[0] = S * ZF4
    labs4 = _hud(scene, tick_labels((0, 5, 10, 15, 20, 25), ()), z=100)
    scene.play(FadeIn(labs4), run_time=0.4)
    R1, R2 = 3, 5      # الصح (25v) تحت ، والغلط (4v + 9v = 13v) فوق
    M1, M2, M3 = ValueTracker(0.05), ValueTracker(0.05), ValueTracker(0.05)
    l1 = _hud(scene, mt("(", "2", "+", "3", ")", r"\,", r"\mathbf{v}", size=28,
                        colors={1: SCALE_C, 3: SCALE_C, 5: ODOT_C, 6: U_C}).move_to(tg(0, R1, 0, -0.34)).align_to(tg(0, R1) + RIGHT * 0.3, LEFT), z=9)
    bar1 = thread(M1, (0, R1), (1, 0), GOLD_BRIGHT, width=6.5)
    scene.play(M1.animate.set_value(25.0), FadeIn(l1), run_time=1.8, rate_func=smooth)
    t1 = _hud(scene, _tex(r"5^2\mathbf{v}=25\mathbf{v}", 28, GOLD_BRIGHT).move_to(tg(25, R1, 0, -0.38)).align_to(tg(25, R1) + RIGHT * 0.08, RIGHT), z=9)
    scene.play(FadeIn(t1), run_time=0.5)
    cap.set("نضرب v في مجموع 2 و 3 دفعة واحدة.. فيطلع %s25v%s" % (L_, R_), GOLD_BRIGHT)

    _wait_until(scene, t0, T["t4b"])   # "لكن لو قسمتها على مرتين.. 2v + 3v"
    l2 = _hud(scene, mt("2", r"\,", r"\mathbf{v}", "+", "3", r"\,", r"\mathbf{v}", size=28,
                        colors={0: SCALE_C, 1: ODOT_C, 2: U_C, 4: SCALE_C, 5: ODOT_C, 6: U_C})
              .move_to(tg(0, R2, 0, 0.32)).align_to(tg(0, R2) + RIGHT * 0.3, LEFT), z=9)
    bar2a = thread(M2, (0, R2), (1, 0), COPPER_TERRA, width=6.0)
    scene.play(M2.animate.set_value(4.0), FadeIn(l2), run_time=1.0, rate_func=smooth)
    t2a = _hud(scene, _tex(r"4\mathbf{v}", 24, COPPER_TERRA).move_to(tg(2, R2, 0.0, -0.34)), z=9)
    bar2b = thread(M3, (4, R2), (1, 0), TEAL, width=6.0)
    scene.play(FadeIn(t2a), M3.animate.set_value(9.0), run_time=1.3, rate_func=smooth)
    t2b = _hud(scene, _tex(r"9\mathbf{v}", 24, TEAL).move_to(tg(8.5, R2, 0.0, -0.34)), z=9)
    scene.play(FadeIn(t2b), run_time=0.4)

    _wait_until(scene, t0, 279.3)  # "يعني الناتج هيكون 13v"
    t13 = _hud(scene, _tex(r"13\mathbf{v}", 28, IVORY_WHITE).move_to(tg(13, R2, 0.55, 0.4)), z=9)
    d13 = _hud(scene, glow_dot(tg(13, R2), IVORY_WHITE), z=12)
    scene.play(FadeIn(t13), FadeIn(d13), run_time=0.5)
    cap.set("ولو قسمناها على نسختين: %s4v%s و %s9v%s.. مجموعهم %s13v%s" % (L_, R_, L_, R_, L_, R_), IVORY_WHITE)

    _wait_until(scene, t0, T["t4x"])   # "طبعاً 25v مش بتساوي 13v"
    gap_line = _hud(scene, DashedLine(tg(13, R2), tg(25, R2), color=ERR_RED, stroke_width=3.4, dash_length=0.12), z=10)
    drop = _hud(scene, DashedLine(tg(25, R2, 0, -0.12), tg(25, R1, 0, 0.12), color=ERR_RED, stroke_width=3.0,
                                  dash_length=0.1), z=10)
    neq = _hud(scene, _boxed(mt("25", r"\mathbf{v}", r"\neq", "13", r"\mathbf{v}", size=26,
                                colors={2: ERR_RED}), ERR_RED, 0.26, 0.1)
               .move_to((tg(13, R2) + tg(25, R2)) / 2 + np.array([-0.17, -0.62, 0.0])), z=20)
    scene.play(Create(drop), Create(gap_line), run_time=0.9)
    scene.play(FadeIn(neq, scale=0.9), run_time=0.7)
    mark(4, False, extra=(Indicate(neq, color=ERR_RED, scale_factor=1.08),))
    pulse_ring(scene, tg(25, R2), ERR_RED, r=1.0, run_time=0.8)
    cap.set("%s25v%s مش بتساوي %s13v%s أبدًا!" % (L_, R_, L_, R_), ERR_RED)
    fab.set_zone(13 * XU[0], 25 * XU[0], 4.0 * S, 1.6 * S, ERR_RED, ERR_RED, ramp=0.5)
    scene.play(fab.taut.animate.set_value(1.0), run_time=0.8)

    # ---------- (−1) ⊙ v (289.3s → 305.4s) ----------
    _wait_until(scene, t0, T["minus"])
    cap.set("وجرّب تعكس المتجه وتضربه في ناقص 1.. ناقص 1 تربيع بيساوي موجب 1", ODOT_C, extra=[
        FadeOut(VGroup(labs4, l1, t1, l2, t2a, t2b, t13, d13, gap_line, drop, neq)),
        fab.taut.animate.set_value(0.0),
        M1.animate.set_value(0.05), M2.animate.set_value(0.05), M3.animate.set_value(0.05)])
    for th_ in (bar1, bar2a, bar2b):
        th_.clear_updaters()
        scene.remove(th_)
    XU[0] = S
    labs5 = _hud(scene, tick_labels(range(-1, 7), range(1, 6)), z=100)
    scene.play(FadeIn(labs5), run_time=0.5)
    cm = ValueTracker(1.0)
    k1o, kneg, one = ValueTracker(1.0), ValueTracker(1.0), ValueTracker(1.0)
    k1o.add_updater(lambda m: m.set_value(cm.get_value() ** 2))
    kneg.add_updater(lambda m: m.set_value(cm.get_value()))
    scene.add(k1o, kneg)
    a_neg = thread(kneg, (0, 0), (1, 1), W_C, width=3.0, gain=0.55, vis=1.0, z=10)
    a_m0 = thread(one, (0, 0), (1, 1), VCOL, width=3.0, gain=0.5, vis=1.0, z=9)
    a_m = thread(k1o, (0, 0), (1, 1), ODOT_C, width=6.0, vis=0.0, z=14)
    d_m = drops(lambda: (k1o.get_value(), k1o.get_value()), a_m, ODOT_C, z=7)
    scene.play(a_m.vis.animate.set_value(1.0), run_time=0.7)
    lab_n = _hud(scene, _fit(_ar("ضرب عادي", 20, W_C, True), 1.6).move_to(SC(-1, -1) + RIGHT * 1.0 + DOWN * 0.2), z=7)
    lab_m = _hud(scene, _boxed(_tex(r"(-1)\mathbf{v}=\mathbf{v}", 30, "#EADCFF"), ODOT_C, 0.2, 0.09).move_to(SC(1, 1) + RIGHT * 1.45 + UP * 0.02), z=30)
    scene.play(cm.animate.set_value(-1.0), FadeIn(lab_n), FadeIn(lab_m), run_time=2.6, rate_func=smooth)
    k1o.clear_updaters()
    kneg.clear_updaters()

    _wait_until(scene, t0, 298.4)  # "يعني المتجه اتكلبش في اتجاه واحد ومش قادر يغيّر اتجاهه"
    cap.set("المتجه اتكلبش ومش قادر يرجع لورا — بيفضل في مكانه!", ODOT_C)
    _pulse([lab_m], ODOT_C, 1.15, run=0.9)

    # ---------- الحكم (306.4s → 322.8s) ----------
    _wait_until(scene, t0, T["verdict"])
    verdict = _hud(scene, _boxed(_fit(_ar("قاعدة اتكسرت = مش فضاء متجهات", 26, ERR_RED, True), 3.7),
                                 ERR_RED, 0.2, 0.06).move_to([ROW_X + 0.4, -3.22, 0]), z=110)
    lk = _hud(scene, lock_icon(ERR_RED, 0.8).next_to(verdict, LEFT, buff=0.12), z=112)
    cap.set("قاعدة واحدة بس اتكسرت — القدرة على التقسيم — فضحت إن النسيج مش متجانس", ERR_RED,
            extra=[FadeIn(verdict, scale=0.92), FadeIn(lk), FadeOut(lab_m)])
    _wait_until(scene, t0, T["warp"])

    fab.set_zone(-2.0, 12.0, 1.5, 4.5, ERR_RED, ERR_RED, ramp=1.5)
    scene.play(FadeOut(VGroup(a_neg, a_m, a_m0, d_m, lab_n, labs5)), run_time=0.6)
    cap.set("فيه حتت مرخية بتمط النسيج.. فمش فضاء متجهات حقيقي", ERR_RED)
    scene.play(fab.taut.animate.set_value(1.0), run_time=2.2, rate_func=smooth)

    # ---------- النسيج بيتنفّس: انبثاق/انكماش لحد 322.8s ----------
    for zm_, lat_, rt_ in ((2.5, 1.2, 1.8), (0.5, -0.8, 1.8), (1.0, 0.0, 1.4)):
        scene.play(fab.zm.animate.set_value(zm_), fab.lat.animate.set_value(lat_), run_time=rt_, rate_func=smooth)

    # ---------- إقفال (جوه الـ 3.2 ثانية صمت الأخيرة) ----------
    _wait_until(scene, t0, T["end"] - 3.0)
    gone = VGroup(card, *rows, *icons, verdict, lk, title)
    cap.clear(extra=[FadeOut(gone), fab.taut.animate.set_value(0.0)], run_time=1.0)
    scene.remove(*gone.get_family())
    scene.play(win.k.animate.set_value(0.0), fab.fo.animate.set_value(0.0), run_time=1.2, rate_func=smooth)
    axes.clear_updaters()
    fab.clear_updaters()
    win.clear_updaters()
    for th_ in (a_v, a_o, a_n, d_v, d_o):
        th_.clear_updaters()
    scene.remove(fab, win, axes, a_v, a_o, a_n, d_v, d_o)
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene07(self)