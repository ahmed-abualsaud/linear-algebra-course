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
from common.mobjects.fabric3d import MachFabric3D, LoweredFabric3D, FabricThread, make_window
from episode_06_common import (
    _ar, _tex, _boxed, _fit, _Cap, _wait_until,
    _hud, _scr, ring_pulse, LiveNumber, PlaneThread,
    play_chapter_title,
)

# الحلقة 06 — المشهد 3: كيف تتم عملية الضرب جبريًا؟
# مستوى إحداثيات مائل ميل بسيط (عشان الأرقام تتقري)، والمعادلة بتتبني في بطاقة زجاجية على الجنب
# وكل رقم فيها بيتحرك مع الجزء اللي بيمثله في الرسمة.
#   المتجه: الذيل (1,2) ، المركبات (2,1) ، النهاية (3,3)   (اخترنا أرقام صغيرة عشان نفضل في الإطار من غير زووم)
#   FAST=1  → معاينة سريعة

FAST = bool(os.environ.get("FAST"))

PHI = 28 * DEGREES          # ميل بسيط جدًا
THETA = -90 * DEGREES
THETA_2D = -90 * DEGREES

S = 0.65                    # طول وحدة الإحداثيات (بوحدات النسيج)
Q0 = (2.0, 2.0)             # الإحداثي اللي بيقع على مركز الشبكة (عدد صحيح عشان خطوط الشبكة = أعداد صحيحة)
FC = np.array([2.2, -0.75, 0.0])     # الكاميرا بتبص يمين شوية → المستوى يروح شمال والبطاقة تاخد اليمين

TAIL = (1.0, 2.0)
VEC = (2.0, 1.0)

E1C = "#6FA8FF"             # e1 (أزرق)
E2C = "#E58BBF"             # e2 (وردي)
CCOL = TEAL                 # الرقم القياسي c (زي المشهد 2)
REVERSE_C = "#B58CF0"       # لون الانعكاس (زي المشهد 2)
COLLAPSE_C = GOLD_BRIGHT    # لون الانهيار
VCOL = COPPER_TERRA         # المتجه v

CARD_C = (4.1, -0.35)
CARD_W, CARD_H = 4.4, 5.3
DY = -0.5                   # إزاحة محتوى البطاقة (البطاقة نزلت 0.5)
X_LEFT = CARD_C[0] - CARD_W / 2 + 0.42       # حافة الصفوف اليسرى جوه البطاقة

T = {
    "open": 4.0,                 # فتح النافذة بعد عنوان الفصل مباشرة (4.0s)
    "rule": 6.6,                 # بطاقة القاعدة العامة مع أول جملة (4.2 -> 13.8)
    "axes": 14.8,                # "يعني مثلاً لنفترض إن عندي متجه v..."
    "axes_2d": 20.2,             # "والمتجه ده موجود في فضاء متجهات ثنائي الأبعاد"
    "tail": 25.6,                # "بس المرة دي مش هحط المتجه عند نقطة الأصل"
    "tail_pt": 35.8,             # "وخلينا المرة دي نحطه في أي نقطة تانية... (1, 2)"
    "comps": 44.4,               # "والصيغة الرياضية للمتجه v..."
    "tip": 48.0,                 # رسم المتجه v ونهايته
    "v_def": 52.7,               # تثبيت معادلة v بعد "2e1 + 1e2" مباشرة
    "c3": 54.0,                  # "تخيل بقى إني عايز أضرب المتجه v ده في الرقم 3"
    "c3_eq": 59.5,               # "فعملية الضرب هتكون بالشكل ده" (+ وقفة 64.1)
    "ruler": 64.1,               # "لو لاحظت من على الرسمة... طوله تضاعف تلات مرات"
    "c34": 74.3,                 # "طيب، تعال نجرب مثلاً حالة الانكماش..."
    "c34_val": 84.5,             # "وليكن مثلاً 3/4"
    "c34_eq": 87.3,              # "فعملية الضرب هتكون بالشكل ده" (+ وقفة 92.1)
    "c34_note": 92.1,            # "وبرضو كل اللي عملناه هنا إننا ضربنا..."
    "cm2": 99.5,                 # "طيب، لو ضربنا المتجه v في -2، إيه اللي ممكن يحصل؟"
    "cm2_anim": 105.5,           # "طول المتجه v هيتمدد للضعف، لكن في الاتجاه المعاكس 180 درجة"
    "cm2_eq": 115.3,             # "ونفس الكلام هنا، هنضرب مركبات المتجه v في -2 بالشكل ده"
    "c0": 122.7,                 # "آخر حاجة عاوزين نجربها هي لما نضرب المتجه v في صفر"
    "c0_tail": 128.5,            # "إن المتجه هينهار عند نقطة البداية (1, 2)"
    "c0_collapse1": 141.8,       # "فلما نضرب المتجه في صفر، هينهار عند نفس النقطة"
    "c0_origin": 147.5,          # "ولو كان المتجه خارج من نقطة الأصل... فهينهار عند نقطة الأصل برضو"
    "c0_eq": 156.3,              # "ولما نضرب مركبات المتجه v في صفر، النتيجة هتكون بالشكل ده"
    "zero_link": 164.0,          # "لو بصيت للصيغة الرياضية... عدت عليك الحلقة اللي فاتت"
    "zero_id": 173.9,            # "تحديداً لما اتكلمنا عن قاعدة المحايد الجمعي / شرط نقطة الأصل"
    "zero_diff": 187.7,          # "تشابه صيغة متجه الصفر... 0e1 + 0e2"
    "zero_diff2": 202.5,         # "تشابه في الصيغة الجبرية... لكن المعنى الهندسي بيختلف"
    "zero_origin": 219.0,        # "فكرة وجود نقطة أصل مرجعية وحيدة وثابتة"
    "zero_en": 231.0,            # "0e1 + 0e2 لحد 0en"
    "zero_move": 239.5,          # "أما الناتج عن الضرب في صفر معناه صفر حركة / انهيار"
    "zero_unify": 258.0,         # "والجبر الخطي بيوحد المفهومين في كائن واحد: متجه الصفر"
    "line": 271.8,               # "بعد ما عرفنا إزاي المتجه بيتفاعل هندسياً وجبرياً"
    "line_scan": 282.0,          # "وإزاي عملية الضرب دي بيتم تطبيقها جبرياً..."
    "ready": 288.5,              # "فإحنا كده بقينا جاهزين نشوف القواعد أو الشروط..."
    "close": 299.2,              # قفل النافذة عشان تقفل مع نهاية الكلام (303.2)
    "end": 303.5,
}


def W(qx, qy):
    """إحداثيات المستوى (q) → إحداثيات النسيج (world)."""
    return ((qx - Q0[0]) * S, (qy - Q0[1]) * S)


def mt(*parts, size=32, colors=None, color=IVORY_WHITE):
    m = MathTex(*parts, tex_template=mach_math_template, font_size=size, color=color)
    for i, col in (colors or {}).items():
        m[i].set_color(col)
    return m


def halo(m, w=5.0):
    """خلفية سودا رفيعة حوالين الحروف عشان خطوط الشبكة ما تلخبطش القراءة."""
    m.set_stroke(BLACK, w, background=True)
    return m


# ==============================================================
# ==============================================================
def play_scene03(scene):
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    t0 = scene.time
    cap = _Cap(scene, x=-2.2, max_w=6.9, wrap=True)

    fab = LoweredFabric3D(nx=17, ny=9, nz=3, pitch=S, zs=[-3, -2, -1, 0], samples=18 if FAST else 30,
                          focus=0.5, spread=3.0, edge_w=10.0, edge_pow=2.5, center_dip=0.0)
    fab.bind_camera(scene.camera)
    fab.fo.set_value(0.9)
    fab.edge_k.set_value(2.2)
    win = _hud(scene, make_window(), z=50)

    def P3(qx, qy, lift=0.0):
        return fab.point(*W(qx, qy), lift)

    def SC(qx, qy):
        return _scr(scene, P3(qx, qy))

    # ==========================================================
    # أ) العنوان المنفصل في أول 4 ثواني ثم النافذة
    # ==========================================================
    scene.wait(0.4)
    title = play_chapter_title(
        scene, "الفصل الثالث", "كيف تتم عملية الضرب جبريًا؟",
        k_in=0.5, t_in=0.7, hold=1.6, t_out=0.8,
    )

    _wait_until(scene, t0, T["open"])
    scene.camera.frame_center = FC
    scene.set_camera_orientation(phi=48 * DEGREES, theta=-100 * DEGREES)
    scene.add(fab, win)
    scene.bring_to_front(title)
    scene.move_camera(
        phi=PHI, theta=THETA,
        added_anims=[
            win.k.animate.set_value(1.0),
            fab.edge_k.animate.set_value(1.0),
            title.animate.move_to([win.FULL_W / 2 - 0.22, win.FULL_H / 2 - 0.26, 0], aligned_edge=UR),
        ],
        run_time=2.6,
    )

    # ---------- المتحكمات ----------
    c = ValueTracker(1.0)
    c_orig = ValueTracker(1.0)
    one = ValueTracker(1.0)
    gv, g1, g2 = ValueTracker(0.0), ValueTracker(0.0), ValueTracker(0.0)
    tv_t, l1_t, l2_t = ValueTracker(0.0), ValueTracker(0.0), ValueTracker(0.0)

    drv = Mobject()

    def drive(_m):
        cc = float(c.get_value())
        tv_t.set_value(cc * gv.get_value())
        l1_t.set_value(cc * g1.get_value())
        l2_t.set_value(cc * g2.get_value())

    drv.add_updater(drive)
    scene.add(drv)

    tx, ty = W(*TAIL)
    ghost = PlaneThread(fab, one, (tx, ty), (VEC[0] * S, VEC[1] * S), COPPER_TERRA, gain=0.42, width=3.0)
    leg1 = PlaneThread(fab, l1_t, (tx, ty), (VEC[0] * S, 0.0), E1C, width=3.6, tip_len=0.22, tip_w=0.15)
    leg2 = PlaneThread(fab, l2_t, (tx, ty), (0.0, VEC[1] * S), E2C, width=3.6, tip_len=0.22, tip_w=0.15,
                       start_fn=lambda: (tx + VEC[0] * S * l1_t.get_value(), ty))
    vec = PlaneThread(fab, tv_t, (tx, ty), (VEC[0] * S, VEC[1] * S), COPPER_TERRA, width=5.0)
    ox, oy = W(0.0, 0.0)
    vec0 = PlaneThread(fab, c_orig, (ox, oy), (VEC[0] * S, VEC[1] * S), COPPER_TERRA, gain=0.9, width=4.4)
    for m, z in ((ghost, 10), (leg1, 11), (leg2, 11), (vec, 12), (vec0, 12)):
        m.set_z_index(z)
        m.add_updater(lambda mm: mm.update_geometry())
        scene.add(m)

    # ---------- المحاور وأرقامها ----------
    def make_axes():
        xs = np.linspace(-4.3, 8.3, 40)
        ys = np.linspace(-1.7, 6.3, 40)
        ax = VMobject().set_points_as_corners(np.array([P3(x, 0.0, 0.02) for x in xs]))
        ay = VMobject().set_points_as_corners(np.array([P3(0.0, y, 0.02) for y in ys]))
        for a in (ax, ay):
            a.set_fill(opacity=0)
            a.set_stroke(IVORY_WHITE, 2.4, 0.75)
        g = VGroup(ax, ay)
        g.set_z_index(8)
        return g

    axes = make_axes()
    labs = VGroup()
    for n in range(-3, 8):
        lb = halo(_tex(str(n), 24, VCOL if n == 0 else E1C))
        p = SC(n, 0.0)
        lb.move_to([p[0] - (0.17 if n == 0 else 0.0), p[1] - 0.25, 0])
        labs.add(lb)
    for n in (-1, 1, 2, 3, 4, 5):
        lb = halo(_tex(str(n), 24, E2C))
        p = SC(0.0, n)
        lb.move_to([p[0] - 0.24, p[1], 0])
        labs.add(lb)
    _hud(scene, labs, z=100)

    basis = []
    for col, d in ((E1C, (S, 0.0)), (E2C, (0.0, S))):
        b = PlaneThread(fab, one, (ox, oy), d, col, width=3.4, tip_len=0.2, tip_w=0.14)
        b.set_z_index(9)
        b.add_updater(lambda mm: mm.update_geometry())
        scene.add(b)
        basis.append(b)
    b1_lab = _hud(scene, halo(mt(r"\mathbf{e}_1", size=26, color=E1C)).move_to(SC(1.0, 0.0) + np.array([0.12, 0.33, 0])))
    b2_lab = _hud(scene, halo(mt(r"\mathbf{e}_2", size=26, color=E2C)).move_to(SC(0.0, 1.0) + np.array([0.42, 0.1, 0])))

    # ---------- بطاقة المعادلات ----------
    card = MachCard(width=CARD_W, height=CARD_H, center=[CARD_C[0], CARD_C[1], 0], title="الضرب جبريًا")
    scene.camera.add_fixed_in_frame_mobjects(card)

    # ---------- تعليقات النهاية ----------
    tips = {
        "v": mt(r"\mathbf{v}", size=34, colors={0: VCOL}),
        "3": mt("3", r"\mathbf{v}", size=34, colors={0: CCOL, 1: VCOL}),
        "34": mt(r"\tfrac{3}{4}", r"\mathbf{v}", size=34, colors={0: CCOL, 1: VCOL}),
        "m2": mt("-2", r"\mathbf{v}", size=34, colors={0: CCOL, 1: VCOL}),
        "0": mt("0", r"\mathbf{v}", size=34, colors={0: CCOL, 1: VCOL}),
    }
    tip_vis = {k: ValueTracker(0.0) for k in tips}
    tip_last = {}
    for m in tips.values():
        m.set_opacity(0)
    tips_g = VGroup(*tips.values())
    _hud(scene, tips_g, z=100)

    for m_ in tips.values():
        halo(m_)

    fixed_rects = [(float(lb.get_center()[0]), float(lb.get_center()[1]), 0.22, 0.17) for lb in labs]
    dyn = {}
    smooth_pos = {}
    CANDS = [(0, 0), (0, .3), (0, -.3), (.36, 0), (-.36, 0), (.36, .3), (-.36, .3), (.36, -.3), (-.36, -.3),
             (0, .6), (0, -.6), (.72, 0), (-.72, 0)]

    def free(pos, hw, hh, others=()):
        for dx, dy in CANDS:
            x, y = pos[0] + dx, pos[1] + dy
            if all(abs(x - cx) >= hw + rw and abs(y - cy) >= hh + rh for (cx, cy, rw, rh) in (*fixed_rects, *others)):
                return np.array([x, y])
        return np.array([pos[0], pos[1]])

    def ease(key, target, k=0.3):
        cur = smooth_pos.get(key)
        cur = target if cur is None else cur + (target - cur) * k
        smooth_pos[key] = cur
        return cur

    settle = [0.0]
    prev_c = [None]

    def tips_upd(_m):
        cc = float(c.get_value())
        if prev_c[0] is not None and abs(cc - prev_c[0]) > 2e-4:
            settle[0] = max(0.0, settle[0] - 0.4)
        else:
            settle[0] = min(1.0, settle[0] + 0.08)
        prev_c[0] = cc
        p = SC(TAIL[0] + VEC[0] * cc, TAIL[1] + VEC[1] * cc)
        p0 = SC(TAIL[0], TAIL[1])
        pc = SC(TAIL[0] + VEC[0] * cc, TAIL[1])
        d = np.array([p[0] - p0[0], p[1] - p0[1]], dtype=float)
        nd = float(np.hypot(*d))
        d = d / nd if nd > 1e-6 else np.array([1.0, 0.0])
        segs_ = [(p0, p), (p0, pc), (pc, p)]

        def seg_d(q, a_, b_):
            a_ = np.array(a_[:2], float); b_ = np.array(b_[:2], float)
            ab = b_ - a_
            t = float(np.clip(np.dot(q - a_, ab) / max(np.dot(ab, ab), 1e-9), 0, 1))
            return float(np.hypot(*(q - (a_ + ab * t))))

        best, best_s = None, 1e9
        small = float(tip_vis["v"].get_value()) > 0.5
        for R in ((0.4, 0.55, 0.8) if small else (0.62, 0.85, 1.1)):
            for k in range(16):
                ang = np.arctan2(d[1], d[0]) + (k // 2 + 1) // 1 * (np.pi / 8) * (1 if k % 2 == 0 else -1) * (1 if k else 0)
                q = np.array([p[0] + R * np.cos(ang), p[1] + R * np.sin(ang)])
                if not (-5.9 < q[0] < 1.6 and -3.3 < q[1] < 3.6):
                    continue
                if any(abs(q[0] - cx) < (0.2 if small else 0.45) + rw and abs(q[1] - cy) < 0.22 + rh for (cx, cy, rw, rh) in fixed_rects):
                    continue
                if min(seg_d(q, a_, b_) for a_, b_ in segs_) < (0.28 if small else 0.5):
                    continue
                sc_ = R * 2 + abs(k // 2) * 0.1
                if sc_ < best_s:
                    best, best_s = q, sc_
        ins, ins_s, ins_dv = None, 0.0, 1e9
        hv = np.array([p[0] - p0[0], p[1] - p0[1]], float)
        nv = np.array([-hv[1], hv[0]]) / max(float(np.hypot(*hv)), 1e-6)
        cor = np.array(pc[:2], float) - np.array(p0[:2], float)
        if float(np.dot(nv, cor)) < 0:
            nv = -nv
        for t_ in (0.5, 0.42, 0.58, 0.34, 0.66):
            for o_ in (0.28, 0.36, 0.45, 0.55):
                q = np.array(p0[:2], float) + hv * t_ + nv * o_
                dm = min(seg_d(q, a_, b_) for a_, b_ in segs_)
                dv = seg_d(q, p0, p)
                if dm >= 0.27 and (ins is None or ins_s < 0.27 or dv < ins_dv):
                    ins, ins_s, ins_dv = q, dm, dv
                elif ins is None or (ins_s < 0.27 and dm > ins_s):
                    ins, ins_s, ins_dv = q, dm, dv
        if (not small) and ins is not None and ins_s >= 0.27 and float(np.dot(nv, cor)) > 0.5:
            tgt = ins
        else:
            tgt = best if best is not None else free(np.array([p[0] + d[0] * 0.62, p[1] + d[1] * 0.5]), 0.45, 0.22)
        pos = ease("tip", tgt)
        dyn["tip"] = (float(pos[0]), float(pos[1]), 0.45, 0.22)
        for k, m in tips.items():
            m.move_to([pos[0] - (0.2 if k == "m2" else 0.0), pos[1] + (0.17 if k == "34" else 0.0), 0])
            a = round(float(tip_vis[k].get_value()) * settle[0], 3)
            if tip_last.get(k) != a:
                m.set_opacity(a)
                tip_last[k] = a

    tips_g.add_updater(tips_upd)
    scene.add(tips_g)

    # ---------- أرقام حية على المركبتين ----------
    lab_vis = ValueTracker(0.0)
    n1 = LiveNumber(lambda: VEC[0] * l1_t.get_value(), size=30, color=E1C, decimals=2, int_slots=1,
                    trim=True, center=True)
    n2 = LiveNumber(lambda: VEC[1] * l2_t.get_value(), size=30, color=E2C, decimals=2, int_slots=1,
                    trim=True, center=True)
    for n_ in (n1, n2):
        for g_ in n_.submobjects:
            halo(g_, 4.0)
        _hud(scene, n_, z=100)
    holder = VGroup(n1, n2)

    def labs_upd(_m):
        cc = float(c.get_value())
        a = float(lab_vis.get_value()) * float(np.clip((abs(cc) - 0.12) / 0.2, 0, 1))
        n1.vis.set_value(a)
        n2.vis.set_value(a)
        sg = 1.0 if cc >= 0 else -1.0
        e1 = float(l1_t.get_value())
        e2 = float(l2_t.get_value())
        p1 = SC(TAIL[0] + VEC[0] * e1 / 2, TAIL[1])
        p2 = SC(TAIL[0] + VEC[0] * e1, TAIL[1] + VEC[1] * e2 / 2)
        tip_r = dyn.get("tip")
        o1 = (tip_r,) if tip_r else ()
        t1 = free(np.array([p1[0], p1[1] - 0.27 * sg - (0.08 if sg > 0 else 0.0)]), 0.3, 0.2, o1)
        pos1 = ease("n1", t1)
        r1 = (float(pos1[0]), float(pos1[1]), 0.3, 0.2)
        t2 = free(np.array([p2[0] + (0.4 if sg > 0 else -0.62), p2[1] - 0.06]), 0.3, 0.2, (*o1, r1))
        pos2 = ease("n2", t2)
        n1.org = np.array([pos1[0], pos1[1], 0.0])
        n2.org = np.array([pos2[0], pos2[1], 0.0])

    holder.add_updater(labs_upd)
    scene.add(holder)

    # ==========================================================
    # ب) القاعدة العامة: نضرب الرقم في كل مركبة
    # ==========================================================
    _wait_until(scene, t0, T["rule"])
    scene.play(card.animate_shell(run_time=1.4))
    ruleA = mt("c", "(", "a", r"\mathbf{e}_1", "+", "b", r"\mathbf{e}_2", ")", size=38,
               colors={0: CCOL, 2: E1C, 3: E1C, 5: E2C, 6: E2C})
    ruleB = mt("=", "(", "c", "a", ")", r"\mathbf{e}_1", "+", "(", "c", "b", ")", r"\mathbf{e}_2", size=34,
               colors={2: CCOL, 3: E1C, 5: E1C, 8: CCOL, 9: E2C, 11: E2C})
    ruleA.move_to([CARD_C[0], 0.85 + DY, 0])
    ruleB.move_to([CARD_C[0], 0.0 + DY, 0])
    _fit(ruleB, 3.8)
    _hud(scene, VGroup(ruleA, ruleB), z=100)
    cap.set("كل اللي بنعمله: بنضرب الرقم القياسي في كل مركبة من مركبات المتجه", run_time=0.7)
    scene.play(FadeIn(ruleA, shift=UP * 0.12), run_time=0.8)
    scene.wait(0.8)
    scene.play(LaggedStart(*[FadeIn(p) for p in ruleB], lag_ratio=0.14), run_time=2.4)

    # ==========================================================
    # ج) المستوى: محاور ← الذيل ← المركبات ← النهاية
    # ==========================================================
    _wait_until(scene, t0, T["axes"])
    cap.set("لنفترض متجه v في فضاء متجهات ثنائي الأبعاد", run_time=0.7)
    scene.play(FadeIn(axes), FadeIn(labs), basis[0].vis.animate.set_value(1.0), basis[1].vis.animate.set_value(1.0),
               FadeIn(b1_lab), FadeIn(b2_lab), FadeOut(VGroup(ruleA, ruleB)), run_time=1.6)

    _wait_until(scene, t0, T["axes_2d"])
    scene.play(Indicate(b1_lab, color=E1C, scale_factor=1.2), Indicate(b2_lab, color=E2C, scale_factor=1.2), run_time=1.4)

    # الذيل
    _wait_until(scene, t0, T["tail"])
    cap.set("المرة دي مش هنحط المتجه عند نقطة الأصل", GOLD_BRIGHT, run_time=0.7)
    rg0, rk0 = ring_pulse(scene, fab, W(0.0, 0.0), STONE_AXIS, r_max=0.9, w=4.0)
    scene.play(rk0.animate.set_value(1.0), run_time=1.3, rate_func=rate_functions.ease_out_cubic)
    rg0.clear_updaters()
    scene.remove(rg0)

    _wait_until(scene, t0, T["tail_pt"])
    cap.set("نحط نقطة البداية عند النقطة (1, 2)", GOLD_BRIGHT, run_time=0.7)
    tail_dot = _hud(scene, Dot(radius=0.09, color=GOLD_BRIGHT).move_to(SC(*TAIL)))
    tail_chip = _hud(scene, _boxed(mt("(1,2)", size=30, color=GOLD_BRIGHT), GOLD_BRIGHT, 0.14, 0.07)
                     .move_to(SC(*TAIL) + np.array([-0.78, 0.42, 0])))
    proj_t = VGroup(
        DashedLine(P3(*TAIL, 0.03), P3(TAIL[0], 0.0, 0.03), color=GOLD_BRIGHT, stroke_width=2.0),
        DashedLine(P3(*TAIL, 0.03), P3(0.0, TAIL[1], 0.03), color=GOLD_BRIGHT, stroke_width=2.0),
    )
    proj_t.set_z_index(9)
    row_tail = _hud(scene, VGroup(_ar("نقطة البداية", 22, IVORY_WHITE, True), mt("(1,2)", size=34, color=GOLD_BRIGHT))
                    .arrange(LEFT, buff=0.35).move_to([CARD_C[0], 0.65 + DY, 0]))
    ghost.vis.set_value(0.0)
    scene.play(FadeIn(tail_dot, scale=0.4), Create(proj_t), FadeIn(tail_chip, shift=DOWN * 0.1),
               FadeIn(row_tail, shift=UP * 0.1), run_time=1.8)

    # المركبات
    _wait_until(scene, t0, T["comps"])
    cap.set("الصيغة الرياضية للمتجه v: 2e1 + 1e2", IVORY_WHITE, run_time=0.7)
    row_comp = _hud(scene, VGroup(_ar("المركبات", 22, IVORY_WHITE, True),
                                  mt("(", "2", ",", "1", ")", size=34, colors={1: E1C, 3: E2C}))
                    .arrange(LEFT, buff=0.35).move_to([CARD_C[0], -0.15 + DY, 0]))
    scene.play(leg1.vis.animate.set_value(1.0), g1.animate.set_value(1.0), lab_vis.animate.set_value(1.0),
               FadeIn(row_comp, shift=UP * 0.1), run_time=1.4)
    scene.play(leg2.vis.animate.set_value(1.0), g2.animate.set_value(1.0), run_time=1.2)

    # النهاية
    _wait_until(scene, t0, T["tip"])
    tip_dot = _hud(scene, Dot(radius=0.09, color=COPPER_TERRA).move_to(SC(TAIL[0] + VEC[0], TAIL[1] + VEC[1])))
    tip_chip = _hud(scene, _boxed(mt("(3,3)", size=30, color=COPPER_TERRA), COPPER_TERRA, 0.14, 0.07)
                    .move_to(SC(3.0, 3.0) + np.array([1.0, -0.12, 0])))
    proj_p = VGroup(
        DashedLine(P3(3.0, 3.0, 0.03), P3(3.0, 0.0, 0.03), color=COPPER_TERRA, stroke_width=2.0),
        DashedLine(P3(3.0, 3.0, 0.03), P3(0.0, 3.0, 0.03), color=COPPER_TERRA, stroke_width=2.0),
    )
    proj_p.set_z_index(9)
    row_tip = _hud(scene, VGroup(_ar("النهاية", 22, IVORY_WHITE, True), mt("(3,3)", size=34, color=COPPER_TERRA))
                   .arrange(LEFT, buff=0.35).move_to([CARD_C[0], -0.95 + DY, 0]))
    scene.play(gv.animate.set_value(1.0), ghost.vis.animate.set_value(1.0), vec.vis.animate.set_value(1.0),
               run_time=1.2)
    scene.play(FadeIn(tip_dot, scale=0.4), Create(proj_p), FadeIn(tip_chip, shift=DOWN * 0.1),
               FadeIn(row_tip, shift=UP * 0.1), tip_vis["v"].animate.set_value(1.0), run_time=1.2)

    _wait_until(scene, t0, T["v_def"])
    v_def = mt(r"\mathbf{v}", "=", "2", r"\mathbf{e}_1", "+", "1", r"\mathbf{e}_2", size=36,
               colors={0: VCOL, 2: E1C, 3: E1C, 5: E2C, 6: E2C})
    v_def.move_to([CARD_C[0], 1.45 + DY, 0])
    _hud(scene, v_def, z=100)
    scene.play(FadeOut(VGroup(row_tail, row_comp, row_tip, proj_t, proj_p, tail_chip, tip_chip, tail_dot, tip_dot,
                              b1_lab, b2_lab)),
               FadeIn(v_def, shift=UP * 0.1), basis[0].vis.animate.set_value(0.0),
               basis[1].vis.animate.set_value(0.0), run_time=1.2)

    # ---------- دوال بناء المعادلات ----------
    def r2(cs, a="2", b="1"):
        return mt("=", "(", cs, r"\cdot", a, ")", r"\mathbf{e}_1", "+", "(", cs, r"\cdot", b, ")", r"\mathbf{e}_2",
                  size=32, colors={2: CCOL, 4: E1C, 6: E1C, 9: CCOL, 11: E2C, 13: E2C})

    def r3(x, op, y):
        return mt("=", x, r"\mathbf{e}_1", op, y, r"\mathbf{e}_2", size=34,
                  colors={1: E1C, 2: E1C, 4: E2C, 5: E2C})

    ROW_Y = tuple(y + DY for y in (0.6, -0.1, -0.8, -1.5))

    def place(rows):
        for r, y in zip(rows, ROW_Y):
            _fit(r, 3.75)
            r.move_to([X_LEFT, y, 0], aligned_edge=LEFT)
        _hud(scene, VGroup(*rows), z=100)
        return rows

    def reveal(row, rt=1.0):
        return LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in row], lag_ratio=0.15, run_time=rt)

    def swap_block(old):
        scene.play(FadeOut(VGroup(*old)), run_time=0.7)

    # ==========================================================
    # د) ×3 : المط
    # ==========================================================
    _wait_until(scene, t0, T["c3"])
    cap.set("نضرب v في الرقم 3: بنضرب 3 في كل مركبة", CCOL, run_time=0.7)
    blk = place([mt("3", r"\mathbf{v}", size=40, colors={0: CCOL, 1: VCOL}),
                 r2("3"), r3("6", "+", "3")])
    scene.play(FadeIn(blk[0], shift=UP * 0.1), tip_vis["v"].animate.set_value(0.0), run_time=0.8)

    _wait_until(scene, t0, T["c3_eq"])
    scene.play(reveal(blk[1], 1.4))
    scene.play(c.animate.set_value(3.0), tip_vis["3"].animate.set_value(1.0), reveal(blk[2], 2.2),
               run_time=2.8, rate_func=smooth)

    # المسطرة: 3 نسخ من v ورا بعض
    _wait_until(scene, t0, T["ruler"])
    cap.set("لو لاحظت: v اتمط وطوله تضاعف 3 مرات", GOLD_BRIGHT, run_time=0.7)
    segs, dots, vlabs = VGroup(), VGroup(), VGroup()
    for k in (1, 2, 3):
        sg = VMobject().set_points_as_corners(np.array([P3(TAIL[0] + VEC[0] * t, TAIL[1] + VEC[1] * t, 0.04)
                                                         for t in np.linspace(k - 1, k, 14)]))
        sg.set_fill(opacity=0)
        sg.set_stroke(GOLD_BRIGHT if k % 2 else COPPER_TERRA, 7.5, 0.9)
        sg.set_z_index(13)
        segs.add(sg)
        dots.add(_hud(scene, Dot(radius=0.075, color=IVORY_WHITE).move_to(SC(TAIL[0] + VEC[0] * k, TAIL[1] + VEC[1] * k))))
        mid = SC(TAIL[0] + VEC[0] * (k - 0.5), TAIL[1] + VEC[1] * (k - 0.5))
        vlabs.add(_hud(scene, halo(mt(r"\mathbf{v}", size=30, color=GOLD_BRIGHT)).move_to(mid + np.array([-0.2, 0.36, 0]))))
    scene.play(lab_vis.animate.set_value(0.0), run_time=0.4)
    scene.play(LaggedStart(*[AnimationGroup(Create(sg), FadeIn(d, scale=0.4), FadeIn(vl, shift=DOWN * 0.1))
                             for sg, d, vl in zip(segs, dots, vlabs)], lag_ratio=0.7), run_time=3.2)
    scene.wait(2.4)
    scene.play(FadeOut(VGroup(segs, dots, vlabs)), lab_vis.animate.set_value(1.0), run_time=0.8)

    # ==========================================================
    # هـ) ×3/4 : الانكماش
    # ==========================================================
    _wait_until(scene, t0, T["c34"])
    swap_block(blk)
    cap.set("نجرب حالة الانكماش: نضرب v في رقم بين الصفر والواحد", CCOL, run_time=0.7)
    blk = place([mt(r"\tfrac{3}{4}", r"\mathbf{v}", size=40, colors={0: CCOL, 1: VCOL}),
                 r2(r"\tfrac{3}{4}"), r3(r"\tfrac{3}{2}", "+", r"\tfrac{3}{4}"),
                 mt("=", "1.5", r"\mathbf{e}_1", "+", "0.75", r"\mathbf{e}_2", size=34,
                    colors={1: E1C, 2: E1C, 4: E2C, 5: E2C})])
    scene.play(c.animate.set_value(1.0), tip_vis["3"].animate.set_value(0.0), tip_vis["v"].animate.set_value(1.0),
               run_time=1.6, rate_func=smooth)

    _wait_until(scene, t0, T["c34_val"])
    cap.set("وليكن مثلاً 3/4", CCOL, run_time=0.5)
    scene.play(FadeIn(blk[0], shift=UP * 0.1), tip_vis["v"].animate.set_value(0.0), run_time=0.8)

    _wait_until(scene, t0, T["c34_eq"])
    scene.play(reveal(blk[1], 1.3))
    scene.play(c.animate.set_value(0.75), tip_vis["34"].animate.set_value(1.0), reveal(blk[2], 1.9),
               run_time=2.4, rate_func=smooth)
    scene.play(reveal(blk[3], 1.1))

    _wait_until(scene, t0, T["c34_note"])
    cap.set("برضو كل اللي عملناه: ضربنا الرقم القياسي في مركبات المتجه", CCOL, run_time=0.7)
    scene.play(Indicate(blk[1], color=CCOL, scale_factor=1.06), run_time=1.2)

    # ==========================================================
    # و) ×(−2) : المط المعكوس
    # ==========================================================
    _wait_until(scene, t0, T["cm2"])
    swap_block(blk)
    cap.set("طيب لو ضربنا v في -2.. إيه اللي ممكن يحصل؟", REVERSE_C, run_time=0.7)
    blk = place([mt("-2", r"\mathbf{v}", size=40, colors={0: CCOL, 1: VCOL}),
                 r2("-2"), mt("=", "-4", r"\mathbf{e}_1", "-", "2", r"\mathbf{e}_2", size=34,
                              colors={1: E1C, 2: E1C, 4: E2C, 5: E2C})])
    scene.play(FadeIn(blk[0], shift=UP * 0.1), tip_vis["34"].animate.set_value(0.0), run_time=0.8)

    _wait_until(scene, t0, T["cm2_anim"])
    cap.set("الطول هيتمدد للضعف.. لكن في الاتجاه المعاكس 180 درجة", REVERSE_C, run_time=0.7)
    scene.play(c.animate.set_value(-2.0), tip_vis["m2"].animate.set_value(1.0), run_time=3.2, rate_func=smooth)

    _wait_until(scene, t0, T["cm2_eq"])
    scene.play(reveal(blk[1], 1.6))
    scene.play(reveal(blk[2], 2.4))

    # ==========================================================
    # ز) ×0 : الانهيار (عند نقطة البداية ثم عند نقطة الأصل)
    # ==========================================================
    _wait_until(scene, t0, T["c0"])
    swap_block(blk)
    cap.set("آخر حاجة: لما نضرب المتجه v في صفر", COLLAPSE_C, run_time=0.7)
    blk = place([mt("0", r"\mathbf{v}", size=40, colors={0: CCOL, 1: VCOL}),
                 r2("0"), r3("0", "+", "0"), mt("=", r"\mathbf{0}", size=40, colors={1: GOLD_BRIGHT})])
    scene.play(FadeIn(blk[0], shift=UP * 0.1), tip_vis["m2"].animate.set_value(0.0), c.animate.set_value(1.0),
               run_time=1.3, rate_func=smooth)

    _wait_until(scene, t0, T["c0_tail"])
    cap.set("المتجه خارج من (1, 2).. فهينهار عند نقطة البداية", COLLAPSE_C, run_time=0.7)
    t_ring, t_rk = ring_pulse(scene, fab, W(*TAIL), GOLD_BRIGHT, r_max=0.8, w=4.0)
    scene.play(t_rk.animate.set_value(1.0), run_time=1.2, rate_func=rate_functions.ease_out_cubic)
    t_ring.clear_updaters()
    scene.remove(t_ring)

    _wait_until(scene, t0, T["c0_collapse1"])
    rg1, rk1 = ring_pulse(scene, fab, W(*TAIL), COLLAPSE_C, r_max=1.1, w=5.0)
    scene.play(c.animate.set_value(0.0), tip_vis["0"].animate.set_value(1.0), run_time=2.2, rate_func=smooth)
    scene.play(rk1.animate.set_value(1.0), run_time=1.2, rate_func=rate_functions.ease_out_cubic)
    rg1.clear_updaters()
    scene.remove(rg1)

    _wait_until(scene, t0, T["c0_origin"])
    cap.set("ولو خارج من نقطة الأصل.. فهينهار عند نقطة الأصل برضو", COLLAPSE_C, run_time=0.7)
    o_chip = _hud(scene, _ar("متجه خارج من نقطة الأصل", 20, STONE_AXIS, True).move_to(SC(0.0, 0.0) + np.array([1.9, -0.95, 0])))
    scene.play(vec0.vis.animate.set_value(1.0), FadeIn(o_chip), run_time=0.9)
    scene.wait(1.6)
    rg2, rk2 = ring_pulse(scene, fab, W(0.0, 0.0), COLLAPSE_C, r_max=1.1, w=5.0)
    scene.play(c_orig.animate.set_value(0.0), run_time=1.8, rate_func=smooth)
    scene.play(rk2.animate.set_value(1.0), run_time=1.2, rate_func=rate_functions.ease_out_cubic)
    rg2.clear_updaters()
    scene.remove(rg2)

    _wait_until(scene, t0, T["c0_eq"])
    scene.play(reveal(blk[1], 1.5))
    scene.play(reveal(blk[2], 1.6))
    scene.play(reveal(blk[3], 1.1))

    # ==========================================================
    # ح) ربط الصفر بالحلقة اللي فاتت + المقارنة جوه البطاقة (163.5 -> 271.2)
    # ==========================================================
    _wait_until(scene, t0, T["zero_link"])
    flash = _hud(scene, SurroundingRectangle(blk[3], color=GOLD_BRIGHT, buff=0.12, corner_radius=0.1, stroke_width=2.4))
    cap.set("الصيغة دي عدت عليك في الحلقة اللي فاتت (قواعد الجمع)", GOLD_BRIGHT, run_time=0.7)
    scene.play(FadeOut(o_chip), Create(flash), run_time=1.0)

    def _card_box(mob, color, y, pad_x=0.26, pad_y=0.16):
        inner = _fit(mob, 3.8)
        return _hud(scene, _boxed(inner, color, pad_x, pad_y).move_to([CARD_C[0], y, 0]))

    _wait_until(scene, t0, T["zero_id"])
    cap.set("قاعدة المحايد الجمعي · أو شرط نقطة الأصل", GOLD_LIGHT, run_time=0.7)
    ep5_box = _card_box(
        VGroup(_ar("الحلقة 5 · المحايد الجمعي", 20, GOLD_LIGHT, True),
               mt(r"\mathbf{v} + \mathbf{0} = \mathbf{v}", size=30, color=IVORY_WHITE)).arrange(DOWN, buff=0.12),
        GOLD_LIGHT, y=0.65,
    )
    ep6_box = _card_box(
        VGroup(_ar("الحلقة 6 · الضرب في صفر", 20, COLLAPSE_C, True),
               mt(r"0\,\mathbf{v} = \mathbf{0}", size=30, color=IVORY_WHITE)).arrange(DOWN, buff=0.12),
        COLLAPSE_C, y=-0.65,
    )
    scene.play(FadeOut(VGroup(*blk, v_def, flash, card)), run_time=0.8)
    scene.play(FadeIn(ep5_box, shift=DOWN * 0.12), FadeIn(ep6_box, shift=UP * 0.12), run_time=1.0)

    _wait_until(scene, t0, T["zero_diff"])
    cap.set("نقطة بالغة الأهمية: نفس الصيغة الجبرية.. لكن المعنى الهندسي بيختلف!", COPPER_TERRA, run_time=0.7)
    same_tag = _card_box(
        VGroup(_ar("نفس الصيغة الجبرية", 17, GOLD_BRIGHT, True),
               mt(r"0\mathbf{e}_1 + 0\mathbf{e}_2", size=26, color=IVORY_WHITE)).arrange(DOWN, buff=0.08),
        GOLD_BRIGHT, y=-1.80, pad_y=0.12,
    )
    scene.play(FadeIn(same_tag, scale=0.92), run_time=1.0)

    _wait_until(scene, t0, T["zero_diff2"])
    scene.play(Indicate(same_tag, color=GOLD_BRIGHT, scale_factor=1.06), run_time=1.3)

    _wait_until(scene, t0, T["zero_origin"])
    cap.set("في الحلقة 5: نقطة أصل مرجعية وحيدة وثابتة في النسيج", GOLD_LIGHT, run_time=0.7)
    orig_lbl = _hud(scene, _boxed(_fit(_ar("نقطة أصل مرجعية ثابتة", 18, GOLD_LIGHT, True), 2.8),
                                  GOLD_LIGHT, 0.18, 0.08).move_to(SC(0.0, 0.0) + np.array([0.0, -0.88, 0])))
    rg_o, rk_o = ring_pulse(scene, fab, W(0.0, 0.0), GOLD_LIGHT, r_max=1.0, w=4.5)
    scene.play(Indicate(ep5_box, color=GOLD_LIGHT), FadeIn(orig_lbl, shift=UP * 0.1),
               rk_o.animate.set_value(1.0), run_time=1.5)
    rg_o.clear_updaters()
    scene.remove(rg_o)

    _wait_until(scene, t0, T["zero_en"])
    zero_en_tex = _card_box(
        mt(r"0\mathbf{e}_1 + 0\mathbf{e}_2 + \dots + 0\mathbf{e}_n", size=26, color=GOLD_LIGHT),
        GOLD_LIGHT, y=-1.80, pad_y=0.14,
    )
    scene.play(FadeOut(same_tag), FadeIn(zero_en_tex, shift=UP * 0.08), run_time=1.1)

    _wait_until(scene, t0, T["zero_move"])
    cap.set("أما هنا: صفر حركة أو صفر إزاحة (انهيار لطول الخيط)", COLLAPSE_C, run_time=0.7)
    move_lbl = _hud(scene, _boxed(_fit(_ar("صفر حركة · انهيار الخيط", 18, COLLAPSE_C, True), 2.8),
                                  COLLAPSE_C, 0.18, 0.08).move_to(SC(*TAIL) + np.array([1, 0.85, 0])))
    scene.play(FadeOut(orig_lbl), Indicate(ep6_box, color=COLLAPSE_C),
               tip_vis["0"].animate.set_value(0.0), c.animate.set_value(1.0), run_time=1.2)
    rg_m, rk_m = ring_pulse(scene, fab, W(*TAIL), COLLAPSE_C, r_max=1.1, w=5.0)
    scene.play(c.animate.set_value(0.0), FadeIn(move_lbl, shift=DOWN * 0.1), run_time=1.6, rate_func=smooth)
    scene.play(rk_m.animate.set_value(1.0), run_time=1.1, rate_func=rate_functions.ease_out_cubic)
    rg_m.clear_updaters()
    scene.remove(rg_m)

    _wait_until(scene, t0, T["zero_unify"])
    cap.set("الجبر الخطي بيوحد المفهومين في كائن واحد: متجه الصفر", GOLD_BRIGHT, run_time=0.7)
    unify_box = _card_box(
        VGroup(_ar("متجه الصفر (كائن رياضي واحد)", 20, GOLD_BRIGHT, True),
               mt(r"\mathbf{0} = 0\mathbf{e}_1 + 0\mathbf{e}_2 + \dots + 0\mathbf{e}_n", size=26, color=IVORY_WHITE))
        .arrange(DOWN, buff=0.14),
        GOLD_BRIGHT, y=-0.35, pad_y=0.22,
    )
    scene.play(FadeOut(VGroup(ep5_box, ep6_box, zero_en_tex, move_lbl)),
               FadeIn(unify_box, scale=0.95), run_time=1.4)

    # ==========================================================
    # ط) كل النواتج على نفس الخط + تمهيد للقواعد الخمس (271.2 -> 303.0)
    # ==========================================================
    _wait_until(scene, t0, T["line"])
    cap.set("بعد ما عرفنا التأثير الهندسي والجبري للضرب في رقم قياسي", GOLD_LIGHT, run_time=0.7)
    for k in tip_vis:
        tip_vis[k].set_value(0.0)
    tl = np.linspace(-2.6, 3.7, 70)
    mline = VMobject().set_points_as_corners(np.array([P3(TAIL[0] + VEC[0] * t, TAIL[1] + VEC[1] * t, 0.03) for t in tl]))
    mline.set_fill(opacity=0)
    mline.set_stroke(COPPER_TERRA, 2.6, 0.7)
    mline.set_z_index(9)
    scene.play(FadeOut(unify_box), vec.vis.animate.set_value(0.0), leg1.vis.animate.set_value(0.0),
               leg2.vis.animate.set_value(0.0), vec0.vis.animate.set_value(0.0), lab_vis.animate.set_value(0.0),
               ghost.vis.animate.set_value(0.0), run_time=1.0)
    scene.play(Create(mline), run_time=1.5)
    marks = [(-2.0, mt("-2", r"\mathbf{v}", size=30, colors={0: CCOL, 1: VCOL}), (0.0, 0.40)),
             (0.0, mt("0", r"\mathbf{v}", size=30, colors={0: CCOL, 1: VCOL}), (-0.15, 0.40)),
             (0.75, mt(r"\tfrac{3}{4}", r"\mathbf{v}", size=28, colors={0: CCOL, 1: VCOL}), (0.04, -0.34)),
             (1.0, mt(r"\mathbf{v}", size=30, colors={0: VCOL}), (0.06, 0.28)),
             (3.0, mt("3", r"\mathbf{v}", size=30, colors={0: CCOL, 1: VCOL}), (-0.1, 0.42))]
    anims = []
    for t, lab, off in marks:
        p = SC(TAIL[0] + VEC[0] * t, TAIL[1] + VEC[1] * t)
        d = _hud(scene, Dot(radius=0.085, color=GOLD_BRIGHT).move_to(p))
        _hud(scene, halo(lab))
        lab.move_to(p + np.array([off[0], off[1], 0]))
        anims.append(AnimationGroup(FadeIn(d, scale=0.4), FadeIn(lab, shift=DOWN * 0.08)))
    scene.play(LaggedStart(*anims, lag_ratio=0.45), run_time=3.2)

    _wait_until(scene, t0, T["line_scan"])
    scene.play(vec.vis.animate.set_value(1.0), c.animate.set_value(3.0), run_time=1.4, rate_func=smooth)
    scene.play(c.animate.set_value(-2.0), run_time=2.0, rate_func=smooth)
    scene.play(c.animate.set_value(1.0), run_time=1.2, rate_func=smooth)

    _wait_until(scene, t0, T["ready"])
    cap.set("جاهزين دلوقتي نشوف القواعد الخمس اللي بتحكم التفاعل ده!", COPPER_TERRA, run_time=0.7)
    next_badge = _card_box(
        VGroup(_ar("الخطوة الجاية", 20, COPPER_TERRA, True),
               _ar("القواعد الخمس", 26, IVORY_WHITE, True),
               _ar("لضرب المتجهات في رقم قياسي", 20, GOLD_LIGHT, True)).arrange(DOWN, buff=0.12),
        COPPER_TERRA, y=-0.35, pad_y=0.22,
    )
    scene.play(vec.vis.animate.set_value(0.0), FadeIn(next_badge, shift=UP * 0.15), run_time=1.2)

    # ==========================================================
    # ي) تنظيف والقفل مع نهاية الصوت (298.5 -> 303.0)
    # ==========================================================
    _wait_until(scene, t0, T["close"])
    cap.clear(run_time=0.8)
    others = [m for m in scene.mobjects if m is not fab and m is not win]
    for m in others:
        m.clear_updaters()
    scene.move_camera(
        phi=0, theta=THETA_2D,
        added_anims=[win.k.animate.set_value(0.0), fab.fo.animate.set_value(0.0), FadeOut(Group(*others))],
        run_time=1.6,
    )
    scene.play(FadeOut(win), run_time=0.5)
    scene.clear()
    scene.camera.frame_center = np.array([0.0, 0.0, 0.0])
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene03(self)