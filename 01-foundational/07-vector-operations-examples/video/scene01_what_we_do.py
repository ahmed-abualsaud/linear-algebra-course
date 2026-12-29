import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from common.mobjects.fabric3d import MachFabric3D, make_window
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud,
    play_chapter_title, check_icon,
)

# الحلقة 07 — الفصل 1: ماذا سنفعل في هذه الحلقة؟
#   ستايل الحلقة 06 الفصل الأول: لقطتين عناوين (6.1 ث) → نافذة النسيج بتتفتح → شجرة الحلقة 6 + 4 دوائر.

FAST = bool(os.environ.get("FAST"))

PHI = 62 * DEGREES
THETA = -90 * DEGREES
THETA_2D = -90 * DEGREES

T = {
    "hello": 6.1,        # "السلام عليكم"
    "tree": 11.0,        # "ودي الحلقة اللي بنقطف فيها ثمرة الرحلة"
    "ep5": 19.0,         # "إحنا في الحلقة الخامسة فهمنا الفلسفة والهندسة.. قواعد الجمع"
    "ep6": 26.0,         # "وفي الحلقة السادسة غصنا في خامة النسيج.. قواعد الضرب القياسي"
    "goal": 35.6,        # "إن الهدف مش إنك تحفظ العشر قواعد دول صم"
    "two": 48.3,         # "فجهز نفسك عشان إحنا هننزل على أرض الملعب وهنعمل حاجتين أساسيتين"
    "one": 55.5,         # "أول حاجة هنحل أمثلة حقيقية بنستخدم فيها العمليتين مع بعض"
    "myth": 70.4,        # "لكن إحنا هنكسر أسطورة السهم زي ما اتفقنا في الحلقة التالتة"
    "four": 76.0,        # "على متجهات في أربع أبعاد ما نقدرش نرسمها أصلاً"
    "poly": 83.5,        # "على دوال وكثيرات حدود، اللي هي البولينوميالز"
    "test": 88.1,        # "وتاني حاجة هنعملها إننا هنختبر نسيج فضاءات معينة"
    "liar": 101.3,       # "وهنستخدم القواعد العشرة كجهاز لكشف الكدب"
    "go": 114.6,         # "فيلا بينا نبدأ"
    "close": 116.2,      # بداية إغلاق النافذة في الـ 4 ثواني صمت الأخيرة
    "end": 120.0,        # نهاية التسجيل (2:00)
}


# ---------------------------------------------------------------
# أيقونات الدوائر الأربع (مرسومة بالكود)
# ---------------------------------------------------------------
def _icon_lincomb(s=1.0):
    o = np.array([-0.2, -0.16, 0.0]) * s
    a = Arrow(o, o + np.array([0.28, 0.08, 0]) * s, buff=0, color=U_C, stroke_width=3.2, tip_length=0.1 * s)
    b = Arrow(o, o + np.array([0.08, 0.3, 0]) * s, buff=0, color=W_C, stroke_width=3.2, tip_length=0.1 * s)
    c = Arrow(o, o + np.array([0.36, 0.38, 0]) * s, buff=0, color=H_C, stroke_width=3.6, tip_length=0.11 * s)
    d1 = DashedLine(o + np.array([0.28, 0.08, 0]) * s, o + np.array([0.36, 0.38, 0]) * s,
                    color=W_C, stroke_width=1.4, dash_length=0.04, stroke_opacity=0.7)
    d2 = DashedLine(o + np.array([0.08, 0.3, 0]) * s, o + np.array([0.36, 0.38, 0]) * s,
                    color=U_C, stroke_width=1.4, dash_length=0.04, stroke_opacity=0.7)
    return VGroup(d1, d2, a, b, c).move_to(ORIGIN)


def _icon_4d(s=1.0):
    return _tex(r"\mathbb{R}^4", int(34 * s), GOLD_BRIGHT)


def _icon_poly(s=1.0):
    f = ParametricFunction(lambda t: np.array([t, 0.9 * t * t - 0.26, 0.0]) * s, t_range=[-0.42, 0.42],
                           color=COPPER_TERRA, stroke_width=3.4)
    g = ParametricFunction(lambda t: np.array([t, 0.5 * t, 0.0]) * s, t_range=[-0.42, 0.42],
                           color=TEAL, stroke_width=3.0)
    return VGroup(f, g).move_to(ORIGIN)


def _icon_tester(s=1.0):
    ring = Circle(radius=0.2 * s, color=GOLD_BRIGHT, stroke_width=3.4).move_to([-0.05 * s, 0.07 * s, 0])
    handle = Line([0.09 * s, -0.07 * s, 0], [0.26 * s, -0.24 * s, 0], color=GOLD_BRIGHT, stroke_width=5.0)
    ck = check_icon(TEAL, 0.9 * s).move_to(ring.get_center())
    return VGroup(ring, handle, ck).move_to(ORIGIN)


def _node(icon, label, color, x, y, r=0.52):
    halo = Circle(radius=r * 1.38, stroke_width=0, fill_color=color, fill_opacity=0.12)
    ring = Circle(radius=r, stroke_width=2.8, stroke_color=color, fill_color=BG_CARD, fill_opacity=0.96)
    icon.move_to(ring.get_center())
    lab = _fit(_ar(label, 22, IVORY_WHITE, True), 2.5)
    lab.next_to(ring, DOWN, buff=0.24)
    g = VGroup(halo, ring, icon, lab)
    g.shift(np.array([x, y, 0.0]) - ring.get_center())
    return g


def play_scene01(scene):
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    t0 = scene.time

    def _pulse(mobs, color, k=1.1, rt=0.8):
        scene.play(*[Indicate(m, color=color, scale_factor=k) for m in mobs], run_time=rt)

    def _cycle(key, steps, gap=2.6):
        """يملأ وقت الانتظار بنبضات متتابعة على عناصر مرتبطة بالكلام من غير ما يعدّي T[key]."""
        until = T[key]
        i = 0
        while scene.time - t0 < until - 1.5 and i < 2:
            steps[i % len(steps)]()
            i += 1
            if scene.time - t0 < until - gap:
                scene.wait(gap)
        _wait_until(scene, t0, until)

    cap = _Cap(scene, y=-2.9)

    fab = MachFabric3D(samples=26 if FAST else 44, bands=20, width=1.35)
    fab.bind_camera(scene.camera)
    fo = fab.fo
    fo.set_value(1.0)
    fab.well.set_value(0.35)
    fab.amp.set_value(0.18)
    win = _hud(scene, make_window(), z=50)

    # ==========================================================
    # أ) لقطتين عناوين (0 → 6.1 ث) : ~3.1 ث عنوان الحلقة + ~3.0 ث عنوان الفصل
    # ==========================================================
    ep_no = _fit(_ar("الحلقة السابعة", 44, COPPER_TERRA, True), 12.0)
    ep_name = _fit(_ar("أمثلة على جمع وضرب المتجهات", 56, GOLD_LIGHT, True), 12.0)
    ep_sub = _fit(_ar("واختبار القواعد العشر", 34, IVORY_WHITE, True), 12.0)
    ep_rule = Line(LEFT * (ep_no.width / 2 + 0.25), RIGHT * (ep_no.width / 2 + 0.25),
                   color=COPPER_TERRA, stroke_width=3.0)
    ep_g = _hud(scene, VGroup(ep_no, ep_rule, ep_name, ep_sub).arrange(DOWN, buff=0.28).move_to([0, 0, 0]))
    ep_sub.shift(DOWN * 0.08)
    scene.play(FadeIn(ep_no, shift=DOWN * 0.12), Create(ep_rule), run_time=0.5)
    scene.play(FadeIn(ep_name, shift=UP * 0.15), run_time=0.5)
    scene.play(FadeIn(ep_sub, shift=UP * 0.1), run_time=0.4)
    scene.wait(1.1)
    scene.play(FadeOut(ep_g), run_time=0.6)
    scene.remove(ep_g)

    title = play_chapter_title(scene, "الفصل الأول", "ماذا سنفعل في هذه الحلقة؟",
                               hold=1.3, k_in=0.4, t_in=0.5, t_out=0.8)

    # ==========================================================
    # ب) النافذة تتفتح على النسيج (مع "السلام عليكم · وصلنا أخيراً للحلقة السابعة")
    # ==========================================================
    _wait_until(scene, t0, T["hello"])
    scene.set_camera_orientation(phi=48 * DEGREES, theta=-100 * DEGREES)
    scene.add(fab, win)
    scene.bring_to_front(title)
    scene.move_camera(
        phi=PHI, theta=-96 * DEGREES,
        added_anims=[
            win.k.animate.set_value(1.0),
            fo.animate.set_value(0.45),
            title.animate.move_to([win.FULL_W / 2 - 0.22, win.FULL_H / 2 - 0.26, 0], aligned_edge=UR),
        ],
        run_time=3.4,
    )
    scene.begin_ambient_camera_rotation(rate=0.006)

    # ==========================================================
    # ج) الشجرة: فضاء المتجهات → الجمع / الضرب
    # ==========================================================
    _cycle("tree", [lambda: _pulse([title], GOLD_LIGHT, 1.05, 0.9)])
    root = _hud(scene, _boxed(_fit(_ar("فضاء المتجهات", 30, TEAL, True), 4.0), TEAL, 0.28, 0.1)
                .move_to([0, 2.55, 0]))
    add_chip = _hud(scene, _boxed(_ar("عملية الجمع · 5 قواعد", 24, COPPER_TERRA, True), COPPER_TERRA, 0.24, 0.09)
                    .move_to([3.3, 1.38, 0]))
    mul_chip = _hud(scene, _boxed(_ar("الضرب في رقم قياسي · 5 قواعد", 24, GOLD_LIGHT, True), GOLD_LIGHT, 0.24, 0.09)
                    .move_to([-3.3, 1.38, 0]))
    l_add = _hud(scene, Line(root.get_bottom(), add_chip.get_top() + DOWN * 0.015,
                             color=COPPER_TERRA, stroke_width=3.4, stroke_opacity=1.0), z=99)
    l_mul = _hud(scene, Line(root.get_bottom(), mul_chip.get_top() + DOWN * 0.015,
                             color=GOLD_LIGHT, stroke_width=3.4, stroke_opacity=1.0), z=99)
    scene.play(FadeIn(root, shift=DOWN * 0.12), run_time=0.8)
    _cycle("ep5", [lambda: _pulse([root], TEAL, 1.08)])
    scene.play(Create(l_add), FadeIn(add_chip, shift=UP * 0.12), run_time=1.0)
    _cycle("ep6", [lambda: _pulse([add_chip], COPPER_TERRA, 1.08), lambda: _pulse([root], TEAL, 1.06)])
    scene.play(Create(l_mul), FadeIn(mul_chip, shift=UP * 0.12), run_time=1.0)

    _cycle("goal", [lambda: _pulse([mul_chip], GOLD_LIGHT, 1.08), lambda: _pulse([add_chip], COPPER_TERRA, 1.08)])
    cap.set("الهدف مش إنك تحفظ العشر قواعد.. الهدف إنك تطبقهم بإيدك")

    # ==========================================================
    # د) حاجتين: الدوائر الأربع
    # ==========================================================
    _cycle("two", [lambda: _pulse([add_chip, mul_chip], GOLD_LIGHT, 1.06), lambda: _pulse([root], TEAL, 1.06)])
    ys = -0.22
    xs = (-4.7, -1.65, 1.65, 4.7)
    n1 = _hud(scene, _node(_icon_lincomb(), "التركيب الخطي", COPPER_TERRA, xs[0], ys))
    n2 = _hud(scene, _node(_icon_4d(), "فضاء 4D", GOLD_BRIGHT, xs[1], ys))
    n3 = _hud(scene, _node(_icon_poly(), "كثيرات الحدود", COPPER_TERRA, xs[2], ys))
    n4 = _hud(scene, _node(_icon_tester(), "جهاز كشف القواعد", TEAL, xs[3], ys))

    y_bus = 0.52

    def seg(p, q, color, op=0.9):
        return _hud(scene, Line(p, q, color=color, stroke_width=3.4, stroke_opacity=op), z=90)

    stem_a = seg(add_chip.get_bottom() + DOWN * 0.04, [3.3, y_bus, 0], COPPER_TERRA, 1.0)
    stem_m = seg(mul_chip.get_bottom() + DOWN * 0.04, [-3.3, y_bus, 0], GOLD_LIGHT, 1.0)
    bus_1 = seg([xs[0], y_bus, 0], [xs[2], y_bus, 0], GOLD_LIGHT)
    bus_2 = seg([xs[2], y_bus, 0], [xs[3], y_bus, 0], TEAL)
    drops = [seg([x, y_bus, 0], n[1].get_top() + UP * 0.04, c) for x, n, c in zip(xs, (n1, n2, n3, n4), (GOLD_LIGHT, GOLD_LIGHT, GOLD_LIGHT, TEAL))]
    links_a = [stem_a, stem_m, bus_1] + drops[:3]
    links_m = [bus_2, drops[3]]

    def bracket(x_a, x_b, y, color):
        pts = [[x_a, y + 0.13, 0], [x_a, y, 0], [x_b, y, 0], [x_b, y + 0.13, 0]]
        m = VMobject().set_points_as_corners(np.array(pts, dtype=float))
        m.set_stroke(color, 2.4, 0.9).set_fill(opacity=0)
        return _hud(scene, m)

    by = -1.58
    br1 = bracket(xs[0] - 1.0, xs[2] + 1.0, by, GOLD_LIGHT)
    br2 = bracket(xs[3] - 1.0, xs[3] + 1.0, by, TEAL)
    tag1 = _hud(scene, _fit(_ar("١ · نحل أمثلة بالعمليتين مع بعض", 22, GOLD_LIGHT, True), 6.2)
                .move_to([(xs[0] + xs[2]) / 2, by - 0.3, 0]))
    tag2 = _hud(scene, _fit(_ar("٢ · نختبر فضاءات", 22, TEAL, True), 2.6).move_to([xs[3], by - 0.3, 0]))
    cap.clear(run_time=0.5)

    _cycle("one", [lambda: _pulse([add_chip, mul_chip], GOLD_LIGHT, 1.06)])
    scene.play(*[Create(l) for l in links_a], run_time=0.9)
    scene.play(LaggedStart(FadeIn(n1, shift=UP * 0.12), FadeIn(n2, shift=UP * 0.12), FadeIn(n3, shift=UP * 0.12),
                           lag_ratio=0.2), Create(br1), FadeIn(tag1), run_time=1.6)

    _cycle("myth", [lambda: _pulse([n1[1]], U_C, 1.12), lambda: _pulse([tag1], GOLD_LIGHT, 1.08)])
    _pulse([n1[1]], U_C, 1.14, 0.9)

    _cycle("four", [lambda: _pulse([n1[1]], U_C, 1.12), lambda: _pulse([n1[2]], U_C, 1.2)])
    scene.play(Indicate(n2[1], color=GOLD_BRIGHT, scale_factor=1.12), run_time=0.8)

    _cycle("poly", [lambda: _pulse([n2[1]], GOLD_BRIGHT, 1.12), lambda: _pulse([n2[2]], GOLD_BRIGHT, 1.15)])
    scene.play(Indicate(n3[1], color=COPPER_TERRA, scale_factor=1.12), run_time=0.8)

    _cycle("test", [lambda: _pulse([n3[1]], COPPER_TERRA, 1.12), lambda: _pulse([br1, tag1], GOLD_LIGHT, 1.04)])
    scene.play(*[Create(l) for l in links_m], run_time=0.8)
    scene.play(FadeIn(n4, shift=UP * 0.12), Create(br2), FadeIn(tag2), run_time=1.2)

    _cycle("liar", [lambda: _pulse([n4[1]], TEAL, 1.14), lambda: _pulse([tag2, br2], TEAL, 1.06)])
    cap.set("القواعد العشر = جهاز كشف كذب للفضاءات المخادعة", COPPER_TERRA)

    # ==========================================================
    # هـ) نظافة تامة وإقفال النافذة
    # ==========================================================
    _cycle("go", [lambda: _pulse([n4[1]], TEAL, 1.14), lambda: _pulse([n1[1], n2[1], n3[1]], GOLD_LIGHT, 1.08),
                  lambda: _pulse([root], TEAL, 1.08)])
    scene.stop_ambient_camera_rotation()
    allx = VGroup(root, add_chip, mul_chip, l_add, l_mul, n1, n2, n3, n4, br1, br2, tag1, tag2,
                  *links_a, *links_m)
    cap.clear(run_time=0.6)

    _wait_until(scene, t0, T["close"])
    scene.play(FadeOut(allx), run_time=0.7)          # العناصر تختفي كلها قبل ما النافذة تبدأ تتقفل
    scene.move_camera(
        phi=0, theta=THETA_2D,
        added_anims=[win.k.animate.set_value(0.0), fo.animate.set_value(0.0), FadeOut(title)],
        run_time=1.5,
    )
    scene.play(FadeOut(win), run_time=0.5)
    fab.clear_updaters()
    win.clear_updaters()
    scene.remove(fab)
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene01(self)