import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C,
    Plane2D, arrow2, live_arrow, glow_dot, pulse_ring,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, _panel, mt,
    play_chapter_title,
)

# الحلقة 07 — الفصل 3: المثال الأول — الفضاء الهندسي (2D)
#   شمال: مستوى إحداثي فيه الأسهم (تمدد → راس في ديل → نقطة النتيجة) ، يمين: كارت "الحساب جبريًا".
#   u = 2e1+1e2 ، w = -1e1+2e2
#   المطلوب 1: 2u+w = (3,4)     المطلوب 2: u-2w = u+(-2)w = (4,-3)

T = {
    "title_end": 3.5,    # نهاية عنوان الفصل وبداية ظهور المستوى والكارت
    "defs": 19.0,        # "خلينا نفترض إن عندنا متجهين: واحد اسمه u..."
    "a_ask": 36.4,       # "أول حاجة عايزين نحسبها هي التركيبة الخطية دي: 2u + w"
    "a_stretch": 53.0,   # "أول خطوة هنحسب 2u.."
    "a_add": 71.5,       # "تاني خطوة هي إننا هنجمع عليه المتجه w"
    "a_tip": 89.5,       # "فاحنا في النهاية هنلاقي نفسنا وصلنا للنقطة (3,4)"
    "a_alg": 96.0,       # "طيب لو حسبناها جبرياً في المعادلات اللي قدامك"
    "a_alg2": 112.5,     # "بعدين بنطبق قواعد الجمع — التبديل والتجميع"
    "a_res": 135.2,      # "والنتيجة هي 3e1 + 4e2"
    "b_ask": 147.5,      # "طيب خلينا نصعبها سِنّة صغيرة: u - 2w"
    "b_note": 158.0,     # "اتفقنا إن مفيش عملية مستقلة اسمها طرح.."
    "b_flip": 179.0,     # "ده معناه هندسياً إن السالب هيعكس اتجاه w 180 درجة"
    "b_slide": 197.8,    # "ولما نحطه عند راس المتجه u اللي واقف عند (2,1)"
    "b_res": 204.2,      # "للنقطة (4,-3)"
    "b_alg": 209.5,      # "وبنصيغ اللي عملناه ده جبرياً بالشكل ده"
    "end": 248.8,        # نهاية التسجيل (04:08.8)
}

ORG = (-5.25, 0.2)
UNIT = 0.55
CARD_C = (3.05, -0.15)
CARD_W, CARD_H = 6.1, 5.6
ROW_X = CARD_C[0]

BM = lambda a, b: r"\begin{bmatrix}" + str(a) + r"\\" + str(b) + r"\end{bmatrix}"
E1, E2 = r"\mathbf{e}_1", r"\mathbf{e}_2"


def _tag(txt, color, size=24):
    m = _tex(txt, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


def _vl(tex, color, size=28):
    """رمز المتجه بجوار سهمه على الرسمة."""
    m = _tex(tex, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


def _vlm(*parts, colors, size=28):
    m = mt(*parts, size=size, colors=colors)
    m.set_stroke("#000000", 4, background=True)
    return m


def _follow(scene, label, arrow, off, z=9, frac=0.5):
    """الرمز بيمشي مع منتصف السهم (حتى وهو بيتمط/بيتحرك)."""
    off = np.array([off[0], off[1], 0.0])

    def upd(m):
        m.move_to(arrow.get_start() + frac * (arrow.get_end() - arrow.get_start()) + off)

    label.add_updater(upd)
    label.update()
    return _hud(scene, label, z=z)


def _in_scene(scene, mob):
    """السهم موجود في المشهد حتى لو اتلف جوه VGroup أثناء FadeOut (فالخطوط تتلاشى معاه مش فجأة)."""
    seen, stack = set(), [mob]
    while stack:
        x = stack.pop()
        if id(x) in seen:
            continue
        seen.add(id(x))
        if any(x is y for y in scene.mobjects):
            return True
        stack.extend(getattr(x, "parents", []))
    return False


def _drops(scene, plane, arrow, color, z=4):
    """خطين متقطّعين من راس السهم على المحورين، بلون السهم وشفافية 80% (بيتبعوا السهم)."""
    ox, oy = float(plane.o[0]), float(plane.o[1])
    g = VGroup(DashedLine(ORIGIN, RIGHT, color=color), DashedLine(ORIGIN, RIGHT, color=color))

    def _dl(a, b):
        if np.linalg.norm(b - a) < 0.02:
            b = a + np.array([0.02, 0.0, 0.0])
        return DashedLine(a, b, dash_length=0.1, dashed_ratio=0.55, color=color, stroke_width=2.8)

    def upd(m):
        e = arrow.get_end()
        tip = np.array([e[0], e[1], 0.0])
        m[0].become(_dl(np.array([e[0], oy, 0.0]), tip))
        m[1].become(_dl(np.array([ox, e[1], 0.0]), tip))
        alive = _in_scene(scene, arrow)
        m.set_opacity(0.35 * float(arrow.get_stroke_opacity()) if alive else 0.0)

    g.add_updater(upd)
    g.update()
    _hud(scene, g, z=z)
    scene.add(g)
    return g


# مواضع الصفوف في الكارت (مسافات متساوية ~0.72)
Y_U = Y_V = 1.3
Y_ASK = 0.46
Y_A, Y_B, Y_C = -0.24, -0.86, -1.48
Y_RES1, Y_RES2 = -2.3, -1.5
RX_U, RX_V = ROW_X - 1.5, ROW_X + 1.5


def _cycle(scene, t0, until, mobs, color=GOLD_LIGHT, sf=1.12):
    """يملا الفترات الطويلة بإبراز متتابع للعناصر المتكلَّم عنها من غير ما يعدّي until."""
    i = 0
    while scene.time - t0 < until - 1.4 and i < 2:
        scene.play(Indicate(mobs[i % len(mobs)], color=color, scale_factor=sf), run_time=1.0)
        if scene.time - t0 < until - 2.6:
            scene.wait(2.6)
        i += 1
    _wait_until(scene, t0, until)


def play_scene03(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.25, x=-3.2, max_w=6.4, wrap=True)

    title = play_chapter_title(scene, "الفصل الثالث", "المثال الأول\nالفضاء الهندسي (2D)",
                               hold=1.3, k_in=0.5, t_in=0.8, t_out=0.9)

    plane = Plane2D(ORG, UNIT, xr=(-2, 7), yr=(-4, 5), label_step=1)
    _hud(scene, plane, z=1)
    P = plane.P
    O = np.array(P(0, 0), dtype=float)
    card = _panel(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                  title="الحساب جبريًا", title_font_size=20)

    def row(m, y, w=5.5, x=None):
        _fit(m, w)
        m.move_to([ROW_X if x is None else x, y, 0])
        return _hud(scene, m)

    # متجهات الأساس e₁ و e₂ على الرسمة (شفافية 50%)
    b1 = arrow2(P(0, 0), P(1, 0), BASE_C, width=4.5, tip=0.14, z=3)
    b2 = arrow2(P(0, 0), P(0, 1), BASE_C, width=4.5, tip=0.14, z=3)
    lb1 = _vl(r"\mathbf{e}_1", BASE_C, 22).move_to(P(0.5, 0) + LEFT * 0.07 + DOWN * 0.24)
    lb2 = _vl(r"\mathbf{e}_2", BASE_C, 22).move_to(P(0, 0.55) + RIGHT * 0.22)
    basis = _hud(scene, VGroup(b1, b2, lb1, lb2), z=3)
    basis.set_opacity(0.5)

    _wait_until(scene, t0, T["title_end"])
    scene.play(FadeIn(plane, shift=UP * 0.1), FadeIn(basis), card.animate_shell(run_time=1.2, show_reflection=False), run_time=1.2)

    # ==========================================================
    # التعريفات
    # ==========================================================
    cap.set("المحورين هما اتجاها e₁ و e₂", BASE_C)
    _cycle(scene, t0, T["defs"], [lb1, lb2], BASE_C, 1.5)
    cap.clear(run_time=0.4)

    ku, kv = ValueTracker(1.0), ValueTracker(1.0)
    a_u = _hud(scene, live_arrow(plane, U_C, (2, 1), ku, width=6.5), z=6)
    a_v = _hud(scene, live_arrow(plane, W_C, (-1, 2), kv, width=6.5), z=6)
    _drops(scene, plane, a_u, U_C)
    _drops(scene, plane, a_v, W_C, z=3)
    t_u = _hud(scene, _tag("(2,1)", U_C).move_to(P(2, 1) + UR * 0.28), z=7)
    t_v = _hud(scene, _tag("(-1,2)", W_C).move_to(P(-1, 2) + UL * 0.3), z=7)
    l_u = _follow(scene, _vl(r"\mathbf{u}", U_C), a_u, (0.22, -0.28), frac=1.0)
    l_v = _follow(scene, _vl(r"\mathbf{w}", W_C), a_v, (-0.5, 0.0), frac=0.5)
    r_u = row(mt(r"\mathbf{u}", "=", "2", E1, "+", "1", E2, "=", BM(2, 1), size=32,
                 colors={0: U_C, 2: U_C, 3: BASE_C, 5: U_C, 6: BASE_C, 8: U_C}), Y_U, w=2.7, x=RX_U)
    r_v = row(mt(r"\mathbf{w}", "=", "-1", E1, "+", "2", E2, "=", BM(-1, 2), size=32,
                 colors={0: W_C, 2: W_C, 3: BASE_C, 5: W_C, 6: BASE_C, 8: W_C}), Y_V, w=2.7, x=RX_V)

    _wait_until(scene, t0, 22.5)   # "واحد اسمه u.. وبيساوي 2e1 + 1e2"
    ku.set_value(0.04)
    a_u.update()
    scene.add(a_u)
    scene.play(ku.animate.set_value(1.0), run_time=1.1, rate_func=smooth)
    scene.play(FadeIn(t_u), FadeIn(l_u), FadeIn(r_u, shift=UP * 0.12), run_time=0.6)

    _wait_until(scene, t0, 29.0)   # "والمتجه التاني اسمه w.. وبيساوي -1e1 + 2e2"
    kv.set_value(0.04)
    a_v.update()
    scene.add(a_v)
    scene.play(kv.animate.set_value(1.0), run_time=1.1, rate_func=smooth)
    scene.play(FadeIn(t_v), FadeIn(l_v), FadeIn(r_v, shift=UP * 0.12), run_time=0.6)
    cap.set("فضاء المتجهات ثنائي الأبعاد", GOLD_LIGHT)
    scene.play(Indicate(lb1, color=BASE_C, scale_factor=1.5), Indicate(lb2, color=BASE_C, scale_factor=1.5), run_time=1.2)

    # ==========================================================
    # المطلوب 1: 2u + w
    # ==========================================================
    _cycle(scene, t0, T["a_ask"], [r_u, a_u, r_v, a_v], GOLD_LIGHT, 1.08)
    ask1 = _hud(scene, _boxed(mt("2", r"\mathbf{u}", "+", r"\mathbf{w}", size=40,
                                 colors={0: SCALE_C, 1: U_C, 3: W_C}), GOLD_LIGHT, 0.26, 0.09)
                .move_to([ROW_X, Y_ASK, 0]), z=110)
    cap.set("المطلوب الأول: التركيبة الخطية  2u + w", GOLD_LIGHT, extra=[FadeIn(ask1, shift=UP * 0.12)])

    _wait_until(scene, t0, 44.4)
    cap.set("هنحسبها هندسيًا على الرسم.. وبعدين نترجمها لمعادلات", TEAL)
    scene.play(Indicate(a_u, color=U_C, scale_factor=1.06), run_time=1.0)
    scene.play(Indicate(a_v, color=W_C, scale_factor=1.06), run_time=1.0)

    _wait_until(scene, t0, T["a_stretch"])
    cap.set("الضرب في 2 بيمط u للضعف في نفس اتجاهه", SCALE_C)
    ghost_u = _hud(scene, arrow2(P(0, 0), P(2, 1), U_C, width=3.0), z=3)
    ghost_u.set_opacity(0.3)
    scene.add(ghost_u)
    l_2u = _follow(scene, _vlm("2", r"\mathbf{u}", colors={0: SCALE_C, 1: U_C}), a_u, (0.12, -0.2))

    _wait_until(scene, t0, 58.0)   # "إن الضرب في 2 هيمط المتجه u للضعف"
    scene.play(ku.animate.set_value(2.0), t_u.animate.move_to(P(4, 2) + UR * 0.28),
               FadeOut(l_u), FadeIn(l_2u), run_time=1.6, rate_func=smooth)
    t_u2 = _tag("(4,2)", U_C)
    t_u2.move_to(t_u)
    scene.remove(t_u)
    t_u = _hud(scene, t_u2, z=7)
    scene.add(t_u)
    d4 = _hud(scene, glow_dot(P(4, 2), U_C), z=12)
    scene.play(FadeIn(d4), run_time=0.4)

    _wait_until(scene, t0, 67.0)   # "هينتهي عند النقطة (4 و 2)"
    scene.play(Indicate(t_u, color=U_C, scale_factor=1.3), Indicate(l_2u, color=U_C, scale_factor=1.3), run_time=1.0)

    _cycle(scene, t0, T["a_add"], [a_u, t_u, l_2u], U_C, 1.1)
    cap.set("نجمع w: نحط ديله عند راس 2u", W_C)
    wx, wy = ValueTracker(0.0), ValueTracker(0.0)
    a_v2 = _hud(scene, live_arrow(plane, W_C, (-1, 2), ValueTracker(1.0),
                                  start=lambda: (wx.get_value(), wy.get_value()), width=6.5), z=7)
    a_v2.update()
    scene.add(a_v2)
    _drops(scene, plane, a_v2, W_C, z=3)
    l_v2 = _follow(scene, _vl(r"\mathbf{w}", W_C), a_v2, (0.28, 0.05), frac=0.65)
    l_v2.set_opacity(1.0)
    scene.add(l_v2)
    # النسخة الأصلية تفضل شبحية عند نقطة الأصل، والنسخة الجديدة تتحرك على طول 2u لحد راسه
    scene.play(a_v.animate.set_opacity(0.3), l_v.animate.set_opacity(0.3), run_time=0.3)

    _wait_until(scene, t0, 78.0)   # "إننا هنحط ديل المتجه w عند راس 2u"
    scene.play(wx.animate.set_value(4.0), wy.animate.set_value(2.0), run_time=2.0, rate_func=smooth)

    # الخطوتين: خطوة شمال واتنين فوق
    s1 = _hud(scene, Line(P(4, 2), P(3, 2), color=TEAL, stroke_width=3.4, stroke_opacity=0.8), z=9)
    s2 = _hud(scene, Line(P(3, 2), P(3, 4), color=TEAL, stroke_width=3.4, stroke_opacity=0.8), z=9)
    _wait_until(scene, t0, 83.7)   # "ونمشي خطوة واحدة عكس e1"
    cap.set("نمشي خطوة عكس e₁  (−1e₁)", BASE_C, extra=[Create(s1)], run_time=0.9)

    _wait_until(scene, t0, 86.5)   # "وخطوتين مع e2"
    cap.set("وبعدين خطوتين مع e₂  (+2e₂)", BASE_C, extra=[Create(s2)], run_time=0.9)

    _wait_until(scene, t0, T["a_tip"])
    kr = ValueTracker(1.0)
    a_r = _hud(scene, live_arrow(plane, H_C, (3, 4), kr, width=8.0), z=11)
    t_r = _hud(scene, _tag("(3,4)", H_C, 28).move_to(P(3, 4) + UL * 0.36), z=12)
    d34 = _hud(scene, glow_dot(P(3, 4), H_C, 0.1), z=13)
    _drops(scene, plane, a_r, H_C, z=2)
    l_r = _follow(scene, _vlm("2", r"\mathbf{u}", "+", r"\mathbf{w}", colors={0: SCALE_C, 1: U_C, 3: W_C}),
                  a_r, (0.75, 0.1), z=12, frac=1.0)
    kr.set_value(0.04)
    a_r.update()
    scene.add(a_r)
    scene.play(kr.animate.set_value(1.0), run_time=1.2, rate_func=smooth)
    pulse_ring(scene, P(3, 4), H_C, r=0.9, extra=(FadeIn(d34), FadeIn(t_r), FadeIn(l_r)))
    cap.set("وصلنا للنقطة (3,4)", H_C)

    # ---------- جبريًا ----------
    _wait_until(scene, t0, T["a_alg"])
    cap.clear(run_time=0.6)
    a2 = row(mt("=", "2", "(", "2", E1, "+", "1", E2, ")", "+", "(", "-1", E1, "+", "2", E2, ")", size=32,
                colors={1: SCALE_C, 3: U_C, 4: BASE_C, 6: U_C, 7: BASE_C,
                        11: W_C, 12: BASE_C, 14: W_C, 15: BASE_C}), Y_A)
    scene.play(FadeIn(a2, shift=UP * 0.1), run_time=1.0)
    cap.set("نوزّع الـ 2 جوه مركبات u  (توزيع الضرب القياسي)", SCALE_C)

    _wait_until(scene, t0, 106.7)  # "فتدينا 4e1 + 2e2"
    a2b = row(mt("=", "4", E1, "+", "2", E2, "+", "(", "-1", E1, "+", "2", E2, ")", size=32,
                 colors={1: U_C, 2: BASE_C, 4: U_C, 5: BASE_C, 8: W_C, 9: BASE_C, 11: W_C, 12: BASE_C}), Y_B)
    scene.play(FadeIn(a2b, shift=UP * 0.1), run_time=1.0)
    scene.play(Indicate(VGroup(*[a2b[i] for i in range(1, 6)]), color=U_C, scale_factor=1.08), run_time=1.0)

    _cycle(scene, t0, T["a_alg2"], [a2, a2b], GOLD_LIGHT, 1.05)
    cap.set("نجمع e₁ مع e₁ و e₂ مع e₂  (التبديل والتجميع)", GOLD_LIGHT)

    _wait_until(scene, t0, 123.6)  # "(4 - 1)e1 + (2 + 2)e2"
    a3 = row(mt("=", "(", "4", "-", "1", ")", E1, "+", "(", "2", "+", "2", ")", E2, size=32,
                colors={2: U_C, 4: W_C, 6: BASE_C, 9: U_C, 11: W_C, 13: BASE_C}), Y_C)
    scene.play(FadeIn(a3, shift=UP * 0.1), run_time=1.0)
    rc1 = _hud(scene, SurroundingRectangle(VGroup(*[a3[i] for i in range(1, 7)]), color=GOLD_LIGHT, buff=0.04,
                                           corner_radius=0.1, stroke_width=2.4), z=111)
    scene.play(FadeIn(rc1, scale=0.95), run_time=0.6)

    _wait_until(scene, t0, 130.0)  # "+ (2 + 2)e2"
    rc2 = _hud(scene, SurroundingRectangle(VGroup(*[a3[i] for i in range(8, 14)]), color=GOLD_LIGHT, buff=0.04,
                                           corner_radius=0.1, stroke_width=2.4), z=111)
    scene.play(FadeOut(rc1), FadeIn(rc2, scale=0.95), run_time=0.6)
    scene.wait(2.0)
    scene.play(FadeOut(rc2), run_time=0.5)

    _wait_until(scene, t0, T["a_res"])
    a4 = _hud(scene, _boxed(mt("=", "3", E1, "+", "4", E2, size=40,
                               colors={1: H_C, 2: BASE_C, 4: H_C, 5: BASE_C}), H_C, 0.26, 0.1)
              .move_to([ROW_X, Y_RES1, 0]), z=110)
    scene.play(FadeIn(a4, scale=0.92), Indicate(t_r, color=H_C, scale_factor=1.25), run_time=1.1)

    _wait_until(scene, t0, 140.4)  # "اللي هي بالظبط (3 و 4) زي ما استنتجنا على الرسم"
    cap.set("بالظبط (3,4) على الرسم!", H_C)
    scene.play(Indicate(a_r, color=H_C, scale_factor=1.04), run_time=1.0)
    scene.play(Indicate(a4, color=H_C, scale_factor=1.06), run_time=1.0)

    # ==========================================================
    # المطلوب 2: u - 2w
    # ==========================================================
    _cycle(scene, t0, T["b_ask"], [a_r, a4, t_r], H_C, 1.05)
    cap.clear(run_time=0.5, extra=[
        FadeOut(VGroup(ask1, a_r, t_r, d34, s1, s2, a_v2, l_v2, l_r, l_2u, t_u, d4, ghost_u, a2, a2b, a3, a4)),
        a_v.animate.set_opacity(1.0), l_v.animate.set_opacity(1.0),
    ])
    scene.play(ku.animate.set_value(1.0), run_time=0.9)
    t_u = _hud(scene, _tag("(2,1)", U_C).move_to(P(2, 1) + UR * 0.28), z=7)
    ask2 = _hud(scene, _boxed(mt(r"\mathbf{u}", "-", "2", r"\mathbf{w}", size=40,
                                 colors={0: U_C, 2: SCALE_C, 3: W_C}), GOLD_LIGHT, 0.26, 0.09)
                .move_to([ROW_X, Y_ASK, 0]), z=110)
    scene.play(FadeIn(t_u), FadeIn(l_u), FadeIn(ask2, shift=UP * 0.12), run_time=0.8)
    cap.set("نصعّبها شوية: u − 2w", GOLD_LIGHT)

    _cycle(scene, t0, T["b_note"], [a_u, a_v], GOLD_LIGHT, 1.06)
    eq = _hud(scene, _boxed(mt(r"\mathbf{u}", "-", "2", r"\mathbf{w}", "=", r"\mathbf{u}", "+", "(", "-2", ")",
                               r"\mathbf{w}", size=36,
                               colors={0: U_C, 2: SCALE_C, 3: W_C, 5: U_C, 8: SCALE_C, 10: W_C}),
                     GOLD_BRIGHT, 0.24, 0.09).move_to([ROW_X, Y_ASK, 0]), z=110)
    scene.play(FadeOut(ask2), FadeIn(eq, shift=UP * 0.1), run_time=0.9)
    cap.set("مفيش عملية مستقلة اسمها طرح.. الطرح = جمع على المعكوس", GOLD_BRIGHT)
    _wait_until(scene, t0, 168.0)  # "يعني المعادلة هتكون u + (-2w)"
    scene.play(Indicate(eq, color=GOLD_LIGHT, scale_factor=1.05), run_time=1.2)

    # ---------- w × (-2) : عكس + تمدد ----------
    _cycle(scene, t0, T["b_flip"], [eq], GOLD_LIGHT, 1.05)
    cap.set("السالب بيعكس w 180° والـ 2 بتمط طوله للضعف", W_C)
    ghost_v = _hud(scene, arrow2(P(0, 0), P(-1, 2), W_C, width=3.0), z=3)
    ghost_v.set_opacity(0.3)
    scene.add(ghost_v)
    t_v_old = t_v
    scene.play(FadeOut(t_v_old), run_time=0.3)
    fl = _hud(scene, _boxed(mt(r"\times", "(-2)", size=34, colors={1: SCALE_C}), SCALE_C, 0.3, 0.12)
              .move_to(P(2.4, 3.4)), z=40)
    scene.play(FadeIn(fl, shift=DOWN * 0.1), run_time=0.5)
    # قوس 180° يوضح الانعكاس
    ang_v = float(np.arctan2(2.0, -1.0))
    arc = Arc(radius=0.8, start_angle=ang_v, angle=PI, arc_center=O, color=W_C, stroke_width=3.5)
    arc.add_tip(tip_length=0.16)
    arc.set_fill(opacity=0)
    arc.set_stroke(opacity=0.85)
    arc.tip.set_fill(W_C, opacity=0.9)
    arc_lab = _vl(r"180^\circ", W_C, 24).move_to(O + 1.1 * np.array([np.cos(5 * PI / 6), np.sin(5 * PI / 6), 0.0]))
    _hud(scene, VGroup(arc, arc_lab), z=9)
    l_m2v = _follow(scene, _vlm("-2", r"\mathbf{w}", colors={0: SCALE_C, 1: W_C}), a_v, (0.36, 0.0), frac=0.35)
    scene.play(Create(arc), FadeIn(arc_lab), run_time=1.0)

    _wait_until(scene, t0, 185.8)  # "بعدين الـ 2 هتمط طوله للضعف"
    scene.play(kv.animate.set_value(-2.0), FadeOut(l_v), run_time=2.4, rate_func=smooth)
    scene.play(FadeIn(l_m2v), FadeOut(arc), FadeOut(arc_lab), run_time=0.5)

    _wait_until(scene, t0, 194.0)  # "ويروح لـ (2 و -4)"
    t_v = _hud(scene, _tag("(2,-4)", W_C).move_to(P(2, -4) + RIGHT * 0.62), z=7)
    d24 = _hud(scene, glow_dot(P(2, -4), W_C), z=12)
    scene.play(FadeIn(t_v), FadeIn(d24), run_time=0.5)

    # ---------- نحطه عند راس u ----------
    _wait_until(scene, t0, T["b_slide"])
    cap.set("نحط ديله عند راس u اللي واقف عند (2,1)", U_C)
    sx, sy = ValueTracker(0.0), ValueTracker(0.0)
    a_vs = _hud(scene, live_arrow(plane, W_C, (-1, 2), kv, start=lambda: (sx.get_value(), sy.get_value()),
                                  width=6.5), z=8)
    a_vs.set_opacity(0.0)
    scene.add(a_vs)
    _drops(scene, plane, a_vs, W_C, z=3)
    l_m2v2 = _follow(scene, _vlm("-2", r"\mathbf{w}", colors={0: SCALE_C, 1: W_C}), a_vs, (1.0, -0.1))
    scene.play(a_vs.animate.set_opacity(1.0), a_v.animate.set_opacity(0.0), FadeOut(t_v), FadeOut(d24), FadeOut(fl),
               FadeOut(l_m2v), FadeOut(l_u), FadeIn(l_m2v2), run_time=0.4)
    scene.play(sx.animate.set_value(2.0), sy.animate.set_value(1.0), run_time=1.8, rate_func=smooth)
    # الخطوتين: يمين 2 ونزول 4
    s3 = _hud(scene, Line(P(2, 1), P(4, 1), color=TEAL, stroke_width=3.4, stroke_opacity=0.8), z=9)
    s4 = _hud(scene, Line(P(4, 1), P(4, -3), color=TEAL, stroke_width=3.4, stroke_opacity=0.8), z=9)
    cap.set("نمشي خطوتين مع e₁  (+2e₁)", BASE_C, extra=[Create(s3)], run_time=0.8)
    cap.set("وبعدين ننزل 4 خطوات مع e₂  (−4e₂)", BASE_C, extra=[Create(s4)], run_time=0.8)

    _wait_until(scene, t0, T["b_res"])
    kr2 = ValueTracker(1.0)
    a_r2 = _hud(scene, live_arrow(plane, H_C, (4, -3), kr2, width=8.0), z=11)
    t_r2 = _hud(scene, _tag("(4,-3)", H_C, 28).move_to(P(4, -3) + RIGHT * 0.62 + DOWN * 0.1), z=12)
    d43 = _hud(scene, glow_dot(P(4, -3), H_C, 0.1), z=13)
    _drops(scene, plane, a_r2, H_C, z=2)
    l_r2 = _follow(scene, _vlm(r"\mathbf{u}", "-", "2", r"\mathbf{w}", colors={0: U_C, 2: SCALE_C, 3: W_C}),
                   a_r2, (-0.78, -0.32), z=12, frac=1.0)
    kr2.set_value(0.04)
    a_r2.update()
    scene.add(a_r2)
    scene.play(kr2.animate.set_value(1.0), run_time=1.2, rate_func=smooth)
    pulse_ring(scene, P(4, -3), H_C, r=0.9, extra=(FadeIn(d43), FadeIn(t_r2), FadeIn(l_r2)))
    cap.set("وصلنا لـ \u2066(4,−3)\u2069", H_C)

    # ---------- جبريًا ----------
    _wait_until(scene, t0, T["b_alg"])
    cap.clear(run_time=0.6)

    _wait_until(scene, t0, 212.5)  # "2e1 + 1e2 + (-2) مضروبة في (-1e1 + 2e2)"
    b2r = row(mt("=", "2", E1, "+", "1", E2, "+", "(", "-2", ")", "(", "-1", E1, "+", "2", E2, ")", size=32,
                 colors={1: U_C, 2: BASE_C, 4: U_C, 5: BASE_C, 8: SCALE_C,
                         11: W_C, 12: BASE_C, 14: W_C, 15: BASE_C}), Y_A)
    scene.play(FadeIn(b2r, shift=UP * 0.1), run_time=1.0)
    cap.set("نضرب (−2) في مركبات w الأول", SCALE_C)

    _wait_until(scene, t0, 219.5)
    b2b = row(mt("=", "2", E1, "+", "1", E2, "+", "(", "2", E1, "-", "4", E2, ")", size=32,
                 colors={1: U_C, 2: BASE_C, 4: U_C, 5: BASE_C, 8: W_C, 9: BASE_C, 11: W_C, 12: BASE_C}), Y_B)
    scene.play(FadeIn(b2b, shift=UP * 0.1), run_time=1.0)
    scene.play(Indicate(VGroup(*[b2b[i] for i in range(7, 14)]), color=W_C, scale_factor=1.06), run_time=1.0)

    _wait_until(scene, t0, 223.4)  # "(2 + 2)e1 + (1 - 4)e2"
    b3 = row(mt("=", "(", "2", "+", "2", ")", E1, "+", "(", "1", "-", "4", ")", E2, size=32,
                colors={2: U_C, 4: W_C, 6: BASE_C, 9: U_C, 11: W_C, 13: BASE_C}), Y_C)
    scene.play(FadeIn(b3, shift=UP * 0.1), run_time=1.0)

    _wait_until(scene, t0, 232.2)  # "فالناتج يكون 4e1 - 3e2"
    b4 = _hud(scene, _boxed(mt("=", "4", E1, "-", "3", E2, size=40,
                               colors={1: H_C, 2: BASE_C, 4: H_C, 5: BASE_C}), H_C, 0.26, 0.1)
              .move_to([ROW_X, Y_RES1, 0]), z=110)
    scene.play(FadeIn(b4, scale=0.92), Indicate(t_r2, color=H_C, scale_factor=1.25), run_time=1.1)

    _wait_until(scene, t0, 238.7)  # "وبكده المعادلات بتطلع لنا نفس النتيجة بالظبط"
    cap.set("المعادلات طلّعت نفس النتيجة اللي شفناها على الرسم", TEAL)
    scene.play(Indicate(a_r2, color=H_C, scale_factor=1.04), run_time=1.0)
    scene.play(Indicate(b4, color=H_C, scale_factor=1.06), run_time=1.0)
    pulse_ring(scene, P(4, -3), H_C, r=0.9)
    scene.play(Indicate(t_r2, color=H_C, scale_factor=1.25), run_time=1.0)

    # ---------- إقفال (جوه الـ 3.5 ثواني صمت الأخيرة) ----------
    _wait_until(scene, t0, 245.6)
    gone = VGroup(plane, basis, card, a_u, a_vs, a_v, a_r2, t_r2, d43, t_u, l_m2v2, l_r2, s3, s4,
                  r_u, r_v, b2r, b2b, b3, b4, eq, ghost_v, title)
    cap.clear(extra=[FadeOut(gone)], run_time=1.2)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene03(self)