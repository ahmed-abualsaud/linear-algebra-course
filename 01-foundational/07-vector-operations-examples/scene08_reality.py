import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from common.mobjects.airplane import make_airplane
from common.mobjects.time_slider import MachTimeSlider
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C, ODOT_C,
    Plane2D, arrow2, glow_dot, pulse_ring,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, _panel, mt, LiveNumber,
    play_chapter_title,
)

# الحلقة 07 — الفصل 8: لمحة من الواقع — أين نرى هذا في التكنولوجيا؟
#   أ) الطيارة: المحرك بيدفع p ، الرياح w ، المسار الفعلي = p + w ؛ ولما المحرك يتضاعف: 2p + w.
#   ب) أيقونات (أنيميشن / ألعاب / ذكاء اصطناعي) + التركيبة الخطية الشهيرة (1−t)u + t v.

T = {
    "title_end": 3.5,    # نهاية عنوان الفصل
    "plane": 24.5,       # "يعني مثلاً الطيارة اللي اتكلمنا عنها في الحلقة 3 و 4"
    "p": 30.5,           # "لو المحرك بتاعها بيدفعها بمتجه p"
    "w": 33.3,           # "والرياح بتأثر عليها بمتجه w"
    "sum": 37.0,         # "فمسارها الحقيقي هو جمع المتجهين p + w"
    "double": 43.3,      # "ولو الطيار زوّد قوة المحرك للضعف"
    "newpath": 46.9,     # "فالمسار الجديد ببساطة هيكون 2p + w"
    "bridge": 52.3,      # تنظيف مشهد الطيارة قبل الانتقال
    "setup": 53.5,       # "وحتى الأنيميشن.. وحركة الشخصيات في الألعاب.. ودمج الصفات في الذكاء الاصطناعي"
    "morph": 67.2,       # "والتركيبة دي هي (1−t)u + tv.. بتنقلك بنعومة من u لـ v"
    "end": 86.0,         # نهاية التسجيل (01:26.0)
}

CARD_C = (3.45, -0.1)
CARD_W, CARD_H = 5.8, 5.7
ROW_X = CARD_C[0]
WIND_C = "#7FD1FF"
S0 = np.array([-5.0, 1.2, 0.0])
PV = np.array([2.0, 0.0, 0.0])          # متجه المحرك p (بوحدات الشاشة)
WV = np.array([0.8, -1.5, 0.0])         # متجه الرياح w


def _tag(txt, color, size=26):
    m = _tex(txt, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


def vec_arrow(start_fn, end_fn, color, width=6.0, z=8, tip=0.2, grow=None):
    a = arrow2(start_fn(), end_fn(), color, width=width, tip=tip, z=z)

    def upd(m):
        s_, e_ = start_fn(), end_fn()
        if grow is not None:
            e_ = s_ + (e_ - s_) * grow.get_value()
        L = np.linalg.norm(e_ - s_)
        if L < 0.12:
            e_ = s_ + np.array([0.12, 0, 0]) if L < 1e-6 else s_ + (e_ - s_) / L * 0.12
        m.become(arrow2(s_, e_, color, width=width, tip=tip, z=z))
        m.set_opacity(0.0 if L < 0.08 else 1.0)

    a.add_updater(upd)
    return a


L_, R_ = "\u2066", "\u2069"


# ---------------------------------------------------------------- أيقونات (بالكود)
def icon_game(s=1.0):
    body = RoundedRectangle(corner_radius=0.22 * s, width=0.95 * s, height=0.46 * s, stroke_color=GOLD_LIGHT,
                            stroke_width=2.6, fill_color=BG_CARD, fill_opacity=1.0)
    gl = Circle(radius=0.17 * s, stroke_color=GOLD_LIGHT, stroke_width=2.6, fill_color=BG_CARD, fill_opacity=1.0)
    gr = gl.copy()
    gl.move_to(body.get_center() + np.array([-0.32 * s, -0.17 * s, 0]))
    gr.move_to(body.get_center() + np.array([0.32 * s, -0.17 * s, 0]))
    cover = RoundedRectangle(corner_radius=0.2 * s, width=0.9 * s, height=0.42 * s, stroke_width=0,
                             fill_color=BG_CARD, fill_opacity=1.0).move_to(body)
    dpad = VGroup(Rectangle(width=0.2 * s, height=0.06 * s, stroke_width=0, fill_color=GOLD_BRIGHT, fill_opacity=1),
                  Rectangle(width=0.06 * s, height=0.2 * s, stroke_width=0, fill_color=GOLD_BRIGHT, fill_opacity=1))
    dpad.move_to(body.get_center() + np.array([-0.27 * s, 0.0, 0]))
    b1 = Dot(radius=0.05 * s, color=COPPER_TERRA).move_to(body.get_center() + np.array([0.22 * s, 0.05 * s, 0]))
    b2 = Dot(radius=0.05 * s, color=TEAL).move_to(body.get_center() + np.array([0.34 * s, -0.04 * s, 0]))
    return VGroup(gl, gr, body, cover, dpad, b1, b2)


def icon_anim(s=1.0):
    arc = VMobject().set_points_smoothly([np.array([-0.4 * s + 0.2 * i * s, -0.1 * s + 0.26 * s * np.sin(i * 0.8), 0])
                                          for i in range(5)])
    arc.set_stroke(STONE_AXIS, 1.6, 0.8).set_fill(opacity=0)
    dots = VGroup()
    for i in range(5):
        p = np.array([-0.4 * s + 0.2 * i * s, -0.1 * s + 0.26 * s * np.sin(i * 0.8), 0])
        t = i / 4.0
        d = Circle(radius=(0.07 + 0.05 * t) * s, stroke_color=interpolate_color(ManimColor(U_C), ManimColor(W_C), t),
                   stroke_width=2.2, fill_color=interpolate_color(ManimColor(U_C), ManimColor(W_C), t),
                   fill_opacity=0.85 if i in (0, 4) else 0.2).move_to(p)
        dots.add(d)
    return VGroup(arc, dots)


def icon_ai(s=1.0):
    layers = [(-0.36, [0.2, -0.2]), (0.0, [0.3, 0.0, -0.3]), (0.36, [0.2, -0.2])]
    nodes = []
    for x, ys in layers:
        nodes.append([np.array([x * s, y * s, 0]) for y in ys])
    links = VGroup()
    for a, b in zip(nodes[:-1], nodes[1:]):
        for p in a:
            for q in b:
                links.add(Line(p, q, color=STONE_AXIS, stroke_width=1.2, stroke_opacity=0.8))
    dots = VGroup()
    cols = (U_C, GOLD_BRIGHT, W_C)
    for li, layer in enumerate(nodes):
        for p in layer:
            dots.add(Dot(p, radius=0.065 * s, color=cols[li]))
    return VGroup(links, dots)


def _shape(n=60, kind="circle"):
    th = np.linspace(0, TAU, n, endpoint=False) + PI / 2
    if kind == "circle":
        r = np.full(n, 0.85)
    else:
        r = 0.48 + 0.52 * (np.abs(np.cos(5 * (th - PI / 2) / 2.0)) ** 1.6)
    return np.stack([r * np.cos(th), r * np.sin(th), np.zeros(n)], axis=1)


def play_scene08(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.25, x=-3.2, max_w=6.2, wrap=True)

    title = play_chapter_title(scene, "الفصل الثامن", "لمحة من الواقع\nأين نرى هذا في التكنولوجيا؟",
                               hold=1.3, k_in=0.5, t_in=0.8, t_out=0.9)

    card = _panel(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                  title="الطيارة + الرياح", title_font_size=20)

    # ---------- خلفية: خطوط رياح بتجري ----------
    rng = np.random.RandomState(5)
    wdir = WV / np.linalg.norm(WV)
    streaks = VGroup()
    X_MAX = CARD_C[0] - CARD_W / 2 - 0.3          # الرياح ما تعدّيش حرف الكارت الرأسي

    def fade_at_edge(ln):
        """الخط يتلاشى تدريجيًا وهو بيقرّب من الحد بدل ما يختفي فجأة."""
        ln.set_stroke(opacity=ln.base_op * float(np.clip((X_MAX - ln.get_right()[0]) / 0.7, 0.0, 1.0)))

    for _ in range(18):
        p = np.array([rng.uniform(-6.4, X_MAX - 0.4), rng.uniform(-2.3, 2.3), 0.0])
        ln = Line(p, p + wdir * rng.uniform(0.35, 0.7), color=WIND_C, stroke_width=rng.uniform(1.2, 2.2),
                  stroke_opacity=rng.uniform(0.12, 0.28))
        ln.speed = rng.uniform(0.7, 1.3)
        ln.base_op = ln.get_stroke_opacity()
        fade_at_edge(ln)
        streaks.add(ln)

    def streak_upd(m, dt):
        for ln in m:
            ln.shift(wdir * ln.speed * 0.9 * dt)
            c = ln.get_center()
            if ln.get_right()[0] >= X_MAX or c[1] < -2.45:
                nx = rng.uniform(-6.6, -2.0) if rng.rand() < 0.5 else rng.uniform(-6.4, X_MAX - 0.4)
                ln.move_to(np.array([nx, 2.5 if rng.rand() < 0.7 else rng.uniform(-1.0, 2.3), 0.0]))
            fade_at_edge(ln)

    streaks.add_updater(streak_upd)
    _hud(scene, streaks, z=0)

    # ---------- الطيارة والمتجهات ----------
    def _pulse(mobs, color=GOLD_LIGHT, sf=1.18, run=0.9):
        scene.play(*[Indicate(m, color=color, scale_factor=sf) for m in mobs], run_time=run)

    def _cycle(until, steps, gap=2.6):
        """يملا الفترات الطويلة بحركات تعبّر عن الكلام من غير ما يعدّي until."""
        until = T[until] if isinstance(until, str) else until
        i = 0
        while scene.time - t0 < until - 1.4 and i < 2:
            steps[i % len(steps)]()
            if scene.time - t0 < until - gap - 0.1:
                scene.wait(gap)
            i += 1
        _wait_until(scene, t0, until)

    kp = ValueTracker(1.0)       # قوة المحرك
    al = ValueTracker(0.0)       # تقدم الطيارة على المسار
    plane = make_airplane(scale=0.5)
    plane.set_pose(S0, 0.0)
    res = lambda: PV * kp.get_value() + WV

    def plane_upd(m):
        m.set_pose(S0 + res() * al.get_value(), 0.0)

    plane.add_updater(plane_upd)
    _hud(scene, plane, z=30)

    g_p, g_w, g_r = ValueTracker(0.0), ValueTracker(0.0), ValueTracker(0.0)
    a_p = vec_arrow(lambda: S0, lambda: S0 + PV * kp.get_value(), COPPER_TERRA, 7.0, z=20, grow=g_p)
    a_w = vec_arrow(lambda: S0 + PV * kp.get_value(), lambda: S0 + PV * kp.get_value() + WV, WIND_C, 7.0, z=20, grow=g_w)
    a_r = vec_arrow(lambda: S0, lambda: S0 + res(), GOLD_BRIGHT, 8.5, z=22, grow=g_r)
    for a in (a_p, a_w, a_r):
        _hud(scene, a, z=a.z_index)
    t_p = _hud(scene, _tag(r"\mathbf{p}", COPPER_TERRA, 34), z=24)
    t_p2 = _hud(scene, _tag(r"2\mathbf{p}", COPPER_TERRA, 34), z=24)
    t_p2.add_updater(lambda m: m.move_to(S0 + PV * kp.get_value() / 2 + UP * 0.36))
    t_p2.set_opacity(0.0)
    t_w = _hud(scene, _tag(r"\mathbf{w}", WIND_C, 34), z=24)
    t_r = _hud(scene, _tag(r"\mathbf{p}+\mathbf{w}", GOLD_BRIGHT, 30), z=24)
    t_p.add_updater(lambda m: m.move_to(S0 + PV * kp.get_value() / 2 + UP * 0.36))
    t_w.add_updater(lambda m: m.move_to(S0 + PV * kp.get_value() + WV / 2 + RIGHT * 0.38))
    trail = Line(S0, S0 + np.array([0.01, 0, 0]), color=GOLD_BRIGHT, stroke_width=3.0, stroke_opacity=0.7)
    trail.add_updater(lambda m: m.put_start_and_end_on(S0, S0 + res() * max(al.get_value(), 1e-3)))
    _hud(scene, trail, z=10)

    _wait_until(scene, t0, T["title_end"])
    scene.add(streaks)
    scene.play(card.animate_shell(run_time=1.2, show_reflection=False), run_time=1.2)
    cap.set("التركيبة البسيطة دي بتحرك التكنولوجيا وميكانيكا نيوتن", GOLD_LIGHT)
    _wait_until(scene, t0, 18.2)
    mech_tag = _hud(scene, _boxed(_fit(_ar("ميكانيكا نيوتن  ·  Newtonian Mechanics", 22, WIND_C, True), 5.0),
                                  WIND_C, 0.24, 0.1).move_to([ROW_X, 0.0, 0]), z=110)
    scene.play(FadeIn(mech_tag, shift=UP * 0.1), run_time=0.8)

    # ==========================================================
    # أ) الطيارة + الرياح
    # ==========================================================
    _wait_until(scene, t0, T["plane"])
    cap.set("الطيارة اللي اتكلمنا عنها في الحلقة 3 و 4", GOLD_LIGHT,
            extra=[FadeOut(mech_tag), FadeIn(plane, scale=0.8)], run_time=0.7)
    _cycle("p", [lambda: pulse_ring(scene, S0, GOLD_LIGHT, r=0.8, run_time=0.8)])

    scene.add(a_p)
    cap.set("محركها بيدفعها بمتجه  p", COPPER_TERRA, run_time=0.6)
    scene.play(g_p.animate.set_value(1.0), run_time=1.1, rate_func=smooth)
    r_p = _hud(scene, _boxed(_fit(_ar("p = دفع المحرك", 24, COPPER_TERRA, True), 3.6), COPPER_TERRA, 0.24, 0.08)
               .move_to([ROW_X, 1.5, 0]), z=110)
    scene.play(FadeIn(t_p), FadeIn(r_p, shift=UP * 0.1), run_time=0.5)

    _wait_until(scene, t0, T["w"])
    scene.add(a_w)
    cap.set("والرياح بتأثر عليها بمتجه  w", WIND_C, run_time=0.6)
    scene.play(g_w.animate.set_value(1.0), run_time=1.1, rate_func=smooth)
    r_w = _hud(scene, _boxed(_fit(_ar("w = دفع الرياح", 24, WIND_C, True), 3.6), WIND_C, 0.24, 0.08)
               .move_to([ROW_X, 0.7, 0]), z=110)
    scene.play(FadeIn(t_w), FadeIn(r_w, shift=UP * 0.1), run_time=0.5)

    _wait_until(scene, t0, T["sum"])
    scene.add(a_r, trail)
    t_r.add_updater(lambda m: m.move_to(S0 + res() / 2 + DL * 0.45))
    cap.set("مسارها الحقيقي هو جمع المتجهين: p + w", GOLD_BRIGHT, run_time=0.6)
    scene.play(g_r.animate.set_value(1.0), run_time=1.2, rate_func=smooth)
    r_s = _hud(scene, _boxed(mt(r"\mathbf{p}", "+", r"\mathbf{w}", size=44, colors={0: COPPER_TERRA, 2: WIND_C}),
                             GOLD_BRIGHT, 0.28, 0.1).move_to([ROW_X, -0.1, 0]), z=110)
    scene.play(FadeIn(t_r), FadeIn(r_s, scale=0.92), al.animate.set_value(1.0), run_time=2.5, rate_func=smooth)

    # ---------- المحرك للضعف ----------
    _wait_until(scene, t0, T["double"])
    cap.set("لو الطيار زوّد قوة المحرك للضعف..", SCALE_C, extra=[al.animate.set_value(0.0)], run_time=0.8)
    sc = _hud(scene, _boxed(mt(r"\times", "2", size=34, colors={1: SCALE_C}), SCALE_C, 0.24, 0.08)
              .move_to(S0 + np.array([1.0, 0.75, 0.0])), z=40)
    scene.play(FadeIn(sc, shift=DOWN * 0.1), FadeOut(t_p), run_time=0.35)
    t_p.clear_updaters()
    t_p.set_opacity(0.0)
    scene.remove(t_p)
    t_p2.set_opacity(0.0)
    scene.add(t_p2)
    scene.play(kp.animate.set_value(2.0), run_time=1.3, rate_func=smooth)
    scene.play(t_p2.animate.set_opacity(1.0), run_time=0.3)

    _wait_until(scene, t0, T["newpath"])
    r_s2 = _hud(scene, _boxed(mt("2", r"\mathbf{p}", "+", r"\mathbf{w}", size=44,
                                 colors={0: SCALE_C, 1: COPPER_TERRA, 3: WIND_C}), GOLD_BRIGHT, 0.28, 0.1)
                .move_to([ROW_X, -1.3, 0]), z=110)
    t_r2 = _hud(scene, _tag(r"2\mathbf{p}+\mathbf{w}", GOLD_BRIGHT, 30), z=24)
    t_r2.add_updater(lambda m: m.move_to(S0 + res() / 2 + DL * 0.5))
    cap.set("المسار الجديد ببساطة هو  2p + w", GOLD_BRIGHT,
            extra=[FadeIn(r_s2, scale=0.92), FadeOut(sc), FadeOut(t_r), FadeIn(t_r2)], run_time=0.7)
    scene.play(al.animate.set_value(1.0), run_time=2.5, rate_func=smooth)
    pulse_ring(scene, S0 + res(), GOLD_BRIGHT, r=0.9, run_time=0.7)

    # ==========================================================
    # ب) الأيقونات ثم التركيبة الخطية (1−t)u + t v
    # ==========================================================
    _wait_until(scene, t0, T["bridge"])
    tt = ValueTracker(0.0)
    pl = Plane2D((-6.25, -0.3), 0.56, xr=(0, 6), yr=(0, 5), label_step=2)
    _hud(scene, pl, z=1)
    Pp = pl.P
    UU, VV = np.array([1.0, 4.0]), np.array([5.0, 1.0])
    pt_w1 = lambda: Pp(*((1 - tt.get_value()) * UU))
    pt_p = lambda: Pp(*((1 - tt.get_value()) * UU + tt.get_value() * VV))
    ghost_u = _hud(scene, arrow2(Pp(0, 0), Pp(*UU), U_C, width=3.0, tip=0.14), z=4)
    ghost_v = _hud(scene, arrow2(Pp(0, 0), Pp(*VV), W_C, width=3.0, tip=0.14), z=4)
    ghost_u.set_opacity(0.4)
    ghost_v.set_opacity(0.4)
    seg = _hud(scene, DashedLine(Pp(*UU), Pp(*VV), color=STONE_AXIS, stroke_width=2.0, dash_length=0.1), z=3)
    seg.set_stroke(opacity=0.8)
    a_1 = vec_arrow(lambda: Pp(0, 0), pt_w1, U_C, 6.5, z=12, tip=0.16)
    a_2 = vec_arrow(pt_w1, pt_p, W_C, 6.5, z=12, tip=0.16)
    _hud(scene, a_1, z=12)
    _hud(scene, a_2, z=12)
    mover = _hud(scene, glow_dot(Pp(*UU), GOLD_BRIGHT, 0.09), z=20)
    mover.add_updater(lambda m: m.move_to(pt_p()))
    tu = _hud(scene, _tag(r"\mathbf{u}", U_C, 30).move_to(Pp(*UU) + UP * 0.32 + RIGHT * 0.25), z=14)
    tv = _hud(scene, _tag(r"\mathbf{v}", W_C, 30).move_to(Pp(*VV) + UR * 0.3), z=14)

    # --- شكل بيتحوّل ---
    SU, SV = _shape(60, "circle"), _shape(60, "star")
    CEN = np.array([-1.3, 1.15, 0.0])
    morph = VMobject()

    def morph_upd(m):
        t = float(tt.get_value())
        pts = (1 - t) * SU + t * SV + CEN
        m.set_points_as_corners(np.vstack([pts, pts[:1]]))
        col = interpolate_color(ManimColor(U_C), ManimColor(W_C), t)
        m.set_stroke(col, 4.0, 1.0)
        m.set_fill(col, opacity=0.22)

    morph.add_updater(morph_upd)
    morph_upd(morph)
    ghosts = VGroup()
    for S_, col in ((SU, U_C), (SV, W_C)):
        g = VMobject().set_points_as_corners(np.vstack([S_ + CEN, S_[:1] + CEN]))
        g.set_stroke(col, 1.6, 0.28).set_fill(opacity=0)
        ghosts.add(g)
    _hud(scene, ghosts, z=3)
    _hud(scene, morph, z=6)
    lu = _hud(scene, _tex(r"\mathbf{u}", 30, U_C).move_to(CEN + np.array([-1.05, 0.95, 0])), z=8)
    lv = _hud(scene, _tex(r"\mathbf{v}", 30, W_C).move_to(CEN + np.array([1.05, 0.95, 0])), z=8)

    # --- كارت (1−t)u + tv ---
    card2 = _panel(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                   title="التركيبة الخطية الشهيرة", title_font_size=20)
    f = _hud(scene, mt("(1-t)", r"\mathbf{u}", "+", "t", r"\mathbf{v}", size=46,
                       colors={0: U_C, 1: U_C, 3: W_C, 4: W_C}).move_to([ROW_X, 1.58, 0]), z=110)
    t_lab = _hud(scene, _tex("t=", 34, GOLD_BRIGHT).move_to([ROW_X - 0.7, 0.85, 0]), z=110)
    t_num = _hud(scene, LiveNumber(lambda: tt.get_value(), size=34, color=GOLD_BRIGHT, decimals=2, int_slots=1,
                                   trim=False, origin=(ROW_X - 0.3, 0.68)), z=110)
    bw = 4.8
    bar_u = Rectangle(width=bw, height=0.3, stroke_width=0, fill_color=U_C, fill_opacity=0.95)
    bar_v = Rectangle(width=1e-3, height=0.3, stroke_width=0, fill_color=W_C, fill_opacity=0.95)
    left_x = ROW_X - bw / 2

    def bars_upd(_m):
        t = float(np.clip(tt.get_value(), 0.0, 1.0))
        bar_u.stretch_to_fit_width(max(bw * (1 - t), 1e-3)).move_to([left_x + bw * (1 - t) / 2, 0.25, 0])
        bar_v.stretch_to_fit_width(max(bw * t, 1e-3)).move_to([left_x + bw * (1 - t) + bw * t / 2, 0.25, 0])

    bars = VGroup(bar_u, bar_v)
    bars.add_updater(bars_upd)
    bars_upd(bars)
    _hud(scene, bars, z=110)
    bl = _hud(scene, VGroup(_tex("1-t", 22, U_C), _tex("t", 22, W_C)), z=110)
    bl[0].move_to([left_x + 0.4, -0.05, 0])
    bl[1].move_to([left_x + bw - 0.3, -0.05, 0])

    # ---------- شريط الأوزان ----------
    SY, K0 = -1.8, 0.21
    mini_u = VMobject().set_points_as_corners(np.vstack([SU * K0, SU[:1] * K0])).set_stroke(U_C, 3.0, 1.0).set_fill(U_C, 0.25)
    mini_v = VMobject().set_points_as_corners(np.vstack([SV * K0, SV[:1] * K0])).set_stroke(W_C, 3.0, 1.0).set_fill(W_C, 0.25)
    mini_u.move_to([-4.6, SY + 0.15, 0])
    mini_v.move_to([-2.25, SY + 0.15, 0])
    mini_m = VMobject()
    MC = np.array([-1.0, SY + 0.15, 0.0])

    def mini_upd(m):
        t = float(tt.get_value())
        pts = ((1 - t) * SU + t * SV) * 0.25 + MC
        m.set_points_as_corners(np.vstack([pts, pts[:1]]))
        col = interpolate_color(ManimColor(U_C), ManimColor(W_C), t)
        m.set_stroke(col, 3.0, 1.0)
        m.set_fill(col, opacity=0.25)

    mini_m.add_updater(mini_upd)
    mini_upd(mini_m)
    n_a = LiveNumber(lambda: 1 - tt.get_value(), size=30, color=U_C, decimals=2, int_slots=1, trim=False, origin=(-5.95, SY))
    n_b = LiveNumber(lambda: tt.get_value(), size=30, color=W_C, decimals=2, int_slots=1, trim=False, origin=(-3.55, SY))
    pl_s = _tex("+", 30, IVORY_WHITE).move_to([-3.95, SY + 0.15, 0])
    eq_s = _tex("=", 30, IVORY_WHITE).move_to([-1.65, SY + 0.15, 0])
    strip = VGroup(mini_u, mini_v, mini_m, pl_s, eq_s)
    _hud(scene, strip, z=110)

    ics = [(icon_game(1.0), "ألعاب"), (icon_anim(1.0), "أنيميشن"), (icon_ai(1.0), "ذكاء اصطناعي")]
    ig = VGroup()
    for k, (ic, lab) in enumerate(ics):
        ic.move_to([ROW_X + (k - 1) * 1.85, -1.15, 0])
        lb = _fit(_ar(lab, 20, GOLD_LIGHT, True), 1.5).move_to([ROW_X + (k - 1) * 1.85, -1.8, 0])
        ig.add(VGroup(ic, lb))
    _hud(scene, ig, z=110)

    scene.play(FadeOut(VGroup(plane, trail, a_p, a_w, a_r, t_p2, t_w, t_r2, r_p, r_w, r_s, r_s2, streaks, card)),
               run_time=0.8)
    for m in (plane, trail, a_p, a_w, a_r, t_p, t_p2, t_w, t_r, t_r2, streaks):
        m.clear_updaters()

    _wait_until(scene, t0, T["setup"])
    cap.set("في الأنيميشن.. والألعاب.. والذكاء الاصطناعي", GOLD_BRIGHT)
    scene.play(FadeIn(pl, shift=UP * 0.1), card2.animate_shell(run_time=0.9, show_reflection=False), run_time=0.9)
    scene.add(a_1, a_2, mover, morph, tt, t_num, n_a, n_b)
    scene.play(FadeIn(ghost_u), FadeIn(ghost_v), FadeIn(seg), FadeIn(tu), FadeIn(tv), FadeIn(ghosts), FadeIn(lu),
               FadeIn(lv), FadeIn(f), FadeIn(t_lab), t_num.vis.animate.set_value(1.0), FadeIn(bars), FadeIn(bl),
               FadeIn(strip), n_a.vis.animate.set_value(1.0), n_b.vis.animate.set_value(1.0),
               FadeIn(ig[1], shift=UP * 0.12), run_time=0.9)

    _wait_until(scene, t0, 57.5)   # "أو حركة الشخصيات في الألعاب"
    scene.play(FadeIn(ig[0], shift=UP * 0.12), run_time=0.6)

    _wait_until(scene, t0, 60.1)   # "أو دمج الصفات في الذكاء الاصطناعي"
    scene.play(FadeIn(ig[2], shift=UP * 0.12), run_time=0.6)

    _wait_until(scene, t0, T["morph"])  # "والتركيبة دي هي (1-t)u + tv"
    cap.set("التركيبة الخطية:  (1−t)u + tv", ODOT_C,
            extra=[Indicate(f[0], color=U_C, scale_factor=1.18), Indicate(f[1], color=U_C, scale_factor=1.18)],
            run_time=0.7)
    scene.play(tt.animate.set_value(0.55), run_time=2.2, rate_func=smooth)
    _wait_until(scene, t0, 72.0)   # "زائد t مضروبة في v"
    scene.play(Indicate(f[3], color=W_C, scale_factor=1.25), Indicate(f[4], color=W_C, scale_factor=1.25), run_time=0.9)

    _wait_until(scene, t0, 75.7)   # "والتركيبة دي بتنقلك بنعومة من أي حالة u لأي حالة v"
    cap.set("التركيبة الخطية دي بتنقلك بنعومة من أي حالة u لأي حالة v", ODOT_C, run_time=0.6)
    scene.play(tt.animate.set_value(0.0), run_time=1.3, rate_func=smooth)
    scene.play(tt.animate.set_value(1.0), run_time=3.5, rate_func=smooth)

    # ---------- إقفال (جوه الـ 4.3 ثانية صمت الأخيرة) ----------
    _wait_until(scene, t0, 82.8)
    for m in (mover, morph, bars, a_1, a_2, mini_m, t_num, n_a, n_b):
        m.clear_updaters()
    gone = VGroup(pl, card2, ghost_u, ghost_v, seg, a_1, a_2, mover, tu, tv, morph, ghosts, lu, lv, f, t_lab, bars,
                  bl, ig, strip, title, t_num, n_a, n_b)
    cap.clear(extra=[FadeOut(gone)], run_time=1.2)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene08(self)