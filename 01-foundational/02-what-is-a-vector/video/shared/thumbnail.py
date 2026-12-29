"""
مشهد الحلقة 02 "متجه وضلّين": أوضة ثلاثية الأبعاد مالية الكادر، المتجه v واقف فيها، كشاف متعلق من فوق
بيرمي ضله على الأرض (v_x) وكشاف على حامل من الجنب بيرمي ضله على الحيطة (v_y). بإسقاط منظوري محسوب.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, COPPER_TERRA, IVORY_WHITE
from channel.latex import mach_math_template
from channel.thumbnails import *

C_X, C_Y = "#4FD1C5", "#FFD05A"
PHI, THETA, FOCAL = 74 * DEGREES, -68 * DEGREES, 34.0
VX, VZ = 4.2, 3.4                                        # مركبتين المتجه بوحدات الأوضة
TOP_Z, SIDE_X, HW = VZ + 1.35, VX + 1.45, 0.55           # ارتفاع الكشاف العلوي، مكان الجانبي، ونص عمقهم
BACK_Y = 3.2
# نسب رأس سهم القناة (MachArrow)
HALF_WIDTH, NOTCH = 0.46, 0.77
TEXT_GAP = 0.30


def _camera_matrix():
    a = -THETA - 90 * DEGREES
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(-PHI), -np.sin(-PHI)], [0, np.sin(-PHI), np.cos(-PHI)]])
    return rx @ rz


M = _camera_matrix()


class View:
    def __init__(self, region):
        self.k, self.t = 1.0, np.zeros(3)
        key = [(-0.9, 0, 0), (0, 0, -0.75), (0, 0, TOP_Z + 1.75), (SIDE_X + 1.6, -0.85, 0), (SIDE_X + 0.65, 0, VZ),
               (VX, 0, VZ), (VX / 2, -HW, -0.75)]
        q = np.array([self(*p) for p in key])
        lo, hi = q.min(axis=0), q.max(axis=0)
        x0, x1, y0, y1 = region
        self.k = min((x1 - x0) / (hi[0] - lo[0]), (y1 - y0) / (hi[1] - lo[1]))
        self.t = np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.0]) - self.k * (lo + hi) / 2

    def __call__(self, x, y, z):
        q = M @ (np.array([x, y, z], float) - np.array([2.6, 0.0, 2.2]))
        f = FOCAL / (FOCAL - q[2])
        return self.k * np.array([q[0] * f, q[1] * f, 0.0]) + self.t


def quad(V, pts, col, op=1.0, edge=None, w=0.0):
    return Polygon(*[V(*p) for p in pts], fill_color=col, fill_opacity=op, stroke_color=edge or col, stroke_width=w,
                   stroke_opacity=1.0 if edge else 0.0)


def line3(V, a, b, col, w, op=1.0):
    return Line(V(*a), V(*b), color=col, stroke_width=w, stroke_opacity=op)


# ---------------------------------------------------------------- الأوضة
def room(V, text_side):
    g = VGroup(
        quad(V, [(0, BACK_Y, 0), (22, BACK_Y, 0), (22, BACK_Y, 14), (0, BACK_Y, 14)], "#140F09"),       # خلفية
        quad(V, [(0, -22, 0), (0, BACK_Y, 0), (0, BACK_Y, 14), (0, -22, 14)], "#21190F"),               # شمال
        quad(V, [(0, -22, 0), (22, -22, 0), (22, BACK_Y, 0), (0, BACK_Y, 0)], "#2B2012"),               # أرضية
    )

    def calm(p):
        x = p[0] * text_side
        k = 1.0 if x < -0.3 else max(0.18, 1.0 - (x + 0.3) / 1.5)
        return k * (0.30 + 0.70 * max(0.0, 1.0 - (p[0] / 9.0) ** 2 - (p[1] / 5.8) ** 2))

    def grid(a, b, w, base):
        a, b = np.array(a, float), np.array(b, float)
        n = 20
        for i in range(n):
            p, q = V(*(a + (b - a) * i / n)), V(*(a + (b - a) * (i + 1) / n))
            m = (p + q) / 2
            if abs(m[0]) < 7.6 and abs(m[1]) < 4.5:
                g.add(Line(p, q, color=GOLD_LIGHT, stroke_width=w, stroke_opacity=base * calm(m)))

    for x in range(0, 23):
        grid((x, -22, 0), (x, BACK_Y, 0), 1.5, 0.42)
        grid((x, BACK_Y, 0), (x, BACK_Y, 14), 1.2, 0.26)
    for y in range(-22, 4):
        grid((0, y + 0.2, 0), (22, y + 0.2, 0), 1.5, 0.42)
        grid((0, y + 0.2, 0), (0, y + 0.2, 14), 1.2, 0.32)
    for z in range(1, 14):
        grid((0, BACK_Y, z), (22, BACK_Y, z), 1.2, 0.24)
        grid((0, -22, z), (0, BACK_Y, z), 1.2, 0.30)
    for a, b in (((0, BACK_Y, 0), (0, BACK_Y, 14)), ((0, BACK_Y, 0), (22, BACK_Y, 0)), ((0, -22, 0), (0, BACK_Y, 0))):
        g.add(line3(V, a, b, GOLD, 9, 0.12), line3(V, a, b, GOLD_LIGHT, 3, 0.70))
    return g


# ---------------------------------------------------------------- الكشافين
def box(V, x0, x1, y0, y1, z0, z1):
    """علبة كشاف معدن: الوشوش الظاهرة (قدام ، فوق ، يمين)."""
    front = quad(V, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "#2A2520", 1, "#8F8575", 1.6)
    top = quad(V, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "#4A433A", 1, "#B7AC98", 1.6)
    side = quad(V, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], "#1B1815", 1, "#8F8575", 1.6)
    return VGroup(side, top, front)


def pipe(V, a, b, w):
    """ماسورة معدن: حد غامق ، جسم ، ولمعة."""
    g = VGroup(line3(V, a, b, "#0C0A08", w + 5), line3(V, a, b, "#8D8370", w), line3(V, a, b, "#E9DFC8", w * 0.25, 0.8))
    for m in g:
        m.set_cap_style(CapStyleType.ROUND)
    return g


def top_lamp(V):
    g = VGroup()
    z1, z2, x_end = TOP_Z + 0.95, TOP_Z + 1.40, VX + 0.35
    # فلانشة التثبيت على حيطة الشمال بأربع مسامير
    g.add(quad(V, [(0, -0.45, z1 - 0.28), (0, 0.45, z1 - 0.28), (0, 0.45, z2 + 0.28), (0, -0.45, z2 + 0.28)],
               "#5C5347", 1, "#E9DFC8", 2.5))
    for y in (-0.30, 0.30):
        for z in (z1 - 0.14, z2 + 0.14):
            g.add(Dot(V(0, y, z), radius=0.045, color="#E9DFC8"))
    # دعامة الإضاءة (ماسورتين وبينهم شدادات زجزاج)
    g.add(pipe(V, (0, 0, z1), (x_end, 0, z1), 8), pipe(V, (0, 0, z2), (x_end, 0, z2), 8))
    n = 9
    for i in range(n):
        xa, xb = x_end * i / n, x_end * (i + 1) / n
        za, zb = (z1, z2) if i % 2 == 0 else (z2, z1)
        g.add(pipe(V, (xa, 0, za), (xb, 0, zb), 3.5))
    g.add(pipe(V, (x_end, 0, z1), (x_end, 0, z2), 8))
    g.add(box(V, -0.02, VX + 0.06, -HW, HW, TOP_Z, TOP_Z + 0.42))
    for k in range(1, 9):
        x = VX * k / 9
        g.add(line3(V, (x - 0.12, -HW, TOP_Z + 0.27), (x + 0.12, -HW, TOP_Z + 0.27), "#0C0A08", 4))
    for x in (0.85, VX - 0.75):                           # ذراعين نازلين من الدعامة بقامطة على الكشاف
        g.add(pipe(V, (x, 0, z1), (x, 0, TOP_Z + 0.42), 9))
        for z, half in ((z1, 0.16), (TOP_Z + 0.42, 0.28)):
            g.add(box(V, x - half, x + half, -0.14, 0.14, z - 0.07, z + 0.09))
        g.add(Dot(V(x + 0.16, -0.14, z1), radius=0.055, color=GOLD_BRIGHT))
    lens = [(0, -HW, TOP_Z), (VX, -HW, TOP_Z)]
    for w, col, op in ((34, C_X, 0.14), (17, C_X, 0.45), (8, "#F4FFFD", 1.0)):
        g.add(line3(V, *lens, col, w, op))
    return g


def side_lamp(V):
    g = VGroup()
    bx0, bx1, by = SIDE_X - 0.22, SIDE_X + 1.55, 0.85
    for grow, op in ((0.22, 0.22), (0.10, 0.38)):        # ضل القاعدة على الأرض
        g.add(quad(V, [(bx0 - grow, -by - grow, 0), (bx1 + grow, -by - grow, 0), (bx1 + grow, by + grow, 0),
                       (bx0 - grow, by + grow, 0)], "#000000", op))
    g.add(box(V, bx0, bx1, -by, by, 0.02, 0.22))         # القاعدة التقيلة
    top = VZ + 0.22
    g.add(box(V, SIDE_X, SIDE_X + 0.42, -HW, HW, 0.22, top))
    for k in range(1, 7):
        z = 0.22 + VZ * k / 7
        g.add(line3(V, (SIDE_X + 0.13, -HW, z), (SIDE_X + 0.32, -HW, z), "#0C0A08", 4))
    # سند الضهر: مثلث كامل في نص الكشاف (y = 0). كل طرف ماسك في قاعدة تثبيت ، ومفيش طرف معلق
    back = SIDE_X + 0.42
    foot, joint = np.array([bx1 - 0.22, 0.0, 0.38]), np.array([back + 0.12, 0.0, VZ * 0.68])
    mid_z = 1.15
    on_brace = foot + (joint - foot) * ((mid_z - foot[2]) / (joint[2] - foot[2]))       # نقطة على العصاية نفسها
    g.add(box(V, bx1 - 0.40, bx1 - 0.04, -0.22, 0.22, 0.22, 0.38))                      # كرسي العصاية على القاعدة
    g.add(box(V, back, back + 0.14, -0.20, 0.20, joint[2] - 0.20, joint[2] + 0.20))     # لوح التثبيت العلوي
    g.add(box(V, back, back + 0.10, -0.16, 0.16, mid_z - 0.14, mid_z + 0.14))           # لوح العارضة
    g.add(pipe(V, (back + 0.08, 0, mid_z), tuple(on_brace), 7))
    g.add(pipe(V, tuple(foot), tuple(joint), 11))
    for pt3, r in ((foot, 0.10), (joint, 0.10), (on_brace, 0.08)):
        g.add(Dot(V(*pt3), radius=r, color="#2A2520"), Dot(V(*pt3), radius=r * 0.55, color=GOLD_BRIGHT))
    for x in (bx0 + 0.18, bx1 - 0.18):                   # مسامير القاعدة
        g.add(Dot(V(x, -by, 0.12), radius=0.045, color="#E9DFC8"))
    lens = [(SIDE_X, -HW, 0.22), (SIDE_X, -HW, top)]
    for w, col, op in ((34, C_Y, 0.14), (17, C_Y, 0.45), (8, "#FFFBEA", 1.0)):
        g.add(line3(V, *lens, col, w, op))
    return g


def light_volume(V):
    """منشور النور من كل كشاف لحد السطح ، والبقعة المنورة على السطح."""
    g = VGroup()
    n = 12
    for i in range(n):                                    # من فوق للأرض
        z1, z0 = TOP_Z * (1 - i / n), TOP_Z * (1 - (i + 1) / n)
        for y in (-HW, HW):
            g.add(quad(V, [(0, y, z0), (VX, y, z0), (VX, y, z1), (0, y, z1)], C_X, 0.085 * (1 - i / n) + 0.012))
        x1, x0 = SIDE_X * (1 - i / n), SIDE_X * (1 - (i + 1) / n)
        for y in (-HW, HW):
            g.add(quad(V, [(x0, y, 0), (x1, y, 0), (x1, y, VZ), (x0, y, VZ)], C_Y, 0.065 * (1 - i / n) + 0.008))
    g.add(quad(V, [(0, -HW, 0), (VX, -HW, 0), (VX, HW, 0), (0, HW, 0)], C_X, 0.30, C_X, 2))
    g.add(quad(V, [(0, -HW, 0), (0, HW, 0), (0, HW, VZ), (0, -HW, VZ)], C_Y, 0.27, C_Y, 2))
    for x in (0, VX):
        g.add(DashedLine(V(x, -HW, TOP_Z), V(x, -HW, 0), color=C_X, stroke_width=2.5, dash_length=0.12,
                         stroke_opacity=0.7))
    for z in (0, VZ):
        g.add(DashedLine(V(SIDE_X, -HW, z), V(0, -HW, z), color=C_Y, stroke_width=2.5, dash_length=0.12,
                         stroke_opacity=0.7))
    return g


# ---------------------------------------------------------------- الأسهم
def mach_arrow(a, b, color, width, tip, fletch=False, glow=True):
    """نفس شكل سهم القناة: رأس مشقوق بحافة عاجية ، لمعة على العود ، وريش اختياري."""
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0], 0.0])
    front = b - u * tip * NOTCH * 0.95

    def face(pts):
        f = VMobject().set_points_as_corners(pts).set_fill(color, 1.0)
        return f.set_stroke(IVORY_WHITE, width=1.8, opacity=0.85)

    g = VGroup()
    if glow:
        g.add(Line(a, front, color=color, stroke_width=width * 2.8, stroke_opacity=0.18))
    g.add(Line(a, front, color=THUMB_BG, stroke_width=width + 6), Line(a, front, color=color, stroke_width=width),
          Line(a, front, color=IVORY_WHITE, stroke_width=width * 0.22, stroke_opacity=0.65))
    if fletch:
        for sign in (1, -1):
            t = tip * 0.62
            w, base = n * sign * t * 0.55, a + u * 0.30
            g.add(face([base + u * t * 1.5, base + u * t * 0.95 + w, base + u * t * 0.15 + w, base + u * t * 0.7,
                        base + u * t * 1.5]))
    w = n * tip * HALF_WIDTH
    g.add(face([b, b - u * tip + w, b - u * tip * NOTCH, b - u * tip - w, b]))
    return g


def arrow_shadow(V, along, across, length):
    """ضل السهم الحقيقي على السطح: عود ورأس مشقوق ، بحواف ناعمة."""
    a, c = np.array(along, float), np.array(across, float)
    P = lambda l, s: tuple(a * l + c * s)
    head = 0.95
    g = VGroup()
    for grow, op in ((0.16, 0.20), (0.08, 0.32), (0.0, 0.78)):
        shaft = [P(0, -0.22 - grow), P(length - head * 0.8, -0.22 - grow), P(length - head * 0.8, 0.22 + grow),
                 P(0, 0.22 + grow)]
        tip = [P(length + grow, 0), P(length - head - grow, 0.52 + grow), P(length - head * NOTCH, 0),
               P(length - head - grow, -0.52 - grow)]
        g.add(quad(V, shaft, "#000000", op), quad(V, tip, "#000000", op))
    return g


# ---------------------------------------------------------------- المشهد
def build_what_is_vector(scene, ltr, line1, line2, badge_text, line1_width, line2_width, badge_width=3.5):
    scene.camera.background_color = THUMB_BG
    region = (0.55, 6.25, -3.15, 2.70) if ltr else (-6.15, -0.05, -3.15, 2.70)
    V = View(region)
    O, tip = V(0, 0, 0), V(VX, 0, VZ)

    walls = room(V, text_side=-1 if ltr else 1)
    beams = light_volume(V)
    shadows = VGroup(arrow_shadow(V, (1, 0, 0), (0, 1, 0), VX), arrow_shadow(V, (0, 0, 1), (0, 1, 0), VZ))
    lamps = VGroup(side_lamp(V), top_lamp(V))
    # المركبتين: أسهم صغيرة بستايل القناة على الضل
    comps = VGroup(mach_arrow(O, V(VX, 0, 0), C_X, 7, 0.34, glow=False), mach_arrow(O, V(0, 0, VZ), C_Y, 7, 0.34, glow=False))
    hero = VGroup(mach_arrow(O, tip, COPPER_TERRA, 17, 0.72, fletch=True), glow_dot(O, 1.4))
    guides = VGroup(*[DashedLine(tip, p, color=IVORY_WHITE, stroke_width=2.5, dash_length=0.11, stroke_opacity=0.55)
                      for p in (V(VX, 0, 0), V(0, 0, VZ))])

    def tx(tex, size, col, pos):
        m = MathTex(tex, tex_template=mach_math_template, font_size=size, color=col)
        edge = m.copy().set_fill(opacity=0).set_stroke(THUMB_BG, width=13)
        return VGroup(edge, m).move_to(pos)

    d = (tip - O) / np.linalg.norm(tip - O)
    labels = VGroup(
        tx(r"v_x", 92, C_X, V(VX * 0.52, -HW, 0) + np.array([0, -0.45, 0])),
        tx(r"v_y", 92, C_Y, V(0, -HW, VZ * 0.55) + np.array([-0.52, 0, 0])),
        tx(r"\vec{v}", 118, "#FFB48A", O + (tip - O) * 0.55 + np.array([-d[1], d[0], 0]) * 0.60),
    )

    title = title_block(
        line1, line2, badge_text,
        ltr=ltr, margin=MARGIN,
        line1_width=line1_width, line2_width=line2_width, badge_width=badge_width,
        line2_y=0.82 if ltr else 0.55, badge_gap=0.24, ltr_offsets=(1.05, -0.75),
    )
    title.shift(UP * ((FRAME_TOP - MARGIN) - title[3].get_top()[1]))
    brand = brand_mark_at(UR if ltr else UL)

    def m_(tex, col):
        return MathTex(tex, tex_template=mach_math_template, font_size=76, color=col)

    col_vec = m_(r"\begin{bmatrix}\phantom{v_x}\\[3pt]\phantom{v_y}\end{bmatrix}", IVORY_WHITE)
    entries = VGroup(m_(r"v_x", C_X), m_(r"v_y", C_Y)).arrange(DOWN, buff=0.34).move_to(col_vec)
    row = VGroup(m_(r"\vec{v}", "#FFB48A"), m_("=", IVORY_WHITE), VGroup(col_vec, entries)).arrange(RIGHT, buff=0.34)
    bottom = -(FRAME_TOP - MARGIN)
    top = title[2].get_bottom()[1] - 0.35
    row.scale(min(1.0, (top - bottom) / row.height))
    row.move_to([title[2].get_center()[0], (top + bottom) / 2, 0])

    tx0 = -4.0 if ltr else 4.0                            # تعتيم ناعم ورا الكلام
    shade = VGroup(*[Ellipse(width=8.6 - 4.2 * i / 14, height=9.6 - 4.0 * i / 14, stroke_width=0,
                             fill_color=THUMB_BG, fill_opacity=0.075).move_to([tx0, 0, 0]) for i in range(14)])

    fx, fy = FRAME_FX, FRAME_TOP                          # قص أي حاجة برا الإطار الداخلي
    mask = VGroup(*[
        Rectangle(width=w, height=h, stroke_width=0, fill_color=THUMB_BG, fill_opacity=1).move_to([x, y, 0])
        for x, y, w, h in ((0, fy + 1, 2 * fx + 4, 2), (0, -fy - 1, 2 * fx + 4, 2),
                           (-fx - 1, 0, 2, 2 * fy + 4), (fx + 1, 0, 2, 2 * fy + 4))])

    layers = (walls, shade, beams, shadows, lamps, guides, comps, hero, labels, mask,
              channel_frame(), title, brand, row)
    for z, m in enumerate(layers):
        m.set_z_index(z)
    scene.add(*layers)