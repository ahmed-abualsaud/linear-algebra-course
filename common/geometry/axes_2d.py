"""محاور 2D بالشبكة."""

import numpy as np
from manim import *

from .arrows import MachHead
from .grid import make_grid

from channel.palette import (
    TEAL,
    STONE_AXIS,
    GOLD_LIGHT,
    GOLD_BRIGHT,
    IVORY_WHITE,
)


class MachAxes2D(VGroup):
    """
    MACH-MATH coordinate system.

    Features:
    - Backward-compatible x_length and y_length.
    - Optional x_range and y_range for coordinate control.
    - Dashed grid aligned with mathematical coordinates.
    - Continuous gold axes with symmetric arrowheads.
    - Major and minor tick marks.
    - Numeric labels for major ticks only.
    - Highlighted origin.
    - Optional X/Y axis labels.
    - Independent visual layers and creation animation.
    """

    def __init__(
        self,
        center=ORIGIN,
        x_length=7.2,
        y_length=7.8,
        grid_step=0.55,

        # Coordinate ranges
        x_range=None,
        y_range=None,

        # Main axes
        axis_color=IVORY_WHITE,
        axis_width=2.2,
        axis_opacity=0.90,

        # Grid
        grid_color=TEAL,
        grid_width=2.2,
        grid_opacity=0.95,
        grid_subdivisions=2,
        grid_fade=True,
        dash_length=0.08,
        dashed_ratio=0.55,
        show_grid=True,

        # Major tick marks
        show_ticks=True,
        tick_length=0.09,
        tick_width=1.5,
        tick_color=IVORY_WHITE,
        tick_opacity=0.90,

        # Minor tick marks (NEW)
        show_minor_ticks=False,
        minor_ticks_per_interval=9,
        minor_tick_length=0.045,
        minor_tick_width=1.0,
        minor_tick_color=IVORY_WHITE,
        minor_tick_opacity=0.70,

        # Numeric labels
        show_numbers=True,
        number_color=IVORY_WHITE,
        number_font_size=17,
        number_opacity=0.92,
        number_buff=0.12,
        show_zero_label=True,
        zero_color=GOLD_BRIGHT,

        # Origin
        show_origin=True,
        origin_radius=0.075,
        origin_color=GOLD_BRIGHT,

        # X/Y axis labels
        show_axis_labels=True,
        axis_label_color=GOLD_BRIGHT,
        axis_label_font_size=24,
        axis_label_buff=0.18,

        **kwargs,
    ):
        super().__init__(**kwargs)

        self.center = np.array(center, dtype=float)
        self.x_length = float(x_length)
        self.y_length = float(y_length)
        self.grid_step = float(grid_step)

        if self.x_length <= 0 or self.y_length <= 0:
            raise ValueError("Axis lengths must be greater than zero.")

        if self.grid_step <= 0:
            raise ValueError("grid_step must be greater than zero.")

        if len(self.center) != 3:
            raise ValueError("center must contain exactly 3 coordinates.")

        if (
            not isinstance(minor_ticks_per_interval, int)
            or isinstance(minor_ticks_per_interval, bool)
            or minor_ticks_per_interval < 0
        ):
            raise ValueError(
                "minor_ticks_per_interval must be a non-negative integer."
            )

        if minor_tick_length < 0:
            raise ValueError("minor_tick_length cannot be negative.")

        # ----------------------------------------------------------
        # 1. Resolve coordinate ranges
        # ----------------------------------------------------------
        def resolve_range(axis_range, axis_length):
            if axis_range is None:
                half_steps = int(
                    np.floor(axis_length / (2 * self.grid_step) + 1e-8)
                )
                return (-half_steps, half_steps)

            if len(axis_range) != 2:
                raise ValueError("Each range must be a (min, max) pair.")

            low, high = axis_range

            if not isinstance(
                low, (int, float, np.integer, np.floating)
            ):
                raise TypeError("Range boundaries must be numeric.")

            if not isinstance(
                high, (int, float, np.integer, np.floating)
            ):
                raise TypeError("Range boundaries must be numeric.")

            if low >= high:
                raise ValueError(
                    "Range minimum must be less than maximum."
                )

            return (low, high)

        self.x_range = resolve_range(x_range, self.x_length)
        self.y_range = resolve_range(y_range, self.y_length)

        cx, cy, cz = self.center

        # ----------------------------------------------------------
        # 2. Calculate visible bounds
        # ----------------------------------------------------------
        if x_range is not None:
            self.x_min = cx + self.x_range[0] * self.grid_step
            self.x_max = cx + self.x_range[1] * self.grid_step
            self.x_length = self.x_max - self.x_min
        else:
            self.x_min = cx - self.x_length / 2
            self.x_max = cx + self.x_length / 2

        if y_range is not None:
            self.y_min = cy + self.y_range[0] * self.grid_step
            self.y_max = cy + self.y_range[1] * self.grid_step
            self.y_length = self.y_max - self.y_min
        else:
            self.y_min = cy - self.y_length / 2
            self.y_max = cy + self.y_length / 2

        self.grid = VGroup()
        self.axes = VGroup()
        self.ticks = VGroup()
        self.minor_ticks = VGroup()
        self.labels = VGroup()
        self.origin = VGroup()
        self.axis_labels = VGroup()

        # ----------------------------------------------------------
        # 3. Dashed grid
        # ----------------------------------------------------------
        if show_grid:
            gs = self.grid_step
            self.grid.add(*make_grid(
                lambda x, y: self.center + np.array([x * gs, y * gs, 0]),
                ((self.x_min - cx) / gs, (self.x_max - cx) / gs),
                ((self.y_min - cy) / gs, (self.y_max - cy) / gs),
                color=grid_color, width=grid_width, opacity=grid_opacity,
                subdivisions=grid_subdivisions, fade=grid_fade,
            ))

        # ----------------------------------------------------------
        # 4. Continuous main axes + symmetric arrowheads
        # ----------------------------------------------------------
        self.x_axis = Line(
            [self.x_min, cy, cz],
            [self.x_max, cy, cz],
            color=axis_color,
            stroke_width=axis_width,
            stroke_opacity=axis_opacity,
            buff=0,
        )

        self.y_axis = Line(
            [cx, self.y_min, cz],
            [cx, self.y_max, cz],
            color=axis_color,
            stroke_width=axis_width,
            stroke_opacity=axis_opacity,
            buff=0,
        )

        self._x_ends = ((self.x_min - cx) / self.grid_step, (self.x_max - cx) / self.grid_step)
        self._y_ends = ((self.y_min - cy) / self.grid_step, (self.y_max - cy) / self.grid_step)

        def make_arrowhead(tip, direction):
            head = MachHead(tip, direction, axis_color, tip_length=0.2)
            head.tip.set_fill(opacity=axis_opacity)
            return head

        self.arrowheads = VGroup(
            make_arrowhead([self.x_min, cy, cz], LEFT),
            make_arrowhead([self.x_max, cy, cz], RIGHT),
            make_arrowhead([cx, self.y_min, cz], DOWN),
            make_arrowhead([cx, self.y_max, cz], UP),
        )

        self.axes.add(
            self.x_axis,
            self.y_axis,
            self.arrowheads,
        )

        # ----------------------------------------------------------
        # 5. X/Y axis labels
        # ----------------------------------------------------------
        if show_axis_labels:
            self.x_label = MathTex(
                "X",
                color=axis_label_color,
                font_size=axis_label_font_size,
            )

            self.x_label.move_to(
                np.array([self.x_max, cy, cz])
                + RIGHT * axis_label_buff
            )

            self.y_label = MathTex(
                "Y",
                color=axis_label_color,
                font_size=axis_label_font_size,
            )

            self.y_label.move_to(
                np.array([cx, self.y_max, cz])
                + UP * axis_label_buff
            )

            self.axis_labels.add(
                self.x_label,
                self.y_label,
            )

        # ----------------------------------------------------------
        # 6. Resolve major tick coordinate ranges
        # ----------------------------------------------------------
        if x_range is not None:
            x_start = int(np.ceil(self.x_range[0]))
            x_end = int(np.floor(self.x_range[1]))
        else:
            half_x_steps = int(
                np.floor(
                    self.x_length / (2 * self.grid_step) + 1e-8
                )
            )
            x_start, x_end = -half_x_steps, half_x_steps

        if y_range is not None:
            y_start = int(np.ceil(self.y_range[0]))
            y_end = int(np.floor(self.y_range[1]))
        else:
            half_y_steps = int(
                np.floor(
                    self.y_length / (2 * self.grid_step) + 1e-8
                )
            )
            y_start, y_end = -half_y_steps, half_y_steps

        # ----------------------------------------------------------
        # 7. Major ticks and numeric labels
        # ----------------------------------------------------------
        if show_ticks or show_numbers:
            # X-axis major ticks
            for i in range(x_start, x_end + 1):
                point = self.c2p(i, 0)

                if not (
                    self.x_min - 1e-8 <= point[0] <= self.x_max + 1e-8
                ):
                    continue

                if show_ticks:
                    self.ticks.add(
                        Line(
                            point + UP * tick_length / 2,
                            point + DOWN * tick_length / 2,
                            color=tick_color,
                            stroke_width=tick_width,
                            stroke_opacity=tick_opacity,
                        )
                    )

                if show_numbers and i != 0:
                    label = Text(
                        str(i),
                        font_size=number_font_size,
                        color=number_color,
                    )
                    label.set_opacity(number_opacity)
                    label.next_to(
                        point,
                        DOWN,
                        buff=number_buff,
                    )
                    self.labels.add(label)

            # Y-axis major ticks
            for i in range(y_start, y_end + 1):
                point = self.c2p(0, i)

                if not (
                    self.y_min - 1e-8 <= point[1] <= self.y_max + 1e-8
                ):
                    continue

                if show_ticks:
                    self.ticks.add(
                        Line(
                            point + LEFT * tick_length / 2,
                            point + RIGHT * tick_length / 2,
                            color=tick_color,
                            stroke_width=tick_width,
                            stroke_opacity=tick_opacity,
                        )
                    )

                if show_numbers and i != 0:
                    label = Text(
                        str(i),
                        font_size=number_font_size,
                        color=number_color,
                    )
                    label.set_opacity(number_opacity)
                    label.next_to(
                        point,
                        LEFT,
                        buff=number_buff,
                    )
                    self.labels.add(label)

            # Distinct zero label
            if show_numbers and show_zero_label:
                zero = Text(
                    "0",
                    font_size=number_font_size,
                    color=zero_color,
                )
                zero.set_opacity(1.0)
                zero.next_to(
                    self.c2p(0, 0),
                    DOWN + LEFT,
                    buff=number_buff,
                )
                self.labels.add(zero)

        # ----------------------------------------------------------
        # 8. Minor ticks between major ticks (NEW)
        # ----------------------------------------------------------
        if show_minor_ticks and minor_ticks_per_interval > 0:
            subdivisions = minor_ticks_per_interval + 1

            # X-axis minor ticks
            for i in range(x_start, x_end):
                for j in range(1, subdivisions):
                    x_coord = i + j / subdivisions
                    point = self.c2p(x_coord, 0)

                    if not (
                        self.x_min + 1e-8
                        < point[0]
                        < self.x_max - 1e-8
                    ):
                        continue

                    self.minor_ticks.add(
                        Line(
                            point + UP * minor_tick_length / 2,
                            point + DOWN * minor_tick_length / 2,
                            color=minor_tick_color,
                            stroke_width=minor_tick_width,
                            stroke_opacity=minor_tick_opacity,
                        )
                    )

            # Y-axis minor ticks
            for i in range(y_start, y_end):
                for j in range(1, subdivisions):
                    y_coord = i + j / subdivisions
                    point = self.c2p(0, y_coord)

                    if not (
                        self.y_min + 1e-8
                        < point[1]
                        < self.y_max - 1e-8
                    ):
                        continue

                    self.minor_ticks.add(
                        Line(
                            point + LEFT * minor_tick_length / 2,
                            point + RIGHT * minor_tick_length / 2,
                            color=minor_tick_color,
                            stroke_width=minor_tick_width,
                            stroke_opacity=minor_tick_opacity,
                        )
                    )

        # ----------------------------------------------------------
        # 9. Origin point
        # ----------------------------------------------------------
        if show_origin:
            self.origin_dot = Dot(
                self.center,
                radius=origin_radius,
                color=origin_color,
            )
            self.origin.add(self.origin_dot)

        # ----------------------------------------------------------
        # 10. Layer order
        # ----------------------------------------------------------
        self.add(
            self.grid,
            self.axes,
            self.minor_ticks,
            self.ticks,
            self.labels,
            self.origin,
            self.axis_labels,
        )

    # --------------------------------------------------------------
    # Coordinate helpers
    # --------------------------------------------------------------
    def c2p(self, x, y, z=0):
        """Convert grid coordinates to scene positions (follows any transform)."""
        ax, bx = self._x_ends
        ay, by = self._y_ends
        x0, y0 = self.x_axis.get_start(), self.y_axis.get_start()
        ux = (self.x_axis.get_end() - x0) / (bx - ax)
        uy = (self.y_axis.get_end() - y0) / (by - ay)
        return x0 - ax * ux + x * ux + y * uy + z * OUT

    def get_origin(self):
        return self.c2p(0, 0)

    # --------------------------------------------------------------
    # Creation animation
    # --------------------------------------------------------------
    def animate_creation(self, scene, run_time=1.8):
        """Reveal grid, axes, minor/major ticks, labels, and origin."""
        animations = []

        if len(self.grid) > 0:
            animations.append(Create(self.grid))

        animations.append(Create(self.axes))

        if len(self.axis_labels) > 0:
            animations.append(
                FadeIn(self.axis_labels, shift=UP * 0.08)
            )

        if len(self.minor_ticks) > 0:
            animations.append(Create(self.minor_ticks))

        if len(self.ticks) > 0:
            animations.append(Create(self.ticks))

        if len(self.labels) > 0:
            animations.append(
                FadeIn(self.labels, shift=UP * 0.06)
            )

        if len(self.origin) > 0:
            animations.append(FadeIn(self.origin, scale=0.7))

        scene.play(
            AnimationGroup(*animations, lag_ratio=0.16),
            run_time=run_time,
        )

    # --------------------------------------------------------------
    # التحويل الخطي (على طريقة 3b1b)
    # --------------------------------------------------------------
    def make_ghost(self, opacity=0.22):
        """نسخة ثابتة باهتة من الشبكة، تتحط ورا قبل التحويل."""
        ghost = self.grid.copy()
        for line in ghost:
            line.set_stroke(STONE_AXIS, width=1.0, opacity=opacity)
        return ghost

    def linear_transform(self, matrix, run_time=3.0):
        """
        أنيميشن تطبيق مصفوفة 2x2 على الشبكة والمحاور حوالين نقطة الأصل.
        الأرقام بتختفي لأنها ما تتحولش. c2p بعدها بترجع المواضع الجديدة.
        """
        origin = self.c2p(0, 0)
        moving = VGroup(self.grid, self.axes)
        extras = VGroup(self.labels, self.ticks, self.minor_ticks, self.axis_labels)
        return AnimationGroup(
            ApplyMatrix(matrix, moving, about_point=origin, suspend_mobject_updating=False),
            FadeOut(extras),
            run_time=run_time,
        )