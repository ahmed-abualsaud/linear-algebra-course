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
from common.mobjects.fabric3d import MachFabric3D, FabricThread, make_window, segments_to_cubics
from episode_06_common import (
    _ar, _tex, _colored_tex, _chip, _boxed, _fit, _Cap, _wait_until,
    _hud, _scr, soft_band, ring_pulse, LiveNumber,
    play_chapter_title,
)

# الحلقة 06 — المشهد 2: كيف تؤثر عملية الضرب على المتجه هندسيًا؟
# فكرة المشهد: "مفتاح الرقم القياسي" — خط الأعداد مرسوم جوه النسيج على الخط العرضي الرئيسي،
# والمتجه (الخيط) ذيله مثبّت عند الصفر وطرفه دايمًا عند c·v، فهو نفسه المؤشر اللي بيتحرك على خط الأعداد.
#   FAST=1  → معاينة سريعة (شبكة أخف)

FAST = bool(os.environ.get("FAST"))

PHI = 62 * DEGREES
THETA_2D = -90 * DEGREES
THETA = -90 * DEGREES       # ثابت على -90 عشان خط الأعداد يطلع أفقي تمامًا وعناصر الـ HUD تتحاذى معاه

PRESERVE = "#5BB4FF"        # الطريقة الأولى: ثبات الاتجاه   (c > 0) — أزرق سماوي واضح ومختلف عن التيل بتاع c
REVERSE = "#B58CF0"         # الطريقة الثانية: انعكاس الاتجاه (c < 0)
COLLAPSE = GOLD_BRIGHT      # الطريقة الثالثة: الانهيار       (c = 0)
EPS = 0.03                  # هامش التعرّف على القيم الخاصة (0 و ±1)

# أوقات تقديرية (بالثواني من بداية المشهد) — عدّلها بعد تسجيل الصوت
T = {
    "open": 4.0,          # فتح النافذة بعد عنوان الفصل مباشرة (قبل "إنت ممكن هنا..." عند 4.2)
    "school": 12.0,       # "الأرقام العادية اللي أخدناها في المدرسة"
    "nums": 16.2,         # "زي الصفر، 1، 3.5، -10، جذر 7"
    "reals": 21.5,        # "وغيره من الأرقام اللي بتعيش على خط الأعداد الحقيقية"
    "ep2": 25.0,          # "زي ما ذكرنا في الحلقة التانية"
    "zoom": 30.0,         # "والرقم القياسي ده بيأثر على المتجه أو الخيط..."
    "zones": 35.0,        # "وبيتفاعل معاه بتلات طرق مختلفة"
    "m1_chip": 39.2,      # "أول طريقة هي ثبات الاتجاه"
    "m2_chip": 43.0,      # "وتاني طريقة هي انعكاس الاتجاه"
    "m3_chip": 47.0,      # "وتالت طريقة هي انهيار المتجه"
    "m1": 51.0,           # "وأول طريقة، اللي هي ثبات الاتجاه، بتتقسم لتلات أنواع"
    "stretch": 56.0,      # "أول نوع هو المط..."
    "st_ex": 64.8,        # "يعني لو ضربت المتجه في 3/2، أو 2، أو باي، أو جذر 7"
    "st_prop": 74.0,      # "فالمتجه هيتمط معايا بطريقة تتناسب..."
    "same": 81.0,         # "والنوع التاني هو ثبات واستقرار الطول..."
    "same_hold": 90.2,    # "يعني لما بضرب المتجه في رقم واحد..."
    "shrink": 97.8,       # "والنوع التالت والأخير في الطريقة الأولى هو الانكماش..."
    "sh_ex": 108.0,       # "يعني مثلاً لو ضربت المتجه في 1/2، أو 2/3، أو 5/8..."
    "sh_prop": 117.8,     # "فالمتجه هينكمش بطريقة تتناسب..."
    "m2": 128.8,          # "ندخل على الطريقة التانية اللي هي انعكاس الاتجاه، وبتتقسم لتلات أنواع"
    "rev_stretch": 135.5, # "وأول نوع في الطريقة التانية هو المط المعكوس..."
    "rev_ex": 145.8,      # "زي -3/2، أو -5، أو -10"
    "rev_prop": 151.4,    # "والنوع ده بيخلي المتجه يتمط، لكن في الاتجاه المعاكس 180 درجة"
    "refl": 158.2,        # "والنوع التاني هو انعكاس صرف..."
    "refl_arc": 165.0,    # "وبيخلي المتجه يغير اتجاهه فقط 180 درجة بدون أي تغيير في طوله"
    "rev_shrink": 172.2,  # "والنوع التالت والأخير... الانكماش المعكوس"
    "rev_sh_ex": 183.2,   # "يعني لو ضربت المتجه في -1/2، أو -7/9..."
    "rev_sh_end": 192.2,  # "ده بيخلي المتجه ينكمش، لكن في الاتجاه المعاكس 180 درجة برضو"
    "m3": 198.4,          # "والطريقة التالتة والأخيرة اللي هي طريقة الانهيار"
    "m3_zero": 202.0,     # "لما بضرب المتجه في الرقم صفر"
    "m3_ring": 208.2,     # "فالمتجه بينهار على نفسه عند نقطة بداية المتجه"
    "sweep": 216.8,       # "ودلوقتي بعد ما شفنا بعينينا إزاي الخيط أو المتجه بيتفاعل..."
    "bridge": 223.2,      # "يلا بينا نشوف إزاي التفاعل ده بيتم جبرياً..."
    "close": 226.2,       # قفل النافذة عشان تقفل مع نهاية الكلام (229.5)
    "end": 230.0,
}


# ==============================================================
# خط الأعداد المرسوم على النسيج (على y=0)
# ==============================================================
class ScalarLine(VGroup):
    """
    خط أعداد حقيقي على الخط العرضي الرئيسي للنسيج. الوحدة U = طول المتجه v (بوحدات النسيج).
    reach : 0→1 الخط يمتد من الصفر للأطراف   zones : 0→1 تلوين الجهتين (c>0 / c<0)   vis : شفافية كلية
    لازم scene.add(line) عشان الـ updater يشتغل. الكاميرا لازم تكون ثابتة (تعليقات الأرقام HUD).
    """
    NMAX = 10
    EXT = 9.0

    def __init__(self, scene, fab, U):
        super().__init__()
        self.sc, self.fab, self.utrk = scene, fab, U
        self.reach = ValueTracker(0.0)
        self.zones = ValueTracker(0.0)
        self.vis = ValueTracker(1.0)
        self.base_m = VMobject()
        self.pos_halo, self.pos_core = VMobject(), VMobject()
        self.neg_halo, self.neg_core = VMobject(), VMobject()
        self.ticks, self.major = VMobject(), VMobject()
        parts = [self.base_m, self.pos_halo, self.neg_halo, self.pos_core, self.neg_core, self.ticks, self.major]
        for p in parts:
            p.set_fill(opacity=0)
        self.add(*parts)
        self.set_z_index(8)

        self.tick_labels = {}
        for n in range(-self.NMAX, self.NMAX + 1):
            col = GOLD_BRIGHT if abs(n) <= 1 else STONE_AXIS
            lab = _tex(str(n), 24, col)
            lab.set_opacity(0)
            self.tick_labels[n] = lab
        labs = VGroup(*self.tick_labels.values())
        _hud(scene, labs, z=100)
        self.add(labs)
        self._la = {n: -1.0 for n in self.tick_labels}
        self._key = None
        self.add_updater(lambda m: m.refresh())

    @staticmethod
    def _label_alpha(n, U):
        if n == 0 or abs(n) == 1 or n % 5 == 0:
            return 1.0
        if n % 2 == 0:
            return float(np.clip((U - 0.62) / 0.25, 0, 1))
        return float(np.clip((U - 0.95) / 0.25, 0, 1))

    def refresh(self):
        U = float(self.utrk.get_value())
        r = float(self.reach.get_value())
        z = float(self.zones.get_value())
        vis = float(self.vis.get_value())
        cam = self.fab.cam
        ck = (round(cam.get_phi(), 4), round(cam.get_theta(), 4)) if cam is not None else ()
        key = (round(U, 4), round(r, 4), round(z, 3), round(vis, 3), ck)
        if key == self._key:
            return
        self._key = key
        fab = self.fab
        ext = self.EXT * r

        xs = np.linspace(-ext, ext, 48)
        self.base_m.set_points_as_corners(fab.point(xs, np.zeros_like(xs), 0.02))
        self.base_m.set_stroke(IVORY_WHITE, 2.0, 0.55 * vis * (1 - 0.5 * z))
        xp = np.linspace(0, ext, 32)
        self.pos_halo.set_points_as_corners(fab.point(xp, np.zeros_like(xp), 0.03))
        self.pos_core.set_points_as_corners(fab.point(xp, np.zeros_like(xp), 0.03))
        self.neg_halo.set_points_as_corners(fab.point(-xp, np.zeros_like(xp), 0.03))
        self.neg_core.set_points_as_corners(fab.point(-xp, np.zeros_like(xp), 0.03))
        self.pos_halo.set_stroke(PRESERVE, 11, 0.16 * z * vis)
        self.pos_core.set_stroke(PRESERVE, 3.2, 0.9 * z * vis)
        self.neg_halo.set_stroke(REVERSE, 11, 0.16 * z * vis)
        self.neg_core.set_stroke(REVERSE, 3.2, 0.9 * z * vis)

        ns = np.arange(-self.NMAX, self.NMAX + 1)
        xt = ns * U
        ok = np.abs(xt) <= ext
        maj = (ns % 5 == 0) | (np.abs(ns) <= 1)
        for mob, mask, h, w, o in ((self.ticks, ok & ~maj, 0.16, 1.8, 0.6), (self.major, ok & maj, 0.30, 2.6, 0.9)):
            if mask.any():
                x = xt[mask]
                A = fab.point(x, np.full(len(x), -h), 0.03)
                B = fab.point(x, np.full(len(x), h), 0.03)
                mob.set_points(segments_to_cubics(A, B))
            else:
                mob.clear_points()
            mob.set_stroke(IVORY_WHITE, w, o * vis)

        S = cam.project_points(fab.point(xt, np.zeros_like(xt), 0.0)) if cam is not None else None
        for i, n in enumerate(ns):
            lab = self.tick_labels[int(n)]
            if S is None:
                continue
            sx, sy = float(S[i, 0]), float(S[i, 1])
            al = 0.0
            if abs(xt[i]) <= ext and abs(sx) < 5.95 and r > 0.55:
                al = self._label_alpha(int(n), U) * vis * 0.95
            lab.move_to([sx, sy - 0.42, 0])
            if abs(al - self._la[int(n)]) > 1e-3:
                lab.set_opacity(al)
                self._la[int(n)] = al


# ==============================================================
# المتجه c·v : ذيله عند الصفر وطرفه عند c·U (بيتغير طوله واتجاهه مع c)
# ==============================================================
class CThread(FabricThread):
    def __init__(self, fabric, c, U, color=COPPER_TERRA, gain=1.0, vis=0.0, **kw):
        self.ctrk, self.utrk = c, U       # (أسماء مش بتتعارض مع خصائص Mobject)
        self.vis = ValueTracker(vis)
        self.gain = gain
        super().__init__(fabric, (0.0, 0.0), (1.0, 0.0), c, color=color, **kw)

    def update_geometry(self):
        self.dx = float(self.utrk.get_value())
        super().update_geometry()
        a = float(self.vis.get_value()) * self.gain
        self.halo.set_stroke(opacity=0.16 * a)
        self.line.set_stroke(opacity=a)
        self.tip.set_fill(opacity=a)
        self.tip.set_stroke(opacity=a)
        self.pivot.set_fill(opacity=a)
        return self


# ==============================================================
# لوحة النمط: بتعرض اسم الحالة الحالية (مط / انكماش / انعكاس صرف ...) وتتبدل لوحدها حسب c
# ==============================================================
M1 = "الطريقة الأولى · ثبات الاتجاه"
M2 = "الطريقة الثانية · انعكاس الاتجاه"
M3 = "الطريقة الثالثة · انهيار المتجه"
MODES = (
    (M1, "مط", PRESERVE, lambda c: c > 1 + EPS),
    (M1, "ثبات الطول", PRESERVE, lambda c: abs(c - 1) <= EPS),
    (M1, "انكماش", PRESERVE, lambda c: EPS < c < 1 - EPS),
    (M3, "انهيار", COLLAPSE, lambda c: abs(c) <= EPS),
    (M2, "انكماش معكوس", REVERSE, lambda c: -1 + EPS < c < -EPS),
    (M2, "انعكاس صرف", REVERSE, lambda c: abs(c + 1) <= EPS),
    (M2, "مط معكوس", REVERSE, lambda c: c < -1 - EPS),
)


class ModeBoard(VGroup):
    def __init__(self, scene, ctrk, center):
        super().__init__()
        self.ctrk = ctrk
        self.vis = ValueTracker(0.0)
        self.preds, self.al, self.chips = [], [], []
        for meth, sub, col, pred in MODES:
            body = VGroup(_fit(_ar(meth, 17, col, True), 3.3), _ar(sub, 30, IVORY_WHITE, True)).arrange(DOWN, buff=0.12)
            chip = _boxed(body, col, 0.32, 0.18).move_to([center[0], center[1], 0])
            chip.set_opacity(0)
            self.chips.append(chip)
            self.preds.append(pred)
            self.al.append(0.0)
        self.add(*self.chips)
        _hud(scene, self, z=100)
        self.add_updater(lambda m, dt: m.step(dt))

    def step(self, dt):
        c = float(self.ctrk.get_value())
        master = float(self.vis.get_value())
        k = min(1.0, dt * 10.0)
        for i, chip in enumerate(self.chips):
            tgt = master if self.preds[i](c) else 0.0
            old = self.al[i]
            new = old + (tgt - old) * k
            if abs(new - tgt) < 0.01:
                new = tgt
            if abs(new - old) > 1e-4:
                chip.set_opacity(new)
                self.al[i] = new


# ==============================================================
def play_scene02(scene):
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    t0 = scene.time
    cap = _Cap(scene)

    fab = MachFabric3D(samples=22 if FAST else 36)
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.75)
    fab.amp.set_value(0.0)      # نسيج مستقيم ومشدود (فضاء متجهات سليم)
    fab.well.set_value(0.0)
    win = _hud(scene, make_window(), z=50)

    # ==========================================================
    # أ) لقطة العنوان في أول 4 ثواني ثم النافذة تتفتح على النسيج
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل الثاني", "كيف تؤثر عملية الضرب على المتجه هندسيًا؟",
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

    # ---------- العناصر الأساسية ----------
    U = ValueTracker(0.55)
    c = ValueTracker(1.0)
    one = ValueTracker(1.0)

    line = ScalarLine(scene, fab, U)
    ghost = CThread(fab, one, U, COPPER_TERRA, gain=0.5, width=3.2)
    live = CThread(fab, c, U, COPPER_TERRA, width=5.0)
    ghost.set_z_index(10)
    live.set_z_index(12)
    ghost.add_updater(lambda m: m.update_geometry())
    live.add_updater(lambda m: m.update_geometry())
    scene.add(line, ghost, live)

    y0 = float(_scr(scene, fab.point(0.0, 0.0))[1])
    band = soft_band(scene, y=y0)

    # ---------- تعليقات المتجه (v ثم cv) ----------
    tag_v = _tex(r"\mathbf{v}", 36, COPPER_TERRA)
    tag_cv = _colored_tex(r"c\mathbf{v}", {0: TEAL, 1: COPPER_TERRA}, size=36)
    tag_gv = _tex(r"\mathbf{v}", 36, COPPER_TERRA)
    for m in (tag_v, tag_cv, tag_gv):
        m.set_opacity(0)
    tags = VGroup(tag_v, tag_cv, tag_gv)
    _hud(scene, tags, z=100)
    tv = {"v": ValueTracker(0.0), "cv": ValueTracker(0.0), "g": ValueTracker(0.0)}
    tag_last = {}

    def tags_upd(_m):
        cc, uu = float(c.get_value()), float(U.get_value())
        tip = _scr(scene, fab.point(cc * uu, 0.0))
        gt = _scr(scene, fab.point(uu, 0.0))
        tx = float(np.clip(tip[0], -5.4, 5.4))
        gx = float(np.clip(gt[0], -5.4, 5.4))
        tag_v.move_to([tx, tip[1] + 0.42, 0])
        tag_cv.move_to([tx, tip[1] + 0.42, 0])
        tag_gv.move_to([gx, gt[1] + 0.42, 0])
        near = float(np.clip((abs(tip[0] - gt[0]) - 0.7) / 0.5, 0, 1))
        for name, m, a in (("v", tag_v, tv["v"].get_value()), ("cv", tag_cv, tv["cv"].get_value()),
                           ("g", tag_gv, tv["g"].get_value() * near)):
            a = round(float(a), 3)
            if tag_last.get(name) != a:
                m.set_opacity(a)
                tag_last[name] = a

    tags.add_updater(tags_upd)
    scene.add(tags)

    # ---------- لوحة قيمة c + لوحة النمط ----------
    panel_c = (-4.5, 2.85)
    p_rect = RoundedRectangle(corner_radius=0.16, width=3.0, height=0.9, stroke_color=GOLD_BRIGHT, stroke_width=2.0,
                              fill_color="#14100A", fill_opacity=0.9).move_to([*panel_c, 0])
    live_num = LiveNumber(lambda: c.get_value(), size=44, color=GOLD_BRIGHT)
    p_lab = _tex(r"c=", 40, TEAL)
    base_y = panel_c[1] - live_num.dh / 2
    p_lab.move_to([panel_c[0] - 1.5 + 0.3 + p_lab.width / 2, base_y + p_lab.height / 2 - 0.02, 0])
    live_num.org = np.array([p_lab.get_right()[0] + 0.18, base_y, 0.0])
    panel = VGroup(p_rect, p_lab)
    _hud(scene, panel, z=100)
    _hud(scene, live_num, z=101)
    p_rect.set_z_index(98)
    p_lab.set_z_index(101)
    scene.add(live_num)
    board = ModeBoard(scene, c, center=(-4.5, 1.7))
    scene.add(board)

    # ==========================================================
    # ب) يعني إيه رقم قياسي؟ — خط الأعداد + أمثلة
    # ==========================================================
    cap.set("يعني إيه رقم قياسي أصلًا؟", extra=[FadeIn(band), line.reach.animate.set_value(1.0)], run_time=4.5)

    _wait_until(scene, t0, T["school"])
    cap.set("الأرقام العادية اللي أخدناها في المدرسة", run_time=0.7)

    _wait_until(scene, t0, T["nums"])
    examples = [(r"0", 0.0, 0.95), (r"1", 1.0, 1.55), (r"3.5", 3.5, 0.95), (r"-10", -10.0, 1.55),
                (r"\sqrt{7}", 7 ** 0.5, -1.3)]
    chips, stems, beads, anims = [], [], [], []
    for lbl, val, h in examples:
        p = _scr(scene, fab.point(val * 0.55, 0.0))
        chip = _boxed(_tex(lbl, 34, GOLD_LIGHT), GOLD_LIGHT, 0.22, 0.12).move_to([p[0], p[1] + h, 0])
        bead = Dot(radius=0.075, color=GOLD_BRIGHT).move_to([p[0], p[1], 0])
        sg = 1.0 if h > 0 else -1.0
        stem = Line([p[0], p[1] + h - sg * chip[0].height / 2, 0], [p[0], p[1] + sg * 0.07, 0],
                    color=GOLD_MUTED, stroke_width=2.0)
        _hud(scene, VGroup(chip, stem, bead), z=100)
        chips.append(chip); stems.append(stem); beads.append(bead)
        anims.append(AnimationGroup(FadeIn(chip, shift=DOWN * 0.2), Create(stem), FadeIn(bead, scale=0.4)))
    scene.play(LaggedStart(*anims, lag_ratio=0.55), run_time=4.8)

    _wait_until(scene, t0, T["reals"])
    cap.set("كلها عايشة على خط الأعداد الحقيقية", run_time=0.7)

    _wait_until(scene, t0, T["ep2"])
    cap.set("زي ما ذكرنا في الحلقة التانية · الجبر الخطي", GOLD_MUTED, run_time=0.7)

    # ==========================================================
    # ج) المتجه = المؤشر + الطرق التلات
    # ==========================================================
    _wait_until(scene, t0, T["zoom"])
    cap.set("ده الخيط v.. بيتفاعل مع الرقم القياسي c", extra=[
        FadeOut(VGroup(*chips, *stems, *beads)),
        U.animate.set_value(1.2),
    ], run_time=1.5)
    for g in (*chips, *stems, *beads):
        scene.remove(g)

    c.set_value(0.0)
    tv["v"].set_value(0.0)
    scene.play(live.vis.animate.set_value(1.0), tv["v"].animate.set_value(1.0), run_time=0.5)
    scene.play(c.animate.set_value(1.0), run_time=1.3, rate_func=smooth)
    scene.play(ghost.vis.animate.set_value(1.0), tv["g"].animate.set_value(1.0), FadeIn(panel),
               live_num.vis.animate.set_value(1.0), run_time=0.6)
    scene.play(tv["v"].animate.set_value(0.0), tv["cv"].animate.set_value(1.0), run_time=0.4)

    _wait_until(scene, t0, T["zones"])
    cap.set("الرقم القياسي بيتفاعل مع الخيط بـ 3 طرق مختلفة", run_time=0.7)
    scene.play(line.zones.animate.set_value(1.0), run_time=1.5)

    t1 = _hud(scene, _chip(M1, PRESERVE, 22, pad_x=0.28, pad_y=0.13).move_to([3.0, 1.15, 0]))
    t2 = _hud(scene, _chip(M2, REVERSE, 22, pad_x=0.28, pad_y=0.13).move_to([-3.0, 1.15, 0]))
    t3 = _hud(scene, _chip(M3, COLLAPSE, 22, pad_x=0.28, pad_y=0.13).move_to([0.0, 2.1, 0]))
    stem3 = _hud(scene, Line([0, 1.72, 0], [0, y0 + 0.3, 0], color=COLLAPSE, stroke_width=2.0))

    _wait_until(scene, t0, T["m1_chip"])
    scene.play(FadeIn(t1, shift=DOWN * 0.15), c.animate.set_value(1.6), run_time=1.2)

    _wait_until(scene, t0, T["m2_chip"])
    scene.play(FadeIn(t2, shift=DOWN * 0.15), c.animate.set_value(-1.4), run_time=1.4)

    _wait_until(scene, t0, T["m3_chip"])
    scene.play(FadeIn(t3, shift=DOWN * 0.15), Create(stem3), c.animate.set_value(0.0), run_time=1.4)


    # ==========================================================
    # هـ) الطريقة الأولى: ثبات الاتجاه (c > 0)
    # ==========================================================
    _wait_until(scene, t0, T["m1"])
    cap.set("الأولى: ثبات الاتجاه.. وبتتقسم 3 أنواع", PRESERVE,
            extra=[FadeOut(VGroup(t2, t3, stem3)), board.vis.animate.set_value(1.0), c.animate.set_value(1.0)], run_time=1.0)
    scene.play(FadeOut(t1), run_time=0.5)

    _wait_until(scene, t0, T["stretch"])
    cap.set("المط: لما c أكبر من 1، الخيط بيتمط بنفس النسبة", PRESERVE, run_time=0.7)
    scene.play(c.animate.set_value(1.8), run_time=2.2, rate_func=smooth)
    scene.play(c.animate.set_value(1.2), run_time=1.8, rate_func=smooth)

    _wait_until(scene, t0, T["st_ex"])
    for val, rt, wt in ((1.5, 1.2, 0.8), (2.0, 1.1, 0.9), (float(np.pi), 1.2, 1.0), (float(np.sqrt(7)), 1.2, 1.0)):
        scene.play(c.animate.set_value(val), run_time=rt, rate_func=smooth)
        scene.wait(wt)

    _wait_until(scene, t0, T["st_prop"])
    cap.set("بيتمط بطريقة تتناسب مع قيمة الرقم القياسي", PRESERVE, run_time=0.7)
    scene.play(c.animate.set_value(3.0), run_time=2.2, rate_func=smooth)
    scene.play(c.animate.set_value(2.0), run_time=1.8, rate_func=smooth)

    _wait_until(scene, t0, T["same"])
    cap.set("ثبات الطول: c = 1 ← مفيش حاجة بتحصل", PRESERVE, run_time=0.7)
    scene.play(c.animate.set_value(1.0), run_time=1.4, rate_func=smooth)
    ring, rk = ring_pulse(scene, fab, (1.2, 0.0), PRESERVE, r_max=0.9)
    scene.play(rk.animate.set_value(1.0), run_time=1.2, rate_func=rate_functions.ease_out_cubic)
    ring.clear_updaters()
    scene.remove(ring)

    _wait_until(scene, t0, T["same_hold"])
    cap.set("عشان c = 1، الخيط بيفضل ثابت زي ما هو", PRESERVE, run_time=0.7)
    ring, rk = ring_pulse(scene, fab, (1.2, 0.0), PRESERVE, r_max=1.1)
    scene.play(rk.animate.set_value(1.0), run_time=1.4, rate_func=rate_functions.ease_out_cubic)
    ring.clear_updaters()
    scene.remove(ring)

    _wait_until(scene, t0, T["shrink"])
    cap.set("الانكماش: لما c بين 0 و 1، الخيط بينكمش", PRESERVE, run_time=0.7)
    scene.play(c.animate.set_value(0.65), run_time=1.8, rate_func=smooth)

    _wait_until(scene, t0, T["sh_ex"])
    for val, rt, wt in ((0.5, 1.2, 0.9), (2 / 3, 1.1, 1.0), (5 / 8, 1.1, 1.1), (0.15, 1.4, 0.8)):
        scene.play(c.animate.set_value(val), run_time=rt, rate_func=smooth)
        scene.wait(wt)

    _wait_until(scene, t0, T["sh_prop"])
    cap.set("بينكمش بطريقة تتناسب مع قيمة الرقم القياسي برضو", PRESERVE, run_time=0.7)
    scene.play(c.animate.set_value(0.45), run_time=1.8, rate_func=smooth)

    # ==========================================================
    # و) الطريقة الثانية: انعكاس الاتجاه (c < 0)
    # ==========================================================
    _wait_until(scene, t0, T["m2"])
    cap.set("الثانية: انعكاس الاتجاه.. وبتتقسم 3 أنواع", REVERSE, run_time=0.7)
    scene.play(c.animate.set_value(-1.5), run_time=2.6, rate_func=smooth)

    _wait_until(scene, t0, T["rev_stretch"])
    cap.set("المط المعكوس: لما c أقل من -1", REVERSE, run_time=0.7)
    scene.play(c.animate.set_value(-2.2), run_time=1.8, rate_func=smooth)

    _wait_until(scene, t0, T["rev_ex"])
    scene.play(c.animate.set_value(-1.5), run_time=1.0, rate_func=smooth)
    scene.wait(0.6)
    scene.play(c.animate.set_value(-5.0), U.animate.set_value(0.8), run_time=1.5, rate_func=smooth)
    scene.wait(0.3)
    scene.play(c.animate.set_value(-10.0), U.animate.set_value(0.55), run_time=1.6, rate_func=smooth)

    _wait_until(scene, t0, T["rev_prop"])
    cap.set("بيتمط.. لكن في الاتجاه المعاكس 180 درجة", REVERSE, run_time=0.7)
    scene.play(c.animate.set_value(-2.2), U.animate.set_value(1.0), run_time=2.2, rate_func=smooth)

    # القوس 180°
    arc_k = ValueTracker(0.0)
    arc = VMobject()
    arc.set_z_index(13)
    R_ARC = 0.8

    def arc_upd(m):
        k = float(arc_k.get_value())
        th = np.linspace(0, np.pi * k, 48)
        m.set_points_as_corners(fab.point(R_ARC * np.cos(th), R_ARC * np.sin(th), 0.04))
        m.set_fill(opacity=0)
        m.set_stroke(REVERSE, 4.0, min(1.0, 3 * k))

    arc.add_updater(arc_upd)
    arc_upd(arc)
    scene.add(arc)
    lab180 = _hud(scene, _tex(r"180^\circ", 34, REVERSE).move_to(_scr(scene, fab.point(0.0, R_ARC)) + UP * 0.32))

    _wait_until(scene, t0, T["refl"])
    cap.set("الانعكاس الصرف: c = -1 ← بدون أي تغيير في الطول", REVERSE, run_time=0.7)
    scene.play(c.animate.set_value(-1.0), U.animate.set_value(1.2), run_time=2.0, rate_func=smooth)

    _wait_until(scene, t0, T["refl_arc"])
    scene.play(arc_k.animate.set_value(1.0), run_time=1.2)
    scene.play(FadeIn(lab180, scale=0.9), run_time=0.6)

    _wait_until(scene, t0, T["rev_shrink"])
    cap.set("الانكماش المعكوس: c بين 0 و -1", REVERSE, run_time=0.7)
    scene.play(c.animate.set_value(-0.7), run_time=1.6, rate_func=smooth)

    _wait_until(scene, t0, T["rev_sh_ex"])
    for val, rt, wt in ((-0.5, 1.2, 1.0), (-7 / 9, 1.2, 1.1), (-0.2, 1.4, 0.8)):
        scene.play(c.animate.set_value(val), run_time=rt, rate_func=smooth)
        scene.wait(wt)

    _wait_until(scene, t0, T["rev_sh_end"])
    cap.set("ينكمش.. لكن في الاتجاه المعاكس 180 درجة برضو", REVERSE, run_time=0.7)
    scene.play(arc_k.animate.set_value(0.0), FadeOut(lab180), c.animate.set_value(-0.45), run_time=1.6)
    arc.clear_updaters()
    scene.remove(arc, lab180)

    # ==========================================================
    # ز) الطريقة الثالثة: الانهيار (c = 0)
    # ==========================================================
    _wait_until(scene, t0, T["m3"])
    cap.set("التالتة: الانهيار.. في حالة واحدة بس لما c = 0", COLLAPSE, run_time=0.7)

    _wait_until(scene, t0, T["m3_zero"])
    ring, rk = ring_pulse(scene, fab, (0.0, 0.0), COLLAPSE, r_max=1.3, w=5.0)
    scene.play(c.animate.set_value(0.0), run_time=1.8, rate_func=smooth)
    scene.play(rk.animate.set_value(1.0), run_time=1.3, rate_func=rate_functions.ease_out_cubic)
    ring.clear_updaters()
    scene.remove(ring)

    _wait_until(scene, t0, T["m3_ring"])
    cap.set("المتجه بينهار على نفسه عند نقطة البداية", COLLAPSE, run_time=0.7)
    ring, rk = ring_pulse(scene, fab, (0.0, 0.0), COLLAPSE, r_max=1.5, w=5.0)
    scene.play(rk.animate.set_value(1.0), run_time=1.5, rate_func=rate_functions.ease_out_cubic)
    ring.clear_updaters()
    scene.remove(ring)

    # ==========================================================
    # ح) جسر للمشهد الجاي + تنظيف مع نهاية الصوت
    # ==========================================================
    _wait_until(scene, t0, T["sweep"])
    cap.set("ده المفتاح كله: حرّك الرقم والخيط بيتفاعل معاه", GOLD_BRIGHT, run_time=0.7)
    scene.play(c.animate.set_value(2.4), run_time=1.6, rate_func=smooth)
    scene.play(c.animate.set_value(-2.0), run_time=2.2, rate_func=smooth)
    scene.play(c.animate.set_value(1.0), run_time=1.4, rate_func=smooth)

    _wait_until(scene, t0, T["bridge"])
    cap.set("يلا نشوف إزاي التفاعل ده بيتم جبريًا!", GOLD_LIGHT, run_time=0.7)
    scene.wait(2.2)

    _wait_until(scene, t0, T["close"])
    cap.clear(extra=[
        live.vis.animate.set_value(0.0), ghost.vis.animate.set_value(0.0),
        tv["cv"].animate.set_value(0.0), tv["g"].animate.set_value(0.0),
        live_num.vis.animate.set_value(0.0), board.vis.animate.set_value(0.0),
        FadeOut(panel), FadeOut(band),
        line.vis.animate.set_value(0.0),
    ], run_time=0.9)
    scene.move_camera(
        phi=0, theta=THETA_2D,
        added_anims=[win.k.animate.set_value(0.0), fab.fo.animate.set_value(0.0), FadeOut(title)],
        run_time=1.6,
    )
    scene.play(FadeOut(win), run_time=0.5)
    for m in (line, ghost, live, tags, live_num, board, fab, win):
        m.clear_updaters()
    scene.remove(line, ghost, live, tags, live_num, board, fab, band, panel)
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    _wait_until(scene, t0, T["end"])

class Dev(ThreeDScene):
    def construct(self):
        play_scene02(self)