from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT,
    GOLD_BRIGHT,
    GOLD_MUTED,
    GOLD_DARK,
    COPPER_TERRA,
    IVORY_WHITE,
    STONE_AXIS,
    TEAL,
)
from channel.latex import mach_math_template
from common.mobjects.fabric3d import FabricThread
from common.mobjects.card import MachCard
from common.mobjects.coordinate_systems import MachAxes2D

# ==============================================================
# الحلقة 07 — الأدوات المشتركة بين كل الفصول
# ==============================================================

ERR_RED = "#C0443A"


# ---------------------------------------------------------------
# نصوص ومعادلات
# ---------------------------------------------------------------
def _ar(txt, size=22, color=IVORY_WHITE, bold=False):
    """نص عربي بـ MarkupText."""
    body = f"<b>{txt}</b>" if bold else txt
    return MarkupText(body, font="Cairo", font_size=size, color=color)


def _tex(s, size=44, color=IVORY_WHITE):
    return MathTex(s, tex_template=mach_math_template, font_size=size, color=color)

def _colored_tex(s, idx_colors, size=40, base_color=IVORY_WHITE):
    """معادلة ملونة بأسلوب 3b1b عبر فهارس الرموز المباشرة في mob[0] بدقة 100%."""
    mob = MathTex(s, tex_template=mach_math_template, font_size=size, color=base_color)
    glyphs = mob[0]
    for idx, col in idx_colors.items():
        if idx < len(glyphs):
            glyphs[idx].set_color(col)
    return mob


def _fit(mob, max_w=12.6):
    """يصغّر العنصر لو عرضه أكبر من max_w."""
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


def _boxed(mob, color, pad_x=0.4, pad_y=0.22, filled=False, corner=0.16):
    """إطار زجاجي حول أي عنصر (نص / معادلة / مجموعة)."""
    rect = RoundedRectangle(
        corner_radius=corner,
        width=mob.width + 2 * pad_x,
        height=mob.height + 2 * pad_y,
        stroke_color=color,
        stroke_width=1.8,
        fill_color=color if filled else "#14100A",
        fill_opacity=0.22 if filled else 0.9,
    ).move_to(mob)
    return VGroup(rect, mob)


def _chip(txt, color, size=22, **kw):
    return _boxed(_ar(txt, size, color, True), color, **kw)


# ---------------------------------------------------------------
# التوقيت: ننتظر لحد وقت مستهدف نسبةً لبداية المشهد
# ---------------------------------------------------------------
def _wait_until(scene, t0, target):
    """يكمل الانتظار لحد ما يعدّي target ثانية من بداية المشهد (لو عدّى خلاص ما بيعملش حاجة)."""
    remaining = target - (scene.time - t0)
    if remaining > 0.07:          # أقصر من فريم واحد (15fps) = تحذير Manim بدون فايدة
        scene.wait(remaining)

    if remaining < -0.1:
        print(f"LATE: target={target}  by {-remaining:.2f}s")

    return remaining


# ---------------------------------------------------------------
# HUD: عناصر ثابتة على الشاشة (مش بتتأثر بحركة الكاميرا ثلاثية الأبعاد)
# بنسجّلها بس (من غير add) عشان FadeIn يظهرها في وقتها.
# ---------------------------------------------------------------
def _hud(scene, *mobs, z=100):
    for m in mobs:
        m.set_z_index(z)
    scene.camera.add_fixed_in_frame_mobjects(*mobs)
    return mobs[0] if len(mobs) == 1 else mobs


def _scr(scene, p):
    """مكان نقطة ثلاثية الأبعاد على الشاشة (للتعليقات الـ HUD اللي لازم تتحاذى مع عنصر في النسيج).
    استخدمها بعد ما الكاميرا تستقر."""
    q = scene.camera.project_points(np.array([p], dtype=float))[0]
    return np.array([q[0], q[1], 0.0])


# ---------------------------------------------------------------
# سطر التعليق السفلي
# ---------------------------------------------------------------
class _Cap:
    def __init__(self, scene, y=-2.95, x=0.0, max_w=11.4, wrap=False):
        self.scene, self.y, self.x, self.max_w, self.wrap, self.cur = scene, y, x, max_w, wrap, None

    def _make(self, txt, color, size):
        mob = _ar(txt, size, color, True)
        if self.wrap and mob.width > self.max_w and " " in txt:
            words = txt.split(" ")
            best = min(range(1, len(words)),
                       key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
            l1 = _ar(" ".join(words[:best]), size, color, True)
            l2 = _ar(" ".join(words[best:]), size, color, True)
            mob = VGroup(l1, l2).arrange(DOWN, buff=0.1)
            return _fit(mob, self.max_w), True
        return _fit(mob, self.max_w), False

    def set(self, txt, color=GOLD_LIGHT, size=26, run_time=0.7, extra=()):
        mob, two = self._make(txt, color, size)
        new = _hud(self.scene, _boxed(mob, color, 0.35, 0.14).move_to([self.x, self.y + (0.12 if two else 0.0), 0]))
        if self.cur is None:
            self.scene.play(FadeIn(new, shift=UP * 0.1), *extra, run_time=run_time)
        else:
            self.scene.play(FadeOut(self.cur), FadeIn(new, shift=UP * 0.1), *extra, run_time=run_time)
        self.cur = new
        return new

    def clear(self, run_time=0.7, extra=()):
        anims = list(extra)
        if self.cur is not None:
            anims.append(FadeOut(self.cur))
            self.cur = None
        if anims:
            self.scene.play(*anims, run_time=run_time)


# ---------------------------------------------------------------
# عنوان المشهد: لقطة منفصلة بستايل الحلقة 5 (سطر برتقالي صغير ← خط ذهبي رفيع ← عنوان كبير)
# بعدها العنوان يصغر ويستقر أعلى يمين الشاشة (وبعدين يتنقل لركن النافذة).
# ---------------------------------------------------------------
def play_chapter_title(scene, kicker, title, hold=2.6, size=50, kicker_size=26, k_in=0.7, t_in=0.9, t_out=1.0):
    k = _hud(scene, _fit(_ar(kicker, kicker_size, COPPER_TERRA, True), 12.0).move_to([0, 1.26, 0]))
    rule = _hud(scene, Line(LEFT * 1.6, RIGHT * 1.6, color=GOLD_MUTED, stroke_width=2.0).move_to([0, 0.76, 0]))
    if "\n" in title:                      # عنوان على سطرين: التاني أصغر شوية
        lines = title.split("\n")
        t = VGroup(*[_fit(_ar(l, size if i == 0 else size * 0.8, IVORY_WHITE, True), 12.0) for i, l in enumerate(lines)])
        t.arrange(DOWN, buff=0.28).move_to([0, -0.3, 0])
        _hud(scene, t)
    else:
        t = _hud(scene, _fit(_ar(title, size, IVORY_WHITE, True), 12.0).move_to([0, -0.02, 0]))
    scene.play(FadeIn(k, shift=DOWN * 0.12), run_time=k_in)
    scene.play(Create(rule), FadeIn(t, shift=UP * 0.15), run_time=t_in)
    scene.wait(hold)
    scene.play(
        FadeOut(k), FadeOut(rule),
        t.animate.scale(0.46).to_corner(UR, buff=0.4),
        run_time=t_out,
    )
    return t


# ---------------------------------------------------------------
# فينيت (HUD): تعتيم تدريجي ناحية الأطراف والأفق — بيدّي عمق ويخفي بعد الشبكة
# ---------------------------------------------------------------
def _vignette(center=(0.0, -0.4, 0.0), rings=14):
    g = VGroup()
    for i in range(rings):
        a = Annulus(inner_radius=1.8 + 0.45 * i, outer_radius=30, stroke_width=0,
                    fill_color="#000000", fill_opacity=0.12)
        a.stretch(1.75, 0).move_to(center)
        g.add(a)
    return g


# ---------------------------------------------------------------
# الخيط = متجه ماشي على النسيج، طوله بيتحكم فيه ValueTracker
# الاستخدام: v = _thread(fab, ...)  →  FadeIn(v)  →  _activate(v)  →  tracker.animate.set_value(...)
# قبل أي FadeOut لازم _deactivate(v)
# ---------------------------------------------------------------
def _thread(fabric, start, direction, tracker, color=COPPER_TERRA, width=5.0):
    return FabricThread(fabric, start, direction, tracker, color=color, width=width)


def _activate(v):
    v.add_updater(lambda m: m.update_geometry())
    return v


def _deactivate(v):
    v.clear_updaters()
    return v


# ---------------------------------------------------------------
# شريط معتم ناعم (HUD) خلف عنصر مهم (زي خط الأعداد) عشان خطوط الشبكة وراه تخف وماتشوّشش عليه
# ---------------------------------------------------------------
def soft_band(scene, y=0.0, w=13.7, h=1.8, layers=8, a=0.13, z=5):
    hs = np.linspace(h, 0.25 * h, layers)
    g = VGroup(*[
        Rectangle(width=w, height=float(hh), stroke_width=0, fill_color="#000000", fill_opacity=a).move_to([0, y, 0])
        for hh in hs
    ])
    _hud(scene, g, z=z)
    return g


# ---------------------------------------------------------------
# نبضة حلقة على مستوى النسيج (بتكبر وتختفي). بترجّع (الحلقة, tracker) — شغّل tracker.animate.set_value(1)
# مع أي أنيميشن تاني، وبعدها: ring.clear_updaters(); scene.remove(ring)
# ---------------------------------------------------------------
def ring_pulse(scene, fab, center_xy, color, r_max=1.0, w=4.0, z=14, lift=0.03):
    k = ValueTracker(0.0)
    ring = VMobject()
    ring.set_z_index(z)
    th = np.linspace(0, TAU, 72)
    cx, cy = float(center_xy[0]), float(center_xy[1])

    def upd(m):
        t = float(k.get_value())
        r = 0.08 + r_max * t
        P = fab.point(cx + r * np.cos(th), cy + r * np.sin(th), lift)
        m.set_points_as_corners(P)
        m.set_fill(opacity=0)
        m.set_stroke(color, w * (1 - 0.6 * t), max(0.0, 1 - t) ** 1.2)

    ring.add_updater(upd)
    upd(ring)
    scene.add(ring)
    return ring, k


# ---------------------------------------------------------------
# رقم حي (بإشارة وكسور) من غير ما نعيد تشغيل LaTeX: كل الخانات بتتبني مرة واحدة،
# والشفافية والمواضع هي اللي بتتغير. لازم تتسجل HUD بـ _hud(scene, live).
# ---------------------------------------------------------------
class LiveNumber(VGroup):
    def __init__(self, value_fn, size=40, color=IVORY_WHITE, decimals=2, int_slots=2, gap=0.03,
                 origin=(0.0, 0.0), trim=False, center=False):
        super().__init__()
        self.value_fn = value_fn
        self.trim, self.centered = trim, center       # trim: يشيل الأصفار الزايدة (6 بدل 6.00) ، center: org = منتصف الرقم
        self.nd, self.ni, self.gap = decimals, int_slots, gap
        self.vis = ValueTracker(0.0)
        self.org = np.array([origin[0], origin[1], 0.0])     # x = الحافة اليسرى ، y = خط الأساس
        mk = lambda ch: _tex(ch, size, color)
        self.minus = mk("-")
        self.dot = mk(".")
        self.slots = [[mk(str(d)) for d in range(10)] for _ in range(int_slots + decimals)]
        glyphs = [self.minus, self.dot] + [g for sl in self.slots for g in sl]
        self.add(*glyphs)
        self.dh = self.slots[0][0].height
        for g in glyphs:
            g.set_opacity(0)
        self._last = None
        self.add_updater(lambda m: m.refresh())

    def refresh(self):
        v = float(self.value_fn())
        a = float(self.vis.get_value())
        n = self.ni + self.nd
        r = int(round(abs(v) * 10 ** self.nd))
        s = f"{r:0{n}d}"[-n:]
        neg = v < 0 and r != 0
        key = (neg, s, round(a, 3), tuple(np.round(self.org, 3)))
        if key == self._last:
            return
        self._last = key
        for g in self.submobjects:
            g.set_opacity(0)
        keep = len(s[self.ni:].rstrip("0")) if self.trim else self.nd
        seq = [self.minus] if neg else []
        for i in range(n):
            if i == self.ni and keep > 0:
                seq.append(self.dot)
            if i < self.ni - 1 and set(s[:i + 1]) == {"0"}:
                continue
            if i >= self.ni and (i - self.ni) >= keep:
                continue
            seq.append(self.slots[i][int(s[i])])
        total = sum(g.width for g in seq) + self.gap * (len(seq) - 1)
        x = self.org[0] - (total / 2 if self.centered else 0.0)
        base = self.org[1]
        for g in seq:
            cy = base + (0.42 * self.dh if g is self.minus else g.height / 2)
            g.move_to([x + g.width / 2, cy, 0])
            g.set_opacity(a)
            x += g.width + self.gap



# ---------------------------------------------------------------
# سهم على مستوى النسيج: tracker = المعامل ، direction = اتجاه الوحدة (بوحدات النسيج) ، start_fn لبداية متحركة.
# vis = شفافية (tracker) ، gain = معامل ثابت. الألوان عن طريق cbox[0] زي FabricThread.
# ---------------------------------------------------------------
class PlaneThread(FabricThread):
    def __init__(self, fabric, tracker, start, direction, color, start_fn=None, gain=1.0, vis=0.0, **kw):
        self.vis = ValueTracker(vis)
        self.gain = gain
        self.start_fn = start_fn
        super().__init__(fabric, start, direction, tracker, color=color, **kw)

    def update_geometry(self):
        if self.start_fn is not None:
            self.x0, self.y0 = self.start_fn()
        super().update_geometry()
        a = float(self.vis.get_value()) * self.gain
        self.halo.set_stroke(opacity=0.16 * a)
        self.line.set_stroke(opacity=a)
        self.tip.set_fill(opacity=a)
        self.tip.set_stroke(opacity=a)
        self.pivot.set_fill(opacity=a)
        return self


# ---------------------------------------------------------------
# شريط الشروط الخمسة (sidebar) — بيفضل على طرف النافذة طول المشاهد 4 → 8
#   sb = ConditionsSidebar(scene); scene.add(sb)
#   scene.play(sb.vis.animate.set_value(1))      # ظهور
#   scene.play(sb.prog.animate.set_value(i))     # i = رقم الشرط الحالي (0..4) — ممكن قيم وسطية للانتقال
# ---------------------------------------------------------------
CONDITIONS = (
    ("الحفاظ على الهوية", r"c\mathbf{v}\in V"),
    ("الاستقلال عن البنية", r"c(\mathbf{w}+\mathbf{u})=c\mathbf{w}+c\mathbf{u}"),
    ("الاستقلال عن المقياس", r"c(d\mathbf{h})=(cd)\mathbf{h}"),
    ("القدرة على التقسيم", r"(c+d)\mathbf{u}=c\mathbf{u}+d\mathbf{u}"),
    ("سكون الفضاء", r"1\mathbf{v}=\mathbf{v}"),
)


class ConditionsSidebar(VGroup):
    def __init__(self, scene, x=6.4, y=0.12, active=0, w=0.5, gap=0.6, z=100):
        super().__init__()
        self.vis = ValueTracker(0.0)
        self.tagv = ValueTracker(0.0)      # ظهور اللافتة الجانبية (بتتفتح بس في اللحظات اللي المنتصف فاضي فيها)
        self.prog = ValueTracker(float(active))
        n = len(CONDITIONS)
        self.n, self.gap = n, gap
        h = gap * (n - 1) + 0.8
        self.ys = [y + gap * (n - 1) / 2 - gap * i for i in range(n)]
        self.x, self.w = x, w
        self.body = RoundedRectangle(corner_radius=0.25, width=w, height=h, stroke_width=1.4,
                                     stroke_color=GOLD_LIGHT, fill_color="#100D07", fill_opacity=0.0).move_to([x, y, 0])
        self.rail = Line([x, self.ys[0], 0], [x, self.ys[-1], 0], stroke_width=2.0, color=STONE_AXIS)
        self.rail_on = Line([x, self.ys[0], 0], [x, self.ys[-1], 0], stroke_width=3.0, color=GOLD_BRIGHT)
        self.halos = [Circle(radius=0.27, stroke_width=0, fill_color=GOLD_BRIGHT, fill_opacity=0.0).move_to([x, yy, 0])
                      for yy in self.ys]
        self.nodes = [Circle(radius=0.17, stroke_width=2.0, stroke_color=STONE_AXIS, fill_color="#100D07",
                             fill_opacity=0.0).move_to([x, yy, 0]) for yy in self.ys]
        self.nums = [_tex(str(i + 1), 21, IVORY_WHITE).move_to([x, self.ys[i], 0]) for i in range(n)]
        self.tags = []
        for i, (name, formula) in enumerate(CONDITIONS):
            body = VGroup(_fit(_ar(name, 18, GOLD_BRIGHT, True), 2.8), _fit(_tex(formula, 26, IVORY_WHITE), 2.8)) \
                .arrange(DOWN, buff=0.1)
            tag = _boxed(body, GOLD_LIGHT, 0.22, 0.12)
            tag.move_to([x - w / 2 - 0.14 - tag.width / 2, self.ys[i], 0])
            self.tags.append(tag)
        self.add(self.body, self.rail, self.rail_on, *self.halos, *self.nodes, *self.nums, *self.tags)
        _hud(scene, self, z=z)
        self._last = None
        self.add_updater(lambda m: m.refresh())
        self.refresh()

    def refresh(self):
        v = float(self.vis.get_value())
        p = float(self.prog.get_value())
        tv = float(self.tagv.get_value())
        key = (round(v, 3), round(p, 3), round(tv, 3))
        if key == self._last:
            return
        self._last = key
        self.body.set_fill(opacity=0.88 * v)
        self.body.set_stroke(opacity=0.45 * v)
        self.rail.set_stroke(opacity=0.5 * v)
        top = self.ys[0]
        end = top - self.gap * float(np.clip(p, 0, self.n - 1))
        self.rail_on.put_start_and_end_on([self.x, top, 0], [self.x, end, 0])
        self.rail_on.set_stroke(opacity=v if end < top - 1e-3 else 0.0)
        for i in range(self.n):
            d = abs(p - i)
            act = float(np.clip(1 - d, 0, 1))
            done = float(np.clip(p - i, 0, 1)) if p > i else 0.0
            col = GOLD_BRIGHT if act > 0.5 else (TEAL if done > 0.5 else STONE_AXIS)
            self.halos[i].set_fill(GOLD_BRIGHT, opacity=0.22 * act * v)
            self.nodes[i].set_fill(interpolate_color(ManimColor("#100D07"), ManimColor(GOLD_BRIGHT), act), opacity=v * (0.9 if act > 0 else 0.0))
            self.nodes[i].set_stroke(col, 2.0 + 0.8 * act, v)
            self.nums[i].set_color(interpolate_color(ManimColor(IVORY_WHITE), ManimColor("#14100A"), act))
            self.nums[i].set_opacity(v)
            self.tags[i].set_opacity(act * v * tv)


# ---------------------------------------------------------------
# أدوات مشتركة للفصول
# ---------------------------------------------------------------
def mt(*parts, size=32, colors=None, color=IVORY_WHITE):
    m = MathTex(*parts, tex_template=mach_math_template, font_size=size, color=color)
    for i, col in (colors or {}).items():
        m[i].set_color(col)
    return m


def _card(scene, **kw):
    """بطاقة من غير انعكاس الأرضية (كانت بتظهر لحظة الاختفاء)."""
    cd = MachCard(**kw)
    if cd.reflection in cd.submobjects:
        cd.remove(cd.reflection)
    scene.camera.add_fixed_in_frame_mobjects(cd)
    return cd


class _Panel(VGroup):
    """لوحة بدون إطار: عنوان + خط رفيع + فاصل رأسي خفيف بدل البطاقة."""

    def animate_shell(self, run_time=1.2, show_reflection=False):
        return FadeIn(self, shift=UP * 0.1, run_time=run_time)


def _panel(scene, width, height, center, title="", title_font_size=20, **_):
    cx, cy = center[0], center[1]
    top = cy + height / 2
    t = _fit(_ar(title, title_font_size, GOLD_LIGHT, True), width - 0.8).move_to([cx, top - 0.42, 0])
    rule = Line([cx - width / 2 + 0.35, top - 0.72, 0], [cx + width / 2 - 0.35, top - 0.72, 0],
                color=GOLD_MUTED, stroke_width=1.4, stroke_opacity=0.55)
    sep = Line([cx - width / 2 - 0.12, top - 0.1, 0], [cx - width / 2 - 0.12, cy - height / 2 + 0.1, 0],
               color=GOLD_MUTED, stroke_width=1.0, stroke_opacity=0.22)
    pn = _Panel(sep, t, rule)
    scene.camera.add_fixed_in_frame_mobjects(pn)
    return pn


def check_icon(color=TEAL, s=1.0):
    ic = VMobject().set_points_as_corners([[-0.13 * s, 0.0, 0], [-0.04 * s, -0.11 * s, 0], [0.15 * s, 0.13 * s, 0]])
    ic.set_fill(opacity=0)
    ic.set_stroke(color, 5, 1.0)
    return ic


def warn_icon(color=ERR_RED, s=1.0):
    tri = Triangle(color=color, stroke_width=3.5).scale(0.2 * s)
    tri.set_fill("#1A0F0D", 0.15)       # داكن (مش بنفس لون العلامة) ← لما الشفافية تتحول لـ1 يفضل التعجب باين جوه المثلث
    bang = Line([0, -0.01 * s, 0], [0, 0.11 * s, 0], color=color, stroke_width=4.0)
    dot = Dot(radius=0.022 * s, color=color).move_to([0, -0.075 * s, 0])
    g = VGroup(tri, bang, dot)
    tri.move_to([0, 0, 0])
    return g


def lock_icon(color=ERR_RED, s=1.0):
    """قفل واقعي: عروة معدنية (U) + جسم بحواف مدوّرة وتدرّج بسيط + لمعة + ثقب مفتاح. (أحمر افتراضيًا)"""
    dark = interpolate_color(ManimColor(color), ManimColor("#000000"), 0.45)
    light = interpolate_color(ManimColor(color), ManimColor("#FFFFFF"), 0.5)
    bw, bh = 0.40 * s, 0.30 * s
    r, leg = 0.095 * s, 0.07 * s
    th = np.linspace(0, np.pi, 24)
    pts = ([[-r, -leg, 0], [-r, 0, 0]]
           + [[-r * np.cos(t), r * np.sin(t), 0] for t in th]
           + [[r, -leg, 0]])
    shackle = VMobject().set_points_as_corners(np.array(pts, dtype=float))
    shackle.set_stroke(light, 4.2 * max(s, 0.6), 1.0)
    shackle.set_fill(opacity=0)
    shackle_in = shackle.copy().set_stroke(dark, 1.2, 0.8)
    body = RoundedRectangle(corner_radius=0.05 * s, width=bw, height=bh, stroke_width=1.6, stroke_color=light,
                            fill_color=color, fill_opacity=1.0)
    lower = RoundedRectangle(corner_radius=0.05 * s, width=bw, height=bh * 0.5, stroke_width=0,
                             fill_color=dark, fill_opacity=0.55)
    lower.move_to(body.get_bottom() + UP * bh * 0.25)
    shine = Line(body.get_corner(UL) + np.array([0.06 * s, -0.045 * s, 0]),
                 body.get_corner(UR) + np.array([-0.06 * s, -0.045 * s, 0]),
                 stroke_width=2.0, color=light).set_opacity(0.55)
    kh_c = Circle(radius=0.032 * s, stroke_width=0, fill_color="#140806", fill_opacity=1.0).move_to(body.get_center() + UP * 0.02 * s)
    kh_s = Polygon([-0.014 * s, 0, 0], [0.014 * s, 0, 0], [0.024 * s, -0.075 * s, 0], [-0.024 * s, -0.075 * s, 0],
                   stroke_width=0, fill_color="#140806", fill_opacity=1.0).move_to(kh_c.get_center() + DOWN * 0.05 * s)
    grp = VGroup(shackle, shackle_in, body, lower, shine, kh_c, kh_s)
    shackle.move_to([body.get_center()[0], 0, 0]).align_to(body.get_top() + DOWN * 0.03 * s, DOWN)
    shackle_in.move_to(shackle.get_center())
    return grp


# ---------------------------------------------------------------
# أدوات خاصة بالحلقة 07
# ---------------------------------------------------------------
U_C = COPPER_TERRA   # المتجه u
W_C = "#83C167"      # المتجه w
H_C = GOLD_BRIGHT    # الناتج (h / g)
V_C = GOLD_LIGHT     # v (ناتج الجمع)
SCALE_C = TEAL       # الأرقام القياسية
COMP_C = "#E58BBF"   # المركبات (نفس لون الحلقة 6)
BASE_C = "#6FA8FF"   # متجهات الأساس (نفس لون الحلقة 6)
BG_CARD = "#14100A"


class Plane2D(MachAxes2D):
    """مستوى إحداثي 2D بهوية القناة (MachAxes2D). نفس الواجهة القديمة: P(x,y) → نقطة الشاشة.

    origin = مكان (0,0) على الشاشة ، unit = طول الوحدة ، xr/yr = المدى ،
    label_step = كل كام وحدة يظهر رقم (الأرقام الباقية بتتشال عشان الشاشة ما تزدحمش).
    """

    def __init__(self, origin, unit, xr=(0, 9), yr=(0, 8), label_step=2, z=1, **kw):
        kw.setdefault("minor_ticks_per_interval", 1)
        kw.setdefault("number_buff", 0.18)
        kw.setdefault("grid_width", 1.25)
        kw.setdefault("grid_opacity", 0.9)
        super().__init__(center=(origin[0], origin[1], 0.0), grid_step=float(unit),
                         x_range=tuple(xr), y_range=tuple(yr), **kw)
        self.o = np.array([origin[0], origin[1], 0.0])
        self.u = float(unit)
        self.xr, self.yr = xr, yr
        # أرقام كل label_step بس (الصفر يفضل)
        for lab in list(self.labels):
            t = getattr(lab, "text", "")
            if t != "0" and int(t.replace("−", "-")) % label_step != 0:
                self.labels.remove(lab)
        # لو المدى بيبدأ من صفر، مفيش سهم ناحية السالب
        if xr[0] == 0:
            self.arrowheads.remove(self.arrowheads[0])
        if yr[0] == 0:
            self.arrowheads.remove(self.arrowheads[-2] if xr[0] != 0 else self.arrowheads[1])
        self.set_z_index(z)

    def P(self, x, y):
        return self.o + self.u * np.array([x, y, 0.0])


def arrow2(start, end, color, width=6.0, tip=0.2, z=5):
    a = Arrow(np.array(start, dtype=float), np.array(end, dtype=float), buff=0, color=color,
              stroke_width=width, tip_length=tip, max_tip_length_to_length_ratio=0.45,
              max_stroke_width_to_length_ratio=14)
    a.set_z_index(z)
    return a


def live_arrow(plane, color, d, k, start=lambda: (0.0, 0.0), width=6.0, z=5):
    """سهم على المستوى = start + k * d ، بيتحدّث مع ValueTracker k (و start لو دالة)."""
    s0 = start()
    a = arrow2(plane.P(*s0), plane.P(s0[0] + k.get_value() * d[0], s0[1] + k.get_value() * d[1]),
               color, width=width, z=z)

    def upd(m):
        sx, sy = start()
        kk = float(k.get_value())
        if abs(kk) < 0.04:
            kk = 0.04
        m.put_start_and_end_on(plane.P(sx, sy), plane.P(sx + kk * d[0], sy + kk * d[1]))

    a.add_updater(upd)
    return a


def chapter_chip(txt, color=COPPER_TERRA, size=19):
    """لافتة صغيرة بتفضل تحت عنوان الفصل (زي الحلقة 6)."""
    return _chip(txt, color, size, pad_x=0.26, pad_y=0.12)


def glow_dot(p, color=GOLD_BRIGHT, r=0.09, z=12):
    g = VGroup(Dot(p, radius=r * 2.6, color=color).set_opacity(0.2), Dot(p, radius=r, color=color))
    g.set_z_index(z)
    return g


def pulse_ring(scene, p, color=GOLD_BRIGHT, r=0.9, run_time=0.9, extra=()):
    """حلقة بتكبر وتختفي عند النقطة p (HUD). بتشغّل أنيميشن بنفسها وبتشيل الحلقة."""
    c = Circle(radius=0.08, stroke_color=color, stroke_width=4.5, fill_opacity=0).move_to(p)
    _hud(scene, c, z=30)
    scene.add(c)
    scene.play(c.animate.scale(r / 0.08).set_stroke(opacity=0, width=1.0), *extra, run_time=run_time)
    scene.remove(c)


def cross_icon(color=ERR_RED, s=1.0, w=5.0):
    a = Line([-0.12 * s, -0.12 * s, 0], [0.12 * s, 0.12 * s, 0], color=color, stroke_width=w)
    b = Line([-0.12 * s, 0.12 * s, 0], [0.12 * s, -0.12 * s, 0], color=color, stroke_width=w)
    for l in (a, b):
        l.set_cap_style(CapStyleType.ROUND)
    return VGroup(a, b)


def magnifier_icon(color=GOLD_BRIGHT, s=1.0):
    ring = Circle(radius=0.12 * s, color=color, stroke_width=3.4 * max(s, 0.7)).move_to([-0.03 * s, 0.04 * s, 0])
    handle = Line([0.06 * s, -0.05 * s, 0], [0.17 * s, -0.16 * s, 0], color=color, stroke_width=5.0 * max(s, 0.7))
    handle.set_cap_style(CapStyleType.ROUND)
    return VGroup(ring, handle)


ODOT_C = "#B98CFF"      # عملية الضرب المعدّلة ⊙


# ---------------------------------------------------------------
# صف في "جهاز كشف القواعد": مستطيل + اسم الشرط + صيغته. بيرجّع (المجموعة, مكان أيقونة الحالة)
# ---------------------------------------------------------------
def tester_row(scene, name, formula, x, y, w=5.4, h=0.78, name_size=20, formula_size=22, fit_w=2.9):
    rect = RoundedRectangle(corner_radius=0.16, width=w, height=h, stroke_color=STONE_AXIS, stroke_width=1.6,
                            fill_color=BG_CARD, fill_opacity=0.9).move_to([x, y, 0])
    lab = _fit(_ar(name, name_size, IVORY_WHITE, True), fit_w).move_to([x + w / 2 - 0.2 - fit_w / 2, y + 0.19, 0])
    lab.align_to([x + w / 2 - 0.25, 0, 0], RIGHT)
    fm = _fit(_tex(formula, formula_size, GOLD_LIGHT), fit_w).move_to([x + w / 2 - 0.25 - fit_w / 2, y - 0.2, 0])
    fm.align_to([x + w / 2 - 0.25, 0, 0], RIGHT)
    g = VGroup(rect, lab, fm)
    _hud(scene, g, z=100)
    return g, np.array([x - w / 2 + 0.5, y, 0.0])