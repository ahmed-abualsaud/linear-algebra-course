"""
التطبيقات التلاتة للمشهد السابع: كل واحد "عالم" جوه كارت.

كل دالة بترجع SimpleNamespace:
    parts : اللي بيدخل مع الكارت (ثابت)
    arrow : المتجه اللي السهم الأصلي بيتحول له
    enter : أنيميشن البناء
    start(scene) / stop() : الحركة المستمرة
"""

from types import SimpleNamespace

from manim import *
import numpy as np

from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, STONE_AXIS
from common.geometry.vectors import MachVector
from common.mobjects.concept import OBJ, OPS, arabic, math
from common.mobjects.effects import glow_dot

CARD_W, CARD_H, CARD_Y = 4.35, 4.75, 0.2
TITLE_Y, FORMULA_Y = 2.08, -1.78


def point(x, y):
    return np.array([x, y, 0.0])


def arrow(start, end, color, width=5, tip=0.22):
    return MachVector(start, end, color=color, stroke_width=width, tip_length=tip)


def grow(vec):
    start, end = vec.start.copy(), vec.end.copy()
    vec.put_start_and_end_on(start, start)
    return vec.animate_to(end=end)


def card(x, title):
    """كارت زجاج خفيف بعنوانه."""
    frame = RoundedRectangle(width=CARD_W, height=CARD_H, corner_radius=0.3).move_to(point(x, CARD_Y))
    frame.set_fill(GOLD_LIGHT, 0.025).set_stroke(GOLD_LIGHT, 1.6, 0.28)
    text = arabic(title, 30)
    if text.width > CARD_W - 0.55:
        text.scale_to_fit_width(CARD_W - 0.55)
    text.move_to(point(x, TITLE_Y))
    rule = Line(point(x - 1.6, 1.68), point(x + 1.6, 1.68)).set_stroke(GOLD_LIGHT, 1.2, 0.22)
    return SimpleNamespace(frame=frame, title=text, rule=rule)


def formula(tex, x):
    return math(tex, 32, IVORY_WHITE).move_to(point(x, FORMULA_Y))


# ================= 1. الذكاء الاصطناعي: شبكة بتحسب =================
def ai_world(x, d, label):
    numbers = math(r"\begin{bmatrix} 0.8 \\ -0.2 \\ 0.5 \end{bmatrix}", 30, OBJ)
    numbers.move_to(point(x + d * 1.48, 0.05))
    columns = [(0.8, 3), (0.2, 4), (-0.4, 4), (-1.0, 2)]
    layers = [
        VGroup(*[
            Circle(radius=0.11).set_stroke(OPS, 2.2).set_fill(OPS, 0.12).move_to(point(x + d * cx, y))
            for y in np.linspace(1.15, -1.05, n) + 0.0
        ])
        for cx, n in columns
    ]
    weights = np.random.default_rng(7)
    wires, edges = VGroup(), []
    for i, (left, right) in enumerate(zip(layers, layers[1:])):
        for a in left:
            for b in right:
                w = weights.random()
                line = Line(a.get_center(), b.get_center(), buff=0.11)
                line.set_stroke(interpolate_color(ManimColor(STONE_AXIS), ManimColor(OPS), w),
                                0.6 + 2.0 * w, 0.14 + 0.45 * w)
                wires.add(line)
                if w > 0.62:
                    edges.append((i, line))
    result = arabic(label, 24, OPS).move_to(layers[-1][0].get_center() + point(-d * 0.52, 0))
    nodes = VGroup(*layers)
    pulses = VGroup(*[glow_dot(GOLD_BRIGHT, 0.038) for _ in edges])
    clock = ValueTracker(0)

    def fire(_, dt):
        clock.increment_value(dt)
        wave = (clock.get_value() * 2.0) % (len(layers) + 0.6) - 0.3     # موجة بتعدي على الطبقات
        for i, layer in enumerate(layers):
            glow = np.exp(-((wave - i) / 0.32) ** 2)
            for node in layer:
                node.set_fill(opacity=0.12 + 0.85 * glow)
        for pulse, (i, line) in zip(pulses, edges):
            t = wave - i
            pulse.move_to(line.point_from_proportion(np.clip(t, 0, 1)))
            for dot in pulse.family_members_with_points():
                if not hasattr(dot, "full"):
                    dot.full = dot.get_fill_opacity()
                dot.set_fill(opacity=dot.full if 0 < t < 1 else 0)
        result.set_opacity(0.35 + 0.65 * np.exp(-((wave - len(layers) + 0.6) / 0.6) ** 2))

    def start(scene):
        pulses.add_updater(fire)
        scene.add(pulses)

    return SimpleNamespace(
        parts=VGroup(wires, nodes, result, formula(r"\vec{y}=\sigma(W\vec{x}+\vec{b})", x)),
        arrow=numbers, extra=pulses,
        enter=[Create(wires, lag_ratio=0.02), FadeIn(nodes, lag_ratio=0.1)],
        start=start, stop=pulses.clear_updaters,
    )


# ================= 2. الرسومات: مجسم متظلل، ونوره جاي من متجه =================
def graphics_world(x):
    center = point(x, 0.1)
    R, r, U, V = 0.8, 0.34, 28, 12
    u = np.linspace(0, TAU, U + 1)
    v = np.linspace(0, TAU, V + 1)
    uu, vv = np.meshgrid(u, v, indexing="ij")
    ring = np.stack([(R + r * np.cos(vv)) * np.cos(uu), r * np.sin(vv), (R + r * np.cos(vv)) * np.sin(uu)], -1)
    normal = np.stack([np.cos(vv) * np.cos(uu), np.sin(vv), np.cos(vv) * np.sin(uu)], -1)

    def quads(grid):      # (U, V, 4, 3)
        return np.stack([grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]], 2).reshape(-1, 4, 3)

    corners, normals = quads(ring), quads(normal).mean(1)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    faces = VGroup(*[VMobject() for _ in range(U * V)])
    clock = ValueTracker(0)

    def lamp():           # اتجاه النور في اللحظة دي (بيروح وييجي فوق المجسم)
        a = PI / 2 + 1.1 * np.sin(0.9 * clock.get_value() + 0.5)
        return np.array([np.cos(a), np.sin(a), 0.0])

    def render(group):
        spin = 0.7 * clock.get_value() + 0.6
        M = rotation_matrix(0.55, RIGHT) @ rotation_matrix(spin, UP) @ rotation_matrix(1.0, RIGHT)
        pts, nrm = corners @ M.T, normals @ M.T
        light = lamp() * 0.75 + np.array([0, 0, 0.66])
        light /= np.linalg.norm(light)
        lit = np.clip(nrm @ light, 0, 1)
        dark, base, shine = ManimColor("#2B1207"), ManimColor(OBJ), ManimColor(IVORY_WHITE)
        for mob, i in zip(group, np.argsort(pts[:, :, 2].mean(1))):        # الأبعد الأول
            color = interpolate_color(dark, base, lit[i] ** 0.9)
            color = interpolate_color(color, shine, 0.75 * lit[i] ** 14)
            quad = center + pts[i] * np.array([1, 1, 0])
            mob.set_points_as_corners([*quad, quad[0]])
            mob.set_fill(color, 1).set_stroke(color, 0.7, 1)

    render(faces)
    reach = lambda k: center + lamp() * k
    beam = arrow(reach(1.55), reach(1.2), GOLD_BRIGHT, width=4, tip=0.2)
    source = glow_dot(GOLD_BRIGHT, 0.06).move_to(beam.start)
    floor = Ellipse(width=1.9, height=0.2).set_stroke(width=0).set_fill(OBJ, 0.16).move_to(point(x, -1.33))

    def animate(group, dt):
        clock.increment_value(dt)
        render(group)
        beam.put_start_and_end_on(reach(1.55), reach(1.2))
        source.move_to(reach(1.55))

    def start(scene):
        faces.add_updater(animate)

    return SimpleNamespace(
        parts=VGroup(floor, faces, source, formula(r"I=\vec{n}\cdot\vec{l}", x)),
        arrow=beam, extra=VGroup(),
        enter=[], start=start, stop=faces.clear_updaters,
    )


# ================= 3. البحث: الكلمات متجهات، والأقرب هو النتيجة =================
def search_world(x, d, words, asked):
    origin = point(x, -1.15)
    bar = RoundedRectangle(width=3.0, height=0.56, corner_radius=0.27).move_to(point(x, 1.22))
    bar.set_stroke(STONE_AXIS, 1.8, 0.8).set_fill(IVORY_WHITE, 0.05)
    lens = Circle(radius=0.11).set_stroke(GOLD_BRIGHT, 3).move_to(bar.get_center() + point(d * 1.15, 0.03))
    handle = Line(lens.get_center() + point(0.08, -0.08), lens.get_center() + point(0.19, -0.19))
    handle.set_stroke(GOLD_BRIGHT, 3)
    typed = arabic(asked, 26, GOLD_BRIGHT).move_to(bar)
    rings = VGroup(*[
        DashedVMobject(Arc(radius=k, start_angle=0, angle=PI, arc_center=origin), num_dashes=int(16 * k))
        .set_stroke(STONE_AXIS, 1, 0.22)
        for k in (0.6, 1.1, 1.6)
    ])

    def way(deg):
        return point(np.cos(deg * DEGREES), np.sin(deg * DEGREES))

    rays = [arrow(origin, origin + way(a) * 1.45, STONE_AXIS, width=3.5, tip=0.16) for a in (150, 112, 30)]
    tags = [arabic(w, 23, STONE_AXIS).move_to(origin + way(a) * 1.82) for w, a in zip(words, (150, 112, 30))]
    query = arrow(origin, origin + way(58) * 1.6, GOLD_BRIGHT, width=5, tip=0.2)
    angle = Arc(radius=0.62, start_angle=30 * DEGREES, angle=28 * DEGREES, arc_center=origin,
                color=GOLD_BRIGHT, stroke_width=5)
    score = formula(r"\cos 28^\circ = 0.88", x)

    def match(scene, guide):
        """الأقرب زاوية هو النتيجة."""
        scene.play(Create(angle), guide.express("ask", 0.4), run_time=0.6)
        halo = glow_dot(OPS, 0.09).move_to(rays[2].end)
        extra.add(halo)
        scene.play(rays[2].animate.set_color(OPS),
                   tags[2].animate.set_color(OPS).scale(1.2).move_to(rays[2].end + UP * 0.45 + RIGHT * 0.22),
                   FadeIn(halo, scale=3), FadeIn(score, shift=UP * 0.15),
                   guide.express("aha", 0.3), run_time=0.6)

    extra = VGroup(angle, score)
    return SimpleNamespace(
        parts=VGroup(rings, bar, lens, handle, typed, *rays, *tags),
        arrow=query, extra=extra, match=match,
        enter=[*[grow(ray) for ray in rays], *[FadeIn(t) for t in tags], FadeIn(rings)],
        start=lambda scene: None, stop=lambda: None,
    )