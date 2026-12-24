"""
common/mobjects/fabric3d.py
---------------------------
نسيج ثلاثي الأبعاد بأسلوب ScienceClic + نافذة بإطار ذهبي (زي الحلقة 4 مشهد 6).

- MachFabric3D : شبكة حجمية رفيعة ممتدة في العمق (nz=0 → مستوى واحد بس، للمشاهد اللي فيها إحداثيات).
                 خطوط مقسّمة على مستويات سطوع قليلة → خفيفة (مفيش Line3D ولا Cone).
                 بتتعاد الحسبة بس لما قيمة تتغير.
- FabricThread : خيط (متجه) ماشي على سطح النسيج، بيتحنى ويتمدد معاه.
- MachWindow   : نافذة بتتفتح من "حبة" صغيرة لإطار كامل؛ كل اللي بره الإطار بيتغطى بماسك أسود.

كل عناصر النافذة HUD (fixed-in-frame) — سجّلها بـ camera.add_fixed_in_frame_mobjects.
"""
from manim import *
import numpy as np

from channel.palette import GOLD_LIGHT, GOLD_BRIGHT, GOLD_MUTED, GOLD_DARK, COPPER_TERRA, IVORY_WHITE


# ----------------------------------------------------------------
def corners_to_cubics(P):
    """نقط زوايا (n×3) → نقط بيزييه مكعّبة ((n-1)*4 × 3) لخطوط مستقيمة."""
    a, c = P[:-1], P[1:]
    seg = np.empty((len(a) * 4, 3))
    seg[0::4] = a
    seg[1::4] = (2 * a + c) / 3
    seg[2::4] = (a + 2 * c) / 3
    seg[3::4] = c
    return seg


def segments_to_cubics(A, B):
    """مقاطع منفصلة A[i]→B[i] (n×3 لكل) → نقط بيزييه (n*4 × 3)."""
    seg = np.empty((len(A) * 4, 3))
    seg[0::4] = A
    seg[1::4] = (2 * A + B) / 3
    seg[2::4] = (A + 2 * B) / 3
    seg[3::4] = B
    return seg


# ----------------------------------------------------------------
class MachFabric3D(VGroup):
    """
    شبكة حجمية (lattice) ثلاثية الأبعاد: خطوط في 3 اتجاهات على أعماق مختلفة، متشوهة بمجال حوالين المركز.
    - بهتان حسب العمق (القريب ساطع والبعيد خافت) → إحساس بحجم وضباب.
    - المستوى z=0 هو "نسيج الخيوط": FabricThread و point(x, y) بيشتغلوا عليه.
    الحالة (ValueTrackers):
        fo    شفافية كلية      amp   تموج عضوي (0 = مستقيم)
        well  قوة الشد/الالتفاف ناحية المركز     phase  بتمشي لوحدها لما amp > 0
    لازم تربطها بالكاميرا: fab.bind_camera(scene.camera) عشان البهتان بالعمق.
    """

    def __init__(self, nx=6, ny=4, nz=2, pitch=1.2, step=0.4, samples=36, bands=12, nodes=False, focus=0.5, spread=0.28,
                 edge_w=6.6, edge_pow=2.2, center_dip=0.3, center_sigma=1.8, dash=None, dash_below=0.45,
                 color=GOLD_LIGHT, minor_color=IVORY_WHITE, width=1.0, speed=0.8, half=False, zs=None, dense=None, **kw):
        super().__init__(**kw)
        self.pitch, self.step = pitch, step          # step = وحدة إحداثيات المشهد (للخيوط)، pitch = تباعد الشبكة
        self.nx, self.ny, self.nz = nx, ny, nz
        self.hw, self.hh = nx * pitch, ny * pitch
        self.samples, self.nb, self.speed = samples, bands, speed
        self.show_nodes = nodes
        self.edge_w, self.edge_pow = edge_w, edge_pow          # خفوت جانبي: يمين/شمال الشاشة
        self.center_dip, self.center_sigma = center_dip, center_sigma   # تخفيف بسيط في منطقة المركز
        self.dash = dash                                        # (on, off) بعدد مقاطع، أو None لخطوط متصلة (الافتراضي)
        self.dash_below = dash_below                            # التقطيع بس للخطوط الخافتة (أقل من هذا السطوع) → الأطراف والبعيد منقّط والمركز متصل
        self.focus, self.spread = focus, spread     # مستوى "التركيز": أوضح خطوط عند focus (0=الأبعد .. 1=الأقرب)
        self.grid_color, self.minor_color, self.stroke_w = color, minor_color, width
        self.fo = ValueTracker(0.0)
        self.edge_k = ValueTracker(1.0)    # >1 يشدّ الخفوت على الأطراف (جانبي ورأسي)
        self.amp = ValueTracker(0.0)
        self.well = ValueTracker(0.0)
        self.phase = ValueTracker(0.0)
        self.cam = None
        self._q = None
        self._key = None
        self._tint_mobs = {}

        gx = np.arange(-nx, nx + 1) * pitch
        gy = np.arange(-ny, ny + 1) * pitch
        gz = (np.array(zs, float) * pitch) if zs is not None else np.arange(-nz, nz + 1) * pitch
        self._box8 = np.array(
            [[x, y, z] for x in (-self.hw, self.hw) for y in (-self.hh, self.hh) for z in (float(gz.min()), float(gz.max()))],
            dtype=float,
        )
        S, Sz = samples, max(10, samples // 3)
        tx = np.linspace(-self.hw, self.hw, S)
        ty = np.linspace(-self.hh, self.hh, S)
        txd, tyd = tx, ty
        if dense is not None:        # (cx, cy, radius, step): عيّنات كتير حوالين منطقة هتتلوى (دوامة) عشان الخطوط تنحني بنعومة
            cx_, cy_, rr_, st_ = dense                     # (الخطوط القريبة من المنطقة + الطبقتين العلويتين بس)
            txd = np.unique(np.concatenate([tx, np.arange(max(-self.hw, cx_ - rr_), min(self.hw, cx_ + rr_), st_)]))
            tyd = np.unique(np.concatenate([ty, np.arange(max(-self.hh, cy_ - rr_), min(self.hh, cy_ + rr_), st_)]))
        tz = np.linspace(float(gz.min()), float(gz.max()), Sz)
        lines, tags = [], []
        for z in gz:
            for y in gy:
                t_ = txd if (dense is not None and z >= -1.5 * pitch - 1e-9 and abs(y - dense[1]) <= dense[2]) else tx
                ln = np.stack([t_, np.full(len(t_), y), np.full(len(t_), z)], -1)
                lines.append(ln)
                tags.append(0)
            for x in gx:
                t_ = tyd if (dense is not None and z >= -1.5 * pitch - 1e-9 and abs(x - dense[0]) <= dense[2]) else ty
                ln = np.stack([np.full(len(t_), x), t_, np.full(len(t_), z)], -1)
                lines.append(ln)
                tags.append(0)
            if half:       # خطوط نص-خطوة (بتتولد وقت المط): 1 = x ثابت ، 2 = y ثابت
                for xh in (np.arange(-nx, nx) + 0.5) * pitch:
                    lines.append(np.stack([np.full(len(ty), xh), ty, np.full(len(ty), z)], -1))
                    tags.append(1)
                for yh in (np.arange(-ny, ny) + 0.5) * pitch:
                    lines.append(np.stack([tx, np.full(len(tx), yh), np.full(len(tx), z)], -1))
                    tags.append(2)
        for i, x in enumerate(gx):
            for j, y in enumerate(gy):
                if nz > 0 and (i + j) % 2 == 0:
                    lines.append(np.stack([np.full(Sz, x), np.full(Sz, y), tz], -1))
                    tags.append(3)
        self._lines = lines
        self._cuts = np.cumsum([len(l) for l in lines])[:-1]
        self._all = np.concatenate(lines)
        lens = [len(l) for l in lines]
        self._ptag = np.repeat(np.array(tags), lens)
        self._lid = np.repeat(np.arange(len(lines)), lens)
        self._li = np.concatenate([np.arange(n) for n in lens])
        valid = self._lid[:-1] == self._lid[1:]
        self._seg_valid = valid
        self._dash_on = ((self._li[:-1] % (dash[0] + dash[1])) < dash[0]) if dash else np.ones(len(valid), bool)
        nodes = [(x, y, z) for ix, x in enumerate(gx) for iy, y in enumerate(gy)
                 for iz, z in enumerate(gz) if (ix + iy + iz) % 2 == 0]
        self._nodes = np.array(nodes)

        self.band_mobs = [VMobject() for _ in range(bands)]
        self.nodes_mob = VMobject()
        self.add(*self.band_mobs, self.nodes_mob)
        try:
            for vm in [self.nodes_mob, *self.band_mobs]:
                vm.set_cap_style(CapStyleType.ROUND)
        except Exception:
            pass
        self._rebuild()
        self.add_updater(lambda m, dt: m._tick(dt))

    def bind_camera(self, cam):
        self.cam = cam
        self._rebuild()
        return self

    # ---------- مجال التشوه ----------
    def warp3(self, x, y, z):
        x, y, z = (np.asarray(v, dtype=float) for v in (x, y, z))
        w, a, ph = self.well.get_value(), self.amp.get_value(), self.phase.get_value()
        g = np.exp(-(x ** 2 + y ** 2 + (1.3 * z) ** 2) / (2 * 2.6 ** 2))
        th = 0.55 * w * g                       # التفاف حوالين المحور z
        s = 1.0 - 0.5 * w * g                   # شد ناحية المركز
        X = s * (x * np.cos(th) - y * np.sin(th))
        Y = s * (x * np.sin(th) + y * np.cos(th))
        Z = s * z
        X = X + 0.30 * a * np.sin(0.8 * y + 1.1 * z + ph)
        Y = Y + 0.30 * a * np.sin(0.7 * x + 0.9 * z - 0.8 * ph)
        Z = Z + 0.55 * a * np.sin(0.9 * x + ph) * np.cos(0.7 * y + 0.7 * ph) \
              + 0.30 * a * np.sin(1.4 * x - 0.7 * ph + 1.0) * np.sin(1.2 * y + 0.4 * ph)
        return np.stack([X, Y, Z], axis=-1)

    def point(self, x, y, lift=0.0):
        """النقطة (x, y) على مستوى الخيوط (z=0) بعد التشوه. تقبل أرقام أو مصفوفات."""
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        P = self.warp3(x, y, np.zeros_like(x + y))
        P = np.array(P)
        P[..., 2] = P[..., 2] + lift
        return P

    def make_line(self, a, b, n=60, lift=0.02):
        """خط ماشي على مستوى الخيوط من (x,y)=a إلى b (لقطة ثابتة من الحالة الحالية)."""
        t = np.linspace(0, 1, n)
        vm = VMobject()
        vm.set_points_as_corners(self.point(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), lift))
        vm.set_fill(opacity=0)
        vm.set_stroke(self.grid_color, self.stroke_w, 1.0)
        return vm

    # ---------- hooks للأصناف المشتقة ----------
    _tint_K = 6

    def _tint_mob(self, j, k):
        key = (j, k)
        tm = self._tint_mobs.get(key)
        if tm is None:
            tm = VMobject()
            try:
                tm.set_cap_style(CapStyleType.ROUND)
            except Exception:
                pass
            self._tint_mobs[key] = tm
            self.add(tm)
        return tm

    def tint_levels(self, P):
        """تلوين تدريجي لمقاطع الخطوط: (levels[len(P)-1] من 0 لـ K ، ألوان[K+1] ، مضاعف سُمك[K+1] ، مضاعف شفافية[K+1]) أو None."""
        return None

    def weight(self, P):
        """وزن سطوع إضافي لكل نقطة (مصفوفة بطول P) أو None."""
        return None

    def seg_mask(self, P):
        """قناع مقاطع محتفظ بيها (طول len(P)-1) أو None."""
        return None

    # ---------- إعادة البناء ----------
    def _make_key(self):
        a = self.amp.get_value()
        cam = ()
        if self.cam is not None:
            cam = (round(self.cam.get_phi(), 4), round(self.cam.get_theta(), 4))
        return (round(self.edge_k.get_value(), 3), round(self.fo.get_value(), 4), round(a, 4), round(self.well.get_value(), 4),
                round(self.phase.get_value(), 3) if a > 1e-4 else 0.0, cam)

    def _tick(self, dt):
        if self.amp.get_value() > 1e-4:
            self.phase.increment_value(dt * self.speed)
        if self._make_key() != self._key:
            self._rebuild()

    def _project(self, P):
        """(depth, screen_x) لكل نقطة. من غير كاميرا: عمق صفر ومنتصف الشاشة."""
        if self.cam is None:
            return np.zeros(len(P)), np.zeros(len(P))
        q = self.cam.project_points(P)
        self._q = q
        return q[:, 2], q[:, 0]

    def _rebuild(self):
        self._key = self._make_key()
        nb, fo, w = self.nb, self.fo.get_value(), self.stroke_w
        P = self.warp3(self._all[:, 0], self._all[:, 1], self._all[:, 2])
        d, sx = self._project(P)
        if self.cam is None:
            lo, hi = 0.0, 0.0
        else:
            qb = self.cam.project_points(self._box8)
            lo, hi = float(qb[:, 2].min()), float(qb[:, 2].max())
        t = (d - lo) / max(hi - lo, 1e-6)
        bell = np.exp(-((t - self.focus) / self.spread) ** 2)                  # خافت بعيدًا ← واضح في النص ← خافت قريبًا
        u = np.clip(np.abs(sx) * self.edge_k.get_value() / self.edge_w, 0.0, 1.0)
        edge = 1.0 - u ** self.edge_pow                                       # خافت ناحية اليمين والشمال
        centre = 1.0 - self.center_dip * np.exp(-(sx / self.center_sigma) ** 2)   # تخفيف بسيط في المركز
        v = bell * edge * centre
        wt = self.weight(P)
        if wt is not None:
            v = v * wt
        vs = 0.5 * (v[:-1] + v[1:])
        lev = np.minimum((np.clip(vs, 0, 1) ** 0.6 * nb).astype(int), nb - 1)   # gamma: يرفع الخطوط المتوسطة شوية
        A, B = P[:-1], P[1:]
        keep = self._seg_valid & (self._dash_on | (np.clip(vs, 0, 1) >= self.dash_below))
        keep = keep & (vs > 1e-3)                                    # الخطوط الشفافة تمامًا مالهاش لازمة
        sm = self.seg_mask(P)
        if sm is not None:
            keep = keep & sm
        tn = self.tint_levels(P)          # None أو (مستوى تلوين لكل مقطع، ألوان، مضاعف سُمك، مضاعف شفافية)
        tl = tn[0] if tn is not None else None
        for k, vm in enumerate(self.band_mobs):
            m = keep & (lev == k)
            m0 = m & (tl == 0) if tl is not None else m
            if m0.any():
                vm.set_points(segments_to_cubics(A[m0], B[m0]))
            else:
                vm.clear_points()
            tk = (k + 0.5) / nb
            vm.set_fill(opacity=0)
            vm.set_stroke(self.minor_color, w * (0.5 + 0.9 * tk), fo * (0.03 + 0.70 * tk))
            if tl is not None or self._tint_mobs:
                for j in range(1, self._tint_K + 1):
                    tm = self._tint_mob(j, k)
                    mj = (m & (tl == j)) if tl is not None else None
                    if mj is not None and mj.any():
                        tm.set_points(segments_to_cubics(A[mj], B[mj]))
                        tm.set_fill(opacity=0)
                        tm.set_stroke(tn[1][j], w * (0.5 + 0.9 * tk) * tn[2][j], min(1.0, fo * (0.03 + 0.70 * tk) * tn[3][j]))
                    else:
                        tm.clear_points()

        if self.show_nodes:
            N = self.warp3(self._nodes[:, 0], self._nodes[:, 1], self._nodes[:, 2])
            self.nodes_mob.set_points(segments_to_cubics(N, N + np.array([0.02, 0.0, 0.0])))
            self.nodes_mob.set_fill(opacity=0)
            self.nodes_mob.set_stroke(GOLD_BRIGHT, 4.5, fo * 0.6)
        else:
            self.nodes_mob.clear_points()


# ----------------------------------------------------------------
class FabricThread(VGroup):
    """
    خيط = متجه ماشي على سطح النسيج: من start باتجاه direction وطوله = tracker * |direction|.
    بيتحنى ويتمدد مع تموج النسيج. غيّر cbox[0] لتغيير اللون لحظيًا.
    فعّله بـ add_updater(lambda m: m.update_geometry()) بعد ما يظهر، وامسح الـ updaters قبل FadeOut.
    """

    def __init__(self, fabric, start, direction, tracker, color=COPPER_TERRA,
                 width=3.4, tip_len=0.30, tip_w=0.21, n=28, lift=0.0, **kw):
        super().__init__(**kw)
        self.fabric, self.tracker = fabric, tracker
        self.x0, self.y0 = float(start[0]), float(start[1])
        self.dx, self.dy = float(direction[0]), float(direction[1])
        self.cbox = [color]
        self.stroke_w, self.tip_len, self.tip_w = width, tip_len, tip_w
        self.n, self.lift = n, lift
        self.halo, self.line, self.tip, self.pivot = VMobject(), VMobject(), VMobject(), Dot(radius=0.065)
        self.add(self.halo, self.line, self.tip, self.pivot)
        self.update_geometry()

    def update_geometry(self):
        col = self.cbox[0]
        s = self.tracker.get_value()
        t = np.linspace(0, 1, self.n) * s
        P = self.fabric.point(self.x0 + t * self.dx, self.y0 + t * self.dy, self.lift)
        total = float(np.linalg.norm(P[-1] - P[0]))

        tang = P[-1] - P[-3]
        nt = np.linalg.norm(tang)
        tang = tang / nt if nt > 1e-9 else np.array([1.0, 0.0, 0.0])
        L = min(self.tip_len, 0.7 * max(total, 1e-6))
        side = np.cross(tang, np.array([0.0, 0.0, 1.0]))
        ns = np.linalg.norm(side)
        side = side / ns if ns > 1e-6 else np.array([0.0, 1.0, 0.0])
        base = P[-1] - L * tang
        hw = 0.5 * self.tip_w * min(1.0, L / self.tip_len)

        self.halo.set_points_as_corners(P)
        self.halo.set_stroke(col, self.stroke_w * 3.2, 0.16)
        self.halo.set_fill(opacity=0)
        self.line.set_points_as_corners(P)
        self.line.set_stroke(col, self.stroke_w, 1.0)
        self.line.set_fill(opacity=0)
        self.tip.set_points_as_corners([P[-1], base + hw * side, base - hw * side, P[-1]])
        self.tip.set_fill(col, 1.0)
        self.tip.set_stroke(col, 1.0, 1.0)
        self.pivot.move_to(P[0])
        self.pivot.set_fill(col, 1.0)
        self.pivot.set_stroke(width=0)
        return self


# ----------------------------------------------------------------
class MachWindow(VGroup):
    """
    نافذة بتتفتح: k=0 حبة صغيرة (pill) → k=1 إطار كامل تقريبًا ملء الشاشة.
    بتحتوي ماسك أسود يخفي أي حاجة بره الإطار، فالعالم ثلاثي الأبعاد بيظهر "من النافذة" بس.
    ترتيب الرسم: ضيفها بعد النسيج وقبل أي نص HUD.
    """

    FULL_W, FULL_H = 13.7, 7.62
    PILL_W, PILL_H = 2.4, 1.4

    def __init__(self, center=(0.0, 0.0, 0.0), color=GOLD_LIGHT, **kw):
        super().__init__(**kw)
        self.k = ValueTracker(0.0)
        self.c = np.array([center[0], center[1], 0.0])
        self.mask = VMobject()
        self.halo = VMobject()
        self.border = VMobject()
        self.mask.set_fill("#000000", 1.0)
        self.mask.set_stroke(width=0)
        self.halo.set_fill(opacity=0)
        self.halo.set_stroke(GOLD_DARK, 1.6, 0.7)
        self.border.set_fill(opacity=0)
        self.border.set_stroke(color, 4.5, 1.0)
        self.add(self.mask, self.halo, self.border)
        self._kk = None
        self._update()
        self.add_updater(lambda m: m._update())

    def _update(self):
        k = float(np.clip(self.k.get_value(), 0.0, 1.0))
        if k == self._kk:
            return
        self._kk = k
        w = self.PILL_W + (self.FULL_W - self.PILL_W) * k
        h = self.PILL_H + (self.FULL_H - self.PILL_H) * k
        r = min(0.7 + (0.5 - 0.7) * k, h / 2)
        outer = RoundedRectangle(corner_radius=r, width=w, height=h).move_to(self.c)
        ring = RoundedRectangle(corner_radius=r + 0.14, width=w + 0.28, height=h + 0.28).move_to(self.c)
        hole = RoundedRectangle(corner_radius=r, width=w, height=h).move_to(self.c)
        hole.reverse_points()
        big = Rectangle(width=34, height=20).move_to(self.c)
        self.mask.clear_points()
        self.mask.append_points(big.points)
        self.mask.append_points(hole.points)
        self.border.set_points(outer.points)
        self.halo.set_points(ring.points)


def make_window(**kw):
    return MachWindow(**kw)


# ----------------------------------------------------------------
class LoweredFabric3D(MachFabric3D):
    """
    النسيج المنخفض: السطح (z=0) واضح والطبقات اللي تحته بتخفت بسرعة مع العمق ،
    وبيخفت كمان لفوق ولتحت على الشاشة وعلى الجانبين. (استخدم zs=[-3,-2,-1,0] مع nz=3)
    """

    def __init__(self, depth_k=3.6, vert_h=4.3, vert_pow=1.8, thin_spokes=True, **kw):
        self.depth_k, self.vert_h, self.vert_pow, self.thin_spokes = depth_k, vert_h, vert_pow, thin_spokes
        self._spk = None
        super().__init__(**kw)

    def weight(self, P):
        z = self._all[:, 2]
        zm = max(-float(z.min()), 1e-6)
        w = np.exp(-self.depth_k * np.clip(-z / zm, 0.0, 1.0))
        if self._q is not None:
            w = w * np.clip(1.0 - (np.abs(self._q[:, 1]) * self.edge_k.get_value() / self.vert_h) ** self.vert_pow, 0.0, 1.0)
        return w

    def seg_mask(self, P):
        if not self.thin_spokes:
            return None
        if self._spk is None:
            ix = np.round(self._all[:, 0] / self.pitch).astype(int) + self.nx
            iy = np.round(self._all[:, 1] / self.pitch).astype(int) + self.ny
            self._spk = (self._ptag != 3) | ((ix % 2 == 0) & (iy % 2 == 0))
        return self._spk[:-1] & self._spk[1:]


# ----------------------------------------------------------------
# نسيج متحرك (الحلقة 6 — مشاهد 7 و8): انبثاق/اندماج خطوط الشبكة على المحور الأفقي (تأثير التيليسكوب) + دوامة
#   lat : طور الانبثاق (عدد صحيح عند السكون ← المسافات بين الخطوط متساوية)
#   zm  : مط الخيوط المربوطة بالنسيج
#   sw  : زاوية الدوامة
# ----------------------------------------------------------------

class _NoZoom:
    """واجهة بتدّي نقط النسيج من غير zoom (الخيط الشبح بيفضل بطول v الأصلي كمرجع)."""

    def __init__(self, fab):
        self._f = fab

    def point(self, x, y, lift=0.0):
        return self._f.point_nz(x, y, lift)


def _smooth01_v(x):
    x = np.clip(np.asarray(x, dtype=float), 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _smooth01(x):
    x = float(np.clip(x, 0.0, 1.0))
    return x * x * (3 - 2 * x)


class SwirlFabric(LoweredFabric3D):
    """
    نسيج بيدعم حالتين تشوه:
      zm : (على محور x بس، اتجاه v) مط/انكماش بتأثير "التيليسكوب" (الانبثاق) حوالين نقطة بداية v:
           الخطوط بتتباعد وخطوط جديدة بتنبثق في نص المسافات (أو بتندمج وقت الانكماش) —
           يعني الخطوط تفضل مستقيمة ومتوازية ومتعامدة والمسافة بينها ثابتة (نفس الكثافة) في كل لحظة نهاية الدورة.
           الخيوط (v) بتتحرك بالمط الكامل zm (طولها = zm خلية) والمسطرة ثابتة.
      sw : دوامة حقيقية حوالين نفس النقطة (خطوط الشبكة وv اللي ماشي عليها بيلتفوا).
    """

    def __init__(self, center=(0.0, 0.0), sigma=2.2, **kw):
        self.sw = ValueTracker(0.0)
        self.zm = ValueTracker(1.0)
        self.slack = ValueTracker(0.0)   # ارتخاء (تجاعيد + لون دافي) في منطقة معرّفة بـ set_zone
        self.taut = ValueTracker(0.0)    # تصلّب (خطوط أسمك وألمع بلون فولاذي) في نفس المنطقة
        self.unf = ValueTracker(-99.0)   # x (إحداثي عالم) اللي قبله التجاعيد اتفردت (بيتبع طرف الخيط)
        self._zone = None
        self.lat = ValueTracker(0.0)     # طور انبثاق الشبكة (عدد الدورات الكاملة) — بيقف دايمًا عند عدد صحيح فالمسافات تتساوى
        self._nz = False
        self._lat = False
        self._fvec = None
        self.swc = np.array(center, dtype=float)
        self.sws = float(sigma)
        kw.setdefault("half", True)
        super().__init__(**kw)
        # نفس مدى التطبيع اللي كان في الشبكة الأصلية
        self._core = (np.abs(self._all[:, 0]) <= self.nx * self.pitch + 1e-6) & (np.abs(self._all[:, 1]) <= self.ny * self.pitch + 1e-6)
        self._rebuild()

    def _make_key(self):
        return super()._make_key() + (round(float(self.sw.get_value()), 3), round(float(self.zm.get_value()), 4),
                                      round(float(self.lat.get_value()), 4), round(float(self.slack.get_value()), 3),
                                      round(float(self.taut.get_value()), 3), round(float(self.unf.get_value()), 2))

    # ---------- منطقة مرونة مختلفة جوه النسيج ----------
    def set_zone(self, x0, x1, yc, yh, loose_col, taut_col, ramp=1.0):
        """منطقة x∈[x0,x1] وحوالين y=yc (نص ارتفاع yh + تدرج yh) — اللون بيتدرج من العادي للمنطقة عند الحدود."""
        self._zone = (float(x0), float(x1), float(yc), float(yh), float(ramp), loose_col, taut_col)
        self._rebuild()

    def _zone_prof(self, x, y):
        x0, x1, yc, yh, rp = self._zone[:5]
        px = _smooth01_v((x - x0) / rp) * (1.0 - _smooth01_v((x - (x1 - rp)) / rp))
        py = 1.0 - _smooth01_v((np.abs(y - yc) - yh) / max(yh, 1e-6))
        return px * py

    def tint_levels(self, P):
        if self._zone is None:
            return None
        sl, ta = float(self.slack.get_value()), float(self.taut.get_value())
        tot = sl + ta
        if tot < 1e-3:
            return None
        K = self._tint_K
        amt = self._zone_prof(0.5 * (P[:-1, 0] + P[1:, 0]), 0.5 * (P[:-1, 1] + P[1:, 1])) * min(1.0, tot)
        lv = np.rint(amt * K).astype(int)
        share = ta / tot
        zc = interpolate_color(ManimColor(self._zone[5]), ManimColor(self._zone[6]), share)
        base = ManimColor(self.minor_color)
        cols = [base] + [interpolate_color(base, zc, j / K) for j in range(1, K + 1)]
        wm = [1.0] + [1.0 + (0.9 * share + 0.15 * (1 - share)) * j / K for j in range(1, K + 1)]
        om = [1.0] + [1.0 + (0.9 * share + 0.25 * (1 - share)) * j / K for j in range(1, K + 1)]
        return lv, cols, wm, om

    def _zoom_f(self):
        """معامل المط جوه الدورة الواحدة [1, 2): بعد كل ضعف الشبكة بتتطابق مع نفسها (انبثاق كامل)."""
        ph = float(self.lat.get_value())
        return 2.0 ** (ph - np.floor(ph + 1e-9))

    def point_nz(self, x, y, lift=0.0):
        self._nz = True
        try:
            return self.point(x, y, lift)
        finally:
            self._nz = False

    def _rebuild(self):
        if not hasattr(self, "_base_all"):
            self._base_all = self._all.copy()
            self._t1 = self._ptag == 1
            self._t2 = self._ptag == 2
        f = self._zoom_f()
        e = _smooth01(f - 1.0)
        A = self._base_all.copy()
        A[self._t1, 0] -= 0.5 * (1 - e) * self.pitch      # الخطوط الجديدة بتطلع من جارتها وبتظهر تدريجيًا
        self._all = A
        ew = np.ones(len(A))
        ew[self._t1] = e
        ew[self._t2] = 0.0                      # المحور الرأسي ثابت: مفيش خطوط أفقية جديدة
        # الأعمدة الرأسية بين الطبقات (spokes) مواقعها مش بتتكرر مع دورة الانبثاق ← بتختفي وقت المط/الانكماش
        # وبترجع لما الشبكة تستقر (zm = 1) ، فالعمق كله يتحرك مع السطح من غير ما حاجة تفضل ثابتة
        ph_ = float(self.lat.get_value())
        zlog = max(abs(float(np.log2(max(float(self.zm.get_value()), 1e-3)))), abs(ph_ - round(ph_)))
        ew[self._ptag == 3] = 1.0 - _smooth01(zlog * 60.0)      # بتختفي من أول لحظة حركة مع باقي الشبكة
        self._ew = ew
        self._fvec = np.where(self._ptag == 3, 1.0, f)
        self._lat = True
        try:
            super()._rebuild()
        finally:
            self._lat = False

    def weight(self, P):
        w = super().weight(P)
        ew = getattr(self, "_ew", None)
        if ew is None:
            return w
        return ew if w is None else w * ew

    def warp3(self, x, y, z):
        P = np.array(super().warp3(x, y, z))
        if not self._nz:
            if self._lat and self._fvec is not None and P.ndim == 2 and P.shape[0] == len(self._fvec):
                fz = self._fvec
            else:
                fz = float(self.zm.get_value())
            P[..., 0] = self.swc[0] + (P[..., 0] - self.swc[0]) * fz
        sl = float(self.slack.get_value())
        if sl > 1e-3 and self._zone is not None and not self._nz:
            # تجاعيد: الخطوط بتتقوّس بين العقد (العقد نفسها ثابتة) ← sin بيتصفّر عند كل خط شبكة
            pf = self._zone_prof(P[..., 0], P[..., 1])
            fl = 1.0 - _smooth01_v((float(self.unf.get_value()) - P[..., 0]) / 0.8 + 0.5)    # اللي ورا طرف الخيط اتفرد
            am = sl * pf * fl
            px_, py_ = P[..., 0].copy(), P[..., 1].copy()
            sx_ = np.sin(np.pi * px_ / self.pitch)
            sy_ = np.sin(np.pi * py_ / self.pitch)
            P[..., 1] = P[..., 1] + 0.20 * self.pitch * am * sx_
            P[..., 0] = P[..., 0] + 0.14 * self.pitch * am * sy_
            P[..., 2] = P[..., 2] + 0.30 * self.pitch * am * sx_ * sy_
        a = float(self.sw.get_value())
        if abs(a) < 1e-6:
            return P
        dx, dy = P[..., 0] - self.swc[0], P[..., 1] - self.swc[1]
        r2 = dx * dx + dy * dy
        layer = np.exp(-0.25 * np.clip(-P[..., 2] / self.pitch, 0.0, 6.0))
        th = a * np.exp(-r2 / (2.0 * self.sws ** 2)) * layer
        c, s_ = np.cos(th), np.sin(th)
        P[..., 0] = self.swc[0] + dx * c - dy * s_
        P[..., 1] = self.swc[1] + dx * s_ + dy * c
        return P