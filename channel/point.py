"""
"النقطة": شخصية MACH-MATH. نقطة نور حية، مش راس ولا جسم.

    p = MachPoint(color=GOLD_LIGHT, glasses=False)
    scene.play(p.express("think"))     # neutral / ask / think / aha
    scene.play(p.hop())                # مط وانضغاط
    scene.play(p.fly_to(RIGHT * 3))    # طيران بقوس وذيل نور

p[0] جسم غير مرئي بحجم النقطة، فيتبعت لـ speech_bubble و thought_bubble كـ anchor_head.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_LIGHT

INK = "#24170A"      # العينين
WARM = "#FFFBEA"     # قلب النور

# h: طول العين (شمال، يمين) | look: النظر | happy: قوس ضحك | tilt: ميل
# sparks: شرار بيلف (تفكير) | rays: توهج وأشعة ناعمة (فهم)
EXPRESSIONS = {
    "neutral": dict(h=(0.50, 0.50), look=(0.0, 0.0), happy=0.0, tilt=0.0, sparks=0.0, rays=0.0),
    "ask":     dict(h=(0.48, 0.68), look=(0.0, 0.05), happy=0.0, tilt=-14 * DEGREES, sparks=0.0, rays=0.0),
    "think":   dict(h=(0.34, 0.34), look=(-0.18, 0.22), happy=0.0, tilt=9 * DEGREES, sparks=1.0, rays=0.0),
    "aha":     dict(h=(0.50, 0.50), look=(0.0, 0.06), happy=1.0, tilt=0.0, sparks=0.0, rays=1.0),
}

_UNIT = Circle(radius=1.0).points.copy()
TRAIL = 16
RAYS, RAY_LAYERS = 12, 4   # عدد الأشعة، وطبقات كل شعاع (عشان يخفت تدريجي)


class MachPoint(VGroup):
    def __init__(self, color=GOLD_LIGHT, radius=0.55, expression="neutral",
                 glasses=False, alive=True, **kwargs):
        super().__init__(**kwargs)
        self.tone = ManimColor(color)
        # التيل أغمق من الدهبي للعين، فهالته بتتقوى عشان يبانوا منورين زي بعض
        luma = lambda c: float(np.dot(ManimColor(c).to_rgb(), (0.2126, 0.7152, 0.0722)))
        self.glow_boost = float(np.clip(luma(GOLD_LIGHT) / luma(color), 1.0, 1.7)) ** 1.3
        self.has_glasses = glasses

        self.body = Circle(radius=radius).set_stroke(opacity=0).set_fill(opacity=0)

        # هالة ناعمة من طبقات كتير خفيفة (من غير حلقات باينة)
        self.halo = VGroup(*[VMobject().set_stroke(width=0).set_fill(color, 0.011) for _ in range(26)])
        self.pool = VGroup(*[VMobject().set_stroke(width=0).set_fill(color, 0.035) for _ in range(6)])
        # الكرة: تدرج من لون الشخصية على الحافة لأبيض دافي في القلب
        self.core = VGroup()
        for i in range(22):
            t = i / 21
            shade = interpolate_color(self.tone, ManimColor(WARM), t**1.6)
            solid = min(1.0, 0.16 + t / 0.22 * 0.84)
            self.core.add(VMobject().set_stroke(width=0).set_fill(shade, solid))

        self.trail = VGroup(*[Line().set_stroke(color, 1, 0) for _ in range(TRAIL - 1)])
        self.eyes = VGroup(VMobject(), VMobject())
        self.glints = VGroup(*[VMobject().set_stroke(width=0).set_fill(WHITE, 1) for _ in range(2)])
        self.lenses = VGroup(*([VMobject(), VMobject(), VMobject()] if glasses else []))
        self.sparks = VGroup(*[VGroup(Dot(radius=0.11, color=color), Dot(radius=0.042, color=WARM)) for _ in range(3)])
        tint = interpolate_color(self.tone, ManimColor(WARM), 0.55)
        self.rays = VGroup(*[
            VGroup(*[VMobject().set_stroke(width=0).set_fill(tint, 0) for _ in range(RAY_LAYERS)])
            for _ in range(RAYS)
        ])

        self.add(self.body, self.pool, self.trail, self.halo, self.rays, self.core,
                 self.eyes, self.glints, self.lenses, self.sparks)

        self.state = dict(EXPRESSIONS[expression])
        self.squash = 1.0
        self._blink, self._time, self._next_blink, self._bob = 1.0, 0.0, 1.6, 0.0
        self._history = []
        self._last = self.body.get_center().copy()
        self._floor = self._last[1] - radius * 2.0
        self.redraw()
        if alive:
            self.add_updater(lambda m, dt: m._live(dt))

    # ---------------- الرسم ----------------
    def redraw(self):
        c, r = self.body.get_center(), self.body.width / 2
        s = self.state
        self._sync()
        sx, sy = 1 / self.squash, self.squash
        tilt, happy = s["tilt"], s["happy"]

        def oval(mob, center, rx, ry=None):
            mob.set_points(_UNIT * np.array([rx, ry or rx, 1.0]) + center)

        def place(p):
            return c + rotate_vector(p, tilt) * np.array([sx, sy, 1.0])

        pulse = 1 + 0.03 * np.sin(TAU * self._time / 2.2)
        bloom = s["rays"]                               # لما يفهم: الهالة نفسها بتنوّر
        for i, layer in enumerate(self.halo):
            k = 1.02 + (i / 25) ** 1.4 * 1.9
            oval(layer, c, r * k * sx * pulse, r * k * sy * pulse)
            layer.set_fill(opacity=0.011 * self.glow_boost * (1 + 0.6 * bloom))

        for i, layer in enumerate(self.core):
            t = i / 21
            shift = np.array([-0.16, 0.2, 0.0]) * r * t      # الضوء جاي من فوق شمال
            k = 1.08 - 0.9 * t
            oval(layer, c + shift, r * k * sx, r * k * sy)

        # بقعة نور على الأرض بتصغر لما النقطة تعلى
        lift = max(c[1] - r - self._floor, 0.0)
        size = r / (1 + 0.8 * max(lift - r, 0))
        for i, layer in enumerate(self.pool):
            oval(layer, np.array([c[0], self._floor, 0.0]), size * (1.5 - 0.2 * i), size * (0.22 - 0.03 * i))
            layer.set_fill(opacity=0.035 * self.glow_boost)

        look = np.array([*s["look"], 0.0]) * r
        centers = []
        for eye, glint, side, height in zip(self.eyes, self.glints, (-1, 1), s["h"]):
            mid = np.array([side * (0.35 if self.has_glasses else 0.31) * r, 0.02 * r, 0.0]) + look
            centers.append(mid)
            if happy > 0.5:
                pts = [place(mid + np.array([x * r, (0.1 - 3.8 * x**2) * r, 0])) for x in np.linspace(-0.18, 0.18, 14)]
                eye.set_points_smoothly(pts)
                eye.set_fill(opacity=0).set_stroke(INK, 11 * r, 1)
                glint.set_fill(opacity=0)
            else:
                tall = max(height * r * self._blink * (1 - happy) * (0.82 if self.has_glasses else 1), 0.05 * r)
                shape = RoundedRectangle(width=0.27 * r, height=tall, corner_radius=min(0.133 * r, tall / 2.1))
                eye.set_points(np.array([place(mid + p) for p in shape.points]))
                eye.set_fill(INK, 1).set_stroke(width=0)
                oval(glint, place(mid + np.array([0.04 * r, 0.26 * tall, 0])), 0.055 * r)
                glint.set_fill(opacity=1 if tall > 0.2 * r else 0)

        if self.has_glasses:
            for lens, mid in zip(self.lenses[:2], centers):
                oval(lens, place(mid), 0.3 * r, max(0.3, max(s['h']) * 0.52) * r)
                lens.set_fill(opacity=0).set_stroke(INK, 5.5 * r, 0.9)
            ends = [place(m + np.array([side * 0.3 * r, 0, 0])) for m, side in zip(centers, (1, -1))]
            self.lenses[2].set_points_as_corners(ends).set_stroke(INK, 5.5 * r, 0.9)

        for i, spark in enumerate(self.sparks):
            a = self._time * 2.4 + i * TAU / 3
            spark.move_to(c + np.array([1.55 * r * np.cos(a), 0.55 * r * np.sin(a) + 0.95 * r, 0]))
            spark[0].set_fill(opacity=0.35 * s["sparks"])
            spark[1].set_fill(opacity=s["sparks"])

        # أشعة قصيرة ناعمة: طبقات شفافة فوق بعض، فالشعاع قوي عند النقطة ويدوب في طرفه
        for i, ray in enumerate(self.rays):
            angle = (i + 0.5) * TAU / RAYS              # مفيش شعاع رأسي بيخبط في اللي فوقها
            way, side = rotate_vector(RIGHT, angle), rotate_vector(UP, angle)
            flicker = 1 + 0.07 * np.sin(3.1 * self._time + 2.3 * i)
            reach = (0.75, 0.38, 0.55)[i % 3] * r * flicker * s["rays"]
            for j, layer in enumerate(ray):
                tip = c + way * (1.06 * r + reach * (1 - 0.22 * j))
                base, half = c + way * 0.9 * r, side * (0.075 - 0.012 * j) * r
                layer.set_points_as_corners([base + half, tip, base - half, base + half])
                layer.set_fill(opacity=0.13 * s["rays"])

    def _sync(self):
        """لو حد حركها من برة (move_to / shift)، الأرض بتتحرك معاها."""
        c = self.body.get_center()
        if not np.allclose(c, self._last, atol=1e-3):
            self._floor, self._last = c[1] - self.body.width, c.copy()

    def _streak(self):
        """ذيل نور ورا النقطة وهي بتتحرك."""
        self._history = ([self.body.get_center().copy()] + self._history)[:TRAIL]
        width = self.body.width
        for i, seg in enumerate(self.trail):
            moving = i + 1 < len(self._history) and np.linalg.norm(self._history[i] - self._history[i + 1]) > 0.02
            if moving:
                k = 1 - i / (TRAIL - 1)
                seg.put_start_and_end_on(self._history[i], self._history[i + 1])
                seg.set_stroke(width=55 * width * k, opacity=0.4 * k)
            else:
                seg.set_stroke(opacity=0)

    def apply_points_function_about_point(self, *args, **kwargs):
        super().apply_points_function_about_point(*args, **kwargs)
        if hasattr(self, "state"):
            self._floor = self.body.get_center()[1] - self.body.width  # تحت النقطة بقطر
            self.redraw()
        return self

    def _live(self, dt):
        """طفو هادي، رمشة، وشرار بيلف."""
        self._time += dt
        bob = 0.05 * np.sin(TAU * self._time / 2.8)
        self._nudge(UP * (bob - self._bob))
        self._bob = bob
        since = self._time - self._next_blink
        self._blink = 1.0 if since < 0 else max(0.1, abs(since - 0.08) / 0.08)
        if since > 0.16:
            self._blink, self._next_blink = 1.0, self._time + np.random.uniform(2.2, 4.0)
        self._streak()
        self.redraw()

    def _nudge(self, delta):
        """يحرك الجسم بس (الأرض مكانها)، والباقي بيترسم حواليه."""
        self._sync()
        self.body.shift(delta)
        self._last = self.body.get_center().copy()

    # ---------------- الحركة ----------------
    def express(self, name, run_time=0.6):
        target = EXPRESSIONS[name]
        start = {}

        def update(mob, alpha):
            if not start:
                start.update(mob.state)
            for key in target:
                a, b = np.array(start[key]), np.array(target[key])
                value = a + (b - a) * alpha
                mob.state[key] = tuple(value) if value.ndim else float(value)
            mob._time += 1 / config.frame_rate
            mob.redraw()

        return UpdateFromAlphaFunc(self, update, run_time=run_time)

    def _travel(self, path, stretch, run_time):
        """path(start, alpha) -> الموضع. stretch(alpha) -> المط."""
        base = {}

        def update(mob, alpha):
            if not base:
                base["at"] = mob.body.get_center().copy()
            mob._nudge(path(base["at"], alpha) - mob.body.get_center())
            mob.squash = stretch(alpha)
            mob._time += 1 / config.frame_rate
            mob._streak()
            mob.redraw()

        return UpdateFromAlphaFunc(self, update, run_time=run_time, rate_func=linear)

    def hop(self, height=0.8, run_time=0.75):
        def path(at, a):
            air = np.clip((a - 0.2) / 0.6, 0, 1)
            return at + UP * height * 4 * air * (1 - air)

        def stretch(a):  # ينضغط، يتمط وهو طالع ونازل، وينضغط لما يلمس
            return np.interp(a, [0, 0.18, 0.3, 0.5, 0.7, 0.82, 0.9, 1], [1, 0.74, 1.22, 1.0, 1.18, 0.78, 1.06, 1])

        return self._travel(path, stretch, run_time)

    def fly_to(self, target, arc=1.0, run_time=1.2):
        floor = {}

        def path(at, a):
            t = smooth(a)
            # بقعة النور على الأرض بتنزل وتطلع مع النقطة، مش بتقفز في الآخر
            floor.setdefault("from", self._floor)
            self._floor = interpolate(floor["from"], target[1] - self.body.width, t)
            return interpolate(at, np.array(target, dtype=float), t) + UP * arc * 4 * t * (1 - t)

        def land(mob):
            mob._floor = mob.body.get_center()[1] - mob.body.width

        anim = self._travel(path, lambda a: 1 + 0.12 * np.sin(PI * a), run_time)
        finish = anim.finish

        def done():
            finish()
            land(self)
            self.redraw()

        anim.finish = done
        return anim


def stretch_into_vector(scene, point, vector, says=None, hold=1.0):
    """
    النقطة (وهي واقفة عند أول السهم) تتمط زي العجينة لحد رأسه،
    تقول جملتها، وبعدين تتشد وتبقى هي السهم نفسه.
    says: Mobject بيظهر فوق راسها وهي ممطوطة.
    """
    start, end = vector.start.copy(), vector.end.copy()
    radius = point.body.width / 2

    def taffy(tail_half, head_half, head, color):
        way = head - start
        length = np.linalg.norm(way)
        u = way / length if length > 1e-6 else RIGHT
        n = np.array([-u[1], u[0], 0.0])
        mid = start + way * 0.5
        waist = (tail_half + head_half) * 0.32     # الوسط بيخس وهي بتتمط

        def band(k, fill, alpha):
            shape = VMobject().set_stroke(width=0).set_fill(fill, alpha)
            shape.start_new_path(start + n * tail_half * k)
            shape.add_quadratic_bezier_curve_to(mid + n * waist * k, head + n * head_half * k)
            shape.add_line_to(head - n * head_half * k)
            shape.add_quadratic_bezier_curve_to(mid - n * waist * k, start - n * tail_half * k)
            shape.add_line_to(start + n * tail_half * k)
            return shape

        # طرف دائري، وقلب فاتح زي قلب النقطة
        tail = Circle(radius=tail_half).set_stroke(width=0).set_fill(color, 1).move_to(start)
        return VGroup(band(1.0, color, 1), tail, band(0.55, WARM, 0.35), band(0.25, WARM, 0.55))

    point.pool.set_fill(opacity=0)
    body = always_redraw(
        lambda: taffy(radius * 0.3, radius * 0.8, point.body.get_center(), point.tone)
    )
    scene.add(body, point)
    scene.play(point.hop(height=0.0, run_time=0.45))              # يستجمع نفسه
    scene.play(point.fly_to(end, arc=0, run_time=1.3))
    scene.play(point.express("aha", 0.25))
    if says is not None:
        scene.play(FadeIn(says, scale=0.6), run_time=0.4)
    scene.wait(hold)

    # يتشد: العجينة ترفع لسمك السهم، والوش يختفي جوه الرأس
    body.clear_updaters()
    thin = taffy(0.04, 0.04, end - normalize(end - start) * vector.tip_length * 0.7, vector.line.get_stroke_color())
    gone = [FadeOut(says)] if says is not None else []
    scene.play(Transform(body, thin), FadeOut(point, scale=0.1), GrowFromCenter(vector.tip), *gone, run_time=0.55)
    scene.remove(body, vector.tip)
    scene.add(vector)
    point.pool.set_fill(opacity=0.035)
    point.express("neutral").finish()