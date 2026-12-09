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
from channel.latex import mach_math_template
from common.mobjects.card import MachCard
from common.mobjects.fabric3d import MachFabric3D, make_window, segments_to_cubics
from episode_06_common import (
    ERR_RED,
    _ar, _tex, _boxed, _chip, _fit, _Cap, _wait_until,
    _hud, _scr, soft_band, ring_pulse, LiveNumber, PlaneThread, ConditionsSidebar,
    play_chapter_title, mt, _card, check_icon, warn_icon, lock_icon,
)

# الحلقة 06 — المشهد 4: الحفاظ على الهوية (والبقاء في نفس الفضاء)   [شرط الإغلاق على الضرب]
#   الفكرة: الخيط حزمة ألياف ← الخامة (قطن) لازم تفضل زي ما هي مهما مطّيناه أو ضغطناه.
#   1) سحر مش طبيعي: قطن ← صوف  2) السلوك الصح  3) أربع خامات (مسافات/دوال/مصفوفات/كثيرات حدود)
#   4) الاسم والصيغة وربطها بشرط الجمع  5) الصيغة العامة + قفل التوزيع (الشرط التالت)
#   FAST=1  → معاينة سريعة

FAST = bool(os.environ.get("FAST"))

PHI = 62 * DEGREES
PHI_PLANE = 28 * DEGREES
THETA = -90 * DEGREES
S = 0.65                    # وحدة المستوى في آخر جزء (زي المشهد 3)

COTTON = "#F4EBD0"
WOOL = "#B0527E"
CCOL = TEAL
VCOL = COPPER_TERRA
REVERSE_C = "#B58CF0"
COMP = "#E58BBF"            # مركّبات المتجه v1 .. vn (وردي)
BASE = "#6FA8FF"            # متجهات الأساس e1 .. en (أزرق)

T = {
    "open": 4.0,           # فتح النافذة بعد عنوان المشهد مباشرة (4.0s)
    "imagine": 8.8,        # "والمكان أو الفضاء ده مش شرط يكون فضاء فيزيائي..."
    "fabric_mat": 18.2,    # "والفضاء ده بيتكون من مادة أو نسيج معين..."
    "list": 33.2,          # "واللي هيساعدنا... هي قايمة فيها خمس شروط"
    "list_scan": 39.2,     # "ومع كل شرط بيحققه الفضاء ده..."
    "cotton": 49.0,        # "وأول شرط في القايمة... بيحافظ على خامة نسيجه"
    "cotton_test": 55.5,   # "تحت تأثير التمدد أو الانكماش"
    "cotton_keep": 62.2,   # "يعني لو مسكت أي جزء أو خيط... المفروض ميتحولش"
    "magic": 74.0,         # "الموضوع عامل بالظبط كأنك ماسك حتة قماش من القطن..."
    "magic_wool": 78.5,    # "اتحولت في إيدك لحتة قماش من الصوف"
    "magic_warn": 84.8,    # "فإنت هنا من نفسك هتحس إن الموضوع كأنه فيه سحر..."
    "right": 93.2,         # "أهو المتجه... مينفعش يكون بيتصرف بنفس طريقة القماش الغريبة دي"
    "right_keep": 102.4,   # "ولازم خامة المتجه ونوعيته تكون ثابتة..."
    "tiles": 115.8,        # "يعني لو عندي متجه بيعبر عن مسافة..."
    "tiles_dist": 119.5,   # حركة المسافة + شارة "لسه مسافة"
    "tiles_sweep": 128.0,  # "ونفس الكلام... الدوال، أو المصفوفات، أو كثيرات حدود"
    "naming": 141.0,       # "اسمه الرياضي هو شرط الإغلاق على عملية الضرب"
    "aliases": 151.5,      # "وإنت تقدر تسميه شرط الحفاظ على الهوية، أو شرط البقاء في نفس الفضاء"
    "naming_out": 157.5,
    "cards": 159.2,        # "والشرط ده هو هو بالظبط نفس شرط الإغلاق... الحلقة اللي فاتت"
    "card_add": 172.8,     # "يعني في الحلقة اللي فاتت كان شرط الإغلاق بيحكم الجمع..."
    "card_mul": 186.4,     # "أما في الحلقة دي، فشرط الإغلاق بيحكم عملية ضرب المتجه..."
    "formula_cv": 201.6,   # "وشرط الإغلاق ده بنكتبه رياضياً بالشكل ده:" (+ وقفة 209.2)
    "formula_read": 209.2, # "والصيغة دي معناها الرياضي إن حاصل ضرب الرقم c في المتجه v..."
    "general": 219.2,      # "طيب، كل اللي أنا حكيته ده معناه... لو عندي متجه بالشكل ده:"
    "general_cv": 228.5,   # "بعدين ضربت المتجه v في رقم قياسي c بالشكل ده:"
    "general_in": 233.5,   # "فلازم ناتج عملية الضرب دي، اللي هو cv، يكون في نفس الفضاء"
    "lock_dist": 242.0,    # "إنت هنا ممكن تقول إننا المفروض ندخل الرقم c جوه الأقواس ونوزعه..."
    "lock_comp": 256.2,    # "بعدين نضرب الرقم c في مركبة كل عنصر..."
    "lock": 269.6,         # "لكن أنا مش هعمل كده هنا، لأن التوزيع ده هو تاني شرط..."
    "lock3": 281.0,        # "وعملية ضرب الرقم c في مركبات كل عنصر ده الشرط التالت"
    "bridge": 287.2,       # "عشان كده أنا هبدأ دلوقتي في شرح شرط توزيع الرقم القياسي"
    "close": 290.0,        # قفل النافذة عشان تقفل مع نهاية الكلام (292.4)
    "end": 293.0,
}


# ==============================================================
# حزمة ألياف = خيط بخامة. mat: 0 قطن (رفيع فاتح مستقيم) → 1 صوف (سميك غامق ملتف)
# point_fn(x, y) → نقط (N,3) (على النسيج أو على الشاشة)
# ==============================================================
class FiberBundle(VGroup):
    """
    خيط = حبل من ألياف.
      قطن (mat=0): 7 ألياف رفيعة فاتحة بتتعرج وتتشابك بنعومة + زغب (شعيرات قصيرة) حوالين الخيط.
      صوف (mat=1): نفس الألياف بتتحول لحبل مفتول سميك غامق (لفّات حلزونية واضحة) وزغب أقصر.
    """
    NS = 7
    NH = 34
    COT = ("#F4EBD0", "#FFF9E6", "#E8DCB8", "#FBF3DA", "#EADFBF", "#FFFDF2", "#EFE4C4")
    WOL = ("#B0527E", "#CF7AA4", "#8C3A62", "#C0638F", "#9B4570", "#D98BB0", "#A44A77")

    def __init__(self, point_fn, start, direction, ctrk, mat, vis, scale=1.0, tip=True, n=52, width=1.0):
        super().__init__()
        self.pf, self.x0, self.y0 = point_fn, float(start[0]), float(start[1])
        self.dx, self.dy = float(direction[0]), float(direction[1])
        self.ctrk, self.mat, self.vis = ctrk, mat, vis
        self.fs, self.tip_on, self.n, self.wd = scale, tip, n, width
        rng = np.random.RandomState(7)
        self.h_s = np.sort(rng.uniform(0.03, 0.97, self.NH))
        self.h_side = rng.uniform(-1, 1, self.NH)
        self.h_ang = rng.uniform(0.45, 1.25, self.NH) * rng.choice([-1, 1], self.NH)
        self.h_len = rng.uniform(0.04, 0.1, self.NH)
        self.k_f = rng.uniform(8.0, 16.0, self.NS)
        self.k_p = rng.uniform(0, 2 * np.pi, self.NS)
        self.halo = VMobject()
        self.strands = [VMobject() for _ in range(self.NS)]
        self.fuzz = VMobject()
        self.tipm = VMobject()
        self.add(self.halo, *self.strands, self.fuzz, self.tipm)
        for m in (self.halo, *self.strands, self.fuzz, self.tipm):
            m.set_fill(opacity=0)
        self.update_geometry()
        self.add_updater(lambda m: m.update_geometry())

    def update_geometry(self):
        c = float(self.ctrk.get_value())
        m = float(np.clip(self.mat.get_value(), 0, 1))
        a = float(self.vis.get_value())
        fs = self.fs
        col = interpolate_color(ManimColor(self.COT[0]), ManimColor(self.WOL[0]), m)
        s = np.linspace(0, 1, self.n) * c
        X = self.x0 + s * self.dx
        Y = self.y0 + s * self.dy
        L = max(np.hypot(self.dx, self.dy), 1e-6)
        tx, ty = self.dx / L, self.dy / L
        nx, ny = -ty, tx
        arcl = np.abs(s) * L
        NS = self.NS
        sepc = 0.028 * fs
        for k, sm in enumerate(self.strands):
            cot = (k - (NS - 1) / 2) * sepc + 0.022 * fs * np.sin(self.k_f[k] * arcl + self.k_p[k])
            wol = 0.085 * fs * np.sin(6.5 * arcl + 2 * np.pi * k / NS)
            off = (1 - m) * cot + m * wol
            P = self.pf(X + nx * off, Y + ny * off)
            sm.set_points_as_corners(P)
            cc = interpolate_color(ManimColor(self.COT[k]), ManimColor(self.WOL[k]), m)
            sm.set_stroke(cc, (1.25 + 1.9 * m) * fs * self.wd, a * (0.8 + 0.2 * (k % 2)))
        Pc = self.pf(X, Y)
        self.halo.set_points_as_corners(Pc)
        self.halo.set_stroke(col, (8 + 6 * m) * fs * self.wd, 0.10 * a)
        # زغب: شعيرات قصيرة
        hs = self.h_s * c
        Xh = self.x0 + hs * self.dx + nx * self.h_side * (0.05 + 0.03 * m) * fs
        Yh = self.y0 + hs * self.dy + ny * self.h_side * (0.05 + 0.03 * m) * fs
        sg = 1.0 if c >= 0 else -1.0
        ca, sa = np.cos(self.h_ang), np.sin(self.h_ang)
        hl = self.h_len * fs * (1.0 - 0.45 * m)
        Xe = Xh + hl * (sg * tx * ca + nx * sa)
        Ye = Yh + hl * (sg * ty * ca + ny * sa)
        A_, B_ = self.pf(Xh, Yh), self.pf(Xe, Ye)
        self.fuzz.set_points(segments_to_cubics(A_, B_))
        self.fuzz.set_fill(opacity=0)
        self.fuzz.set_stroke(interpolate_color(ManimColor(self.COT[1]), ManimColor(self.WOL[1]), m),
                             1.0 * fs * self.wd, 0.7 * a * float(np.clip(abs(c) / 0.25, 0, 1)))
        if self.tip_on and len(Pc) > 3:
            tang = Pc[-1] - Pc[-3]
            nt = np.linalg.norm(tang)
            tang = tang / nt if nt > 1e-9 else np.array([1.0, 0.0, 0.0])
            side = np.cross(tang, np.array([0.0, 0.0, 1.0]))
            side = side / max(np.linalg.norm(side), 1e-9)
            total = float(np.linalg.norm(Pc[-1] - Pc[0]))
            ln = min(0.22, 0.7 * max(total, 1e-6))
            hw = 0.075 * min(1.0, ln / 0.22)
            base = Pc[-1] - ln * tang
            self.tipm.set_points_as_corners([Pc[-1], base + hw * side, base - hw * side, Pc[-1]])
            self.tipm.set_fill(col, a)
            self.tipm.set_stroke(col, 1.0, a)
        return self


# ==============================================================
def play_scene04(scene):
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene)

    fab = MachFabric3D(nx=17, ny=10, nz=2, pitch=0.5, samples=12 if FAST else 16, width=0.85, center_dip=0.55,
                       edge_w=8.5)
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.75)     # كثافة ووضوح الشبكة كاملين من أول ظهور
    fab.amp.set_value(0.0)
    fab.well.set_value(0.0)
    win = _hud(scene, make_window(), z=50)

    # ==========================================================
    # أ) العنوان المنفصل في أول 4 ثواني ثم النافذة
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل الرابع", "الحفاظ على الهوية\n(والبقاء في نفس الفضاء)",
        k_in=0.5, t_in=0.7, hold=1.6, t_out=0.8,
    )

    _wait_until(scene, t0, T["open"])
    scene.set_camera_orientation(phi=PHI, theta=THETA)
    scene.add(fab, win)
    scene.bring_to_front(title)
    scene.wait(0.1)            # إطار واحد عشان مصفوفة الكاميرا تتحدّث قبل ما النسيج يتبني (وإلا الإضاءة بتتبني على زاوية قديمة وبتقفز بعدين)
    fab._rebuild()
    scene.play(
        win.k.animate.set_value(1.0),
        title.animate.move_to([win.FULL_W / 2 - 0.22, win.FULL_H / 2 - 0.26, 0], aligned_edge=UR),
        run_time=2.5,
    )
    cap.set("تخيل إن في مكان أو فضاء معين..", run_time=0.7)

    sb = ConditionsSidebar(scene)
    scene.add(sb)

    # ==========================================================
    # ب) فضاء خيالي + قايمة الشروط الخمسة (8.8 -> 49.0)
    # ==========================================================
    _wait_until(scene, t0, T["imagine"])
    cap.set("مش شرط يكون فضاء فيزيائي.. مجرد مكان خيالي في عقولنا", run_time=0.7)
    scene.wait(1.5)

    _wait_until(scene, t0, T["fabric_mat"])
    cap.set("بيتكون من نسيج معين.. عايزين نعرف خامته وطبيعته بيتصرف إزاي", run_time=0.7)
    scene.play(fab.amp.animate.set_value(0.14), run_time=2.2, rate_func=smooth)
    scene.play(fab.amp.animate.set_value(0.0), run_time=2.0, rate_func=smooth)

    _wait_until(scene, t0, T["list"])
    cap.set("واللي هيساعدنا قايمة فيها 5 شروط", GOLD_BRIGHT,
            extra=[sb.vis.animate.set_value(1.0), sb.tagv.animate.set_value(1.0)], run_time=0.8)
    scene.play(sb.prog.animate.set_value(0.0), run_time=0.5)

    _wait_until(scene, t0, T["list_scan"])
    cap.set("كل شرط بيحققه الفضاء.. بيكشف لنا معلومة عن خامته", GOLD_LIGHT, run_time=0.7)
    for i in range(1, 5):
        scene.play(sb.prog.animate.set_value(float(i)), run_time=0.9, rate_func=smooth)
        scene.wait(0.6)
    scene.play(sb.prog.animate.set_value(0.0), sb.tagv.animate.set_value(0.0), run_time=1.2, rate_func=smooth)

    # ==========================================================
    # ج) خيط قطن + عدسة تكبير (49.0 -> 74.0)
    # ==========================================================
    _wait_until(scene, t0, T["cotton"])
    y_line = float(_scr(scene, fab.point(0.0, 0.0))[1])
    band = soft_band(scene, y=y_line, h=1.7)
    c = ValueTracker(0.0)
    mat = ValueTracker(0.0)
    tvis = ValueTracker(0.0)
    thread = FiberBundle(lambda x, y: fab.point(x, y, 0.05), (-0.8, 0.0), (2.0, 0.0), c, mat, tvis)
    thread.set_z_index(12)
    scene.add(thread)

    LX, LY, LR = -4.75, 1.55, 1.05
    lens_bg = Circle(radius=LR, stroke_width=0, fill_color="#0E0B06", fill_opacity=0.94).move_to([LX, LY, 0])
    lens_rim = Circle(radius=LR, stroke_width=2.6, stroke_color=GOLD_LIGHT).move_to([LX, LY, 0])
    lens_rim.set_fill(opacity=0)
    lens_ring = Circle(radius=LR + 0.09, stroke_width=1.0, stroke_color=GOLD_MUTED).move_to([LX, LY, 0])
    lens_ring.set_fill(opacity=0)
    lone = ValueTracker(1.0)
    lens_fib = FiberBundle(lambda x, y: np.stack([LX + x, LY + y, np.zeros_like(x + y)], -1),
                           (-0.62, 0.0), (1.24, 0.0), lone, mat, tvis, scale=2.2, tip=False, n=30)
    lens_g = VGroup(lens_bg, lens_fib, lens_rim, lens_ring)
    _hud(scene, lens_g, z=60)
    lens_bg.set_z_index(60)
    lens_fib.set_z_index(62)
    lens_rim.set_z_index(63)
    lens_ring.set_z_index(63)
    lens_tag_c = _hud(scene, _chip("ألياف قطن", COTTON, 20, pad_x=0.2, pad_y=0.1).move_to([LX, LY - LR - 0.66, 0]), z=100)
    lens_tag_w = _hud(scene, _chip("ألياف صوف", WOOL, 20, pad_x=0.2, pad_y=0.1).move_to([LX, LY - LR - 0.66, 0]), z=100)
    lens_tag_w.set_opacity(0)

    tag_c = _hud(scene, _chip("خيط قطن", COTTON, 24, pad_x=0.25, pad_y=0.12), z=100)
    tag_w = _hud(scene, _chip("خيط صوف", WOOL, 24, pad_x=0.25, pad_y=0.12), z=100)
    tag_vis = ValueTracker(0.0)
    tag_last = {}
    tags_g = VGroup(tag_c, tag_w)

    def tags_upd(_m):
        cc = float(c.get_value())
        p = _scr(scene, fab.point(-0.8 + 1.0 * cc, 0.0))
        for ch, wgt in ((tag_c, 1.0 - float(mat.get_value())), (tag_w, float(mat.get_value()))):
            ch.move_to([float(np.clip(p[0], -4.2, 4.6)), p[1] + 0.9, 0])
            a = round(wgt * float(tag_vis.get_value()), 3)
            if tag_last.get(id(ch)) != a:
                ch.set_opacity(a)
                tag_last[id(ch)] = a

    tags_g.add_updater(tags_upd)
    scene.add(tags_g)

    def lens_upd(_m):
        w = round(float(mat.get_value()), 3)
        va = float(tvis.get_value())
        lens_tag_c.set_opacity((1 - w) * va)
        lens_tag_w.set_opacity(w * va)

    lens_holder = Mobject()
    lens_holder.add_updater(lens_upd)
    scene.add(lens_fib, lens_tag_c, lens_tag_w, lens_holder)

    cap.set("أول شرط: الفضاء يحافظ على خامة نسيجه تحت التمدد والانكماش", GOLD_BRIGHT,
            extra=[FadeIn(band)], run_time=0.8)
    scene.play(tvis.animate.set_value(1.0), c.animate.set_value(1.0), tag_vis.animate.set_value(1.0),
               FadeIn(lens_bg), FadeIn(lens_rim), FadeIn(lens_ring), run_time=2.0, rate_func=smooth)

    _wait_until(scene, t0, T["cotton_test"])
    for val, rt in ((1.5, 1.6), (0.65, 1.6), (1.0, 1.2)):
        scene.play(c.animate.set_value(val), run_time=rt, rate_func=smooth)

    _wait_until(scene, t0, T["cotton_keep"])
    cap.set("لو مسكت خيط ومطّيته أو ضغطته.. المفروض ميتحولش لخيط من نوع تاني", run_time=0.7)
    for val, rt in ((1.8, 1.5), (0.55, 1.5), (1.0, 1.2)):
        scene.play(c.animate.set_value(val), run_time=rt, rate_func=smooth)

    # ==========================================================
    # د) السحر: قطن يتحول لصوف (74.0 -> 93.2)
    # ==========================================================
    _wait_until(scene, t0, T["magic"])
    cap.set("زي ما تمسك حتة قماش قطن.. تشدها فتتحول في إيدك لصوف!", WOOL, run_time=0.7)
    warn = _hud(scene, _boxed(VGroup(warn_icon(), _ar("مش طبيعي!", 26, ERR_RED, True)).arrange(LEFT, buff=0.2),
                              ERR_RED, 0.3, 0.14).move_to([0.2, 1.95, 0]), z=100)
    scene.play(c.animate.set_value(2.0), run_time=1.6, rate_func=smooth)

    _wait_until(scene, t0, T["magic_wool"])
    ring, rk = ring_pulse(scene, fab, (-0.8 + 2.0, 0.0), WOOL, r_max=1.0, w=5.0)
    scene.play(mat.animate.set_value(1.0), rk.animate.set_value(1.0), run_time=1.8, rate_func=smooth)
    ring.clear_updaters()
    scene.remove(ring)

    _wait_until(scene, t0, T["magic_warn"])
    cap.set("هتحس إن فيه سحر.. والموقف ده مش طبيعي إنه يحصل", ERR_RED, run_time=0.7)
    scene.play(FadeIn(warn, scale=0.9), run_time=0.8)
    scene.play(Indicate(warn, color=ERR_RED), run_time=1.2)
    scene.wait(2.0)
    scene.play(c.animate.set_value(1.0), mat.animate.set_value(0.0), FadeOut(warn), run_time=1.6, rate_func=smooth)

    # ==========================================================
    # هـ) السلوك الصح: الخامة ثابتة (93.2 -> 115.8)
    # ==========================================================
    _wait_until(scene, t0, T["right"])
    cap.set("المتجه هو خيط فضاء المتجهات.. مينفعش يتصرف بالطريقة الغريبة دي", TEAL, run_time=0.7)
    okc = _hud(scene, _boxed(VGroup(check_icon(), _ar("نفس الخامة.. مهما مطّيت أو ضغطت", 24, TEAL, True))
                             .arrange(LEFT, buff=0.25), TEAL, 0.3, 0.14).move_to([0.2, 1.95, 0]), z=100)
    scene.play(FadeIn(okc, shift=UP * 0.1), run_time=0.7)

    _wait_until(scene, t0, T["right_keep"])
    cap.set("لازم خامة المتجه تفضل ثابتة تحت التمدد والانكماش", TEAL, run_time=0.7)
    for val in (2.5, 0.4, -1.5, 1.0):
        scene.play(c.animate.set_value(val), run_time=1.5, rate_func=smooth)
        scene.wait(0.5)

    # ==========================================================
    # و) أربع خامات في بلاطات (115.8 -> 141.0)
    # ==========================================================
    _wait_until(scene, t0, T["tiles"])
    cap.set("لو المتجه بيعبر عن مسافة.. لازم الناتج يفضل مسافة", GOLD_BRIGHT,
            extra=[tvis.animate.set_value(0.0), tag_vis.animate.set_value(0.0), FadeOut(okc), FadeOut(band),
                   FadeOut(VGroup(lens_bg, lens_rim, lens_ring))], run_time=0.9)
    for m in (thread, lens_fib, lens_holder, tags_g):
        m.clear_updaters()
    scene.remove(thread, tags_g, lens_fib, lens_holder, lens_tag_c, lens_tag_w)

    kc = ValueTracker(1.0)
    specs = [("مسافات", (-2.25, 1.6)), ("دوال", (2.25, 1.6)), ("مصفوفات", (-2.25, -1.05)), ("كثيرات حدود", (2.25, -1.05))]
    cards, contents, lives = [], [], []

    def LN(fn, x, y, size=30, color=GOLD_BRIGHT):
        ln = LiveNumber(fn, size=size, color=color, decimals=1, int_slots=2, trim=True, center=True)
        ln.org = np.array([x, y - ln.dh / 2, 0.0])
        _hud(scene, ln, z=100)
        scene.add(ln)
        lives.append(ln)
        return ln

    for name, (cx, cy) in specs:
        card = _card(scene, width=4.2, height=2.5, center=[cx, cy, 0], title=name, title_font_size=20)
        cards.append(card)

    # --- مسافة ---
    cx, cy = specs[0][1]
    ox, oy = cx - 0.3, cy - 0.15
    d_axis = Line([cx - 1.7, oy, 0], [cx + 1.7, oy, 0], color=STONE_AXIS, stroke_width=1.6)
    d_tick = Line([ox, oy - 0.09, 0], [ox, oy + 0.09, 0], color=STONE_AXIS, stroke_width=2.0)
    d_shaft, d_head = VMobject(), VMobject()
    d_shaft.set_stroke(COPPER_TERRA, 5, 1.0)
    d_shaft.set_fill(opacity=0)
    d_head.set_fill(COPPER_TERRA, 1.0)
    d_head.set_stroke(COPPER_TERRA, 1.0, 1.0)
    d_grp = VGroup(d_axis, d_tick, d_shaft, d_head)

    def d_upd(_m):
        L = 0.75 * float(kc.get_value())
        sg = 1.0 if L >= 0 else -1.0
        tl = 0.2 * min(1.0, abs(L) / 0.2)
        d_shaft.set_points_as_corners([[ox, oy, 0], [ox + L, oy, 0]])
        d_head.set_points_as_corners([[ox + L, oy, 0], [ox + L - sg * tl, oy + 0.1 * tl / 0.2, 0],
                                      [ox + L - sg * tl, oy - 0.1 * tl / 0.2, 0], [ox + L, oy, 0]])

    d_upd(None)
    d_grp.add_updater(d_upd)
    contents.append(d_grp)
    LN(lambda: 3 * kc.get_value(), cx, cy + 0.38, 30)

    # --- دالة ---
    cx, cy = specs[1][1]
    fx0, fy0 = cx - 1.7, cy - 0.2
    f_axes = VGroup(Line([fx0 - 0.05, fy0, 0], [cx + 0.8, fy0, 0], color=STONE_AXIS, stroke_width=1.5),
                    Line([fx0, fy0 - 0.45, 0], [fx0, fy0 + 0.5, 0], color=STONE_AXIS, stroke_width=1.5))
    f_curve = VMobject()
    f_curve.set_stroke(COPPER_TERRA, 4, 1.0)
    f_curve.set_fill(opacity=0)
    f_lab = mt("c", "f(x)", size=26, colors={0: CCOL}).move_to([cx + 1.45, fy0, 0])
    f_grp = VGroup(f_axes, f_curve, f_lab)
    uu = np.linspace(0, 1, 40)

    def f_upd(_m):
        k = float(kc.get_value())
        pts = np.stack([fx0 + 2.4 * uu, fy0 + 0.26 * k * np.sin(2 * np.pi * uu), np.zeros_like(uu)], -1)
        f_curve.set_points_as_corners(pts)

    f_upd(None)
    f_grp.add_updater(f_upd)
    contents.append(f_grp)

    # --- مصفوفة ---
    cx, cy = specs[2][1]
    LN(lambda: 1 * kc.get_value(), cx - 0.6, cy + 0.12, 30, COPPER_TERRA)
    LN(lambda: 2 * kc.get_value(), cx + 0.6, cy + 0.12, 30, COPPER_TERRA)
    LN(lambda: 3 * kc.get_value(), cx - 0.6, cy - 0.36, 30, COPPER_TERRA)
    LN(lambda: 4 * kc.get_value(), cx + 0.6, cy - 0.36, 30, COPPER_TERRA)
    brk = VGroup(*[VMobject().set_points_as_corners(p).set_stroke(IVORY_WHITE, 3, 0.9).set_fill(opacity=0) for p in (
        [[cx - 1.12, cy + 0.36, 0], [cx - 1.24, cy + 0.36, 0], [cx - 1.24, cy - 0.58, 0], [cx - 1.12, cy - 0.58, 0]],
        [[cx + 1.12, cy + 0.36, 0], [cx + 1.24, cy + 0.36, 0], [cx + 1.24, cy - 0.58, 0], [cx + 1.12, cy - 0.58, 0]])])
    contents.append(brk)
    mat_lab = mt("c", r"\cdot", "A", size=26, colors={0: CCOL}).move_to([cx + 1.62, cy - 0.11, 0])

    # --- كثيرة حدود ---
    cx, cy = specs[3][1]
    py = cy - 0.02
    LN(lambda: 1 * kc.get_value(), cx - 1.5, py, 28, COPPER_TERRA)
    LN(lambda: 2 * kc.get_value(), cx - 0.12, py, 28, COPPER_TERRA)
    LN(lambda: 3 * kc.get_value(), cx + 1.3, py, 28, COPPER_TERRA)
    pst = VGroup(mt("x^2", size=28).move_to([cx - 0.95, py + 0.03, 0]),
                 mt("+", size=28).move_to([cx - 0.6, py + 0.02, 0]),
                 mt("x", size=28).move_to([cx + 0.4, py + 0.02, 0]),
                 mt("+", size=28).move_to([cx + 0.78, py + 0.02, 0]))
    contents.append(pst)
    contents.append(mat_lab)

    all_content = VGroup(*contents)
    _hud(scene, all_content, z=100)
    ok_chips = []
    for (name, (cx, cy)), txt in zip(specs, ("لسه مسافة", "لسه دالة", "لسه مصفوفة", "لسه كثيرة حدود")):
        ch = _hud(scene, _boxed(VGroup(check_icon(TEAL, 0.8), _ar(txt, 18, TEAL, True)).arrange(LEFT, buff=0.15),
                                TEAL, 0.18, 0.08).move_to([cx, cy - 0.93, 0]), z=100)
        ok_chips.append(ch)

    scene.play(LaggedStart(*[cd.animate_shell(run_time=0.9, show_reflection=False) for cd in cards], lag_ratio=0.18))
    scene.play(FadeIn(all_content), *[ln.vis.animate.set_value(1.0) for ln in lives], run_time=0.8)

    _wait_until(scene, t0, T["tiles_dist"])
    for val, rt in ((2.2, 1.4), (0.5, 1.2), (1.0, 1.0)):
        scene.play(kc.animate.set_value(val), run_time=rt, rate_func=smooth)
    scene.play(FadeIn(ok_chips[0], shift=UP * 0.08), run_time=0.6)

    _wait_until(scene, t0, T["tiles_sweep"])
    cap.set("الدوال.. المصفوفات.. كثيرات الحدود (polynomials).. أي كائن رياضي", GOLD_LIGHT, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(ch, shift=UP * 0.08) for ch in ok_chips[1:]], lag_ratio=0.3), run_time=1.6)
    for val in (2.0, 0.5, -1.0, 1.0):
        scene.play(kc.animate.set_value(val), run_time=1.4, rate_func=smooth)

    # ==========================================================
    # ز) الاسم + البدائل (141.0 -> 158.2)
    # ==========================================================
    _wait_until(scene, t0, T["naming"])
    for m in (d_grp, f_grp):
        m.clear_updaters()
    for ln in lives:
        ln.clear_updaters()
    tile_stuff = [*cards, all_content, *ok_chips, *lives]
    scene.play(FadeOut(Group(*tile_stuff)), run_time=0.8)
    name_big = _hud(scene, _boxed(_ar("شرط الإغلاق على عملية الضرب", 40, GOLD_BRIGHT, True), GOLD_BRIGHT, 0.55, 0.3)
                    .move_to([-0.3, 1.6, 0]), z=100)
    form_big = _hud(scene, mt("c", r"\mathbf{v}", r"\in", "V", size=76, colors={0: CCOL, 1: VCOL, 3: GOLD_BRIGHT})
                    .move_to([-0.3, 0.3, 0]), z=100)
    alias1 = _hud(scene, _chip("الحفاظ على الهوية", GOLD_LIGHT, 22), z=100)
    alias2 = _hud(scene, _chip("البقاء في نفس الفضاء", GOLD_LIGHT, 22), z=100)
    VGroup(alias1, alias2).arrange(DOWN, buff=0.2).move_to([-0.3, -1.2, 0])
    cap.set("الاسم الرياضي: شرط الإغلاق على عملية الضرب", GOLD_BRIGHT,
            extra=[FadeIn(name_big, shift=UP * 0.12)], run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in form_big], lag_ratio=0.25), run_time=1.8)

    _wait_until(scene, t0, T["aliases"])
    cap.set("أو: شرط الحفاظ على الهوية.. أو شرط البقاء في نفس الفضاء", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(alias1, shift=UP * 0.1), run_time=0.6)
    scene.wait(1.5)
    scene.play(FadeIn(alias2, shift=UP * 0.1), run_time=0.6)

    _wait_until(scene, t0, T["naming_out"])
    scene.play(FadeOut(Group(name_big, form_big, alias1, alias2)), run_time=0.7)

    # ==========================================================
    # ح) بطاقتين: الجمع (الحلقة اللي فاتت) ←→ الضرب (الحلقة دي) (159.2 -> 201.6)
    # ==========================================================
    _wait_until(scene, t0, T["cards"])
    cap.set("نفس شرط الإغلاق من الحلقة اللي فاتت.. بس تحت تأثير الضرب", GOLD_BRIGHT, run_time=0.7)
    cardA = _card(scene, width=4.5, height=4.0, center=[-2.85, 0.25, 0], title="الجمع (الحلقة اللي فاتت)", title_font_size=20)
    cardB = _card(scene, width=4.5, height=4.0, center=[1.95, 0.25, 0], title="الضرب (الحلقة دي)", title_font_size=20)
    scene.play(LaggedStart(cardA.animate_shell(run_time=1.1, show_reflection=False),
                           cardB.animate_shell(run_time=1.1, show_reflection=False), lag_ratio=0.25))

    def region(cx, cy):
        r = RoundedRectangle(corner_radius=0.2, width=3.7, height=1.75, stroke_width=1.8, stroke_color=GOLD_MUTED,
                             fill_color=GOLD_LIGHT, fill_opacity=0.05).move_to([cx, cy, 0])
        lab = _tex("V", 30, GOLD_BRIGHT).move_to([cx - 1.55, cy + 0.6, 0])
        return VGroup(r, lab)

    def arr(a, b, col, w=4.5):
        return Arrow([a[0], a[1], 0], [b[0], b[1], 0], buff=0, color=col, stroke_width=w, tip_length=0.17,
                     max_tip_length_to_length_ratio=0.2, max_stroke_width_to_length_ratio=12)

    ax_, ay_ = -2.85, 0.45
    regA = region(ax_, ay_)
    oA = np.array([ax_ - 1.15, ay_ - 0.3])
    u_a = arr(oA, oA + np.array([0.95, 0.5]), GOLD_LIGHT)
    w_a = arr(oA + np.array([0.95, 0.5]), oA + np.array([1.65, 0.25]), PURE_RED)
    s_a = arr(oA, oA + np.array([1.65, 0.25]), GOLD_BRIGHT, 5.5)
    fA = _hud(scene, mt(r"\mathbf{u}", "+", r"\mathbf{w}", r"\in", "V", size=44,
                        colors={0: GOLD_LIGHT, 2: PURE_RED, 4: GOLD_BRIGHT}).move_to([ax_, -1.0, 0]), z=100)
    bx_, by_ = 1.95, 0.45
    regB = region(bx_, by_)
    oB = np.array([bx_ - 1.15, by_ - 0.3])
    v_b = arr(oB, oB + np.array([0.8, 0.35]), VCOL, 4.0)
    cv_b = arr(oB, oB + np.array([1.9, 0.82]), CCOL, 5.5)
    fB = _hud(scene, mt("c", r"\mathbf{v}", r"\in", "V", size=44, colors={0: CCOL, 1: VCOL, 3: GOLD_BRIGHT})
              .move_to([bx_, -1.0, 0]), z=100)
    _hud(scene, VGroup(regA, u_a, w_a, s_a, regB, v_b, cv_b), z=100)
    v_b.set_z_index(103)       # السهم البرتقالي (v) فوق التركوازي (cv)
    scene.play(FadeIn(regA), FadeIn(regB), run_time=0.8)

    _wait_until(scene, t0, T["card_add"])
    cap.set("في الحلقة اللي فاتت: ناتج جمع المتجهات لازم يعيش في V", GOLD_LIGHT, run_time=0.7)
    scene.play(GrowArrow(u_a), run_time=0.9)
    scene.play(GrowArrow(w_a), run_time=0.8)
    scene.play(GrowArrow(s_a), run_time=0.9)
    scene.play(FadeIn(fA, shift=UP * 0.1), run_time=0.7)
    scene.play(Indicate(fA, color=GOLD_LIGHT), run_time=1.2)

    _wait_until(scene, t0, T["card_mul"])
    cap.set("في الحلقة دي: ناتج ضرب المتجه في رقم قياسي لازم يعيش في V", CCOL, run_time=0.7)
    scene.play(GrowArrow(v_b), run_time=0.9)
    scene.play(GrowArrow(cv_b), run_time=1.2)
    scene.play(FadeIn(fB, shift=UP * 0.1), run_time=0.7)
    scene.play(Indicate(fB, color=CCOL), run_time=1.2)

    # ==========================================================
    # ط) صيغة شرط الإغلاق وقراءتها (201.6 -> 219.2)
    # ==========================================================
    _wait_until(scene, t0, T["formula_cv"])
    scene.play(FadeOut(Group(cardA, cardB, regA, u_a, w_a, s_a, fA, regB, v_b, cv_b, fB)), run_time=0.8)
    cap.set("وشرط الإغلاق على عملية الضرب بنكتبه رياضياً بالشكل ده:", GOLD_BRIGHT, run_time=0.7)
    cv_big = _hud(scene, mt("c", r"\mathbf{v}", r"\in", "V", size=88, colors={0: CCOL, 1: VCOL, 3: GOLD_BRIGHT})
                  .move_to([-0.3, 0.55, 0]), z=100)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.12) for p in cv_big], lag_ratio=0.3), run_time=2.0)

    _wait_until(scene, t0, T["formula_read"])
    cap.set("حاصل ضرب الرقم c في المتجه v بينتمي إلى فضاء المتجهات V", GOLD_LIGHT, run_time=0.7)
    tag_c_ = _hud(scene, _chip("رقم قياسي c", CCOL, 20), z=100)
    tag_v_ = _hud(scene, _chip("متجه v", VCOL, 20), z=100)
    tag_V_ = _hud(scene, _chip("فضاء المتجهات V", GOLD_BRIGHT, 20), z=100)
    VGroup(tag_c_, tag_v_, tag_V_).arrange(RIGHT, buff=0.45).move_to([-0.3, -0.95, 0])
    scene.play(Indicate(cv_big[0], color=CCOL), FadeIn(tag_c_, shift=UP * 0.1), run_time=1.1)
    scene.play(Indicate(cv_big[1], color=VCOL), FadeIn(tag_v_, shift=UP * 0.1), run_time=1.1)
    scene.play(Indicate(cv_big[3], color=GOLD_BRIGHT), FadeIn(tag_V_, shift=UP * 0.1), run_time=1.2)

    # ==========================================================
    # ي) الصيغة العامة + قفل التوزيع والمركبات (219.2 -> 287.2)
    # ==========================================================
    _wait_until(scene, t0, T["general"])
    scene.play(FadeOut(Group(cv_big, tag_c_, tag_v_, tag_V_)), run_time=0.7)
    card_g = _card(scene, width=9.2, height=4.3, center=[-0.5, 0.3, 0], title="المتجه في فضاء n بُعد", title_font_size=20)
    scene.play(card_g.animate_shell(run_time=1.1, show_reflection=False))
    r1 = mt(r"\mathbf{v}", "=", "v_1", r"\mathbf{e}_1", "+", "v_2", r"\mathbf{e}_2", "+", r"\cdots", "+", "v_n",
            r"\mathbf{e}_n", size=38, colors={0: VCOL, 2: COMP, 3: BASE, 5: COMP, 6: BASE, 10: COMP, 11: BASE})
    r2 = mt("c", r"\mathbf{v}", "=", "c", "(", "v_1", r"\mathbf{e}_1", "+", "v_2", r"\mathbf{e}_2", "+", r"\cdots",
            "+", "v_n", r"\mathbf{e}_n", ")", size=38,
            colors={0: CCOL, 1: VCOL, 3: CCOL, 5: COMP, 6: BASE, 8: COMP, 9: BASE, 13: COMP, 14: BASE})
    r3 = mt(r"c", r"\mathbf{v}", r"\in", "V", size=46, colors={0: CCOL, 1: VCOL, 3: GOLD_BRIGHT})
    for r in (r1, r2):
        _fit(r, 8.2)
    r1.move_to([-0.5, 1.05, 0])
    r2.move_to([-0.5, 0.25, 0])
    r3.move_to([-0.5, -0.55, 0])
    _hud(scene, VGroup(r1, r2, r3), z=100)
    cap.set("لو عندي متجه v بالشكل ده:", GOLD_LIGHT, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r1], lag_ratio=0.12), run_time=3.4)

    _wait_until(scene, t0, T["general_cv"])
    cap.set("بعدين ضربت المتجه v في رقم قياسي c بالشكل ده:", CCOL, run_time=0.7)
    scene.play(LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in r2], lag_ratio=0.09), run_time=3.0)

    _wait_until(scene, t0, T["general_in"])
    cap.set("فلازم الناتج cv يكون متجه في نفس فضاء المتجهات V", GOLD_BRIGHT, run_time=0.7)
    scene.play(FadeIn(r3, scale=0.9), run_time=0.9)
    sr = _hud(scene, SurroundingRectangle(r3, color=GOLD_BRIGHT, buff=0.16, corner_radius=0.12, stroke_width=2.4), z=100)
    scene.play(Create(sr), run_time=0.8)

    _wait_until(scene, t0, T["lock_dist"])
    dist1 = mt("=", "c", "(", "v_1", r"\mathbf{e}_1", ")", "+", "c", "(", "v_2", r"\mathbf{e}_2", ")", "+", r"\cdots",
               "+", "c", "(", "v_n", r"\mathbf{e}_n", ")", size=32,
               colors={1: CCOL, 7: CCOL, 15: CCOL, 3: COMP, 4: BASE, 9: COMP, 10: BASE, 17: COMP, 18: BASE}, color=STONE_AXIS)
    _fit(dist1, 8.0)
    dist1.move_to([-0.8, -1.35, 0])
    _hud(scene, dist1, z=100)
    cap.set("ممكن تقول نوزع c على عناصر المتجه: v1e1 و v2e2 لحد vnen", STONE_AXIS, run_time=0.7)
    scene.play(FadeIn(dist1, shift=UP * 0.1), run_time=1.2)

    _wait_until(scene, t0, T["lock_comp"])
    dist2 = mt("=", "(", "c", "v_1", ")", r"\mathbf{e}_1", "+", "(", "c", "v_2", ")", r"\mathbf{e}_2", "+", r"\cdots",
               "+", "(", "c", "v_n", ")", r"\mathbf{e}_n", size=32,
               colors={2: CCOL, 8: CCOL, 16: CCOL, 3: COMP, 9: COMP, 17: COMP, 5: BASE, 11: BASE, 19: BASE}, color=STONE_AXIS)
    _fit(dist2, 8.0)
    dist2.move_to([-0.8, -1.35, 0])
    _hud(scene, dist2, z=100)
    cap.set("بعدين نضرب c في مركبات كل عنصر زي المشهد التالت..", STONE_AXIS, run_time=0.7)
    scene.play(FadeOut(dist1), FadeIn(dist2, shift=UP * 0.08), run_time=1.2)

    _wait_until(scene, t0, T["lock"])
    lk = _hud(scene, lock_icon(s=1.3).next_to(dist2, RIGHT, buff=0.45), z=100)
    cap.set("توزيع c على العناصر هو الشرط التاني في القايمة", GOLD_LIGHT, run_time=0.7)
    scene.play(FadeIn(lk, scale=0.6), sb.prog.animate.set_value(1.0), sb.tagv.animate.set_value(1.0), run_time=1.2)

    _wait_until(scene, t0, T["lock3"])
    cap.set("وضرب c في مركبات كل عنصر هو الشرط التالت في القايمة", GOLD_BRIGHT, run_time=0.7)
    scene.play(sb.prog.animate.set_value(2.0), run_time=1.0, rate_func=smooth)
    scene.wait(1.5)

    # ==========================================================
    # ك) جسر + تنظيف مع نهاية الكلام (287.2 -> 293.0)
    # ==========================================================
    _wait_until(scene, t0, T["bridge"])
    scene.play(FadeOut(Group(card_g, r1, r2, r3, sr, dist2, lk)), run_time=0.7)
    cap.set("عشان كده هبدأ دلوقتي في شرح شرط توزيع الرقم القياسي", GOLD_BRIGHT,
            extra=[sb.prog.animate.set_value(1.0), sb.tagv.animate.set_value(1.0)], run_time=0.8)

    _wait_until(scene, t0, T["close"])
    cap.clear(run_time=0.6)
    others = [m for m in scene.mobjects if m not in (fab, win)]
    for m in others:
        m.clear_updaters()
    scene.move_camera(
        phi=0, theta=-90 * DEGREES,
        added_anims=[win.k.animate.set_value(0.0), FadeOut(Group(*others))],
        run_time=1.5,
    )
    scene.play(FadeOut(win), run_time=0.4)
    scene.clear()
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    scene.set_camera_orientation(phi=0, theta=-90 * DEGREES)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene04(self)