import os

from manim import *
import numpy as np
from manim.utils.rate_functions import ease_in_cubic, ease_out_back

from channel.palette import (
    GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, COPPER_TERRA, IVORY_WHITE, STONE_AXIS, TEAL,
)
from episode_07_common import (
    ERR_RED, BG_CARD, U_C, W_C, H_C, V_C, SCALE_C, COMP_C, BASE_C,
    Plane2D, arrow2, live_arrow,
    _ar, _tex, _fit, _boxed, _chip, _Cap, _wait_until, _hud, _card, _panel, mt,
    play_chapter_title,
)

# الحلقة 07 — الفصل 2: التقاء القوتين — التركيبة الخطية
#   مستوى 2D نظيف على الشمال + كارت الحساب على اليمين، وبعدها صناديق الماتريوشكا والجسر المصفوفي.
#   u = 1e1+2e2 ، w = 3e1+1e2 ← v=u+w ← g=2v ← 2u+2w=g ← h=3u+2w=(9,8)

PHI0, THETA0 = 0, -90 * DEGREES

T = {
    "title_end": 3.5,    # نهاية عنوان الفصل وبداية ظهور المستوى والكارت
    "defs": 8.0,         # "متجه اسمه u.. وبيساوي 1e1 + 2e2"
    "w_def": 14.5,       # "ومتجه تاني اسمه w.. وبيساوي 3e1 + 1e2"
    "case1": 33.0,       # "في أول مثال، أنا هطبق عملية الجمع الأول"
    "v": 56.0,           # "v بتساوي 4e1 + 3e2"
    "closure": 63.0,     # "من شرط الإغلاق على عملية الجمع"
    "g": 78.0,           # "بعدين هنضرب v ده في رقم قياسي وليكن c=2"
    "g_eq": 96.2,        # "وبيساوي حاصل ضرب c في v.. واللي هتساوي 8e1+6e2"
    "ind": 128.8,        # "وإحنا سميناه وقتها الاستقلال عن البنية"
    "case2": 155.0,      # "دلوقتي خلينا نجرب مثال تاني هنطبق فيه الضرب الأول"
    "case2_eq": 178.4,   # "فالناتج هيكون هو نفسه المتجه g"
    "case3": 191.0,      # "لكن اللي أنا عايز أجربه هنا طريقة تانية"
    "h_sub": 230.5,      # "يعني هضرب 3 الأول في (1e1+2e2)..."
    "h_box": 271.8,      # "خليني بقى أبروزلك صيغة المتجه h دي"
    "three": 295.0,      # "بص، أنا في الصيغة دي عاوزك تاخد بالك من تلات حاجات"
    "lincomb": 363.5,    # "وبيسموها التركيب الخطي أو الـ Linear Combination"
    "matry": 383.0,      # "زي صناديق الماتريوشكا"
    "lists": 398.5,      # "تاني حاجة.. بقدر أمثل المتجه بقايمة أو اتنين"
    "basis": 483.0,      # "لكن u و w هما نفسهم متجهات أساس بتعبر عن متجهات"
    "matrix": 510.0,     # "وفي الحالة دي بتظهر فكرة المصفوفات كتحويلات خطية.. جسر"
    "end": 550.0,        # نهاية التسجيل (09:10)
}

ORG = (-6.2, -1.75)
UNIT = 0.55
CARD_C = (3.55, -0.15)
CARD_W, CARD_H = 5.5, 5.5
ROW_X = CARD_C[0]


def _vlabel(letter, color, size=34):
    return mt(r"\mathbf{" + letter + "}", size=size, colors={0: color})


def _tip_tag(txt, color, size=24):
    m = _tex(txt, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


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
    """خطين متقطّعين نازلين من راس السهم على المحورين، بلون السهم وشفافية 80% (بيتبعوا السهم وهو بيتمط/ينزلق/يختفي)."""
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


def _strip(scene, y, first, second, c_final):
    """شريط خطوتين صغير في الكارت: (1 first) ← (2 second) ← النتيجة g (القراءة من اليمين لليسار)."""
    def _pill(content, color):
        r = RoundedRectangle(corner_radius=0.12, width=1.12, height=0.38, stroke_color=color, stroke_width=1.6,
                             fill_color="#0A0805", fill_opacity=0.95)
        content.move_to(r)
        return VGroup(r, content)

    cmap = {"جمع": GOLD_LIGHT, "ضرب": COPPER_TERRA}
    p1 = _pill(_ar("1  " + first, 17, cmap[first], True), cmap[first])
    p2 = _pill(_ar("2  " + second, 17, cmap[second], True), cmap[second])
    p3 = _pill(_tex(r"\mathbf{g}", 24, c_final), c_final)
    a1 = Arrow(RIGHT * 0.26, LEFT * 0.26, buff=0, stroke_width=3, tip_length=0.12, color=IVORY_WHITE)
    a2 = Arrow(RIGHT * 0.26, LEFT * 0.26, buff=0, stroke_width=3, tip_length=0.12, color=IVORY_WHITE)
    g = VGroup(p1, a1, p2, a2, p3).arrange(LEFT, buff=0.12).move_to([ROW_X, y, 0])
    for i in (1, 2, 3, 4):
        g[i].set_opacity(0.35)
    return _hud(scene, g)


def _lit(strip, on):
    return [strip[i].animate.set_opacity(1.0 if i in on else 0.35) for i in range(5)]


def _vl(tex, color, size=30):
    """رمز المتجه (u, w, v ...) بجوار سهمه على الرسمة."""
    m = _tex(tex, size, color)
    m.set_stroke("#000000", 4, background=True)
    return m


# صيغة مكوّنة: عدد(مركّب) × متجه أساس
def _comb(a, b, size=34, lead=None, lead_color=IVORY_WHITE, comp_color=COMP_C):
    """[lead =] a e1 + b e2  — المركبات وردي ومتجهات الأساس أزرق."""
    parts, colors, i = [], {}, 0
    if lead is not None:
        parts += [lead, "="]
        colors[0] = lead_color
        i = 2
    parts += [str(a), r"\mathbf{e}_1", "+", str(b), r"\mathbf{e}_2"]
    colors.update({i: comp_color, i + 1: BASE_C, i + 3: comp_color, i + 4: BASE_C})
    return mt(*parts, size=size, colors=colors)


def _mbox(label_tex, w, h, color, center, big=None, label_color=None, size=34):
    """صندوق ماتريوشكا: إطار + عنوان صغير في الركن (+ رقم كبير اختياري في النص)."""
    rect = RoundedRectangle(corner_radius=0.18, width=w, height=h, stroke_color=color, stroke_width=2.4,
                            fill_color=color, fill_opacity=0.07)
    lab = _tex(label_tex, size, label_color or color)
    lab.move_to(rect.get_corner(UL) + np.array([0.38, -0.34, 0]))
    g = VGroup(rect, lab)
    if big is not None:
        b = _tex(big, int(size * 1.55), TEAL)
        b.move_to(rect.get_center() + DOWN * 0.1)
        g.add(b)
    g.move_to(np.array([center[0], center[1], 0.0]))
    return g


# ---------------------------------------------------------------
# صناديق فاخرة بغطاء بينفتح (مرسومة بالكود): ظل متدرج + حافة نحاسية + مسامير + غطاء بقفل
# ---------------------------------------------------------------
_DARK = ManimColor("#0B0805")


def _shade(color, k):
    return interpolate_color(ManimColor(color), _DARK, k)


class _Chest:
    def __init__(self, w, h, color, letter_tex, center, esize=64, lsize=34):
        cx, cy = center
        self.w, self.h, self.color, self.c = w, h, color, (cx, cy)
        self.lsize, self.esize = lsize, esize
        C = np.array([cx, cy, 0.0])
        shadow = VGroup(*[
            RoundedRectangle(corner_radius=0.22 + 0.05 * i, width=w + 0.12 * i + 0.04, height=h + 0.12 * i + 0.04,
                             stroke_width=0, fill_color="#000000", fill_opacity=0.15)
            .move_to(C + DOWN * (0.12 + 0.04 * i)) for i in range(5)])
        body = RoundedRectangle(corner_radius=0.18, width=w, height=h, stroke_color=color, stroke_width=3.0)
        body.set_fill([_shade(color, 0.80), _shade(color, 0.93)], opacity=1.0)
        body.move_to(C)
        trim = RoundedRectangle(corner_radius=0.13, width=w - 0.26, height=h - 0.26, stroke_color=color,
                                stroke_width=1.0, stroke_opacity=0.5, fill_opacity=0).move_to(C)
        well = RoundedRectangle(corner_radius=0.10, width=w - 0.5, height=h - 0.5, stroke_width=0,
                                fill_color="#050403", fill_opacity=0.95).move_to(C)
        wt = well.get_top()
        well_shade = VGroup(*[
            Rectangle(width=w - 0.62, height=0.07, stroke_width=0, fill_color="#000000",
                      fill_opacity=0.5 - 0.11 * i).move_to(wt + DOWN * (0.07 + 0.07 * i)) for i in range(4)])
        glow = RoundedRectangle(corner_radius=0.10, width=w - 0.5, height=h - 0.5, stroke_width=0,
                                fill_color=color, fill_opacity=0.0).move_to(C)
        bevel = Line(body.get_corner(UL) + np.array([0.28, -0.045, 0]), body.get_corner(UR) + np.array([-0.28, -0.045, 0]),
                     color="#FFFFFF", stroke_width=1.2, stroke_opacity=0.22)
        rivets = VGroup(*[Dot(radius=0.045, color=color).set_opacity(0.85)
                          .move_to(body.get_corner(cr) + np.array([0.2 * -cr[0] * -1 * -1, 0, 0])) for cr in (UL, UR, DL, DR)])
        for dtt, cr in zip(rivets, (UL, UR, DL, DR)):
            dtt.move_to(body.get_corner(cr) + np.array([-0.2 * cr[0], -0.2 * cr[1], 0]))
        # الغطاء
        plate = RoundedRectangle(corner_radius=0.18, width=w, height=h, stroke_color=color, stroke_width=3.2)
        plate.set_fill([_shade(color, 0.58), _shade(color, 0.84)], opacity=1.0).move_to(C)
        plate_trim = RoundedRectangle(corner_radius=0.13, width=w - 0.26, height=h - 0.26, stroke_color=color,
                                      stroke_width=1.2, stroke_opacity=0.65, fill_opacity=0).move_to(C)
        band_a = Line(C + np.array([-w / 2 + 0.2, h * 0.30, 0]), C + np.array([w / 2 - 0.2, h * 0.30, 0]),
                      color=color, stroke_width=1.4, stroke_opacity=0.55)
        band_b = Line(C + np.array([-w / 2 + 0.2, -h * 0.30, 0]), C + np.array([w / 2 - 0.2, -h * 0.30, 0]),
                      color=color, stroke_width=1.4, stroke_opacity=0.55)
        clasp = RoundedRectangle(corner_radius=0.07, width=0.46, height=0.34, stroke_color=color, stroke_width=2.0,
                                 fill_color=_shade(color, 0.35), fill_opacity=1.0).move_to(C + DOWN * (h / 2 - 0.02))
        key = VGroup(Circle(radius=0.045, stroke_width=0, fill_color="#0B0805", fill_opacity=1),
                     Rectangle(width=0.032, height=0.09, stroke_width=0, fill_color="#0B0805", fill_opacity=1)
                     .shift(DOWN * 0.07)).move_to(clasp.get_center())
        hl = Line(body.get_corner(UL) + np.array([0.28, -0.05, 0]), body.get_corner(UR) + np.array([-0.28, -0.05, 0]),
                  color="#FFFFFF", stroke_width=1.6, stroke_opacity=0.30)
        self.lid = VGroup(plate, plate_trim, band_a, band_b, hl, clasp, key)
        self.emb = _tex(letter_tex, esize, color).move_to(C + UP * 0.02)
        self.glow = glow
        self.g = VGroup(shadow, body, trim, well, well_shade, glow, bevel, rivets, self.lid, self.emb)

    def label_pos(self):
        return np.array([self.c[0] - self.w / 2 + 0.38, self.c[1] + self.h / 2 - 0.34, 0.0])


def _open_chest(scene, ch, rt=1.5):
    """الغطاء يتقلب لفوق (مفصلة من الحافة العلوية)، الإضاءة تطلع من جوه، والرمز ينزل الركن كعنوان."""
    k = ch.lsize / ch.esize
    scene.play(ch.lid.animate.stretch(0.08, 1, about_edge=UP),
               ch.glow.animate.set_fill(opacity=0.30),
               ch.emb.animate.scale(k).move_to(ch.label_pos()),
               run_time=rt * 0.6, rate_func=ease_in_cubic)
    scene.play(ch.lid.animate.shift(UP * 0.14).set_opacity(0.0),
               ch.glow.animate.set_fill(opacity=0.05),
               run_time=rt * 0.4)


def _tile(box_c, k, num, base, col_n, col_b, color):
    m = mt(str(num), base, size=30, colors={0: col_n, 1: col_b})
    r = RoundedRectangle(corner_radius=0.12, width=1.25, height=0.62, stroke_color=color, stroke_width=1.8)
    r.set_fill([_shade("#8A7A60", 0.55), _shade("#8A7A60", 0.88)], opacity=1.0)
    sh = VGroup(*[RoundedRectangle(corner_radius=0.14 + 0.03 * i, width=1.25 + 0.06 * i, height=0.62 + 0.06 * i,
                                   stroke_width=0, fill_color="#000000", fill_opacity=0.2)
                  .move_to(DOWN * (0.05 + 0.025 * i)) for i in range(3)])
    hl = Line(r.get_corner(UL) + np.array([0.14, -0.035, 0]), r.get_corner(UR) + np.array([-0.14, -0.035, 0]),
              color="#FFFFFF", stroke_width=1.0, stroke_opacity=0.3)
    g = VGroup(sh, r, hl, m.move_to(r))
    g.move_to([box_c[0], box_c[1] - 0.15 + (0.38 if k == 0 else -0.38), 0])
    return g


def play_scene02(scene):
    scene.set_camera_orientation(phi=PHI0, theta=THETA0)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, y=-3.25, x=-3.2, max_w=6.4, wrap=True)

    title = play_chapter_title(scene, "الفصل الثاني", "التقاء القوتين\nالتركيبة الخطية",
                               hold=1.3, k_in=0.5, t_in=0.8, t_out=0.9)

    # ==========================================================
    # أ) المستوى + الكارت
    # ==========================================================
    plane = Plane2D(ORG, UNIT, xr=(0, 9), yr=(0, 9), label_step=1)
    _hud(scene, plane, z=1)
    P = plane.P
    card = _panel(scene, width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0],
                  title="التركيبة الخطية", title_font_size=20)

    _wait_until(scene, t0, T["title_end"])
    # متجهات الأساس e₁ و e₂ على الرسمة (شفافية 50%)
    b1 = arrow2(P(0, 0), P(1, 0), BASE_C, width=4.5, tip=0.14, z=3)
    b2 = arrow2(P(0, 0), P(0, 1), BASE_C, width=4.5, tip=0.14, z=3)
    lb1 = _vl(r"\mathbf{e}_1", BASE_C, 22).move_to(P(0.5, 0) + LEFT * 0.07 + DOWN * 0.24)
    lb2 = _vl(r"\mathbf{e}_2", BASE_C, 22).move_to(P(0, 0.5) + LEFT * 0.2)
    basis = _hud(scene, VGroup(b1, b2, lb1, lb2), z=3)
    basis.set_opacity(0.5)
    scene.play(FadeIn(plane, shift=UP * 0.1), FadeIn(basis), card.animate_shell(run_time=1.2, show_reflection=False), run_time=1.2)

    def row(m, y, w=4.9):
        _fit(m, w)
        m.move_to([ROW_X, y, 0])
        return _hud(scene, m)

    ru = row(_comb(1, 2, lead=r"\mathbf{u}", lead_color=U_C, comp_color=U_C), 1.36)
    rw = row(_comb(3, 1, lead=r"\mathbf{w}", lead_color=W_C, comp_color=W_C), 0.66)

    # ---------- u و w ----------
    _wait_until(scene, t0, T["defs"])
    ku, kw = ValueTracker(1.0), ValueTracker(1.0)
    a_u = _hud(scene, live_arrow(plane, U_C, (1, 2), ku, width=6.5), z=6)
    t_u = _hud(scene, _tip_tag("(1,2)", U_C).move_to(P(1, 2) + UP * 0.27 + LEFT * 0.04), z=7)
    l_u = _hud(scene, _vl(r"\mathbf{u}", U_C).move_to(P(0, 1.36) + RIGHT * 0.185), z=7)
    ku.set_value(0.04)
    a_u.update()      # السهم بيبدأ مضغوط عند الصفر وبيتمدّد
    scene.add(a_u)
    _drops(scene, plane, a_u, U_C)
    scene.play(ku.animate.set_value(1.0), FadeIn(ru, shift=UP * 0.12), FadeIn(t_u), FadeIn(l_u), run_time=1.3, rate_func=smooth)

    _wait_until(scene, t0, T["w_def"])
    sw = ValueTracker(0.0)   # انزلاق w على طول u : بداية w = (sw, 2·sw)
    su = ValueTracker(1.0)   # لما u يتمط (الحالة 2) w بيمشي مع راسه
    a_w = _hud(scene, live_arrow(plane, W_C, (3, 1), kw, start=lambda: (sw.get_value() * su.get_value(), 2 * sw.get_value() * su.get_value()),
                                 width=6.5), z=6)
    t_w = _hud(scene, _tip_tag("(3,1)", W_C).move_to(P(3, 1) + RIGHT * 0.43 + UP * 0.08), z=7)
    l_w = _hud(scene, _vl(r"\mathbf{w}", W_C).move_to(P(2.5, 0.83) + DOWN * 0.22), z=7)
    kw.set_value(0.04)
    a_w.update()
    scene.add(a_w)
    _drops(scene, plane, a_w, W_C)
    scene.play(kw.animate.set_value(1.0), FadeIn(rw, shift=UP * 0.12), FadeIn(t_w), FadeIn(l_w), run_time=1.3, rate_func=smooth)

    # ---------- الحالة 1: الجمع أولًا ----------
    _wait_until(scene, t0, T["case1"])
    cap.set("الحالة 1: نجمع الأول.. وبعدين نضرب", GOLD_LIGHT)
    # w بينزلق على طول u لحد راس u (من غير نسخة تانية)
    scene.play(FadeOut(t_w), FadeOut(l_w), run_time=0.4)
    scene.play(sw.animate.set_value(1.0), run_time=2.0, rate_func=smooth)
    l_w2 = _hud(scene, _vl(r"\mathbf{w}", W_C).move_to(P(2.5, 2.5) + UP * 0.3), z=7)
    scene.play(FadeIn(l_w2), run_time=0.4)
    strip1 = _strip(scene, -2.16, "جمع", "ضرب", H_C)
    scene.play(FadeIn(strip1, shift=UP * 0.1), run_time=0.7)

    _wait_until(scene, t0, T["v"])
    a_v = _hud(scene, arrow2(P(0, 0), P(4, 3), V_C, width=7.5), z=12)
    t_v = _hud(scene, _tip_tag("(4,3)", V_C).move_to(P(4, 3) + RIGHT * 0.36 + DOWN * 0.1), z=13)
    r_v = row(mt(r"\mathbf{v}", "=", r"\mathbf{u}", "+", r"\mathbf{w}", "=", "4", r"\mathbf{e}_1", "+", "3",
                 r"\mathbf{e}_2", size=34,
                 colors={0: V_C, 2: U_C, 4: W_C, 6: V_C, 7: BASE_C, 9: V_C, 10: BASE_C}), -0.04)
    l_v = _hud(scene, _vl(r"\mathbf{v}", V_C).move_to(P(2.4, 1.8) + RIGHT * 0.1 + DOWN * 0.17), z=9)
    _drops(scene, plane, a_v, V_C, z=3)
    scene.play(GrowFromPoint(a_v, P(0, 0)), FadeIn(t_v), FadeIn(l_v), FadeIn(r_v, shift=UP * 0.12), run_time=1.4)

    _wait_until(scene, t0, T["closure"])
    cap.set("الجمع بيطلّعنا متجه جوه نفس الفضاء (شرط الإغلاق)", TEAL)
    chip_cl = _hud(scene, _chip("v ∈ نفس الفضاء  ✓", GOLD_LIGHT, 18).move_to([P(4, 3)[0], 0.72, 0]))
    ring_v = Circle(radius=0.12, stroke_color=GOLD_LIGHT, stroke_width=4, fill_opacity=0).move_to(P(4, 3))
    _hud(scene, ring_v, z=14)
    scene.add(ring_v)
    scene.play(FadeIn(chip_cl, shift=UP * 0.1), ring_v.animate.scale(4.5).set_stroke(opacity=0, width=1.0), run_time=1.2)
    scene.remove(ring_v)
    scene.play(Indicate(a_v, color=GOLD_LIGHT, scale_factor=1.05), run_time=1.0)

    # ---------- الضرب في c=2 ----------
    _wait_until(scene, t0, T["g"])
    cap.set("نضرب v في الرقم القياسي c = 2", SCALE_C, extra=[FadeOut(chip_cl), *_lit(strip1, {1, 2, 3})])
    kv = ValueTracker(1.0)
    a_g = _hud(scene, live_arrow(plane, H_C, (4, 3), kv, width=7.5), z=9)
    a_g.set_opacity(0.0)
    scene.add(a_g)
    _drops(scene, plane, a_g, H_C, z=2)
    scene.play(a_g.animate.set_opacity(1.0), run_time=0.4)
    t_g = _hud(scene, _tip_tag("(8,6)", H_C).move_to(P(8, 6) + UR * 0.22), z=9)
    scene.play(kv.animate.set_value(2.0), run_time=1.6, rate_func=smooth)
    l_g = _hud(scene, _vl(r"\mathbf{g}", H_C).move_to(P(6, 4.5) + RIGHT * 0.2 + DOWN * 0.26), z=9)
    scene.play(FadeIn(t_g), FadeIn(l_g), *_lit(strip1, {0, 1, 2, 3, 4}), run_time=0.5)

    _wait_until(scene, t0, T["g_eq"])
    r_g = row(mt(r"\mathbf{g}", "=", "2", r"\mathbf{v}", "=", "8", r"\mathbf{e}_1", "+", "6", r"\mathbf{e}_2",
                 size=34, colors={0: H_C, 2: SCALE_C, 3: V_C, 5: H_C, 6: BASE_C, 8: H_C, 9: BASE_C}), -0.74)
    scene.play(FadeIn(r_g, shift=UP * 0.12), run_time=0.9)
    _wait_until(scene, t0, 99.3)
    scene.play(Indicate(r_v, color=V_C, scale_factor=1.06), run_time=1.2)
    _wait_until(scene, t0, 105.5)
    scene.play(Indicate(r_g, color=H_C, scale_factor=1.06), run_time=1.2)

    # ---------- الاستقلال عن البنية ----------
    _wait_until(scene, t0, T["ind"])
    tag = _hud(scene, _chip("الاستقلال عن البنية", GOLD_LIGHT, 22, pad_x=0.3, pad_y=0.08).move_to([ROW_X, -1.42, 0]))
    cap.set("ده بالظبط شرط: الاستقلال عن البنية  c(u+w) = cu + cw", GOLD_BRIGHT, extra=[FadeIn(tag, shift=UP * 0.1)])

    # ---------- الحالة 2: الضرب أولًا ----------
    _wait_until(scene, t0, T["case2"])
    strip2 = _strip(scene, -2.63, "ضرب", "جمع", H_C)
    cap.set("الحالة 2: نضرب كل متجه في 2 الأول.. وبعدين نجمع", GOLD_LIGHT,
            extra=[FadeOut(a_v), FadeOut(t_v), FadeOut(l_v), FadeOut(tag),
                   FadeOut(t_u), FadeOut(l_u), FadeOut(l_w2), FadeOut(t_g), FadeOut(l_g),
                   a_g.animate.set_opacity(0.0), FadeIn(strip2, shift=UP * 0.1)], run_time=0.8)
    # w يرجع لنقطة الأصل الأول قبل التمديد
    scene.play(sw.animate.set_value(0.0), run_time=1.2, rate_func=smooth)
    scene.play(FadeIn(l_u), FadeIn(l_w), run_time=0.4)

    # ضرب u و w في 2 عند نقطة الأصل ("لو ضربنا المتجهين u و w في نفس الرقم اللي هو 2")
    _wait_until(scene, t0, 170.6)
    scene.play(FadeOut(l_u), FadeOut(l_w), run_time=0.3)
    scene.play(ku.animate.set_value(2.0), run_time=1.3, rate_func=smooth)
    l_2u = _hud(scene, _vl(r"2\mathbf{u}", U_C).move_to(P(0, 2.73) + RIGHT * 0.38), z=11)
    t_2u = _hud(scene, _tip_tag("(2,4)", U_C).move_to(P(2, 4) + UP * 0.27 + LEFT * 0.3), z=7)
    scene.play(FadeIn(l_2u), FadeIn(t_2u), run_time=0.3)
    scene.play(kw.animate.set_value(2.0), run_time=1.3, rate_func=smooth)
    l_2w0 = _hud(scene, _vl(r"2\mathbf{w}", W_C).move_to(P(3.0, 1.0) + DOWN * 0.28), z=11)
    t_2w0 = _hud(scene, _tip_tag("(6,2)", W_C).move_to(P(6, 2) + RIGHT * 0.43 + UP * 0.08), z=7)
    scene.play(FadeIn(l_2w0), FadeIn(t_2w0), *_lit(strip2, {0, 1, 2}), run_time=0.4)

    # 2w ينزلق على طول 2u لحد راسه ("بعدين جمعنا الناتجين على بعض")
    _wait_until(scene, t0, 175.0)
    scene.play(FadeOut(l_2w0), FadeOut(t_2w0), run_time=0.3)
    su.set_value(2.0)   # sw = 0 دلوقتي فبداية 2w عند الأصل ومش هينط
    scene.play(sw.animate.set_value(1.0), run_time=1.8, rate_func=smooth)
    l_2w = _hud(scene, _vl(r"2\mathbf{w}", W_C).move_to(P(5, 5) + UP * 0.3), z=11)
    scene.play(FadeIn(l_2w), run_time=0.3)

    _wait_until(scene, t0, T["case2_eq"])
    r_2 = row(mt("2", r"\mathbf{u}", "+", "2", r"\mathbf{w}", "=", "8", r"\mathbf{e}_1", "+", "6", r"\mathbf{e}_2",
                 "=", r"\mathbf{g}", size=34,
                 colors={0: SCALE_C, 1: U_C, 3: SCALE_C, 4: W_C, 6: H_C, 7: BASE_C, 9: H_C, 10: BASE_C, 12: H_C}),
              -1.44)
    scene.play(a_g.animate.set_opacity(1.0), FadeIn(t_g), FadeIn(l_g),
               FadeIn(r_2, shift=UP * 0.12), *_lit(strip2, {0, 1, 2, 3, 4}), run_time=0.9)
    scene.play(Indicate(a_g, color=H_C, scale_factor=1.04),
               Indicate(strip1[4], color=H_C, scale_factor=1.25), Indicate(strip2[4], color=H_C, scale_factor=1.25),
               run_time=1.2)
    _wait_until(scene, t0, 183.2)
    cap.set("نفس النتيجة g.. اللي اتغير بس ترتيب العمليتين", TEAL)

    # ---------- تنظيف ← الحالة 3 ----------
    _wait_until(scene, t0, T["case3"])
    cap.clear(extra=[FadeOut(VGroup(a_g, t_g, l_g, l_2u, t_2u, l_2w, ru, rw, r_v, r_g, r_2, strip1, strip2))], run_time=0.8)
    ru3 = row(_comb(1, 2, lead=r"\mathbf{u}", lead_color=U_C, comp_color=U_C), 1.36)
    rw3 = row(_comb(3, 1, lead=r"\mathbf{w}", lead_color=W_C, comp_color=W_C), 0.66)
    # u و w يرجعوا لطولهم الطبيعي (w ماشي مع راس u)، وبعدين w ينزلق لنقطة الأصل
    scene.play(ku.animate.set_value(1.0), su.animate.set_value(1.0), kw.animate.set_value(1.0),
               run_time=1.5, rate_func=smooth)
    scene.play(sw.animate.set_value(0.0), run_time=1.3, rate_func=smooth)
    l_u3 = _hud(scene, _vl(r"\mathbf{u}", U_C).move_to(P(0, 1.36) + RIGHT * 0.185), z=7)
    l_w3 = _hud(scene, _vl(r"\mathbf{w}", W_C).move_to(P(2.5, 0.83) + DOWN * 0.22), z=7)
    scene.play(FadeIn(l_u3), FadeIn(l_w3), run_time=0.5)

    _wait_until(scene, t0, 199.8)
    cap.set("الحالة 3: نضرب كل متجه في رقم مختلف", GOLD_LIGHT,
            extra=[FadeIn(ru3, shift=UP * 0.1), FadeIn(rw3, shift=UP * 0.1)])
    r_h1 = row(mt(r"\mathbf{h}", "=", "3", r"\mathbf{u}", "+", "2", r"\mathbf{w}", size=40,
                  colors={0: GOLD_LIGHT, 2: SCALE_C, 3: U_C, 5: SCALE_C, 6: W_C}), -0.04)

    # مط u ×3 ("أضرب المتجه u في d بيساوي 3")
    _wait_until(scene, t0, 206.8)
    scene.play(FadeOut(l_u3), FadeOut(l_w3), FadeIn(r_h1, shift=UP * 0.12), run_time=0.5)
    scene.play(ku.animate.set_value(3.0), run_time=1.6, rate_func=smooth)
    l_3u = _hud(scene, _vl(r"3\mathbf{u}", U_C).move_to(P(0, 2.9) + RIGHT * 0.4), z=11)
    t_3u = _hud(scene, _tip_tag("(3,6)", U_C).move_to(P(3, 6) + UP * 0.27 + LEFT * 0.3), z=7)
    scene.play(FadeIn(l_3u), FadeIn(t_3u), run_time=0.4)

    # مط w ×2 ("وأضرب المتجه w في c بيساوي 2")
    _wait_until(scene, t0, 212.9)
    scene.play(kw.animate.set_value(2.0), run_time=1.5, rate_func=smooth)

    # 2w ينزلق على طول 3u + ظهور h ("بعدين أجمع النواتج.. بالمتجه h")
    _wait_until(scene, t0, 216.7)
    su.set_value(3.0)   # sw = 0 دلوقتي فبداية w لسه عند الأصل
    scene.play(sw.animate.set_value(1.0), run_time=2.0, rate_func=smooth)
    l_3w = _hud(scene, _vl(r"2\mathbf{w}", W_C).move_to(P(6, 7) + UP * 0.3), z=11)
    h_tip = _hud(scene, _tip_tag("(9,8)", GOLD_LIGHT, 26).move_to(P(9, 8) + UR * 0.24), z=9)
    l_h = _hud(scene, _vl(r"\mathbf{h}", GOLD_LIGHT).move_to(P(6, 5.33) + RIGHT * 0.2 + DOWN * 0.26), z=11)
    a_h = _hud(scene, arrow2(P(0, 0), P(9, 8), GOLD_LIGHT, width=8.0), z=11)
    _drops(scene, plane, a_h, GOLD_LIGHT, z=3)
    scene.play(GrowFromPoint(a_h, P(0, 0)), FadeIn(h_tip), FadeIn(l_3w), FadeIn(l_h), run_time=1.3)

    # ---------- التعويض ----------
    _wait_until(scene, t0, T["h_sub"])
    r_h2 = row(mt("=", "3", "(", "1", r"\mathbf{e}_1", "+", "2", r"\mathbf{e}_2", ")", "+", "2", "(", "3",
                  r"\mathbf{e}_1", "+", "1", r"\mathbf{e}_2", ")", size=32,
                  colors={1: SCALE_C, 3: U_C, 4: BASE_C, 6: U_C, 7: BASE_C,
                          10: SCALE_C, 12: W_C, 13: BASE_C, 15: W_C, 16: BASE_C}), -0.74)
    scene.play(FadeIn(r_h2, shift=UP * 0.1), run_time=1.0)

    _wait_until(scene, t0, 241.3)
    r_h3 = row(mt("=", "3", r"\mathbf{e}_1", "+", "6", r"\mathbf{e}_2", "+", "6", r"\mathbf{e}_1", "+", "2",
                  r"\mathbf{e}_2", size=32,
                  colors={1: U_C, 2: BASE_C, 4: U_C, 5: BASE_C, 7: W_C, 8: BASE_C, 10: W_C, 11: BASE_C}), -1.44)
    scene.play(FadeIn(r_h3, shift=UP * 0.1), run_time=1.0)

    _wait_until(scene, t0, 249.0)
    r_h4 = row(mt("=", "9", r"\mathbf{e}_1", "+", "8", r"\mathbf{e}_2", size=40,
                  colors={1: GOLD_LIGHT, 2: BASE_C, 4: GOLD_LIGHT, 5: BASE_C}), -2.14)
    scene.play(FadeIn(r_h4, shift=UP * 0.1), run_time=1.0)

    # ---------- إبروزة الصيغة ----------
    _wait_until(scene, t0, T["h_box"])
    final = _hud(scene, _boxed(
        mt(r"\mathbf{h}", "=", "3", r"\mathbf{u}", "+", "2", r"\mathbf{w}", "=", "9", r"\mathbf{e}_1", "+", "8",
           r"\mathbf{e}_2", size=44,
           colors={0: GOLD_LIGHT, 2: SCALE_C, 3: U_C, 5: SCALE_C, 6: W_C, 8: GOLD_LIGHT, 9: BASE_C, 11: GOLD_LIGHT, 12: BASE_C}),
        GOLD_BRIGHT, 0.4, 0.28).move_to([0.0, 0.2, 0]), z=110)
    final.set_z_index(110)
    cap.clear(run_time=0.4,
              extra=[FadeOut(VGroup(plane, basis, a_u, a_w, a_h, h_tip, t_3u, l_3u, l_3w, l_h, ru3, rw3, r_h1, r_h2, r_h3, r_h4)),
                     FadeOut(card)])
    scene.play(FadeIn(final, scale=0.9), run_time=1.0)
    scene.play(Indicate(final, color=GOLD_BRIGHT, scale_factor=1.05), run_time=1.0)
    cap.x = 0.0   # الشاشة بقت كلها للصيغة: الشارة في النص
    cap.set("أهم صيغة في الجبر الخطي كله", GOLD_BRIGHT)
    _wait_until(scene, t0, 284.0)
    scene.play(Indicate(final, color=GOLD_BRIGHT, scale_factor=1.05), run_time=1.0)

    # ---------- التلات حاجات ----------
    _wait_until(scene, t0, T["three"])
    cap.clear(extra=[final.animate.scale(0.82).move_to([0.0, 3.05, 0])], run_time=0.9)
    cap.x = 0.0
    badges = _hud(scene, VGroup(
        _chip("1  الصيغة بتستخدم قواعد المتجهات", COPPER_TERRA, 19),
        _chip("2  نفس المتجه بقوائم مختلفة", TEAL, 19),
        _chip("3  متجهات الأساس نفسها", GOLD_LIGHT, 19)).arrange(LEFT, buff=0.3).move_to([0.0, -1.3, 0]).set_z_index(100))
    badges = _fit(badges, 12.6)
    scene.play(LaggedStart(*[FadeIn(b, shift=UP * 0.12) for b in badges[::-1]], lag_ratio=0.5), run_time=2.6)

    _wait_until(scene, t0, 300.0)
    scene.play(Indicate(badges[0], color=COPPER_TERRA, scale_factor=1.08), run_time=1.0)

    # --- أ) تذكير الحلقة 4: بنية صيغة المتجه (301.2s → 321s) ---
    _wait_until(scene, t0, 301.2)
    ep4_tag = _hud(scene, _chip("الحلقة 4: الصيغة نفسها بتستخدم قواعد المتجهات", COPPER_TERRA, 20).move_to([0.0, 2.15, 0]))
    tmpl = _hud(scene, mt("c_1", r"\mathbf{b}_1", "+", "c_2", r"\mathbf{b}_2", size=46,
                          colors={0: COMP_C, 1: BASE_C, 3: COMP_C, 4: BASE_C}).move_to([-1.2, 1.15, 0]))
    scene.play(FadeIn(ep4_tag, shift=UP * 0.1), FadeIn(tmpl, shift=UP * 0.1), run_time=1.0)

    _wait_until(scene, t0, 309.5)
    lbl_c = _hud(scene, _chip("أرقام المركبات", COMP_C, 18, pad_x=0.2, pad_y=0.08).move_to([-2.8, 0.15, 0]))
    lbl_b = _hud(scene, _chip("متجهات الأساس", BASE_C, 18, pad_x=0.2, pad_y=0.08).move_to([0.2, 0.15, 0]))
    arr_c1 = _hud(scene, arrow2(lbl_c.get_top() + LEFT * 0.15, tmpl[0].get_bottom() + DOWN * 0.08, COMP_C, width=3.2, tip=0.11))
    arr_c2 = _hud(scene, arrow2(lbl_c.get_top() + RIGHT * 0.15, tmpl[3].get_bottom() + DOWN * 0.08, COMP_C, width=3.2, tip=0.11))
    arr_b1 = _hud(scene, arrow2(lbl_b.get_top() + LEFT * 0.15, tmpl[1].get_bottom() + DOWN * 0.08, BASE_C, width=3.2, tip=0.11))
    arr_b2 = _hud(scene, arrow2(lbl_b.get_top() + RIGHT * 0.15, tmpl[4].get_bottom() + DOWN * 0.08, BASE_C, width=3.2, tip=0.11))
    phase_a_labels = VGroup(lbl_c, lbl_b, arr_c1, arr_c2, arr_b1, arr_b2)
    scene.play(FadeIn(phase_a_labels, shift=UP * 0.08), run_time=0.9)

    _wait_until(scene, t0, 314.2)
    tmpl_res = _hud(scene, VGroup(_tex("=", 40, GOLD_LIGHT), _chip("الصيغة النهائية للمتجه", GOLD_LIGHT, 20))
                    .arrange(RIGHT, buff=0.2).next_to(tmpl, RIGHT, buff=0.28))
    scene.play(Indicate(tmpl[2], color=GOLD_BRIGHT, scale_factor=1.4), FadeIn(tmpl_res, shift=LEFT * 0.12), run_time=0.9)
    phase_a = VGroup(ep4_tag, tmpl, phase_a_labels, tmpl_res)

    # --- ب) إسقاط القاعدة على h = 3u + 2w (321.1s → 338.9s) ---
    _wait_until(scene, t0, 321.1)
    h_ex = _hud(scene, mt(r"\mathbf{h}", "=", "3", r"\mathbf{u}", "+", "2", r"\mathbf{w}", size=52,
                          colors={0: GOLD_LIGHT, 2: SCALE_C, 3: U_C, 5: SCALE_C, 6: W_C}).move_to([0.0, 1.15, 0]))
    for m in (h_ex[0], h_ex[1], h_ex[2]):
        m.shift(LEFT * 0.12)
    h_ex[3].shift(RIGHT * 0.06)
    h_ex[5].shift(LEFT * 0.06)
    h_ex[6].shift(RIGHT * 0.12)

    def _tight_box(mob, col):
        return _hud(scene, RoundedRectangle(
            corner_radius=0.10,
            width=mob.width + 0.09,
            height=mob.height + 0.16,
            stroke_color=col,
            stroke_width=2.5,
        ).move_to(mob))

    scene.play(FadeOut(phase_a), FadeIn(h_ex, shift=UP * 0.12), run_time=1.0)

    _wait_until(scene, t0, 326.8)
    box_3 = _tight_box(h_ex[2], SCALE_C)
    box_2 = _tight_box(h_ex[5], SCALE_C)
    tag_new_c = _hud(scene, _chip("مركبات جديدة", SCALE_C, 20).move_to([0.0, 2.1, 0]))
    ac3 = _hud(scene, arrow2(tag_new_c.get_bottom() + LEFT * 0.25, box_3.get_top() + UP * 0.04, SCALE_C, width=3.5, tip=0.12))
    ac2 = _hud(scene, arrow2(tag_new_c.get_bottom() + RIGHT * 0.25, box_2.get_top() + UP * 0.04, SCALE_C, width=3.5, tip=0.12))
    new_c_grp = VGroup(box_3, box_2, tag_new_c, ac3, ac2)
    scene.play(FadeIn(new_c_grp, shift=DOWN * 0.08), run_time=0.9)

    _wait_until(scene, t0, 331.4)
    box_u = _tight_box(h_ex[3], U_C)
    box_w = _tight_box(h_ex[6], W_C)
    tag_new_b = _hud(scene, _chip("متجهات أساس جديدة لـ h", COPPER_TERRA, 20).move_to([0.0, 0.22, 0]))
    abu = _hud(scene, arrow2(tag_new_b.get_top() + LEFT * 0.35, box_u.get_bottom() + DOWN * 0.04, U_C, width=3.5, tip=0.12))
    abw = _hud(scene, arrow2(tag_new_b.get_top() + RIGHT * 0.35, box_w.get_bottom() + DOWN * 0.04, W_C, width=3.5, tip=0.12))
    new_b_grp = VGroup(box_u, box_w, tag_new_b, abu, abw)
    scene.play(FadeIn(new_b_grp, shift=UP * 0.08), run_time=0.9)

    # --- ج) تفكيك u و w للأساس الأصلي e₁, e₂ والرجوع لـ 9e₁ + 8e₂ (338.9s → 361.0s) ---
    _wait_until(scene, t0, 338.9)
    scene.play(FadeOut(new_c_grp), FadeOut(new_b_grp), h_ex.animate.move_to([0.0, 1.85, 0]), run_time=0.8)

    _wait_until(scene, t0, 341.0)
    u_eq = mt(r"\mathbf{u}", "=", "1", r"\mathbf{e}_1", "+", "2", r"\mathbf{e}_2", size=32,
              colors={0: U_C, 2: COMP_C, 3: BASE_C, 5: COMP_C, 6: BASE_C})
    w_eq = mt(r"\mathbf{w}", "=", "3", r"\mathbf{e}_1", "+", "1", r"\mathbf{e}_2", size=32,
              colors={0: W_C, 2: COMP_C, 3: BASE_C, 5: COMP_C, 6: BASE_C})
    u_sub = _hud(scene, _boxed(u_eq, U_C, 0.24, 0.14).move_to([-3.4, 0.90, 0]))
    w_sub = _hud(scene, _boxed(w_eq, W_C, 0.24, 0.14).move_to([3.4, 0.90, 0]))
    au_sub = _hud(scene, arrow2(h_ex[3].get_bottom() + DOWN * 0.08, u_sub.get_top() + UP * 0.06, U_C, width=3.5, tip=0.12))
    aw_sub = _hud(scene, arrow2(h_ex[6].get_bottom() + DOWN * 0.08, w_sub.get_top() + UP * 0.06, W_C, width=3.5, tip=0.12))
    scene.play(FadeIn(au_sub), FadeIn(aw_sub), FadeIn(u_sub, shift=UP * 0.1), FadeIn(w_sub, shift=UP * 0.1), run_time=1.0)

    _wait_until(scene, t0, 346.0)
    orig_b_tag = _hud(scene, _chip("متجهات الأساس الأصلية", BASE_C, 18, pad_x=0.2, pad_y=0.08).move_to([0.0, 0.90, 0]))
    scene.play(FadeIn(orig_b_tag, scale=0.9),
               *[Indicate(m, color=BASE_C, scale_factor=1.35) for m in (u_eq[3], u_eq[6], w_eq[3], w_eq[6])],
               run_time=0.9)

    _wait_until(scene, t0, 351.8)
    h_orig = _hud(scene, _boxed(
        mt(r"\mathbf{h}", "=", "9", r"\mathbf{e}_1", "+", "8", r"\mathbf{e}_2", size=38,
           colors={0: GOLD_LIGHT, 2: GOLD_LIGHT, 3: BASE_C, 5: GOLD_LIGHT, 6: BASE_C}),
        GOLD_BRIGHT, 0.28, 0.14).move_to([0.0, -0.22, 0]))
    ar_red = _hud(scene, arrow2(orig_b_tag.get_bottom() + DOWN * 0.06, h_orig.get_top() + UP * 0.05, GOLD_BRIGHT, width=4.0, tip=0.12))
    scene.play(FadeIn(ar_red), FadeIn(h_orig, shift=UP * 0.1), Indicate(final, color=GOLD_BRIGHT, scale_factor=1.04), run_time=1.1)

    _wait_until(scene, t0, 360.2)
    scene.play(FadeOut(VGroup(h_ex, u_sub, w_sub, au_sub, aw_sub, orig_b_tag, ar_red, h_orig)), run_time=0.8)

    _wait_until(scene, t0, T["lincomb"])
    lc = _hud(scene, _boxed(_fit(_ar("التركيب الخطي  ·  Linear Combination", 28, GOLD_LIGHT, True), 7.0),
                            GOLD_LIGHT, 0.4, 0.14).move_to([0.0, 2.1, 0]))
    scene.play(FadeIn(lc, shift=UP * 0.12), run_time=0.9)
    r_a = _hud(scene, _boxed(mt("3", r"\mathbf{u}", size=46, colors={0: SCALE_C, 1: U_C}), U_C, 0.34, 0.16).move_to([-2.5, 0.95, 0]))
    r_b = _hud(scene, _boxed(mt("2", r"\mathbf{w}", size=46, colors={0: SCALE_C, 1: W_C}), W_C, 0.34, 0.16).move_to([2.5, 0.95, 0]))
    r_p = _hud(scene, _tex("+", 52, IVORY_WHITE).move_to([0.0, 0.95, 0]))
    r_ar = _hud(scene, arrow2(np.array([0.0, 0.5, 0.0]), np.array([0.0, 0.08, 0.0]), COPPER_TERRA, width=5.0))
    r_h = _hud(scene, _tex(r"\mathbf{h}", 58, GOLD_LIGHT).move_to([0.0, -0.4, 0]))

    _wait_until(scene, t0, 370.0)
    cap.set("بنضرب كل متجه في رقم", SCALE_C, extra=[FadeIn(r_a, shift=UP * 0.1), FadeIn(r_b, shift=UP * 0.1)])
    _wait_until(scene, t0, 378.8)
    cap.set("وبعدين بنجمع النواتج على بعض", GOLD_LIGHT, extra=[FadeIn(r_p, scale=0.6)])
    _wait_until(scene, t0, 380.6)
    cap.set("وبكده بنكوّن متجه جديد h من متجهات أبسط", GOLD_BRIGHT, extra=[FadeIn(r_ar), FadeIn(r_h, shift=UP * 0.1)])
    recipe = VGroup(r_a, r_b, r_p, r_ar, r_h)

    # ==========================================================
    # ب) صناديق الماتريوشكا (مضغوطة لتطابق 383.0s → 396.2s)
    # ==========================================================
    _wait_until(scene, t0, T["matry"])
    cx, cy = 0.0, -0.35
    ch_h = _Chest(8.4, 3.5, GOLD_LIGHT, r"\mathbf{h}", (cx, cy), esize=96, lsize=34)
    big = _hud(scene, ch_h.g, z=60)
    scene.play(FadeOut(recipe), FadeOut(badges), FadeIn(big, shift=DOWN * 0.25, scale=0.92), run_time=0.9)
    scene.wait(0.3)
    _open_chest(scene, ch_h, rt=1.0)
    cap.set("كل ما تفتح صندوق تلاقي صناديق تانية جواه", TEAL, run_time=0.6)

    # الصندوقين الصغيرين يطلعوا من جوه واحد ورا التاني
    ch_u = _Chest(3.6, 2.4, U_C, r"\mathbf{u}", (cx - 2.1, cy - 0.12), esize=64, lsize=34)
    ch_w = _Chest(3.6, 2.4, W_C, r"\mathbf{w}", (cx + 2.1, cy - 0.12), esize=64, lsize=34)
    bu = _hud(scene, ch_u.g, z=62)
    bw = _hud(scene, ch_w.g, z=62)
    scene.play(FadeIn(bu, shift=UP * 0.35, scale=0.85), run_time=0.7, rate_func=ease_out_back)
    scene.wait(0.2)
    scene.play(FadeIn(bw, shift=UP * 0.35, scale=0.85), run_time=0.7, rate_func=ease_out_back)
    scene.wait(0.3)

    def _unbox(ch, num, col_n, specs):
        _open_chest(scene, ch, rt=0.8)
        c_num = _hud(scene, _tex(str(num), int(ch.lsize * 1.55), TEAL).move_to(np.array([ch.c[0], ch.c[1] - 0.1, 0.0])), z=64)
        scene.play(FadeIn(c_num, shift=UP * 0.25, scale=0.8), run_time=0.5, rate_func=ease_out_back)
        scene.wait(0.2)
        x_ = _hud(scene, _tex(r"\times", 32, IVORY_WHITE).move_to(ch.emb.get_center() + RIGHT * 0.32), z=63)
        scene.play(c_num.animate.scale(1 / 1.55).move_to(ch.emb.get_center() + RIGHT * 0.64),
                   FadeIn(x_, scale=0.6), run_time=0.7, rate_func=smooth)
        tiles = VGroup()
        for k, (n_, base, cb) in enumerate(specs):
            t_ = _tile((ch.c[0], ch.c[1]), k, n_, base, col_n, cb, ch.color)
            _hud(scene, t_, z=64)
            scene.play(FadeIn(t_, shift=UP * 0.3, scale=0.85), run_time=0.55, rate_func=ease_out_back)
            tiles.add(t_)
        return c_num, x_, tiles

    n_u, xu, in_u = _unbox(ch_u, 3, U_C, [(1, r"\mathbf{e}_1", BASE_C), (2, r"\mathbf{e}_2", BASE_C)])
    scene.wait(0.15)
    n_w, xw, in_w = _unbox(ch_w, 2, W_C, [(3, r"\mathbf{e}_1", BASE_C), (1, r"\mathbf{e}_2", BASE_C)])

    # ---------- القائمتين والشبكتين ----------
    _wait_until(scene, t0, T["lists"])
    U = 0.52
    pl = Plane2D((-2.9, -2.8), U, xr=(0, 9), yr=(0, 9), label_step=1)
    _hud(scene, pl, z=1)
    Q = pl.P
    u_v, w_v = np.array([1.0, 2.0]), np.array([3.0, 1.0])

    def _clip(p0, d):   # قص خط الشبكة جوه المربع 0..9
        t1 = max(-p0[i] / d[i] for i in range(2))
        t2 = min((9 - p0[i]) / d[i] for i in range(2))
        if t2 - t1 < 1e-3:
            return None
        return DashedLine(Q(*(p0 + t1 * d)), Q(*(p0 + t2 * d)), stroke_width=2.2,
                          dash_length=0.08, dashed_ratio=0.55)

    lines = []
    for k in range(-1, 6):
        for p0, d, col in ((k * u_v, w_v, W_C), (k * w_v, u_v, U_C)):
            ln = _clip(p0, d)
            if ln is not None:
                lines.append(ln.set_stroke(col, opacity=0.6))
    skew = _hud(scene, VGroup(*lines), z=2)

    cap.clear(extra=[FadeOut(VGroup(big, bu, bw, in_u, in_w, lc, xu, xw, n_u, n_w)), FadeIn(pl)], run_time=1.0)
    kh = ValueTracker(1.0)
    h_a = _hud(scene, live_arrow(pl, GOLD_LIGHT, (9, 8), kh, width=8.0, z=6), z=6)
    kh.set_value(0.04)
    h_a.update()
    scene.add(h_a)
    tag_e = _hud(scene, _chip("بشبكة e₁ , e₂ : \u2066(9,8)\u2069", GOLD_LIGHT, 20).move_to([4.4, 0.4, 0]))
    scene.play(kh.animate.set_value(1.0), FadeIn(tag_e), run_time=1.0, rate_func=smooth)
    h_a.clear_updaters()

    scene.wait(1.5)
    # خطوط الشبكة الأصلية بس هي اللي تبهت، والأرقام تفضل مقروءة
    scene.play(pl.grid.animate.set_stroke(opacity=0.22), pl.axes.animate.set_opacity(0.6),
               pl.ticks.animate.set_opacity(0.5), pl.minor_ticks.animate.set_opacity(0.3),
               pl.labels.animate.set_opacity(0.7), run_time=0.8)
    scene.play(LaggedStart(*[Create(l) for l in skew], lag_ratio=0.08), run_time=2.0)

    # نعد: 3 خطوات u وبعدين خطوتين w (بـ live_arrow عشان رأس السهم يفضل مظبوط)
    steps, pos = VGroup(), np.array([0.0, 0.0])
    for d, col in ((u_v, U_C),) * 3 + ((w_v, W_C),) * 2:
        kd = ValueTracker(1.0)
        p_start = (float(pos[0]), float(pos[1]))
        a = _hud(scene, live_arrow(pl, col, d, kd, start=lambda s=p_start: s, width=6.0, z=7), z=7)
        kd.set_value(0.04)
        a.update()
        scene.add(a)
        scene.play(kd.animate.set_value(1.0), run_time=0.7, rate_func=smooth)
        a.clear_updaters()
        steps.add(a)
        pos = pos + d
        if np.allclose(pos, 3 * u_v):          # خلصت خطوات u
            lab_u = _hud(scene, _tex(r"3\mathbf{u}", 40, U_C).add_background_rectangle(opacity=0.85, buff=0.08)
                         .move_to(Q(0.85, 3.5)), z=8)
            scene.play(FadeIn(lab_u), run_time=0.4)
    lab_w = _hud(scene, _tex(r"2\mathbf{w}", 40, W_C).add_background_rectangle(opacity=0.85, buff=0.08)
                 .move_to(Q(5.6, 7.9)), z=8)
    scene.play(FadeIn(lab_w), run_time=0.4)

    tag_u = _hud(scene, _chip("بشبكة u , w : \u2066(3,2)\u2069", SCALE_C, 20).move_to([4.4, -0.4, 0]))
    scene.play(FadeIn(tag_u, shift=UP * 0.1), run_time=0.6)

    _wait_until(scene, t0, 416.0)
    scene.play(FadeOut(VGroup(pl, skew, h_a, steps, lab_u, lab_w, tag_e, tag_u)), run_time=0.8)

    _wait_until(scene, t0, 417.0)
    L1 = _hud(scene, _tex(r"\begin{bmatrix}3\\2\end{bmatrix}", 64, SCALE_C).move_to([cx - 3.1, 0.5, 0]), z=65)
    L2 = _hud(scene, _tex(r"\begin{bmatrix}9\\8\end{bmatrix}", 64, GOLD_LIGHT).move_to([cx + 3.1, 0.5, 0]), z=65)
    n1 = _hud(scene, _fit(_ar("بدلالة  u , w", 24, COPPER_TERRA, True), 3.2).move_to([cx - 3.1, 1.62, 0]), z=65)
    n2 = _hud(scene, _fit(_ar("بدلالة  e₁ , e₂", 24, COPPER_TERRA, True), 3.2).move_to([cx + 3.1, 1.62, 0]), z=65)
    # L1 = (سهم h) = L2 : h نفسه بين القائمتين
    eq_l = _tex("=", 54, IVORY_WHITE).move_to([cx - 1.15, 0.5, 0])
    eq_r = _tex("=", 54, IVORY_WHITE).move_to([cx + 1.15, 0.5, 0])
    h_arr = arrow2(np.array([cx - 0.45, 0.05, 0.0]), np.array([cx + 0.45, 0.95, 0.0]), GOLD_LIGHT, width=7.0)
    h_lab = _tex(r"\mathbf{h}", 40, GOLD_LIGHT).move_to([cx + 0.3, 0.18, 0])
    neq = _hud(scene, VGroup(eq_l, h_arr, eq_r, h_lab), z=65)
    scene.play(FadeIn(L1, shift=UP * 0.12), FadeIn(L2, shift=UP * 0.12), FadeIn(n1), FadeIn(n2),
               FadeIn(neq), run_time=1.2)
    cap.set("نفس المتجه h.. بقائمتين مختلفتين", GOLD_LIGHT)

    _wait_until(scene, t0, 430.8)
    ghost = VGroup()
    for gx_, tx_ in ((-4.9, r"\cdots"), (-2.7, None), (0.0, None), (2.7, None), (4.9, r"\cdots")):
        gm = _tex(tx_ if tx_ else r"\begin{bmatrix}\ast\\\ast\end{bmatrix}", 44, GREY_B).move_to([gx_, -1.5, 0])
        ghost.add(gm)
    _hud(scene, ghost, z=65)
    ghost.set_opacity(0.6)
    cap.set("وأقدر أكتبه بعدد لا نهائي من القوائم", GOLD_LIGHT,
            extra=[LaggedStart(*[FadeIn(gm, shift=UP * 0.1) for gm in ghost], lag_ratio=0.3)])

    # --- الملاحظة التالتة: متجهات الأساس (437.2s → 483.0s) ---
    _wait_until(scene, t0, 437.2)
    cap.set("٣ · فكرة متجهات الأساس نفسها", GOLD_LIGHT, extra=[FadeOut(ghost)])

    _wait_until(scene, t0, 448.5)
    ex_hdr = _hud(scene, _ar("متجهات الأساس ممكن تعبر عن:", 22, GOLD_BRIGHT, True).move_to([0.0, -0.78, 0]), z=65)
    ex_specs = [
        ("مسافة بالمتر", BASE_C),
        ("سنتيمتر", BASE_C),
        ("خشبة", TEAL),
        ("مصفوفات", COPPER_TERRA),
        ("كثيرات حدود", GOLD_LIGHT),
    ]
    ex_chips = VGroup(*[_chip(txt, col, 20, pad_x=0.28, pad_y=0.11) for txt, col in ex_specs])
    ex_chips.arrange(LEFT, buff=0.26).move_to([0.0, -1.52, 0])
    ex_chips = _fit(ex_chips, 12.2)
    _hud(scene, ex_chips, z=65)
    scene.play(FadeIn(ex_hdr, shift=UP * 0.08), run_time=0.6)

    for ch_t, ch_m in zip((450.5, 452.0, 453.2, 455.6, 457.5), ex_chips):
        _wait_until(scene, t0, ch_t)
        scene.play(FadeIn(ch_m, shift=UP * 0.12, scale=0.92), run_time=0.45)

    _wait_until(scene, t0, 460.4)
    scene.play(FadeOut(ex_hdr), FadeOut(ex_chips), run_time=0.6)

    _wait_until(scene, t0, 462.5)
    b_e_box = _hud(scene, _boxed(mt(r"\mathbf{e}_1", ",", r"\mathbf{e}_2", size=34, colors={0: BASE_C, 2: BASE_C}),
                                 BASE_C, 0.28, 0.14).move_to([cx + 3.1, -1.25, 0]), z=65)
    scene.play(Indicate(n2, color=BASE_C, scale_factor=1.12), FadeIn(b_e_box, shift=UP * 0.1), run_time=0.9)

    _wait_until(scene, t0, 467.8)
    b_uw_box = _hud(scene, _boxed(mt(r"\mathbf{u}", ",", r"\mathbf{w}", size=34, colors={0: U_C, 2: W_C}),
                                  COPPER_TERRA, 0.28, 0.14).move_to([cx - 3.1, -1.25, 0]), z=65)
    scene.play(Indicate(n1, color=COPPER_TERRA, scale_factor=1.12), FadeIn(b_uw_box, shift=UP * 0.1), run_time=0.9)

    _wait_until(scene, t0, 473.2)
    q_tag = _hud(scene, _chip("؟  لا يفرق معنا معناها في الحسابات", GOLD_LIGHT, 18, pad_x=0.22, pad_y=0.09)
                 .move_to([cx + 3.1, -1.95, 0]), z=65)
    cap.set("المتجهين e₁ و e₂ مش مهم بيعبروا عن إيه في الحسابات", GOLD_LIGHT,
            extra=[FadeIn(q_tag, shift=UP * 0.08)])

    # ---------- متجهات الأساس نفسها ----------
    _wait_until(scene, t0, T["basis"])
    uw_tag = _hud(scene, _chip("معناها معروف: هما نفسهم متجهات", SCALE_C, 18, pad_x=0.22, pad_y=0.09)
                  .move_to([cx - 3.1, -1.95, 0]), z=65)
    cap.set("المتجهين u و w أساس جديد.. وهما نفسهم متجهات!", COPPER_TERRA,
            extra=[FadeIn(uw_tag, shift=UP * 0.08)])

    # الشارتين يفضلوا قصاد بعض شوية، وبعدين تظهر قوايم u و w
    _wait_until(scene, t0, 488.0)
    uvec = _hud(scene, mt(r"\mathbf{u}", "=", r"\begin{bmatrix}1\\2\end{bmatrix}", size=44,
                          colors={0: U_C, 2: U_C}).move_to([-2.4, -1.35, 0]), z=65)
    wvec = _hud(scene, mt(r"\mathbf{w}", "=", r"\begin{bmatrix}3\\1\end{bmatrix}", size=44,
                          colors={0: W_C, 2: W_C}).move_to([2.4, -1.35, 0]), z=65)
    scene.play(FadeOut(VGroup(b_e_box, b_uw_box, q_tag, uw_tag)), run_time=0.5)
    scene.play(FadeIn(uvec, shift=UP * 0.12), FadeIn(wvec, shift=UP * 0.12), run_time=0.8)
    scene.wait(1.0)
    scene.play(Indicate(uvec, color=U_C, scale_factor=1.12), run_time=1.0)
    scene.play(Indicate(wvec, color=W_C, scale_factor=1.12), run_time=1.0)

    _wait_until(scene, t0, 497.0)
    cap.clear(run_time=0.4)   # الكابشن يمشي الأول عشان يفضي المكان
    basis_summary = _hud(scene, _chip("مسافات  ·  مصفوفات  ·  دوال  ·  أو متجهات بتعيش في الفضاء!", GOLD_LIGHT, 20)
                         .move_to([0.0, -2.65, 0]), z=65)
    scene.play(FadeIn(basis_summary, shift=UP * 0.1), run_time=0.8)

    _wait_until(scene, t0, 504.9)
    scene.play(Indicate(uvec, color=U_C, scale_factor=1.1), Indicate(wvec, color=W_C, scale_factor=1.1),
               Indicate(basis_summary, color=GOLD_BRIGHT, scale_factor=1.04), run_time=1.0)

    # ---------- الجسر المصفوفي ----------
    _wait_until(scene, t0, T["matrix"])
    # h كاملة (بالخطوات) في الصندوق العلوي
    long_eq = mt(r"\mathbf{h}", "=", "3", r"\mathbf{u}", "+", "2", r"\mathbf{w}", "=",
                 "3", "(", "1", r"\mathbf{e}_1", "+", "2", r"\mathbf{e}_2", ")", "+",
                 "2", "(", "3", r"\mathbf{e}_1", "+", "1", r"\mathbf{e}_2", ")", "=",
                 "3", r"\mathbf{e}_1", "+", "6", r"\mathbf{e}_2", "+", "6", r"\mathbf{e}_1", "+", "2", r"\mathbf{e}_2", "=",
                 "9", r"\mathbf{e}_1", "+", "8", r"\mathbf{e}_2", size=34,
                 colors={0: GOLD_LIGHT, 2: SCALE_C, 3: U_C, 5: SCALE_C, 6: W_C,
                         8: SCALE_C, 10: U_C, 11: BASE_C, 13: U_C, 14: BASE_C,
                         17: SCALE_C, 19: W_C, 20: BASE_C, 22: W_C, 23: BASE_C,
                         26: U_C, 27: BASE_C, 29: U_C, 30: BASE_C,
                         32: W_C, 33: BASE_C, 35: W_C, 36: BASE_C,
                         38: GOLD_LIGHT, 39: BASE_C, 41: GOLD_LIGHT, 42: BASE_C})
    final_long = _hud(scene, _boxed(_fit(long_eq, 11.8), GOLD_BRIGHT, 0.4, 0.2).move_to([0.0, 2.3, 0]), z=110)
    mx = _hud(scene, mt(r"\begin{bmatrix}1&3\\2&1\end{bmatrix}", r"\begin{bmatrix}3\\2\end{bmatrix}", "=",
                        r"\begin{bmatrix}9\\8\end{bmatrix}", size=60,
                        colors={0: GOLD_LIGHT, 1: SCALE_C, 3: GOLD_LIGHT}).move_to([cx, -0.5, 0]), z=66)
    # أعمدة المصفوفة بلون المتجه بتاعها: عمود u = (1,2) و عمود w = (3,1)
    for gi, col in ((1, U_C), (3, U_C), (2, W_C), (4, W_C)):
        mx[0][gi].set_color(col)
    # الأرقام هتنزل من المعادلة: نخفي خانات المصفوفة والقوائم الأول
    fill_u = [(mx[0][1], long_eq[10]), (mx[0][3], long_eq[13])]     # عمود u = (1,2)
    fill_w = [(mx[0][2], long_eq[19]), (mx[0][4], long_eq[22])]     # عمود w = (3,1)
    fill_c = [(mx[1][1], long_eq[8]), (mx[1][2], long_eq[17])]      # المعاملات (3,2)
    fill_h = [(mx[3][1], long_eq[38]), (mx[3][2], long_eq[41])]     # النتيجة (9,8)
    for grp in (fill_u, fill_w, fill_c, fill_h):
        for tgt, _ in grp:
            tgt.set_opacity(0)
    x_u = (mx[0][1].get_center()[0] + mx[0][3].get_center()[0]) / 2
    x_w = (mx[0][2].get_center()[0] + mx[0][4].get_center()[0]) / 2
    top = max(g.get_top()[1] for g in mx[0])

    cap.clear(extra=[FadeOut(VGroup(L1, L2, n1, n2, neq, uvec, wvec, basis_summary)), FadeOut(final), FadeIn(final_long),
                     FadeIn(mx, scale=0.92)], run_time=1.2)
    cu = _hud(scene, VGroup(_ar("عمود", 22, IVORY_WHITE, True), _tex(r"\mathbf{u}", 30, U_C)).arrange(DOWN, buff=0.1)
              .move_to([x_u, top + 0.62, 0]), z=66)
    cw = _hud(scene, VGroup(_ar("عمود", 22, IVORY_WHITE, True), _tex(r"\mathbf{w}", 30, W_C)).arrange(DOWN, buff=0.1)
              .move_to([x_w, top + 0.62, 0]), z=66)
    ca_u = _hud(scene, arrow2([x_u, cu.get_bottom()[1] - 0.03, 0], [x_u, top + 0.02, 0], U_C, width=4.0, tip=0.12, z=66), z=66)
    ca_w = _hud(scene, arrow2([x_w, cw.get_bottom()[1] - 0.03, 0], [x_w, top + 0.02, 0], W_C, width=4.0, tip=0.12, z=66), z=66)
    scene.play(FadeIn(cu, shift=UP * 0.1), FadeIn(cw, shift=UP * 0.1), FadeIn(ca_u, shift=UP * 0.1), FadeIn(ca_w, shift=UP * 0.1), run_time=0.8)
    cap.set("المصفوفة = جسر بين المركبات بدلالة u,w وبدلالة e₁,e₂", GOLD_BRIGHT)
    scene.wait(0.6)

    # قوس تحت 3e₁+6e₂+6e₁+2e₂ + الجملة: 4 ثواني (0.5 ظهور + 3.0 ثبات + 0.5 اختفاء)
    seg = VGroup(*[long_eq[i] for i in range(26, 37)])
    brace = Brace(seg, DOWN, buff=0.16, color=GOLD_LIGHT, sharpness=1.6)
    brace_txt = _fit(_ar("بنجمع مركبات كل متجه أساس مع بعضها", 24, GOLD_LIGHT, True), 5.4)
    brace_txt.next_to(brace, DOWN, buff=0.14)
    brace_grp = _hud(scene, VGroup(brace, brace_txt), z=125)
    scene.play(FadeIn(brace_grp, shift=UP * 0.08), run_time=0.5)
    scene.wait(3.0)
    scene.play(FadeOut(brace_grp, shift=DOWN * 0.05), run_time=0.5)
    scene.wait(0.4)

    def _fly(pairs, run=1.9, arc=-0.9):
        """نسخ الأرقام تتوهّج في المعادلة ثم تنزل بقوس سلس وتستقر في خاناتها."""
        srcs = [sr for _, sr in pairs]
        scene.play(*[Indicate(sr, scale_factor=1.55, color=IVORY_WHITE) for sr in srcs], run_time=0.9)
        cps, anims = [], []
        for tgt, sr in pairs:
            cp = sr.copy()
            _hud(scene, cp, z=130)
            scene.add(cp)
            dest = tgt.copy().set_opacity(1)
            cps.append(cp)
            anims.append(Transform(cp, dest, path_arc=arc, rate_func=smooth))
        scene.play(LaggedStart(*anims, lag_ratio=0.35), run_time=run)
        rings = []
        for tgt, _ in pairs:
            tgt.set_opacity(1)
            ring = Circle(radius=0.08, stroke_color=tgt.get_color(), stroke_width=4, fill_opacity=0).move_to(tgt.get_center())
            _hud(scene, ring, z=131)
            scene.add(ring)
            rings.append(ring)
        scene.remove(*cps)
        scene.play(*[r.animate.scale(5.5).set_stroke(opacity=0, width=0.8) for r in rings], run_time=0.7)
        scene.remove(*rings)

    _fly(fill_u)
    _fly(fill_w)
    _fly(fill_c, arc=-0.7)
    scene.wait(0.6)

    # ---------- الضرب صف × عمود: نحسب 9 ثم 8 ----------
    list_c = [mx[1][1], mx[1][2]]          # 3 و 2
    x_res = mx[3].get_center()[0]
    y_for = top + 0.62

    def _row_calc(a_src, b_src, row_i, dest, tag_c):
        """a_src,b_src = خانتين الصف في المصفوفة ، dest = خانة الناتج في القايمة."""
        # نوّر الصف والقايمة مع بعض
        if row_i == 0:
            rr = RoundedRectangle(corner_radius=0.16, width=(mx[0][2].get_right()[0] - mx[0][1].get_left()[0]) + 0.6,
                                  height=0.95, stroke_color=GOLD_LIGHT, stroke_width=3, fill_color=GOLD_LIGHT, fill_opacity=0.10)
            rr.move_to([(mx[0][1].get_center()[0] + mx[0][2].get_center()[0]) / 2, a_src.get_center()[1], 0])
            rl = SurroundingRectangle(mx[1], color=GOLD_LIGHT, buff=0.14, corner_radius=0.16, stroke_width=3,
                                      fill_color=GOLD_LIGHT, fill_opacity=0.10)
            _hud(scene, rr, z=65)
            _hud(scene, rl, z=65)
            row_state["rr"], row_state["rl"] = rr, rl
            scene.play(FadeIn(rr, scale=0.9), FadeIn(rl, scale=0.9), run_time=0.8)
        else:
            scene.play(row_state["rr"].animate.move_to([row_state["rr"].get_center()[0], a_src.get_center()[1], 0]),
                       run_time=0.8, rate_func=smooth)
        scene.wait(0.6)
        # الصيغة: (a × 3) + (b × 2) فوق القايمة الفاضية
        mf = mt(a_src_txt[row_i][0], r"\times", "3", "+", a_src_txt[row_i][1], r"\times", "2", size=40,
                colors={0: U_C, 1: IVORY_WHITE, 2: SCALE_C, 3: IVORY_WHITE, 4: W_C, 5: IVORY_WHITE, 6: SCALE_C})
        mf.move_to([x_res, y_for, 0])
        _hud(scene, mf, z=140)
        ops = [mf[1], mf[3], mf[5]]
        nums = [mf[0], mf[2], mf[4], mf[6]]
        srcs = [a_src, list_c[0], b_src, list_c[1]]
        cps, anims = [], []
        for sr, nm in zip(srcs, nums):
            cp = sr.copy()
            _hud(scene, cp, z=141)
            scene.add(cp)
            cps.append(cp)
            anims.append(Transform(cp, nm.copy(), path_arc=-0.8, rate_func=smooth))
        scene.play(*[Indicate(sr, scale_factor=1.4, color=IVORY_WHITE) for sr in srcs], run_time=0.8)
        scene.play(LaggedStart(*anims, lag_ratio=0.25), *[FadeIn(o, scale=0.6) for o in ops], run_time=1.8)
        scene.remove(*cps)
        scene.add(*nums)
        scene.wait(1.4)
        # الصيغة تضمحل وتتحول للرقم داخل القايمة
        nine = dest.copy().set_opacity(1)
        _hud(scene, nine, z=142)
        grp = VGroup(*nums, *ops)
        scene.play(ReplacementTransform(grp, nine, path_arc=0.4), run_time=1.3, rate_func=smooth)
        dest.set_opacity(1)
        ring = Circle(radius=0.08, stroke_color=GOLD_LIGHT, stroke_width=4, fill_opacity=0).move_to(dest.get_center())
        _hud(scene, ring, z=143)
        scene.add(ring)
        scene.play(ring.animate.scale(5.5).set_stroke(opacity=0, width=0.8), run_time=0.7)
        scene.remove(ring, nine)

    row_state = {}
    a_src_txt = [("1", "3"), ("2", "1")]   # أرقام الصف الأول والتاني (للصيغة)
    _row_calc(mx[0][1], mx[0][2], 0, mx[3][1], U_C)
    _row_calc(mx[0][3], mx[0][4], 1, mx[3][2], U_C)
    scene.play(FadeOut(row_state["rr"]), FadeOut(row_state["rl"]), run_time=0.6)
    # اكتمل الضرب: (9,8) في القايمة و (9,8) في المعادلة ينوّروا مع بعض
    pair = [mx[3][1], mx[3][2], long_eq[38], long_eq[41]]
    glow = []
    for g in pair:
        rg = Circle(radius=0.08, stroke_color=GOLD_BRIGHT, stroke_width=4, fill_opacity=0).move_to(g.get_center())
        _hud(scene, rg, z=145)
        scene.add(rg)
        glow.append(rg)
    scene.play(*[Indicate(g, scale_factor=1.5, color=IVORY_WHITE) for g in pair],
               *[r.animate.scale(5.5).set_stroke(opacity=0, width=0.8) for r in glow], run_time=1.1)
    scene.remove(*glow)
    scene.play(*[Indicate(g, scale_factor=1.35, color=GOLD_BRIGHT) for g in pair], run_time=0.9)
    scene.wait(0.2)

    # ---------- إقفال (جوه الـ 4 ثواني صمت الأخيرة) ----------
    _wait_until(scene, t0, T["end"] - 2.2)
    cap.clear(extra=[FadeOut(VGroup(mx, cu, cw, ca_u, ca_w, final_long, title))], run_time=1.2)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene02(self)