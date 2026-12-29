"""فضاء ثلاثي الأبعاد بكاميرا منظور بتلف حوالين نقطة الأصل.

الكاميرا على بعد r من الأصل، وبزاويتين theta (لف أفقي) و phi (ارتفاع).
كاميرا Manim نفسها ثابتة، فباقي الشاشة ما بيتحركش، وبيشتغل جوه أي Scene.

    space = MachSpace(self, extent=[(2, 1, 3), (1, 4, 2)], names=("e1", "e2", "e3"))
    self.play(*space.show(space.axes))
    self.play(space.grow(space.arrow((0, 0, 0), (2, 1, 3), COPPER_TERRA)))
    self.play(*space.view(theta=80, phi=15), run_time=3)
"""
import numpy as np
from manim import (
    DEGREES, ORIGIN, UP, BOLD, Dot, Mobject, Text, UpdateFromAlphaFunc,
    ValueTracker, VGroup, VMobject, config, smooth,
)

from channel.palette import GOLD_LIGHT, IVORY_WHITE, TEAL

ORIGIN3 = np.zeros(3)


def _path(mob, pairs):
    """يرسم مجموعة قطع مستقيمة منفصلة جوه VMobject واحد."""
    mob.clear_points()
    for a, b in pairs:
        mob.start_new_path(a)
        mob.add_line_to(b)


def _dashes(a, b, step=0.12):
    n = max(int(np.linalg.norm(b - a) / step), 1)
    return [(a + (b - a) * i / n, a + (b - a) * (i + 0.55) / n) for i in range(n)]


class _Item(VGroup):
    """عنصر في الفضاء. vis = ظهوره، grow = طول السهم من 0 لـ 1."""

    def __init__(self, space, a=ORIGIN3, b=ORIGIN3):
        super().__init__()
        self.space, self.a, self.b = space, a, b
        self.vis, self.grow = ValueTracker(0.0), ValueTracker(1.0)

    def pt(self, end):
        v = self.a if end == "a" else self.b
        return np.array(v() if callable(v) else v, dtype=float)

    def start(self, redraw):
        self.add_updater(lambda m: redraw())
        redraw()
        return self


class MachSpace:
    def __init__(self, scene, extent, names, theta=35, phi=22, r=4.0,
                 center=ORIGIN, width=None, height=None, clip=None):
        """center / width / height: المستطيل اللي الفضاء بيترسم جواه (الافتراضي: الشاشة كلها)."""
        """extent: كل النقط اللي هتظهر. theta و phi بالدرجات، و r بوحدة نصف قطر البيانات."""
        self.scene = scene
        self.R = max(np.linalg.norm(p) for p in extent) * 1.1
        self.theta = ValueTracker(theta * DEGREES)
        self.phi = ValueTracker(phi * DEGREES)
        self.r = ValueTracker(r)
        width = width or config.frame_width
        height = height or config.frame_height
        c = np.array(center, dtype=float)
        self.center = c.copy()
        self.focal = (height / 2 - 0.2) * np.sqrt(r * r - 1)
        # clip = (أسفل شمال، أعلى يمين) لو منطقة الرسم أصغر من المستطيل
        self.clip_lo, self.clip_hi = clip or (
            c[:2] - [width / 2, height / 2], c[:2] + [width / 2, height / 2])
        scene.add(self.theta, self.phi, self.r)
        self.axes = self._world(names)

    # ---------- النصوص ----------
    def axis_text(self, name):
        return Text(name, font="Cairo", weight=BOLD, font_size=24, color=GOLD_LIGHT)

    def value_text(self, label, size, color):
        return Text(label, font="Monospace", font_size=size + 6, color=color)

    def keep_inside(self, mob, pad=0.08):
        """يمنع أي عنوان إنه يطلع بره المستطيل."""
        half = np.array([mob.width, mob.height]) / 2 + pad
        xy = np.clip(mob.get_center()[:2], self.clip_lo + half, self.clip_hi - half)
        return mob.move_to([xy[0], xy[1], 0])

    # ---------- الكاميرا ----------
    def project(self, p):
        """نقطة 3D ← (نقطة على الشاشة، معامل الحجم حسب العمق)."""
        t, f, r = self.theta.get_value(), self.phi.get_value(), self.r.get_value()
        eye = np.array([np.cos(f) * np.cos(t), np.cos(f) * np.sin(t), np.sin(f)])
        right = np.array([-np.sin(t), np.cos(t), 0.0])
        up = np.cross(eye, right)
        q = np.array(p, dtype=float) / self.R
        depth = max(r - q @ eye, 0.2)
        xy = np.array([q @ right, q @ up, 0.0]) * self.focal / depth
        return self.center + xy, r / depth

    def p(self, v):
        return self.project(v)[0]

    def view(self, theta=None, phi=None, r=None):
        """أنيميشن لزاوية جديدة:  scene.play(*space.view(theta=80, phi=10), run_time=3)"""
        out = []
        if theta is not None:
            out.append(self.theta.animate.set_value(theta * DEGREES))
        if phi is not None:
            out.append(self.phi.animate.set_value(phi * DEGREES))
        if r is not None:
            out.append(self.r.animate.set_value(r))
        return out

    def orbit(self, degrees_per_second=8):
        self.stop_orbit()
        self.theta.add_updater(lambda m, dt: m.increment_value(degrees_per_second * DEGREES * dt))

    def stop_orbit(self):
        self.theta.clear_updaters()

    # ---------- العالم: شبكة بأسلوب 3b1b بتتلاشى عند الأفق ----------
    LEVELS = 24          # عدد درجات الإضاءة: كل ما زادت التدرج بقى أنعم

    def _grid_segments(self):
        """قطع الأرضية (z=0) كلها في مصفوفة واحدة، ومعاها نوع كل قطعة (رئيسي / فرعي)."""
        step = max(1, int(np.ceil(self.R / 6)))          # وحدات صحيحة عشان الإحداثيات تتقري
        half = int(np.ceil(self.R * 6 / step)) * step     # أكبر بكتير من البيانات
        values = np.arange(-half, half + step / 4, step / 2)
        cuts = np.linspace(-half, half, 41)
        segs, major = [], []
        for i, c in enumerate(values):
            for t0, t1 in zip(cuts[:-1], cuts[1:]):
                segs += [((c, t0, 0), (c, t1, 0)), ((t0, c, 0), (t1, c, 0))]
                major += [i % 2 == 0] * 2
        return np.array(segs, dtype=float), np.array(major), half

    def _visible(self, segments):
        """يسقط كل القطع مرة واحدة ويقصها. بيرجّع (بداية، نهاية، عمق، قناع الظاهر)."""
        t, f, r = self.theta.get_value(), self.phi.get_value(), self.r.get_value()
        eye = np.array([np.cos(f) * np.cos(t), np.cos(f) * np.sin(t), np.sin(f)])
        right = np.array([-np.sin(t), np.cos(t), 0.0])
        up = np.cross(eye, right)
        a, b = segments[:, 0] / self.R, segments[:, 1] / self.R
        da, db = r - a @ eye, r - b @ eye
        near = 0.35
        keep = (da >= near) & (db >= near)       # القطع قصيرة، فاللي ورا الكاميرا بيتشال كله
        da, db = np.maximum(da, near), np.maximum(db, near)
        c = self.center[:2]
        p0 = c + np.stack([a @ right, a @ up], 1) * (self.focal / da)[:, None]
        p1 = c + np.stack([b @ right, b @ up], 1) * (self.focal / db)[:, None]
        # Liang-Barsky على كل القطع مع بعض
        d = p1 - p0
        s0, s1 = np.zeros(len(d)), np.ones(len(d))
        for axis in (0, 1):
            for pk, qk in ((-d[:, axis], p0[:, axis] - self.clip_lo[axis]),
                           (d[:, axis], self.clip_hi[axis] - p0[:, axis])):
                ratio = qk / np.where(np.abs(pk) < 1e-9, 1e-9, pk)
                s0 = np.where(pk < -1e-9, np.maximum(s0, ratio), s0)
                s1 = np.where(pk > 1e-9, np.minimum(s1, ratio), s1)
                keep &= ~((np.abs(pk) <= 1e-9) & (qk < 0))
        keep &= s0 < s1
        start, end = p0 + d * s0[:, None], p0 + d * s1[:, None]
        return start, end, (da + db) / (2 * r), keep

    @staticmethod
    def _fill(mob, start, end):
        """يحط كل القطع في VMobject واحد دفعة واحدة (أسرع بكتير من قطعة قطعة)."""
        k = np.array([0, 1 / 3, 2 / 3, 1])[None, :, None]
        pts = start[:, None, :] + (end - start)[:, None, :] * k
        pts = pts.reshape(-1, 2)
        mob.set_points(np.column_stack([pts, np.zeros(len(pts))]))

    def _fade(self, segments, half, depth):
        """1 = منوّر، 0 = مختفي. بالعمق (الأفق) وبالبعد عن الأصل (حواف الشبكة)."""
        def smooth_off(x, lo, hi):
            u = np.clip((x - lo) / (hi - lo), 0, 1)
            return 1 - u * u * (3 - 2 * u)

        mid = segments[:, :, :2].mean(axis=1)
        return smooth_off(depth, 0.8, 2.3) * smooth_off(np.hypot(*mid.T) / half, 0.45, 1.0)

    def _world(self, names):
        item = _Item(self)
        grid, major, half = self._grid_segments()
        n = self.LEVELS
        minor_lines = [VMobject().set_stroke(TEAL, 1.0) for _ in range(n)]
        major_lines = [VMobject().set_stroke(TEAL, 1.9) for _ in range(n)]
        ground_lines = [VMobject().set_stroke(IVORY_WHITE, 2.4) for _ in range(n)]
        # المحوران e1 و e2 الممتدين للأفق
        cuts = np.linspace(-half, half, 61)
        ground = np.array([(e * t0, e * t1) for e in np.eye(3)[:2]
                           for t0, t1 in zip(cuts[:-1], cuts[1:])])
        L = self.R * 0.75
        unit = np.eye(3)
        axes = VMobject().set_stroke(GOLD_LIGHT, 3.2)
        labels = VGroup(*[self.axis_text(name) for name in names])
        origin = Dot(radius=0.06, color=GOLD_LIGHT)
        item.add(*minor_lines, *major_lines, *ground_lines, axes, origin, labels)

        def paint(mobs, segments, mask, peak, power, v):
            start, end, depth, keep = self._visible(segments[mask])
            alpha = self._fade(segments[mask], half, depth) ** power
            level = np.ceil(alpha * n).astype(int) - 1      # -1 = مختفي خالص
            for i, mob in enumerate(mobs):
                sel = keep & (level == i)
                self._fill(mob, start[sel], end[sel])
                mob.set_stroke(opacity=peak * (i + 1) / n * v)

        def redraw():
            v = item.vis.get_value()
            paint(minor_lines, grid, ~major, 0.26, 1.6, v)   # الفرعي بيختفي أسرع
            paint(major_lines, grid, major, 0.65, 1.0, v)
            paint(ground_lines, ground, np.ones(len(ground), bool), 0.6, 0.8, v)
            # الأذرع الموجبة منوّرة، وعليها أسماء المحاور
            _path(axes, [(self.p(ORIGIN3), self.p(e * L)) for e in unit])
            axes.set_stroke(opacity=v)
            for e, label in zip(unit, labels):
                label.move_to(self.p(e * L * 1.14))
                self.keep_inside(label)
                label.set_opacity(v)
            origin.move_to(self.p(ORIGIN3))
            origin.set_opacity(v)

        return item.start(redraw)

    # ---------- العناصر ----------
    def dot(self, p, color, label=None, side=UP, drop=True):
        """نقطة متوهجة. drop=True: خطوط متقطعة للأرضية توضح مكانها. p ممكن تكون دالة."""
        item = _Item(self, a=p)
        lines = VMobject().set_stroke(color, 1.6)
        halo, core = Dot(radius=0.17, color=color), Dot(radius=0.07, color=color)
        item.add(lines, halo, core)
        text = self.value_text(label, 13, color) if label else None
        if text:
            item.add(text)

        def redraw():
            v, p3 = item.vis.get_value(), item.pt("a")
            xy, k = self.project(p3)
            for dot, size in ((halo, 0.34), (core, 0.14)):
                dot.scale_to_fit_width(size * k)
                dot.move_to(xy)
            halo.set_opacity(0.25 * v)
            core.set_opacity(v)
            if drop:
                foot = self.p((p3[0], p3[1], 0))
                _path(lines, _dashes(xy, foot) + _dashes(foot, self.p((p3[0], 0, 0)))
                      + _dashes(foot, self.p((0, p3[1], 0))))
                lines.set_stroke(opacity=0.55 * v)
            if text:
                text.next_to(xy, side, buff=0.14)
                self.keep_inside(text)
                text.set_opacity(v)

        return item.start(redraw)

    def arrow(self, a, b, color=GOLD_LIGHT):
        item = _Item(self, a, b)
        shaft = VMobject().set_stroke(color, 5.5)
        tip = VMobject().set_stroke(IVORY_WHITE, 0.9).set_fill(color, 1)
        item.add(shaft, tip)

        def redraw():
            v, g = item.vis.get_value(), item.grow.get_value()
            a3 = item.pt("a")
            start, end = self.p(a3), self.p(a3 + (item.pt("b") - a3) * g)
            d = end - start
            n = np.linalg.norm(d)
            u = d / n if n > 1e-6 else np.zeros(3)
            head = min(0.26, n * 0.4)
            side = np.array([-u[1], u[0], 0.0]) * head * 0.46
            neck = end - u * head * 0.77
            back = end - u * head
            _path(shaft, [(start, neck)])
            tip.set_points_as_corners([end, back + side, neck, back - side, end])
            shaft.set_stroke(opacity=v)
            tip.set_fill(opacity=v)
            tip.set_stroke(opacity=0.8 * v)

        return item.start(redraw)

    def segment(self, a, b, color=GOLD_LIGHT, width=3.0, dashed=False, label=None):
        item = _Item(self, a, b)
        line = VMobject().set_stroke(color, width)
        item.add(line)
        text = self.value_text(label, 14, color) if label else None
        if text:
            item.add(text)

        def redraw():
            v = item.vis.get_value()
            start, end = self.p(item.pt("a")), self.p(item.pt("b"))
            _path(line, _dashes(start, end) if dashed else [(start, end)])
            line.set_stroke(opacity=v)
            if text:
                text.move_to((start + end) / 2 + UP * 0.2)
                self.keep_inside(text)
                text.set_opacity(v)

        return item.start(redraw)

    # ---------- الأنيميشن ----------
    def show(self, *items):
        self.scene.add(*items)
        return [i.vis.animate.set_value(1.0) for i in items]

    def grow(self, arrow):
        arrow.grow.set_value(0.0)
        arrow.vis.set_value(1.0)
        self.scene.add(arrow)
        return arrow.grow.animate.set_value(1.0)

    def hide(self, *items):
        return [i.vis.animate.set_value(0.0) for i in items]

    def move(self, item, a, b=None):
        """يحرك عنصر في الفضاء لإحداثيات جديدة."""
        a0, b0 = item.pt("a"), item.pt("b")
        a1 = np.array(a, dtype=float)
        b1 = b0 if b is None else np.array(b, dtype=float)

        def step(_, t):
            item.a = a0 + (a1 - a0) * t
            item.b = b0 + (b1 - b0) * t

        return UpdateFromAlphaFunc(Mobject(), step, rate_func=smooth)