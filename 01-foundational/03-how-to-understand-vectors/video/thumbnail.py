"""
مشهد الحلقة 03: أوضة ثلاثية الأبعاد مالية الكادر كله ، ومجسم الهليكوبتر (make_helicopter) بيطير جواها.

المشهد Scene عادي: بنعمل الإسقاط بنفسنا (نفس زاوية الكاميرا القديمة phi=68 ، theta=-55) مع منظور خفيف،
فبنتحكم في ترتيب الطبقات والإضاءة وخفوت الشبكة ورا الكلام.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, COPPER_TERRA, IVORY_WHITE, TEAL
from channel.latex import mach_math_template
from channel.thumbnails import *
from common.mobjects.helicopter import make_helicopter

TEAL_HI = interpolate_color(ManimColor(TEAL), ManimColor(IVORY_WHITE), 0.35)
PHI, THETA, FOCAL = 72 * DEGREES, -43 * DEGREES, 75.0
MOVE = (3, 4, 5)
XMAX, YMIN, YMAX, ZMAX = 19, -17, 8, 13                  # حدود الأوضة بوحدات الشبكة (أكبر من الكادر)
HELI_SCALE = 1.85
NORTH_END = 7.75                                         # طول محور الشمال: راسه بعد خط الإسقاط
HEAD_AT = 0.87                                           # مكان رأس المتجه v على المسار
LISTS = [(r"(3,\;4,\;5,\;10)", GOLD_BRIGHT), (r"(300,\;400,\;500,\;10)", COPPER_TERRA),
         (r"(0.769,\;1.025,\;1.282,\;10)", TEAL_HI)]


def _camera_matrix():
    a = -THETA - 90 * DEGREES
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(-PHI), -np.sin(-PHI)], [0, np.sin(-PHI), np.cos(-PHI)]])
    return rx @ rz


M = _camera_matrix()


class View:
    """إحداثيات الشبكة → الشاشة."""

    def __init__(self, region):
        self.k, self.t = 1.0, np.zeros(3)
        key = [(0, 0, 0), (6.8, 0, 0), (0, 6.8, 0), (0, 0, 7.0), (6, 6, 0), (3, 4, 6.4), (5.0, 4.0, 5.0)]
        q = np.array([self(*p) for p in key])
        lo, hi = q.min(axis=0), q.max(axis=0)
        x0, x1, y0, y1 = region
        self.k = min((x1 - x0) / (hi[0] - lo[0]), (y1 - y0) / (hi[1] - lo[1]))
        self.t = np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.0]) - self.k * (lo + hi) / 2

    def raw(self, p):
        q = M @ (np.asarray(p, float) - np.array([3.0, 3.0, 2.5]))
        f = FOCAL / (FOCAL - q[2])
        return np.array([q[0] * f, q[1] * f, 0.0])

    def __call__(self, x, y, z):
        return self.k * self.raw((x, y, z)) + self.t

    def depth(self, p):
        return (M @ np.asarray(p, float))[2]


# ---------------------------------------------------------------- سهم القناة
HALF_WIDTH, NOTCH = 0.46, 0.77                           # نسب رأس MachArrow


def mach_head(point, u, size, color):
    """رأس مشقوق بحافة عاجية."""
    n = np.array([-u[1], u[0], 0.0]) * size * HALF_WIDTH
    face = VMobject().set_points_as_corners(
        [point, point - u * size + n, point - u * size * NOTCH, point - u * size - n, point])
    return face.set_fill(color, 1.0).set_stroke(IVORY_WHITE, width=1.8, opacity=0.85)


def mach_vector(a, b, color, width, tip):
    """المتجه بستايل القناة: توهج ، حد غامق ، لمعة على العود ، ورأس مشقوق."""
    u = (b - a) / np.linalg.norm(b - a)
    front = b - u * tip * NOTCH * 0.95
    g = VGroup(Line(a, front, color=color, stroke_width=width * 2.8, stroke_opacity=0.18),
               Line(a, front, color=THUMB_BG, stroke_width=width + 6),
               Line(a, front, color=color, stroke_width=width),
               Line(a, front, color=IVORY_WHITE, stroke_width=width * 0.22, stroke_opacity=0.65))
    g.add(mach_head(b, u, tip, color))
    return g


# ---------------------------------------------------------------- الأوضة
def build_room(V, text_side):
    """أرضية وحيطتين بإضاءة متدرجة ، والشبكة بتخفت ناحية الكلام وعند الأطراف."""
    g = VGroup()

    def quad(pts, col, op=1.0):
        return Polygon(*[V(*p) for p in pts], stroke_width=0, fill_color=col, fill_opacity=op)

    g.add(quad([(0, YMAX, 0), (XMAX, YMAX, 0), (XMAX, YMAX, ZMAX), (0, YMAX, ZMAX)], "#120E09"))   # حيطة خلفية
    g.add(quad([(0, YMIN, 0), (0, YMAX, 0), (0, YMAX, ZMAX), (0, YMIN, ZMAX)], "#1B150D"))          # حيطة الشمال
    g.add(quad([(0, YMIN, 0), (XMAX, YMIN, 0), (XMAX, YMAX, 0), (0, YMAX, 0)], "#241B10"))          # الأرضية

    def calm(p):
        x = p[0] * text_side                              # موجب = ناحية الكلام
        k = 1.0 if x < -0.3 else max(0.20, 1.0 - (x + 0.3) / 1.6)
        edge = max(0.0, 1.0 - ((p[0] / 9.0) ** 2 + (p[1] / 5.6) ** 2))
        return k * (0.30 + 0.70 * edge)

    def line(a, b, width, base, col):
        a, b = np.array(a, float), np.array(b, float)
        n = 18
        for i in range(n):
            p, q = V(*(a + (b - a) * i / n)), V(*(a + (b - a) * (i + 1) / n))
            m = (p + q) / 2
            if abs(m[0]) > 7.6 or abs(m[1]) > 4.4:
                continue
            g.add(Line(p, q, color=col, stroke_width=width, stroke_opacity=base * calm(m)))

    for x in range(0, XMAX + 1):
        line((x, YMIN, 0), (x, YMAX, 0), 1.5, 0.42, GOLD_LIGHT)
        line((x, YMAX, 0), (x, YMAX, ZMAX), 1.2, 0.30, GOLD_LIGHT)
    for y in range(YMIN, YMAX + 1):
        line((0, y, 0), (XMAX, y, 0), 1.5, 0.42, GOLD_LIGHT)
        line((0, y, 0), (0, y, ZMAX), 1.2, 0.32, GOLD_LIGHT)
    for z in range(1, ZMAX + 1):
        line((0, YMAX, z), (XMAX, YMAX, z), 1.2, 0.28, GOLD_LIGHT)
        line((0, YMIN, z), (0, YMAX, z), 1.2, 0.30, GOLD_LIGHT)
    for a, b in (((0, YMAX, 0), (0, YMAX, ZMAX)), ((0, YMAX, 0), (XMAX, YMAX, 0)), ((0, YMIN, 0), (0, YMAX, 0))):
        corner = a[1] == b[1] == YMAX and a[2] != b[2]    # الحرف الرأسي ورا خط الإسقاط
        line(a, b, 9, 0.02 if corner else 0.12, GOLD)     # حروف الأوضة منورة
        line(a, b, 3 if not corner else 1.8, 0.28 if corner else 0.75, GOLD_LIGHT)
    return g


def light_pool(V, center, radius, color, peak, layers=16):
    """بقعة نور مفرودة على الأرض."""
    g = VGroup()
    for i in range(layers):
        r = radius * (1 - i / layers)
        pts = [V(center[0] + r * np.cos(a), center[1] + r * np.sin(a), 0) for a in np.linspace(0, TAU, 48)]
        g.add(Polygon(*pts, stroke_width=0, fill_color=color, fill_opacity=peak / layers * 2.2))
    return g


# ---------------------------------------------------------------- الهليكوبتر
def project_heli(V, position, heading, pitch):
    """نفس مجسم make_helicopter ، مترتب بالعمق ومتظلل بإضاءة (منور من فوق-قدام)."""
    heli = make_helicopter(scale=HELI_SCALE)
    heli.set_pose(position, heading=heading, bank=-0.10, pitch=pitch)
    heli.advance(0.047)                                   # زاوية ريش حلوة
    light = np.array([0.25, -0.55, 0.80])
    light /= np.linalg.norm(light)
    faces = []
    for m in heli.family_members_with_points():
        pts = m.points
        if len(pts) < 4:
            continue
        c = pts.mean(axis=0)
        a = pts[::4]
        nrm = sum(np.cross(a[i] - c, a[(i + 1) % len(a)] - c) for i in range(len(a)))
        size = np.linalg.norm(nrm)
        nrm = nrm / size if size > 1e-9 else np.array([0.0, 0.0, 1.0])
        view_dir = M[2]
        if np.dot(nrm, view_dir) < 0:
            nrm = -nrm
        op = m.get_fill_opacity()
        col = ManimColor(m.get_fill_color())
        if op > 0.5:
            lam = np.dot(nrm, light)
            half = light + view_dir
            spec = max(0.0, np.dot(nrm, half / np.linalg.norm(half))) ** 28
            col = interpolate_color(ManimColor("#120A04"), col, float(np.clip(0.58 + 0.48 * lam, 0.25, 1.0)))
            col = interpolate_color(col, ManimColor("#FFFFFF"), float(0.55 * spec))
        face = VMobject()
        face.points = np.array([V(*p) for p in pts])
        face.set_fill(col, opacity=op).set_stroke(col, width=0.7 if op > 0.5 else 0, opacity=op)
        faces.append((V.depth(c), face))
    return VGroup(*[f for _, f in sorted(faces, key=lambda t: t[0])])


# ---------------------------------------------------------------- المشهد
def build_vector_examples(scene, ltr, line1, line2, badge_text, axis_names,
                          line1_width, line2_width, badge_width=3.5, lists=LISTS):
    scene.camera.background_color = THUMB_BG
    region = (0.35, 6.30, -3.20, 2.70) if ltr else (-5.95, 0.00, -3.20, 2.70)
    V = View(region)
    O, goal, foot = V(0, 0, 0), V(*MOVE), V(MOVE[0], MOVE[1], 0)

    room = build_room(V, text_side=-1 if ltr else 1)
    pools = VGroup(light_pool(V, (3, 4), 4.2, TEAL, 0.16), light_pool(V, (0.6, 0.6), 3.0, GOLD, 0.14))

    def poly(pts, col, op, stroke=None, w=0.0):
        return Polygon(*[V(*p) for p in pts], fill_color=col, fill_opacity=op, stroke_color=stroke or col,
                       stroke_width=w)

    def ring(r, col, w, op):
        pts = [V(3 + r * np.cos(a), 4 + r * np.sin(a), 0) for a in np.linspace(0, TAU, 72)]
        return VMobject().set_points_as_corners(pts).set_stroke(col, w, op)

    ground = VGroup(
        poly([(0, 0, 0), (3, 0, 0), (3, 4, 0), (0, 4, 0)], TEAL, 0.22, TEAL_HI, 3),
        *[poly([(3 + r * np.cos(a), 4 + r * np.sin(a), 0) for a in np.linspace(0, TAU, 40)], "#000000", 0.20)
          for r in (1.25, 1.0, 0.75, 0.5)],                  # ضل ناعم تحت الطيارة
        ring(1.55, TEAL_HI, 3.5, 0.9), ring(2.15, TEAL, 2, 0.6), ring(2.75, TEAL, 1.2, 0.35),
    )
    drops = VGroup(Line(goal, foot, color=TEAL, stroke_width=24, stroke_opacity=0.16),
                   Line(goal, foot, color=THUMB_BG, stroke_width=15),
                   DashedLine(goal, foot, color="#7FFFF0", stroke_width=7.5, dash_length=0.15, dashed_ratio=0.62),
                   Dot(foot, radius=0.085, color=TEAL_HI), Dot(V(3, 0, 0), radius=0.075, color=TEAL_HI),
                   Dot(V(0, 4, 0), radius=0.075, color=TEAL_HI))

    dots = VGroup(*drops[3:])                             # النقط فوق المحاور ، والخط تحتها
    drops.remove(*dots)

    # ---- المحاور بأرقامها
    axes = VGroup()
    for i, end in enumerate(((6.8, 0, 0), (0, NORTH_END, 0), (0, 0, 6.8))):
        e = V(*end)
        d = (e - O) / np.linalg.norm(e - O)
        head = mach_head(e + d * 0.14, d, 0.36, GOLD_BRIGHT)
        axes.add(Line(O, e, color=GOLD, stroke_width=12, stroke_opacity=0.18),
                 Line(O, e, color=GOLD_LIGHT, stroke_width=4), head)
        if i == 2:                                        # محور فوق أوضح من الباقي
            axes.add(Line(O, e, color=GOLD_BRIGHT, stroke_width=20, stroke_opacity=0.22),
                     Line(O, e, color=GOLD_BRIGHT, stroke_width=6.5))
        solid = MOVE[i]
        tip = [(solid, 0, 0), (0, solid, 0), (0, 0, solid)][i]
        axes.add(Line(O, V(*tip), color=GOLD_BRIGHT, stroke_width=8))
        off = (np.array([0.02, -0.24, 0]), np.array([0.14, -0.21, 0]), np.array([-0.24, 0, 0]))[i]
        for n in (range(1, 7) if i != 1 else ()):          # أرقام الشمال مكتوبة على الحيطة
            p = [(n, 0, 0), (0, n, 0), (0, 0, n)][i]
            num = MathTex(str(n), tex_template=mach_math_template, font_size=26, color=IVORY_WHITE)
            axes.add(stroked(num, 6).move_to(V(*p) + off))

    # رأس السهم بيقف عند بطن الطيارة عشان يبان (الطيارة نفسها واقفة على نهاية المتجه)
    trail = VGroup(mach_vector(O, O + (goal - O) * HEAD_AT, COPPER_TERRA, 13, 0.56), glow_dot(O, 1.3))

    climb = np.arctan2(MOVE[2], np.hypot(MOVE[0], MOVE[1]))
    heli = project_heli(V, np.array(MOVE, float), float(np.arctan2(MOVE[1], MOVE[0])), 0.12 - 0.6 * climb)

    def word(t, col, pos, size=34):
        m = MarkupText(f"<b>{t}</b>", font=THUMB_FONT, font_size=96, color=col).scale(size / 96)
        edge = m.copy().set_fill(opacity=0).set_stroke(THUMB_BG, width=9)
        return VGroup(edge, m).move_to(pos)

    names = VGroup(word(axis_names[0], GOLD_LIGHT, V(6.8, 0, 0) + np.array([0.80, -0.06, 0])))

    # أسماء محوري الشمال وفوق مدهونة على الحيطان بنفس منظورها
    def on_wall(text, place, width, height):
        m = MarkupText(f"<b>{text}</b>", font=THUMB_FONT, font_size=96, color=GOLD_LIGHT)
        m.scale(min(width / m.width, height / m.height)).move_to(ORIGIN)     # هنا الوحدة = وحدة شبكة
        layers = VGroup(
            m.copy().set_fill("#000000", 0.75).shift(np.array([0.07, -0.08, 0])),        # ضل الحروف على الحيطة
            m.copy().set_fill(opacity=0).set_stroke(GOLD, width=10, opacity=0.18),       # توهج خفيف
            m.set_fill(GOLD_LIGHT, 0.95),
        )
        for layer_ in layers:
            layer_.apply_function(lambda q: V(*place(q[0], q[1])))
        return layers

    wall_name = VGroup(
        on_wall(axis_names[1], lambda a, b: (2.02 + a, YMAX, 0.52 + b), 1.60, 0.78),   # الحيطة الخلفية
        on_wall(axis_names[2], lambda a, b: (0, 1.25 + a, 6.05 + b), 1.60, 0.90),      # حيطة محور فوق
    )

    # أرقام محور الشمال مدهونة على الحيطة اللي فوق المحور (المستوى x = 0) بنفس منظورها
    wall_nums = VGroup()
    for n in range(1, 7):
        m = MathTex(str(n), tex_template=mach_math_template, color=IVORY_WHITE)
        m.scale(0.33 / m.height).move_to(ORIGIN)
        shadow = m.copy().set_fill("#000000", 0.8).shift(np.array([0.035, -0.04, 0]))
        for layer_ in (shadow, m):
            layer_.apply_function(lambda q, n=n: V(0, n + q[0], 0.33 + q[1]))
        wall_nums.add(shadow, m)

    # قص أي حاجة برا الإطار الداخلي: أربع شرايط بلون الخلفية تحت خط الإطار
    fx, fy = FRAME_FX, FRAME_TOP
    mask = VGroup(*[
        Rectangle(width=w, height=h, stroke_width=0, fill_color=THUMB_BG, fill_opacity=1).move_to([x, y, 0])
        for x, y, w, h in ((0, fy + 1, 2 * fx + 4, 2), (0, -fy - 1, 2 * fx + 4, 2),
                           (-fx - 1, 0, 2, 2 * fy + 4), (fx + 1, 0, 2, 2 * fy + 4))])

    v_lbl = MathTex(r"\vec{v}", tex_template=mach_math_template, font_size=100, color=GOLD_BRIGHT)
    d = (goal - O) / np.linalg.norm(goal - O)
    stroked(v_lbl, 12).move_to(O + (goal - O) * 0.35 + np.array([-d[1], d[0], 0]) * 0.55)

    # ---- العنوان والقوايم
    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.70 if ltr else 0.55, badge_gap=0.24,
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    rows = VGroup()
    for (tex, col), extra in zip(lists, (0.0, 0.65, 1.20)):
        m = MathTex(tex, tex_template=mach_math_template, color=col).set(width=2.45 + extra)
        rows.add(stroked(m, 7))
    rows.arrange(DOWN, buff=0.30, aligned_edge=RIGHT)
    brace = Brace(rows, direction=LEFT, color=GOLD_LIGHT, buff=0.16).set_stroke(GOLD_LIGHT, width=1.5)
    eq = stroked(MathTex("=", tex_template=mach_math_template, font_size=72, color=GOLD_LIGHT), 6)
    v_eq = stroked(MathTex(r"\vec{v}", tex_template=mach_math_template, font_size=84, color=GOLD_BRIGHT), 8)
    eq.next_to(brace, LEFT, buff=0.14)
    v_eq.next_to(eq, LEFT, buff=0.20)
    block = VGroup(rows, brace, eq, v_eq)
    bottom = -(FRAME_TOP - MARGIN)
    top = title[2].get_bottom()[1] - 0.28
    block.scale(min(1.0, (top - bottom) / block.height))
    edge = -FRAME_FX + MARGIN if ltr else FRAME_FX - MARGIN
    block.align_to(np.array([edge, 0, 0]), LEFT if ltr else RIGHT)
    block.shift(UP * ((top + bottom) / 2 - block.get_center()[1]))

    # تعتيم ناعم ورا الكلام عشان يتقرأ فوق شبكة الأوضة
    tx = (-4.0 if ltr else 4.0)
    shade = VGroup(*[Ellipse(width=8.6 - 4.2 * i / 14, height=9.6 - 4.0 * i / 14, stroke_width=0,
                             fill_color=THUMB_BG, fill_opacity=0.075).move_to([tx, 0, 0]) for i in range(14)])
    halo = soft_glow(heli.get_center(), 2.8, GOLD, layers=24, peak=0.14)

    layers = (room, pools, shade, ground, halo, drops, axes, dots, trail, wall_name, wall_nums, heli, names, v_lbl, mask,
              channel_frame(), title, brand, block)
    for z, m in enumerate(layers):
        m.set_z_index(z)
    scene.add(*layers)