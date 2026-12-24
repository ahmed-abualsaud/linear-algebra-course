import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from space3d import Space3D, CAM3, FLAT
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C,
    glow_dot, pulse_ring, check_icon,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, _panel, mt, LiveNumber,
    play_chapter_title,
)

# الحلقة 07 — الفصل 5: المثال الثالث — فضاء كثيرات الحدود P₂
#   p(x) = 1 + 2x − x²  (نحاسي)    q(x) = 2 − x + 2x²  (أخضر)    الأساس {1, x, x²}
#   2p + q = 4 + 3x + 0x²  (ذهبي): الحد التربيعي بيلغي نفسه والناتج خط مستقيم... ولسه جوه P₂.

T = {
    "title_end": 3.5,    # نهاية عنوان الفصل وبداية ظهور الرسم واللوحة
    "intro": 10.8,       # "أو زي ما بيسموه: فضاء كثيرات الحدود من الدرجة التانية على الأكثر"
    "defs": 18.3,        # "دلوقتي تخيل إن عندك كثيرتين حدود p و q"
    "curves": 37.3,      # "دول في التفاضل والتكامل بنشوفهم كمنحنيات أو دوال"
    "basis": 49.5,       # "فاكر متجهات الأساس؟ 1، و x، و x²"
    "comps": 60.2,       # "يعني p(x) مركباتها هي (1، 2، -1)"
    "ask": 73.5,         # "دلوقتي تعالى نحسب 2p(x) + q(x)"
    "stretch": 83.8,     # "لما نضرب p(x) في 2.. بنمط المنحنى رأسياً للضعف"
    "calc1": 93.6,       # "فتبقى 2 + 4x - 2x²"
    "add": 100.0,        # "دلوقتي لما نجمع عليه q(x).."
    "calc2": 106.9,      # "يعني بنجمع الثوابت مع بعض.."
    "flat": 128.3,       # "بص بقى كده على الرسمة.. x² لغت بعضها واختفت"
    "line": 141.7,       # "والناتج طلع خط مستقيم 4 + 3x"
    "doubt": 151.5,      # "مش كده درجة المعادلة اتغيرت؟ هل خرجنا برا الفضاء؟"
    "answer": 165.4,     # "الإجابة هي لأ! من الدرجة التانية على الأكثر"
    "member": 173.9,     # "معامل x² فيه هو صفر.. في مستوى x و 1.. (4,3,0) لسه جوه الفضاء"
    "end": 197.2,        # نهاية التسجيل (03:17.2)
}

# إحداثيات الرسم (محورين بمقياسين مختلفين)
OX, OY = -4.8, -0.25
UX, UY = 0.72, 0.09       # خلية الشبكة مربعة: 1 وحدة في x = 8 وحدات في y = 0.72 على الشاشة
XS = np.linspace(-2.0, 4.0, 140)

CARD_C = (3.25, -0.1)
CARD_W, CARD_H = 6.0, 5.7
ROW_X = CARD_C[0]
PC, QC, SC = COPPER_TERRA, W_C, GOLD_BRIGHT


def Pg(x, y):
    return np.array([OX + UX * x, OY + UY * y, 0.0])


def pfun(x):
    return 1 + 2 * x - x ** 2


def qfun(x):
    return 2 - x + 2 * x ** 2


def _tag(txt, color, size=24):
    m = _tex(txt, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


def _build_graph():
    """نفس هوية MachAxes2D (محاور ذهبية بأسهم + شبكة متقطعة + ticks + أرقام) لكن بمقياسين مختلفين للمحورين."""
    g = VGroup()
    x0, x1, y0, y1 = -2.45, 4.85, -17.0, 35.0
    for i in (-2, -1, 1, 2, 3, 4):
        g.add(DashedLine(Pg(i, y0), Pg(i, y1), dash_length=0.08, dashed_ratio=0.55, color=STONE_AXIS,
                         stroke_width=1.25, stroke_opacity=0.9))
    for j in range(-16, 33, 8):
        if j == 0:
            continue
        g.add(DashedLine(Pg(x0, j), Pg(x1, j), dash_length=0.08, dashed_ratio=0.55, color=STONE_AXIS,
                         stroke_width=1.25, stroke_opacity=0.9))
    g.add(Line(Pg(x0, 0), Pg(x1, 0), color=GOLD_LIGHT, stroke_width=2.2, stroke_opacity=0.9))
    g.add(Line(Pg(0, y0), Pg(0, y1), color=GOLD_LIGHT, stroke_width=2.2, stroke_opacity=0.9))

    def head(tip, d):
        d = np.array(d, dtype=float)
        perp = np.array([-d[1], d[0], 0.0])
        base = np.array(tip) - d * 0.20
        return Polygon(np.array(tip), base + perp * 0.075, base - perp * 0.075, color=GOLD_LIGHT,
                       fill_color=GOLD_LIGHT, fill_opacity=0.9, stroke_width=0)
    for tip, d in ((Pg(x0, 0), LEFT), (Pg(x1, 0), RIGHT), (Pg(0, y0), DOWN), (Pg(0, y1), UP)):
        g.add(head(tip, d))
    for i in (-2, -1, 1, 2, 3, 4):
        pt = Pg(i, 0)
        g.add(Line(pt + UP * 0.045, pt + DOWN * 0.045, color=GOLD_LIGHT, stroke_width=1.5, stroke_opacity=0.9))
        g.add(Text(str(i), font_size=17, color=IVORY_WHITE).set_opacity(0.92).next_to(pt, DOWN, buff=0.18))
    for j in (-16, -8, 8, 16, 24, 32):
        pt = Pg(0, j)
        g.add(Line(pt + LEFT * 0.045, pt + RIGHT * 0.045, color=GOLD_LIGHT, stroke_width=1.5, stroke_opacity=0.9))
        g.add(Text(str(j), font_size=17, color=IVORY_WHITE).set_opacity(0.92).next_to(pt, LEFT, buff=0.18))
    g.add(Dot(Pg(0, 0), radius=0.075, color=GOLD_BRIGHT))
    g.add(MathTex("X", color=GOLD_BRIGHT, font_size=24).move_to(Pg(x1, 0) + RIGHT * 0.18))
    g.add(MathTex("Y", color=GOLD_BRIGHT, font_size=24).move_to(Pg(0, y1) + UP * 0.18))
    return g


def _curve(fn, color, width=5.0, z=6):
    c = VMobject()
    c.set_stroke(color, width, 1.0)
    c.set_fill(opacity=0)
    c.set_points_smoothly([Pg(x, fn(x)) for x in XS])
    c.set_z_index(z)

    def upd(m):
        m.set_points_smoothly([Pg(x, fn(x)) for x in XS])

    return c, upd


def play_scene05(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.25, x=-3.2, max_w=6.2, wrap=True)
    L, R = "⁦", "⁩"          # عزل الأرقام/المعادلات عشان ما تتعكسش وسط العربي

    title = play_chapter_title(scene, "الفصل الخامس", "المثال الثالث\nفضاء كثيرات الحدود",
                               hold=1.3, k_in=0.5, t_in=0.8, t_out=0.9)

    graph = _hud(scene, _build_graph(), z=1)
    card = _panel(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                  title="كثيرات الحدود من الدرجة 2 على الأكثر", title_font_size=20)
    card.set_z_index(100)

    def row(m, y, w=5.4):
        _fit(m, w)
        m.move_to([ROW_X, y, 0])
        return _hud(scene, m)

    def _pulse(mobs, color=GOLD_LIGHT, sf=1.15, run=0.9):
        scene.play(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run)

    def _cycle(until, steps, gap=2.6):
        """يملا الفترات الطويلة بإبراز متتابع للعناصر المتكلَّم عنها من غير ما يعدّي until."""
        i = 0
        while scene.time - t0 < until - 1.4 and i < 2:
            mobs, col, sf = steps[i % len(steps)]
            _pulse(mobs, col, sf)
            if scene.time - t0 < until - gap - 0.1:
                scene.wait(gap)
            i += 1
        _wait_until(scene, t0, until)

    def _note(l1, l2, color, y):
        g = VGroup(_fit(_ar(l1, 24, color, True), 5.0), _fit(_ar(l2, 24, color, True), 5.0)).arrange(DOWN, buff=0.12)
        return _hud(scene, _boxed(g, color, 0.24, 0.1).move_to([ROW_X, y, 0]), z=110)

    kp, kq = ValueTracker(1.0), ValueTracker(1.0)     # kp: مط p ، kq: ظهور/حجم q
    tq = ValueTracker(0.0)                            # كام من q اتجمع على 2p
    c_p, up_p = _curve(lambda x: kp.get_value() * pfun(x), PC, 5.5, 7)
    c_q, up_q = _curve(lambda x: qfun(x), QC, 5.5, 6)
    c_s, up_s = _curve(lambda x: tq.get_value() * 2 * pfun(x) + qfun(x), SC, 7.0, 9)
    for c in (c_p, c_q, c_s):
        _hud(scene, c, z=c.z_index)
    c_p.add_updater(up_p)
    c_q.add_updater(up_q)

    def up_s2(m):
        up_s(m)
        m.set_stroke(opacity=float(min(1.0, tq.get_value() * 5.0)))

    c_s.add_updater(up_s2)

    _wait_until(scene, t0, T["title_end"])
    scene.play(FadeIn(graph, shift=UP * 0.1), card.animate_shell(run_time=1.2, show_reflection=False), run_time=1.2)

    # ==========================================================
    # التعريف: أي a + bx + cx² جوه الفضاء (منحنيات تتشكل قدام المشاهد)
    # ==========================================================
    dc = [ValueTracker(0.0), ValueTracker(1.0), ValueTracker(0.0)]
    c_d, up_d = _curve(lambda x: dc[0].get_value() + dc[1].get_value() * x + dc[2].get_value() * x * x,
                       IVORY_WHITE, 4.0, 5)
    c_d.set_stroke(opacity=0.85)
    _hud(scene, c_d, z=5)
    c_d.add_updater(up_d)
    gen = _hud(scene, _boxed(_tex(r"a + bx + cx^2", 36, BASE_C), BASE_C, 0.28, 0.1).move_to([ROW_X, 1.35, 0]), z=110)
    scene.play(FadeIn(c_d), FadeIn(gen, shift=UP * 0.1), run_time=0.8)
    sets = [(3, 0, 0), (1, -2, 1.5), (2, 3, -1), (0, 0, 2), (4, -1, -1), (0, 1, 0)]
    for k_, st in enumerate(sets):
        if k_ == 2:
            _wait_until(scene, t0, T["intro"])
            cap.set("فضاء كثيرات الحدود من الدرجة الثانية على الأكثر", GOLD_LIGHT)
        if scene.time - t0 > T["defs"] - 2.4:
            break
        rt = 1.4 if k_ != 1 else max(0.9, T["intro"] - (scene.time - t0) - 0.4)
        scene.play(*[dc[i].animate.set_value(st[i]) for i in range(3)], run_time=rt, rate_func=smooth)
        if scene.time - t0 < T["defs"] - 1.0:
            scene.wait(0.4)
    _wait_until(scene, t0, T["defs"])

    r_p = row(mt("p(x)", "=", "1", "+", "2", "x", "+", "(-1)", "x^2", size=34,
                 colors={0: PC, 2: PC, 4: PC, 5: BASE_C, 7: PC, 8: BASE_C}), 1.68)
    r_q = row(mt("q(x)", "=", "2", "+", "(-1)", "x", "+", "2", "x^2", size=34,
                 colors={0: QC, 2: QC, 4: QC, 5: BASE_C, 7: QC, 8: BASE_C}), 1.05)

    _wait_until(scene, t0, 21.5)   # "الأولى اسمها p(x) وبتساوي 1 + 2x - x²"
    scene.play(FadeOut(gen), FadeIn(r_p, shift=UP * 0.12),
               *[dc[i].animate.set_value((1, 2, -1)[i]) for i in range(3)], run_time=1.4, rate_func=smooth)

    _wait_until(scene, t0, 29.2)   # "والتانية q(x) وبتساوي 2 - x + 2x²"
    scene.play(FadeIn(r_q, shift=UP * 0.12),
               *[dc[i].animate.set_value((2, -1, 2)[i]) for i in range(3)], run_time=1.4, rate_func=smooth)
    _cycle(T["curves"], [([r_p], PC, 1.06), ([r_q], QC, 1.06)])

    cap.set("في التفاضل والتكامل دول منحنيات.. ودوال", STONE_AXIS)
    scene.play(FadeOut(c_d), Create(c_p), run_time=1.3)
    c_d.clear_updaters()
    scene.play(Create(c_q), run_time=1.3)
    t_p = _hud(scene, _tag("p", PC, 30).move_to(Pg(4.0, pfun(4.0)) + RIGHT * 0.3), z=12)
    t_q = _hud(scene, _tag("q", QC, 30).move_to(Pg(4.0, qfun(4.0)) + RIGHT * 0.3), z=12)
    scene.play(FadeIn(t_p), FadeIn(t_q), run_time=0.5)
    _cycle(T["basis"], [([t_p, r_p], PC, 1.4), ([t_q, r_q], QC, 1.4)])

    # ---------- الأساس + الانتقال السريع لفضاء المعاملات 3D ----------
    basis = _hud(scene, _boxed(VGroup(
        _fit(_ar("متجهات الأساس", 22, GOLD_LIGHT, True), 2.2),
        _tex(r"\{\,1,\ x,\ x^2\,\}", 34, BASE_C)).arrange(LEFT, buff=0.3), BASE_C, 0.26, 0.09)
        .move_to([ROW_X, 0.3, 0]), z=110)
    cap.set("في الجبر الخطي: كثيرات الحدود دي متجهات.. وأساسها الدوال البسيطة 1 و x و x²", BASE_C,
            extra=[FadeIn(basis, shift=UP * 0.1)])

    PVIEW = (62 * DEGREES, -40 * DEGREES)    # زاوية واضحة لـ p (اللي تحت الأرضية)
    QVIEW = (68 * DEGREES, -14 * DEGREES)    # زاوية واضحة لـ q (اللي فوق)
    sp = Space3D(scene, (-6.6, -0.5, -2.65, 3.6), views=(PVIEW, QVIEW))
    ax = sp.axes
    ax.face_camera(scene)
    g2d = VGroup(graph, c_p, c_q, t_p, t_q)

    _wait_until(scene, t0, 52.5)   # "أهو هنا متجهات الأساس هي الدوال البسيطة دي: 1، و x، و x²"
    cap.set("كل كثيرة حدود هي نقطة في فضاء ثلاثي.. محاوره معاملات %s1%s و %sx%s و %sx²%s" % (L, R, L, R, L, R), BASE_C)
    pulse_ring(scene, np.array([-3.0, 0.4, 0.0]), BASE_C, r=2.0, run_time=0.6)
    scene.move_camera(**CAM3, added_anims=[FadeOut(g2d, scale=0.8), ax.get_creation_animation(), FadeIn(sp.names)],
                      run_time=2.5)

    v_p = row(mt("p", r"\;\longleftrightarrow\;", "(", "1", ",", "2", ",", "-1", ")", size=34,
                 colors={0: PC, 3: PC, 5: PC, 7: PC}), -0.5)
    v_q = row(mt("q", r"\;\longleftrightarrow\;", "(", "2", ",", "-1", ",", "2", ")", size=34,
                 colors={0: QC, 3: QC, 5: QC, 7: QC}), -1.2)
    scene.play(FadeIn(v_p, shift=UP * 0.1), FadeIn(v_q, shift=UP * 0.1), run_time=0.6)
    scene.move_camera(**sp.view(*PVIEW), run_time=1.4)

    SPOT_PHI, SPOT_ZOOM = 72 * DEGREES, 1.65
    SPOT_D = -0.35

    def _spot_kwargs():
        """الرسمة تتمركز على مركز الصندوق (فيدور حواليه التدوير) وتتكبّر شوية."""
        B = sp.P((3.5, 0.0, 0.5))
        dz = SPOT_D / np.sin(SPOT_PHI)
        return dict(phi=SPOT_PHI, theta=CAM3["theta"], zoom=SPOT_ZOOM, frame_center=B - np.array([0.0, 0.0, dz]))

    def _spin_until(t_abs, rate=0.15):
        """تدوير الكاميرا في اتجاه عقارب الساعة (الرسمة بتلف) لحد زمن معيّن."""
        scene.begin_ambient_camera_rotation(rate=rate)
        _wait_until(scene, t0, t_abs)
        scene.stop_ambient_camera_rotation()

    def _vec3d(v, col, name, row_m, parts, tag_off, offs=((0.0, 0.12), (0.14, -0.06), (0.15, 0.0))):
        """المركبات بتطير من الصف للمحاور وتتحول لمسار ثم سهم المتجه."""
        segs, dots, pts = sp.walk(v, col)
        items = [*segs, *dots]
        for i in range(3):
            val = v[i]
            tg = _tag(str(val), col, 26)
            sp.pin_seg(tg, pts[i], pts[i + 1], np.array(offs[i]))
            orb = row_m[parts[i]].copy()
            _hud(scene, orb, z=120)
            scene.add(orb)
            s2 = sp.screen_of(tuple((np.array(pts[i]) + np.array(pts[i + 1])) / 2))
            tgt = s2 + sp.seg_offset(pts[i], pts[i + 1], np.array(offs[i]))
            tgt3 = np.array([tgt[0], tgt[1], 0.0])
            scene.play(orb.animate(path_arc=0.8).move_to(tgt3).scale(1.1), run_time=0.55, rate_func=smooth)
            scene.play(Create(segs[i]), FadeIn(dots[i], scale=0.4), FadeIn(tg), FadeOut(orb), run_time=0.45)
            items.append(tg)
        ar = sp.arrow(v, col)
        scene.add(ar.mob)
        scene.play(ar.g.animate.set_value(1.0), run_time=0.8, rate_func=smooth)
        tag = _tag(name, col, 32)
        sp.pin(tag, sp.P(v), *tag_off)
        scene.play(FadeIn(tag, scale=0.6), run_time=0.4)
        items += [ar.mob, tag]
        return items

    _wait_until(scene, t0, T["comps"])   # "يعني p(x) مركباتها هي (1، 2، -1)"
    cap.set("p تتحول للنقطة %s(1,2,−1)%s" % (L, R), PC)
    it_p = _vec3d((1, 2, -1), PC, "p", v_p, (3, 5, 7), (0.13, -0.12))

    scene.move_camera(**sp.view(*QVIEW), run_time=1.4)
    _wait_until(scene, t0, 66.4)   # "و q(x) مركباتها هي (2، -1، 2)"
    cap.set("وq هي النقطة %s(2,−1,2)%s فوق الأرضية" % (L, R), QC)
    it_q = _vec3d((2, -1, 2), QC, "q", v_q, (3, 5, 7), (0.12, 0.13),
                  offs=((-0.15, -0.06), (0.15, -0.05), (0.15, 0.0)))

    grp3d = VGroup(ax, sp.names, *it_p, *it_q)
    scene.move_camera(phi=0, theta=-90 * DEGREES, zoom=1.0, frame_center=ORIGIN,
                      added_anims=[FadeOut(grp3d), FadeIn(g2d)], run_time=1.8)

    # ==========================================================
    # 2p + q
    # ==========================================================
    _wait_until(scene, t0, T["ask"])
    ask = _hud(scene, _boxed(mt("2", "p", "+", "q", size=42, colors={0: SCALE_C, 1: PC, 3: QC}),
                             GOLD_LIGHT, 0.24, 0.08).move_to([ROW_X, -2.15, 0]), z=110)
    cap.set("نحسب  %s2p(x) + q(x)%s  وبعدين نشوف شكله على الرسم" % (L, R), GOLD_LIGHT,
            extra=[FadeIn(ask, shift=UP * 0.12)])
    _cycle(T["stretch"], [([ask[1][1], v_p], PC, 1.2), ([ask[1][3], v_q], QC, 1.2), ([ask[1][0]], SCALE_C, 1.4)])

    cap.set("الضرب في 2 = مط المنحنى رأسيًا للضعف", SCALE_C)
    ghost_p = VMobject()
    ghost_p.set_points_smoothly([Pg(x, pfun(x)) for x in XS])
    ghost_p.set_stroke(PC, 2.5, 0.28).set_fill(opacity=0)
    _hud(scene, ghost_p, z=4)
    scene.add(ghost_p)
    x_arrows = VGroup(*[
        Arrow(Pg(x, pfun(x)), Pg(x, 2 * pfun(x)), buff=0, color=SCALE_C, stroke_width=3.0, tip_length=0.12,
              max_tip_length_to_length_ratio=0.5).set_opacity(0.9)
        for x in (-1.6, -1.2, 3.2, 3.8)
        if abs(pfun(x)) > 2.5
    ])
    _hud(scene, x_arrows, z=8)

    _wait_until(scene, t0, 88.5)   # "إننا بنمط المنحنى بتاعها رأسياً للضعف"
    scene.play(kp.animate.set_value(2.0), FadeIn(x_arrows), run_time=2.0, rate_func=smooth)
    scene.play(FadeOut(x_arrows), run_time=0.4)
    t_2p = _hud(scene, _tag("2p", PC, 30).move_to(Pg(4.0, 2 * pfun(4.0)) + RIGHT * 0.36), z=12)
    scene.play(FadeOut(t_p), FadeIn(t_2p), run_time=0.4)

    _wait_until(scene, t0, T["calc1"])
    cap.clear(extra=[FadeOut(VGroup(basis, v_p, v_q, ask))], run_time=0.7)
    k1 = row(mt("2", "p", "=", "2", "+", "4", "x", "+", "(-2)", "x^2", size=34,
                colors={0: SCALE_C, 1: PC, 3: PC, 5: PC, 6: BASE_C, 8: PC, 9: BASE_C}), 0.4)
    scene.play(FadeIn(k1, shift=UP * 0.12), run_time=0.9)
    _cycle(T["add"], [([r_p[2], k1[3]], PC, 1.35), ([r_p[4], k1[5]], PC, 1.35),
                      ([r_p[7], r_p[8], k1[8], k1[9]], PC, 1.3)])

    # ---------- نجمع q: شرايط رأسية ----------
    cap.set("نجمع q: كل معامل مع معامل نفس متجه الأساس", W_C)
    bar_xs = np.linspace(-1.9, 3.9, 30)
    bars_c, bars_t, dots = VGroup(), VGroup(), VGroup()
    for x in bar_xs:
        bc = Line(Pg(x, 0), Pg(x, 2 * pfun(x)), color=PC, stroke_width=2.4, stroke_opacity=0.55)
        bt = Line(Pg(x + 0.045, 0), Pg(x + 0.045, qfun(x)), color=QC, stroke_width=3.0, stroke_opacity=0.9)

        def upd_t(m, x=x):
            t = tq.get_value()
            off = 0.045 * (1 - t)
            a = Pg(x + off, t * 2 * pfun(x))
            b = Pg(x + off, t * 2 * pfun(x) + qfun(x))
            if np.linalg.norm(b - a) < 1e-3:
                b = a + np.array([0, 1e-3, 0])
            m.put_start_and_end_on(a, b)

        bt.add_updater(upd_t)
        d = Dot(Pg(x, qfun(x)), radius=0.045, color=SC)

        def upd_d(m, x=x):
            m.move_to(Pg(x + 0.045 * (1 - tq.get_value()), tq.get_value() * 2 * pfun(x) + qfun(x)))
            m.set_opacity(0.0 if tq.get_value() < 0.01 else 1.0)

        d.add_updater(upd_d)
        bars_c.add(bc)
        bars_t.add(bt)
        dots.add(d)
    _hud(scene, bars_c, z=5)
    _hud(scene, bars_t, z=5)
    _hud(scene, dots, z=10)
    scene.play(LaggedStart(*[Create(b) for b in bars_c], lag_ratio=0.06), run_time=1.4)
    scene.play(LaggedStart(*[FadeIn(b) for b in bars_t], lag_ratio=0.05), run_time=1.1)
    scene.add(dots, c_s)

    # ---------- لحظة الفصل: 2p + t·q ----------
    _wait_until(scene, t0, T["calc2"])
    k2a = row(mt("2", "p", "+", "q", "=", "(", "2", "+", "2", ")", "+", "(", "4", "+", "(-1)", ")", "x", size=30,
                 colors={0: SCALE_C, 1: PC, 3: QC, 6: PC, 8: QC, 12: PC, 14: QC, 16: BASE_C}), -0.25)
    k2b = row(mt("+", "(", "-2", "+", "2", ")", "x^2", size=30,
                 colors={2: PC, 4: QC, 6: BASE_C}), -0.8)
    cap.set("نجمع الثوابت 2 مع 2.. ومعامل x هو 4 ناقص 1.. ومعامل x² هو ناقص 2 مع 2", GOLD_LIGHT,
            extra=[FadeIn(k2a, shift=UP * 0.12), FadeIn(k2b, shift=UP * 0.12)])

    _wait_until(scene, t0, 109.5)   # "اللي هما 2 زائد 2 يساوي 4"
    _pulse([k2a[6], k2a[8]], GOLD_LIGHT, 1.35, run=0.8)
    _wait_until(scene, t0, 115.0)   # "4 ناقص 1 يساوي 3x"
    _pulse([k2a[12], k2a[14]], GOLD_LIGHT, 1.35, run=0.8)
    _wait_until(scene, t0, 122.0)   # "سالب 2 زائد 2 يساوي صفر x²"
    _pulse([k2b[2], k2b[4]], GOLD_BRIGHT, 1.25, run=0.8)

    _wait_until(scene, t0, T["flat"])
    cap.set("الخطوط الخضرا بتنزلق فوق البرتقالي.. وx² بتلغي نفسها!", GOLD_BRIGHT)
    _wait_until(scene, t0, 133.3)   # "لما المنحنى الأولاني اتمدد واتجمع على المنحنى التاني"
    scene.play(tq.animate.set_value(1.0), c_p.animate.set_stroke(opacity=0.3), c_q.animate.set_stroke(opacity=0.3),
               t_2p.animate.set_opacity(0.4), t_q.animate.set_opacity(0.4), run_time=4.5, rate_func=smooth)
    scene.play(Indicate(k2b, color=GOLD_BRIGHT, scale_factor=1.12), run_time=0.8)

    _wait_until(scene, t0, T["line"])
    k3 = _hud(scene, _boxed(mt("=", "4", "+", "3", "x", "+", "0", "x^2", size=40,
                               colors={1: H_C, 3: H_C, 4: BASE_C, 6: H_C, 7: BASE_C}), H_C, 0.22, 0.08)
              .move_to([ROW_X, -1.55, 0]), z=110)
    t_line = _hud(scene, _tag("4 + 3x", SC, 32).move_to(Pg(4.0, 16.0) + RIGHT * 0.62), z=14)
    scene.play(FadeIn(k3, scale=0.92), FadeIn(t_line), run_time=1.0)
    cap.set("الناتج خط مستقيم:  %s4 + 3x%s" % (L, R), SC)
    _cycle(T["doubt"], [([k3], H_C, 1.06), ([t_line], SC, 1.3)])

    # ---------- الشك: خرجنا من الفضاء؟ ----------
    q_mark = _note("الدرجة اتغيرت من 2 لـ 1", "هل خرجنا برا الفضاء؟", ERR_RED, -1.6)
    cap.set("طيب مش كده الدرجة اتغيرت؟ هل خرجنا برا الفضاء؟", ERR_RED,
            extra=[FadeOut(VGroup(k1, k2a, k2b)), k3.animate.move_to([ROW_X, -0.15, 0]),
                   FadeIn(q_mark, shift=UP * 0.1)])
    _cycle(T["answer"], [([q_mark], ERR_RED, 1.05), ([k3], H_C, 1.05)])

    ok_mark = _note("لأ! الفضاء بتاع الدرجة الثانية", "على الأكثر", TEAL, -1.6)
    cap.set("الفضاء اسمه: من الدرجة التانية على الأكثر.. ومعامل x² = 0 مسموح", TEAL,
            extra=[FadeOut(q_mark), FadeIn(ok_mark, shift=UP * 0.1)])
    _cycle(T["member"], [([ok_mark], TEAL, 1.05), ([k3[1][6], k3[1][7]], GOLD_BRIGHT, 1.2)])

    # ==========================================================
    # الخاتمة في فضاء المعاملات: 2p + q = (4,3,0) على المستوى z = 0
    # ==========================================================
    vec = _hud(scene, _boxed(mt(r"(4,\,3,\,0)", r"\in", r"\mathcal{P}_2", size=38,
                                colors={0: H_C, 2: GOLD_BRIGHT}), TEAL, 0.24, 0.08).move_to([ROW_X, -1.6, 0]), z=112)
    cap.set("%s(4,3,0)%s لسه جوه نفس الفضاء تمامًا!" % (L, R), H_C,
            extra=[FadeOut(ok_mark), FadeIn(vec, scale=0.92)], run_time=0.7)

    for m in (c_p, c_q, c_s, *bars_t, *dots):
        m.clear_updaters()
    left2d = VGroup(graph, c_p, c_q, c_s, ghost_p, bars_c, bars_t, dots, t_2p, t_q, t_line)
    pulse_ring(scene, np.array([-3.0, 0.4, 0.0]), GOLD_BRIGHT, r=2.0, run_time=0.6)
    scene.move_camera(**CAM3, added_anims=[FadeOut(left2d, scale=0.85),
                                           ax.get_creation_animation(), FadeIn(sp.names)], run_time=2.5)

    _wait_until(scene, t0, 179.3)   # "فبقى موجود في مستوى متجهات الأساس x و 1 داخل فضاء كثيرات الحدود"
    plane = sp.floor_plane(SC, 0.16)
    pl_tag = VGroup(_ar("المستوى", 19, SC, True), _ar("معامل x² = 0", 19, SC, True)).arrange(DOWN, buff=0.05)
    sp.pin(pl_tag, sp.P((5.5, -3.4, 0)), 0.0, -0.4)
    cap.set("المستوى %sz = 0%s: مستوى متجهات الأساس %s1%s و %sx%s" % (L, R, L, R, L, R), SC,
            extra=[FadeIn(plane), FadeIn(pl_tag, shift=UP * 0.1)], run_time=0.9)

    ap = sp.arrow((2, 4, -2), PC)          # g = 0.5 => السهم p نفسه (1,2,−1)
    aq = sp.arrow((2, -1, 2), QC)
    scene.add(ap.mob, aq.mob)
    scene.play(ap.g.animate.set_value(0.5), aq.g.animate.set_value(1.0), run_time=1.1, rate_func=smooth)
    tp = _tag("p", PC, 30)
    sp.pin(tp, sp.P((1, 2, -1)), 0.28, -0.22)
    tq_ = _tag("q", QC, 30)
    sp.pin(tq_, sp.P((2, -1, 2)), 0.26, 0.24)
    scene.play(FadeIn(tp, scale=0.6), FadeIn(tq_, scale=0.6), run_time=0.4)

    g2 = _tag("2p", PC, 30)
    sp.pin(g2, sp.P((2, 4, -2)), 0.04, -0.4)
    scene.play(ap.g.animate.set_value(1.0), FadeOut(tp), run_time=1.2, rate_func=smooth)
    scene.play(FadeIn(g2, scale=0.6), run_time=0.35)

    ghost_q = DashedLine(sp.P((0, 0, 0)), sp.P((2, -1, 2)), color=QC, stroke_width=2.5, dash_length=0.12)
    ghost_q.set_stroke(opacity=0.35)
    ghost_q.set_shade_in_3d(True)
    scene.add(ghost_q)
    aq.delta = sp.P((2, 4, -2)) - sp.P((0, 0, 0))
    scene.play(FadeOut(tq_), aq.t.animate.set_value(1.0), run_time=1.4, rate_func=smooth)
    g3 = _tag("q", QC, 30)
    sp.pin(g3, sp.P((3.6, 3.2, -0.4)), 0.2, -0.04)
    scene.play(FadeIn(g3, scale=0.6), run_time=0.35)

    _wait_until(scene, t0, 186.6)   # "فالمتجه (4، 3، 0) لسه موجود جوه نفس فضاء المتجهات وما خرجش منه"
    cap.set("الناتج %s(4,3,0)%s على المستوى — لسه جوه الفضاء!" % (L, R), SC)
    a4 = sp.arrow((4, 3, 0), SC, width=7.0)
    scene.add(a4.mob)
    scene.play(a4.g.animate.set_value(1.0), run_time=1.3, rate_func=smooth)
    g4 = _tag("2p + q", SC, 32)
    sp.pin(g4, sp.P((4, 3, 0)), 0.55, 0.28)
    tip_dot = Dot3D(sp.P((4, 3, 0)), radius=0.07, color=SC)
    scene.play(FadeIn(g4, scale=0.6), FadeIn(tip_dot, scale=0.3), run_time=0.45)
    _sx = sp.screen_of((4, 3, 0))
    pulse_ring(scene, np.array([_sx[0], _sx[1], 0.0]), SC, r=0.9, run_time=0.7)

    cap.clear(run_time=0.4)
    panelB = [card, r_p, r_q, k3, vec]
    scene.move_camera(**_spot_kwargs(), added_anims=[FadeOut(m) for m in panelB], run_time=1.8)
    _spin_until(194.8)

    # ---------- إقفال (جوه الـ 2.5 ثانية صمت الأخيرة) ----------
    gone = VGroup(title, ax, sp.names, ap.mob, aq.mob, ghost_q, a4.mob, g2, g3, g4, tip_dot,
                  plane, pl_tag)
    scene.play(FadeOut(gone), run_time=1.1)
    for m in (sp.names, g2, g3, g4, pl_tag):
        m.clear_updaters()
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES, zoom=1.0, frame_center=ORIGIN)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene05(self)