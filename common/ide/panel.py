"""نافذة واحدة ملحومة: المحرر والفضاء فوق (تلتين)، والتيرمنال والخلاصة تحت (تلت)."""
import numpy as np
from manim import (
    DL, DOWN, DR, LEFT, RIGHT, UL, UP, UR, Circle, Intersection, Line, Rectangle,
    RoundedRectangle, VGroup, VMobject,
)

from .theme import (
    BAR, BORDER, CORAL, DIM, EDITOR, GOLD_LIGHT, TERM_BG, TXT,
    ar, mono,
)

WIN_W, WIN_H = 14.0, 7.75
W = WIN_W / 2
H_TOP, H_BOTTOM = WIN_H * 2 / 3, WIN_H / 3
H = H_TOP
SPLIT_Y = WIN_H / 2 - H_TOP
HEIGHT = {"ide": H_TOP, "space": H_TOP, "term": H_BOTTOM, "notes": H_BOTTOM}
CENTERS = {
    key: np.array([-W / 2 if key in ("ide", "term") else W / 2,
                   SPLIT_Y + h / 2 if h == H_TOP else SPLIT_Y - h / 2, 0])
    for key, h in HEIGHT.items()
}
TITLES = {"space": "فضاء المتجهات", "notes": "الخلاصة"}
ACTIVITY_W, TAB_H, STATUS_H = 0.38, 0.34, 0.22
TERM_HEAD, RADIUS = 0.46, 0.14


def _at(key, dx, dy):
    """نقطة بالنسبة لركن المربع الأعلى يسار (dy لتحت)."""
    return CENTERS[key] + np.array([-W / 2 + dx, HEIGHT[key] / 2 - dy, 0])

def _rect(key, dx, dy, w, h, color, opacity=1.0):
    r = Rectangle(width=w, height=h, stroke_width=0, fill_color=color, fill_opacity=opacity)
    return r.move_to(_at(key, dx + w / 2, dy + h / 2))


def _clip(mob, color):
    """يقص أي شريط على شكل النافذة المنحني، عشان أركانه ما تقطعش الإطار."""
    window = RoundedRectangle(width=WIN_W, height=WIN_H, corner_radius=RADIUS)
    return Intersection(mob, window, fill_color=color, fill_opacity=1, stroke_width=0)


def _tab_path(a, b, top, base, start=None, end=None):
    """تاب بارز: ركنين مدورين فوق، وانحناءة بتلحم في خط الهيدر تحت."""
    f, r = 0.11, 0.13
    y0, y1 = base[1], top
    p = VMobject()
    p.start_new_path(np.array([a - f if start is None else start, y0, 0]))
    if start is not None:
        p.add_line_to(np.array([a - f, y0, 0]))
    p.add_quadratic_bezier_curve_to(np.array([a, y0, 0]), np.array([a, y0 + f, 0]))
    p.add_line_to(np.array([a, y1 - r, 0]))
    p.add_quadratic_bezier_curve_to(np.array([a, y1, 0]), np.array([a + r, y1, 0]))
    p.add_line_to(np.array([b - r, y1, 0]))
    p.add_quadratic_bezier_curve_to(np.array([b, y1, 0]), np.array([b, y1 - r, 0]))
    p.add_line_to(np.array([b, y0 + f, 0]))
    p.add_quadratic_bezier_curve_to(np.array([b, y0, 0]), np.array([b + f, y0, 0]))
    if end is not None:
        p.add_line_to(np.array([end, y0, 0]))
    return p


def _terminal_header():
    """هيدر بلون، وبودي أغمق، والتاب المفتوح لونه من لون البودي."""
    g = VGroup(
        _rect("term", ACTIVITY_W, 0.02, W - ACTIVITY_W, TERM_HEAD - 0.02, BAR),
        _rect("term", ACTIVITY_W, TERM_HEAD, W - ACTIVITY_W, H_BOTTOM - TERM_HEAD - STATUS_H, TERM_BG))
    labels, px = [], ACTIVITY_W + 0.2
    for name in ("PROBLEMS", "OUTPUT", "TERMINAL"):
        on = name == "TERMINAL"
        label = mono(name, 10 if on else 9, TXT if on else DIM)
        px += 0.14 if on else 0
        labels.append(label.move_to(_at("term", px + label.width / 2, 0.27)))
        if on:
            a, b = px - 0.17, px + label.width + 0.17
        px += label.width + 0.3

    left = CENTERS["term"][0] - W / 2
    top = _at("term", 0, 0.08)[1]
    base = _at("term", 0, TERM_HEAD)
    fill = _tab_path(left + a, left + b, top, base)
    fill.add_line_to(fill.get_start() + DOWN * 0.03).set_fill(TERM_BG, 1).set_stroke(width=0)
    edge = _tab_path(left + a, left + b, top, base,
                     start=left + ACTIVITY_W, end=left + W)
    edge.set_stroke(CORAL, 2.6).set_fill(opacity=0)
    shell = mono("bash   +   ×", 9, DIM)
    g.add(fill, edge, *labels, shell.move_to(_at("term", W - 0.25 - shell.width / 2, 0.25)))
    return g


def _grid(key):
    """شبكة رمادي خافتة ورا الرسم والكلام."""
    c, h = CENTERS[key], HEIGHT[key]
    g = VGroup()
    for x in np.arange(-W / 2 + 0.5, W / 2 - 0.1, 0.55):
        g.add(Line(c + [x, -h / 2, 0], c + [x, h / 2, 0], color=BORDER,
                   stroke_width=1, stroke_opacity=0.35))
    for y in np.arange(-h / 2 + 0.3, h / 2 - 0.05, 0.55):
        g.add(Line(c + [-W / 2, y, 0], c + [W / 2, y, 0], color=BORDER,
                   stroke_width=1, stroke_opacity=0.35))
    return g


def panel(key, title=None):
    """جزء اليمين: شريط تاب بنفس ستايل المحرر + الشبكة."""
    # الفضاء خلفيته سودا زي التيرمنال، وشبكته 3D بيرسمها space3d
    back = (_clip(_rect(key, 0, 0, W, HEIGHT[key], TERM_BG), TERM_BG)
            if key == "space" else _grid(key))
    g = VGroup(back, _clip(_rect(key, 0, 0, W, TAB_H + 0.02, BAR), BAR))
    accent = GOLD_LIGHT if key == "space" else CORAL
    text = ar(title or TITLES[key], 14, accent, True)
    tab_w = text.width + 0.5
    g.add(_rect(key, 0, 0.02, tab_w, TAB_H, EDITOR), _rect(key, 0, 0.02, tab_w, 0.035, accent))
    g.add(text.move_to(_at(key, tab_w / 2, 0.215)))
    brand = mono("MACH-MATH", 10, GOLD_LIGHT)
    g.add(brand.move_to(_at(key, W - 0.2 - brand.width / 2, 0.19)))
    return g


def _left():
    """الأيقونات الجانبية، شريط تاب المحرر، وتابات التيرمنال."""
    g = VGroup(_clip(_rect("ide", 0, 0, ACTIVITY_W, WIN_H - STATUS_H, BAR), BAR))
    x = ACTIVITY_W / 2
    for i in range(4):
        color = GOLD_LIGHT if i == 0 else DIM
        if i == 0:       # الملفات
            icon = VGroup(Rectangle(width=0.13, height=0.17), Rectangle(width=0.13, height=0.17).shift(UP * 0.05 + RIGHT * 0.05))
        elif i == 1:     # البحث
            icon = VGroup(Circle(radius=0.07), Line([0.05, -0.05, 0], [0.12, -0.12, 0]))
        elif i == 2:     # Git
            icon = VGroup(Line([-0.05, -0.1, 0], [-0.05, 0.1, 0]), Line([-0.05, 0, 0], [0.07, 0.08, 0]),
                          Circle(radius=0.03).shift(LEFT * 0.05 + DOWN * 0.1), Circle(radius=0.03).shift(RIGHT * 0.07 + UP * 0.08))
        else:            # الإضافات
            icon = VGroup(*[Rectangle(width=0.08, height=0.08).shift(d * 0.055) for d in (UL, DL, DR)],
                          Rectangle(width=0.08, height=0.08).shift(UR * 0.075))
        icon.set_stroke(color, 1.6).set_fill(opacity=0)
        g.add(icon.move_to(_at("ide", x, 0.34 + 0.46 * i)))
    g.add(_rect("ide", 0.02, 0.16, 0.035, 0.36, CORAL))

    g.add(_rect("ide", ACTIVITY_W, 0.02, W - ACTIVITY_W, TAB_H, BAR))
    g.add(_terminal_header())
    return g


def _status():
    """شريط حالة واحد بعرض النافذة كلها."""
    y = -WIN_H / 2 + STATUS_H / 2 + 0.02
    bar = _clip(Rectangle(width=WIN_W, height=STATUS_H).move_to(
        [0, -WIN_H / 2 + STATUS_H / 2, 0]), BAR)
    left = mono("main", 9, CORAL)
    left.move_to([-WIN_W / 2 + 0.2 + left.width / 2, y, 0])
    right = mono("UTF-8    Python 3.10    MACH-MATH", 9, GOLD_LIGHT)
    right.move_to([WIN_W / 2 - 0.2 - right.width / 2, y, 0])
    return VGroup(bar, left, right)


def layout(titles=None):
    """النافذة كلها. titles مثلاً {"notes": "الابتسامة"}."""
    titles = titles or {}
    back = RoundedRectangle(width=WIN_W, height=WIN_H, corner_radius=RADIUS, stroke_width=0,
                            fill_color=EDITOR, fill_opacity=1)
    border = RoundedRectangle(width=WIN_W, height=WIN_H, corner_radius=RADIUS,
                              stroke_color=GOLD_LIGHT, stroke_width=3, fill_opacity=0)
    # الترتيب مهم: الرأسي الذهبي بيترسم بعد العرضي فيعدّي من فوقه
    lines = VGroup(
        Line([-WIN_W / 2 + ACTIVITY_W, SPLIT_Y, 0], [WIN_W / 2, SPLIT_Y, 0],
             color=CORAL, stroke_width=3),
        Line([0, -WIN_H / 2, 0], [0, WIN_H / 2, 0], color=GOLD_LIGHT, stroke_width=7))
    return VGroup(back, _left(), panel("space", titles.get("space")),
                  panel("notes", titles.get("notes")), lines, _status(), border)