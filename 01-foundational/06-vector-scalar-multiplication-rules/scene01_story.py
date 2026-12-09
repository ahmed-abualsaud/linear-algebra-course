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
from common.mobjects.card import MachCard
from common.mobjects.fabric3d import MachFabric3D, make_window
from episode_06_common import (
    ERR_RED,
    _ar, _tex, _colored_tex, _chip, _boxed, _fit, _Cap, _wait_until,
    _hud, _scr, _vignette,
    _thread, _activate, _deactivate,
    play_chapter_title,
)

# الحلقة 06 — المشهد 1: قصة القواعد وفلسفتها!
# النسيج عالم ثلاثي الأبعاد بنبص عليه من نافذة (زي الحلقة 4 مشهد 6) — بأسلوب ScienceClic.
#   FAST=1  → معاينة سريعة (شبكة أخف)

FAST = bool(os.environ.get("FAST"))

PHI = 62 * DEGREES      # زاوية مائلة عشان الحجم والعمق يبانوا
THETA = -84 * DEGREES
THETA_2D = -90 * DEGREES

# ==============================================================
# أوقات تقديرية (بالثواني من بداية المشهد) — عدّلها بعد تسجيل الصوت
# ==============================================================
T = {
    # أوقات مأخوذة من تفريغ التسجيل
    "part1": 8.4,        # "النهارده إن شاء الله هنكمل رحلتنا مع قواعد المتجهات"
    "part2": 12.4,       # "وهندخل في الجزء التاني، اللي هو قواعد ضرب المتجهات في رقم قياسي"
    "rules": 17.5,       # تجهيز بطاقة القواعد الخمس قبل "وعارف إن بعض الناس.." (19.0)
    "cap1": 30.2,        # "وخليني أطمنك.. انطباع صحي وطبيعي"
    "cap2": 36.4,        # "خصوصًا بعد ما قضينا أكتر من نص ساعة"
    "fabric": 45.3,      # "لكن أنا عايزك تبص للقواعد بنظرة تانية خالص"
    "cap_fabric": 51.0,  # "تخيل فضاء المتجهات كأنه قطعة قماش.. نسيج سحري"
    "cap_narr": 61.0,    # "واعتبر القواعد.. راوي قصة"
    "toc": 74.1,         # "وتخيل إن القصة دي ليها فصلين"
    "ch1_hl": 78.1,      # "الفصل الأول، اللي خلصناه.."
    "ch1": 79.0,
    "q1": 84.0,          # "خيوط نسيج فضاء المتجهات محبوكة ومنسوجة"
    "q2": 92.0,          # "وبيعرفك إزاي تتحرك.. اتجاهات الحركة"
    "q3": 101.0,         # "هل النسيج متسق ومتجانس.. تشوهات وقفزات"
    "q4": 111.0,         # "وهل فعلًا النسيج ده مستقيم ومشدود"
    "q4_wave": 114.5,    # "ولا منحني زي موج البحر"
    "q4_back": 116.0,
    "ch1_end": 118.0,    # "فقواعد الجمع بتجاوبك على كل الأسئلة دي"
    "ch2": 124.2,        # "وفي الفصل التاني.."
    "thread": 130.0,     # "إحنا بنمسك متجه واحد.. خيط واحد"
    "qd1": 143.0,        # "هل الخيوط بتتمط لوحدها.. ولا بتنهار.. ولا ثابتة"
    "qd2": 154.0,        # "لو شديت الخيط هيتمط بانتظام ولا فيه حتت مرخية"
    "qd2_clean": 162.5,
    "qd3": 164.0,        # "لو مطيت مرتين وبعدين تلات مرات.. نفس نتيجة ست مرات"
    "qd3_clean": 172.4,
    "qd4": 173.2,        # "أو بمعنى تاني.. مرونة الخيط بتختلف على حسب طوله"
    "sum": 182.0,        # "يبقى ملخص القصة باختصار: عملية الجمع..."
    "sum2": 190.0,       # "وعملية الضرب في رقم قياسي بتكشف لنا خامة النسيج"
    "goal": 197.2,       # "وبالمرة عايز أقول لك إن الهدف الحقيقي.."
    "form": 210.0,       # "لأن القوانين والمعادلات مالية الإنترنت"
    "think": 216.2,      # "لكن إزاي تفكر بطريقة رياضية"
    "think_cap": 220.5,  # "فده اللي وجوده نادر فعلًا"
    "next": 226.5,       # "فجهز نفسك عشان هبدأ أوريك إزاي الخيط نفسه..."
    "next_math": 235.0,  # "أو بالمعنى الرياضي، هبدأ أوريك تأثير عملية الضرب..."
    "close": 240.5,      # بدء قفل النافذة عشان تقفل مع نهاية الكلام (243.4)
    "end": 244.0,
}


def play_scene01(scene):
    scene.set_camera_orientation(phi=0, theta=THETA_2D)   # مشاهد الإنترو/الأوترو 2D
    t0 = scene.time
    cap = _Cap(scene)

    fab = MachFabric3D(samples=22 if FAST else 36)
    fab.bind_camera(scene.camera)
    fo, amp = fab.fo, fab.amp
    fo.set_value(1.0)
    fab.well.set_value(0.5)      # النسيج "السحري": منحني وحي في الفصل الأول،
    fab.amp.set_value(0.22)      # وبيهدى ويتسطح لما نبدأ نختبر الخيوط
    win = _hud(scene, make_window(), z=50)     # win.k: 0 = حبة صغيرة ... 1 = إطار كامل

    # ==========================================================
    # أ) التحية + عنوان المشهد + "القواعد جافة؟" (0:00 → 0:38)
    # ==========================================================
    # أول 6 ثواني من الصوت صمت ← لقطتين للعناوين، كل واحدة 3 ثواني بالظبط ("السلام عليكم" عند 6.2)
    # لقطة 1 (0 → 4.4 ث): رقم الحلقة + اسمها في منتصف الشاشة
    ep_no = _fit(_ar("الحلقة السادسة", 44, COPPER_TERRA, True), 12.0)
    ep_name = _fit(_ar("ضرب المتجهات في رقم قياسي", 58, GOLD_LIGHT, True), 12.0)
    ep_rule = Line(LEFT * (ep_no.width / 2 + 0.25), RIGHT * (ep_no.width / 2 + 0.25), color=COPPER_TERRA, stroke_width=3.0)
    ep_g = _hud(scene, VGroup(ep_no, ep_rule, ep_name).arrange(DOWN, buff=0.28).move_to([0, 0, 0]))
    ep_name.shift(DOWN * 0.3)
    scene.play(FadeIn(ep_no, shift=DOWN * 0.12), Create(ep_rule), run_time=0.7)
    scene.play(FadeIn(ep_name, shift=UP * 0.15), run_time=0.7)
    scene.wait(2.2)
    scene.play(FadeOut(ep_g), run_time=0.8)
    scene.remove(ep_g)

    # لقطة 2 (4.4 → 8.3 ث): عنوان الفصل يظهر وقت "السلام عليكم" ويركن قبل 8.4
    title = play_chapter_title(scene, "الفصل الأول", "قصة القواعد وفلسفتها!", hold=1.8, k_in=0.5, t_in=0.7, t_out=0.9)

    # لقطة 3 (8.4 → 17.5 ث): خريطة سريعة (الجزء الأول ✓ ← الجزء الثاني) بدل الشاشة السودة
    _wait_until(scene, t0, T["part1"])
    p1 = _chip("الجزء الأول · قواعد الجمع ✓", GOLD_LIGHT, 26)
    p2 = _chip("الجزء الثاني · ضرب المتجهات في رقم قياسي", COPPER_TERRA, 26)
    roadmap = _hud(scene, VGroup(p1, p2).arrange(DOWN, buff=0.45).move_to([0, 0.2, 0]))
    scene.play(FadeIn(p1, shift=UP * 0.15), run_time=0.8)

    _wait_until(scene, t0, T["part2"])
    scene.play(p1.animate.set_opacity(0.4), FadeIn(p2, shift=UP * 0.15), run_time=0.8)

    _wait_until(scene, t0, T["rules"])
    scene.play(FadeOut(roadmap), run_time=0.6)

    SCALAR_B = "#83C167"  # سماوي هادي يفرّق b عن a في العيلة الباردة
    RULE_SPECS = (
        # 0:c, 1:v, 2:∈, 3:V
        (r"c\,\mathbf{v}\in V", {0: TEAL, 1: COPPER_TERRA, 3: GOLD_BRIGHT}),
        # 0:c, 1:(, 2:w, 3:+, 4:u, 5:), 6:=, 7:c, 8:w, 9:+, 10:c, 11:u
        (r"c(\mathbf{w}+\mathbf{u})=c\mathbf{w}+c\mathbf{u}",
         {0: TEAL, 2: PURE_RED, 4: GOLD_LIGHT, 7: TEAL, 8: PURE_RED, 10: TEAL, 11: GOLD_LIGHT}),
        # 0:(, 1:a, 2:+, 3:b, 4:), 5:v, 6:=, 7:a, 8:v, 9:+, 10:b, 11:v
        (r"(a+b)\mathbf{v}=a\mathbf{v}+b\mathbf{v}",
         {1: TEAL, 3: SCALAR_B, 5: COPPER_TERRA, 7: TEAL, 8: COPPER_TERRA, 10: SCALAR_B, 11: COPPER_TERRA}),
        # 0:a, 1:(, 2:b, 3:v, 4:), 5:=, 6:(, 7:a, 8:b, 9:), 10:v
        (r"a(b\mathbf{v})=(ab)\mathbf{v}",
         {0: TEAL, 2: SCALAR_B, 3: COPPER_TERRA, 7: TEAL, 8: SCALAR_B, 10: COPPER_TERRA}),
        # 0:1, 1:v, 2:=, 3:v
        (r"1\,\mathbf{v}=\mathbf{v}", {0: PURPLE_C, 1: COPPER_TERRA, 3: COPPER_TERRA}),
    )

    eq_list = VGroup(*[
        _colored_tex(s, cmap, size=40) for s, cmap in RULE_SPECS
    ]).arrange(DOWN, buff=0.38)

    # القواعد جوه بطاقة القناة الزجاجية (MachCard) بتوهجها الأرضي
    rules_card = MachCard(
        width=eq_list.width + 2.2,
        height=eq_list.height + 1.6,
        center=[0, 0.85, 0],      # مرفوعة عشان التوهج الأرضي يظهر فوق صندوق التعليق
        title="القواعد الخمس",
        content=eq_list,
    )
    scene.camera.add_fixed_in_frame_mobjects(rules_card)     # تسجيل HUD بدون ما نبوّظ ترتيب طبقات البطاقة
    scene.play(rules_card.animate_shell(run_time=1.4))
    scene.play(LaggedStart(*[FadeIn(r, shift=UP * 0.15) for r in eq_list], lag_ratio=0.22), run_time=1.8)

    _wait_until(scene, t0, T["cap1"])
    cap.set("القواعد دي ممكن تحسها جافة.. وده طبيعي جدًا")
    _wait_until(scene, t0, T["cap2"])
    cap.set("خصوصًا بعد نص ساعة مع قواعد الجمع!")

# ==========================================================
    # ب) النافذة تتفتح على النسيج السحري + راوي القصة + فصلين (0:38 → 1:01)
    # ==========================================================
    _wait_until(scene, t0, T["fabric"])
    cap.clear(extra=[FadeOut(rules_card)], run_time=0.8)
    scene.set_camera_orientation(phi=48 * DEGREES, theta=-100 * DEGREES)
    scene.add(fab, win)                  # الترتيب مهم: العالم ← ماسك النافذة ← النصوص
    scene.bring_to_front(title)
    scene.move_camera(
        phi=PHI, theta=-96 * DEGREES,
        added_anims=[
            win.k.animate.set_value(1.0),
            title.animate.move_to([win.FULL_W / 2 - 0.22, win.FULL_H / 2 - 0.26, 0], aligned_edge=UR),
        ],
        run_time=3.4,
    )
    scene.begin_ambient_camera_rotation(rate=0.007)     # دوران بطيء يوضّح إن النسيج ثلاثي الأبعاد

    _wait_until(scene, t0, T["cap_fabric"])
    cap.set("فضاء المتجهات = نسيج سحري")
    _wait_until(scene, t0, T["cap_narr"])
    cap.set("والقواعد = راوي بيحكي قصة الفضاء", COPPER_TERRA)

    _wait_until(scene, t0, T["toc"])
    chip1 = _chip("الفصل الأول · قواعد الجمع", GOLD_LIGHT, 26)
    chip2 = _chip("الفصل الثاني · قواعد الضرب في رقم قياسي", COPPER_TERRA, 26)
    toc = _hud(scene, VGroup(chip1, chip2).arrange(DOWN, buff=0.4).move_to([0, 0.2, 0]))
    cap.clear(extra=[FadeIn(toc, shift=UP * 0.15), fo.animate.set_value(0.5)], run_time=0.8)

    # ==========================================================
    # ج) الفصل الأول: قواعد الجمع (1:01 → 1:36)
    # ==========================================================
    _wait_until(scene, t0, T["ch1_hl"])
    scene.play(chip2.animate.set_opacity(0.3), chip1.animate.scale(1.08), run_time=0.6)

    _wait_until(scene, t0, T["ch1"])
    sub1 = _hud(scene, _chip("الفصل الأول · قواعد الجمع", GOLD_LIGHT, 19, pad_x=0.26, pad_y=0.12))
    sub1.next_to(title, DOWN, buff=0.14, aligned_edge=RIGHT)
    scene.play(FadeOut(toc), FadeIn(sub1), fo.animate.set_value(1.0), run_time=1.0)

    # نبضة على خيوط النسيج = "خيوط محبوكة مع بعض"
    st, pt = fab.step, fab.pitch
    lines = (
        [fab.make_line((-fab.hw, y), (fab.hw, y)) for y in (-pt, 0.0, pt)]
        + [fab.make_line((x, -fab.hh), (x, fab.hh)) for x in (-2 * pt, pt)]
    )
    flashes = [ShowPassingFlash(l.set_stroke(GOLD_BRIGHT, 4.5, 1.0), time_width=0.6) for l in lines]
    scene.play(LaggedStart(*flashes, lag_ratio=0.3), run_time=2.0)

    _wait_until(scene, t0, T["q1"])
    cap.set("خيوط النسيج منسوجة ازاي مع بعض؟")

    # س2: اتجاهات الحركة المسموحة → نقطة بتمشي على الخيوط وتلف
    _wait_until(scene, t0, T["q2"])
    cap.set("إيه اتجاهات الحركة المسموحة على الخيوط؟")
    u = ValueTracker(0.0)
    ya, xa, xb, yb = -pt, -3 * pt, pt, pt

    def route(s):
        if s < 0.5:
            return (xa + (xb - xa) * (s / 0.5), ya)
        return (xb, ya + (yb - ya) * ((s - 0.5) / 0.5))

    bead = VGroup(
        Dot(radius=0.2, color=GOLD_LIGHT).set_opacity(0.2),
        Dot(radius=0.1, color=GOLD_BRIGHT),
    )
    scene.camera.add_fixed_orientation_mobjects(bead)    # تسجيل بس — FadeIn هو اللي بيضيفها
    bead.move_to(fab.point(*route(0.0), lift=0.1))
    bead.add_updater(lambda d: d.move_to(fab.point(*route(u.get_value()), lift=0.1)))
    scene.play(FadeIn(bead), run_time=0.5)
    scene.play(u.animate.set_value(1.0), run_time=5.0, rate_func=smooth)
    scene.play(FadeOut(bead), run_time=0.5)
    bead.clear_updaters()

    # س3: اتساق ولا تشوهات وقفزات؟  (خيط راكب على النسيج بيتشوه معاه)
    _wait_until(scene, t0, T["q3"])
    one = ValueTracker(1.0)
    ride = _thread(fab, (-3 * pt, pt), (6 * pt, 0.0), one, GOLD_BRIGHT)
    cap.set("النسيج متسق؟ ولا فيه تشوهات وقفزات غريبة؟", COPPER_TERRA, extra=[FadeIn(ride)])
    _activate(ride)
    for _ in range(2):
        scene.play(amp.animate.set_value(0.7), run_time=0.5)
        scene.play(amp.animate.set_value(0.22), run_time=0.5)

    # س4: مستقيم ومشدود ولا منحني زي موج البحر؟
    _wait_until(scene, t0, T["q4"])
    cap.set("مستقيم ومشدود.. ولا منحني زي موج البحر؟")
    scene.play(amp.animate.set_value(0.0), fab.well.animate.set_value(0.0), run_time=1.5)   # مستقيم ومشدود
    _wait_until(scene, t0, T["q4_wave"])
    scene.stop_ambient_camera_rotation()
    scene.move_camera(phi=72 * DEGREES,
                      added_anims=[amp.animate.set_value(0.7), fab.well.animate.set_value(0.45)], run_time=1.6)
    _wait_until(scene, t0, T["q4_back"])
    scene.move_camera(phi=PHI, added_anims=[amp.animate.set_value(0.0), fab.well.animate.set_value(0.0)], run_time=1.3)

    _wait_until(scene, t0, T["ch1_end"])
    _deactivate(ride)
    cap.set("قواعد الجمع بتجاوب على كل الأسئلة دي", GOLD_BRIGHT, extra=[FadeOut(ride)])

    # ==========================================================
    # د) الفصل الثاني: قواعد الضرب في رقم قياسي (1:36 → 2:30)
    # ==========================================================
    _wait_until(scene, t0, T["ch2"])
    sub2 = _hud(scene, _chip("الفصل الثاني · قواعد الضرب في رقم قياسي", COPPER_TERRA, 19, pad_x=0.26, pad_y=0.12))
    sub2.next_to(title, DOWN, buff=0.14, aligned_edge=RIGHT)
    scene.move_camera(phi=PHI, theta=THETA,     # الكاميرا تثبت قبل ما نحط تعليقات HUD متحاذية مع الخيوط
                      added_anims=[FadeOut(sub1), FadeIn(sub2), fo.animate.set_value(0.8)], run_time=1.2)

    # نمسك خيط واحد
    _wait_until(scene, t0, T["thread"])
    s1 = ValueTracker(1.0)
    thread = _thread(fab, (-3 * pt, -pt), (2.4, 0.0), s1, COPPER_TERRA)       # الخيوط بتمشي على خطوط الشبكة نفسها
    cap.set("نمسك خيط واحد من النسيج.. ونختبر خامته ومرونته", extra=[FadeIn(thread)])
    _activate(thread)

    # س1: بيتمط/بينهار لوحده ولا ثابت؟
    _wait_until(scene, t0, T["qd1"])
    cap.set("هل بيتمط أو بينهار لوحده؟ ولا ثابت؟")
    thread.cbox[0] = ERR_RED
    for val in (1.9, 0.35, 1.0):
        scene.play(s1.animate.set_value(val), run_time=1.3)
    thread.cbox[0] = COPPER_TERRA

    # س2: تمدد منتظم ولا حتت مشدودة وحتت مرخية؟
    _wait_until(scene, t0, T["qd2"])
    cap.set("لو شديته: هيتمط بانتظام؟ ولا فيه حتت مشدودة وحتت مرخية؟")
    sB, sC = ValueTracker(1.0), ValueTracker(1.0)
    thB = _thread(fab, (-3 * pt, pt), (1.8, 0.0), sB, GOLD_BRIGHT)
    thC = _thread(fab, (pt, -pt), (0.0, 1.6), sC, TEAL)
    scene.play(FadeIn(thB), FadeIn(thC), run_time=0.7)
    _activate(thB)
    _activate(thC)

    # أولاً: تمدد غير منتظم (كل سهم بيمط بنسبة مختلفة بس محتفظين بألوانهم الطبيعية!)
    scene.play(sB.animate.set_value(1.9), sC.animate.set_value(0.5), run_time=1.4)
    scene.play(sB.animate.set_value(1.0), sC.animate.set_value(1.0), run_time=1.0)

    # ثانياً: تمدد منتظم في كل مكان (كل الأسهم بتتمط بنفس النسبة 1.7 سوا!)
    scene.play(s1.animate.set_value(1.7), sB.animate.set_value(1.7), sC.animate.set_value(1.7), run_time=1.4)
    scene.play(s1.animate.set_value(1.0), sB.animate.set_value(1.0), sC.animate.set_value(1.0), run_time=1.0)

    _wait_until(scene, t0, T["qd2_clean"])
    _deactivate(thB)
    _deactivate(thC)
    scene.play(FadeOut(thB), FadeOut(thC), run_time=0.6)

    # س3: ×2 ثم ×3  =؟  ×6 مرة واحدة
    _wait_until(scene, t0, T["qd3"])
    cap.set("لو مطيته ×2 وبعدين ×3.. هل هي نفس نتيجة ×6 مرة واحدة؟")
    _deactivate(thread)
    scene.play(FadeOut(thread), fo.animate.set_value(0.5), run_time=0.8)

    L, X0 = 0.85, -4 * pt
    y1, y2 = pt, -pt
    r1, r2 = ValueTracker(1.0), ValueTracker(1.0)
    row1 = _thread(fab, (X0, y1), (L, 0.0), r1, GOLD_BRIGHT)
    row2 = _thread(fab, (X0, y2), (L, 0.0), r2, TEAL)
    lab_x = X0 + 6 * L + 2.3

    scene.play(FadeIn(row1), run_time=0.6)
    _activate(row1)
    lab1a = _hud(scene, _boxed(_tex(r"\times 2", 40, GOLD_LIGHT), GOLD_LIGHT)
                 .move_to(_scr(scene, fab.point(lab_x, y1))))
    scene.play(FadeIn(lab1a), r1.animate.set_value(2.0), run_time=1.0)
    lab1b = _hud(scene, _boxed(
        VGroup(_tex(r"\times 2", 36, GOLD_LIGHT), _ar("ثم", 26, IVORY_WHITE), _tex(r"\times 3", 36, GOLD_LIGHT))
        .arrange(LEFT, buff=0.25),
        GOLD_LIGHT,
    ).move_to(_scr(scene, fab.point(lab_x, y1))))
    scene.play(FadeOut(lab1a), FadeIn(lab1b), r1.animate.set_value(6.0), run_time=1.4)

    scene.play(FadeIn(row2), run_time=0.6)
    _activate(row2)
    lab2 = _hud(scene, _boxed(
        VGroup(_tex(r"\times 6", 36, TEAL), _ar("مرة واحدة", 26, IVORY_WHITE)).arrange(LEFT, buff=0.25),
        TEAL,
    ).move_to(_scr(scene, fab.point(lab_x, y2))))
    scene.play(FadeIn(lab2), r2.animate.set_value(6.0), run_time=1.6)

    xm = X0 + 6 * L
    meet = DashedLine(fab.point(xm, y1 + 0.7, 0.05), fab.point(xm, y2 - 0.7, 0.05),
                      color=GOLD_BRIGHT, stroke_width=2.2)
    scene.play(Create(meet), run_time=0.8)

    _wait_until(scene, t0, T["qd3_clean"])
    _deactivate(row1)
    _deactivate(row2)
    scene.play(FadeOut(VGroup(row1, row2, lab1b, lab2, meet)), run_time=0.8)

    # س4: المرونة بتختلف حسب الطول؟
    _wait_until(scene, t0, T["qd4"])
    cap.set("أو بمعنى تاني: مرونة الخيط بتختلف على حسب طوله؟")
    rr = ValueTracker(1.0)
    ys_, yl_ = pt, -pt
    xs0 = -3 * pt
    short = _thread(fab, (xs0, ys_), (1.0, 0.0), rr, GOLD_BRIGHT)
    long_ = _thread(fab, (xs0, yl_), (3.0, 0.0), rr, TEAL)
    tag_s = _hud(scene, _ar("خيط قصير", 22, GOLD_BRIGHT).move_to(_scr(scene, fab.point(-5.0, ys_))))
    tag_l = _hud(scene, _ar("خيط طويل", 22, TEAL).move_to(_scr(scene, fab.point(-5.0, yl_))))
    scene.play(FadeIn(short), FadeIn(long_), FadeIn(tag_s), FadeIn(tag_l), run_time=0.7)
    _activate(short)
    _activate(long_)
    scene.play(rr.animate.set_value(2.0), run_time=1.6)
    x2_s = _hud(scene, _tex(r"\times 2", 40, GOLD_LIGHT).move_to(_scr(scene, fab.point(xs0 + 2.0 + 0.9, ys_))))
    x2_l = _hud(scene, _tex(r"\times 2", 40, GOLD_LIGHT).move_to(_scr(scene, fab.point(xs0 + 6.0 + 0.9, yl_))))
    scene.play(FadeIn(x2_s), FadeIn(x2_l), run_time=0.6)
    scene.wait(1.5)
    _deactivate(short)
    _deactivate(long_)
    scene.play(FadeOut(VGroup(short, long_, tag_s, tag_l, x2_s, x2_l)), run_time=0.8)

    # ==========================================================
    # هـ) الملخص (2:30 → 2:40)
    # ==========================================================
    _wait_until(scene, t0, T["sum"])
    cap.clear(extra=[fo.animate.set_value(0.35), FadeOut(sub2)], run_time=0.8)
    lineA = _boxed(_fit(_ar(
        f'<span foreground="{GOLD_LIGHT}">عملية الجمع</span> بتكشف إزاي خيوط الفضاء منسوجة مع بعض',
        30, IVORY_WHITE, True), 11.5), GOLD_LIGHT)
    lineB = _boxed(_fit(_ar(
        f'<span foreground="{COPPER_TERRA}">الضرب في رقم قياسي</span> بيكشف خامة النسيج نفسه',
        30, IVORY_WHITE, True), 11.5), COPPER_TERRA)
    summary = _hud(scene, VGroup(lineA, lineB).arrange(DOWN, buff=0.5).move_to([0, 0.2, 0]))
    scene.play(FadeIn(lineA, shift=UP * 0.15), run_time=0.9)
    _wait_until(scene, t0, T["sum2"])
    scene.play(FadeIn(lineB, shift=UP * 0.15), run_time=0.9)

    # ==========================================================
    # و) الهدف الحقيقي: طريقة تفكير (2:40 → 3:08)
    # ==========================================================
    _wait_until(scene, t0, T["goal"])
    scene.play(FadeOut(summary), run_time=0.8)
    goal = _hud(scene, _boxed(_fit(_ar("هدفنا الحقيقي: نبني سوا طريقة تفكير رياضية ورؤية فلسفية خاصة بيك",
                                       32, GOLD_LIGHT, True), 11.0), GOLD_LIGHT).move_to([0, 1.3, 0]))
    scene.play(FadeIn(goal, shift=UP * 0.15), run_time=1.0)

    _wait_until(scene, t0, T["form"])
    form = _hud(scene, _fit(_ar("القوانين والمعادلات مالية الإنترنت.. وبضغطة زرار توصلها",
                                28, STONE_AXIS), 12.4).move_to([0, 0.1, 0]))
    scene.play(FadeIn(form, shift=UP * 0.1), run_time=0.9)

    _wait_until(scene, t0, T["think"])
    think = _hud(scene, _ar("لكن: إزاي تفكر بطريقة رياضية؟", 44, GOLD_BRIGHT, True).move_to([0, -1.2, 0]))
    under = _hud(scene, Line(think.get_left() + DOWN * 0.5, think.get_right() + DOWN * 0.5,
                             color=COPPER_TERRA, stroke_width=2.2))
    scene.play(FadeIn(think, scale=0.92), Create(under), run_time=1.2)

    _wait_until(scene, t0, T["think_cap"])
    cap.set("ده النادر فعلًا.. وده اللي بنبنيه هنا خطوة بخطوة")

    # ==========================================================
    # ز) تمهيد للمشهد الجاي (3:46 → 4:04)
    # ==========================================================
    _wait_until(scene, t0, T["next"])
    s_t = ValueTracker(1.0)
    teaser = _thread(fab, (-3 * pt, 0.0), (1.8, 0.0), s_t, COPPER_TERRA)
    cap.set("جهّز نفسك.. هنشوف الخيط وهو بيتمدد وينكمش", extra=[
        FadeOut(VGroup(goal, form, think, under)),
        fo.animate.set_value(0.8),
        FadeIn(teaser),
    ], run_time=0.9)
    _activate(teaser)
    scene.play(s_t.animate.set_value(2.3), run_time=2.2)
    scene.play(s_t.animate.set_value(0.45), run_time=2.2)
    scene.play(s_t.animate.set_value(1.0), run_time=1.4)

    _wait_until(scene, t0, T["next_math"])
    cap.set("تأثير عملية الضرب في رقم قياسي على المتجه", COPPER_TERRA, run_time=0.7)
    scene.play(s_t.animate.set_value(1.9), run_time=2.0)
    scene.play(s_t.animate.set_value(1.0), run_time=1.5)

    # ---------- تنظيف تام قبل المشهد التاني: النافذة تتقفل مع نهاية الصوت ----------
    _wait_until(scene, t0, T["close"])
    _deactivate(teaser)
    cap.clear(extra=[FadeOut(teaser)], run_time=0.7)
    scene.move_camera(
        phi=0, theta=THETA_2D,
        added_anims=[win.k.animate.set_value(0.0), fo.animate.set_value(0.0), FadeOut(title)],
        run_time=1.6,
    )
    scene.play(FadeOut(win), run_time=0.5)
    fab.clear_updaters()
    win.clear_updaters()
    scene.remove(fab)
    scene.set_camera_orientation(phi=0, theta=THETA_2D)
    _wait_until(scene, t0, T["end"])


class Dev(ThreeDScene):
    def construct(self):
        play_scene01(self)