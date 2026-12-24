import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from common.mobjects.coordinate_systems import MachAxes3D
from common.mobjects.helicopter import make_helicopter
from common.mobjects.time_slider import MachTimeSlider
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C,
    glow_dot, pulse_ring,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, _panel, mt,
    play_chapter_title,
)

# الحلقة 07 — الفصل 4: المثال الثاني — كسر حاجز الرسم (متجهات في 4 أبعاد)
#   شمال: نفس هليكوبتر الحلقة 3 و4 مع المحاور الثلاثة وشريط الزمن ، يمين: كارت الحساب.
#   u = 3e1+4e2+5e3+10e4   w = -1e1+2e2+1e3+5e4   ← 2u+w = 5e1+10e2+11e3+25e4
#   الهليكوبتر بتكرر u مرتين وبعدين تعمل w؛ الزمن (e4) على الشريط: 10 + 10 + 5 = 25.

T = {
    "title_end": 3.5,    # نهاية عنوان الفصل وبداية ظهور المشهد 3D والكارت
    "u_def": 30.2,       # "أول مسار هنعبر عنه بالمتجه u"
    "u_fly": 34.2,       # "وبيساوي 3e1+4e2+5e3+10e4" (الطيارة تطير على u)
    "v_def": 43.7,       # "والمسار التاني هنعبر عنه بالمتجه w"
    "v_ask": 60.2,       # "دلوقتي عايزين نحسب 2u + w"
    "cant": 74.7,        # "في الحالة دي إحنا مخنا عاجز إنه يرسم سهم في 4 أبعاد"
    "slider": 84.5,      # "ما ترسم الزمن بخط منفصل.. وعبرتلك بسلايدر"
    "dim": 117.0,        # "إن الزمن نفسه مش موجود على الخط.. ده بُعد كامل"
    "rules": 131.3,      # "عشان كده القواعد العشرة بتمكننا إننا نشتغل جبرياً"
    "calc1": 143.7,      # "وأول خطوة.. هنضرب الرقم القياسي 2 في كل مركبة من u"
    "calc2": 160.2,      # "تاني خطوة بنجمع مركبات كل متجه أساس مع بعضها"
    "res": 191.8,        # "فالنتيجة هتكون 20+5=25 e4" (النتيجة الكاملة)
    "ai": 199.2,         # "نفس اللي بيحصل في نماذج الذكاء الاصطناعي"
    "end": 214.2,        # نهاية التسجيل (03:34.2)
}

N = 12
CAM = dict(phi=66 * DEGREES, theta=-30 * DEGREES, gamma=0, focal_distance=1000)
REGION = (-6.45, -0.45, -1.1, 2.6)
FIT_POINTS = np.array([
    [0, 0, 0], [13, 0, 0], [0, 13, 0], [0, 0, 13], [13, 13, 0],
    [5, 10, 11], [6, 8, 10], [3, 4, 5],
], dtype=float)

CARD_C = (3.3, -0.1)
CARD_W, CARD_H = 6.3, 5.5
ROW_X = CARD_C[0]
E = [r"\mathbf{e}_%d" % i for i in (1, 2, 3, 4)]

# مقاطع المسار (بوحدات المحاور): (بداية الزمن، نهاية الزمن، نقطة البداية، الاتجاه الكامل، اللون)
SEGS = (
    (0.0, 10.0, np.array([0.0, 0.0, 0.0]), np.array([3.0, 4.0, 5.0]), COPPER_TERRA),
    (10.0, 20.0, np.array([3.0, 4.0, 5.0]), np.array([3.0, 4.0, 5.0]), GOLD_LIGHT),
    (20.0, 25.0, np.array([6.0, 8.0, 10.0]), np.array([-1.0, 2.0, 1.0]), TEAL),
)


def pos_at(t):
    t = float(np.clip(t, 0.0, 25.0))
    for a, b, p0, d, _ in SEGS:
        if t <= b + 1e-9:
            return p0 + d * ((t - a) / (b - a))
    return SEGS[-1][2] + SEGS[-1][3]


def vel_at(t):
    t = float(np.clip(t, 0.0, 25.0 - 1e-6))
    for a, b, p0, d, _ in SEGS:
        if t < b:
            return d
    return SEGS[-1][3]


# ---------------------------------------------------------------- إسقاط وتحجيم الرسمة جوه منطقة من الشاشة
def _project(scene, pts):
    cam = scene.camera
    reset = getattr(cam, "reset_rotation_matrix", None)
    if callable(reset):
        reset()
    out = cam.project_points(np.array(pts, dtype=float))
    return np.asarray(out)[:, :2]


def fit_3d_to_region(scene, region, unit0=0.3, pad=0.15, max_unit=0.6, iters=4, points=FIT_POINTS):
    x0, x1, y0, y1 = region
    target = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    C = np.zeros(3)
    sp = _project(scene, points * unit0 + C)
    w, h = np.ptp(sp[:, 0]), np.ptp(sp[:, 1])
    unit = min(unit0 * min((x1 - x0 - 2 * pad) / w, (y1 - y0 - 2 * pad) / h), max_unit)
    eps = 0.05
    for _ in range(iters):
        sp = _project(scene, points * unit + C)
        cur = (sp.min(axis=0) + sp.max(axis=0)) / 2
        base = _project(scene, [C])[0]
        J = np.stack([(_project(scene, [C + eps * e])[0] - base) / eps for e in np.eye(3)], axis=1)
        C = C + np.linalg.pinv(J) @ (target - cur)
    return C, unit


def _rot(scene):
    return scene.camera.get_rotation_matrix()


def _screen_vec(scene, dx, dy):
    return _rot(scene).T @ np.array([dx, dy, 0.0])


def play_scene04(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    t0 = scene.time
    cap = _Cap(scene, y=-3.3, x=-3.4, max_w=6.4, wrap=True)

    title = play_chapter_title(scene, "الفصل الرابع", "المثال الثاني\nكسر حاجز الرسم (4D)",
                               hold=1.3, k_in=0.5, t_in=0.8, t_out=0.9)

    # ==========================================================
    # أ) المشهد ثلاثي الأبعاد: محاور + هليكوبتر + شريط الزمن
    # ==========================================================
    _wait_until(scene, t0, T["title_end"])
    scene.set_camera_orientation(**CAM)
    try:
        center, unit = fit_3d_to_region(scene, REGION)
        if not (np.all(np.isfinite(center)) and 0.1 < unit < 0.9):
            raise ValueError("bad fit")
    except Exception:
        center, unit = np.array([-1.6, -2.4, -1.5]), 0.3

    axes = MachAxes3D(center=center, grid_step=unit,
                      x_range=(0, N), y_range=(0, N), z_range=(0, N),
                      show_negative_arrows=False, show_minor_ticks=False, number_font_size=12,
                      show_back_walls=False, floor_opacity=0.05,
                      grid_style="solid", grid_fade=False)
    # شبكة الأرضية XY: متقطعة بـ 3 شرط منتظمة في كل مربع، والزوجي (اللي عليه أرقام) أوضح من الفردي
    # الشرط كلها جوه نفس الخط (مش عنصر لكل شرطة) عشان الرندر ما يتقلش
    for k, ln in enumerate(axes.grid):
        a_, d_ = ln.get_start().copy(), ln.get_end() - ln.get_start()
        nd = 3 * N                                   # عدد الشرط على الخط كله
        t = (np.arange(nd)[:, None] + 0.2) / nd      # بداية كل شرطة (طولها 60% من الخطوة)
        s0, s1 = a_ + t * d_, a_ + (t + 0.6 / nd) * d_
        ln.set_points(np.stack([s0, (2 * s0 + s1) / 3, (s0 + 2 * s1) / 3, s1], axis=1).reshape(-1, 3))
        even = (k % N + 1) % 2 == 0
        ln.set_stroke(STONE_AXIS, width=1.4 if even else 0.8, opacity=0.8 if even else 0.4)
    for _l in list(axes.labels):
        try:
            _v = int(str(_l.text).strip())
            if _v % 2 == 1:
                axes.labels.remove(_l)
        except Exception:
            pass
    O = axes.get_origin()
    # أرقام محور X: نبعدها شوية عن الخط (اتجاه "تحت" على الشاشة)
    _dn = _screen_vec(scene, 0.0, -0.11)
    for _l in axes.labels:
        _c = _l.get_center() - O
        if _c[0] > unit * 0.5 and abs(_c[1]) < unit * 1.2 and abs(_c[2]) < unit * 1.2:
            _l.shift(_dn)
        elif _c[1] > unit * 0.5 and abs(_c[0]) < unit * 1.2 and abs(_c[2]) < unit * 1.2:
            _l.shift(_screen_vec(scene, -0.05, 0.11))      # أرقام محور Y: لفوق شوية بعيد عن الخط
        elif _c[2] > unit * 0.5 and abs(_c[0]) < unit * 1.2 and abs(_c[1]) < unit * 1.2:
            # أرقام محور Z: ننقلها لشمال المحور (ناحية الخارج) بنفس المسافة
            _a = O + np.array([0.0, 0.0, _c[2]])
            _d = _project(scene, [_l.get_center()])[0, 0] - _project(scene, [_a])[0, 0]
            _l.shift(_screen_vec(scene, -2.0 * _d - 0.03, 0.0))
    P = lambda p: O + np.asarray(p, dtype=float) * unit

    # أسماء المحاور (بتواجه الكاميرا)
    def axis_label(txt, letter_mob, dx, dy):
        t = _fit(_ar(txt, 22, GOLD_LIGHT, True), 1.4)
        t.move_to(letter_mob.get_center() + _screen_vec(scene, dx, dy))
        return t

    lbl_x = axis_label("شرق", axes.x_label, 0.52, -0.02)
    lbl_y = axis_label("شمال", axes.y_label, 0.62, 0.12)
    lbl_z = axis_label("ارتفاع", axes.z_label, 0.62, 0.0)
    labels = VGroup(lbl_x, lbl_y, lbl_z)
    scene.camera.add_fixed_orientation_mobjects(*labels)

    heli = make_helicopter(scale=1.5 * unit)
    heli.set_pose(P([0, 0, 0]), heading=float(np.arctan2(4, 3)), bank=0.0, pitch=0.0)

    tt = ValueTracker(0.0)

    def heli_upd(h):
        p = pos_at(tt.get_value())
        v = vel_at(tt.get_value())
        climb = np.arctan2(v[2], np.hypot(v[0], v[1]))
        h.set_pose(P(p), heading=float(np.arctan2(v[1], v[0])), bank=0.0, pitch=0.12 - 0.6 * climb)

    heli.add_updater(heli_upd)

    # أثر الطيران: 3 مقاطع (u ثم u ثم w) + هالة عريضة
    trails = []
    for a, b, p0, d, col in SEGS:
        core = Line(P(p0), P(p0) + np.array([0, 0, 1e-3]), color=col, stroke_width=5.0)
        glow = Line(P(p0), P(p0) + np.array([0, 0, 1e-3]), color=col, stroke_width=15, stroke_opacity=0.22)
        grp = VGroup(glow, core)
        grp.set_shade_in_3d(True)

        def upd(m, a=a, b=b, p0=p0, d=d):
            t = tt.get_value()
            if t <= a + 1e-4:
                m.set_opacity(0.0)
                return
            m.set_opacity(1.0)
            end = p0 + d * ((min(t, b) - a) / (b - a))
            s_, e_ = P(p0), P(end)
            if np.linalg.norm(e_ - s_) < 1e-3:
                e_ = s_ + np.array([0, 0, 1e-3])
            m[0].put_start_and_end_on(s_, e_)
            m[1].put_start_and_end_on(s_, e_)
            m[0].set_stroke(opacity=0.22)

        grp.add_updater(upd)
        trails.append(grp)

    # إسقاط المسار على المستوى XY (ظل المسار على الأرض) بنفس ألوان المقاطع
    proj = []
    for a, b, p0, d, col in SEGS:
        pl = Line(P(p0), P(p0) + np.array([0, 0, 1e-3]), color=col, stroke_width=4.0, stroke_opacity=0.8)
        pl.set_shade_in_3d(True)

        def upd_pr(m, a=a, b=b, p0=p0, d=d):
            t = tt.get_value()
            if t <= a + 1e-4:
                m.set_opacity(0.0)
                return
            m.set_stroke(opacity=0.8)
            end = p0 + d * ((min(t, b) - a) / (b - a))
            s_, e_ = P([p0[0], p0[1], 0.0]), P([end[0], end[1], 0.0])
            if np.linalg.norm(e_ - s_) < 1e-3:
                e_ = s_ + np.array([0, 0, 1e-3])
            m.put_start_and_end_on(s_, e_)

        pl.add_updater(upd_pr)
        proj.append(pl)

    # ظل على الأرض + خط إسقاط رأسي
    shadow = VGroup(
        Circle(radius=0.5 * unit * 2.2, stroke_width=0, fill_color="#000000", fill_opacity=0.32),
        Circle(radius=0.8 * unit * 2.2, stroke_color=TEAL, stroke_width=1.6, stroke_opacity=0.5, fill_opacity=0),
    )
    shadow.set_shade_in_3d(True, z_index_as_group=True)
    drop = Line(P([0, 0, 0]), P([0, 0, 0]) + np.array([0, 0, 1e-3]), color=TEAL, stroke_width=2.0, stroke_opacity=0.8)
    drop.set_shade_in_3d(True)

    def shadow_upd(m):
        p = pos_at(tt.get_value())
        m.move_to(P([p[0], p[1], 0.0]))

    def drop_upd(m):
        p = pos_at(tt.get_value())
        a, b = P([p[0], p[1], 0.0]), P(p)
        if np.linalg.norm(b - a) < 1e-3:
            b = a + np.array([0, 0, 1e-3])
        m.put_start_and_end_on(a, b)

    shadow.add_updater(shadow_upd)
    drop.add_updater(drop_upd)

    # خطوط قراءة الإحداثيات (متقطعة): من الطيارة للمحور الرأسي ، ومن نقطة السقوط على المحورين
    def _guide(fn):
        g = VGroup(Line(ORIGIN, RIGHT * 1e-3))
        g.set_shade_in_3d(True)

        def upd(m):
            a, b = fn(pos_at(tt.get_value()))
            a, b = P(a), P(b)
            if np.linalg.norm(b - a) < 0.08:
                new = Line(a, a + np.array([0, 0, 1e-3]), stroke_width=0)
            else:
                new = DashedLine(a, b, dash_length=0.09, dashed_ratio=0.55)
                new.set_stroke(TEAL, width=2.6, opacity=0.85)
            new.set_shade_in_3d(True)
            m.become(new)

        g.add_updater(upd)
        return g

    g_z = _guide(lambda p: (np.array([p[0], p[1], p[2]]), np.array([0.0, 0.0, p[2]])))   # عمودي على محور الارتفاع
    g_x = _guide(lambda p: (np.array([p[0], p[1], 0.0]), np.array([p[0], 0.0, 0.0])))     # عمودي على محور الشرق
    g_y = _guide(lambda p: (np.array([p[0], p[1], 0.0]), np.array([0.0, p[1], 0.0])))     # عمودي على محور الشمال
    guides = [g_z, g_x, g_y]

    # أزواج مرتبة (إحداثيات 4D) عند نقط الفصل بين ألوان المسار: بتظهر لما الطيارة توصلها
    PTS = (((3, 4, 5), 10, "(3,4,5,", (-0.2, 0.5), (-0.5, 0.13)),
           ((6, 8, 10), 20, "(6,8,10,", (-0.2, 0.5), (-0.68, 0.04)),
           ((5, 10, 11), 25, "(5,10,11,", (0.3, 0.5), (0.3, 0.5)))
    pt_tags, pt_dots = [], []
    for (pp, tk, head, offA, offB) in PTS:
        ox, oy = offA
        tg = mt(head, str(tk), ")", size=16, colors={1: BASE_C}, color=IVORY_WHITE)
        tg.move_to(P(pp) + _screen_vec(scene, ox, oy))
        dt = Dot(P(pp), radius=0.06, color=GOLD_BRIGHT)
        for m_ in (tg, dt):
            m_.set_opacity(0.0)

        def tag_upd(m, tk=tk):
            a_ = float(np.clip((tt.get_value() - tk + 0.8) / 0.8, 0.0, 1.0))
            m.set_opacity(a_)

        def tag_pos(m, pp=pp, tk=tk, A=offA, B=offB):
            u_ = float(np.clip((tt.get_value() - tk - 1.0) / 1.5, 0.0, 1.0))
            u_ = u_ * u_ * (3 - 2 * u_)
            ox_ = (1 - u_) * A[0] + u_ * B[0]
            oy_ = (1 - u_) * A[1] + u_ * B[1]
            m.move_to(P(pp) + _screen_vec(scene, ox_, oy_))

        tg.add_updater(tag_pos)
        tg.add_updater(tag_upd)
        dt.add_updater(tag_upd)
        pt_tags.append(tg)
        pt_dots.append(dt)
    scene.camera.add_fixed_orientation_mobjects(*pt_tags, *pt_dots)

    # شريط الزمن (HUD) + عنوانه
    slider = MachTimeSlider(center=[-3.4, -1.85, 0], width=5.2, t_max=25, number_every=5,
                            show_minor_ticks=False, number_font_size=14)
    slider.register_hud(scene)
    slider.attach(lambda: tt.get_value())
    s_lab = _hud(scene, VGroup(_ar("الزمن", 20, GOLD_LIGHT, True), _tex(r"\mathbf{e}_4", 26, BASE_C))
                 .arrange(LEFT, buff=0.14).move_to([-3.4, -1.5, 0]))
    s_lab.move_to([-3.4 - 2.6 + s_lab.width / 2 - 0.05, -1.5, 0])

    banner = _hud(scene, _boxed(_fit(_ar("فضاء 4D لا يمكن رسمه كسهم واحد!", 24, ERR_RED, True), 5.6),
                                ERR_RED, 0.3, 0.12).move_to([-3.4, 3.3, 0]), z=110)

    card = _panel(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                  title="التركيبة الخطية في 4 أبعاد", title_font_size=20)

    def row(m, y, w=5.8):
        _fit(m, w)
        m.move_to([ROW_X, y, 0])
        return _hud(scene, m)

    cover = Rectangle(width=16.0, height=9.0, stroke_width=0, fill_color=scene.camera.background_color,
                      fill_opacity=1.0)
    _hud(scene, cover, z=15)

    AX = [lbl_x, lbl_y, lbl_z, s_lab]          # شرق ، شمال ، ارتفاع ، زمن
    NAMES = ("شرق", "شمال", "ارتفاع", "زمن")

    def _legend(y):
        items = VGroup(*[VGroup(_tex(E[i], 28, BASE_C), _ar(NAMES[i], 22, GOLD_LIGHT, True)).arrange(LEFT, buff=0.12)
                         for i in range(4)]).arrange(LEFT, buff=0.38)
        _fit(items, 5.4)
        items.move_to([ROW_X, y, 0])
        return _hud(scene, items)

    def _pulse(mobs, color=GOLD_LIGHT, sf=1.18, run=0.9):
        scene.play(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run)

    # كل نبضة مربوطة بلحظة نطق العنصر (مفيش نبضات لمجرد ملء الفراغ)
    def _beats(t_start, events, color, sf=1.18, run=0.7):
        """events = [(وقت الكلمة, [العناصر]), ...] ← Succession تشتغل بالتوازي مع أي حركة تانية."""
        seq, cur = [], t_start
        for t_ev, mobs in events:
            seq.append(Wait(t_ev - cur))
            seq.append(AnimationGroup(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run))
            cur = t_ev + run
        return Succession(*seq)

    leg = _legend(1.35)
    # المشهد يدخل أول ما العنوان يخلص (من غير شاشة سودا)
    scene.add(axes, *proj, shadow, drop, *guides, *trails, heli, *labels, *pt_dots, *pt_tags)
    axes.face_camera(scene)
    heli.start_rotors(scene)
    scene.add(cover)
    scene.play(FadeOut(cover),
               card.animate_shell(run_time=1.4, show_reflection=False),
               FadeIn(slider, shift=UP * 0.1), FadeIn(s_lab), FadeIn(banner), run_time=1.5)
    scene.play(FadeIn(leg, shift=UP * 0.1), run_time=0.7)

    # كل بُعد مع اسمه لحظة نطقه: "شرق، شمال، ارتفاع، وزمن"
    for idx, t_axis in enumerate((24.6, 25.8, 26.9, 28.0)):
        _wait_until(scene, t0, t_axis)
        _pulse([leg[idx], AX[idx]], BASE_C, 1.22, run=0.7)

    # ---------- u ----------
    _wait_until(scene, t0, T["u_def"])
    r_u = row(mt(r"\mathbf{u}", "=", "3", E[0], "+", "4", E[1], "+", "5", E[2], "+", "10", E[3], size=32,
                 colors={0: U_C, 2: U_C, 3: BASE_C, 5: U_C, 6: BASE_C, 8: U_C, 9: BASE_C,
                         11: U_C, 12: BASE_C}), 1.5)
    scene.play(FadeOut(leg), FadeIn(r_u, shift=UP * 0.12), run_time=1.0)
    note_u = _hud(scene, _fit(_ar("متجه الحلقة 3 و 4", 20, STONE_AXIS, True), 3.0).move_to([ROW_X, 1.05, 0]))
    scene.play(FadeIn(note_u), run_time=0.5)

    # الطيارة تطير على u وكل مركبة تنبض وهي بتتقال
    _wait_until(scene, t0, T["u_fly"])
    cap.set("المسار الأول: \u2066u = (3,4,5,10)\u2069", U_C)
    now = scene.time - t0
    said_u = [(t, [VGroup(r_u[a], r_u[a + 1]), AX[k]])
              for k, (t, a) in enumerate(((35.0, 2), (36.6, 5), (38.4, 8), (40.3, 11)))]
    scene.play(tt.animate(run_time=42.2 - now, rate_func=smooth).set_value(10.0), _beats(now, said_u, U_C))
    pulse_ring(scene, np.array([-3.4, -1.82, 0.0]) + np.array([5.2 * 10 / 25 - 2.6, 0, 0]), COPPER_TERRA, r=0.7)

    # ---------- w ----------
    _wait_until(scene, t0, T["v_def"])
    r_w = row(mt(r"\mathbf{w}", "=", "-1", E[0], "+", "2", E[1], "+", "1", E[2], "+", "5", E[3], size=32,
                 colors={0: W_C, 2: W_C, 3: BASE_C, 5: W_C, 6: BASE_C, 8: W_C, 9: BASE_C,
                         11: W_C, 12: BASE_C}), 0.62)
    cap.set("والمسار التاني: \u2066w = (−1,2,1,5)\u2069", W_C, extra=[FadeIn(r_w, shift=UP * 0.12), FadeOut(note_u)])
    for k, (t, a) in enumerate(((49.9, 2), (52.1, 5), (54.0, 8), (56.2, 11))):
        _wait_until(scene, t0, t)
        _pulse([VGroup(r_w[a], r_w[a + 1]), AX[k]], W_C, 1.18, run=0.7)

    # ---------- 2u + w ----------
    _wait_until(scene, t0, T["v_ask"])
    ask = _hud(scene, _boxed(mt("2", r"\mathbf{u}", "+", r"\mathbf{w}", size=40,
                                colors={0: SCALE_C, 1: U_C, 3: W_C}), GOLD_LIGHT, 0.24, 0.07)
               .move_to([ROW_X, -0.05, 0]), z=110)
    cap.set("نكرر الحركة على u مرتين.. وبعدين نمشي على w مرة واحدة", GOLD_LIGHT,
            extra=[FadeIn(ask, shift=UP * 0.12), tt.animate.set_value(0.0)], run_time=1.6)
    _wait_until(scene, t0, 65.5)   # "يعني الطيارة كررت الحركة على المسار الأول مرتين..."
    scene.play(tt.animate.set_value(10.0), run_time=3.0, rate_func=linear)
    scene.play(tt.animate.set_value(20.0), run_time=3.0, rate_func=linear)
    scene.play(tt.animate.set_value(25.0), run_time=2.5, rate_func=linear)

    # ---------- مخنا مش بيرسم 4D ----------
    _wait_until(scene, t0, T["cant"])
    cap.set("مخنا عاجز إنه يرسم سهم راس-في-ديل في 4 أبعاد!", ERR_RED)
    _wait_until(scene, t0, 78.6)                       # "في 4 أبعاد"
    scene.play(Indicate(banner, color=ERR_RED, scale_factor=1.08), run_time=1.0)

    # ---------- الشريط ----------
    _wait_until(scene, t0, 85.1)                       # "ما ترسم الزمن بخط منفصل"
    scene.play(Indicate(slider.knob_group, scale_factor=1.4, color=GOLD_BRIGHT), run_time=1.0)
    _wait_until(scene, t0, 91.2)                       # "هقولك أنا عملت كده"
    cap.set("الشريط ده كان مساعدة بصرية بس.. بنتخيل بيها الحركة", GOLD_LIGHT)
    _wait_until(scene, t0, 94.6)
    scene.play(tt.animate.set_value(0.0), run_time=1.0, rate_func=smooth)
    _wait_until(scene, t0, 95.8)                       # "بسلايدر بيتحرك عليه" ← "حركة الطيارة"
    scene.play(tt.animate.set_value(25.0), run_time=5.7, rate_func=linear)

    _wait_until(scene, t0, 118.4)                      # "إن الزمن نفسه مش موجود على الخط"
    brace = _hud(scene, _boxed(_fit(_ar("الزمن مش خط خارجي.. ده بُعد كامل جوه الفضاء", 22, COPPER_TERRA, True), 4.8),
                               COPPER_TERRA, 0.3, 0.12).move_to([ROW_X, -0.05, 0]), z=110)
    leg2 = _legend(-0.85)
    cap.set("البُعد e₄ زي الباقيين: شرق + شمال + ارتفاع + زمن", BASE_C,
            extra=[FadeOut(ask), FadeIn(brace, shift=UP * 0.1), FadeIn(leg2, shift=UP * 0.1)])
    _wait_until(scene, t0, 124.2)                      # "ده بُعد كامل"
    _pulse([leg2[3], AX[3]], BASE_C, 1.22, run=0.8)

    _wait_until(scene, t0, T["rules"])
    cap.set("القواعد العشر بتخلينا نشتغل جبريًا من غير ما نرسم حاجة", TEAL,
            extra=[FadeOut(brace), FadeOut(leg2)])

    # ---------- الحساب خطوة بخطوة: كل رقم يظهر لما يتقال ----------
    c1 = row(mt("2", r"\mathbf{u}", "=", "6", E[0], "+", "8", E[1], "+", "10", E[2], "+", "20", E[3], size=30,
                colors={0: SCALE_C, 1: U_C, 3: U_C, 4: BASE_C, 6: U_C, 7: BASE_C, 9: U_C, 10: BASE_C,
                        12: U_C, 13: BASE_C}), -0.15)
    _wait_until(scene, t0, T["calc1"])
    cap.set("نضرب الرقم القياسي 2 في كل مركبة من مركبات u", SCALE_C)
    _wait_until(scene, t0, 148.1)                      # "اللي هو 2"
    scene.play(FadeIn(c1[0:3], shift=UP * 0.12), run_time=0.8)
    for t_comp, a_i, part in ((154.2, 2, c1[3:5]), (155.7, 5, c1[5:8]), (156.7, 8, c1[8:11]), (157.8, 11, c1[11:14])):
        _wait_until(scene, t0, t_comp)
        scene.play(Indicate(r_u[a_i], color=SCALE_C, scale_factor=1.3), FadeIn(part, shift=UP * 0.1), run_time=0.7)

    c2a = row(mt("2", r"\mathbf{u}", "+", r"\mathbf{w}", "=", "(", "6", "-", "1", ")", E[0], "+", "(", "8", "+",
                 "2", ")", E[1], size=30,
                 colors={0: SCALE_C, 1: U_C, 3: W_C, 6: U_C, 8: W_C, 10: BASE_C, 13: U_C, 15: W_C,
                         17: BASE_C}), -0.82)
    c2b = row(mt("+", "(", "10", "+", "1", ")", E[2], "+", "(", "20", "+", "5", ")", E[3], size=30,
                 colors={2: U_C, 4: W_C, 6: BASE_C, 9: U_C, 11: W_C, 13: BASE_C}), -1.27)
    c2 = VGroup(c2a, c2b)
    c3m = mt("=", "5", E[0], "+", "10", E[1], "+", "11", E[2], "+", "25", E[3], size=36,
             colors={1: H_C, 2: BASE_C, 4: H_C, 5: BASE_C, 7: H_C, 8: BASE_C, 10: H_C, 11: BASE_C})
    c3 = _hud(scene, _boxed(c3m, H_C, 0.4, 0.2).move_to([ROW_X, -2.12, 0]), z=110)

    _wait_until(scene, t0, T["calc2"])
    cap.set("نجمع كل مركبة مع نفس متجه الأساس بتاعها", GOLD_LIGHT, extra=[FadeIn(c2a[0:5], shift=UP * 0.12)])

    # (وقت "6 ناقص 1", القوس, رقم 2u, رقم w, المحور, وقت "بيساوي 5", جزء الناتج)
    steps_sum = (
        (167.8, c2a[5:11], 3, 2, 0, 169.5, VGroup(c3[0], c3m[0:3])),
        (175.8, c2a[11:18], 6, 5, 1, 177.2, c3m[3:6]),
        (183.7, c2b[0:7], 9, 8, 2, 185.6, c3m[6:9]),
        (192.9, c2b[7:14], 12, 11, 3, 195.0, c3m[9:12]),
    )
    for t_sum, part, a, b, k, t_out, out in steps_sum:
        _wait_until(scene, t0, t_sum)
        scene.play(FadeIn(part, shift=UP * 0.1),
                   *[Indicate(m, color=GOLD_BRIGHT, scale_factor=1.2) for m in (c1[a], r_w[b], AX[k])],
                   run_time=0.8)
        _wait_until(scene, t0, t_out)
        scene.play(FadeIn(out, shift=UP * 0.1), run_time=0.6)

    pulse_ring(scene, np.array([ROW_X, -2.12, 0.0]), H_C, r=1.4, run_time=1.0)
    cap.set("الناتج \u2066(5,10,11,25)\u2069 من غير ما نرسم سهم واحد", H_C)
    _wait_until(scene, t0, T["ai"])

    # ==========================================================
    # ب) نفس المنطق في الذكاء الاصطناعي: شرائط المركبات
    # ==========================================================
    rng = np.random.RandomState(11)
    nb = 30
    hu = 0.25 + 0.75 * rng.rand(nb)
    hv = 0.2 + 0.6 * rng.rand(nb)
    hs = 2 * hu + hv
    sc = 0.8 / hs.max()
    bw = 4.3 / nb
    sx0 = ROW_X - 1.6

    def strip(hs_, color, y_base, op=0.95):
        g = VGroup()
        for i, h in enumerate(hs_):
            r = Rectangle(width=bw * 0.72, height=float(h * sc), stroke_width=0, fill_color=color, fill_opacity=op)
            r.move_to([sx0 + bw * (i + 0.5), y_base + h * sc / 2, 0])
            g.add(r)
        return g

    ys = (0.7, -0.4, -1.65)
    su = _hud(scene, strip(hu, U_C, ys[0]))
    sv = _hud(scene, strip(hv, W_C, ys[1]))
    sr = _hud(scene, strip(hs, H_C, ys[2]))
    lx = ROW_X - 2.4
    lu = _hud(scene, _tex(r"\mathbf{u}", 28, U_C).move_to([lx, ys[0] + 0.3, 0]))
    lv = _hud(scene, _tex(r"\mathbf{w}", 28, W_C).move_to([lx, ys[1] + 0.3, 0]))
    lr = _hud(scene, _tex(r"2\mathbf{u}+\mathbf{w}", 22, H_C).move_to([lx, ys[2] + 0.35, 0]))
    ttl = _hud(scene, _fit(_ar("بدل 4 مركبات: 1000 مركبة (features)", 22, GOLD_LIGHT, True), 5.0).move_to([ROW_X, 1.5, 0]))
    cap.set("نفس المنطق بيشتغل في 1000 بُعد في نماذج الذكاء الاصطناعي", GOLD_BRIGHT,
            extra=[FadeOut(VGroup(r_u, r_w, c1, c2, c3))])
    scene.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in su], lag_ratio=0.02), FadeIn(lu), FadeIn(ttl), run_time=1.4)
    scene.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in sv], lag_ratio=0.02), FadeIn(lv), run_time=1.2)
    scene.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in sr], lag_ratio=0.02), FadeIn(lr), run_time=1.6)
    # مرور هادي واحد على الأعمدة (من غير تكبير) مع "فيها آلاف الصفات"
    _wait_until(scene, t0, 208.1)
    scene.play(LaggedStart(*[AnimationGroup(*[Indicate(g[i], color=IVORY_WHITE, scale_factor=1.0)
                                              for g in (su, sv, sr)])
                             for i in range(nb)], lag_ratio=0.1), run_time=2.8)

    # ---------- إقفال (جوه الـ 2.7 ثانية صمت الأخيرة) ----------
    _wait_until(scene, t0, T["end"] - 2.5)
    heli.stop_rotors(scene)
    heli.clear_updaters()
    for g in trails:
        g.clear_updaters()
    shadow.clear_updaters()
    drop.clear_updaters()
    for g in guides + pt_tags + pt_dots + proj:
        g.clear_updaters()
    slider.detach()
    gone = VGroup(axes, labels, heli, shadow, drop, *guides, *pt_tags, *pt_dots, *trails, *proj, slider, s_lab, banner, card, su, sv, sr, lu, lv, lr, ttl,
                  title)
    cap.clear(extra=[FadeOut(gone)], run_time=1.2)
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene04(self)