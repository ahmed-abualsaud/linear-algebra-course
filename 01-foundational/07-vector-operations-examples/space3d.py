"""فضاء المعاملات ثلاثي الأبعاد لفصل كثيرات الحدود (الحلقة 07 — الفصل 5).

المحاور الثلاثة = معاملات الأساس {1, x, x²}:
    X ← معامل 1   ،   Y ← معامل x   ،   Z ← معامل x²
وبالتالي كثيرة الحدود a + bx + cx² = النقطة (a, b, c).
"""
import numpy as np
from manim import *

from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, IVORY_WHITE, STONE_AXIS
from common.mobjects.coordinate_systems import MachAxes3D
from episode_07_common import _ar, _tex, _hud, BASE_C
from scene04_four_d import fit_3d_to_region, _screen_vec, _project

CAM3 = dict(phi=66 * DEGREES, theta=-42 * DEGREES, gamma=0, focal_distance=1000)
FLAT = dict(phi=0, theta=-90 * DEGREES)
XR, YR, ZR = (0, 7), (-4, 4), (-2, 3)
BOX = np.array([[x, y, z] for x in XR for y in YR for z in ZR], dtype=float)


class Arrow3:
    """سهم ثلاثي الأبعاد (خط + هالة + رأس مخروطي) بيكبر من start لحد tip بقيمة tracker."""

    def __init__(self, sp, tip, color, start=(0, 0, 0), width=5.5, head=0.26, radius=0.075):
        self.sp, self.color, self.head = sp, color, head
        self.s, self.e = sp.P(start), sp.P(tip)
        d = self.e - self.s
        self.d = d / np.linalg.norm(d)
        self.g = ValueTracker(0.0)
        self.t = ValueTracker(0.0)          # انزلاق السهم كله (من start لحد start + delta)
        self.delta = np.zeros(3)
        eps = np.array([0, 0, 1e-3])
        self.glow = Line(self.s, self.s + eps, color=color, stroke_width=width * 3.0, stroke_opacity=0.22)
        self.core = Line(self.s, self.s + eps, color=color, stroke_width=width)
        self.cone = Cone(base_radius=radius, height=head, direction=self.d, fill_color=color, fill_opacity=1.0,
                         stroke_width=0, resolution=(2, 18), show_base=True)
        self.cone.shift(self.s)
        self._apex = self.s.copy()
        self.mob = VGroup(self.glow, self.core, self.cone)
        self.mob.set_shade_in_3d(True)
        self.mob.add_updater(lambda m: self._upd(m))
        self._upd(self.mob)

    def _upd(self, m):
        g = float(np.clip(self.g.get_value(), 0.0, 1.0))
        base = self.s + self.delta * float(self.t.get_value())
        cur = base + (self.e - self.s) * g
        length = float(np.linalg.norm(cur - base))
        show_cone = length > self.head * 1.15
        end = cur - self.d * self.head if show_cone else cur
        if np.linalg.norm(end - base) < 1e-3:
            end = base + np.array([0, 0, 1e-3])
        self.core.put_start_and_end_on(base, end)
        self.glow.put_start_and_end_on(base, end)
        self.glow.set_stroke(opacity=0.22 if g > 0.01 else 0.0)
        self.core.set_stroke(opacity=1.0 if g > 0.01 else 0.0)
        self.cone.shift(cur - self._apex)
        self._apex = cur.copy()
        self.cone.set_fill(opacity=1.0 if show_cone else 0.0)

    def tip(self):
        """مكان طرف السهم الحالي (عالمي)."""
        g = float(np.clip(self.g.get_value(), 0.0, 1.0))
        return self.s + self.delta * float(self.t.get_value()) + (self.e - self.s) * g

    def mid(self):
        base = self.s + self.delta * float(self.t.get_value())
        return (base + self.tip()) / 2

    def freeze(self):
        self.mob.clear_updaters()


class Space3D:
    def __init__(self, scene, region, views=()):
        self.scene = scene
        self.region = region
        scene.set_camera_orientation(**CAM3)
        try:
            center, unit = fit_3d_to_region(scene, region, points=BOX, max_unit=1.0, pad=0.1)
            if not (np.all(np.isfinite(center)) and 0.08 < unit < 1.1):
                raise ValueError("bad fit")
            # الرسمة لازم تدخل كاملة في كل زاوية كاميرا هنستخدمها (من غير تحريك لمركز الكاميرا)
            fits = [(center, unit)]
            oris = [(CAM3["phi"], CAM3["theta"])] + list(views)
            for ph, th in views:
                scene.set_camera_orientation(phi=ph, theta=th)
                fits.append(fit_3d_to_region(scene, region, points=BOX, max_unit=1.0, pad=0.1))
            center = np.mean([c for c, _ in fits], axis=0)
            unit = min(u for _, u in fits)
            x0, x1, y0, y1 = region
            for _ in range(40):
                ok = True
                for ph, th in oris:
                    scene.set_camera_orientation(phi=ph, theta=th)
                    pr = _project(scene, BOX * unit + center)
                    if (pr[:, 0].min() < x0 + 0.05 or pr[:, 0].max() > x1 - 0.05
                            or pr[:, 1].min() < y0 + 0.05 or pr[:, 1].max() > y1 - 0.05):
                        ok = False
                if ok:
                    break
                unit *= 0.97
            scene.set_camera_orientation(**CAM3)
        except Exception:
            center, unit = np.array([-1.6, -0.6, 0.0]), 0.3
        self.unit = unit
        axes = MachAxes3D(center=center, grid_step=unit, x_range=XR, y_range=YR, z_range=ZR,
                          show_negative_arrows=True, show_minor_ticks=False, number_font_size=12,
                          show_back_walls=False, floor_opacity=0.08, grid_opacity=0.95, grid_width=1.5, grid_style="dashed", dash_length=0.1, dashed_ratio=0.55, grid_fade=False,
                          show_axis_labels=False)
        self.axes = axes
        self.O = axes.get_origin()
        O = self.O
        # محور «1» بيبدأ من الصفر: نشيل رأسه السالب ونرجّع بداية خطه للأصل (باقي المحاور رؤوسها من الطرفين)
        _neg = axes.arrowheads[1]
        axes.arrowheads.remove(_neg)
        axes.axes.remove(_neg)
        axes.x_axis.put_start_and_end_on(O.copy(), axes.x_axis.get_end())
        # أرقام المحاور: نبعدها شوية عن الخطوط (نفس معالجة الفصل 4)
        _dn = _screen_vec(scene, 0.0, -0.11)
        for _l in axes.labels:
            _c = _l.get_center() - O
            if _c[0] > unit * 0.5 and abs(_c[1]) < unit * 1.2 and abs(_c[2]) < unit * 1.2:
                _l.shift(_dn)
            elif _c[1] > unit * 0.5 and abs(_c[0]) < unit * 1.2 and abs(_c[2]) < unit * 1.2:
                _l.shift(_screen_vec(scene, -0.05, 0.11))
            elif _c[2] > unit * 0.5 and abs(_c[0]) < unit * 1.2 and abs(_c[1]) < unit * 1.2:
                _a = O + np.array([0.0, 0.0, _c[2]])
                _d = _project(scene, [_l.get_center()])[0, 0] - _project(scene, [_a])[0, 0]
                _l.shift(_screen_vec(scene, -2.0 * _d - 0.03, 0.0))
        # أسماء المحاور = معامل الأساس
        self.names = VGroup()
        for sym, tip in (
            (r"\mathbf{1}", (XR[1], 0, 0)),
            (r"x", (0, YR[1], 0)),
            (r"x^{2}", (0, 0, ZR[1])),
        ):
            t = VGroup(_ar("معامل", 19, GOLD_LIGHT, True), _tex(sym, 26, BASE_C)).arrange(LEFT, buff=0.1)
            self.pin_axis(t, tip)
            self.names.add(t)
        scene.set_camera_orientation(**FLAT)

    # ---------------------------------------------------------------- مساعدات
    def P(self, v):
        return self.O + np.asarray(v, dtype=float) * self.unit

    def pin(self, mob, world_pt, dx, dy):
        """يثبّت mob (بيواجه الكاميرا) عند نقطة عالمية + إزاحة ثابتة على الشاشة (مستقلة عن الزوم)، ويحدّثها كل فريم."""
        sc = self.scene
        wp = np.asarray(world_pt, dtype=float)

        def place(m):
            z = max(float(sc.camera.get_zoom()), 1e-3) ** 0.75
            m.move_to(wp + _screen_vec(sc, dx / z, dy / z))

        place(mob)
        mob.add_updater(place)
        sc.camera.add_fixed_orientation_mobjects(mob)
        return mob

    def pin_axis(self, mob, tip, a=0.5, b=0.17, gap=0.14):
        """اسم المحور بيتحط بعد طرف المحور على امتداده في الشاشة (بيمشي مع الدوران ومش بيدخل جوه الرسمة)."""
        sc = self.scene
        tp = self.P(tip)
        o = self.O

        def off():
            pr = _project(sc, [o, tp])
            d = np.array(pr[1][:2]) - np.array(pr[0][:2])
            n = np.linalg.norm(d)
            d = d / n if n > 1e-6 else np.array([1.0, 0.0])
            r = 1.0 / np.sqrt((d[0] / a) ** 2 + (d[1] / b) ** 2) + gap
            return _screen_vec(sc, d[0] * r, d[1] * r)

        mob.move_to(tp + off())
        mob.add_updater(lambda m: m.move_to(tp + off()))
        sc.camera.add_fixed_orientation_mobjects(mob)
        return mob

    def seg_offset(self, a, b, hint, gap=0.05, hw=0.10, hh=0.13):
        """إزاحة على الشاشة (عمودية على القطعة a→b، ناحية hint) عشان الرقم يقعد جنب خطه بالظبط."""
        pr = _project(self.scene, [self.P(a), self.P(b)])
        d = np.array(pr[1][:2]) - np.array(pr[0][:2])
        n = np.linalg.norm(d)
        d = d / n if n > 1e-6 else np.array([1.0, 0.0])
        nv = np.array([-d[1], d[0]])
        if float(np.dot(nv, hint)) < 0:
            nv = -nv
        r = gap + abs(nv[0]) * hw + abs(nv[1]) * hh
        return nv * r

    def pin_seg(self, mob, a, b, hint):
        """يثبّت mob جنب القطعة a→b: الإزاحة بتتحسب مرة واحدة (لحظة الإنشاء) وتتثبّت في الفضاء،
        فالرقم بيمشي مع خطه بالظبط وهو بيلف ومبيبدّلش مكانه."""
        sc = self.scene
        mid = (self.P(a) + self.P(b)) / 2
        o = self.seg_offset(a, b, hint)
        mob.move_to(mid + _screen_vec(sc, o[0], o[1]))
        sc.camera.add_fixed_orientation_mobjects(mob)
        return mob

    def view(self, phi, theta):
        """kwargs لـ move_camera: زاوية جديدة بس (الرسمة بتدخل كاملة في كل الزوايا المسجّلة وقت البناء)."""
        return dict(phi=phi, theta=theta)

    def screen_of(self, v):
        """مكان النقطة (a,b,c) على الشاشة بالكاميرا الحالية."""
        return _project(self.scene, [self.P(v)])[0]

    def arrow(self, tip, color, start=(0, 0, 0), **kw):
        return Arrow3(self, tip, color, start=start, **kw)

    def walk(self, v, color):
        """مسار المركبات: O → (a,0,0) → (a,b,0) → (a,b,c) كخطوط مقطعة + نقاط عند الزوايا."""
        a, b, c = v
        pts = [(0, 0, 0), (a, 0, 0), (a, b, 0), (a, b, c)]
        segs, dots = [], []
        for i in range(3):
            s = DashedLine(self.P(pts[i]), self.P(pts[i + 1]), dash_length=0.07, color=color,
                           stroke_width=3.2, stroke_opacity=0.9)
            s.set_shade_in_3d(True)
            segs.append(s)
            dots.append(Dot3D(self.P(pts[i + 1]), radius=0.045, color=color))
        return segs, dots, pts

    def floor_plane(self, color=GOLD_BRIGHT, opacity=0.16):
        """المستوى z=0 (معامل x² = صفر) = كل كثيرات الحدود من الدرجة الأولى."""
        x0, x1, y0, y1 = XR[0], XR[1], YR[0], YR[1]
        poly = Polygon(self.P((x0, y0, 0)), self.P((x1, y0, 0)), self.P((x1, y1, 0)), self.P((x0, y1, 0)),
                       stroke_color=color, stroke_width=2.2, stroke_opacity=0.8,
                       fill_color=color, fill_opacity=opacity)
        poly.set_shade_in_3d(False)
        return poly