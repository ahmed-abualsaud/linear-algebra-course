"""
بئر الجاذبية: هوية MACH-MATH في ملف واحد (البانر واللوجو والعلامة المائية، وبعدين الإنترو).

سطح ثلاثي الأبعاد بمنظور حقيقي، منوَّر من النقطة اللي في قلبه، وأي كلام فوقه
أسفله بيتمط ناحيتها. الرسم numpy و PIL، والناتج مصفوفة صورة تتحط في ImageMobject.
"""

import subprocess
from dataclasses import dataclass

import numpy as np
from manim import ManimColor
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

from channel.palette import GOLD, GOLD_DARK, GOLD_LIGHT, GOLD_MUTED, GOLD_BRIGHT

TAU = 2 * np.pi


@dataclass
class Well:
    width: int = 2560
    height: int = 1440
    center: tuple = (1280, 770)      # مكان النقطة على الشاشة (بكسل)
    scale: float = 215.0             # بكسل لكل وحدة عند مستوى النقطة
    depth: float = 3.2               # عمق البئر (الإنترو هيحركه من 0)
    throat: float = 0.95             # وسع رقبة البئر
    pitch: float = 27.0              # زاوية نظر الكاميرا لتحت
    distance: float = 11.0           # بعد الكاميرا: أقل = منظور أقوى
    radius: float = 13.0             # آخر الشبكة
    ring_step: float = 0.46
    spokes: int = 40

    # ---------------- الهندسة ----------------
    def height_at(self, r):
        return -self.depth / (1 + (r / self.throat) ** 2) ** 0.8

    def surface(self, r, a):
        return np.stack([r * np.cos(a), self.height_at(r), r * np.sin(a)], -1)

    @property
    def mass(self):
        """النقطة نفسها: طافية جوه الرقبة."""
        return np.array([0.0, -0.66 * self.depth, 0.0])

    def project(self, p):
        """من الفضاء للشاشة. بيرجع (بكسل، البعد عن الكاميرا)."""
        p = np.asarray(p, float) - self.mass
        c, s = np.cos(np.radians(self.pitch)), np.sin(np.radians(self.pitch))
        up = p[..., 1] * c + p[..., 2] * s
        far = self.distance + p[..., 2] * c - p[..., 1] * s
        k = self.scale * self.distance / np.maximum(far, 0.5)
        return np.stack([self.center[0] + p[..., 0] * k, self.center[1] - up * k], -1), far

    def under(self, px, py):
        """العكس: أنهي نقطة على السطح بتظهر في البكسل ده؟ بيرجع (نصف القطر، الزاوية)."""
        r, a = np.meshgrid(np.linspace(0.3, 9, 700), np.linspace(-np.pi, np.pi, 1441), indexing="ij")
        screen, _ = self.project(self.surface(r, a))
        miss = np.hypot(screen[..., 0] - px, screen[..., 1] - py) + 0.001 * r
        i, j = np.unravel_index(np.argmin(miss), miss.shape)
        return r[i, j], a[i, j]

    def tangent_frame(self, r, a):
        """نقطة التماس، ومحورين المستوى المماس، والعمود عليه (لفوق)."""
        p, u, v = self.on_surface(r, a)
        n = np.cross(v, u)
        n /= np.linalg.norm(n)
        return p, u, v, n if n[1] > 0 else -n

    def paint_tangent(self, image, r, a, half=0.5, ss=3):
        """
        المستوى المماس T_pM ومتجهاته، مرسومين بنفس منظور السطح: لوح زجاج عليه شبكة
        إحداثيات، ومحورين الأساس والعمود، ومتجه v جوه المستوى ومعاه مركباته.
        بيرجع (الصورة، أماكن أطراف الأسهم والركن): الأسهم نفسها بيرسمها المشهد بـ MachArrow.
        """
        p, _, _, n = self.tangent_frame(r, a)
        # أي محورين متعامدين في المستوى ينفعوا أساس: نختار اللي بيبانوا مفتوحين على الشاشة
        flat = [axis - np.dot(axis, n) * n for axis in (np.array([1.0, 0, 0]), np.array([0, 0, 1.0]))]
        ex, ez = [axis / np.linalg.norm(axis) for axis in flat]
        u = np.cos(0.3) * ex + np.sin(0.3) * ez
        v = np.sin(0.3) * ex - np.cos(0.3) * ez
        size = (self.width * ss, self.height * ss)
        base = Image.fromarray(image).resize(size, Image.LANCZOS).convert("RGBA")
        rgb = lambda c: tuple(int(255 * x) for x in ManimColor(c).to_rgb())
        light, bright = rgb(GOLD_LIGHT), rgb(GOLD_BRIGHT)

        def px(q):
            return self.project(q)[0] * ss

        def pts(array):
            return [tuple(q) for q in array]

        def on_plane(i, j):
            return p + half * (np.multiply.outer(i, u) + np.multiply.outer(j, v))

        def layer():
            image = Image.new("RGBA", size, (0, 0, 0, 0))
            return image, ImageDraw.Draw(image)

        def stack(image, glow=0.0):
            if glow:
                base.alpha_composite(image.filter(ImageFilter.GaussianBlur(glow * ss)))
            base.alpha_composite(image)

        # ظل اللوح على السطح، وبعدين الزجاج: أنور عند نقطة التماس
        square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        sheet, draw = layer()
        draw.polygon(pts(px(np.array([on_plane(i, j) - 0.07 * n for i, j in square]))), fill=(0, 0, 0, 170))
        base.alpha_composite(sheet.filter(ImageFilter.GaussianBlur(9 * ss)))
        sheet, draw = layer()
        for k in np.linspace(1, 0.08, 22):
            draw.polygon(pts(px(np.array([on_plane(k * i, k * j) for i, j in square]))),
                         fill=(*light, int(30 + 75 * (1 - k) ** 1.5)))
        base.alpha_composite(sheet)
        grid, draw = layer()
        for t in np.linspace(-1, 1, 7)[1:-1]:
            for ends in (([t, t], [-1, 1]), ([-1, 1], [t, t])):
                draw.line(pts(px(on_plane(np.array(ends[0]), np.array(ends[1])))), fill=(*light, 75), width=ss)
        stack(grid)
        edge, draw = layer()
        outline = pts(px(np.array([on_plane(i, j) for i, j in square])))
        draw.line(outline + outline[:2], fill=(*bright, 235), width=3 * ss, joint="curve")
        stack(edge, glow=6)

        target = p + half * (0.73 * u + 0.73 * v)
        dashes, draw = layer()
        for foot in (p + half * 0.73 * u, p + half * 0.73 * v):
            for t in np.linspace(0, 1, 9)[::2]:
                draw.line(pts(px(np.array([target + (foot - target) * t, target + (foot - target) * (t + 0.11)]))),
                          fill=(*bright, 220), width=2 * ss)
        stack(dashes)

        normal_end = p + 1.25 * half * n
        dot, draw = layer()
        centre = px(p)
        draw.ellipse([*(centre - 9 * ss), *(centre + 9 * ss)], fill=(*bright, 255))
        stack(dot, glow=8)

        marks = {name: self.project(q)[0] for name, q in
                 (("v", target), ("n", normal_end), ("p", p),
                  ("e1", p + 0.85 * half * u), ("e2", p + 0.85 * half * v),
                  ("corner", on_plane(*max(square, key=lambda c: px(on_plane(*c))[1]))))}
        return np.array(base.convert("RGB").resize((self.width, self.height), Image.LANCZOS)), marks

    def light(self, p):
        """شدة نور النقطة على أي مكان في الفضاء."""
        d = np.linalg.norm(p - self.mass, axis=-1)
        return 1.0 / (1 + (d / 1.9) ** 2.3)

    # ---------------- الرسم ----------------
    _zbuffer = None

    def visibility(self, screen, far):
        """1 لو المكان ظاهر، وأخفت لو ورا السطح (السطح نص شفاف)."""
        if self._zbuffer is None:
            return np.ones(len(far))
        x = np.clip(screen[:, 0].astype(int), 0, self.width - 1)
        y = np.clip(screen[:, 1].astype(int), 0, self.height - 1)
        return np.where(far > self._zbuffer[y, x] + 0.22, 0.45, 1.0)

    def on_surface(self, r, a):
        """نقطة على السطح ومعاها محورين مماسين ليها."""
        e = 1e-4
        p = self.surface(np.array(r), np.array(a))
        u = self.surface(np.array(r + e), np.array(a)) - p
        v = self.surface(np.array(r), np.array(a + e)) - p
        return p, u / np.linalg.norm(u), v / np.linalg.norm(v)

    def paint_network(self, image, layers, ss=2):
        """
        شبكة عصبية مرسومة على السطح نفسه: الأسلاك منحنيات على البئر، والعقد دواير
        نايمة عليه (فبتبان بيضاوية بمنظور السطح). layers: أعمدة من (r, a).
        """
        base = Image.fromarray(image).resize((self.width * ss, self.height * ss), Image.LANCZOS).convert("RGBA")
        light, bright = [tuple(int(255 * c) for c in ManimColor(x).to_rgb()) for x in (GOLD_LIGHT, GOLD_BRIGHT)]
        wires = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(wires)
        for left, right in zip(layers, layers[1:]):
            for r1, a1 in left:
                for r2, a2 in right:
                    turn = (a2 - a1 + np.pi) % TAU - np.pi
                    t = np.linspace(0, 1, 40)
                    pts, far = self.project(self.surface(r1 + (r2 - r1) * t, a1 + turn * t))
                    for i in range(len(t) - 1):
                        draw.line([tuple(pts[i] * ss), tuple(pts[i + 1] * ss)], fill=(*light, 150),
                                  width=max(int(2.6 * ss * self.distance / far[i]), 1))
        base.alpha_composite(wires)
        nodes = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(nodes)
        angle = np.linspace(0, TAU, 48)[:, None]
        for layer in layers:
            for r, a in layer:
                p, u, v = self.on_surface(r, a)
                for radius, style in ((0.17, dict(fill=(*light, 50))),
                                      (0.115, dict(fill=(8, 6, 0, 255), outline=(*light, 255), width=3 * ss)),
                                      (0.053, dict(fill=(*bright, 255)))):
                    ring = p + radius * (np.cos(angle) * u + np.sin(angle) * v)
                    draw.polygon([tuple(q * ss) for q in self.project(ring)[0]], **style)
        base.alpha_composite(nodes)
        return np.array(base.convert("RGB").resize((self.width, self.height), Image.LANCZOS))

    def _surface_light(self):
        """نور النقطة وهو واقع على السطح نفسه."""
        r = np.linspace(0, 1, 150) ** 1.7 * 6.5
        a = np.linspace(0, TAU, 241)
        rr, aa = np.meshgrid(r, a, indexing="ij")
        pts = self.surface(rr, aa)
        screen, far = self.project(pts)
        mid = (pts[:-1, :-1] + pts[1:, 1:]) / 2
        du, dv = pts[1:, :-1] - pts[:-1, :-1], pts[:-1, 1:] - pts[:-1, :-1]
        normal = np.cross(du, dv)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True) + 1e-9
        to = self.mass - mid
        to /= np.linalg.norm(to, axis=-1, keepdims=True)
        value = self.light(mid) * (0.25 + 0.75 * np.abs((normal * to).sum(-1)))
        image = Image.new("F", (self.width, self.height), 0.0)
        draw = ImageDraw.Draw(image)
        quads = np.stack([screen[:-1, :-1], screen[1:, :-1], screen[1:, 1:], screen[:-1, 1:]], 2)
        depth = far[:-1, :-1]
        hidden = Image.new("F", (self.width, self.height), 1e6)
        cover = ImageDraw.Draw(hidden)
        for i in np.argsort(-depth.ravel()):
            u, v = np.unravel_index(i, depth.shape)
            corners = [tuple(q) for q in quads[u, v]]
            draw.polygon(corners, fill=float(value[u, v]))
            cover.polygon(corners, fill=float(far[u:u + 2, v:v + 2].mean()))
        self._zbuffer = np.asarray(hidden, float)
        return gaussian_filter(np.asarray(image, float), self.width / 420)

    def _lines(self, curves, widths, gains, ss=2):
        """منحنيات على السطح: سطوعها من قربها من النور ومن الكاميرا، وسمكها بالمنظور."""
        segments = []
        for pts, width, gain in zip(curves, widths, gains):
            screen, far = self.project(pts)
            mid = (pts[:-1] + pts[1:]) / 2
            r = np.hypot(mid[:, 0], mid[:, 2])
            near = self.distance / np.maximum((far[:-1] + far[1:]) / 2, 0.5)
            value = gain * (0.07 + 0.85 * self.light(mid)) * np.clip(near, 0.25, 1.5) ** 1.6
            value *= np.clip((self.radius - r) / (0.7 * self.radius), 0, 1) ** 1.3
            seen = self.visibility((screen[:-1] + screen[1:]) / 2, (far[:-1] + far[1:]) / 2)
            value = value * seen
            for j in range(len(pts) - 1):
                if value[j] > 0.015 and abs(screen[j, 0] - self.width / 2) < self.width:
                    w = width * np.clip(near[j], 0.45, 1.8) * self.width / 2560
                    segments.append((value[j], w, screen[j], screen[j + 1]))
        image = Image.new("L", (self.width * ss, self.height * ss), 0)
        draw = ImageDraw.Draw(image)
        for value, w, a, b in sorted(segments, key=lambda s: s[0]):
            draw.line([tuple(a * ss), tuple(b * ss)], fill=int(min(value, 1) * 255),
                      width=max(int(round(w * ss)), 1))
        return np.asarray(image.resize((self.width, self.height), Image.LANCZOS), float) / 255

    def grid(self, rings=None):
        rings = np.arange(0.36, self.radius, self.ring_step) if rings is None else rings
        a = np.linspace(0, TAU, 361)
        curves = [self.surface(np.full_like(a, r), a) for r in rings]
        r = np.linspace(0.22, self.radius, 220)
        curves += [self.surface(r, np.full_like(r, t)) for t in np.arange(self.spokes) * TAU / self.spokes]
        widths = [2.3] * len(rings) + [1.8] * self.spokes
        gains = [0.95] * len(rings) + [0.62] * self.spokes
        return self._lines(curves, widths, gains)

    def infall(self, count=150, seed=4):
        """غبار نور بيتسحب في دوامة ناحية المركز: ده اللي بيدي إحساس الحركة."""
        rng = np.random.default_rng(seed)
        curves, widths, gains = [], [], []
        for _ in range(count):
            r0, a0 = 0.35 + rng.random() ** 1.6 * 2.6, rng.random() * TAU
            r = np.linspace(r0, r0 * 0.9, 14)
            a = a0 + 1.5 * (1 / r - 1 / r0) + np.linspace(0, 0.09, 14)
            curves.append(self.surface(r, a) + np.array([0, 0.03, 0]))
            widths.append(1.0 + 1.4 * rng.random())
            gains.append(0.25 + 0.6 * rng.random())
        return self._lines(curves, widths, gains)

    def glow(self, power=1.0, size=1.0):
        """وهج النقطة: قلب أبيض وذيل طويل ناعم، زي عدسة حقيقية."""
        y, x = np.mgrid[0:self.height, 0:self.width].astype(float)
        (cx, cy), _ = self.project(self.mass)
        u = size * self.scale / 215 * self.width / 2560
        d = np.hypot(x - cx, y - cy) / u
        core = np.clip((31 - d) / 13, 0, 1) ** 1.5 * 2.6
        return power * (core + 1.05 * np.exp(-(d / 46) ** 1.6) + 0.36 / (1 + (d / 78) ** 2.2))


# ---------------- اللون ----------------
def ramp(intensity):
    """من الأسود للذهبي للعاجي، بألوان القناة."""
    stops = [0.0, 0.16, 0.36, 0.62, 0.95, 1.7]
    colors = np.array([(0, 0, 0)] + [ManimColor(c).to_rgb() for c in
                      (GOLD_MUTED, GOLD_DARK, GOLD, GOLD_LIGHT, GOLD_BRIGHT)], float)
    out = np.stack([np.interp(intensity, stops, colors[:, k]) for k in range(3)], -1)
    hot = np.clip((intensity - 1.7) / 1.0, 0, 1)[..., None]
    return out + (1 - out) * hot


def blur(layer, radius):
    image = Image.fromarray((np.clip(layer, 0, 1) * 255).astype(np.uint8))
    return np.asarray(image.filter(ImageFilter.GaussianBlur(radius)), float) / 255


def scene_light(well, rings=None, dust=True, glow_power=1.0, glow_size=1.0):
    """كل طبقات البئر متجمعة كشدة نور واحدة."""
    body = well._surface_light()          # الأول: منه بنعرف إيه اللي مستخبي ورا السطح
    lines = well.grid(rings)
    total = 0.42 * body + 0.9 * lines + 0.55 * blur(lines, well.width / 330)
    if dust:
        motes = well.infall()
        total += 0.8 * motes + 0.7 * blur(motes, well.width / 500)
    return total + well.glow(glow_power, glow_size)


# ---------------- الاسم المشدود ----------------
def font_path(name="DejaVu Serif:bold"):
    return subprocess.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True).stdout


def pulled_title(well, text="MACH · MATH", size=120, top=528, arc=900, pull=0.85, ss=2, emblem=None, turn=(), stretch=(), shift=()):
    """
    الاسم على قوس فوق النقطة، وقوة المد بتشده ناحيتها: قمة الحرف ثابتة وتتقري،
    وكل ما ننزل الحرف بيتمط أكتر ويميل ويضيق ناحية النقطة، وآخره بيسيل خيوط.
    بيرجع (قناع الحروف، قناع الخيوط) بقيم من 0 لـ 1.
    لو emblem متبعت، كل حرف M بيتبدل باللوجو، وبيرجع كمان (قناع اللوجو، أماكن نقطه).
    """
    k = well.width / 2560
    font = ImageFont.truetype(font_path(), int(size * k))
    box = font.getbbox(text)
    tw, th = box[2] - box[0], box[3] - box[1]
    flat = Image.new("L", (tw, th + 2), 0)
    ImageDraw.Draw(flat).text((-box[0], 1 - box[1]), text, font=font, fill=255)
    marks, spots, slots = Image.new("L", flat.size, 0), [], []
    if emblem:
        for i, letter in enumerate(text):
            if letter != "M":
                continue
            left = int(font.getlength(text[:i])) - box[0]
            right = left + int(font.getlength("M"))
            ImageDraw.Draw(flat).rectangle([left, 0, right - 1, th + 1], fill=0)
            shape, (px, py) = emblem(right - left, th + 2, len(spots))     # ترتيب الـ M في الاسم
            marks.paste(shape, (left, 0))
            slots.append((left, right))
            spots.append((left + px * (right - left), py * (th + 2)))
    marks = np.asarray(marks, float) / 255
    flat = np.maximum(np.asarray(flat, float) / 255, marks)

    (cx, cy), _ = well.project(well.mass)
    point = np.array([cx, cy])
    ox, oy = cx, (top + arc) * k
    cols = np.arange(0, tw + 1, 1.5)
    theta = (cols - tw / 2) / (arc * k)
    head = np.stack([ox + arc * k * np.sin(theta), oy - arc * k * np.cos(theta)], -1)   # قمة كل عمود
    down = np.stack([-np.sin(theta), np.cos(theta)], -1)
    toward = point - head
    toward /= np.linalg.norm(toward, axis=1, keepdims=True)

    rows = np.linspace(0, th + 1, 90)
    u = rows / th
    start = 0.45
    over = np.maximum(u - start, 0)
    near = np.exp(-((cols - tw / 2) / (0.36 * tw)) ** 2)          # الأقرب للنقطة بيتشد أكتر
    travel = (u[:, None] + pull * over[:, None] ** 2 * (1.9 + 1.3 * near[None, :])) * th
    lean = pull * np.clip(u / 1.0, 0, 1)[:, None, None] ** 1.6 * 0.62
    direction = down[None] * (1 - lean) + toward[None] * lean
    mesh = head[None] + travel[..., None] * direction              # (صفوف، أعمدة، xy)

    source_x = np.clip(((cols[:-1] + cols[1:]) / 2).astype(int), 0, tw - 1)
    source_y = np.clip(((rows[:-1] + rows[1:]) / 2).astype(int), 0, th + 1)
    fade = (1 - 0.6 * np.clip((u[:-1] - 0.6) / 0.5, 0, 1))[:, None]

    def bend(source):
        image = Image.new("L", (well.width * ss, well.height * ss), 0)
        draw = ImageDraw.Draw(image)
        ink = source[source_y][:, source_x] * fade
        for i, j in zip(*np.nonzero(ink > 0.02)):
            quad = mesh[i, j], mesh[i, j + 1], mesh[i + 1, j + 1], mesh[i + 1, j]
            draw.polygon([(float(p[0] * ss), float(p[1] * ss)) for p in quad], fill=int(ink[i, j] * 255))
        return np.asarray(image.resize((well.width, well.height), Image.LANCZOS), float) / 255

    letters = bend(flat)

    # خيوط من آخر كل حرف لحد النقطة: الحرف نفسه بيتسحب
    threads = Image.new("L", (well.width, well.height), 0)
    draw = ImageDraw.Draw(threads)
    rng = np.random.default_rng(11)
    solid = np.array([np.flatnonzero(flat[:, c] > 0.5).max() if (flat[:, c] > 0.5).any() else -1
                      for c in np.clip(cols.astype(int), 0, tw - 1)])
    foot = np.flatnonzero(solid > 0.82 * th)
    for j in rng.choice(foot, size=min(120, len(foot)), replace=False):
        begin = mesh[-3, j]
        elbow = begin + direction[-1, j] * 0.45 * np.linalg.norm(point - begin)
        t = np.linspace(0, rng.uniform(0.4, 1.0), 36)[:, None]
        path = (1 - t) ** 2 * begin + 2 * t * (1 - t) * elbow + t ** 2 * point
        strength = rng.uniform(80, 230)
        for i in range(len(path) - 1):
            draw.line([tuple(path[i]), tuple(path[i + 1])],
                      fill=int(strength * (1 - i / len(path)) ** 1.2), width=max(int(2 * k), 1))
    threads = blur(np.asarray(threads, float) / 255, 0.8 * k)
    if not emblem:
        return letters, threads

    # اللوجو مش بيتمط زي الحروف: بيتحط في نفس خانة الـ M (نفس المكان والطول والميل)
    # بتحويل أفيني متظبط على شبكة التشويه بتاعت الخانة دي
    placed = Image.new("L", (well.width, well.height), 0)
    places = []
    for index, ((left, right), (x, y)) in enumerate(zip(slots, spots)):
        inside = np.flatnonzero((cols >= left) & (cols <= right))
        gx, gy = np.meshgrid(cols[inside], rows)
        source = np.stack([gx.ravel(), gy.ravel(), np.ones(gx.size)], 1)
        target = mesh[:, inside].reshape(-1, 2)
        forward = np.linalg.lstsq(source, target, rcond=None)[0].T            # flat -> screen
        # لفة صغيرة حوالين مركز اللوجو (turn موجب = مع عقارب الساعة)
        angle = np.radians(turn[index] if index < len(turn) else 0.0)
        c, s = np.cos(angle), np.sin(angle)
        spin = np.array([[c, -s], [s, c]])
        middle = forward @ [(left + right) / 2, (th + 2) / 2, 1]
        forward = np.hstack([spin @ forward[:, :2], (spin @ (forward[:, 2] - middle) + middle)[:, None]])
        forward[:, 2] -= forward[:, 0] * 0.07 * (right - left)      # نفَس صغير قبل الحرف اللي بعده
        if index < len(shift):
            forward[:, 2] -= forward[:, 0] * shift[index] * (right - left)    # لشمال على نفس السطر
        longer = stretch[index] if index < len(stretch) else 1.0      # مط لتحت والقمة ثابتة
        forward[:, 1] *= longer
        forward[:, 2] += forward[:, 1] * (1 / longer - 1) * 1.0
        inverse = np.linalg.inv(np.vstack([forward, [0, 0, 1]]))
        only = np.zeros_like(marks)
        only[:, left:right] = marks[:, left:right]
        shape = Image.fromarray((only * 255).astype(np.uint8)).transform(
            placed.size, Image.AFFINE, tuple(inverse[:2].ravel()), Image.BICUBIC)
        placed = ImageChops.lighter(placed, shape)
        places.append(forward @ [x, y, 1])
    placed = np.asarray(placed, float) / 255
    return np.maximum(bend(flat - marks), placed), threads, placed, places