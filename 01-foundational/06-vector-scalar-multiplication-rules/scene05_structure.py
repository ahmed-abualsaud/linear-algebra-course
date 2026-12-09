import os

from manim import *
import numpy as np

from channel.palette import (
    GOLD_LIGHT,
    GOLD_BRIGHT,
    GOLD_MUTED,
    COPPER_TERRA,
    IVORY_WHITE,
    STONE_AXIS,
    TEAL,
)
from common.mobjects.fabric3d import MachFabric3D, make_window, segments_to_cubics
from episode_06_common import (
    ERR_RED,
    _ar, _tex, _boxed, _chip, _fit, _Cap, _wait_until,
    _hud, _scr, ConditionsSidebar, play_chapter_title,
    mt, _card, check_icon, warn_icon, lock_icon,
)

# الحلقة 06 — المشهد 5: الاستقلال عن البنية   [c(w+u) = cw + cu]
#   نسيج حجمي واحد (طبقات متراصة) في المشهد كله:
#   1) مسطح: المط (تحويل خطي) بيخلّي الخطوط مستقيمة ومتوازية
#   2) بيتلوّى تدريجيًا لكرة من قشور متداخلة (برّه خافت ومتقارب ← المركز أوضح)
#      المط على الكرة مستحيل ← النسيج بيتشق شق واضح بأطراف خيوط مقطوعة
#   3) ليه؟ u (عرضي) + w (رأسي) = v (قطري) ، ونقطة النهاية s ، مط v ← f1 ، مط u و w ← f2 ، f1 ≠ f2
#   4) نرجع للمسطح: f1 = f2
#   5) الصيغة والاسم، ثم مركبات المتجه
#   FAST=1  → معاينة سريعة

FAST = bool(os.environ.get("FAST"))

THETA = -90 * DEGREES
PHI_FLAT = 30 * DEGREES
PHI_SPH = 66 * DEGREES

# --- هندسة النسيج: مستوى x∈±7.0 ، y∈±4.54  ↔  كرة (lon = x/RX ، lat = y/RY) ---
NX, NY, NZ = 13, 8, 3
NXE, NYE = 27, 16               # مجال الشبكة الممتد: يفضل مغطي الشاشة وقت الانكماش (نفس زوجية NX و NY)
PITCH = 0.55
RX = NX * PITCH / np.pi
RY = NY * PITCH / (np.pi / 2)
RS = 2.0                    # نصف قطر القشرة z=0 (قشرة الخيوط)
KS = 0.45                   # سمك القشور: r = RS + KS*z  (z<=0 → قشور لجوّه بس)
OFF = -1.75                 # الكرة بتتزاح ناحية الشمال عشان نسيب المساحة اليمين للشروحات
CC = np.array([OFF, 0.0, 0.0])
ZMAX = NZ * PITCH
GAP = 0.5                   # أقصى اتساع للشق (شق صغير مش انقسام)
PSI0 = 0.42                 # نص طول الشق (زاوية) حوالين وش الكرة
STRETCH = 1.0               # معامل المط عند pull=1  (×2)

# --- مسارات: كلها على خطوط الشبكة (مضاعفات PITCH) ---
P0 = np.array([-3.0, -1.0]) * PITCH
U0 = np.array([4.0, 0.0]) * PITCH
W_LEN = 3.0 * PITCH

UCOL = GOLD_LIGHT
WCOL = PURE_RED
VCOL = COPPER_TERRA
CCOL = TEAL
SCOL = GOLD_BRIGHT
F1COL = COPPER_TERRA
F2COL = "#F4EBD0"
E1COL = "#6FA8FF"
E2COL = "#E58BBF"
RIFT_COL = "#FF6A45"

T = {
    "open": 4.0,            # فتح النافذة بعد عنوان المشهد (4.0s)
    "cond_desc": 13.0,      # "فتاني شرط هو اللي بيضمن إن الطريقة اللي متخيط بيها..."
    "flat_intro": 24.8,     # "يعني تخيل إن خيوط النسيج دي... قطعة قماش مفرودة ومسطحة"
    "flat_elastic": 37.2,   # "والخيوط... مصنوعة من خامة مطاطية نقدر نمددها أو نضغطها"
    "flat_try": 46.8,       # "فجرب تاخد أي جزء من النسيج المسطح ده وتمطه أو تضغطه"
    "flat_check": 54.0,     # "وشوف هل الخيوط... هتتمدد بسلاسة ولا هيحصل تشوهات"
    "flat_diag1": 67.6,     # "لو بصيت على الرسمة... كل ما أشد النسيج المسطح"
    "flat_diag2": 75.2,     # "الخيوط نفسها بتتمط معايا عادي وهي متماسكة"
    "flat_pass": 85.2,      # "في الحالة دي النسيج مش بيخالف الشرط..."
    "sph_morph": 100.2,     # "تخيل بقى نفس الخيوط المطاطية دي... كرة مطاطية أو بالونة منفوخة"
    "sph_try": 114.0,       # "فجرب تعيد نفس التجربة تاني، وتاخد أي جزء من النسيج الكروي"
    "sph_ask": 123.2,       # "وشوف هل المسارات بتاعة الخيط بتسمح لك... ولا بتجبرك"
    "sph_tear1": 137.2,     # "لو بصيت على الرسمة... الخيوط بتفك وبيحصل قطع وتشوهات"
    "sph_tear2": 143.0,
    "sph_ok1": 150.0,       # "باستثناء لو شديت في اتجاه مسارات الخيوط نفسها"
    "sph_ok2": 156.2,       # "وقتها بس مش هيحصل أي تشوه أو قطع"
    "why": 165.0,           # "طيب، إنت ممكن هنا تسأل: ليه الخيوط فكّت في الكرة ومفكّتش في المسطح؟"
    "why2": 174.8,          # "وليه برضو فكّت لما بشد في أي اتجاه غير مسارات الخيوط؟"
    "why_explain": 184.8,   # "خليني أشرح لك السبب من على الرسمة اللي قدامك"
    "lat_mer": 190.0,       # "خيوط النسيج الكروي مسارات منحنية: دوائر عرضية ودوائر رأسية"
    "step_u": 200.6,        # "فلو أخدنا خطوة على المسار العرضي وسميناها u"
    "step_w": 205.5,        # "وخطوة على المسار الرأسي وسميناها w"
    "step_v": 210.5,        # "وجينا وصلناهم ببعض... مسار قطري تالت هنسميه v"
    "eq_v": 215.8,          # "بحيث إن المسار v هيساوي مجموع المسار u و w"
    "pt_s": 221.2,          # "والنقطة اللي بينتهي عندها المسارين هنسميها النقطة s"
    "want_2v": 232.0,       # "دلوقتي تخيل إننا عايزين نمط النسيج في اتجاه v بحيث يتضاعف مرتين"
    "grow_2v": 241.4,       # "طول المسار v يبدأ يزيد تدريجياً لحد ما يساوي 2v"
    "show_f1": 253.6,       # "فالنقطة s هتتحرك لنقطة جديدة هنسميها f1"
    "elastic_same": 261.6,  # "ولأن مرونة الخيوط واحدة... الخيوط العرضية والطولية هتتمدد بنفس الطريقة"
    "grow_2uw": 274.2,      # "وبالتالي u و w يتمددوا للضعف... ويتضاعف المسار u + w بالكامل"
    "s_bound": 290.5,       # "لكن النقطة s أصلاً جزء من خيوط النسيج... عند نهاية u + w"
    "s_not_v": 309.6,       # "تتحرك في الاتجاه اللي بيسمح بيه u + w بس، مش v"
    "f1_neq_f2": 323.6,     # "وبسبب انحناء الخيوط... تتحرك في اتجاه نقطة تانية f2 غير f1"
    "rift_open": 342.0,     # "وده هيؤدي نظرياً إلى تداخل... وقطع في خيوط النسيج"
    "rift_orbit": 347.5,    # تقريب ودوران حوالين الشق (347.5 -> 356.3)
    "back_flat": 361.0,     # التحول للنسيج المسطح أثناء الوقفة (359.5 -> 363.2)
    "flat_match": 370.0,    # "فمهما مدّيت v لـ 2v أو u + w لـ 2u + 2w... f1 و f2 نفس النقطة"
    "flat_free": 389.0,     # "تمدد المحصلة بيتطابق 100% مع تمدد الخيوط... في أي اتجاه"
    "law": 402.4,           # "والشرط اللي بيضمن إن المشاكل دي متحصلش..." (+ وقفة 411.0)
    "law_nm1": 411.0,       # "اسمه شرط توزيع الضرب القياسي على جمع المتجهات"
    "law_nm2": 417.6,       # "وتقدر تسميه شرط الاستقلال عن البنية"
    "comp_card": 424.5,     # "وزي ما قلنا إن مجموع u + w بيساوي v"
    "comp_r2": 430.6,       # "فنقدر نقول إن cv = c(u + w)"
    "comp_r2_dist": 437.8,  # "ولما نوزع c جوه الأقواس، هيساوي cu + cw"
    "comp_r3": 445.0,       # "ولو افترضنا إن u = v1e1 و w = v2e2"
    "comp_r4": 452.6,       # "فإحنا نقدر نكتب cv بالشكل ده:" (+ وقفة 458.2)
    "comp_done": 458.2,     # "وبكده نكون قدرنا نوزع الرقم c على عناصر المتجه v"
    "comp_lock": 463.6,     # "وباقي لنا بس إننا نضرب الرقم c في مركبات المتجه v"
    "bridge": 468.2,        # "وده اللي هبدأ أشرحه في الشرط الجاي"
    "close": 469.8,         # قفل النافذة عشان تقفل مع نهاية الكلام (471.6)
    "end": 472.5,
}


class _Ref:
    """مرجع بيتخطى النسخ العميق (FadeOut بيعمل deepcopy ومينفعش ينسخ المشهد/الكاميرا)."""

    def __init__(self, o):
        self.o = o

    def __deepcopy__(self, memo):
        return self


def _sm(x):
    x = float(np.clip(x, 0.0, 1.0))
    return x * x * (3 - 2 * x)


def _jag(psi):
    """تعرّج حافة الشق (دورية على 2π)."""
    psi = np.asarray(psi, float)
    return 0.2 * (np.sin(5 * psi + 0.8) + 0.6 * np.sin(11 * psi + 2.0) + 0.35 * np.sin(23 * psi + 0.3)) / 1.6


def _env(psi):
    """غلاف الشق: 1 في النص وبيتلاشى عند الأطراف (شكل عدسة)."""
    return _sm_arr((PSI0 - np.abs(psi)) / 0.25)


def _sm_arr(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _is_thread_dir(a):
    return abs(np.sin(2 * a)) < 0.02


def _rift_geo(a):
    d3 = np.array([np.cos(a), 0.0, np.sin(a)])
    rd = np.array([-np.sin(a), 0.0, np.cos(a)])
    fw = np.array([0.0, -1.0, 0.0])
    return d3, rd, fw


def _rift_sd(Q, a, el):
    d3, rd, _ = _rift_geo(a)
    Q2 = Q + el * (Q @ d3)[..., None] * d3
    psi = np.arctan2(Q2 @ rd, -Q2[..., 1])
    return Q2, Q2 @ d3 + _jag(psi)


# ==============================================================
# نسيج حجمي بيتحول: morph = 0 بلاطة مسطحة ← 1 كرة من قشور (z=0 السطح الواضح ، والعمق بيخفت بسرعة)
#   pull / pang : مط بزاوية pang —
#       انبثاق خطوط جديدة (زي التيليسكوب) بدل ما المسافات تكبر
#       على المستوى: تحويل خطي + انبثاق ← الخطوط مستقيمة ومتوازية والكثافة ثابتة
#       على الكرة: في اتجاه الخيط انبثاق سليم ؛ في أي اتجاه تاني الانبثاقين بيتعارضوا ← تعرّج ثم شق
#   rip : تموّج سينمائي أثناء التحول
# ==============================================================
class MorphFabric(MachFabric3D):
    def __init__(self, **kw):
        self.morph = ValueTracker(0.0)
        self.pull = ValueTracker(0.0)
        self.pang = ValueTracker(0.0)
        self.rip = ValueTracker(0.0)
        self.tear = ValueTracker(0.0)      # شق موضعي مخصص (مشهد f1 ≠ f2)
        self.rc = np.array([0.0, -1.0, 0.0])
        self.rd3 = None
        self.cen = np.array([0.0, 0.0])      # مركز المط (مركز التحجيم)
        self._ns = False
        self.tt = 0.0
        self.cut_mob = VMobject()
        self._cut_ab = None
        super().__init__(nx=NXE, ny=NYE, nz=NZ, pitch=PITCH, samples=56 if FAST else 96, spread=3.0,
                         edge_w=7.6, edge_pow=2.2, center_dip=0.0, half=True, zs=[-3, -2, -1, 0], **kw)
        self.add(self.cut_mob)
        try:
            self.cut_mob.set_cap_style(CapStyleType.ROUND)
        except Exception:
            pass
        self._rebuild()

    # ---------- المط على المحورين (كل محور لوحده) + الانبثاق: الشبكة تفضل مربعات متعامدة ----------
    def point_ns(self, x, y, lift=0.0):
        """نقطة على النسيج من غير تأثير مط النسيج (للمسارات اللي بتتمط بنفسها بـ kc و kt)."""
        self._ns = True
        try:
            return self.point(x, y, lift)
        finally:
            self._ns = False

    def _sc(self):
        if self._ns:
            return 0.0, 0.0
        s = STRETCH * float(self.pull.get_value())
        a = float(self.pang.get_value())
        c, sn = abs(np.cos(a)), abs(np.sin(a))
        mx = max(c, sn, 1e-9)
        w = _sm((min(c, sn) / mx - 0.05) / 0.2)          # المحور التاني بينضم بالتدريج وبنفس القيمة (مربعات + انبثاق متزامن)
        return (s, s * w) if c >= sn else (s * w, s)

    # ---------- مساعدات ----------
    def _sph_Q(self, x, y, z):
        rp = float(self.rip.get_value())
        lon, lat = x / RX, y / RY
        cl = np.cos(lat)
        r = RS + KS * z + rp * 0.14 * np.sin(3 * lon + 3 * self.tt) * np.cos(2 * lat - 2 * self.tt)
        d = np.stack([cl * np.sin(lon), -cl * np.cos(lon), np.sin(lat)], -1)
        return r[..., None] * d

    def geo(self):
        """(اتجاه الشد d3 ، اتجاه امتداد الشق rd ، اتجاه مركز الشق fw)."""
        if self.rd3 is not None:
            d3 = np.asarray(self.rd3, float)
            fw = np.asarray(self.rc, float)
            return d3, np.cross(fw, d3), fw
        return _rift_geo(float(self.pang.get_value()))

    def _s(self):
        t = float(self.tear.get_value())
        return t if t > 1e-6 else float(self.pull.get_value())

    def _custom(self):
        return float(self.tear.get_value()) > 1e-6

    def rift_info(self):
        """(اتساع الشق ، زاوية المط) — صفر لو مفيش شق."""
        m, a = float(self.morph.get_value()), float(self.pang.get_value())
        if m < 0.5 or (not self._custom() and _is_thread_dir(a)):
            return 0.0, a
        return GAP * _sm((self._s() - 0.5) / 0.4), a

    def _sides(self, Q):
        """(Q بعد الشد والتعرّج ، علامة الجنب ، الزاوية psi). الشد المحلي بيتركز حوالين مركز الشق."""
        s = self._s()
        d3, rd, fw = self.geo()
        el = 0.0                                   # حجم الكرة ثابت
        Q2 = Q + el * (Q @ d3)[..., None] * d3
        psi = np.arctan2(Q2 @ rd, Q2 @ fw)
        wb = _sm(s / 0.45)
        fall = np.exp(-((Q2 @ d3) ** 2) / (2 * 0.7 ** 2))
        envw = _sm_arr((PSI0 + 0.3 - np.abs(psi)) / 0.35)
        Q2 = Q2 + (0.6 * wb * _jag(psi) * fall * envw)[..., None] * d3
        return Q2, Q2 @ d3 + _jag(psi), psi

    def _fx(self, Q):
        s, a = self._s(), float(self.pang.get_value())
        if abs(s) < 1e-6:
            return Q
        d3, _, _ = self.geo()
        if not self._custom() and _is_thread_dir(a):    # في اتجاه الخيط: استطالة سليمة + انبثاق (نفس الكثافة)
            return Q
        Q2, sd, psi = self._sides(Q)
        g = GAP * _sm((s - 0.5) / 0.4)
        return Q2 + (np.sign(sd) * 0.5 * g * _env(psi))[..., None] * d3

    # ---------- التشوه ----------
    def warp3(self, x, y, z):
        x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
        m = float(self.morph.get_value())
        s, a = float(self.pull.get_value()), float(self.pang.get_value())
        rp = float(self.rip.get_value())
        dx, dy = np.cos(a), np.sin(a)
        sx, sy = self._sc()
        cx, cy = self.cen
        xs, ys = cx + (x - cx) * (1 + sx * (1 - m)), cy + (y - cy) * (1 + sy * (1 - m))
        zs = z + rp * 0.34 * np.sin(0.9 * xs + 3.0 * self.tt) * np.cos(0.7 * ys - 2.0 * self.tt)
        P = np.stack([xs, ys, zs], -1)
        if m > 1e-6:
            Psp = self._fx(self._sph_Q(cx + (x - cx) * (1 + sx), cy + (y - cy) * (1 + sy), z)) + CC
            P = (1 - m) * P + m * Psp
        return P

    # ---------- السطوع: السطح واضح والعمق بيخفت بسرعة + خفوت جانبي ورأسي ----------
    def weight(self, P):
        z = self._all[:, 2]
        w = np.exp(-3.6 * np.clip(-z / ZMAX, 0.0, 1.0))
        if self._q is not None:
            w = w * np.clip(1.0 - (np.abs(self._q[:, 1]) / 4.3) ** 1.8, 0.0, 1.0)
        m = float(self.morph.get_value())
        if m > 1e-6 and self.cam is not None:       # الكرة: الوش اللي ناحية الشاشة بس واضح ، الضهر خافت جدًا
            ph, th = self.cam.get_phi(), self.cam.get_theta()
            vd = np.array([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)])
            R = P - CC
            nd = (R @ vd) / np.maximum(np.linalg.norm(R, axis=-1), 1e-6)
            t = np.clip((nd + 0.1) / 0.45, 0.0, 1.0)
            back = 0.03 + 0.97 * t * t * (3 - 2 * t)
            w = w * ((1 - m) + m * back)
        return w * self._ew

    # ---------- قطع المقاطع اللي بتعدّي الشق + تخفيف الأعمدة ----------
    def seg_mask(self, P):
        self._cut_ab = None
        keep = self._spoke_keep[:-1] & self._spoke_keep[1:]
        keep = keep & (self._ew[:-1] > 0.03) & (self._ew[1:] > 0.03)
        g, a = self.rift_info()
        if g < 0.01:
            return keep
        sx, sy = self._sc()
        cx, cy = self.cen
        Q = self._sph_Q(cx + (self._all[:, 0] - cx) * (1 + sx), cy + (self._all[:, 1] - cy) * (1 + sy), self._all[:, 2])
        _, sd, psi = self._sides(Q)
        sg = sd > 0
        cross = (sg[:-1] != sg[1:]) & self._seg_valid & (_env(psi[:-1]) > 0.3) & self._core[:-1] & self._core[1:]
        idx = np.nonzero(cross)[0]
        self._cut_ab = (P[idx], P[idx + 1])
        return keep & ~cross

    def _rebuild(self):
        if not hasattr(self, "_base_all"):
            self._base_all = self._all.copy()
            tg = self._ptag
            ii = np.round(self._base_all[:, 0] / PITCH).astype(int) + NXE
            jj = np.round(self._base_all[:, 1] / PITCH).astype(int) + NYE
            self._spoke_keep = (tg != 3) | ((ii % 2 == 0) & (jj % 2 == 0))
            bx, by = self._base_all[:, 0], self._base_all[:, 1]
            self._core = (np.abs(bx) <= NX * PITCH + 1e-6) & (np.abs(by) <= NY * PITCH + 1e-6)   # المجال الأصلي (اللي بيتلف على الكرة)
            # الخطوط الفردية: بتندمج في جارها الزوجي وقت الانكماش
            self._par_x = np.zeros(len(self._all), bool)
            self._par_y = np.zeros(len(self._all), bool)
            off = 0
            for ln in self._lines:
                n_ = len(ln)
                if self._ptag[off] == 0:
                    if np.ptp(ln[:, 0]) < 1e-9 and int(round(ln[0, 0] / PITCH)) % 2 == 1:
                        self._par_x[off:off + n_] = True
                    elif np.ptp(ln[:, 1]) < 1e-9 and int(round(ln[0, 1] / PITCH)) % 2 == 1:
                        self._par_y[off:off + n_] = True
                off += n_
        sx, sy = self._sc()
        ex, ey = _sm(min(sx, 1.0)), _sm(min(sy, 1.0))
        A = self._base_all.copy()
        t1, t2 = self._ptag == 1, self._ptag == 2
        A[t1, 0] -= 0.5 * (1 - ex) * PITCH
        A[t2, 1] -= 0.5 * (1 - ey) * PITCH
        mxc = _sm(min(max(-sx, 0.0), 0.5) / 0.5)           # انكماش: الخطوط الفردية بتندمج في جارها
        myc = _sm(min(max(-sy, 0.0), 0.5) / 0.5)
        A[self._par_x, 0] -= mxc * PITCH
        A[self._par_y, 1] -= myc * PITCH
        self._all = A
        ew = np.ones(len(A))
        ew[t1] = ex
        ew[t2] = ey
        ew[self._par_x] *= (1 - mxc)
        ew[self._par_y] *= (1 - myc)
        mm = float(self.morph.get_value())
        if mm > 1e-6:                                  # برّه المجال الأصلي: يختفي بسرعة وقت التحول لكرة
            ew[~self._core] *= max(0.0, 1.0 - 3.0 * mm)
        # الأعمدة العميقة بين الطبقات (spokes): مواقعها مش بتتكرر مع الانبثاق/الدمج ← تختفي من أول لحظة حركة وترجع لما النسيج يستقر
        # (زي المشاهد 6/7/8) ، وبس وهو لسه بلاطة مسطحة (على الكرة هي القشور نفسها)
        hide = _sm(min(max(abs(sx), abs(sy)) * 40.0, 1.0)) * (1.0 - min(mm * 4.0, 1.0))
        ew[self._ptag == 3] *= (1.0 - hide)
        self._ew = ew
        super()._rebuild()
        cm = self.cut_mob
        ab = self._cut_ab
        if ab is None or len(ab[0]) == 0:
            cm.clear_points()
            return
        pts = np.vstack([ab[0], ab[1]])
        cm.set_points(segments_to_cubics(pts, pts + np.array([0.004, 0.0, 0.0])))
        g, _ = self.rift_info()
        cm.set_fill(opacity=0)
        cm.set_stroke(RIFT_COL, 4.6, min(1.0, g / 0.15) * 0.95)

    def _make_key(self):
        return super()._make_key() + (round(float(self.morph.get_value()), 4),
                                      round(float(self.pull.get_value()), 4),
                                      round(float(self.pang.get_value()), 3),
                                      round(float(self.rip.get_value()), 3),
                                      round(float(self.tear.get_value()), 3),
                                      tuple(np.round(self.rc, 3)), tuple(np.round(self.cen, 3)),
                                      round(self.tt, 2) if self.rip.get_value() > 1e-4 else 0.0)

    def _tick(self, dt):
        if self.rip.get_value() > 1e-4:
            self.tt += dt
        super()._tick(dt)


# ==============================================================
# الشق الأسطوري: شريط متوهج بين حافتين متعرجتين + شرر
# ==============================================================
class Rift(VGroup):
    N = 96

    def __init__(self, fab, z=14, n_sparks=46):
        super().__init__()
        self.f = _Ref(fab)
        self.t = 0.0
        self.psi = np.linspace(-PSI0, PSI0, self.N)
        rng = np.random.RandomState(5)
        self.sp_psi = rng.uniform(-0.3, 0.3, n_sparks)
        self.sp_ph = rng.uniform(0, 1, n_sparks)
        self.sp_vd = rng.uniform(-1.0, 1.0, n_sparks)
        self.sp_vo = rng.uniform(0.3, 1.0, n_sparks)
        self.rib, self.core = VMobject(), VMobject()
        self.hu, self.hd, self.eu, self.ed, self.sp = VMobject(), VMobject(), VMobject(), VMobject(), VMobject()
        self.parts = [self.rib, self.core, self.hu, self.hd, self.eu, self.ed, self.sp]
        self.add(*self.parts)
        self._hidden = False
        self._hide()
        self.set_z_index(z)
        self.add_updater(lambda m, dt: m._upd(dt))

    def _hide(self):
        for m in self.parts:
            m.set_fill(opacity=0)
            m.set_stroke(opacity=0)
        self._hidden = True

    def _upd(self, dt):
        self.t += dt
        fab = self.f.o
        g, a = fab.rift_info()
        if g < 0.01:
            if not self._hidden:
                self._hide()
            return
        self._hidden = False
        d3, rd, fw = fab.geo()
        psi = self.psi
        jg = _jag(psi)
        rad = np.sqrt(RS ** 2 - jg ** 2)
        c = np.cos(psi)[:, None] * fw + np.sin(psi)[:, None] * rd
        seam = CC + (-jg)[:, None] * d3 + rad[:, None] * c
        en = _env(psi)[:, None]
        Ep, Em = seam + 0.5 * g * en * d3, seam - 0.5 * g * en * d3
        f = min(1.0, g / 0.2) * (0.86 + 0.14 * np.sin(9.0 * self.t))
        self.rib.set_points_as_corners(np.vstack([Ep, Em[::-1], Ep[:1]]))
        self.rib.set_fill(ERR_RED, 0.55 * f)
        self.rib.set_stroke(opacity=0)
        cu, cd = seam + 0.3 * (Ep - seam), seam + 0.3 * (Em - seam)
        self.core.set_points_as_corners(np.vstack([cu, cd[::-1], cu[:1]]))
        self.core.set_fill(GOLD_BRIGHT, 0.6 * f)
        self.core.set_stroke(opacity=0)
        for h, e, E in ((self.hu, self.eu, Ep), (self.hd, self.ed, Em)):
            h.set_points_as_corners(E)
            h.set_fill(opacity=0)
            h.set_stroke(RIFT_COL, 11.0, 0.2 * f)
            e.set_points_as_corners(E)
            e.set_fill(opacity=0)
            e.set_stroke(RIFT_COL, 3.4, f)
        life = (self.t * 0.8 + self.sp_ph) % 1.0
        jj = _jag(self.sp_psi)
        cc = np.cos(self.sp_psi)[:, None] * fw + np.sin(self.sp_psi)[:, None] * rd
        base = CC + (-jj)[:, None] * d3 + np.sqrt(RS ** 2 - jj ** 2)[:, None] * cc
        vel = 0.9 * self.sp_vd[:, None] * d3 + 0.9 * self.sp_vo[:, None] * cc
        A = base + life[:, None] * vel
        B = A + 0.1 * vel / np.linalg.norm(vel, axis=1, keepdims=True)
        self.sp.set_points(segments_to_cubics(A, B))
        self.sp.set_fill(opacity=0)
        self.sp.set_stroke(GOLD_BRIGHT, 2.8, 0.9 * f * float(np.clip(1.0 - life.mean() * 0.4, 0.5, 1.0)))



# ==============================================================
# مسار على النسيج بأي دالة نقط: halo + خط + رأس سهم (اختياري). vis للظهور ، grow لرسمه تدريجيًا.
# ==============================================================
class PathLine(VGroup):
    def __init__(self, scene, pts_fn, color, width=5.0, vis=0.0, grow=1.0, tip=True, tip_len=0.26, tip_w=0.19,
                 halo=3.2, z=12, gain=1.0):
        super().__init__()
        self.cam = _Ref(scene.camera)
        self.pts_fn = pts_fn
        self.cbox = [color]
        self.vis = ValueTracker(vis)
        self.grow = ValueTracker(grow)
        self.wd, self.tip_on, self.tl, self.tw, self.halo_k, self.gain = width, tip, tip_len, tip_w, halo, gain
        self.halo, self.line, self.tipm = VMobject(), VMobject(), VMobject()
        self.add(self.halo, self.line, self.tipm)
        for m in (self.halo, self.line, self.tipm):
            m.set_fill(opacity=0)
            m.set_stroke(opacity=0)
        self.set_z_index(z)
        self._upd()
        self.add_updater(lambda m: m._upd())

    def _upd(self):
        a = float(self.vis.get_value()) * self.gain
        if a < 1e-3:
            for m in (self.halo, self.line, self.tipm):
                m.set_stroke(opacity=0)
                m.set_fill(opacity=0)
            return
        col = self.cbox[0]
        P = np.asarray(self.pts_fn(), float)
        g = float(np.clip(self.grow.get_value(), 0.0, 1.0))
        if g < 0.999:
            seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
            cum = np.concatenate([[0.0], np.cumsum(seg)])
            tgt = g * cum[-1]
            i = int(np.clip(np.searchsorted(cum, tgt), 1, len(P) - 1))
            f = (tgt - cum[i - 1]) / max(cum[i] - cum[i - 1], 1e-9)
            P = np.vstack([P[:i], (P[i - 1] + (P[i] - P[i - 1]) * f)[None]])
        self.halo.set_points_as_corners(P)
        self.halo.set_stroke(col, self.wd * self.halo_k, 0.15 * a)
        self.line.set_points_as_corners(P)
        self.line.set_stroke(col, self.wd, a)
        self.line.set_fill(opacity=0)
        if self.tip_on and len(P) >= 2:
            tang = P[-1] - P[max(0, len(P) - 4)]
            nt = np.linalg.norm(tang)
            total = float(np.linalg.norm(P[-1] - P[0]))
            if nt > 1e-9 and total > 0.05:
                tang = tang / nt
                ph, th = self.cam.o.get_phi(), self.cam.o.get_theta()
                vd = np.array([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)])
                side = np.cross(tang, vd)
                ns = np.linalg.norm(side)
                side = side / ns if ns > 1e-6 else np.array([0.0, 1.0, 0.0])
                L = min(self.tl, 0.7 * total)
                hw = 0.5 * self.tw * min(1.0, L / self.tl)
                base = P[-1] - L * tang
                self.tipm.set_points_as_corners([P[-1], base + hw * side, base - hw * side, P[-1]])
                self.tipm.set_fill(col, a)
                self.tipm.set_stroke(col, 1.0, a)
                return
        self.tipm.set_stroke(opacity=0)
        self.tipm.set_fill(opacity=0)


# ==============================================================
# طبقة علامات HUD متحاذية مع نقط ثلاثية الأبعاد (بتتابع حتى لو الكاميرا بتتحرك)
# ==============================================================
class TagLayer(VGroup):
    def __init__(self, scene):
        super().__init__()
        self.scn = _Ref(scene)
        self.items = []
        self.last = {}
        self.add_updater(lambda m: m.refresh())

    def add_item(self, mob, fn, off=(0.0, 0.0), vis=None):
        _hud(self.scn.o, mob, z=100)
        vis = vis if vis is not None else ValueTracker(0.0)
        o = off if callable(off) else (lambda _o=np.array([off[0], off[1], 0.0]): _o)
        self.items.append((mob, fn, o, vis))
        self.add(mob)
        mob.set_opacity(0)
        self.last[id(mob)] = 0.0
        return vis

    def refresh(self):
        for mob, fn, off, vis in self.items:
            a = round(float(vis.get_value()), 3)
            if a <= 0.001:
                if self.last.get(id(mob)) != 0.0:
                    mob.set_opacity(0)
                    self.last[id(mob)] = 0.0
                continue
            mob.move_to(_scr(self.scn.o, fn()) + off())
            if self.last.get(id(mob)) != a:
                mob.set_opacity(a)
                self.last[id(mob)] = a


# ==============================================================
# شروخ (HUD) حوالين نقطة: خطوط متعرجة حمراء بتتوسع مع vis
# ==============================================================
class CrackSet(VGroup):
    def __init__(self, scene, center_fn, vis, seed=3, n=9):
        super().__init__()
        self.scn, self.center_fn, self.vis = _Ref(scene), center_fn, vis
        rng = np.random.RandomState(seed)
        self.segs, self.base = [], []
        for i in range(n):
            ang = TAU * i / n + rng.uniform(-0.25, 0.25)
            L = rng.uniform(0.35, 0.75)
            pts, r = [[0.0, 0.0, 0.0]], 0.06
            while r < L:
                r += rng.uniform(0.07, 0.13)
                off = rng.uniform(-0.07, 0.07)
                pts.append([r * np.cos(ang) - off * np.sin(ang), r * np.sin(ang) + off * np.cos(ang), 0.0])
            m = VMobject()
            m.set_points_as_corners(pts)
            m.set_fill(opacity=0)
            self.segs.append(m)
            self.base.append(m.get_points().copy())
            self.add(m)
        _hud(scene, self, z=100)
        self._last = None
        self.add_updater(lambda m: m.refresh())

    def refresh(self):
        a = round(float(self.vis.get_value()), 3)
        if a <= 0.001:
            if self._last != 0.0:
                for m in self.segs:
                    m.set_stroke(opacity=0)
                self._last = 0.0
            return
        c = _scr(self.scn.o, self.center_fn())
        for m, b in zip(self.segs, self.base):
            m.set_points(b * (0.4 + 0.6 * a) + c)
            m.set_stroke(ERR_RED, 3.4, a)
        self._last = a


def ring_mark(color, r=0.15):
    ring = Circle(radius=r, stroke_width=3.0, stroke_color=color)
    ring.set_fill(opacity=0)
    dot = Dot(radius=0.055, color=color)
    return VGroup(ring, dot)


def status_chip(icon, txt, color, y, x=3.75, max_w=3.2):
    t = _fit(_ar(txt, 21, color, True), max_w)
    return _boxed(VGroup(icon, t).arrange(LEFT, buff=0.22), color, 0.26, 0.13).move_to([x, y, 0])


def lab(tex, color, size=34):
    return _boxed(_tex(tex, size, color), color, 0.12, 0.07, corner=0.1)




# ==============================================================
def swing(scene, amp):
    """دوران بسيط للكاميرا (theta) رايح جاي أثناء حركة الكاميرا."""
    return UpdateFromAlphaFunc(scene.camera.theta_tracker,
                               lambda m, a: m.set_value(THETA + amp * np.sin(np.pi * a)))



def play_scene05(scene):
    scene.set_camera_orientation(phi=0, theta=THETA)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, wrap=True)

    fab = MorphFabric()
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.6)
    win = _hud(scene, make_window(), z=50)

    # ==========================================================
    # أ) العنوان في أول 4 ثواني ثم النافذة (0.0 -> 24.8)
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل الخامس", "الاستقلال عن البنية",
        k_in=0.5, t_in=0.7, hold=1.6, t_out=0.8,
    )

    _wait_until(scene, t0, T["open"])
    scene.set_camera_orientation(phi=PHI_FLAT, theta=THETA)
    scene.add(fab, win)
    scene.bring_to_front(title)
    scene.wait(0.1)
    fab._rebuild()
    scene.play(
        win.k.animate.set_value(1.0),
        title.animate.move_to([win.FULL_W / 2 - 0.22, win.FULL_H / 2 - 0.26, 0], aligned_edge=UR),
        run_time=2.5,
    )

    sb = ConditionsSidebar(scene, active=1)
    scene.add(sb)
    cap.set("تاني شرط: الاستقلال عن البنية", GOLD_BRIGHT,
            extra=[sb.vis.animate.set_value(1.0), sb.tagv.animate.set_value(1.0)], run_time=1.0)

    _wait_until(scene, t0, T["cond_desc"])
    scene.play(sb.tagv.animate.set_value(0.0), run_time=0.7)
    cap.set("بيضمن إن طريقة حياكة الخيوط متأثرش على تمددها وانكماشها", GOLD_LIGHT, run_time=0.7)
    scene.play(fab.pull.animate.set_value(0.35), run_time=2.5, rate_func=smooth)
    scene.play(fab.pull.animate.set_value(0.0), run_time=2.0, rate_func=smooth)

    # ==========================================================
    # ب) نسيج مسطح: نشده في أي اتجاه (24.8 -> 100.2)
    # ==========================================================
    _wait_until(scene, t0, T["flat_intro"])
    cap.set("تخيل النسيج كله قطعة قماش مفرودة ومسطحة", GOLD_LIGHT, run_time=0.7)
    scene.play(fab.fo.animate.set_value(0.72), run_time=1.6)

    _wait_until(scene, t0, T["flat_elastic"])
    cap.set("وخيوطها مطاطية.. نقدر نمددها أو نضغطها زي ما إحنا عاوزين", GOLD_LIGHT, run_time=0.7)
    scene.play(fab.pull.animate.set_value(0.45), run_time=1.8, rate_func=smooth)
    scene.play(fab.pull.animate.set_value(-0.3), run_time=1.8, rate_func=smooth)
    scene.play(fab.pull.animate.set_value(0.0), run_time=1.4, rate_func=smooth)

    def arrow_fn(sign):
        def f():
            a = float(fab.pang.get_value())
            d = np.array([np.cos(a), np.sin(a)])
            ts = np.linspace(0.7, 1.5, 10)
            xy = sign * ts[:, None] * d[None, :]
            pts = fab.point(xy[:, 0], xy[:, 1], 0.0)
            return pts[::-1] if float(fab.pull.get_value()) < -0.02 else pts
        return f

    ar_p = PathLine(scene, arrow_fn(+1), GOLD_BRIGHT, width=4.5, vis=0.0, z=14, tip_len=0.3, tip_w=0.22)
    ar_m = PathLine(scene, arrow_fn(-1), GOLD_BRIGHT, width=4.5, vis=0.0, z=14, tip_len=0.3, tip_w=0.22)
    chip_ok = _hud(scene, status_chip(check_icon(TEAL), "الخيوط بتتمط معايا.. ومتماسكة", TEAL, 2.35), z=100)
    chip_ok2 = _hud(scene, status_chip(check_icon(TEAL), "الخطوط فضلت مستقيمة ومتوازية", TEAL, 1.55), z=100)
    chip_ok.set_opacity(0)
    chip_ok2.set_opacity(0)
    rift = Rift(fab)
    scene.add(ar_p, ar_m, rift)

    def pull_cycle(angle_deg, amount=1.0, up=2.0, hold=0.3, down=1.1, extra_up=(), extra_down=(), compress=False):
        new = np.radians(angle_deg)
        if abs(float(fab.pang.get_value()) - new) > 1e-6:
            on = float(ar_p.vis.get_value()) > 0.5
            if on:
                scene.play(ar_p.vis.animate.set_value(0.0), ar_m.vis.animate.set_value(0.0), run_time=0.35)
            fab.pang.set_value(new)
            if on:
                scene.play(ar_p.vis.animate.set_value(1.0), ar_m.vis.animate.set_value(1.0), run_time=0.45)
        scene.play(fab.pull.animate.set_value(amount), *extra_up, run_time=up, rate_func=smooth)
        if hold > 0:
            scene.wait(hold)
        if compress:
            scene.play(fab.pull.animate.set_value(-0.5), run_time=1.8, rate_func=smooth)
            scene.wait(0.3)
        scene.play(fab.pull.animate.set_value(0.0), *extra_down, run_time=down, rate_func=smooth)

    _wait_until(scene, t0, T["flat_try"])
    cap.set("جرّب تمسك أي جزء من القماشة وتشده أو تضغطه في اتجاه معين", GOLD_LIGHT,
            extra=[ar_p.vis.animate.set_value(1.0), ar_m.vis.animate.set_value(1.0)], run_time=0.8)
    pull_cycle(0.0, compress=True)

    _wait_until(scene, t0, T["flat_check"])
    cap.set("هل الخيوط هتتمدد بسلاسة.. ولا هيحصل تشوهات وقطع؟", GOLD_LIGHT, run_time=0.7)
    pull_cycle(90.0, compress=True)

    _wait_until(scene, t0, T["flat_diag1"])
    cap.set("كل ما أشد النسيج المسطح في أي اتجاه..", TEAL, run_time=0.7)
    pull_cycle(40.0, extra_up=[chip_ok2.animate.set_opacity(1.0)], compress=True)

    _wait_until(scene, t0, T["flat_diag2"])
    cap.set("الخيوط بتتمط معايا وهي متماسكة.. من غير قطع أو فك", TEAL,
            extra=[chip_ok.animate.set_opacity(1.0)], run_time=0.7)
    pull_cycle(135.0, compress=True)

    _wait_until(scene, t0, T["flat_pass"])
    cap.set("النسيج مش بيخالف الشرط: الحياكة مبتجبرنيش على اتجاه معين", TEAL, run_time=0.7)
    scene.play(ar_p.vis.animate.set_value(0.0), ar_m.vis.animate.set_value(0.0), run_time=0.4)
    fab.pang.set_value(np.radians(25.0))
    scene.play(fab.pull.animate.set_value(0.8), run_time=2.6, rate_func=smooth)
    scene.play(fab.pull.animate.set_value(0.0), run_time=1.6, rate_func=smooth)

    # ==========================================================
    # ج) نفس النسيج بيتلوّى لكرة + الشق (100.2 -> 165.0)
    # ==========================================================
    _wait_until(scene, t0, T["sph_morph"])
    cap.set("تخيل نفس الخيوط المطاطية.. متركّبة على هيئة كرة أو بالونة منفوخة", GOLD_BRIGHT,
            extra=[FadeOut(chip_ok), FadeOut(chip_ok2)], run_time=0.8)
    scene.move_camera(phi=PHI_SPH,
                      added_anims=[swing(scene, 0.75),
                                   fab.morph.animate.set_value(1.0),
                                   UpdateFromAlphaFunc(fab.rip, lambda m, a: m.set_value(np.sin(np.pi * a))),
                                   fab.fo.animate.set_value(0.7)],
                      run_time=9.0, rate_func=smooth)

    chip_bad = _hud(scene, status_chip(warn_icon(), "الخيوط بتفك من بعضها.. وقطع وتشوهات!", ERR_RED, 2.35), z=100)
    chip_bad.set_opacity(0)
    chip_thr = _hud(scene, status_chip(check_icon(TEAL), "في اتجاه الخيط نفسه.. مفيش تشوه", TEAL, 1.55), z=100)
    chip_thr.set_opacity(0)

    _wait_until(scene, t0, T["sph_try"])
    fab.pang.set_value(np.radians(40.0))
    cap.set("كرر نفس التجربة: شدّ أي جزء من النسيج الكروي في اتجاه معين", GOLD_LIGHT,
            extra=[ar_p.vis.animate.set_value(1.0), ar_m.vis.animate.set_value(1.0)], run_time=0.8)
    scene.play(fab.pull.animate.set_value(0.45), run_time=2.2, rate_func=smooth)
    scene.play(fab.pull.animate.set_value(0.0), run_time=1.4, rate_func=smooth)

    _wait_until(scene, t0, T["sph_ask"])
    cap.set("هل المسارات بتسمح بالشد في أي اتجاه.. ولا اتجاهات معينة بس؟", GOLD_LIGHT, run_time=0.7)
    scene.play(fab.pull.animate.set_value(0.48), run_time=2.4, rate_func=smooth)
    scene.play(fab.pull.animate.set_value(0.0), run_time=1.4, rate_func=smooth)

    _wait_until(scene, t0, T["sph_tear1"])
    cap.set("الخيوط بتفك من بعضها.. وبيحصل قطع وتشوهات في النسيج نفسه!", ERR_RED, run_time=0.7)
    pull_cycle(40.0, amount=1.0, up=2.6, hold=1.0, down=1.0, extra_up=[chip_bad.animate.set_opacity(1.0)])

    _wait_until(scene, t0, T["sph_tear2"])
    pull_cycle(135.0, amount=1.0, up=2.6, hold=1.0, down=1.0)

    _wait_until(scene, t0, T["sph_ok1"])
    cap.set("باستثناء لو شديت في اتجاه مسار الخيط نفسه..", TEAL,
            extra=[chip_bad.animate.set_opacity(0.0)], run_time=0.7)
    pull_cycle(0.0, amount=1.0, up=1.8, hold=0.4, down=1.0, extra_up=[chip_thr.animate.set_opacity(1.0)])

    _wait_until(scene, t0, T["sph_ok2"])
    cap.set("وقتها بس مفيش تشوه.. والخيط يفضل متماسك زي ما هو", TEAL, run_time=0.7)
    pull_cycle(90.0, amount=1.0, up=1.8, hold=0.4, down=1.0)
    scene.play(FadeOut(chip_thr), ar_p.vis.animate.set_value(0.0), ar_m.vis.animate.set_value(0.0), run_time=0.7)

    # ==========================================================
    # د) ليه؟ u + w = v  ،  s (165.0 -> 232.0)
    # ==========================================================
    _wait_until(scene, t0, T["why"])
    cap.set("ليه الخيوط فكّت في الكرة.. ومفكّتش في النسيج المسطح؟", GOLD_BRIGHT, run_time=0.7)

    _wait_until(scene, t0, T["why2"])
    cap.set("وليه فكّت لما أشد في أي اتجاه غير مسارات الخيوط؟", GOLD_LIGHT, run_time=0.7)

    _wait_until(scene, t0, T["why_explain"])
    cap.set("خليني أشرح لك السبب من على الرسمة اللي قدامك", GOLD_BRIGHT, run_time=0.7)

    kt = ValueTracker(1.0)
    kc = ValueTracker(1.0)
    wang = ValueTracker(np.pi / 2)
    N = 44
    tt = np.linspace(0, 1, N)

    def Wv():
        a = float(wang.get_value())
        return W_LEN * np.array([np.cos(a), np.sin(a)])

    def sph_pt(xy):
        lon, lat = xy[0] / RX, xy[1] / RY
        return CC + RS * np.array([np.cos(lat) * np.sin(lon), -np.cos(lat) * np.cos(lon), np.sin(lat)])

    def v_at(ks):
        ks = np.asarray(ks, float)
        m = float(fab.morph.get_value())
        A3 = np.array([P0[0], P0[1], 0.0])
        B3 = np.array([P0[0] + U0[0] + Wv()[0], P0[1] + U0[1] + Wv()[1], 0.0])
        pl = A3 + ks[..., None] * (B3 - A3)
        if m < 1e-6:
            return pl
        a = (sph_pt(P0) - CC) / RS
        b = (sph_pt(P0 + U0 + Wv()) - CC) / RS
        th = np.arccos(np.clip(a @ b, -1, 1))
        sp = CC + RS * (np.sin((1 - ks) * th)[..., None] * a + np.sin(ks * th)[..., None] * b) / np.sin(th)
        return (1 - m) * pl + m * sp

    def u_pts(k):
        xy = P0[None, :] + (tt * k)[:, None] * U0[None, :]
        return fab.point_ns(xy[:, 0], xy[:, 1], 0.0)

    def w_pts(k):
        st = P0 + k * U0
        xy = st[None, :] + (tt * k)[:, None] * Wv()[None, :]
        return fab.point_ns(xy[:, 0], xy[:, 1], 0.0)

    def v_pts(k):
        return v_at(tt * k)

    def pt_s():
        return v_at(1.0)

    def pt_f1():
        return v_at(float(kc.get_value()))

    def pt_f2():
        xy = P0 + float(kt.get_value()) * (U0 + Wv())
        return fab.point_ns(float(xy[0]), float(xy[1]), 0.0)

    xs_full = np.linspace(-NX * PITCH, NX * PITCH, 120)
    ys_full = np.linspace(-NY * PITCH, NY * PITCH, 80)
    hl_lat = PathLine(scene, lambda: fab.point(xs_full, np.full_like(xs_full, P0[1]), 0.0), UCOL, width=3.0,
                      tip=False, halo=4.0, z=9, gain=0.8)
    hl_mer = PathLine(scene, lambda: fab.point(np.full_like(ys_full, P0[0]), ys_full, 0.0), WCOL, width=3.0,
                      tip=False, halo=4.0, z=9, gain=0.8)
    g_u = PathLine(scene, lambda: u_pts(1.0), UCOL, width=3.0, tip=False, halo=2.0, z=10, gain=0.4)
    g_w = PathLine(scene, lambda: w_pts(1.0), WCOL, width=3.0, tip=False, halo=2.0, z=10, gain=0.4)
    g_v = PathLine(scene, lambda: v_pts(1.0), VCOL, width=3.0, tip=False, halo=2.0, z=10, gain=0.4)
    p_u = PathLine(scene, lambda: u_pts(float(kt.get_value())), UCOL, width=5.5, grow=0.0, z=12)
    p_w = PathLine(scene, lambda: w_pts(float(kt.get_value())), WCOL, width=5.5, grow=0.0, z=12)
    p_v = PathLine(scene, lambda: v_pts(float(kc.get_value())), VCOL, width=5.5, grow=0.0, z=13)
    scene.add(hl_lat, hl_mer, g_u, g_w, g_v, p_u, p_w, p_v)

    layer2 = TagLayer(scene)
    lu = layer2.add_item(lab(r"\mathbf{u}", UCOL), lambda: u_pts(float(kt.get_value()))[N // 2], off=(0.0, -0.42))
    lw = layer2.add_item(lab(r"\mathbf{w}", WCOL), lambda: w_pts(float(kt.get_value()))[int(0.3 * N)], off=(0.45, 0.0))
    lv = layer2.add_item(lab(r"\mathbf{v}", VCOL), lambda: v_pts(float(kc.get_value()))[N // 2], off=(-0.45, 0.28))
    s_mark = layer2.add_item(ring_mark(SCOL, 0.17), pt_s)
    ls = layer2.add_item(lab(r"s", SCOL), pt_s, off=(0.0, 0.5))

    def f_dir():
        a = _scr(scene, pt_f1())[:2] - _scr(scene, pt_f2())[:2]
        n = np.linalg.norm(a)
        return a / n if n > 0.03 else np.array([1.0, 0.0])

    f1_mark = layer2.add_item(ring_mark(F1COL, 0.17), pt_f1)
    f2_mark = layer2.add_item(ring_mark(F2COL, 0.17), pt_f2)
    lf1 = layer2.add_item(lab(r"f_1", F1COL), pt_f1, off=lambda: np.array([*(0.5 * f_dir()), 0.0]))
    lf2 = layer2.add_item(lab(r"f_2", F2COL), pt_f2, off=lambda: np.array([*(-0.5 * f_dir()), 0.0]))
    layer2.refresh()
    scene.add(layer2)

    _wait_until(scene, t0, T["lat_mer"])
    cap.set("خيوط النسيج الكروي مسارات منحنية: دوائر عرضية ودوائر رأسية", GOLD_LIGHT,
            extra=[hl_lat.vis.animate.set_value(1.0), hl_mer.vis.animate.set_value(1.0)], run_time=1.4)

    law_v = _hud(scene, _boxed(mt(r"\mathbf{v}", "=", r"\mathbf{u}", "+", r"\mathbf{w}", size=34,
                                  colors={0: VCOL, 2: UCOL, 4: WCOL}), VCOL, 0.28, 0.14).move_to([3.75, 2.35, 0]), z=100)
    law_v.set_opacity(0)

    _wait_until(scene, t0, T["step_u"])
    cap.set("خطوة على المسار العرضي.. هنسميها u", UCOL,
            extra=[g_u.vis.animate.set_value(1.0), p_u.vis.animate.set_value(1.0), p_u.grow.animate.set_value(1.0),
                   lu.animate.set_value(1.0)], run_time=1.8)

    _wait_until(scene, t0, T["step_w"])
    cap.set("وخطوة على المسار الرأسي.. هنسميها w", WCOL,
            extra=[g_w.vis.animate.set_value(1.0), p_w.vis.animate.set_value(1.0), p_w.grow.animate.set_value(1.0),
                   lw.animate.set_value(1.0)], run_time=1.8)

    _wait_until(scene, t0, T["step_v"])
    cap.set("نوصلهم ببعض.. فيطلع مسار قطري تالت هنسميه v", VCOL,
            extra=[g_v.vis.animate.set_value(1.0), p_v.vis.animate.set_value(1.0), p_v.grow.animate.set_value(1.0),
                   lv.animate.set_value(1.0), hl_lat.vis.animate.set_value(0.0), hl_mer.vis.animate.set_value(0.0)],
            run_time=2.0)

    _wait_until(scene, t0, T["eq_v"])
    cap.set("المسار v = مجموع المسار u و w", VCOL, extra=[law_v.animate.set_opacity(1.0)], run_time=1.0)

    _wait_until(scene, t0, T["pt_s"])
    cap.set("والنقطة اللي بينتهوا عندها هنسميها s", SCOL,
            extra=[s_mark.animate.set_value(1.0), ls.animate.set_value(1.0)], run_time=1.2)
    scene.wait(2.5)
    scene.play(Indicate(s_mark, color=SCOL, scale_factor=1.3), run_time=1.0)

    # ==========================================================
    # هـ) المط: v ← 2v (f1) ، u + w ← 2u + 2w (f2) (232.0 -> 361.0)
    # ==========================================================
    led1 = _hud(scene, _boxed(_fit(mt(r"\mathbf{v}", r"\to", r"2\mathbf{v}", r":\ ", "s", r"\to", "f_1", size=30,
                                      colors={0: VCOL, 2: VCOL, 4: SCOL, 6: F1COL}), 3.6), VCOL, 0.28, 0.13)
                .move_to([3.75, 1.55, 0]), z=100)
    led2 = _hud(scene, _boxed(_fit(mt(r"\mathbf{u}+\mathbf{w}", r"\to", r"2\mathbf{u}+2\mathbf{w}", r":\ ", "s", r"\to",
                                      "f_2", size=30, colors={0: UCOL, 2: UCOL, 4: SCOL, 6: F2COL}), 3.6), UCOL, 0.28, 0.13)
                .move_to([3.75, 0.75, 0]), z=100)
    for m_ in (led1, led2):
        m_.set_opacity(0)

    _wait_until(scene, t0, T["want_2v"])
    cap.set("عايزين نمط النسيج في اتجاه المسار v بحيث يتضاعف مرتين", VCOL,
            extra=[s_mark.animate.set_value(0.45), ls.animate.set_value(0.0)], run_time=1.0)

    _wait_until(scene, t0, T["grow_2v"])
    cap.set("طول المسار v بيزيد تدريجيًا لحد ما يتضاعف ويساوي 2v", VCOL, run_time=0.7)
    scene.play(kc.animate.set_value(2.0), run_time=4.2, rate_func=smooth)

    _wait_until(scene, t0, T["show_f1"])
    cap.set("ونتيجة المط: النقطة s بتتحرك لنقطة جديدة اسمها f1", F1COL, run_time=0.7)
    scene.play(f1_mark.animate.set_value(1.0), lf1.animate.set_value(1.0), led1.animate.set_opacity(1.0), run_time=1.4)

    _wait_until(scene, t0, T["elastic_same"])
    cap.set("لأن مرونة الخيوط واحدة.. الخيوط العرضية والطولية تتمدد بنفس الطريقة", UCOL, run_time=0.7)
    scene.play(Indicate(p_u, color=UCOL), Indicate(p_w, color=WCOL), run_time=1.6)

    _wait_until(scene, t0, T["grow_2uw"])
    cap.set("فـ u و w يتمددوا للضعف.. ويتضاعف المسار u + w بالكامل", UCOL, run_time=0.7)
    scene.play(kt.animate.set_value(2.0), f2_mark.animate.set_value(1.0), lf2.animate.set_value(1.0),
               led2.animate.set_opacity(1.0), run_time=4.5, rate_func=smooth)

    _wait_until(scene, t0, T["s_bound"])
    cap.set("لكن s جزء من الخيوط.. فلازم تتحرك مع المسار u + w بس", F2COL, run_time=0.7)
    scene.play(Indicate(f2_mark, color=F2COL, scale_factor=1.3), run_time=1.4)

    _wait_until(scene, t0, T["s_not_v"])
    cap.set("تتحرك مع u + w.. مش في اتجاه المسار v !", F2COL, run_time=0.7)
    scene.play(Indicate(p_u, color=UCOL), Indicate(p_w, color=WCOL), run_time=1.6)

    gap = PathLine(scene, lambda: np.stack([pt_f1(), pt_f2()]), ERR_RED, width=4.5, tip=False, halo=7.0, z=15)
    pulse_t = [0.0]

    def gap_pulse(m, dt):
        pulse_t[0] += dt
        m.gain = 0.7 + 0.3 * np.sin(5.0 * pulse_t[0])

    gap.add_updater(gap_pulse)
    scene.add(gap)
    crk2 = ValueTracker(0.0)
    cracks2 = CrackSet(scene, lambda: 0.5 * (pt_f1() + pt_f2()), crk2, seed=11, n=10)
    scene.add(cracks2)
    led3 = _hud(scene, _boxed(mt("f_1", r"\neq", "f_2", size=40, colors={0: F1COL, 2: F2COL}), ERR_RED, 0.3, 0.15)
                .move_to([3.75, -1.6, 0]), z=100)
    led3.set_opacity(0)

    _wait_until(scene, t0, T["f1_neq_f2"])
    cap.set("وبسبب انحناء الخيوط: s بتروح لنقطة تانية f2 غير f1 !", ERR_RED,
            extra=[gap.vis.animate.set_value(1.0), led3.animate.set_opacity(1.0)], run_time=1.8)

    _wait_until(scene, t0, T["rift_open"])
    A_, B_ = pt_f1(), pt_f2()
    mid_ = 0.5 * (A_ + B_)
    n0_ = (mid_ - CC) / np.linalg.norm(mid_ - CC)
    t_ = (B_ - A_) - ((B_ - A_) @ n0_) * n0_
    fab.rc = n0_
    fab.rd3 = t_ / np.linalg.norm(t_)
    cap.set("تداخل المسارين يترجم عمليًا إلى تشوهات وقطع في خيوط النسيج", ERR_RED,
            extra=[fab.tear.animate.set_value(1.0), gap.vis.animate.set_value(0.35)], run_time=1.0)
    scene.move_camera(zoom=1.7, frame_center=mid_ + np.array([1.0, 0.0, 0.0]), run_time=4.2)

    _wait_until(scene, t0, T["rift_orbit"])
    scene.move_camera(phi=34 * DEGREES, added_anims=[
        UpdateFromAlphaFunc(scene.camera.theta_tracker, lambda m, al: m.set_value(THETA + 0.45 * al))],
        run_time=3.8, rate_func=smooth)
    scene.wait(1.2)
    scene.move_camera(phi=PHI_SPH, added_anims=[
        UpdateFromAlphaFunc(scene.camera.theta_tracker, lambda m, al: m.set_value(THETA + 0.45 * (1 - al)))],
        run_time=3.8, rate_func=smooth)

    # ==========================================================
    # و) المسطح: f1 = f2 في أي اتجاه (361.0 -> 402.4)
    # ==========================================================
    chip_eq = _hud(scene, _boxed(VGroup(check_icon(TEAL), mt("f_1", "=", "f_2", size=40, colors={0: F1COL, 2: F2COL}))
                                 .arrange(LEFT, buff=0.3), TEAL, 0.3, 0.15).move_to([3.75, -1.6, 0]), z=100)
    chip_eq.set_opacity(0)

    _wait_until(scene, t0, T["back_flat"])
    cap.set("أما النسيج المسطح.. فخيوطه مفرودة ومستقيمة", TEAL,
            extra=[crk2.animate.set_value(0.0), led3.animate.set_opacity(0.0)], run_time=1.0)
    scene.move_camera(phi=PHI_FLAT, zoom=1.0, frame_center=np.array([0.0, 0.0, 0.0]),
                      added_anims=[swing(scene, -0.75), fab.tear.animate.set_value(0.0),
                                   fab.morph.animate.set_value(0.0),
                                   UpdateFromAlphaFunc(fab.rip, lambda m, a: m.set_value(np.sin(np.pi * a))),
                                   fab.fo.animate.set_value(0.6),
                                   FadeOut(VGroup(led1, led2, law_v))],
                      run_time=6.0, rate_func=smooth)
    fab.rd3 = None
    fab.rc = np.array([0.0, -1.0, 0.0])
    gap.clear_updaters()
    scene.play(FadeOut(gap), run_time=0.5)

    fab.cen = P0.copy()

    def v_ang():
        w_ = Wv()
        return float(np.arctan2(w_[1] + U0[1], w_[0] + U0[0]))

    fab.pang.set_value(v_ang())
    pang_upd = lambda m: m.pang.set_value(v_ang())
    fab.add_updater(pang_upd)
    kc.set_value(2.0)
    kt.set_value(2.0)
    fab.pull.set_value(1.0)

    def _breathe_f(m, al):
        p = 1.0 - np.sin(np.pi * al)
        m.set_value(p)
        kc.set_value(1.0 + p)
        kt.set_value(1.0 + p)

    def breathe():
        return UpdateFromAlphaFunc(fab.pull, _breathe_f)

    _wait_until(scene, t0, T["flat_match"])
    cap.set("مهما مدّيت v أو u + w.. بتلاقي إن f1 و f2 نفس النقطة بالظبط", TEAL,
            extra=[chip_eq.animate.set_opacity(1.0)], run_time=0.7)
    scene.play(breathe(), run_time=2.8, rate_func=smooth)

    _wait_until(scene, t0, T["flat_free"])
    cap.set("تمدد المحصلة بيتطابق 100% مع تمدد الخيوط.. في أي اتجاه بدون قطع", TEAL, run_time=0.7)
    scene.play(wang.animate.set_value(np.radians(40)), breathe(), run_time=2.4, rate_func=smooth)
    scene.play(wang.animate.set_value(np.radians(140)), breathe(), run_time=3.0, rate_func=smooth)
    scene.play(wang.animate.set_value(np.pi / 2), breathe(), run_time=2.0, rate_func=smooth)
    fab.remove_updater(pang_upd)

    dead = (p_u, p_w, p_v, g_u, g_w, g_v, hl_lat, hl_mer, layer2, ar_p, ar_m, cracks2, rift)
    for m_ in dead:
        m_.clear_updaters()
    scene.play(FadeOut(Group(p_u, p_w, p_v, g_u, g_w, g_v, hl_lat, hl_mer, layer2, ar_p, ar_m, cracks2, chip_eq)),
               fab.fo.animate.set_value(0.35), fab.pull.animate.set_value(0.0), run_time=1.0)
    scene.remove(*dead)

    # ==========================================================
    # ز) الصيغة والاسم + مركبات المتجه (402.4 -> 468.2)
    # ==========================================================
    _wait_until(scene, t0, T["law"])
    cap.set("والشرط اللي بيضمن إن المشاكل دي متحصلش بنكتبه رياضيًا بالشكل ده:", GOLD_BRIGHT, run_time=0.7)
    law = _hud(scene, mt("c", "(", r"\mathbf{u}", "+", r"\mathbf{w}", ")", "=", "c", r"\mathbf{u}", "+", "c", r"\mathbf{w}",
                         size=70, colors={0: CCOL, 2: UCOL, 4: WCOL, 7: CCOL, 8: UCOL, 10: CCOL, 11: WCOL})
               .move_to([-0.3, 0.9, 0]), z=100)
    law_box = _hud(scene, SurroundingRectangle(law, color=GOLD_BRIGHT, buff=0.28, corner_radius=0.16, stroke_width=2.4), z=100)
    nm1 = _hud(scene, _chip("شرط توزيع الضرب القياسي على جمع المتجهات", GOLD_BRIGHT, 26, pad_x=0.35, pad_y=0.14), z=100)
    nm2 = _hud(scene, _chip("شرط الاستقلال عن البنية", GOLD_LIGHT, 26, pad_x=0.35, pad_y=0.14), z=100)
    VGroup(nm1, nm2).arrange(DOWN, buff=0.25).move_to([-0.3, -1.45, 0])
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in law], lag_ratio=0.12), Create(law_box), run_time=2.6)

    _wait_until(scene, t0, T["law_nm1"])
    cap.set("اسمه: شرط توزيع الضرب القياسي على جمع المتجهات", GOLD_BRIGHT,
            extra=[FadeIn(nm1, shift=UP * 0.1)], run_time=0.8)

    _wait_until(scene, t0, T["law_nm2"])
    cap.set("وتقدر تسميه: شرط الاستقلال عن البنية", GOLD_LIGHT,
            extra=[FadeIn(nm2, shift=UP * 0.1)], run_time=0.8)

    _wait_until(scene, t0, T["comp_card"])
    scene.play(FadeOut(Group(law, law_box, nm1, nm2)), run_time=0.7)
    card = _card(scene, width=9.8, height=5.3, center=[-0.2, 0.3, 0], title="نوصل لمركبات المتجه", title_font_size=20)
    scene.play(card.animate_shell(run_time=1.1, show_reflection=False))
    r1 = mt(r"\mathbf{v}", "=", r"\mathbf{u}", "+", r"\mathbf{w}", size=40, colors={0: VCOL, 2: UCOL, 4: WCOL})
    r2 = mt("c", r"\mathbf{v}", "=", "c", "(", r"\mathbf{u}", "+", r"\mathbf{w}", ")", "=", "c", r"\mathbf{u}", "+", "c",
            r"\mathbf{w}", size=40, colors={0: CCOL, 1: VCOL, 3: CCOL, 5: UCOL, 7: WCOL, 10: CCOL, 11: UCOL, 13: CCOL, 14: WCOL})
    r3 = mt(r"\mathbf{u}", "=", "v_1", r"\mathbf{e}_1", r",\quad", r"\mathbf{w}", "=", "v_2", r"\mathbf{e}_2", size=40,
            colors={0: UCOL, 3: E1COL, 5: WCOL, 8: E2COL})
    r4 = mt("c", r"\mathbf{v}", "=", "c", "(", "v_1", r"\mathbf{e}_1", ")", "+", "c", "(", "v_2", r"\mathbf{e}_2", ")",
            size=44, colors={0: CCOL, 1: VCOL, 3: CCOL, 6: E1COL, 9: CCOL, 12: E2COL})
    rows = VGroup(r1, r2, r3, r4)
    for r in rows:
        _fit(r, 8.8)
    ys = [1.65, 0.8, -0.05, -0.9]
    for r, y in zip(rows, ys):
        r.move_to([-0.2, y, 0])
    _hud(scene, rows, z=100)
    cap.set("وزي ما قولنا: مجموع u + w بيساوي v", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(r1, shift=UP * 0.08), run_time=1.0)

    _wait_until(scene, t0, T["comp_r2"])
    cap.set("فنقدر نقول: cv = c(u + w)", CCOL, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r2[:9]], lag_ratio=0.08), run_time=1.4)

    _wait_until(scene, t0, T["comp_r2_dist"])
    cap.set("ولما نوزع c جوه الأقواس: هيساوي cu + cw", CCOL, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r2[9:]], lag_ratio=0.08), run_time=1.4)

    _wait_until(scene, t0, T["comp_r3"])
    cap.set("ولو افترضنا u = v1e1 و w = v2e2", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(r3, shift=UP * 0.08), run_time=1.4)

    _wait_until(scene, t0, T["comp_r4"])
    cap.set("فنقدر نكتب cv بالشكل ده:", GOLD_BRIGHT, run_time=0.7)
    scene.play(FadeIn(r4, shift=UP * 0.08), run_time=1.8)
    sr = _hud(scene, SurroundingRectangle(r4, color=GOLD_BRIGHT, buff=0.15, corner_radius=0.12, stroke_width=2.4), z=100)
    scene.play(Create(sr), run_time=0.8)

    _wait_until(scene, t0, T["comp_done"])
    cap.set("بكده قدرنا نوزع الرقم c على عناصر المتجه v", GOLD_BRIGHT, run_time=0.7)
    scene.play(Indicate(r4, color=GOLD_BRIGHT), run_time=1.2)

    _wait_until(scene, t0, T["comp_lock"])
    lk_txt = _fit(_ar("باقي نضرب c في المركبات.. وده الشرط الجاي", 20, STONE_AXIS, True), 6.6)
    lk = _hud(scene, VGroup(lock_icon(s=1.1), lk_txt).arrange(LEFT, buff=0.25).move_to([-0.2, -1.85, 0]), z=100)
    cap.set("باقي بس نضرب c في مركبات المتجه v", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(lk, shift=UP * 0.08), run_time=0.8)

    # ==========================================================
    # ح) جسر + تنظيف مع نهاية الكلام (468.2 -> 472.5)
    # ==========================================================
    _wait_until(scene, t0, T["bridge"])
    scene.play(FadeOut(Group(card, rows, sr, lk)), run_time=0.7)
    cap.set("وده اللي هبدأ أشرحه في الشرط الجاي!", GOLD_BRIGHT,
            extra=[sb.prog.animate.set_value(2.0), sb.tagv.animate.set_value(1.0)], run_time=0.8)

    _wait_until(scene, t0, T["close"])
    cap.clear(run_time=0.5)
    others = [m for m in scene.mobjects if m not in (fab, win)]
    for m in others:
        m.clear_updaters()
    scene.move_camera(
        phi=0, theta=-90 * DEGREES,
        added_anims=[win.k.animate.set_value(0.0), FadeOut(Group(*others))],
        run_time=1.4,
    )
    scene.play(FadeOut(win), run_time=0.4)
    scene.clear()
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    _wait_until(scene, t0, T["end"])



class Dev(ThreeDScene):
    def construct(self):
        play_scene05(self)