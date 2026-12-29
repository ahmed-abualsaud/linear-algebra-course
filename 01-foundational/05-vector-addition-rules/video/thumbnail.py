"""
مشهد الحلقة 05 "خريطة الكنز": بحر ثلاثي الأبعاد مقوّس مالي الكادر، السفينة عند الأصل، والطريقين (u ثم v)
و (v ثم u) عايمين فوق الموج لحد جزيرة الكنز = u + v = [9, 6].
الاستخدام: build_vector_addition بنفس البارامترات.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, COPPER_TERRA, IVORY_WHITE, TEAL
from channel.latex import mach_math_template
from channel.thumbnails import *

pt = lambda x, y: np.array([x, y, 0.0])
U_INK, V_INK = "#F0844A", "#4FD8CC"
WOOD_D, WOOD, WOOD_H = "#3A200C", "#7A4A1E", "#A8692C"
GOLD_HI = "#FFF1BE"


def poly(pts, fill, op=1.0, edge=None, w=0.0):
    return Polygon(*pts, fill_color=fill, fill_opacity=op, stroke_color=edge or fill, stroke_width=w,
                   stroke_opacity=1.0 if edge else 0.0)


def smooth_shape(pts, fill, op, edge, w):
    return VMobject().set_points_smoothly(pts + pts[:1]).set_fill(fill, op).set_stroke(edge, w)


def compass(c, r):
    g = VGroup(soft_glow(c, r * 1.5, GOLD, layers=14, peak=0.14))
    for rr, w, op in ((0.80, 3.5, 0.95), (0.72, 1.2, 0.7), (0.30, 1.5, 0.8)):
        g.add(Circle(radius=r * rr, color=GOLD_LIGHT, stroke_width=w, stroke_opacity=op).move_to(c))
    for k in range(64):
        d = pt(np.cos(TAU * k / 64), np.sin(TAU * k / 64))
        g.add(Line(c + d * r * 0.72, c + d * r * (0.80 if k % 4 == 0 else 0.76), color=GOLD_LIGHT, stroke_width=1.4))
    for layer_k, (L, half, start) in enumerate(((0.62, 0.11, PI / 4), (1.0, 0.16, 0))):
        for k in range(4):
            a = start + PI / 2 * k
            tip = c + r * L * pt(np.cos(a), np.sin(a))
            for sgn, col in ((1, "#FFE7A0"), (-1, "#8A5F22")):
                side = c + r * half * pt(np.cos(a + sgn * PI / 4), np.sin(a + sgn * PI / 4)) * 1.2
                g.add(poly([c, side, tip], col, 1.0, "#2A1A06", 1.2))
    n = MathTex("N", tex_template=mach_math_template, font_size=40, color=GOLD_HI).move_to(c + UP * r * 1.22)
    return g.add(Dot(c, radius=0.07, color="#D93A2B"), n)


# ---------------------------------------------------------------- السفينة والكنز
def ship(c):
    q = lambda x, y: c + pt(x, y)
    g = VGroup()
    hull = [q(-0.75, 0.0), q(-0.66, -0.18), q(-0.42, -0.40), q(0.40, -0.40), q(0.72, -0.14), q(0.88, 0.10),
            q(0.40, 0.00), q(-0.42, 0.00), q(-0.60, 0.16)]
    g.add(poly(hull, WOOD, 1.0, GOLD_HI, 2.5))
    g.add(Line(q(-0.62, -0.17), q(0.68, -0.14), color=WOOD_D, stroke_width=4),
          Line(q(-0.50, -0.29), q(0.54, -0.28), color=WOOD_D, stroke_width=4))
    for x in (-0.30, -0.02, 0.26):
        g.add(Dot(q(x, -0.09), radius=0.04, color=GOLD_BRIGHT))
    for x, top in ((-0.30, 0.86), (0.18, 1.08)):
        g.add(Line(q(x, 0.0), q(x, top), color=GOLD_HI, stroke_width=4))
    for x, y0, y1, w in ((-0.30, 0.12, 0.76, 0.30), (0.18, 0.14, 0.62, 0.40), (0.18, 0.66, 0.98, 0.30)):
        sail = VMobject()
        sail.start_new_path(q(x - w, y1))
        sail.add_line_to(q(x + w * 0.9, y1))
        sail.add_cubic_bezier_curve_to(q(x + w * 1.45, (y0 + y1) / 2), q(x + w * 1.25, y0), q(x + w * 0.9, y0))
        sail.add_line_to(q(x - w, y0))
        sail.add_cubic_bezier_curve_to(q(x - w * 0.55, y0 + 0.15), q(x - w * 0.55, y1 - 0.15), q(x - w, y1))
        g.add(sail.set_fill("#F3E3BC", 1.0).set_stroke("#8A6A36", 2))
    g.add(poly([q(0.18, 1.08), q(0.52, 1.00), q(0.18, 0.92)], "#D93A2B"))
    for dx, y in ((-0.55, -0.47), (0.05, -0.50), (-0.20, -0.60)):
        w = VMobject().set_points_smoothly([q(dx + t, y + 0.045 * np.sin(t * 19)) for t in np.linspace(0, 0.6, 14)])
        g.add(w.set_stroke("#FFE9B0", 4, 0.85))
    return g


def chest(c):
    """صندوق كنز مفتوح: غطا مقبب، عملات وجواهر، أشرطة دهب وقفل."""
    q = lambda x, y: c + pt(x, y)
    g = VGroup()
    for k in range(9):                                     # أشعة طالعة من الصندوق
        a = PI / 2 + (k - 4) * 0.24
        d, n = pt(np.cos(a), np.sin(a)), pt(-np.sin(a), np.cos(a))
        for L, op in ((1.10, 0.13), (1.40, 0.07)):
            g.add(poly([q(0, 0.05), q(0, 0.05) + d * L + n * 0.09, q(0, 0.05) + d * L - n * 0.09], GOLD_HI, op))
    g.add(soft_glow(q(0, 0.12), 1.25, GOLD_BRIGHT, layers=18, peak=0.42))
    # الغطا
    lid = [q(-0.66, 0.08), q(-0.72, 0.46), q(-0.52, 0.72), q(0.0, 0.80), q(0.52, 0.72), q(0.72, 0.46), q(0.66, 0.08)]
    g.add(VMobject().set_points_smoothly(lid).add_line_to(q(-0.66, 0.08)).set_fill(WOOD_D, 1).set_stroke(GOLD, 6))
    inner = [q(-0.54, 0.10), q(-0.57, 0.42), q(-0.40, 0.60), q(0.0, 0.66), q(0.40, 0.60), q(0.57, 0.42), q(0.54, 0.10)]
    g.add(VMobject().set_points_smoothly(inner).add_line_to(q(-0.54, 0.10)).set_fill("#1C0F05", 1).set_stroke(width=0))
    # كومة العملات
    rng = np.random.default_rng(4)
    for i in range(70):
        x = rng.uniform(-0.58, 0.58)
        y = rng.uniform(0.02, 0.10 + 0.30 * (1 - (x / 0.62) ** 2))
        col = ["#FFD75A", "#F2B632", "#FFE9A0"][i % 3]
        g.add(Ellipse(width=0.20, height=0.14, fill_color=col, fill_opacity=1, stroke_color="#8A5A12",
                      stroke_width=2).rotate(rng.uniform(-0.6, 0.6)).move_to(q(x, y)))
    for x, y, col in ((-0.28, 0.24, "#E0332E"), (0.20, 0.30, "#35C7B8"), (0.40, 0.14, "#8E6CF0")):
        g.add(Square(0.13, fill_color=col, fill_opacity=1, stroke_color=WHITE, stroke_width=2)
              .rotate(PI / 4).move_to(q(x, y)))
    # الجسم
    g.add(poly([q(-0.70, 0.08), q(0.70, 0.08), q(0.62, -0.56), q(-0.62, -0.56)], WOOD, 1.0, GOLD, 4))
    for y in (-0.13, -0.34):
        g.add(Line(q(-0.67, y), q(0.67, y), color=WOOD_D, stroke_width=4))
        g.add(Line(q(-0.66, y - 0.05), q(0.66, y - 0.05), color=WOOD_H, stroke_width=2))
    g.add(Line(q(-0.72, 0.08), q(0.72, 0.08), color=GOLD_BRIGHT, stroke_width=11))
    for x in (-0.46, 0.46):
        g.add(Line(q(x, 0.08), q(x * 0.93, -0.56), color=GOLD_BRIGHT, stroke_width=10))
        for y in (-0.05, -0.27, -0.48):
            g.add(Dot(q(x * (0.99 - 0.06 * -y), y), radius=0.028, color="#5A3A0C"))
    g.add(RoundedRectangle(width=0.30, height=0.30, corner_radius=0.06, fill_color=GOLD_BRIGHT, fill_opacity=1,
                           stroke_color="#8A5A12", stroke_width=3).move_to(q(0, -0.08)))
    g.add(Dot(q(0, -0.05), radius=0.045, color=WOOD_D), Line(q(0, -0.07), q(0, -0.17), color=WOOD_D, stroke_width=5))
    for x, y, s in ((-0.88, 0.62, 0.16), (0.92, 0.40, 0.12), (0.34, 1.10, 0.14), (-0.30, 0.98, 0.09)):
        p = q(x, y)
        g.add(poly([p + UP * s, p + pt(s, s) * 0.18, p + RIGHT * s, p + pt(s, -s) * 0.18, p + DOWN * s,
                    p - pt(s, s) * 0.18, p + LEFT * s, p + pt(-s, s) * 0.18], "#FFFFFF"))
    return g


# ---------------------------------------------------------------- البحر ثلاثي الأبعاد
ALPHA, DIST, CY = 48 * DEGREES, 14.0, -0.40              # ميل الكاميرا وبعدها
SA, CA = np.sin(ALPHA), np.cos(ALPHA)


def project(x, y, z=0.0):
    up, depth = y * SA + z * CA, y * CA - z * SA
    k = DIST / (DIST + depth)
    return pt(x * k, up * k + CY)


def unproject(screen):
    """نقطة على الشاشة → نقطة على مستوى البحر."""
    sx, sy = screen[0], screen[1] - CY
    y = sy * DIST / (DIST * SA - sy * CA)
    return np.array([sx * (DIST + y * CA) / DIST, y])


def height(x, y):
    """تقوّس السطح + موج."""
    bend = -0.030 * max(y, 0.0) ** 2 - 0.006 * x ** 2
    wave = 0.50 * np.sin(1.7 * x + 0.9 * y) + 0.35 * np.sin(-0.8 * x + 2.2 * y) + 0.15 * np.sin(3.1 * x - 1.6 * y)
    return bend + 0.15 * wave


def sea(text_side):
    nx, ny = 62, 46
    xs, ys = np.linspace(-13, 13, nx + 1), np.linspace(-4.6, 12.6, ny + 1)
    P = [[project(x, y, height(x, y)) for x in xs] for y in ys]
    light = np.array([-0.45, 0.35, 0.82])
    light /= np.linalg.norm(light)
    g = VGroup()
    deep = ManimColor("#120904")
    copper, gold = ManimColor(COPPER_TERRA), ManimColor(GOLD)        # مزيج نحاسي ودهبي القناة
    foam = ManimColor("#FFE9B0")
    for j in range(ny - 1, -1, -1):                       # من البعيد للقريب
        for i in range(nx):
            quad = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]
            c = sum(quad) / 4
            if abs(c[0]) > 8.0 or c[1] < -4.8:
                continue
            x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            e = 0.05
            nrm = np.array([-(height(x + e, y) - height(x - e, y)) / (2 * e),
                            -(height(x, y + e) - height(x, y - e)) / (2 * e), 1.0])
            lam = float(np.clip(np.dot(nrm / np.linalg.norm(nrm), light), 0, 1))
            blend = 0.5 + 0.5 * np.sin(0.42 * x - 0.55 * y + 0.6)          # تموجات بين اللونين
            tone = interpolate_color(copper, gold, float(blend))
            col = interpolate_color(deep, tone, float(np.clip((lam - 0.55) * 1.7, 0.04, 0.29)))
            if lam > 0.95:
                col = interpolate_color(col, foam, float((lam - 0.95) * 8))
            fog = float(np.clip((y - 6.0) / 6.0, 0, 1))                       # ضباب ناحية الأفق
            calm = float(np.clip((c[0] * text_side + 0.6) / 2.2, 0, 1))       # تهدئة ورا الكلام
            col = interpolate_color(col, ManimColor("#1C1006"), 0.65 * fog)
            col = interpolate_color(col, ManimColor(THUMB_BG), 0.80 * calm)
            g.add(Polygon(*quad, fill_color=col, fill_opacity=1, stroke_color=interpolate_color(tone, foam, 0.25), stroke_width=1.1,
                          stroke_opacity=0.28 * (1 - 0.7 * calm) * (1 - 0.8 * fog)))
    return g


def sky():
    rng = np.random.default_rng(21)
    g = VGroup(soft_glow(pt(-2.0, 3.3), 4.5, "#C9832E", layers=22, peak=0.16))
    for _ in range(120):
        p = pt(rng.uniform(-6.7, 6.7), rng.uniform(1.6, 3.7))
        g.add(Dot(p, radius=rng.uniform(0.006, 0.022), color=GOLD_HI).set_opacity(rng.uniform(0.15, 0.7)))
    return g


def gull(c, s):
    g = VMobject().set_points_smoothly([c + pt(-s, 0), c + pt(-s * 0.5, s * 0.34), c + pt(0, 0)])
    h = VMobject().set_points_smoothly([c + pt(0, 0), c + pt(s * 0.5, s * 0.34), c + pt(s, 0)])
    return VGroup(g, h).set_stroke(IVORY_WHITE, 3, 0.75)


def island3d(c):
    """جزيرة مجسمة: زبد على المية، صخر، رمل، وخضرة ونخلة."""
    g = VGroup()
    for w, h, op in ((3.00, 1.02, 0.14), (2.60, 0.86, 0.30)):
        g.add(Ellipse(width=w, height=h, color="#FFE9B0", stroke_width=4, stroke_opacity=op).move_to(c + DOWN * 0.18))
    rng = np.random.default_rng(5)
    def blob(cy, w, h, col, edge):
        pts = [c + pt(w / 2 * (1 + rng.uniform(-0.09, 0.09)) * np.cos(a),
                      cy + h / 2 * (1 + rng.uniform(-0.09, 0.09)) * np.sin(a)) for a in np.linspace(0, TAU, 20)[:-1]]
        return smooth_shape(pts, col, 1.0, edge, 2)
    g.add(blob(-0.20, 2.30, 0.74, "#4A3620", "#6E5330"), blob(-0.07, 2.20, 0.66, "#8A6A38", "#B8955A"),
          blob(0.02, 1.95, 0.52, "#D9B56E", "#FFE2A0"))
    base = c + pt(-0.88, 0.02)                              # النخلة
    trunk = CubicBezier(base, base + pt(-0.12, 0.40), base + pt(-0.02, 0.80), base + pt(-0.20, 1.10))
    g.add(trunk.copy().set_stroke("#3A2410", 13), trunk.set_stroke("#9A6B34", 7))
    top = base + pt(-0.20, 1.10)
    for dx, dy in ((-0.62, 0.02), (-0.40, 0.36), (0.10, 0.44), (0.56, 0.18), (0.50, -0.20), (-0.46, -0.26)):
        tip = top + pt(dx, dy)
        leaf = VMobject()
        leaf.start_new_path(top)
        leaf.add_cubic_bezier_curve_to(top + pt(dx * 0.2, dy * 0.5 + 0.22), top + pt(dx * 0.7, dy + 0.20), tip)
        leaf.add_cubic_bezier_curve_to(top + pt(dx * 0.7, dy + 0.02), top + pt(dx * 0.3, dy * 0.4), top)
        g.add(leaf.set_fill("#2F8F5B", 1).set_stroke("#8FE0A8", 1.5))
    return g


def surface_path(A, B, lift, n=40):
    """مسار على سطح البحر من A لـ B (إحداثيات المستوى)."""
    return [project(*(A + (B - A) * t), height(*(A + (B - A) * t)) * 0.22 + lift) for t in np.linspace(0, 1, n)]


def sea_arrow(A, B, col, dashed=False, cut=0.0):
    pts = surface_path(A, B, 0.26)
    shadow_pts = surface_path(A, B, 0.02)
    end, total = len(pts) - 1, np.linalg.norm(pts[-1] - pts[0])
    while end > 2 and np.linalg.norm(pts[-1] - pts[end]) < cut:
        end -= 1
    tip = pts[end]
    d = (tip - pts[end - 3]) / np.linalg.norm(tip - pts[end - 3])
    n = pt(-d[1], d[0])
    stop = end
    while stop > 1 and np.linalg.norm(tip - pts[stop]) < 0.32:
        stop -= 1
    path = VMobject().set_points_as_corners(pts[:stop + 1] + [tip - d * 0.30])
    shade = VMobject().set_points_as_corners(shadow_pts[:stop + 1]).set_stroke(BLACK, 16, 0.38)
    head = poly([tip, tip - d * 0.44 + n * 0.22, tip - d * 0.32, tip - d * 0.44 - n * 0.22], col, 1.0, WHITE, 2)
    if dashed:
        k = max(5, int(total / 0.34))
        body = VGroup(DashedVMobject(path.copy().set_stroke(THUMB_BG, 16), num_dashes=k, dashed_ratio=0.62),
                      DashedVMobject(path.copy().set_stroke(col, 8.5), num_dashes=k, dashed_ratio=0.62))
    else:
        body = VGroup(path.copy().set_stroke(col, 30, 0.22), path.copy().set_stroke(THUMB_BG, 19),
                      path.copy().set_stroke(col, 12.5), path.copy().set_stroke(WHITE, 2.2, 0.65))
    return VGroup(shade, body, head)


# ---------------------------------------------------------------- المشهد
def build_vector_addition(scene, ltr, line1, line2, badge_text, line1_width, line2_width, badge_width=3.5):
    scene.camera.background_color = THUMB_BG
    dx = 6.35 if ltr else 0.0
    so = pt(-5.00 + dx, -2.20)                             # أماكن على الشاشة: الأصل ، u ، v
    su, sv = pt(-2.25 + dx, -1.82), pt(-4.20 + dx, 0.02)
    Ow, Uw, Vw = unproject(so), unproject(su), unproject(sv)
    Sw = Uw + Vw - Ow                                      # u + v على المستوى
    o, u, v, s = (surface_path(a, a, 0.26, 2)[0] for a in (Ow, Uw, Vw, Sw))

    def tx(tex, size, col, pos):
        m = MathTex(tex, tex_template=mach_math_template, font_size=size, color=col)
        edge = m.copy().set_fill(opacity=0).set_stroke(THUMB_BG, width=14)
        return VGroup(edge, m).move_to(pos)

    water = sea(text_side=-1 if ltr else 1)
    wake = VGroup()                                        # أثر السفينة على المية
    for k, op in ((1, 0.75), (2, 0.45), (3, 0.25)):
        for sgn in (1, -1):
            a = so + pt(-0.55, -0.42)
            b = a + pt(-0.35 * k, sgn * 0.11 * k - 0.10 * k)
            wake.add(VMobject().set_points_smoothly([a, (a + b) / 2 + DOWN * 0.06, b]).set_stroke("#FFF1C8", 4, op))
    boat = ship(so + pt(-0.62, -0.30)).scale(1.02, about_point=so + pt(-0.62, -0.30))
    start = VGroup(Ellipse(width=0.62, height=0.36, color=GOLD_BRIGHT, stroke_width=5).move_to(o),
                   Dot(o, radius=0.13, color=GOLD_HI))
    isle = island3d(s + pt(0.05, 0.16))
    treasure = chest(s + pt(0.05, 0.74)).scale(0.94, about_point=s + pt(0.05, 0.74))

    arrows = VGroup(
        sea_arrow(Uw, Sw, V_INK, dashed=True, cut=0.34),   # u ثم v
        sea_arrow(Vw, Sw, U_INK, dashed=True, cut=0.55),   # v ثم u
        sea_arrow(Ow, Uw, U_INK),
        sea_arrow(Ow, Vw, V_INK),
        sea_arrow(Ow, Sw, "#FFD34D", cut=0.42),            # المحصلة: من السفينة للكنز مباشرة
    )
    labels = VGroup(
        tx(r"\mathbf{u}", 104, U_INK, (o + u) / 2 + pt(0.20, -0.52)),
        tx(r"\mathbf{v}", 104, V_INK, (o + v) / 2 + pt(-0.46, 0.22)),
        tx(r"\mathbf{u}+\mathbf{v}", 66, GOLD_HI, ORIGIN),
    )
    # u + v مكتوبة بميل المحصلة وعلى طولها ، تحتها على طول عشان ما تزاحمش v و u
    along = (s - o) / np.linalg.norm(s - o)
    labels[2].rotate(np.arctan2(along[1], along[0]))
    labels[2].move_to(o + (s - o) * 0.52 + pt(along[1], -along[0]) * 0.36)

    extras = VGroup(compass(pt(-5.45 + dx, 1.50), 0.58),
                    gull(pt(-3.55 + dx, 2.35), 0.20), gull(pt(-3.05 + dx, 2.10), 0.13),
                    ship(pt(-4.05 + dx, 1.62)).scale(0.30, about_point=pt(-4.05 + dx, 1.62)))

    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    def mat(a, b, col):
        return MathTex(rf"\begin{{bmatrix}}{a}\\[3pt]{b}\end{{bmatrix}}", tex_template=mach_math_template,
                       font_size=74, color=col)

    def op(tex):
        return MathTex(tex, tex_template=mach_math_template, font_size=74, color=IVORY_WHITE)

    mrow = VGroup(mat(6, 2, U_INK), op("+"), mat(3, 4, V_INK), op("="), mat(9, 6, GOLD_BRIGHT))
    mrow.arrange(RIGHT, buff=0.28).set_width(4.4)
    mrow_edge = mrow.copy().set_fill(opacity=0).set_stroke(THUMB_BG, width=7)
    block = VGroup(mrow_edge, mrow)
    bottom = -(FRAME_TOP - MARGIN)
    top_y = title[2].get_bottom()[1] - 0.35
    if block.height > top_y - bottom:
        block.scale((top_y - bottom) / block.height)
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    block.align_to(np.array([edge, 0.0, 0.0]), LEFT if ltr else RIGHT)
    block.shift(UP * ((top_y + bottom) / 2 - block.get_center()[1]))

    halo = soft_glow(s + pt(0.05, 0.75), 1.9, GOLD_BRIGHT, layers=22, peak=0.22)
    # قص أي حاجة برا الإطار الداخلي: أربع شرايط بلون الخلفية فوق الرسمة وتحت خط الإطار
    fx, fy = FRAME_FX, FRAME_TOP
    mask = VGroup(*[
        Rectangle(width=w, height=h, stroke_width=0, fill_color=THUMB_BG, fill_opacity=1).move_to(pt(x, y))
        for x, y, w, h in ((0, fy + 1, 2 * fx + 4, 2), (0, -fy - 1, 2 * fx + 4, 2),
                           (-fx - 1, 0, 2, 2 * fy + 4), (fx + 1, 0, 2, 2 * fy + 4))])

    layers = (sky(), water, extras, wake, halo, isle, boat, arrows, start, treasure, labels, mask,
              channel_frame(), title, brand, block)
    for z, m in enumerate(layers):
        m.set_z_index(z)
    scene.add(*layers)