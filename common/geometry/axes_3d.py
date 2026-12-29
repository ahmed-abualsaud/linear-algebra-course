"""محاور 3D."""

import numpy as np
from manim import *

from .arrows import MachHead3D

from channel.palette import (
    TEAL,
    STONE_AXIS,
    GOLD_MUTED,
    GOLD_LIGHT,
    GOLD_BRIGHT,
    IVORY_WHITE,
)


class _RevealZ(AnimationGroup):
    """تجميع أنيميشن إظهار Z مع تنظيف تلقائي في النهاية."""

    def __init__(self, axes, *anims, **kwargs):
        super().__init__(*anims, **kwargs)
        self._axes3d = axes

    def clean_up_from_scene(self, scene):
        super().clean_up_from_scene(scene)
        self._axes3d._finish_reveal_z(scene)


class MachAxes3D(VGroup):
    """
    نظام الإحداثيات ثلاثي الأبعاد الرسمي لقناة MACH-MATH (نسخة سينمائية).

    الجديد في هذه النسخة:
    - أرضية (XY) بخطوط متدرجة تتلاشى عند الأطراف + لوح زجاجي خفيف جداً بدل الخطوط المقطّعة المزعجة.
    - جدران خلفية اختيارية (show_back_walls) تعطي إحساس "الغرفة" وتوضح العمق.
    - رؤوس أسهم مخروطية حقيقية (Cone) بإضاءة، بدل المثلثات المسطحة.
    - توهج ذهبي ناعم تحت المحاور.
    - كل الأرقام والرموز تواجه الكاميرا دائماً (face_camera) فتبقى مقروءة مهما دارت الكاميرا.
    - hide_z / reveal_z: إخفاء المحور Z عند البداية ثم إظهاره (مناسب لمطابقة 2D ← 3D).
    - دوال مساعدة: get_point, get_drop_lines, get_creation_animation.

    التوافق مع الإصدار القديم: نفس البارامترات والخصائص (grid, axes, ticks, minor_ticks,
    labels, origin, axis_labels, x_axis/y_axis/z_axis, arrowheads, origin_dot)
    ونفس الدوال get_origin / c2p / shift / move_to / animate_creation.
    """

    def __init__(
        self,
        center=ORIGIN,
        x_length=7.2,
        y_length=7.2,
        z_length=5.6,
        grid_step=0.55,

        # Coordinate ranges (min, max)
        x_range=None,
        y_range=None,
        z_range=None,

        # Main axes
        axis_color=IVORY_WHITE,
        axis_width=2.4,
        axis_opacity=0.92,
        glow=True,
        show_negative_arrows=True,
        arrow_length=0.28,
        arrow_radius=0.065,

        # Grids
        show_xy_grid=True,
        show_xz_grid=False,
        show_yz_grid=False,
        grid_color=TEAL,
        grid_width=1.4,
        grid_opacity=0.65,
        grid_style="solid",          # "solid" (متدرجة) أو "dashed" (القديمة)
        grid_fade=True,
        dash_length=0.08,
        dashed_ratio=0.55,

        # Floor glass plane
        show_floor_plane=True,
        floor_opacity=0.045,

        # Back walls (room corner)
        show_back_walls=False,
        wall_x_side=-1,              # الجدار YZ عند x = min (-1) أو max (+1)
        wall_y_side=1,               # الجدار XZ عند y = max (+1) أو min (-1)
        wall_opacity=0.28,

        # Major tick marks
        show_ticks=True,
        tick_length=0.09,
        tick_width=1.5,
        tick_color=IVORY_WHITE,
        tick_opacity=0.90,

        # Minor tick marks
        show_minor_ticks=False,
        minor_ticks_per_interval=4,
        minor_tick_length=0.045,
        minor_tick_width=1.0,
        minor_tick_color=IVORY_WHITE,
        minor_tick_opacity=0.65,

        # Numeric labels
        show_numbers=True,
        number_color=IVORY_WHITE,
        number_font_size=15,
        number_opacity=0.90,
        number_buff=0.16,
        show_zero_label=True,
        zero_color=GOLD_BRIGHT,

        # Origin
        show_origin=True,
        origin_radius=0.075,
        origin_color=GOLD_BRIGHT,

        # Axis labels (X, Y, Z)
        show_axis_labels=True,
        axis_label_color=GOLD_BRIGHT,
        axis_label_font_size=24,
        axis_label_buff=0.30,

        # Start flat (XY only) and reveal Z later with reveal_z()
        hide_z=False,

        **kwargs,
    ):
        super().__init__(**kwargs)

        self.center = np.array(center, dtype=float)
        self.x_length = float(x_length)
        self.y_length = float(y_length)
        self.z_length = float(z_length)
        self.grid_step = float(grid_step)
        self._faced_scenes = set()
        self._z_hidden = bool(hide_z)
        self._z_built_origin = self.center.copy()

        cx, cy, cz = self.center
        gs = self.grid_step

        # ----------------------------------------------------------
        # 1. Ranges
        # ----------------------------------------------------------
        def resolve_range(axis_range, axis_len):
            if axis_range is None:
                half_steps = int(np.floor(axis_len / (2 * gs) + 1e-8))
                return (-half_steps, half_steps)
            return (axis_range[0], axis_range[1])

        self.x_range = resolve_range(x_range, self.x_length)
        self.y_range = resolve_range(y_range, self.y_length)
        self.z_range = resolve_range(z_range, self.z_length)

        self.x_min = cx + self.x_range[0] * gs
        self.x_max = cx + self.x_range[1] * gs
        self.y_min = cy + self.y_range[0] * gs
        self.y_max = cy + self.y_range[1] * gs
        self.z_min = cz + self.z_range[0] * gs
        self.z_max = cz + self.z_range[1] * gs

        self.floor = VGroup()
        self.walls = VGroup()
        self.grid = VGroup()
        self.glow = VGroup()
        self.axes = VGroup()
        self.ticks = VGroup()
        self.minor_ticks = VGroup()
        self.labels = VGroup()
        self.origin = VGroup()
        self.axis_labels = VGroup()

        x_vals = range(int(np.ceil(self.x_range[0])), int(np.floor(self.x_range[1])) + 1)
        y_vals = range(int(np.ceil(self.y_range[0])), int(np.floor(self.y_range[1])) + 1)
        z_vals = range(int(np.ceil(self.z_range[0])), int(np.floor(self.z_range[1])) + 1)
        mx = max(1, max(abs(self.x_range[0]), abs(self.x_range[1])))
        my = max(1, max(abs(self.y_range[0]), abs(self.y_range[1])))
        mz = max(1, max(abs(self.z_range[0]), abs(self.z_range[1])))

        # ----------------------------------------------------------
        # 2. Grid helpers
        # ----------------------------------------------------------
        def grid_line(a, b, opacity):
            if grid_style == "dashed":
                return DashedLine(
                    a, b, dash_length=dash_length, dashed_ratio=dashed_ratio,
                    color=grid_color, stroke_width=grid_width, stroke_opacity=opacity,
                )
            ln = Line(a, b, color=grid_color, stroke_width=grid_width)
            if grid_fade:
                ln.set_stroke(color=grid_color, width=grid_width,
                              opacity=[opacity * 0.10, opacity, opacity * 0.10])
            else:
                ln.set_stroke(color=grid_color, width=grid_width, opacity=opacity)
            return ln

        def falloff(i, m):
            # الخطوط البعيدة عن المحور أخفت قليلاً
            return grid_opacity * (1.0 - 0.45 * abs(i) / m)

        # ----------------------------------------------------------
        # 3. Floor plane + XY grid
        # ----------------------------------------------------------
        if show_floor_plane and show_xy_grid:
            plane = Polygon(
                [self.x_min, self.y_min, cz], [self.x_max, self.y_min, cz],
                [self.x_max, self.y_max, cz], [self.x_min, self.y_max, cz],
                stroke_width=0, fill_color=grid_color, fill_opacity=floor_opacity,
            )
            self.floor.add(plane)

        if show_xy_grid:
            for i in x_vals:
                if i == 0:
                    continue
                x = cx + i * gs
                self.grid.add(grid_line([x, self.y_min, cz], [x, self.y_max, cz], falloff(i, mx)))
            for j in y_vals:
                if j == 0:
                    continue
                y = cy + j * gs
                self.grid.add(grid_line([self.x_min, y, cz], [self.x_max, y, cz], falloff(j, my)))

        # XZ plane through origin
        if show_xz_grid:
            for i in x_vals:
                if i == 0:
                    continue
                x = cx + i * gs
                self.grid.add(grid_line([x, cy, self.z_min], [x, cy, self.z_max], falloff(i, mx) * 0.7))
            for k in z_vals:
                if k == 0:
                    continue
                z = cz + k * gs
                self.grid.add(grid_line([self.x_min, cy, z], [self.x_max, cy, z], falloff(k, mz) * 0.7))

        # YZ plane through origin
        if show_yz_grid:
            for j in y_vals:
                if j == 0:
                    continue
                y = cy + j * gs
                self.grid.add(grid_line([cx, y, self.z_min], [cx, y, self.z_max], falloff(j, my) * 0.7))
            for k in z_vals:
                if k == 0:
                    continue
                z = cz + k * gs
                self.grid.add(grid_line([cx, self.y_min, z], [cx, self.y_max, z], falloff(k, mz) * 0.7))

        # ----------------------------------------------------------
        # 4. Back walls (room corner)
        # ----------------------------------------------------------
        if show_back_walls:
            wy = self.y_max if wall_y_side >= 0 else self.y_min
            wx = self.x_min if wall_x_side <= 0 else self.x_max
            wo = wall_opacity
            wall_xz = Polygon(
                [self.x_min, wy, self.z_min], [self.x_max, wy, self.z_min],
                [self.x_max, wy, self.z_max], [self.x_min, wy, self.z_max],
                stroke_width=0, fill_color=grid_color, fill_opacity=floor_opacity * 0.6,
            )
            wall_yz = Polygon(
                [wx, self.y_min, self.z_min], [wx, self.y_max, self.z_min],
                [wx, self.y_max, self.z_max], [wx, self.y_min, self.z_max],
                stroke_width=0, fill_color=grid_color, fill_opacity=floor_opacity * 0.6,
            )
            self.walls.add(wall_xz, wall_yz)
            for i in x_vals:
                x = cx + i * gs
                self.walls.add(grid_line([x, wy, self.z_min], [x, wy, self.z_max], wo))
            for k in z_vals:
                z = cz + k * gs
                self.walls.add(grid_line([self.x_min, wy, z], [self.x_max, wy, z], wo))
            for j in y_vals:
                y = cy + j * gs
                self.walls.add(grid_line([wx, y, self.z_min], [wx, y, self.z_max], wo))
            for k in z_vals:
                z = cz + k * gs
                self.walls.add(grid_line([wx, self.y_min, z], [wx, self.y_max, z], wo))

        # ----------------------------------------------------------
        # 5. Axes + glow + cone arrowheads
        # ----------------------------------------------------------
        AL = float(arrow_length)

        def axis_line(a, b):
            return Line(a, b, color=axis_color, stroke_width=axis_width, stroke_opacity=axis_opacity)

        def axis_glow(a, b):
            g = VGroup(
                Line(a, b, color=axis_color, stroke_width=axis_width * 5.0, stroke_opacity=0.06),
                Line(a, b, color=axis_color, stroke_width=axis_width * 2.6, stroke_opacity=0.11),
            )
            return g

        def arrow_cone(tip, direction):
            return MachHead3D(tip, direction, axis_color, tip_length=AL)

        pX0, pX1 = np.array([self.x_min, cy, cz]), np.array([self.x_max, cy, cz])
        pY0, pY1 = np.array([cx, self.y_min, cz]), np.array([cx, self.y_max, cz])
        pZ0, pZ1 = np.array([cx, cy, self.z_min]), np.array([cx, cy, self.z_max])

        cut = AL * 0.7
        o0 = cut if show_negative_arrows else 0.0
        self.x_axis = axis_line(pX0 + RIGHT * o0, pX1 - RIGHT * cut)
        self.y_axis = axis_line(pY0 + UP * o0, pY1 - UP * cut)
        self.z_axis = axis_line(pZ0 + OUT * o0, pZ1 - OUT * cut)
        # إحداثيات طرفي كل محور (عشان c2p يمشي مع أي تحويل)
        self._ends = [
            (self.x_range[0] + o0 / gs, self.x_range[1] - cut / gs),
            (self.y_range[0] + o0 / gs, self.y_range[1] - cut / gs),
            (self.z_range[0] + o0 / gs, self.z_range[1] - cut / gs),
        ]

        self.glow.add(axis_glow(pX0, pX1), axis_glow(pY0, pY1))
        z_glow = axis_glow(pZ0, pZ1)

        x_cones = [arrow_cone(pX1, RIGHT)]
        y_cones = [arrow_cone(pY1, UP)]
        z_cones = [arrow_cone(pZ1, OUT)]
        if show_negative_arrows:
            x_cones.append(arrow_cone(pX0, LEFT))
            y_cones.append(arrow_cone(pY0, DOWN))
            z_cones.append(arrow_cone(pZ0, IN))

        self.arrowheads = VGroup(*x_cones, *y_cones, *z_cones)
        self.axes.add(self.x_axis, self.y_axis, self.z_axis, self.arrowheads)

        # ----------------------------------------------------------
        # 6. Axis labels
        # ----------------------------------------------------------
        z_label = None
        if show_axis_labels:
            self.x_label = MathTex("X", color=axis_label_color, font_size=axis_label_font_size)
            self.x_label.move_to(pX1 + RIGHT * axis_label_buff)
            self.y_label = MathTex("Y", color=axis_label_color, font_size=axis_label_font_size)
            self.y_label.move_to(pY1 + UP * axis_label_buff)
            self.z_label = MathTex("Z", color=axis_label_color, font_size=axis_label_font_size)
            self.z_label.move_to(pZ1 + OUT * axis_label_buff)
            z_label = self.z_label
            self.axis_labels.add(self.x_label, self.y_label, self.z_label)

        # ----------------------------------------------------------
        # 7. Ticks + numbers
        # ----------------------------------------------------------
        z_ticks, z_minor, z_numbers = [], [], []

        def make_num(v, color=number_color):
            s = str(v).replace("-", "−")
            return Text(s, font_size=number_font_size, color=color).set_opacity(number_opacity)

        if show_ticks or show_numbers:
            for i in x_vals:
                pt = self.center + np.array([i * gs, 0, 0])
                if show_ticks:
                    self.ticks.add(Line(pt + UP * tick_length / 2, pt + DOWN * tick_length / 2,
                                        color=tick_color, stroke_width=tick_width, stroke_opacity=tick_opacity))
                if show_numbers and i != 0:
                    lbl = make_num(i)
                    lbl.next_to(pt, DOWN, buff=number_buff)
                    self.labels.add(lbl)

            for j in y_vals:
                pt = self.center + np.array([0, j * gs, 0])
                if show_ticks:
                    self.ticks.add(Line(pt + LEFT * tick_length / 2, pt + RIGHT * tick_length / 2,
                                        color=tick_color, stroke_width=tick_width, stroke_opacity=tick_opacity))
                if show_numbers and j != 0:
                    lbl = make_num(j)
                    lbl.next_to(pt, LEFT, buff=number_buff)
                    self.labels.add(lbl)

            for k in z_vals:
                pt = self.center + np.array([0, 0, k * gs])
                if show_ticks and k != 0:
                    z_ticks.append(Line(pt + RIGHT * tick_length / 2, pt + LEFT * tick_length / 2,
                                        color=tick_color, stroke_width=tick_width, stroke_opacity=tick_opacity))
                if show_numbers and k != 0:
                    lbl = make_num(k)
                    lbl.next_to(pt, RIGHT, buff=number_buff)
                    z_numbers.append(lbl)

            if show_numbers and show_zero_label:
                zero = Text("0", font_size=number_font_size, color=zero_color)
                zero.next_to(self.center, DOWN + LEFT, buff=number_buff)
                self.labels.add(zero)

        if show_minor_ticks and minor_ticks_per_interval > 0:
            sub = minor_ticks_per_interval + 1

            def mt(pt, a, b):
                return Line(pt + a * minor_tick_length / 2, pt + b * minor_tick_length / 2,
                            color=minor_tick_color, stroke_width=minor_tick_width,
                            stroke_opacity=minor_tick_opacity)

            for i in range(x_vals[0], x_vals[-1]):
                for s in range(1, sub):
                    pt = self.center + np.array([(i + s / sub) * gs, 0, 0])
                    self.minor_ticks.add(mt(pt, UP, DOWN))
            for j in range(y_vals[0], y_vals[-1]):
                for s in range(1, sub):
                    pt = self.center + np.array([0, (j + s / sub) * gs, 0])
                    self.minor_ticks.add(mt(pt, LEFT, RIGHT))
            for k in range(z_vals[0], z_vals[-1]):
                for s in range(1, sub):
                    pt = self.center + np.array([0, 0, (k + s / sub) * gs])
                    z_minor.append(mt(pt, RIGHT, LEFT))

        # ----------------------------------------------------------
        # 8. Origin
        # ----------------------------------------------------------
        self.origin_dot = Dot3D(self.center, radius=origin_radius, color=origin_color)
        if not show_origin:
            self.origin_dot.set_opacity(0)
        self.origin.add(self.origin_dot)

        # ----------------------------------------------------------
        # 9. Z parts (قد تكون مخفية في البداية)
        # ----------------------------------------------------------
        self.z_group = VGroup(z_glow, self.z_axis, *z_cones, *z_ticks, *z_minor, *z_numbers)
        if z_label is not None:
            self.z_group.add(z_label)
        self._z_axis_group = VGroup(z_glow, self.z_axis)
        self._z_cones = VGroup(*z_cones)
        self._z_rest = VGroup(*z_ticks, *z_minor, *z_numbers, *([z_label] if z_label is not None else []))

        if self._z_hidden:
            # أزل مكونات Z من المجموعات؛ ستعود عند reveal_z
            self.axes.remove(self.z_axis, *z_cones)
            self.arrowheads.remove(*z_cones)
            if z_label is not None:
                self.axis_labels.remove(z_label)
        else:
            self.glow.add(z_glow)
            self.ticks.add(*z_ticks)
            self.minor_ticks.add(*z_minor)
            self.labels.add(*z_numbers)

        # ----------------------------------------------------------
        # 10. Layers (الترتيب = ترتيب الرسم)
        # ----------------------------------------------------------
        self.add(
            self.floor,
            self.walls,
            self.grid,
            self.glow,
            self.axes,
            self.minor_ticks,
            self.ticks,
            self.labels,
            self.origin,
            self.axis_labels,
        )

    # --------------------------------------------------------------
    # التحويل
    # --------------------------------------------------------------
    def get_origin(self):
        return self.c2p(0, 0, 0)

    def c2p(self, x, y, z=0):
        def unit(line, ends):
            return (line.get_end() - line.get_start()) / (ends[1] - ends[0])

        ux = unit(self.x_axis, self._ends[0])
        uy = unit(self.y_axis, self._ends[1])
        if self._z_hidden:
            uz = OUT * np.linalg.norm(ux)
        else:
            uz = unit(self.z_axis, self._ends[2])
        origin = self.x_axis.get_start() - self._ends[0][0] * ux
        return origin + x * ux + y * uy + z * uz

    def shift(self, *vectors):
        super().shift(*vectors)
        if hasattr(self, "origin_dot"):
            self.center = self.origin_dot.get_center()
        return self

    def move_to(self, point_or_mobject, **kwargs):
        super().move_to(point_or_mobject, **kwargs)
        if hasattr(self, "origin_dot"):
            self.center = self.origin_dot.get_center()
        return self

    # --------------------------------------------------------------
    # الأرقام تواجه الكاميرا
    # --------------------------------------------------------------
    def _label_mobjects(self):
        labs = list(self.labels) + list(self.axis_labels)
        for m in self._z_rest:
            if isinstance(m, VMobject) and not isinstance(m, Line) and m not in labs:
                labs.append(m)
        return labs

    def face_camera(self, scene):
        """
        يجعل كل الأرقام والرموز تواجه الكاميرا دائماً (لا تُضيف شيئاً للمشهد،
        فقط تسجّلها عند الكاميرا). استدعها مرة واحدة بعد إنشاء المحاور.
        """
        if not isinstance(scene, ThreeDScene):
            return self
        if id(scene) in self._faced_scenes:
            return self
        cam = scene.renderer.camera
        for lab in self._label_mobjects():
            cam.add_fixed_orientation_mobjects(lab)
        self._faced_scenes.add(id(scene))
        return self

    # --------------------------------------------------------------
    # مساعدات للعرض داخل المحاور
    # --------------------------------------------------------------
    def get_point(self, x, y, z=0, color=GOLD_BRIGHT, radius=0.07):
        return Dot3D(self.c2p(x, y, z), radius=radius, color=color)

    def get_drop_lines(self, x, y, z, color=GOLD_MUTED, width=1.4, opacity=0.75, dash_length=0.07, dot_radius=0.035):
        """
        خطوط إسقاط مقطّعة من النقطة إلى الأرضية ثم إلى محوري X و Y،
        تساعد العين على قراءة العمق (موضع النقطة في الفضاء).
        """
        p = self.c2p(x, y, z)
        foot = self.c2p(x, y, 0)
        fx = self.c2p(x, 0, 0)
        fy = self.c2p(0, y, 0)

        def dl(a, b):
            return DashedLine(a, b, dash_length=dash_length, color=color,
                              stroke_width=width, stroke_opacity=opacity)

        g = VGroup()
        if abs(z) > 1e-9:
            g.add(dl(p, foot))
        if abs(y) > 1e-9:
            g.add(dl(foot, fx))
        if abs(x) > 1e-9:
            g.add(dl(foot, fy))
        g.add(Dot3D(foot, radius=dot_radius, color=color))
        return g

    # --------------------------------------------------------------
    # Z: إخفاء / إظهار
    # --------------------------------------------------------------
    def _finish_reveal_z(self, scene):
        """بعد انتهاء الأنيميشن: اجعل أجزاء Z جزءاً من المجموعة (بدون رسم مزدوج)."""
        if not self._z_hidden:
            return
        fam = [m for m in self.z_group.get_family()]
        scene.remove(*fam)
        self.add(self.z_group)
        self._z_hidden = False

    def get_reveal_z_animation(self, run_time=1.4):
        """أنيميشن إظهار المحور Z (ينمو من نقطة الأصل للأعلى وللأسفل)."""
        if not self._z_hidden:
            return AnimationGroup()
        delta = self.get_origin() - self._z_built_origin
        if np.linalg.norm(delta) > 1e-9:
            self.z_group.shift(delta)
        self._z_built_origin = self.get_origin()
        anims = [
            Create(self._z_axis_group, lag_ratio=0.0),
            FadeIn(self._z_cones, scale=0.4),
        ]
        if len(self._z_rest) > 0:
            anims.append(FadeIn(self._z_rest, lag_ratio=0.05))
        return _RevealZ(self, *anims, lag_ratio=0.0, run_time=run_time)

    def reveal_z(self, scene, run_time=1.4):
        self.face_camera(scene)
        scene.play(self.get_reveal_z_animation(run_time), run_time=run_time)

    # --------------------------------------------------------------
    # أنيميشن الإنشاء
    # --------------------------------------------------------------
    def get_creation_animation(self):
        anims = []
        if len(self.floor) > 0:
            anims.append(FadeIn(self.floor))
        if len(self.grid) > 0:
            anims.append(Create(self.grid, lag_ratio=0.02))
        if len(self.walls) > 0:
            anims.append(Create(self.walls, lag_ratio=0.01))
        anims.append(Create(self.glow))
        anims.append(Create(VGroup(*[m for m in self.axes if m is not self.arrowheads])))
        anims.append(FadeIn(self.arrowheads, scale=0.4))
        if len(self.axis_labels) > 0:
            anims.append(FadeIn(self.axis_labels, shift=UP * 0.08))
        if len(self.minor_ticks) > 0:
            anims.append(Create(self.minor_ticks))
        if len(self.ticks) > 0:
            anims.append(Create(self.ticks))
        if len(self.labels) > 0:
            anims.append(FadeIn(self.labels, shift=UP * 0.05))
        if len(self.origin) > 0:
            anims.append(FadeIn(self.origin, scale=0.7))
        return AnimationGroup(*anims, lag_ratio=0.15)

    def animate_creation(self, scene, run_time=2.0):
        self.face_camera(scene)
        scene.play(self.get_creation_animation(), run_time=run_time)