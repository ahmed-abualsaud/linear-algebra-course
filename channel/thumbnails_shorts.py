"""
thumbnails للـ Shorts (رأسي 1080×1920) بنفس هوية الحلقات: شبكة تخفت مع البعد، محاور بسهم في الطرفين، نص ذهبي متدرج.
الاستخدام:
    from channel.thumbnails_shorts import *
    class Short01(Scene):
        def construct(self):
            build_short_scalar_key(self, badge=..., line1=..., line2=..., cta=...)

الملف بيظبط إعدادات الرسم لرأسي (frame 4.5×8 بنسبة 9:16) أول ما يتعمله import، فمفيش حاجة تتظبط في الحلقة نفسها.
مناطق الأمان: فوق (badge + عنوان) y∈[1.0, 3.7] ، الرسمة y∈[-2.9, 0.8] ، تحت (شريط) y≈-3.4 — بعيد عن واجهة يوتيوب.
"""
from manim import *
import numpy as np

try:                                           # المسار الأساسي: common/ ، ولو الملفات عندك جوه channel/ بيشتغل بردو
    from common.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, TEAL, STONE_AXIS, COPPER_TERRA, IVORY_WHITE
    from common.latex import mach_math_template
    from channel.thumbnails import solid_text, soft_glow, glow_arrow, glow_dot, stroked, layer, THUMB_BG
except ImportError:
    from channel.palette import GOLD_BRIGHT, GOLD_LIGHT, GOLD, TEAL, STONE_AXIS, COPPER_TERRA, IVORY_WHITE
    from channel.latex import mach_math_template
    from channel.thumbnails import solid_text, soft_glow, glow_arrow, glow_dot, stroked, layer, THUMB_BG

import os
import functools
_S = int(os.environ.get("THUMB_SCALE", "1"))             # THUMB_SCALE=2 ← 2160×3840
config.pixel_width, config.pixel_height = 1080 * _S, 1920 * _S
config.frame_height, config.frame_width = 8.0, 4.5

FW, FH = 4.5, 8.0
MARGIN_S = 0.30
C_V, C_C = COPPER_TERRA, TEAL
C_POS, C_NEG, C_ZERO = "#5BB4FF", "#B58CF0", GOLD_BRIGHT

V_VEC = np.array([2.0, 2.0])
U = 0.46                                       # وحدة البداية (بتصغر تلقائياً لو الرسمة ما دخلتش)
C_LO, C_HI = -1.0, 2.0


FRAME_HW, FRAME_HH, FRAME_R = FW / 2 - 0.10, FH / 2 - 0.10, 0.22     # الإطار الذهبي
GRID_HW, GRID_HH, GRID_R = FRAME_HW - 0.07, FRAME_HH - 0.07, FRAME_R - 0.07   # الشبكة بتتقص جوه الإطار بفاصل صغير
SAFE_HW = 1.80                                                         # أقصى نص عرض للرسمة (بعيد عن الإطار)


def _half_extent(c, hw, hh, r):
    """نص طول الخط الرأسي عند x=c جوه مستطيل بحواف مدورة (None لو خارجه)."""
    if abs(c) >= hw:
        return None
    dx = abs(c) - (hw - r)
    return hh if dx <= 0 else (hh - r) + np.sqrt(max(r * r - dx * dx, 0.0))


def short_grid(O, step):
    """شبكة احترافية: خطوط رئيسية + فرعية (نص الخطوة) بتخفت إشعاعياً من نقطة الأصل (إضاءة مركزة)،
    نقط متوهجة عند التقاطعات القريبة، وكله متقص جوه الإطار المدور (مفيش حاجة بتخرج برا)."""
    g = VGroup()
    DASH, GAP = 0.16, 0.07
    fall = lambda d, R: np.exp(-(d / R) ** 2)

    def add_line(vertical, c, major):
        he = _half_extent(c, GRID_HW, GRID_HH, GRID_R) if vertical else _half_extent(c, GRID_HH, GRID_HW, GRID_R)
        if he is None:
            return
        op = 0.15 if major else 0.05
        t = -he
        while t < he - 1e-6:                      # خطوط قصيرة متقطعة
            t1 = min(t + DASH, he)
            p0 = np.array([c, t, 0.0]) if vertical else np.array([t, c, 0.0])
            p1 = np.array([c, t1, 0.0]) if vertical else np.array([t1, c, 0.0])
            g.add(Line(p0, p1, color=STONE_AXIS, stroke_width=1.5 if major else 0.9, stroke_opacity=op))
            t += DASH + GAP

    for k in range(-30, 31):
        for sub, major in ((0.0, True), (0.5, False)):
            add_line(True, O[0] + (k + sub) * step, major)
            add_line(False, O[1] + (k + sub) * step, major)

    return g


def short_rings(O, step):
    rings = VGroup()
    for k, op in ((2, 0.12), (4, 0.08), (6, 0.05)):
        r = k * step
        if r + abs(O[0]) < GRID_HW - 0.15 and r < 2.6:
            rings.add(Circle(radius=r, stroke_color=GOLD, stroke_width=1.2, stroke_opacity=op).move_to(O))
    return rings


def short_axes(O, step, x0, x1, y0, y1):
    kw = dict(buff=0, color=GOLD_LIGHT, stroke_width=2.6, stroke_opacity=0.75, tip_length=0.16)
    ax = VGroup(DoubleArrow(O + np.array([x0, 0, 0]), O + np.array([x1, 0, 0]), **kw),
                DoubleArrow(O + np.array([0, y0, 0]), O + np.array([0, y1, 0]), **kw))
    ticks = VGroup()
    for k in range(-6, 8):
        if k == 0:
            continue
        px, py = k * step, k * step
        if x0 + 0.2 < px < x1 - 0.2:
            ticks.add(Line(O + [px, -0.06, 0], O + [px, 0.06, 0], color=GOLD_LIGHT, stroke_width=1.6, stroke_opacity=0.55))
        if y0 + 0.2 < py < y1 - 0.2:
            ticks.add(Line(O + [-0.06, py, 0], O + [0.06, py, 0], color=GOLD_LIGHT, stroke_width=1.6, stroke_opacity=0.55))
    return VGroup(ax, ticks)


def _make_drawing(O, U, accent):
    """الرسمة كلها عند الأصل O ووحدة U: (التوهج، المحاور، البطل). التسميات بإزاحات ثابتة."""
    P = lambda c: np.array([O[0] + c * U * V_VEC[0], O[1] + c * U * V_VEC[1], 0.0])
    d = np.array([*(V_VEC / np.linalg.norm(V_VEC)), 0.0])
    n_l = np.array([-d[1], d[0], 0.0])
    n_r = -n_l

    glow = VGroup(
        soft_glow(P(1.5), 1.9, C_POS, layers=18, peak=0.085),
        soft_glow(P(-0.8), 1.5, C_NEG, layers=16, peak=0.085),
        soft_glow(O, 1.0, GOLD, layers=12, peak=0.11),
    )
    axes = short_axes(O, U, C_LO * V_VEC[0] * U - 0.18, C_HI * V_VEC[0] * U + 0.28,
                      0.5 * C_LO * V_VEC[1] * U, C_HI * V_VEC[1] * U + 0.12)

    ext_lines = VGroup(
        DashedLine(P(C_LO), P(C_LO - 0.35), dash_length=0.10, color=C_NEG, stroke_width=2.4, stroke_opacity=0.5),
        DashedLine(P(C_HI), P(C_HI + 0.25), dash_length=0.10, color=C_POS, stroke_width=2.4, stroke_opacity=0.5))
    neg_arrow = glow_arrow(O, P(C_LO), C_NEG, 8.5, C_NEG, tip_ratio=0.15)
    pos_arrow = glow_arrow(P(1), P(C_HI), C_POS, 8.5, C_POS, tip_ratio=0.19)
    v_arrow = glow_arrow(O, P(1), C_V, 12, COPPER_TERRA, tip_ratio=0.19)

    ticks = VGroup()
    ticks.add(Line(P(0.5) - n_l * 0.12, P(0.5) + n_l * 0.12, color=IVORY_WHITE, stroke_width=3.0,
                   stroke_opacity=0.95).set_cap_style(CapStyleType.ROUND))
    for c in (-1, 0.5, 2):
        ticks.add(Dot(P(c), radius=0.05, color=IVORY_WHITE))

    spokes = VGroup()
    for k in range(12):
        a = 2 * PI * k / 12 + 0.2
        u_ = np.array([np.cos(a), np.sin(a), 0.0])
        spokes.add(Line(O + u_ * 0.22, O + u_ * (0.44 if k % 2 == 0 else 0.32), color=C_ZERO,
                        stroke_width=3.0 if k % 2 == 0 else 2.0,
                        stroke_opacity=0.85 if k % 2 == 0 else 0.55).set_cap_style(CapStyleType.ROUND))
    collapse = VGroup(spokes, glow_dot(O, scale=0.85, color=C_ZERO))

    def tag(parts, cols, size, pos):
        m = MathTex(*parts, tex_template=mach_math_template, font_size=size, color=IVORY_WHITE)
        for sm, cc in zip(m, cols):
            sm.set_color(cc)
        return stroked(m, width=9).move_to(pos)

    l2 = tag([r"2", r"\mathbf{v}"], [C_C, C_V], 56, P(2) + n_r * 0.50 - d * 0.20)
    l1 = tag([r"\mathbf{v}"], [C_V], 60, P(1) + n_r * 0.46)
    lh = tag([r"\tfrac{1}{2}", r"\mathbf{v}"], [C_C, C_V], 46, P(0.5) + n_l * 0.46 + d * 0.28)
    l0 = tag([r"0", r"\mathbf{v}"], [C_C, C_V], 50, O + np.array([0.62, -0.42, 0.0]))
    lm_num = tag([r"1", r"\mathbf{v}"], [C_C, C_V], 54, P(-1) + np.array([0.68, -0.32, 0.0]))
    my = lm_num.get_center()[1] + 0.02                               # علامة السالب قصيرة ومستقلة جنب الرقم
    mx = lm_num.get_left()[0] - 0.02
    bar_halo = Line([mx - 0.15, my, 0], [mx, my, 0], color=THUMB_BG, stroke_width=10).set_cap_style(CapStyleType.ROUND)
    bar = Line([mx - 0.15, my, 0], [mx, my, 0], color=C_C, stroke_width=4.5).set_cap_style(CapStyleType.ROUND)
    lm = VGroup(bar_halo, bar, lm_num)
    hero = layer([ext_lines, neg_arrow, pos_arrow, ticks, v_arrow, collapse, l2, l1, lh, l0, lm], 12)
    return glow, axes, hero


def build_short(scene, badge, lines, make, cta=None, accent=COPPER_TERRA, u0=None, grid_step=None, v_bias=0.35):
    """شورت 01: مفتاح الرقم القياسي على الخيط. lines = [(نص, عرض), ...] ، accent = لون الشارة (زي --accent في shorts_build)."""
    accent_l = interpolate_color(ManimColor(accent), ManimColor(WHITE), 0.35).to_hex()
    scene.camera.background_color = THUMB_BG

    # ---- الشارة + العنوان (فوق) وشريط الدعوة (تحت): بيتبنوا الأول عشان نعرف المساحة الفاضية للرسمة
    bt = solid_text(badge, 2.75, color_a=accent_l, color_b=accent, glow=accent)
    pill_h = bt.height + 0.34
    pill = RoundedRectangle(corner_radius=pill_h / 2, width=bt.width + 0.55, height=pill_h,
                            stroke_color=accent, stroke_width=2.6, fill_color="#14100A", fill_opacity=0.92)
    bt.move_to(pill)
    badge_g = VGroup(pill, bt)
    badge_g.move_to([0, FH / 2 - 0.55 - pill.height / 2, 0])

    title = VGroup()
    y = badge_g.get_bottom()[1] - 0.42
    for txt, w in lines:
        t = solid_text(txt, w, color_a="#FFFFFF", color_b=GOLD_LIGHT, glow=GOLD_LIGHT)
        t.move_to([0, y - t.height / 2, 0])
        y = t.get_bottom()[1] - 0.26
        title.add(t)
    rule = Line([-0.95, 0, 0], [0.95, 0, 0], color=accent, stroke_width=3.0, stroke_opacity=0.9)
    rule.move_to([0, y - 0.02, 0])

    cta_g = None
    if cta:                                    # اختياري: شريط دعوة تحت (الافتراضي من غيره عشان الرسمة تاخد المساحة)
        ct = solid_text(cta, 2.7, color_a=IVORY_WHITE, color_b=GOLD_LIGHT, glow=GOLD_LIGHT)
        cpill = RoundedRectangle(corner_radius=0.2, width=ct.width + 0.6, height=ct.height + 0.34,
                                 stroke_color=TEAL, stroke_width=2.4, fill_color="#14100A", fill_opacity=0.92)
        ct.move_to(cpill)
        cta_g = VGroup(cpill, ct).move_to([0, -FH / 2 + 0.78, 0])

    # ---- الرسمة: بتتحجّم وتتمركز تلقائياً في المساحة بين خط العنوان وشريط الدعوة (ومش بتلزق في الإطار)
    top_lim = rule.get_center()[1] - 0.24
    bot_lim = (cta_g.get_top()[1] + 0.24) if cta_g is not None else (-FRAME_HH + 0.55)
    H_avail, W_avail = top_lim - bot_lim, 2 * SAFE_HW
    cy = (top_lim + bot_lim) / 2
    u = u0 or U
    for _ in range(12):
        _, ax0, hero0 = make(np.zeros(3), u, accent)
        box = VGroup(ax0, hero0)
        w, h = box.width + 0.06, box.height + 0.06
        s = min(W_avail / w, H_avail / h)
        if s >= 1.0:
            break
        u *= max(s * 0.97, 0.75)
    slack = max(H_avail - box.height, 0.0)
    cy = top_lim - v_bias * slack - box.height / 2          # الرسمة أقرب لتحت شوية (35% من الفراغ فوق، 65% تحت)
    O = np.array([-box.get_center()[0], cy - box.get_center()[1], 0.0])
    glow, axes, hero = make(O, u, accent)
    top_glow = soft_glow(np.array([0.0, 2.7, 0.0]), 2.6, accent, layers=16, peak=0.035)

    grid = short_grid(O, grid_step or u)
    rings = short_rings(O, grid_step or u)

    frame = RoundedRectangle(corner_radius=FRAME_R, width=2 * FRAME_HW, height=2 * FRAME_HH, stroke_color=GOLD,
                             stroke_width=3.5, stroke_opacity=0.9, fill_opacity=0)

    scene.add(glow, top_glow, grid, rings, axes, frame.set_z_index(25), hero, badge_g, title, rule)
    if cta_g is not None:
        scene.add(cta_g)
    for m in (badge_g, title, rule, cta_g):
        if m is not None:
            m.set_z_index(30)


def build_short_scalar_key(scene, badge, lines, cta=None, accent=COPPER_TERRA):
    """شورت 01: مفتاح الرقم القياسي (الخيط v مع 2v و½v و0v و−1v)."""
    build_short(scene, badge, lines, _make_compass, cta=cta, accent=accent, u0=0.50, grid_step=0.44, v_bias=0.5)


# =============================================================== شورت 05: الفضاء بيتنفخ لوحده (1v = 3v)
C_ERR = "#E5533D"


@functools.lru_cache(maxsize=1)
def _balloon_tex():
    return _render_balloon()


def _render_balloon(N=1400):
    from scipy.ndimage import gaussian_filter
    """بالونة زجاجية متوهجة جواها شبكة فضاء قطبية مسافاتها بتزيد ناحية الحافة، لونها بيسخن من التركواز للأحمر. نصف القطر = 1."""
    def sm(x):
        x = np.clip(x, 0, 1)
        return x * x * (3 - 2 * x)

    def hx(h):
        h = h.lstrip("#")
        return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

    Rpx = 0.36 * N
    cx, cy = N / 2.0, N * 0.47
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float32)
    X = (xs - cx) / Rpx
    Y = (cy - ys) / Rpx
    px = 1.0 / Rpx
    # ---- شكل المنطاد: دايرة من فوق وبتضيق لعنق من تحت
    ybot, ytop, neck = -1.22, 1.0, 0.25
    s_ = np.clip((-Y - 0.40) / (-ybot - 0.40), 0, 1)
    h_circ = np.sqrt(np.clip(1 - np.minimum(Y, 1.0) ** 2, 0, 1))
    h_low = neck + (1 - neck) * np.clip(1 - (Y / ybot) ** 2, 0, 1) ** 0.85
    hY = np.where(Y >= 0, h_circ, h_low)
    q = np.abs(X) / np.maximum(hY, 1e-3)
    inb = sm((hY - np.abs(X)) / (1.6 * px)) * sm((ytop - Y) / (1.6 * px)) * sm((Y - ybot) / (1.6 * px))
    body = inb
    rho = np.sqrt(X ** 2 + Y ** 2)
    rho_eff = np.clip(np.maximum(q, np.where(Y > 0, rho, 0)), 0, 1)
    teal, gold, red, hot = hx("#4FD6C8"), hx("#F2C14E"), hx("#FF4A3A"), hx("#FFE9B0")
    tt = np.clip(rho, 0, 1)
    t_ = tt[..., None]
    ramp = np.where(t_ < 0.55, teal + (gold - teal) * (t_ / 0.55), gold + (red - gold) * ((t_ - 0.55) / 0.45))
    nz = np.sqrt(np.clip(1 - rho_eff ** 2, 0, 1))
    qq = rho_eff[..., None]
    glass = np.array([0.020, 0.018, 0.022], np.float32) + ramp * (0.10 * (1 - t_) ** 1.5 + 0.55 * qq ** 4.0)
    lat = np.zeros((N, N), np.float32)
    ang = np.arctan2(Y, X)
    for k in range(0, 14):
        rk = 0.10 * 1.33 ** k
        if rk > 1.25:
            break
        d = np.abs(rho - rk) / px
        w = 1.0 + 1.4 * min(rk, 1.0)
        lat = np.maximum(lat, np.clip(w + 0.5 - d, 0, 1) * (0.6 + 0.4 * min(rk, 1.0)))
    K = 28
    v = ang / (2 * np.pi) * K
    f = np.abs(v - np.round(v))
    arc = f * (2 * np.pi / K) * np.maximum(rho, 1e-3) * Rpx
    rad = np.clip(1.1 + 0.5 - arc, 0, 1) * sm((rho - 0.08) / 0.12) * 0.55
    lat = np.maximum(lat, rad)
    glow_l = gaussian_filter(lat, 5) * 1.3
    lines = (lat + glow_l * 0.6)[..., None] * (ramp * 1.15 + 0.12)
    col = glass + lines
    rimv = np.clip((rho_eff - 0.86) / 0.14, 0, 1) ** 1.6
    col = col + (ramp * 0.55 + hot * 0.25) * rimv[..., None] * 0.9
    L = np.array([-0.45, 0.55, 0.70]); L /= np.linalg.norm(L)
    nxn = X / np.maximum(rho, 1e-3) * np.sqrt(np.clip(rho_eff, 0, 1))
    nyn = Y / np.maximum(rho, 1e-3) * np.sqrt(np.clip(rho_eff, 0, 1))
    spec = np.clip(nxn * L[0] + nyn * L[1] + nz * L[2], 0, 1) ** 30
    hl = np.exp(-(((X + 0.40) / 0.16) ** 2 + ((Y - 0.55) / 0.34) ** 2)) * 0.55
    hl2 = np.exp(-(((X + 0.64) / 0.045) ** 2 + ((Y - 0.18) / 0.045) ** 2)) * 0.6
    gl = (hl + hl2 + spec * 0.25) * (rho < 1)
    col = col + hot[None, None, :] * gl[..., None]
    # حلقة الفتحة الذهبية عند العنق
    gold_l = hx("#E9C777")
    band = sm((Y - ybot) / (1.5 * px)) * (1 - sm((Y - (ybot + 0.075)) / (1.5 * px)))
    band = band * (np.abs(X) < neck + 0.06) * (np.abs(X) < hY + 0.04)
    kcol = gold_l * (0.75 + 0.25 * np.clip(1 - np.abs(X) / (neck + 0.06), 0, 1))[..., None]
    knot = band
    alpha = body.copy()
    col = col * (1 - knot[..., None]) + kcol * knot[..., None]
    # ---- هالة لونية برا البالونة
    outer = gaussian_filter(body.astype(np.float32), 28)
    halo = np.clip(outer - body * 0.0, 0, 1) * (1 - body)
    hcol = ramp * 0.95
    out_rgb = col + hcol * (halo[..., None] * 0.55) * (1 - body[..., None])
    out_a = np.clip(alpha + halo * 0.45, 0, 1)
    rgba = np.dstack([np.clip(out_rgb, 0, 1), out_a])
    return (rgba * 255).astype(np.uint8)



def _make_balloon(O, u, accent):
    """منطاد زجاجي (بالكود) جواه شبكة فضاء قطبية بتتسع ناحية الحافة + أسهم v و3v و9v + سلة شايلة المعادلة 1v ≠ 3v."""
    R = 3.0 * u
    C = O + np.array([0.0, 0.50 * R, 0.0])
    Wimg = R / 0.36
    img = ImageMobject(_balloon_tex().copy()).set_width(Wimg).move_to(C - np.array([0.0, 0.03 * Wimg, 0.0])).set_z_index(11.9)
    glow = Group(soft_glow(C, R * 1.9, C_ERR, layers=16, peak=0.07), soft_glow(C, R * 1.0, TEAL, layers=12, peak=0.07), img)
    neck_y = C[1] - 1.22 * R
    box = Rectangle(width=2 * R, height=2.22 * R, stroke_width=0, fill_opacity=0).move_to(C + np.array([0.0, -0.11 * R, 0.0]))

    hero = VGroup(box)
    specs = ((155, 0.46, "", TEAL, 9), (28, 0.66, "3", GOLD_BRIGHT, 9), (-42, 0.93, "9", C_ERR, 9))
    for ang, ln, txt, col, wd in specs:
        d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang)), 0.0])
        b = C + d * ln * R
        garr = VGroup()                                               # رأس سهم مبني يدوي عشان يبقى على استقامة الجسم بالظبط
        TL, TW = 0.30, 0.12                                           # طول الرأس ونص عرضه (واحد لكل الأسهم)
        nrm = np.array([-d[1], d[0], 0.0])
        base = b - d * TL
        head_pts = [b, base + nrm * TW, base - nrm * TW]
        for k_, op_ in ((3.2, 0.07), (2.0, 0.14)):
            garr.add(Line(C, base + d * 0.02, color=col, stroke_width=wd * k_, stroke_opacity=op_))
            garr.add(Polygon(*head_pts, stroke_color=col, stroke_width=wd * k_ * 0.5, stroke_opacity=op_, fill_opacity=0))
        garr.add(Line(C, base + d * 0.02, color=col, stroke_width=wd))
        garr.add(Polygon(*head_pts, stroke_color=col, stroke_width=1.2, fill_color=col, fill_opacity=1))
        hero.add(garr)
        vv = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=60, color=C_V)
        parts = [vv]
        if txt:
            dg = MathTex(txt, tex_template=mach_math_template, font_size=40, color=C_C)
            parts = [dg, vv]
        lab = VGroup(*parts).arrange(RIGHT, buff=0.05, aligned_edge=DOWN)
        stroked(lab, width=9)
        lab.move_to(b + d * 0.16 + np.array([np.sign(d[0]) * lab.width * 0.5, 0.0, 0.0]))
        hero.add(lab)
    hero.add(glow_dot(C, scale=0.8, color=GOLD_BRIGHT))

    # ---- السلة اللي شايلة المعادلة 1v = 3v ("=" متشطوبة بشرطة حمرا)، متعلّقة بحبال ذهبية
    eq = MathTex("1", r"\mathbf{v}", "=", "3", r"\mathbf{v}", tex_template=mach_math_template, font_size=44)
    for sm_, cc in zip(eq, (C_C, C_V, IVORY_WHITE, C_C, C_V)):
        sm_.set_color(cc)
    stroked(eq, width=7)
    bw_top, bw_bot, bh = eq.width + 0.42, eq.width + 0.24, eq.height + 0.30
    rope = 0.26 * R
    top_y = neck_y - rope
    cy_b = top_y - bh / 2
    eq.move_to([C[0], cy_b, 0.0])
    basket = Polygon([C[0] - bw_top / 2, top_y, 0], [C[0] + bw_top / 2, top_y, 0],
                     [C[0] + bw_bot / 2, top_y - bh, 0], [C[0] - bw_bot / 2, top_y - bh, 0],
                     stroke_color=GOLD, stroke_width=2.6, fill_color="#17110A", fill_opacity=0.96).round_corners(0.14)
    weave = VGroup(*[Line([C[0] - bw_top / 2 + 0.10, top_y - bh * f_, 0], [C[0] + bw_top / 2 - 0.10, top_y - bh * f_, 0],
                          color=GOLD, stroke_width=1.2, stroke_opacity=0.22) for f_ in (0.18, 0.82)])
    ropes = VGroup(*[Line([C[0] + nx_ * 0.29 * R, neck_y + 0.03 * R, 0], [C[0] + sx_ * bw_top / 2, top_y - 0.05, 0],
                          color=GOLD_LIGHT, stroke_width=2.4, stroke_opacity=0.9)
                     for nx_, sx_ in ((-1, -0.80), (-0.34, -0.28), (0.34, 0.28), (1, 0.80))])
    ec, hh = eq[2].get_center(), eq.height
    p0, p1 = ec + np.array([-0.28 * hh, -0.58 * hh, 0.0]), ec + np.array([0.28 * hh, 0.58 * hh, 0.0])
    slash_glow = Line(p0, p1, color=C_ERR, stroke_width=11, stroke_opacity=0.28)
    slash = Line(p0, p1, color=C_ERR, stroke_width=5).set_cap_style(CapStyleType.ROUND)
    hero.add(ropes, basket, weave, eq, slash_glow, slash)

    xr = max(hero.get_right()[0] - C[0], C[0] - hero.get_left()[0])   # عشان الرسمة تتوسّط حتى لو الحروف على جنب
    hero.add(Rectangle(width=2 * xr, height=0.1, stroke_width=0, fill_opacity=0).move_to(C))
    return glow, VGroup(), layer([hero], 12)


def build_short_balloon(scene, badge, lines, cta=None, accent=COPPER_TERRA):
    build_short(scene, badge, lines, _make_balloon, cta=cta, accent=accent, u0=0.55)


# =============================================================== شورت 04: النسيج بيتشق على الكرة
RIFT = "#FF6A45"


@functools.lru_cache(maxsize=1)
def _sphere_tex():
    return _render_sphere()


def _ssm4(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _hexc4(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def _render_sphere(N=1400, seed=7):
    from scipy.ndimage import gaussian_filter
    """كرة نسيج واقعية بخطوط طول/عرض + شق متوهج بحواف ممزقة وخيوط بتتقطع. وحدة الطول: نصف قطر الكرة = 1."""
    rng = np.random.default_rng(seed)
    Rpx = 0.40 * N
    c = N / 2.0
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float32)
    X = (xs - c) / Rpx
    Y = (c - ys) / Rpx
    px = 1.0 / Rpx

    def rough(Yv, step, amp, sd):
        r = np.random.default_rng(sd)
        k = np.arange(-1.3, 1.3 + step, step)
        return np.interp(Yv, k, r.uniform(-amp, amp, len(k)))

    # ---- مسار الشق (وسطه بيتحرك شوية + حواف مسننة مستقلة)
    cx = 0.06 * Y + 0.035 * np.sin(5.2 * Y + 0.6)
    Ymax = 0.93
    prof = np.clip(1 - (np.abs(Y) / Ymax) ** 1.35, 0, 1)
    hw = 0.20 * prof ** 0.85
    jl = rough(Y, 0.030, 0.026, 1) + rough(Y, 0.11, 0.030, 2)
    jr = rough(Y, 0.030, 0.026, 3) + rough(Y, 0.11, 0.030, 4)
    left = cx - hw - jl * prof ** 0.5
    right = cx + hw + jr * prof ** 0.5
    inside = (Y > -Ymax) & (Y < Ymax)
    gap_w = right - left
    gapmask = _ssm4((X - left) / (1.6 * px)) * _ssm4((right - X) / (1.6 * px)) * inside * (gap_w > 0)
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    left_s = gaussian_filter1d(left[:, int(c)], 7)[:, None] * np.ones((1, N), np.float32)
    right_s = gaussian_filter1d(right[:, int(c)], 7)[:, None] * np.ones((1, N), np.float32)
    dl = X - left                                                    # مسافة أفقية للحافة اليسرى
    dr = right - X
    d_edge = np.where(gapmask > 0.01, np.minimum(dl, dr), 0.0)
    out_d = np.where(X < cx, left_s - X, X - right_s)                  # مسافة برا الشق
    out_d = np.where(inside & (gap_w > 0), np.maximum(out_d, 0), 9.0)

    # ---- النسيج بيتشد بعيد عن الشق (تشويه الإحداثيات)
    sgn = np.where(X < cx, -1.0, 1.0)
    pull = 0.34 * np.exp(-np.maximum(out_d, 0) / 0.42) * prof ** 0.6
    pull = np.where(inside, pull, 0)
    Xs = X - sgn * pull
    Xs = np.where(inside, Xs, X)

    r2 = Xs ** 2 + Y ** 2
    disc = _ssm4((1.0 - np.sqrt(X ** 2 + Y ** 2)) / (1.6 * px))
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    nx, ny = Xs, Y

    # ---- إضاءة
    Lv = np.array([-0.50, 0.55, 0.67]); Lv /= np.linalg.norm(Lv)
    diff = np.clip(nx * Lv[0] + ny * Lv[1] + nz * Lv[2], 0, 1)
    spec = np.clip(nx * 0.0 + (2 * diff * nz - Lv[2]), 0, 1) ** 24 * 0.25
    rim = (1 - nz) ** 3.0
    base_dark, base_lit = _hexc4("#0B0705"), _hexc4("#5E4522")
    wn = gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), 0.8)
    col = base_dark + (base_lit - base_dark) * (diff[..., None] ** 1.35) + wn[..., None] * 0.012

    # ---- شبكة خطوط الطول والعرض (الميل علشان القطب يبان)
    T = np.radians(20)
    y2 = ny * np.cos(T) + nz * np.sin(T)
    z2 = -ny * np.sin(T) + nz * np.cos(T)
    lon = np.arctan2(nx, z2)
    lat = np.arcsin(np.clip(y2, -1, 1))
    gold = _hexc4("#E9C777")
    wire = np.zeros((N, N), np.float32)
    for ang, hw_px, gain in ((15, 1.15, 0.62), (45, 1.9, 1.0)):
        for arr in (lon, lat):
            v = arr / np.radians(ang)
            gy, gx = np.gradient(v)
            fw = np.sqrt(gx * gx + gy * gy) + 1e-6
            f = np.abs(v - np.round(v))
            ln = np.clip(hw_px + 0.5 - f / fw, 0, 1)
            ln *= np.clip(1 - (fw - 0.12) / 0.2, 0, 1)
            wire = np.maximum(wire, ln * gain)
    lit = 0.45 + 0.9 * diff + 0.9 * rim
    wl = (wire * np.clip(nz ** 0.35, 0, 1) * lit)[..., None]
    col = col * (1 - np.clip(wl, 0, 1)) + gold * np.clip(wl, 0, 1) * 1.05
    col += (rim * 0.30 * gold + spec[..., None] * 1.0 * gold)[..., None, :].squeeze(2) if False else (rim[..., None] * 0.30 * gold + spec[..., None] * gold)

    # ---- توهج الشق اللي بيسرّب على النسيج
    hot, orange, red = _hexc4("#FFE2A0"), _hexc4("#FF6A45"), _hexc4("#5A1408")
    spill = np.exp(-np.minimum(out_d, 2) / 0.05) * 0.85 + np.exp(-np.minimum(out_d, 2) / 0.22) * 0.38
    spill = spill * prof ** 0.5 * inside
    col = col + (orange * 0.9 + hot * 0.25)[None, None, :] * spill[..., None] * (0.55 + 0.6 * diff[..., None])
    lip = np.exp(-np.minimum(out_d, 2) / (2.2 * px)) * inside * 0.9                  # حافة مضيئة رفيعة
    col = col + hot[None, None, :] * lip[..., None] * 0.55

    # ---- جوه الشق: فراغ بيتوهج عند الحواف
    g_in = np.exp(-d_edge / 0.035)
    d_sm = np.where(gapmask > 0.01, np.minimum(X - left_s, right_s - X), 0.0)
    g_mid = np.exp(-np.maximum(d_sm, 0) / 0.12)
    void = np.array([0.030, 0.014, 0.010], np.float32)
    inner = void + red * (0.45 * g_mid[..., None]) + orange * (0.8 * g_in[..., None]) + hot * (0.35 * (g_in ** 2.5)[..., None])
    gm = gapmask[..., None]
    col = col * (1 - gm) + inner * gm

    # ---- خيوط ممطوطة بتعدّي الشق (وبعضها بيتقطع) + شرر
    S = 2
    big = Image.new("RGBA", (N * S, N * S), (0, 0, 0, 0))
    dr_ = ImageDraw.Draw(big)

    def edge_at(yv):
        i = int(np.clip(c - yv * Rpx, 0, N - 1))
        return (left[i, int(c)], right[i, int(c)])

    strands = [(0.66, 0.64, 1.0), (0.46, 0.50, 0.62), (0.30, 0.27, 1.0), (0.10, 0.12, 1.0),
               (-0.10, -0.13, 0.55), (-0.27, -0.24, 1.0), (-0.45, -0.48, 0.66), (-0.62, -0.60, 1.0)]
    for y0, y1, frac in strands:
        l0, r0 = edge_at(y0)
        l1, r1 = edge_at(y1)
        p0 = np.array([l0 - 0.01, y0]); p1 = np.array([r1 + 0.01, y1])
        sag = 0.006 * (1 if rng.random() > 0.5 else -1)
        ts = np.linspace(0, frac, 80)
        pts = []
        for t in ts:
            p = p0 + (p1 - p0) * t
            p[1] += sag * np.sin(np.pi * t)
            pts.append(((p[0] * Rpx + c) * S, (c - p[1] * Rpx) * S))
        dr_.line(pts, fill=(255, 236, 190, 255), width=int(3.0 * S))
        if frac < 1:                                                # نهاية مفرودة للخيط المقطوع
            ex, ey = pts[-1]
            for k in range(3):
                a = np.radians(-30 + 30 * k + rng.uniform(-8, 8))
                L = rng.uniform(8, 18) * S
                dr_.line([(ex, ey), (ex + L * np.cos(a), ey - L * np.sin(a))], fill=(255, 226, 160, 200), width=int(1.8 * S))
    st = np.asarray(big.resize((N, N), Image.LANCZOS)).astype(np.float32) / 255.0
    st_a = st[..., 3:4]
    halo = gaussian_filter(st[..., 3], 4.0)[..., None] * 1.2
    col = col + orange[None, None, :] * np.clip(halo, 0, 1) * 0.55
    col = col * (1 - st_a) + st[..., :3] * st_a

    alpha = disc.copy()
    # ---- هالة برتقالية بتخرج من الشق لبرا الكرة + شرر
    ember = np.zeros((N, N), np.float32)
    for _ in range(46):
        ey = rng.uniform(-0.95, 0.95)
        ex = cx[int(np.clip(c - ey * Rpx, 0, N - 1)), int(c)] + rng.normal(0, 0.55) * (1 + abs(ey) * 0.0)
        rr = rng.uniform(1.2, 3.6) * px * (1.4 if rng.random() < 0.2 else 1.0)
        ember += np.exp(-((X - ex) ** 2 + (Y - ey) ** 2) / (2 * rr ** 2)) * rng.uniform(0.5, 1.0)
    ember_mask = np.clip(ember, 0, 1)
    halo2 = gaussian_filter(gapmask * inside, 26)
    out_rgb = np.zeros((N, N, 3), np.float32)
    out_a = np.zeros((N, N), np.float32)
    halo_col = orange[None, None, :] * np.clip(halo2 * 1.6, 0, 1)[..., None]
    out_a = np.clip(alpha + (1 - alpha) * np.clip(halo2 * 0.9, 0, 0.55), 0, 1)
    out_rgb = col * alpha[..., None] + halo_col * (1 - alpha[..., None])
    # شرر فوق الكل (حتى برا الكرة)
    em = ember_mask[..., None]
    out_rgb = out_rgb * (1 - em) + hot[None, None, :] * em
    out_a = np.maximum(out_a, ember_mask)
    out_rgb = np.clip(out_rgb, 0, 1)
    rgba = np.dstack([out_rgb, np.clip(out_a, 0, 1)])
    return (rgba * 255).astype(np.uint8)




def _make_sphere(O, u, accent):
    """كرة نسيج واقعية (متولدة بالكود) متشقوقة، النسيج بيتشد بعيد عن الشق + سهمين بيفتحوه."""
    R = 3.0 * u
    img = ImageMobject(_sphere_tex().copy()).set_width(2.5 * R).move_to(O).set_z_index(11.9)
    glow = Group(soft_glow(O, R * 2.0, RIFT, layers=18, peak=0.07), soft_glow(O, R * 1.25, GOLD, layers=12, peak=0.06), img)
    rim = VGroup(Circle(radius=R, stroke_color=GOLD_LIGHT, stroke_width=2.6, stroke_opacity=0.9, fill_opacity=0).move_to(O),
                 Circle(radius=R + 0.07, stroke_color=GOLD, stroke_width=1.4, stroke_opacity=0.35, fill_opacity=0).move_to(O))
    pulls = VGroup(
        glow_arrow(O + np.array([-0.27 * R, 0, 0]), O + np.array([-0.86 * R, 0, 0]), IVORY_WHITE, 8, RIFT, tip_ratio=0.34),
        glow_arrow(O + np.array([0.27 * R, 0, 0]), O + np.array([0.86 * R, 0, 0]), IVORY_WHITE, 8, RIFT, tip_ratio=0.34))
    hero = layer([rim, pulls], 12)
    return glow, VGroup(), hero


def build_short_sphere(scene, badge, lines, cta=None, accent=COPPER_TERRA):
    """شورت 04: ليه مستحيل فضاء متجهات على كرة (الشق في النسيج)."""
    build_short(scene, badge, lines, _make_sphere, cta=cta, accent=accent, u0=0.5)


# =============================================================== شورت 02: السر الجبري لتمدد وانكماش المتجهات
C_E1, C_E2 = "#6FA8FF", "#E58BBF"            # ألوان e1 و e2 (المركبة الأفقية والرأسية)


@functools.lru_cache(maxsize=1)
def _coin_tex(N=720):
    """عملة/ميدالية ذهبية للرقم القياسي: حلقة أنبوبية بعلامات محفورة + زجاج داكن جواه دواير تمدد وأشعة تركواز + لمعة."""
    from scipy.ndimage import gaussian_filter
    def sm(x):
        x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
    def hx(h):
        h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float32)
    x = xs - N / 2.0; y = ys - N / 2.0
    R = N * 0.40
    r = np.sqrt(x ** 2 + y ** 2); rho = r / R
    rin = 0.74
    outer = sm(0.5 - (r - R) / 1.6)
    t = np.clip((rho - rin) / (1 - rin), 0, 1)
    s_ = 2 * t - 1; nzr = np.sqrt(np.clip(1 - s_ ** 2, 0, 1))
    rx, ry = x / np.maximum(r, 1e-6), -y / np.maximum(r, 1e-6)
    Lv = np.array([-0.55, 0.60, 0.58]); Lv /= np.linalg.norm(Lv)
    diff = np.clip(s_ * (rx * Lv[0] + ry * Lv[1]) + nzr * Lv[2], 0, 1)
    dark, mid, lit = hx("#3D2706"), hx("#F2C14E"), hx("#FFF2C8")
    c = dark + (mid - dark) * (diff[..., None] ** 1.2) + lit * (0.9 * diff ** 26)[..., None]
    th = np.arctan2(y, x); NT = 60
    vt = th / (2 * np.pi) * NT; ft = np.abs(vt - np.round(vt))
    major = (np.round(vt).astype(np.int64) % 5) == 0
    tick = np.clip(np.where(major, 3.4, 2.2) + 0.5 - ft * (2 * np.pi * r / NT), 0, 1)
    band = np.where(major, (t > 0.14) & (t < 0.86), (t > 0.30) & (t < 0.70)) & (rho >= rin)
    engr = tick * band
    groove = np.clip(1 - np.abs(t - 0.5) / 0.02, 0, 1) * (rho >= rin)
    c = c * (1 - 0.8 * engr[..., None]) + lit * (0.4 * engr * diff)[..., None]
    c = c * (1 - 0.55 * groove[..., None])
    gdx, gdy = x + 0.62 * R * 0.9, y + 0.62 * R * 0.9
    gl = np.exp(-(gdx ** 2 + gdy ** 2) / (2 * 8 ** 2)) + 0.8 * np.exp(-(gdx / 2.6) ** 2 - (gdy / 50) ** 2) + 0.8 * np.exp(-(gdx / 50) ** 2 - (gdy / 2.6) ** 2)
    c = c + (np.clip(gl, 0, 1) * (rho >= rin - 0.02))[..., None] * 0.9
    ring = outer * (rho >= rin - 0.004)
    # الزجاج الداخلي
    inner = sm((rin - rho) / (1.6 / R))
    teal = hx("#4FD6C8")
    col_in = np.array([0.020, 0.018, 0.024], np.float32) + teal * 0.07 * (np.clip(1 - rho / rin, 0, 1)[..., None] ** 1.5)
    K = 36
    v = th / (2 * np.pi) * K; f = np.abs(v - np.round(v))
    ray = np.clip(1 + 0.5 - f * (2 * np.pi / K) * np.maximum(r, 1), 0, 1) * np.clip(r / (0.30 * R), 0, 1)
    fade = 1 - sm((rho - 0.28) / 0.46)
    col_in = col_in + teal * (ray * fade * 0.40)[..., None]
    for k in (0.36, 0.52, 0.68):                                                       # دواير التمدد
        col_in = col_in + mid * (np.clip(1.6 + 0.5 - np.abs(rho - k) * R, 0, 1) * (0.55 - 0.3 * (k - 0.36)))[..., None]
    col_in = col_in + hx("#FFD87A") * (np.exp(-(rho / 0.34) ** 2) * 0.10)[..., None]
    col_in = col_in + (np.exp(-(((x + 0.3 * R) / (0.3 * R)) ** 2 + ((y + 0.46 * R) / (0.28 * R)) ** 2)) * 0.08)[..., None]
    col_in = col_in + teal * (np.exp(-np.abs(rho - (rin - 0.012)) / 0.012) * (rho < rin) * 0.7)[..., None]
    rgb = c * ring[..., None] * (1 - inner[..., None]) + col_in * inner[..., None]
    alpha = np.clip(ring * (1 - inner) + inner * outer, 0, 1)
    halo = gaussian_filter(outer, 22) * (1 - outer)
    rgb = rgb + mid * (halo[..., None] * 0.6) * (1 - alpha[..., None])
    alpha = np.clip(alpha + halo * 0.5, 0, 1)
    return (np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype(np.uint8)


@functools.lru_cache(maxsize=4)
def _bezel_tex(wu, hu, ru, bu, wwu=0.13, pal="red", mg=0.55, P=260):
    """لوحة معدنية حمراء بارزة (3D): وش اللوحة نفسه (مع لمعة وتدرج) + إطار مشطوف + جدار سُمك ظاهر تحت/يمين + ظل ساقط على الخلفية.
    كل الأبعاد بوحدات المشهد؛ الإضاءة من فوق-شمال."""
    from scipy.ndimage import gaussian_filter
    W, H = int((wu + 2 * mg) * P), int((hu + 2 * mg) * P)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xs - W / 2) / P; y = (ys - H / 2) / P - 0.03        # اللوحة مرفوعة شوية لفوق عشان السُمك يظهر تحت

    def sdf(dx=0.0, dy=0.0):
        qx = np.abs(x - dx) - (wu / 2 - ru); qy = np.abs(y - dy) - (hu / 2 - ru)
        return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - ru
    d = sdf()
    sm = lambda a: a * a * (3 - 2 * a)
    t = np.clip(-d / bu, 0, 1)
    band = ((d <= 0) & (d >= -bu)).astype(np.float32)
    h = np.where(t < 0.34, sm(t / 0.34), np.where(t > 0.66, sm((1 - t) / 0.34), 1.0)) * band
    h = h - 0.10 * np.exp(-((t - 0.5) / 0.035) ** 2) * band
    h = gaussian_filter(h, 1.1)
    gy, gx = np.gradient(h * 0.20 * P)
    nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx * nz, -gy * nz
    Lv = np.array([-0.55, -0.62, 0.56]); Lv /= np.linalg.norm(Lv)
    dif = np.clip(nx * Lv[0] + ny * Lv[1] + nz * Lv[2], 0, 1)
    Hh = Lv + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    spc = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1)
    PAL = {"red": ((62, 10, 8), (226, 72, 50), (255, 214, 190)), "teal": ((6, 44, 42), (58, 196, 182), (210, 255, 248)),
           "gold": ((70, 44, 8), (242, 193, 78), (255, 242, 200))}
    dk, md, hi = (np.array(c, np.float32) / 255 for c in PAL[pal])
    tt = np.clip(dif, 0, 1)[..., None]
    col = np.where(tt < 0.62, dk + (md - dk) * (tt / 0.62), md + (hi - md) * ((tt - 0.62) / 0.38) * 0.7)
    col = col + (spc ** 36)[..., None] * 0.8
    col = col + hi[None, None, :] * (np.exp(-np.abs(d) / 0.006) * (d <= 0.004) * 0.35)[..., None]
    a_frame = band * np.clip(-d * P + 0.5, 0, 1)

    # ---- وش اللوحة: تدرج + لمعة قطرية + حبيبات خفيفة
    face = (d < -bu)
    gdiag = np.clip(((x + y) / (wu * 0.9) + 0.5), 0, 1)
    f0 = np.array([34, 24, 18], np.float32) / 255; f1 = np.array([12, 9, 8], np.float32) / 255
    fcol = f0 + (f1 - f0) * gdiag[..., None]
    sheen = np.exp(-(((x - y * 0.9) - (-0.15 * wu)) / (0.16 * wu)) ** 2) * 0.06
    fcol = fcol + sheen[..., None]
    fcol = fcol + (np.exp(-np.maximum(-d - bu, 0) / 0.03) * 0.05)[..., None] * np.array([1.0, 0.8, 0.7])   # خيط لمعة خفيف جوه الإطار

    # ---- جدار معدني غامق حوالين اللوحة من الأربع جهات (سُمك أكبر تحت/يمين) + أضلاع محفورة زي الكروكي
    gdy_, gdx_ = np.gradient(gaussian_filter(d, 1.5))
    gn = np.maximum(np.sqrt(gdx_ ** 2 + gdy_ ** 2), 1e-6)
    ox, oy = gdx_ / gn, gdy_ / gn                                   # اتجاه الخارج
    lit = np.clip(-(ox * Lv[0] + oy * Lv[1]) / np.sqrt(Lv[0] ** 2 + Lv[1] ** 2), -1, 1)   # +1 = مواجه للضوء
    ww = np.full_like(d, wwu)                                       # جدار متساوي السُمك من الأربع جهات
    wall = (d > 0) & (d <= ww)
    wt = np.clip(d / np.maximum(ww, 1e-6), 0, 1)
    th_ = np.arctan2(y / hu, x / wu)
    sc = np.where(np.abs(y) * wu > np.abs(x) * hu, x, y)
    rib = np.clip(1 - np.abs(np.sin(sc * np.pi / 0.105)) * 6.0, 0, 1)         # أضلاع رفيعة عمودية على الحافة
    base_w = dk[None, None, :] * (1.1 - 0.4 * wt[..., None]) + md[None, None, :] * (0.50 * (0.30 + 0.70 * (0.5 + 0.5 * lit)) * (1 - 0.65 * wt))[..., None]
    wcol = base_w * (1 - 0.65 * rib[..., None]) + hi[None, None, :] * (0.10 * (1 - rib) * (0.4 + 0.6 * lit) * (1 - wt))[..., None]
    wall_a = gaussian_filter(wall.astype(np.float32), 0.7)
    ext = wall

    # ---- ظل ساقط على الخلفية + توهج أحمر خفيف
    outer_wall = (d - ww) <= 0
    shadow = gaussian_filter(np.roll(np.roll(outer_wall, int(0.20 * P), 0), int(0.12 * P), 1).astype(np.float32), 0.09 * P) * 0.85
    glow = gaussian_filter((d <= 0).astype(np.float32), 0.16 * P) * 0.16

    rgb = np.zeros((H, W, 3), np.float32)
    alpha = np.zeros((H, W), np.float32)
    # طبقات من تحت لفوق
    sh_a = np.clip(shadow, 0, 1)
    rgb = md[None, None, :] * (glow * 0.9)[..., None]
    alpha = np.maximum(sh_a, glow * 0.5)
    m = wall_a
    rgb = rgb * (1 - m[..., None]) + wcol * m[..., None]; alpha = alpha * (1 - m) + m
    inside_face = (face.astype(np.float32))
    m = inside_face
    rgb = rgb * (1 - m[..., None]) + fcol * m[..., None]; alpha = alpha * (1 - m) + m
    m = a_frame
    rgb = rgb * (1 - m[..., None]) + col * m[..., None]; alpha = alpha * (1 - m) + m
    return (np.dstack([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)]) * 255).astype(np.uint8)


def _make_algebra(O, u, accent):
    """ماكينة التمدد: عملة ذهبية (×3) في النص. شمال: v = قالبين أزرق (e1=2) + قالب وردي (e2=1). يمين: بعد العملة كل مركبة اتمدت لوحدها: 6 قوالب زرقا و3 ورد.
    السر الجبري: الرقم القياسي بيمدّ كل مركبة لوحدها. تحت: 3[2;1]=[6;3]."""
    s = u / 0.5
    P = lambda x, y: np.array([O[0] + x, O[1] + y, 0.0])
    TEAL_, GOLDY = "#4FD6C8", "#F2C14E"
    PW = 3.78 * s
    top, bot = 1.48 * s, -2.30 * s
    glows, hero = [], VGroup()
    yc = (top + bot) / 2
    glows.append(soft_glow(O + np.array([0.0, yc, 0.0]), 1.9 * s, "#E24832", layers=12, peak=0.05))
    bz = _bezel_tex(round(PW, 3), round(top - bot, 3), round(0.22 * s, 3), round(0.17 * s, 3), round(0.13 * s, 3))
    glows.append(ImageMobject(bz.copy()).set_width(PW + 1.10).move_to(O + np.array([0.0, yc, 0.0])).set_z_index(11.95))

    k, bw, bh = 0.235 * s, 0.205 * s, 0.24 * s
    cx, ro = -0.58 * s, 0.57 * s
    yb, yp = 0.30 * s, -0.30 * s
    cols = {"b": C_E1, "p": C_E2}

    def lane(x_start, n, y, col, head=False):
        """صف قوالب لامعة (n قالب) من x_start، وراس سهم اختياري في الآخر."""
        for i in range(n):
            x0 = x_start + i * k
            c = np.array([O[0] + x0 + k / 2, O[1] + y, 0.0])
            hero.add(RoundedRectangle(corner_radius=0.055 * s, width=bw, height=bh, stroke_color=col, stroke_width=1.4,
                                      fill_color=col, fill_opacity=0.86).move_to(c))
            hero.add(RoundedRectangle(corner_radius=0.03 * s, width=bw * 0.82, height=bh * 0.26, stroke_width=0,
                                      fill_color="#FFFFFF", fill_opacity=0.32).move_to(c + np.array([0, bh * 0.26, 0])))
        x_end = x_start + n * k
        if head:
            hero.add(Polygon(P(x_end + 0.02 * s, y + 0.17 * s), P(x_end + 0.02 * s, y - 0.17 * s), P(x_end + 0.20 * s, y),
                             stroke_width=0, fill_color=col, fill_opacity=0.95))
            hero.add(glow_dot(P(x_end + 0.20 * s, y), scale=0.30, color=col))
        return x_end

    # شمال: v = [2;1]
    lane(cx - ro - 2 * k, 2, yb, cols["b"])
    lane(cx - ro - 1 * k, 1, yp, cols["p"])
    # يمين: 3v = [6;3]
    lane(cx + ro, 6, yb, cols["b"], head=True)
    lane(cx + ro, 3, yp, cols["p"], head=True)
    # قنوات النور بين الإدخال والعملة وبين العملة والإخراج
    for y, col in ((yb, cols["b"]), (yp, cols["p"])):
        hero.add(Line(P(cx - ro - 0.02, y), P(cx - 0.47 * s, y), color=col, stroke_width=3.0, stroke_opacity=0.75),
                 Line(P(cx + 0.47 * s, y), P(cx + ro + 0.02, y), color=col, stroke_width=3.0, stroke_opacity=0.75))
    # أرقام المركبات
    def num(txt, col, x, y, fs):
        t = MathTex(txt, tex_template=mach_math_template, font_size=int(fs * s), color=col)
        stroked(t, width=6)
        t.move_to(P(x, y))
        hero.add(t)
    num("2", cols["b"], cx - ro - 1 * k, yb + 0.33 * s, 40)
    num("1", cols["p"], cx - ro - 0.5 * k, yp - 0.34 * s, 42)
    num("6", cols["b"], cx + ro + 3 * k, yb + 0.33 * s, 44)
    num("3", cols["p"], cx + ro + 1.5 * k, yp - 0.34 * s, 46)
    # v و 3v فوق
    vL = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=int(44 * s), color=C_V); stroked(vL, width=6)
    vL.move_to(P(cx - ro - 1 * k, 1.06 * s))
    dg = MathTex("3", tex_template=mach_math_template, font_size=int(32 * s), color=C_C)
    vR = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=int(44 * s), color=C_V)
    l3 = VGroup(dg, vR).arrange(RIGHT, buff=0.03, aligned_edge=DOWN); stroked(l3, width=6)
    l3.move_to(P(cx + ro + 3 * k, 1.06 * s))
    hero.add(vL, l3)

    # المعادلة الكبيرة: أرقام ملوّنة بنفس ألوان القوالب (أزرق = المركبة الأولى، وردي = التانية) وأقواس مرسومة يدوي
    def mat(vals, vcols, bcol, fs):
        nums = VGroup(*[stroked(MathTex(v, tex_template=mach_math_template, font_size=fs, color=c), width=7) for v, c in zip(vals, vcols)])
        nums.arrange(DOWN, buff=0.20 * s)
        hh, ww_ = nums.height / 2 + 0.10 * s, nums.width / 2 + 0.16 * s
        arm = 0.10 * s
        def br(sg):
            m = VMobject(color=bcol, stroke_width=5.5)
            m.set_points_as_corners([[sg * (ww_ - arm), hh, 0], [sg * ww_, hh, 0], [sg * ww_, -hh, 0], [sg * (ww_ - arm), -hh, 0]])
            return m
        return VGroup(nums, br(-1), br(1))
    fs_m = int(46 * s)
    m1 = mat(("2", "1"), (C_E1, C_E2), C_V, fs_m)
    m2 = mat(("6", "3"), (C_E1, C_E2), IVORY_WHITE, fs_m)
    sc = stroked(MathTex("3", tex_template=mach_math_template, font_size=fs_m, color=C_C), width=7)
    eq = stroked(MathTex("=", tex_template=mach_math_template, font_size=fs_m, color=IVORY_WHITE), width=7)
    row = VGroup(sc, m1, eq, m2).arrange(RIGHT, buff=0.26 * s)
    row.move_to(P(0.0, -1.42 * s))
    hero.add(row)

    # العملة (فوق القوالب) و×3 فوق العملة
    coin = ImageMobject(_coin_tex().copy()).set_width(1.10 * s / 0.80).move_to(P(cx, 0.0)).set_z_index(12.4)
    ct = MathTex(r"\times", r"3", tex_template=mach_math_template, font_size=int(44 * s))
    ct[0].set_color(GOLD_BRIGHT); ct[1].set_color(C_C)
    ct = stroked(ct, width=6).move_to(P(cx, 0.0)).set_z_index(12.8)
    glows += [coin, ct]
    hero.set_z_index(12)
    return Group(soft_glow(O + np.array([0.0, yc, 0.0]), 2.4 * s, GOLD, layers=10, peak=0.03), *glows), VGroup(), hero


def build_short_algebra(scene, badge, lines, cta=None, accent=COPPER_TERRA):
    build_short(scene, badge, lines, _make_algebra, cta=cta, accent=accent, u0=0.445, grid_step=0.44, v_bias=0.5)

# =============================================================== شورت 03: قطن ← صوف (الخامة لازم تفضل ثابتة)
# نفس FiberBundle بتاع مشهد 4: 7 ألياف + زغب. قطن = ألياف رفيعة فاتحة متعرجة ، صوف = حبل مفتول سميك غامق
C_COTTON = "#F4EBD0"
FB_COT = ("#F4EBD0", "#FFF9E6", "#E8DCB8", "#FBF3DA", "#EADFBF", "#FFFDF2", "#EFE4C4")
FB_WOL = ("#B0527E", "#CF7AA4", "#8C3A62", "#C0638F", "#9B4570", "#D98BB0", "#A44A77")
C_WOOL = "#CF7AA4"


def _sm01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _fiber_bundle(pf, x0, x1, amp, ply_w, turns, cot_ns=12, cot_sep=0.012, cot_amp=0.012, cot_w=1.1,
                  ts=0.5, bw=0.22, n=80, seed=7, fuzz_len=0.06, fuzz_n=40):
    """خيط من x0 لـ x1: قطن (ألياف رفيعة متقاربة + زغب) بيتحول عند ts لصوف = غزل مفتول من 3 خيوط (3-ply)
    بتلف حوالين بعض بإضاءة (ظل/لون/لمعة) وخطوط فتل. amp = نص عرض الغزل (وحدات الشاشة) ، ply_w = سُمك الخيط الواحد."""
    rng = np.random.RandomState(seed)
    t = np.linspace(0, 1, n)
    X = x0 + (x1 - x0) * t
    m = _sm01((t - (ts - bw / 2)) / bw)
    wu = ply_w                                           # سُمك الخيط (وحدات الشاشة)
    sw = lambda units: units * 120.0                     # وحدات الشاشة → stroke_width
    g = VGroup()

    def poly(pts, col, w, op, cap=CapStyleType.ROUND):
        vm = VMobject().set_points_as_corners(pts).set_fill(opacity=0)
        vm.set_stroke(color=col, width=w, opacity=op)
        vm.set_cap_style(cap)
        return vm

    # ---- القطن: ألياف رفيعة متقاربة بتتجمع (pinch) ناحية الغزل
    kf, kp = rng.uniform(9.0, 18.0, cot_ns), rng.uniform(0, 2 * np.pi, cot_ns)
    end_c = int(np.searchsorted(t, ts + bw * 0.55))
    ic = list(range(0, end_c + 1))
    for k in range(cot_ns):
        off = (k - (cot_ns - 1) / 2) * cot_sep * (1 - 0.8 * m) + cot_amp * (1 - 0.7 * m) * np.sin(kf[k] * t * 1.6 + kp[k])
        pts = [pf(X[i], off[i]) for i in ic]
        cols = [interpolate_color(ManimColor(FB_COT[k % 7]), ManimColor("#C0638F"), float(m[i])) for i in ic]
        g.add(poly(pts, cols, cot_w, 0.78 + 0.2 * (k % 2)))
    # ---- زغب القطن
    for j in range(fuzz_n):
        tj = rng.uniform(0.02, ts + 0.02)
        xj = x0 + (x1 - x0) * tj
        yj = rng.uniform(-1, 1) * cot_sep * cot_ns * 0.45
        ang = rng.uniform(0.35, 1.3) * rng.choice([-1, 1])
        hl = rng.uniform(0.5, 1.0) * fuzz_len
        g.add(Line(pf(xj, yj), pf(xj + hl * np.cos(ang) * np.sign(x1 - x0), yj + hl * np.sin(ang)),
                   color=FB_COT[j % 7], stroke_width=1.0, stroke_opacity=0.65).set_cap_style(CapStyleType.ROUND))

    # ---- الصوف: غزل 3-ply (الخلفي الأول وبعدين الأمامي) بإضاءة + خطوط فتل
    start = int(np.searchsorted(t, ts - bw / 2))
    idx = np.arange(start, n)
    PL = 3
    runs = []
    for j in range(PL):
        ph = 2 * np.pi * turns * (t - t[start]) + 2 * np.pi * j / PL
        yy = amp * np.sin(ph) * m
        dep = np.cos(ph)
        cur = [idx[0]]
        for i in idx[1:]:
            if (dep[i] > 0) == (dep[cur[-1]] > 0):
                cur.append(i)
            else:
                cur.append(i)                         # نقطة مشتركة عشان مفيش فجوة
                runs.append((j, cur, yy, dep[cur[1]] > 0))
                cur = [i]
        if len(cur) > 1:
            runs.append((j, cur, yy, dep[cur[-1]] > 0))
    for front in (False, True):
        for j, cur, yy, fr in runs:
            if fr != front:
                continue
            mm = float(np.mean(m[cur]))
            if mm < 0.05:
                continue
            P_ = [pf(X[i], yy[i]) for i in cur]
            k_ = 1.0 if front else 0.55                       # الخلفي أغمق
            w0 = sw(wu) * mm ** 0.7
            col_d = interpolate_color(ManimColor("#3C132B"), ManimColor("#8C3A62"), k_)
            col_m = interpolate_color(ManimColor("#5E2142"), ManimColor("#C0638F"), k_)
            col_h = interpolate_color(ManimColor("#7A3558"), ManimColor("#F0B3D2"), k_)
            g.add(poly(P_, col_d, w0, 1.0))
            g.add(poly(P_, col_m, w0 * 0.68, 1.0))
            up = np.array([0.0, 0.20 * wu, 0.0])
            g.add(poly([p + up for p in P_], col_h, w0 * 0.2, 0.9 if front else 0.35))
            if front:                                          # خطوط الفتل: ألياف مائلة عبر الخيط
                for i in cur[1:-1:2]:
                    nrm = np.array([0.0, 1.0, 0.0])
                    q = pf(X[i], yy[i])
                    g.add(Line(q - nrm * wu * 0.32 * mm + np.array([-0.5 * wu * 0.35, 0, 0]),
                               q + nrm * wu * 0.32 * mm + np.array([0.5 * wu * 0.35, 0, 0]),
                               color="#4A1833", stroke_width=1.3, stroke_opacity=0.55).set_cap_style(CapStyleType.ROUND))
    # ---- زغب الصوف
    for j in range(fuzz_n // 2):
        tj = rng.uniform(ts + 0.05, 0.98)
        mj = float(_sm01((tj - (ts - bw / 2)) / bw))
        xj = x0 + (x1 - x0) * tj
        yj = rng.choice([-1, 1]) * amp * 0.9
        ang = rng.uniform(0.4, 1.2) * np.sign(yj)
        hl = rng.uniform(0.4, 0.9) * fuzz_len * 0.8
        g.add(Line(pf(xj, yj), pf(xj + hl * np.cos(ang) * np.sign(x1 - x0), yj + hl * np.sin(ang)),
                   color=FB_WOL[1], stroke_width=1.0, stroke_opacity=0.6 * mj).set_cap_style(CapStyleType.ROUND))
    return g


import functools
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

# ---------------------------------------------------------------- مولّد نسيج القطن/الصوف (بالكود بس — من غير صور خارجية)


def _tsm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _thex(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0


def _tmix(a, b, t):
    t = np.asarray(t)
    return a + (b - a) * (t[..., None] if t.ndim else t)


def _render_thread(W, H, r, lam, seed=3, xt_frac=0.52, n_fib=110, ss=3, fib_w=1.4, circ=False):
    """نسيج واقعي بالكود (من غير صور): صوف مغزول 3-ply بيندفع منه قطن منفوش كالدخان. بيرجّع RGBA uint8 (H, W, 4)."""
    rng = np.random.RandomState(seed)
    cy, xt = H / 2.0, W * xt_frac
    bw = max(W * 0.035, 8.0)                                       # بداية الغزل حادة (طرف مقطوع زي فوهة)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float64), np.arange(H, dtype=np.float64))
    m = _tsm((X - xt) / bw)
    k = 2 * np.pi / lam
    A = 1.05 * r
    HY = A + r                                                      # نص ارتفاع الغزل
    L = np.array([-0.30, -0.72, 0.62]); L /= np.linalg.norm(L)
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    dark, mid, lite = _thex('#35102B'), _thex('#A8467C'), _thex('#E697C0')
    blur = lambda a, s: ndi.gaussian_filter(a, s)
    lowN = blur(rng.randn(H, W), 9); lowN /= lowN.std() + 1e-9

    def aniso(angle, sx=4.5, sy=0.6):
        big = int(max(H, W) * 1.5)
        n_ = ndi.gaussian_filter(rng.randn(big, big).astype(np.float32), (sy, sx))
        n_ = ndi.rotate(n_, angle, reshape=False, order=1)
        y0, x0 = (big - H) // 2, (big - W) // 2
        c = n_[y0:y0 + H, x0:x0 + W]
        c = (c - c.mean()) / (c.std() + 1e-6)
        return np.clip(0.5 + 0.34 * c, 0, 1)
    fibA, fibB = aniso(-50), aniso(50)

    best = np.full((H, W), -1e9)
    wool = np.zeros((H, W, 3)); wa = np.zeros((H, W))
    rr = r * m ** 0.35
    for j in range(3):
        ph = k * X + 2 * np.pi * j / 3
        yc = cy + A * np.sin(ph) * m
        s = A * k * np.cos(ph) * m
        q = np.sqrt(1 + s * s)
        u = (Y - yc) / (rr * q + 1e-6)
        cover = (np.abs(u) < 1.0) & (rr > 1.2)
        nz = np.sqrt(np.clip(1 - u * u, 0, 1))
        depth = A * np.cos(ph) * m + nz * rr * 0.6
        tex = np.where(s > 0, fibA, fibB) * (0.92 + 0.08 * np.clip(0.5 + 0.4 * lowN, 0, 1))
        N = np.stack([s * u * 0.15 / q, u, nz], -1)
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        diff = np.clip(0.5 + 0.5 * (N @ L), 0, 1) ** 1.3
        spec = np.clip(N @ Hv, 0, 1) ** 28
        shade = (0.20 + 0.85 * diff) * (0.30 + 0.70 * nz ** 0.9)
        groove = np.clip((1 - np.abs(u)) * rr * q / (0.16 * r + 1), 0, 1)
        shade *= 0.35 + 0.65 * groove ** 0.8
        shade *= 0.72 + 0.28 * (0.5 + 0.5 * np.cos(ph))
        v = np.clip(shade * (0.55 + 0.75 * tex), 0, 1.1)
        col = np.where((v < 0.5)[..., None], _tmix(dark, mid, np.clip(v * 2, 0, 1)), _tmix(mid, lite, np.clip((v - 0.5) * 2, 0, 1)))
        col = col + (spec * 0.05 * tex)[..., None]
        edge = np.clip((1 - np.abs(u)) * rr * q / (5.0 + 2.5 * np.clip(lowN, -1, 1)), 0, 1)
        upd = cover & (depth > best)
        best = np.where(upd, depth, best)
        wool = np.where(upd[..., None], col, wool)
        wa = np.where(upd, edge, wa)
    wa = blur(np.clip(wa, 0, 1), 1.1)

    # ---- قطن منفوش كدخان بيندفع من طرف الغزل (عريض عند الفوهة وبيتّسع ويتبدد ناحية الشمال)
    def fbm(sig_list, w_list):
        acc = np.zeros((H, W))
        for sg, wt in zip(sig_list, w_list):
            n_ = blur(rng.randn(H, W), sg)
            acc += wt * n_ / (n_.std() + 1e-9)
        return acc / sum(w_list)
    F = fbm([46, 22, 11, 5.5, 2.6], [1.0, 0.9, 0.7, 0.45, 0.25])
    F2 = fbm([30, 12, 5], [1.0, 0.7, 0.4])
    d = np.clip((xt - X) / max(xt, 1), 0, 1.5)                    # بُعد عن الفوهة
    sg_y = HY * 0.96 * (1 + 0.10 * F2)
    env = np.exp(-((Y - cy) / np.maximum(sg_y, 4)) ** 4) * _tsm((xt + bw - X) / (bw * 1.5) + 0.6)
    env *= _tsm((X - W * (0.0 + 0.012 * np.clip(F2, -1, 1))) / (W * 0.03)) * _tsm((cy - np.abs(Y - cy)) / (0.14 * H))
    dens = env * (0.62 + 0.75 * np.clip(0.5 + 0.5 * F, 0, 1))
    ac = _tsm((dens - 0.20) / 0.50)
    Fb = blur(F, 4.5)
    gy, gx = np.gradient(Fb)
    light = np.clip(0.5 - 5.0 * (gx * -0.4 + gy * -0.9) / (np.abs(gx).max() + np.abs(gy).max() + 1e-9), 0, 1)
    br = np.clip(0.68 + 0.26 * light + 0.16 * np.clip(F, -1.5, 1.5) / 1.5 + 0.10 * np.clip(F2, -1.5, 1.5) / 1.5, 0, 1.0)
    cl = _tmix(_thex('#B9C0C5'), _thex('#FFFFFF'), np.clip(br, 0, 1) ** 1.1)
    cloud_pm = cl * ac[..., None]

    # ---- ألياف رفيعة فوق السحابة (PIL مع supersample)
    Ws, Hs = W * ss, H * ss
    rgb_im = Image.new('RGB', (Ws, Hs), (0, 0, 0)); a_im = Image.new('L', (Ws, Hs), 0)
    dr, da = ImageDraw.Draw(rgb_im), ImageDraw.Draw(a_im)
    cream = [_thex(c) for c in ('#F4EBD0', '#FFF9E6', '#E8DCB8', '#FBF3DA', '#EADFBF', '#FFFDF2', '#EFE4C4')]

    def poly(pts, col, wd):
        P = [(float(x) * ss, float(y) * ss) for x, y in pts]
        c = tuple(int(255 * v) for v in np.clip(col, 0, 1))
        w = max(1, int(round(wd * ss)))
        dr.line(P, fill=c, width=w, joint='curve'); da.line(P, fill=255, width=w, joint='curve')
    for f in range(n_fib):
        xa = xt - rng.uniform(0.05, 0.20) * W
        xb = xt + rng.uniform(0.0, 0.5) * bw
        xx = np.linspace(xa, xb, 60)
        dd = np.clip((xt - xx) / max(xt, 1), 0, 1)
        yb = rng.randn() * HY * 0.50
        yy = cy + (yb * (1 + 1.3 * dd)) + rng.uniform(0.05, 0.22) * r * np.sin(xx * rng.uniform(0.006, 0.016) + rng.uniform(0, 6.28)) * (0.4 + dd)
        poly(np.stack([xx, yy], -1), cream[f % 7] * rng.uniform(0.8, 1.05), max(0.7, fib_w * rng.uniform(0.5, 1.0) * (r / 70)))
    fr = np.asarray(rgb_im.resize((W, H), Image.BOX), float) / 255.0
    fa = np.asarray(a_im.resize((W, H), Image.BOX), float) / 255.0
    fa_s = fa * 0.30
    cot_pm = fr * 0.30 + cloud_pm * (1 - fa_s[..., None])
    cot_a = np.clip(fa_s + ac * (1 - fa_s), 0, 1)

    # ---- زغب الصوف على الحواف + شعيرات عند الفوهة
    rgb2 = Image.new('RGB', (Ws, Hs), (0, 0, 0)); a2 = Image.new('L', (Ws, Hs), 0)
    dr, da = ImageDraw.Draw(rgb2), ImageDraw.Draw(a2)
    for f in range(int(n_fib * 3)):
        x0 = rng.uniform(xt + bw * 0.2, W * 0.99)
        side = rng.choice([-1, 1])
        y0 = cy + side * HY * rng.uniform(0.80, 1.0)
        ang = side * rng.uniform(0.3, 1.2)
        ln = rng.uniform(0.08, 0.38) * r
        sg = rng.choice([-1, 1])
        t = np.linspace(0, 1, 6)
        pts = np.stack([x0 + sg * ln * np.cos(ang) * t, y0 + ln * np.sin(ang) * t], -1)
        poly(pts, np.clip(_tmix(_thex('#F6C3DC'), _thex('#C0638F'), rng.uniform(0, 0.5)), 0, 1), max(0.8, 0.9 * (r / 70)))
    hr = np.asarray(rgb2.resize((W, H), Image.BOX), float) / 255.0
    ha = np.asarray(a2.resize((W, H), Image.BOX), float) / 255.0

    # ---- دمج: سحابة/ألياف ← زغب ← صوف
    pm = cot_pm * (1 - ha[..., None]) + hr
    a = np.clip(cot_a * (1 - ha) + ha, 0, 1)
    pm = wool * wa[..., None] + pm * (1 - wa[..., None])
    a = wa + a * (1 - wa)
    fade = _tsm(X / (W * 0.012)) * _tsm((W - X) / (W * 0.014))
    out = np.zeros((H, W, 4))
    out[..., :3] = np.clip(pm / np.maximum(a, 1e-4)[..., None], 0, 1)
    out[..., 3] = np.clip(a * fade, 0, 1)
    if circ:                                                        # قصّ دائري (العدسة) عشان القطن يوصل لحافة الإطار بالظبط
        dist = np.hypot(X - W / 2, Y - H / 2) / (W / 2)
        out[..., 3] *= 1 - _tsm((dist - 0.99) / 0.012)
    return (out * 255).astype(np.uint8)




@functools.lru_cache(maxsize=4)
def _thread_tex(kind):
    """kind='lens' (العدسة) أو 'strip' (الخيط تحت). بيتولّد مرة واحدة ويتخزّن في الذاكرة."""
    if kind == "lens":
        return _render_thread(1400, 700, 105, 420, seed=3, xt_frac=0.485, n_fib=26, circ=True)
    return _render_thread(2400, 260, 34, 190, seed=11, n_fib=14, fib_w=1.0)


_HERE = os.path.dirname(os.path.abspath(__file__))


def _make_fabric(O, u, accent, labels=("خيط قطن", "خيط صوف")):
    """خيط بيتحول من قطن لصوف (صور واقعية متولدة بـ make_thread_texture.py) + عدسة مكبّرة فوق بتكشف نقطة التحول."""
    s = u / 0.5
    R = 1.10 * s
    L = O + np.array([0.0, 1.80 * s, 0.0])
    P = lambda x, y: O + np.array([x * s, y * s, 0.0])

    # ---- صور النسيج (PNG شفاف) — بتتضاف مع التوهج عشان تفضل برا حساب الحجم
    lens_img = ImageMobject(_thread_tex("lens").copy()).set_width(2.0 * R).move_to(L).set_z_index(12.5)
    strip_img = ImageMobject(_thread_tex("strip").copy()).set_width(2.84 * s).move_to(P(0, 0)).set_z_index(11.9)
    glow = Group(soft_glow(L, R * 1.9, C_WOOL, layers=16, peak=0.05),
                 soft_glow(L, R * 1.1, GOLD, layers=12, peak=0.08),
                 lens_img, strip_img)

    # ---- العدسة
    disc = Circle(radius=R, stroke_width=0, fill_color="#0D0A07", fill_opacity=0.96).move_to(L)
    seam_glow = soft_glow(L, 0.5 * R, GOLD_BRIGHT, layers=12, peak=0.08)
    ring = VGroup(Circle(radius=R + 0.09 * s, stroke_color=GOLD, stroke_width=1.6, stroke_opacity=0.35, fill_opacity=0).move_to(L),
                  Circle(radius=R, stroke_color=GOLD_BRIGHT, stroke_width=3.8, stroke_opacity=0.95, fill_opacity=0).move_to(L))
    lens = VGroup(disc, seam_glow, ring)

    # ---- الخيط تحت: مستطيل شفاف بيمثّل مكان الصورة في حساب الحجم
    strip_box = Rectangle(width=2.84 * s, height=0.34 * s, stroke_width=0, fill_opacity=0).move_to(P(0, 0))
    node = glow_dot(P(0, 0), scale=0.7, color=GOLD_BRIGHT)
    pulls = VGroup(glow_arrow(P(-1.355, 0), P(-1.615, 0), "#F6F2E8", 6, "#F6F2E8", tip_ratio=0.98),
                   glow_arrow(P(1.355, 0), P(1.615, 0), C_WOOL, 6, C_WOOL, tip_ratio=0.98)).set_z_index(12.1)
    focus = RoundedRectangle(corner_radius=0.08, width=0.80 * s, height=0.56 * s, stroke_color=GOLD_BRIGHT,
                             stroke_width=2.2, stroke_opacity=0.9, fill_opacity=0).move_to(P(0, 0))
    zoom = VGroup(*[DashedLine(L + R * np.array([np.cos(a), np.sin(a), 0]), P(sx, 0.30), dash_length=0.08,
                               color=GOLD_LIGHT, stroke_width=2.0, stroke_opacity=0.65)
                    for a, sx in ((np.radians(-125), -0.40), (np.radians(-55), 0.40))])

    # ---- شارات الاسم
    chips = VGroup()
    for lab, cx, col, ca in ((labels[0], -0.74, C_COTTON, "#FFFFFF"), (labels[1], 0.74, C_WOOL, "#FFD3E8")):
        t = solid_text(lab, 0.95 * s, color_a=ca, color_b=col, glow=col)
        box = RoundedRectangle(corner_radius=0.13, width=t.width + 0.34, height=t.height + 0.24, stroke_color=col,
                               stroke_width=2.2, fill_color="#14100A", fill_opacity=0.92)
        g = VGroup(box, t)
        t.move_to(box)
        chips.add(g.move_to(P(cx, -0.66)))

    hero = layer([zoom, lens, strip_box, node, focus, chips], 12)
    ring_top = ring[1].copy().set_z_index(12.8)  # الإطار فوق صورة القطن عشان يقص أي زيادة
    glow.add(pulls, ring_top)
    return glow, VGroup(), VGroup(hero, pulls.copy().set_opacity(0))


def build_short_fabric(scene, badge, lines, labels=("خيط قطن", "خيط صوف"), cta=None, accent=COPPER_TERRA):
    make = lambda O, u, acc: _make_fabric(O, u, acc, labels)
    build_short(scene, badge, lines, make, cta=cta, accent=accent, u0=0.5, grid_step=0.44)


# =============================================================== شورت 06: صفرين شكلهم واحد ومعناهم الهندسي مختلف
@functools.lru_cache(maxsize=2)
def _zero_tex(kind):
    return _render_zero(kind)


def _render_zero(kind, Nw=1100, Nh=1800, a=400.0, b=680.0, seed=5):
    from scipy.ndimage import gaussian_filter
    """صفر زجاجي مصنوع بالكود: حلقة معدنية بيضاوية + داخلها عالم مختلف.
    kind='origin' (ذهبي + شبكة هادية + موجات حوالين نقطة الأصل) أو 'collapse' (أحمر + خطوط بتنهار ناحية الذيل)."""
    rng = np.random.default_rng(seed)

    def sm(x):
        x = np.clip(x, 0, 1)
        return x * x * (3 - 2 * x)

    def hx(h):
        h = h.lstrip("#")
        return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

    ys, xs = np.mgrid[0:Nh, 0:Nw].astype(np.float32)
    x = xs - Nw / 2.0
    y = ys - Nh / 2.0
    rho = np.sqrt((x / a) ** 2 + (y / b) ** 2)
    gr = np.sqrt((x / a ** 2) ** 2 + (y / b ** 2) ** 2) / np.maximum(rho, 1e-4)      # |grad rho|
    dpx = (rho - 1.0) / np.maximum(gr, 1e-6)                                        # مسافة بالبكسل من الحافة الخارجية
    rin = 0.80
    outer = sm(0.5 - dpx / 1.6)
    ring_w = (1.0 - rin)
    t = np.clip((rho - rin) / ring_w, 0, 1)
    ring = outer * (rho >= rin - 0.004)

    if kind == "origin":
        dark, mid, lit, tint = hx("#3D2706"), hx("#F2C14E"), hx("#FFF2C8"), hx("#4FD6C8")
        halo_c = hx("#F2C14E")
    else:
        dark, mid, lit, tint = hx("#4A0D07"), hx("#FF5A33"), hx("#FFE0B8"), hx("#FF6A45")
        halo_c = hx("#FF5A3A")

    # ---- حلقة أنبوبية بإضاءة
    s_ = 2 * t - 1
    nzr = np.sqrt(np.clip(1 - s_ ** 2, 0, 1))
    rx, ry = (x / a ** 2), (-y / b ** 2)
    rn = np.maximum(np.sqrt(rx ** 2 + ry ** 2), 1e-9)
    rx, ry = rx / rn, ry / rn
    Lv = np.array([-0.55, 0.60, 0.58]); Lv /= np.linalg.norm(Lv)
    diff = np.clip(s_ * (rx * Lv[0] + ry * Lv[1]) + nzr * Lv[2], 0, 1)
    spec = diff ** 26
    c = dark + (mid - dark) * (diff[..., None] ** 1.25) + lit * (0.85 * spec[..., None])
    noise = gaussian_filter(rng.standard_normal((Nh, Nw)).astype(np.float32), 1.0)
    c = c * (1 + 0.05 * noise[..., None])
    c = c + lit * (np.exp(-np.abs(dpx) / 2.2) * 0.35)[..., None]                       # خيط لمعة على الحافة الخارجية
    # ---- لمسة فنية: علامات محفورة زي إطار ساعة + أخدود في النص + لمعة نجمية
    th = np.arctan2(y / b, x / a)
    NT = 72
    vt = th / (2 * np.pi) * NT
    ft = np.abs(vt - np.round(vt))
    major = (np.round(vt).astype(np.int64) % 6) == 0
    tick_w = np.where(major, 3.2, 2.2)
    tick = np.clip(tick_w + 0.5 - ft * (2 * np.pi * np.sqrt((x) ** 2 + (y) ** 2 + 1e-6) / NT), 0, 1)
    band = np.where(major, (t > 0.12) & (t < 0.88), (t > 0.28) & (t < 0.72)) & (rho >= rin)
    engr = tick * band
    groove = np.clip(1.0 - np.abs(t - 0.5) / 0.018, 0, 1) * (rho >= rin)
    c = c * (1 - 0.82 * engr[..., None]) + lit * (0.45 * engr * np.clip(diff, 0, 1))[..., None]
    c = c * (1 - 0.6 * groove[..., None])
    gx0, gy0 = -0.60 * a * 0.93, -0.62 * b * 0.93
    gdx, gdy = x - gx0, y - gy0
    glint = np.exp(-(gdx ** 2 + gdy ** 2) / (2 * 9.0 ** 2)) + 0.8 * np.exp(-(gdx / 2.6) ** 2 - (gdy / 58.0) ** 2) + 0.8 * np.exp(-(gdx / 58.0) ** 2 - (gdy / 2.6) ** 2)
    c = c + hx("#FFFFFF") * (np.clip(glint, 0, 1) * (rho >= rin - 0.02))[..., None] * 0.9
    ring_col = c

    # ---- الداخل (زجاج داكن + محتوى)
    inner = np.clip((rin - rho) / (1.6 / min(a, b)), 0, 1)
    inner = sm(inner * 1.0)
    base = np.array([0.020, 0.018, 0.024], np.float32)
    vign = np.clip(1 - rho / rin, 0, 1)
    col_in = base + tint * 0.10 * (vign[..., None] ** 1.6)
    if kind == "origin":
        g = 118.0
        gx = np.abs((x / g) - np.round(x / g)) * g
        gy = np.abs((y / g) - np.round(y / g)) * g
        grid = np.maximum(np.clip(1.0 + 0.5 - gx, 0, 1), np.clip(1.0 + 0.5 - gy, 0, 1))
        axes = np.maximum(np.clip(1.8 + 0.5 - np.abs(x), 0, 1), np.clip(1.8 + 0.5 - np.abs(y), 0, 1))
        r = np.sqrt(x ** 2 + y ** 2)
        rip = np.zeros_like(r)
        for k in (1, 2, 3, 4):
            rip = np.maximum(rip, np.clip(1.4 + 0.5 - np.abs(r - 92 * k) / 1.0, 0, 1) * (1.0 - 0.18 * k))
        fade = 1 - sm((rho - 0.40) / 0.40)
        ticks = np.zeros_like(r)
        for k in range(-3, 4):
            if k:
                ticks = np.maximum(ticks, np.clip(1.4 + 0.5 - np.abs(x - k * g), 0, 1) * (np.abs(y) < 9))
                ticks = np.maximum(ticks, np.clip(1.4 + 0.5 - np.abs(y - k * g), 0, 1) * (np.abs(x) < 9))
        content = (grid * 0.34 + axes * 0.85 + ticks * 1.0) * fade
        col_in = col_in + tint * content[..., None] + hx("#F2C14E") * (rip * fade * 0.85)[..., None]
        core = np.exp(-(r / 110.0) ** 2)
        col_in = col_in + hx("#FFD87A") * (core * 0.20)[..., None]
    else:
        px_, py_ = -0.28 * a, 0.32 * b                           # ذيل المتجه
        xr, yr = x - px_, y - py_
        r = np.sqrt(xr ** 2 + yr ** 2)
        ang = np.arctan2(yr, xr)
        K = 44
        v = ang / (2 * np.pi) * K
        f = np.abs(v - np.round(v))
        arc = f * (2 * np.pi / K) * np.maximum(r, 1) 
        ray = np.clip(1.0 + 0.5 - arc, 0, 1) * (0.55 + 0.45 * np.sin(r / 16.0 - 0.0)) * np.clip(r / 70, 0, 1)
        fade = (1 - sm((r - 80) / 520.0))
        tealc = hx("#4FD6C8")
        col_in = col_in + tealc * (ray * fade * 0.85)[..., None]
        core = np.exp(-(r / 130.0) ** 2)
        col_in = col_in + hx("#FF8A5C") * (core * 0.40)[..., None] + hx("#FFE2B0") * (np.exp(-(r / 38.0) ** 2) * 0.5)[..., None]
        for k in (1, 2, 3):
            col_in = col_in + tealc * (np.clip(1.6 + 0.5 - np.abs(r - 85 * k * 1.7) / 1.0, 0, 1) * 0.30 * fade)[..., None]
    # انعكاس زجاج
    refl = np.exp(-(((x + 0.28 * a) / (0.30 * a)) ** 2 + ((y + 0.46 * b) / (0.30 * b)) ** 2)) * 0.10
    col_in = col_in + refl[..., None]
    # ظل داخلي بلون الحلقة
    inner_glow = np.exp(-np.maximum(rin - rho, 0) / 0.035) * (rho < rin)
    col_in = col_in + (mid * 0.55)[None, None, :] * inner_glow[..., None] * 0.55

    rim_t = np.exp(-np.abs(rho - (rin - 0.012)) / 0.010) * (rho < rin)               # خط تركواز مضيء على الحافة الداخلية للصفرين
    col_in = col_in + hx("#4FD6C8") * (rim_t * 0.70)[..., None]
    if kind != "origin":
        col_in = col_in + hx("#4FD6C8") * (np.exp(-((x + 0.30 * a) ** 2 + (y - 0.20 * b) ** 2) / (2 * (0.5 * a) ** 2)) * 0.05)[..., None]
    inside_m = (rho < rin).astype(np.float32)
    in_edge = sm((rin - rho) / 0.006)
    rgb = ring_col * ring[..., None] * (1 - inner[..., None]) + col_in * inner[..., None]
    alpha = np.clip(ring * (1 - inner) + inner * outer, 0, 1)
    # هالة برا الصفر
    halo = gaussian_filter(outer, 30) * (1 - outer)
    rgb = rgb + halo_c * (halo[..., None] * 0.55) * (1 - alpha[..., None])
    alpha = np.clip(alpha + halo * 0.45, 0, 1)
    return (np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype(np.uint8)




def _vec(a, b, col, wd=7, op=1.0, TL=0.22, TW=0.09):
    """سهم مبني يدوي: جسم + رأس مثلث على استقامته بالظبط (بدون سقف سمك)."""
    a, b = np.array(a, float), np.array(b, float)
    ln = np.linalg.norm(b - a)
    d = (b - a) / max(ln, 1e-6)
    TL = min(TL, 0.55 * ln)
    nrm = np.array([-d[1], d[0], 0.0])
    base = b - d * TL
    pts = [b, base + nrm * TW * TL / 0.22, base - nrm * TW * TL / 0.22]
    g = VGroup()
    for k_, o_ in ((3.0, 0.07), (1.8, 0.14)):
        g.add(Line(a, base + d * 0.02, color=col, stroke_width=wd * k_, stroke_opacity=op * o_))
    g.add(Line(a, base + d * 0.02, color=col, stroke_width=wd, stroke_opacity=op))
    g.add(Polygon(*pts, stroke_color=col, stroke_width=1.0, stroke_opacity=op, fill_color=col, fill_opacity=op))
    return g


def _make_zeros(O, u, accent, labels=("نقطة الأصل", "انهيار المتجه"), rtl=True):
    """صفرين بيضاويين (زي رقم 0): الأول جواه نقطة الأصل الثابتة، والتاني جواه متجه بينهار للصفر (×0). بينهم ≠ والتسمية تحت كل واحد."""
    s = u / 0.5
    A, B = 0.80 * s, 1.36 * s
    dx, cyo = 1.20 * s, 0.25 * s
    sgn = 1 if rtl else -1                                   # RTL: الأصل على اليمين (القراءة من اليمين)
    cO = O + np.array([sgn * dx, cyo, 0.0])
    cC = O + np.array([-sgn * dx, cyo, 0.0])
    k = (2 * A) / 800.0                                      # أبعاد البيكسل → وحدات Manim
    imgs = []
    for kind, cc in (("origin", cO), ("collapse", cC)):
        im = ImageMobject(_zero_tex(kind).copy()).set_width(1100 * k).move_to(cc).set_z_index(11.9)
        imgs.append(im)
    glow = Group(soft_glow(cO, A * 2.4, GOLD, layers=14, peak=0.07), soft_glow(cC, A * 2.4, RIFT, layers=14, peak=0.08), *imgs)
    box = Rectangle(width=2 * (dx + A), height=2 * B, stroke_width=0, fill_opacity=0).move_to(O + np.array([0.0, cyo, 0.0]))
    hero = VGroup(box)

    # ---- الأصل: نقطة ذهبية متوهجة في النص
    for cc_, col_ in ((cO, GOLD), (cC, "#FF6A45")):                       # إطار خارجي رفيع حوالين كل صفر
        hero.add(Ellipse(width=2 * A * 1.09, height=2 * B * 1.045, stroke_color=col_, stroke_width=1.6,
                         stroke_opacity=0.40, fill_opacity=0).move_to(cc_))
    hero.add(glow_dot(cO, scale=1.1, color=GOLD_BRIGHT))

    # ---- الانهيار: المتجه v بيتصغّر ×0 لحد ما يبقى نقطة في الذيل
    P0 = cC + np.array([-0.28 * A, -0.32 * B, 0.0])
    dv = np.array([np.cos(np.radians(52)), np.sin(np.radians(52)), 0.0])
    Lf = 1.12 * s
    for fr, op_, wd_ in ((1.0, 0.30, 6), (0.64, 0.50, 7), (0.38, 0.75, 8), (0.17, 1.0, 8)):
        col = IVORY_WHITE if fr < 0.2 else RIFT
        hero.add(_vec(P0, P0 + dv * Lf * fr, col, wd_, op_, TL=0.24 * (0.5 + fr * 0.5), TW=0.10))
    hero.add(glow_dot(P0, scale=0.9, color=GOLD_BRIGHT))
    # ---- علامة ≠ بين الصفرين
    ne = MathTex(r"\neq", tex_template=mach_math_template, font_size=52, color=GOLD_BRIGHT)
    stroked(ne, width=7)
    ne.move_to(O + np.array([0.0, cyo, 0.0]))
    hero.add(soft_glow(ne.get_center(), 0.40 * s, GOLD_BRIGHT, layers=8, peak=0.10), ne)

    # ---- شارات الأسماء تحت كل صفر
    chips = VGroup()
    for lab, cc, col, ca in ((labels[0], cO, "#F2C14E", "#FFE08A"), (labels[1], cC, "#FF6A45", "#FFD3C2")):
        tt = solid_text(lab, 0.85 * s, color_a=ca, color_b=col, glow=col)
        bx = RoundedRectangle(corner_radius=0.13, width=tt.width + 0.34, height=tt.height + 0.24, stroke_color=col,
                              stroke_width=2.2, fill_color="#14100A", fill_opacity=0.92)
        gg = VGroup(bx, tt)
        tt.move_to(bx)
        gg.move_to([cc[0], cyo + O[1] - B - 0.44, 0.0])
        chips.add(gg)
    hero.add(chips)

    # ---- المعادلة تحت كل شارة: الصفر لون، v لون، والعملية (+ أو ×) لون تالت
    for op, cc, gl in ((r"+", cO, GOLD), (r"\times", cC, "#FF6A45")):
        eqn = MathTex("0", op, r"\mathbf{v}", tex_template=mach_math_template, font_size=38)
        for sm_, col_ in zip(eqn, (GOLD_BRIGHT, "#4FD6C8", COPPER_TERRA)):
            sm_.set_color(col_)
        stroked(eqn, width=6)
        eqn.move_to([cc[0], cyo + O[1] - B - 0.44 - 0.56 * s, 0.0])
        hero.add(soft_glow(eqn.get_center(), 0.42 * s, gl, layers=10, peak=0.09), eqn)
    return glow, VGroup(), layer([hero], 12)


def build_short_zeros(scene, badge, lines, labels=("نقطة الأصل", "انهيار المتجه"), rtl=True, cta=None, accent=COPPER_TERRA):
    make = lambda O, u, acc: _make_zeros(O, u, acc, labels, rtl)
    build_short(scene, badge, lines, make, cta=cta, accent=accent, u0=0.5, grid_step=0.44)


# =============================================================== شورت 07: النملة والديناصور (مقياس v → 3v واحد)
@functools.lru_cache(maxsize=2)
def _creature_tex(kind):
    return _render_creature(kind)[0]          # الصورة بس (من غير معلومات القص)


def _render_creature(kind, ss=2):
    """ديناصور (سوروبود) ونملة بخامات واقعية، كله بالكود: قناع تشريحي → حقل ارتفاع أنبوبي (distance transform) + نتوءات حراشف (Voronoi)
    → إضاءة Blinn-Phong + إغلاق محيطي + ألوان (countershading/خطوط ظهرية للديناصور، كيتين لامع للنملة).
    بيرجّع (rgba uint8 مقصوص على الشكل بهامش 40px، (w,h,margin))."""
    from scipy import ndimage as ndi
    from scipy.ndimage import gaussian_filter, distance_transform_edt, maximum_filter
    from scipy.spatial import cKDTree
    S = ss
    W, H = (1200, 720) if kind == "dino" else (900, 560)
    rng = np.random.default_rng(11 if kind == "dino" else 4)

    def newmask():
        im = Image.new("L", (W * S, H * S), 0)
        return im, ImageDraw.Draw(im)

    def ell(dr, cx, cy, rx, ry, rot=0.0):
        t = np.linspace(0, 2 * np.pi, 140)
        x = rx * np.cos(t); y = ry * np.sin(t)
        c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
        dr.polygon([((cx + c * a - s * b) * S, (cy + s * a + c * b) * S) for a, b in zip(x, y)], fill=255)

    def circ(dr, cx, cy, r):
        dr.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)

    def bez(dr, P0, P1, P2, w0, w1, n=240):
        for t in np.linspace(0, 1, n):
            p = (1 - t) ** 2 * np.array(P0) + 2 * (1 - t) * t * np.array(P1) + t ** 2 * np.array(P2)
            circ(dr, p[0], p[1], (w0 + (w1 - w0) * t) / 2)

    def tap(dr, x0, y0, x1, y1, w0, w1, n=80):
        for t in np.linspace(0, 1, n):
            circ(dr, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (w0 + (w1 - w0) * t) / 2)

    lines = Image.new("L", (W * S, H * S), 0)
    ld = ImageDraw.Draw(lines)

    def ln(pts, w=3, v=255):
        ld.line([(x * S, y * S) for x, y in pts], fill=v, width=int(w * S), joint="curve")

    main, md = newmask()
    far, fd = newmask()
    if kind == "dino":
        # جسم + كتف + رقبة S + رأس بفك + ذيل طويل
        ell(md, 575, 412, 285, 138, -2)
        ell(md, 420, 372, 130, 112, -8)
        bez(md, (370, 372), (262, 300), (178, 168), 150, 64)
        bez(md, (178, 168), (156, 128), (156, 108), 64, 46)
        pts = [(48, 114), (54, 100), (74, 90), (96, 76), (118, 66), (146, 62), (170, 74), (180, 100), (172, 128), (150, 140),
               (112, 138), (74, 132), (54, 126)]                          # جمجمة سوروبود: خطم منحدر + جمجمة عميقة + فك
        md.polygon([(x * S, y * S) for x, y in pts], fill=255)
        bez(md, (830, 388), (985, 424), (1160, 585), 128, 5)
        for (x, w0, w1), dr in (((478, 98, 54), fd), ((796, 118, 70), fd), ((398, 106, 60), md), ((708, 124, 76), md)):
            tap(dr, x, 462, x + 5, 622, w0, w1)
            ell(dr, x + 12, 630, w1 * 0.80, 17)
            for k in (-1, 0, 1):                                         # أصابع القدم
                circ(dr, x + 12 + k * w1 * 0.40 - 8, 638, 11)
        # تفاصيل: فم، منخار، ثنيات رقبة، أظافر
        ln([(50, 122), (80, 120), (112, 118), (146, 118), (172, 112)], 3)       # خط الفم
        ld.ellipse([84 * S, 80 * S, 100 * S, 88 * S], fill=190)               # فتحة الأنف
        ln([(120, 74), (136, 70), (152, 72)], 2, 120)                            # حاجب
        for k in range(6):                                                     # أسنان صغيرة
            xk = 56 + k * 8
            ln([(xk, 121), (xk + 1, 126)], 2, 190)
        ln([(160, 98), (170, 112)], 2, 110)                                    # حد الخد
        for k in range(7):
            x0 = 250 + k * 22
            ln([(x0, 320 - k * 18), (x0 + 38, 300 - k * 17)], 2, 140)
    else:
        circ(md, 0, 0, 0)
        ell(md, 205, 258, 76, 64, -8)                                   # الرأس
        bez(md, (148, 292), (122, 308), (100, 336), 24, 7, 90)          # فك
        bez(md, (166, 304), (150, 322), (128, 346), 22, 7, 90)
        bez(md, (172, 208), (138, 150), (96, 126), 12, 8, 90)           # قرن استشعار 1 (عضد + سوط)
        bez(md, (96, 126), (60, 120), (36, 152), 8, 4, 70)
        bez(md, (210, 204), (206, 140), (176, 90), 12, 8, 90)
        bez(md, (176, 90), (150, 60), (112, 62), 8, 4, 70)
        ell(md, 322, 248, 58, 50, -6)                                   # الصدر الأمامي (نتوء)
        ell(md, 392, 252, 80, 50, -4)
        ell(md, 478, 268, 24, 28, 0)                                    # عنق الخصر
        ell(md, 512, 254, 22, 40, 0)
        ell(md, 652, 288, 152, 104, 6)                                  # البطن
        bez(md, (780, 300), (830, 316), (868, 340), 70, 8, 120)         # الطرف
        legs = [((305, 292), (232, 352), (186, 452), (160, 530)), ((360, 298), (352, 378), (330, 452), (342, 528)),
                ((424, 300), (480, 360), (524, 452), (552, 530))]
        for (a, b, c, d), off in [(l, 0) for l in legs] + [(tuple((x + 30, y - 4) for x, y in l), 1) for l in legs]:
            dr = md if off == 0 else fd
            tap(dr, a[0], a[1], b[0], b[1], 20, 14)
            tap(dr, b[0], b[1], c[0], c[1], 14, 10)
            tap(dr, c[0], c[1], d[0], d[1], 9, 5)
        ln([(468, 262), (468, 290)], 3)                                  # خطوط تقسيم
        ln([(496, 220), (502, 290)], 3)
        ln([(540, 262), (545, 306)], 3)
        for k in range(5):
            xk = 560 + k * 52
            ln([(xk, 200 + abs(k - 2) * 8), (xk + 8, 300), (xk + 2, 380 - abs(k - 2) * 8)], 2, 130)
        ln([(280, 258), (282, 300)], 2, 150)

    near_only = np.asarray(main.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    main.paste(far, (0, 0), far)
    mk = np.asarray(main.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    farm = np.asarray(far.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    L_ = np.asarray(lines.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    nearmask = np.asarray(main.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0

    # ---- حقل ارتفاع أنبوبي
    binm = mk > 0.5
    d = distance_transform_edt(binm).astype(np.float32)
    RS = 61 if kind == "dino" else 29
    Rl = np.maximum(maximum_filter(d, size=RS), 2.5)
    q = np.clip(d / Rl, 0, 1)
    h = Rl * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1))
    h = gaussian_filter(h, 2.0)
    # ---- نتوءات حراشف (Voronoi)
    sp = 12.0 if kind == "dino" else 9.0
    gxs = np.arange(0, W + sp, sp); gys = np.arange(0, H + sp, sp)
    pts = np.array([(x + rng.uniform(-0.45, 0.45) * sp, y + rng.uniform(-0.45, 0.45) * sp) for y in gys for x in gxs])
    tree = cKDTree(pts)
    yy, xx = np.mgrid[0:H, 0:W]
    sel = binm
    qpts = np.stack([xx[sel], yy[sel]], -1).astype(np.float32)
    dd, ii = tree.query(qpts, k=2)
    f1, f2 = dd[:, 0], dd[:, 1]
    edge = np.clip((f2 - f1) / (0.42 * sp), 0, 1)
    cellv = np.zeros((H, W), np.float32); cellid = np.zeros((H, W), np.float32); bump = np.zeros((H, W), np.float32)
    bump[sel] = edge ** 0.6
    cellid[sel] = (np.sin(ii[:, 0] * 12.9898) * 43758.5453) % 1.0
    amp = (1.6 if kind == "dino" else 0.9)
    ht = h + amp * bump
    gy, gx = np.gradient(ht)
    nzv = 1.0 / np.sqrt(1 + gx ** 2 + gy ** 2)
    nx, ny = -gx * nzv, gy * nzv
    Lv = np.array([-0.52, 0.55, 0.65]); Lv /= np.linalg.norm(Lv)
    dif = np.clip(nx * Lv[0] + ny * Lv[1] + nzv * Lv[2], 0, 1)
    Hh = Lv + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    sp_ = np.clip(nx * Hh[0] + ny * Hh[1] + nzv * Hh[2], 0, 1)
    ao = np.clip(1 - (gaussian_filter(h, 10) - h) * (0.030 if kind == "dino" else 0.05), 0.45, 1.0)
    rim = np.clip(1 - nzv, 0, 1) ** 2

    def hx(hh):
        hh = hh.lstrip("#")
        return np.array([int(hh[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

    if kind == "dino":
        back, belly, dark = hx("#B0782A"), hx("#E7CF94"), hx("#3A2308")
        cs = np.clip(0.5 + 1.6 * ny, 0, 1)[..., None]                     # countershading: الظهر أغمق والبطن أفتح
        base = back + (belly - back) * (1 - cs) ** 1.4
        stripes = np.clip(np.sin(xx * 0.052 + yy * 0.012 + 0.7 * np.sin(yy * 0.02)) * 2.2 - 0.9, 0, 1) * np.clip(ny + 0.35, 0, 1)
        base = base * (1 - 0.62 * stripes[..., None]) + dark * (0.62 * stripes[..., None])
        base = base * (0.88 + 0.24 * cellid[..., None]) * (1 + 0.0)
        shade = (0.20 + 0.95 * dif)[..., None]
        col = base * shade * ao[..., None] + (0.20 * sp_ ** 22)[..., None] + hx("#FFD58A") * (0.22 * rim)[..., None]
        col = col * (1 - 0.55 * L_[..., None])
        # عين
        ex, ey = 136, 86
        r2 = (xx - ex) ** 2 + (yy - ey) ** 2
        eye = np.exp(-r2 / (2 * 8.5 ** 2)); lid = np.exp(-((np.sqrt(r2) - 12) / 2.2) ** 2)
        col = col * (1 - 0.88 * eye[..., None]) * (1 - 0.35 * lid[..., None])
        col = col + np.exp(-((xx - ex + 3) ** 2 + (yy - ey + 3) ** 2) / (2 * 2.0 ** 2))[..., None] * 0.9
        far_only = np.clip(farm - np.asarray(near_only, np.float32), 0, 1)
        col = col * (1 - 0.30 * far_only[..., None])
        halo_c = hx("#F2C14E")
    else:
        dk, md_, hi = hx("#2A0703"), hx("#8E2410"), hx("#FF9A62")
        base = dk + (md_ - dk) * (dif[..., None] ** 0.8)
        base = base * (0.92 + 0.16 * cellid[..., None])
        spec1 = (sp_ ** 55)[..., None] * 1.0 + (sp_ ** 12)[..., None] * 0.18
        col = base * ao[..., None] + hi * (0.35 * rim)[..., None] * 0.7 + np.array([1.0, 0.93, 0.85], np.float32) * spec1
        col = col * (1 - 0.65 * L_[..., None])
        ex, ey = 188, 236
        r2 = ((xx - ex) / 1.0) ** 2 + ((yy - ey) / 1.25) ** 2
        eye = np.exp(-r2 / (2 * 16 ** 2))
        col = col * (1 - 0.85 * eye[..., None]) + np.exp(-((xx - ex + 6) ** 2 + (yy - ey + 7) ** 2) / (2 * 3.0 ** 2))[..., None] * 0.9
        far_only = np.clip(farm - np.asarray(near_only, np.float32), 0, 1)
        col = col * (1 - 0.35 * far_only[..., None])
        halo_c = hx("#FF7043")
    halo = gaussian_filter(mk, 20) * (1 - mk)
    rgb = col * mk[..., None] + halo_c * (halo[..., None] * 0.55)
    a = np.clip(mk + halo * 0.45, 0, 1)
    rgba = np.dstack([np.clip(rgb, 0, 1), a])
    ys_, xs_ = np.where(mk > 0.5)
    mg = 40
    y0, y1, x0, x1 = max(ys_.min() - mg, 0), min(ys_.max() + mg, H), max(xs_.min() - mg, 0), min(xs_.max() + mg, W)
    out = rgba[y0:y1, x0:x1]
    return (out * 255).astype(np.uint8), (x1 - x0, y1 - y0, mg)


def _make_scale(O, u, accent, labels=("ديناصور", "نملة"), rtl=True):
    """صفّين: ديناصور فوق ونملة تحت (متصنعين بالكود بإضاءة 3D). كل صف عليه نفس السلسلة v → 3v بالظبط، وعلامة = بين الصفّين: التمدد واحد مهما كان حجم الكائن."""
    s = u / 0.5
    sg = 1 if rtl else -1
    g_d, g_a = 0.95 * s, -0.75 * s                     # خطّي الأرض (المحور) للصفّين
    cx_c = sg * 1.00 * s                                # عمود الكائنات
    tail_x = (-1.88 if rtl else 0.38) * s               # بداية سلسلة المتجهات
    glows, hero = [], VGroup()
    box_top, box_bot = 2.0 * s, g_a - 0.42 * s - 0.30 * s
    hero.add(Rectangle(width=2 * 1.98 * s, height=box_top - box_bot, stroke_width=0, fill_opacity=0)
             .move_to(O + np.array([0.0, (box_top + box_bot) / 2, 0.0])))

    def place(kind, wid, ground):
        arr = _creature_tex(kind)
        hpx, wpx = arr.shape[:2]
        k = wid / (wpx - 80)
        img = ImageMobject(arr.copy()).set_width(wpx * k).move_to(O + np.array([cx_c, ground + (hpx / 2 - 40) * k, 0.0])).set_z_index(11.9)
        return img

    glows += [soft_glow(O + np.array([cx_c, g_d + 0.45 * s, 0.0]), 1.5 * s, GOLD, layers=12, peak=0.06),
              soft_glow(O + np.array([cx_c, g_a + 0.15 * s, 0.0]), 0.8 * s, RIFT, layers=10, peak=0.07),
              place("dino", 1.7 * s, g_d), place("ant", 0.55 * s, g_a)]

    TEAL_ = "#4FD6C8"
    for ground, gcol in ((g_d, "#F2C14E"), (g_a, "#FF7043")):
        y = O[1] + ground
        hero.add(Line([O[0] - 1.98 * s, y, 0], [O[0] + 1.98 * s, y, 0], color=gcol, stroke_width=6, stroke_opacity=0.12),
                 Line([O[0] - 1.98 * s, y, 0], [O[0] + 1.98 * s, y, 0], color=gcol, stroke_width=2.0, stroke_opacity=0.65))
        tx = O[0] + tail_x
        hero.add(_vec([tx, y, 0], [tx + 1.50 * s, y, 0], TEAL_, 7, 1.0, TL=0.24, TW=0.10))
        hero.add(_vec([tx, y, 0], [tx + 0.50 * s, y, 0], COPPER_TERRA, 8, 1.0, TL=0.20, TW=0.09))
        hero.add(glow_dot([tx, y, 0], scale=0.7, color=GOLD_BRIGHT))
        v1 = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=40, color=COPPER_TERRA)
        stroked(v1, width=6)
        v1.move_to([tx + 0.50 * s, y + 0.30 * s, 0])
        dg = MathTex("3", tex_template=mach_math_template, font_size=28, color=TEAL_)
        v3 = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=40, color=COPPER_TERRA)
        l3 = VGroup(dg, v3).arrange(RIGHT, buff=0.04, aligned_edge=DOWN)
        stroked(l3, width=6)
        l3.move_to([tx + 1.50 * s - 0.08, y + 0.30 * s, 0])
        hero.add(v1, l3)

    # ---- علامة = بين الصفّين
    eq = MathTex("=", tex_template=mach_math_template, font_size=64, color="#4FD6C8")
    stroked(eq, width=7)
    eq.move_to(O + np.array([0.0, 0.08 * s, 0.0]))
    hero.add(soft_glow(eq.get_center(), 0.45 * s, "#4FD6C8", layers=8, peak=0.10), eq)

    # ---- شارات الأسماء
    for lab, ground, col, ca in ((labels[0], g_d, "#F2C14E", "#FFE08A"), (labels[1], g_a, "#FF7043", "#FFD3C2")):
        tt = solid_text(lab, 0.80 * s, color_a=ca, color_b=col, glow=col)
        bx = RoundedRectangle(corner_radius=0.13, width=tt.width + 0.34, height=tt.height + 0.22, stroke_color=col,
                              stroke_width=2.2, fill_color="#14100A", fill_opacity=0.92)
        tt.move_to(bx)
        hero.add(VGroup(bx, tt).move_to(O + np.array([cx_c, ground - 0.42 * s, 0.0])))
    return Group(*glows), VGroup(), layer([hero], 12)


def build_short_scale(scene, badge, lines, labels=("ديناصور", "نملة"), rtl=True, cta=None, accent=COPPER_TERRA):
    make = lambda O, u, acc: _make_scale(O, u, acc, labels, rtl)
    build_short(scene, badge, lines, make, cta=cta, accent=accent, u0=0.55, grid_step=0.44)


# =============================================================== شورت 07 (الصح): قاعدتين الكل بيتلغبط بينهم
@functools.lru_cache(maxsize=1)
def _yarn_seg_tex():
    """قطعة صوف مغزول واقعية (نفس مولّد الشورت 3، من غير قطن) — طرفها الشمال مقطوع."""
    a = _render_thread(1000, 330, 60, 260, seed=5, xt_frac=0.0, n_fib=0, ss=2)
    a = a[:, 14:-6].copy()
    return a


@functools.lru_cache(maxsize=1)
def _collar_tex():
    """حلقة ذهب منقوشة (منظر جانبي لأسطوانة): حواف بارزة، شريط وسط بنقش معينات محفور، تظليل أسطواني ولمعة، كله بالكود."""
    from scipy.ndimage import gaussian_filter
    S = 2
    W, H = 110 * S, 250 * S
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / (W - 1)
    v = (yy - H / 2) / (H / 2 - 2 * S)                  # -1..1 على ارتفاع الأسطوانة
    env = 1 - 0.22 * (2 * u - 1) ** 4                    # حواف منحنية زي الخاتم
    inside = np.clip((env - np.abs(v)) / 0.5 * 1.0, 0, 1) * (env > np.abs(v))
    nyc = np.clip(v, -1, 1)
    # بروفايل أفقي: حافتين بارزتين + أخدود + شريط النقش
    rim = np.clip(np.minimum(u, 1 - u) / 0.22, 0, 1)
    ridge = np.where(rim < 1, np.sin(rim * np.pi / 2), 1.0)       # حافة مستديرة
    band = ((u > 0.30) & (u < 0.70)).astype(np.float32)
    groove = np.exp(-((u - 0.27) / 0.012) ** 2) + np.exp(-((u - 0.73) / 0.012) ** 2)
    # نقش معينات
    a_ = (u - 0.30) / 0.40 * 2.0
    b_ = (v * 0.5 + 0.5) * 6.0
    d1 = np.abs(((a_ + b_) % 1.0) - 0.5); d2 = np.abs(((a_ - b_) % 1.0) - 0.5)
    lines = np.clip(1 - np.minimum(d1, d2) * 14, 0, 1) * band
    dots = np.exp(-(((a_ % 1.0) - 0.5) ** 2 + (((b_ + 0.5) % 1.0) - 0.5) ** 2) / 0.012) * band
    # ارتفاع وإضاءة
    hgt = np.sqrt(np.clip(1 - (nyc / env) ** 2, 0, 1)) * (0.40 + 0.60 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))) - 0.10 * band * (1 - ridge) - 0.06 * lines
    hgt = gaussian_filter(hgt, 0.9 * S)
    gy, gx = np.gradient(hgt * 14 * S)
    nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    nx_, ny_ = -gx * nz, -gy * nz
    Lv = np.array([-0.45, -0.55, 0.70]); Lv /= np.linalg.norm(Lv)
    dif = np.clip(nx_ * Lv[0] + ny_ * Lv[1] + nz * Lv[2], 0, 1)
    Hh = Lv + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    spc = np.clip(nx_ * Hh[0] + ny_ * Hh[1] + nz * Hh[2], 0, 1)
    def hx(h):
        h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0
    dk, md, hi = hx("#6B4710"), hx("#F2C14E"), hx("#FFF2C8")
    t = np.clip(dif ** 0.9, 0, 1)[..., None]
    col = np.where(t < 0.55, dk + (md - dk) * (t / 0.55), md + (hi - md) * ((t - 0.55) / 0.45) * 0.55)
    col = col + (spc ** 40)[..., None] * 0.85 + (spc ** 8)[..., None] * 0.12
    col = col * (1 - 0.55 * np.clip(lines + groove * 0.9, 0, 1))[..., None]
    col = col + hi * (0.25 * dots)[..., None]
    # حواف علوي/سفلي أغمق (دوران الأسطوانة)
    col = col * (0.55 + 0.45 * np.clip((1 - np.abs(v) / env) * 3, 0, 1))[..., None]
    alpha = np.clip((env - np.abs(v)) * H / 2 / (1.2 * S), 0, 1)
    rgba = np.dstack([np.clip(col, 0, 1), alpha])
    img = (rgba * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(img).resize((W // S, H // S), Image.LANCZOS))


def _make_rules(O, u, accent, labels=("القدرة على التقسيم", "الاستقلال عن المقياس"), rtl=True):
    """لوحتين: (1) القدرة على التقسيم: ٣ قطع خيط صوف واقعي، فوق كل واحدة نفس v → 3v بالنسبة لطولها. (2) الاستقلال عن المقياس:
    ديناصور وفوقه v → 3v، ونملة وفوقها نفس السلسلة بالنسبة لحجمها. السلسلة دايماً: v = ثلث الجسم، 3v = الجسم كله."""
    s = u / 0.5
    TEAL_, GOLDY, COP = "#4FD6C8", "#F2C14E", "#FF7043"
    sg = 1 if rtl else -1
    PW = 3.78 * s
    hero, glows = VGroup(), []
    top, bot = 2.55 * s, -2.22 * s
    hero.add(Rectangle(width=PW + 0.1, height=top - bot, stroke_width=0, fill_opacity=0).move_to(O + np.array([0.0, (top + bot) / 2, 0.0])))

    def panel(y_top, y_bot, col):
        h = y_top - y_bot
        yc = (y_top + y_bot) / 2
        glows.append(soft_glow(O + np.array([0.0, yc, 0.0]), 1.7 * s, col, layers=12, peak=0.05))
        hero.add(RoundedRectangle(corner_radius=0.22, width=PW + 0.10, height=h + 0.10, stroke_color=col, stroke_width=1.0,
                                  stroke_opacity=0.28, fill_opacity=0).move_to(O + np.array([0.0, yc, 0.0])))
        hero.add(RoundedRectangle(corner_radius=0.20, width=PW, height=h, stroke_color=col, stroke_width=2.6,
                                  fill_color="#100C07", fill_opacity=0.92).move_to(O + np.array([0.0, yc, 0.0])))

    def title_chip(txt, y, col, ca):
        tt = solid_text(txt, 1.0 * s, color_a=ca, color_b=col, glow=col)
        bx = RoundedRectangle(corner_radius=0.14, width=tt.width + 0.40, height=tt.height + 0.24, stroke_color=col,
                              stroke_width=2.4, fill_color="#14100A", fill_opacity=1.0)
        tt.move_to(bx)
        hero.add(VGroup(bx, tt).move_to(O + np.array([0.0, y, 0.0])))

    def chain(x0, y, W_, fs, pv=1 / 6, p3=0.68):
        """السلسلة فوق جسم عرضه W_: v = ثلث العرض (نحاسي)، 3v = العرض كله (تركواز)، وعلامات صغيرة على الأطراف."""
        x0, y = O[0] + x0, O[1] + y
        hero.add(Line([x0, y - 0.07 * s, 0], [x0, y + 0.07 * s, 0], color=GOLD_BRIGHT, stroke_width=2.2),
                 Line([x0 + W_, y - 0.07 * s, 0], [x0 + W_, y + 0.07 * s, 0], color=GOLD_BRIGHT, stroke_width=2.2))
        hero.add(_vec([x0, y, 0], [x0 + W_, y, 0], TEAL_, 6.5, 1.0, TL=min(0.22 * s, 0.30 * W_), TW=0.10))
        hero.add(_vec([x0, y, 0], [x0 + W_ / 3, y, 0], COPPER_TERRA, 8, 1.0, TL=min(0.18 * s, 0.50 * W_ / 3), TW=0.085))
        hero.add(glow_dot([x0, y, 0], scale=0.55, color=GOLD_BRIGHT))
        v1 = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=fs, color=COPPER_TERRA)
        stroked(v1, width=5)
        v1.move_to([x0 + pv * W_, y + 0.27 * s, 0])
        dg = MathTex("3", tex_template=mach_math_template, font_size=int(fs * 0.7), color=TEAL_)
        v3 = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=fs, color=COPPER_TERRA)
        l3 = VGroup(dg, v3).arrange(RIGHT, buff=0.03, aligned_edge=DOWN)
        stroked(l3, width=5)
        l3.move_to([x0 + p3 * W_, y + 0.27 * s, 0])
        hero.add(v1, l3)

    # ---- لوحة 1: القدرة على التقسيم — ٣ قطع صوف متطابقة
    p1t, p1b = 2.30 * s, 0.92 * s
    panel(p1t, p1b, GOLDY)
    seg_w, gap = 1.06 * s, 0.06 * s
    arr = _yarn_seg_tex()
    hpx, wpx = arr.shape[:2]
    y_yarn = 1.16 * s
    x_start = -(3 * seg_w + 2 * gap) / 2
    for i in range(3):
        x0 = x_start + i * (seg_w + gap)
        im = ImageMobject(arr.copy()).stretch_to_fit_width(seg_w).stretch_to_fit_height(0.25 * s).move_to(O + np.array([x0 + seg_w / 2, y_yarn, 0.0])).set_z_index(12.3)
        glows.append(im)
        chain(x0, 1.52 * s, seg_w, 26, pv=0.27, p3=0.79)
    col_arr = _collar_tex()
    cw = 0.30 * s
    ch_ = cw * col_arr.shape[0] / col_arr.shape[1]
    ch_ = 0.23 * s
    for i in range(2):
        xc = x_start + (i + 1) * seg_w + i * gap + gap / 2
        glows.append(ImageMobject(col_arr.copy()).set_height(ch_).move_to(O + np.array([xc, y_yarn, 0.0])).set_z_index(12.6))
    title_chip(labels[0], p1t, GOLDY, "#FFE08A")

    # ---- علامة "؟" بين اللوحتين
    qy = 0.60 * s
    q = solid_text("؟", 0.20 * s, color_a="#FFE08A", color_b=GOLDY, glow=GOLDY).move_to(O + np.array([0.0, qy, 0.0]))
    hero.add(soft_glow(q.get_center(), 0.5 * s, GOLDY, layers=8, peak=0.10), q)

    # ---- لوحة 2: الاستقلال عن المقياس — ديناصور ونملة بنفس السلسلة بالنسبة لحجم كل واحد
    p2t, p2b = 0.08 * s, bot
    panel(p2t, p2b, COP)
    ground = -1.84 * s
    y = O[1] + ground
    hero.add(Line([O[0] - 1.76 * s, y, 0], [O[0] + 1.76 * s, y, 0], color=GOLDY, stroke_width=7, stroke_opacity=0.10),
             Line([O[0] - 1.76 * s, y, 0], [O[0] + 1.76 * s, y, 0], color=GOLDY, stroke_width=2.0, stroke_opacity=0.6))
    for kind, wid, cxo, fs in (("dino", 1.62 * s, sg * 0.90 * s, 34), ("ant", 0.78 * s, -sg * 1.18 * s, 28)):
        a2 = _creature_tex(kind)
        hp, wp = a2.shape[:2]
        kk = wid / (wp - 80)
        glows.append(ImageMobject(a2.copy()).set_width(wp * kk).move_to(O + np.array([cxo, ground + (hp / 2 - 40) * kk, 0.0])).set_z_index(12.3))
        top_y = ground + (hp - 80) * kk
        chain(cxo - wid / 2, top_y + 0.26 * s, wid, fs)
    title_chip(labels[1], p2t, COP, "#FFD3C2")
    return Group(soft_glow(O + np.array([0.0, 0.0, 0.0]), 2.4 * s, GOLD, layers=10, peak=0.03), *glows), VGroup(), layer([hero], 12)


def build_short_rules(scene, badge, lines, labels=("القدرة على التقسيم", "الاستقلال عن المقياس"), rtl=True, cta=None, accent=COPPER_TERRA):
    make = lambda O, u, acc: _make_rules(O, u, acc, labels, rtl)
    build_short(scene, badge, lines, make, cta=cta, accent=accent, u0=0.50, grid_step=0.44)


# =============================================================== شورت 01 (جديد): لوحة تحكم — رقم واحد (c) بيحكم في المتجه بتلات طرق
def _make_dials(O, u, accent):
    """لوحة بارزة فيها 3 صفوف: كل صف عملة ذهبية بالرقم القياسي (×2 / ×−1 / ×0) وخط أعداد فيه v (نحاسي) ونتيجة c·v:
    ×2 بيمدّه (نفس الاتجاه)، ×−1 بيعكسه، ×0 بينهار في نقطة الأصل."""
    s = u / 0.5
    P = lambda x, y: np.array([O[0] + x, O[1] + y, 0.0])
    GOLDY, TEAL_ = "#F2C14E", "#4FD6C8"
    PW = 3.78 * s
    top, bot = 1.80 * s, -1.80 * s
    yc = (top + bot) / 2
    glows, hero = [], VGroup()
    glows.append(soft_glow(O + np.array([0.0, yc, 0.0]), 1.9 * s, TEAL_, layers=12, peak=0.05))
    bz = _bezel_tex(round(PW, 3), round(top - bot, 3), round(0.22 * s, 3), round(0.17 * s, 3), round(0.13 * s, 3), "teal")
    glows.append(ImageMobject(bz.copy()).set_width(PW + 1.10).move_to(O + np.array([0.0, yc, 0.0])).set_z_index(11.95))

    x0, L = 0.38 * s, 0.57 * s
    rows = (1.08 * s, 0.0, -1.08 * s)
    # محور الأصل الرأسي (متقطع) + فواصل الصفوف
    hero.add(DashedLine(P(x0, 1.50 * s), P(x0, -1.50 * s), dash_length=0.07, dashed_ratio=0.55, color=GOLDY, stroke_width=2.0, stroke_opacity=0.45))
    for yy in (0.54 * s, -0.54 * s):
        hero.add(Line(P(-1.58 * s, yy), P(1.58 * s, yy), color=GOLDY, stroke_width=1.2, stroke_opacity=0.22))

    def tag(parts, cols, fs, pos):
        m = MathTex(*parts, tex_template=mach_math_template, font_size=int(fs * s), color=IVORY_WHITE)
        for sm, cc in zip(m, cols):
            sm.set_color(cc)
        return stroked(m, width=7).move_to(pos)

    coin_txt = (r"\times 2", r"\times\!(-1)", r"\times 0")
    for i, y in enumerate(rows):
        # العملة
        cd = 0.78 * s
        coin = ImageMobject(_coin_tex().copy()).set_width(cd / 0.80).move_to(P(-1.22 * s, y)).set_z_index(12.4)
        ct = MathTex(coin_txt[i], tex_template=mach_math_template, font_size=int((30 if i != 1 else 24) * s))
        ct.set_color(IVORY_WHITE)
        ct = stroked(ct, width=5).move_to(P(-1.22 * s, y)).set_z_index(12.8)
        glows += [coin, ct]
        # خط الأعداد + علامات
        hero.add(Line(P(x0 - 1.25 * L, y), P(x0 + 2.2 * L, y), color=GOLDY, stroke_width=2.0, stroke_opacity=0.35))
        for k in (-1, 1, 2):
            hero.add(Dot(P(x0 + k * L, y), radius=0.028 * s, color=IVORY_WHITE))
        # v المرجعي (نحاسي) + النتيجة
        vop = 1.0 if i == 0 else 0.45
        hero.add(_vec(P(x0, y), P(x0 + L, y), COPPER_TERRA, 7, vop, TL=0.20 * s, TW=0.09))
        if i == 0:
            hero.add(_vec(P(x0 + L, y), P(x0 + 2 * L, y), "#5BB4FF", 7, 1.0, TL=0.20 * s, TW=0.09))
            hero.add(tag([r"2", r"\mathbf{v}"], [C_C, C_V], 36, P(x0 + 1.5 * L, y + 0.30 * s)))
            hero.add(tag([r"\mathbf{v}"], [C_V], 34, P(x0 + 0.5 * L, y - 0.30 * s)))
        elif i == 1:
            hero.add(_vec(P(x0, y), P(x0 - L, y), "#B58CF0", 7, 1.0, TL=0.20 * s, TW=0.09))
            hero.add(tag([r"-1", r"\mathbf{v}"], [C_C, C_V], 34, P(x0 - 0.5 * L, y + 0.30 * s)))
        else:
            spokes = VGroup()
            for k in range(12):
                a_ = 2 * PI * k / 12 + 0.2
                w_ = np.array([np.cos(a_), np.sin(a_), 0.0])
                spokes.add(Line(P(x0, y) + w_ * 0.11 * s, P(x0, y) + w_ * (0.24 if k % 2 == 0 else 0.17) * s, color=GOLD_BRIGHT,
                                stroke_width=2.6 if k % 2 == 0 else 1.8, stroke_opacity=0.85 if k % 2 == 0 else 0.55).set_cap_style(CapStyleType.ROUND))
            hero.add(spokes, glow_dot(P(x0, y), scale=0.55, color=GOLD_BRIGHT))
            hero.add(tag([r"0", r"\mathbf{v}"], [C_C, C_V], 34, P(x0 + 1.0 * L, y + 0.30 * s)))
        if i != 2:
            hero.add(glow_dot(P(x0, y), scale=0.40, color=GOLD_BRIGHT))
    hero.set_z_index(12)
    return Group(soft_glow(O + np.array([0.0, yc, 0.0]), 2.4 * s, GOLD, layers=10, peak=0.03), *glows), VGroup(), hero


# =============================================================== شورت 01 (البوصلة الذهبية)
@functools.lru_cache(maxsize=1)
def _compass_tex(N=1100):
    """بوصلة ذهبية فاخرة بالكود: حلقة أنبوبية بعلامات درجات ومعينات، زجاج داكن بدواير وحدات (1 و 2) ووردة رياح محفورة، وانعكاس زجاج.
    وحدة المتجه L = 0.40 من نصف قطر الوش (حلقتين محفورتين عند 1L و 2L)."""
    from scipy.ndimage import gaussian_filter
    from PIL import Image, ImageDraw
    def sm(a):
        a = np.clip(a, 0, 1); return a * a * (3 - 2 * a)
    def hx(h):
        h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float32)
    x = xs - N / 2.0; y = ys - N / 2.0
    R = N * 0.46
    r = np.sqrt(x ** 2 + y ** 2); rho = r / R
    rin = 0.80
    outer = sm(0.5 - (r - R) / 1.6)
    t = np.clip((rho - rin) / (1 - rin), 0, 1)
    s_ = 2 * t - 1; nzr = np.sqrt(np.clip(1 - s_ ** 2, 0, 1))
    rx, ry = x / np.maximum(r, 1e-6), -y / np.maximum(r, 1e-6)
    Lv = np.array([-0.55, 0.60, 0.58]); Lv /= np.linalg.norm(Lv)
    diff = np.clip(s_ * (rx * Lv[0] + ry * Lv[1]) + nzr * Lv[2], 0, 1)
    dark, mid, lit = hx("#3D2706"), hx("#F2C14E"), hx("#FFF2C8")
    c = dark + (mid - dark) * (diff[..., None] ** 1.2) + lit * (0.9 * diff ** 26)[..., None]
    th = np.arctan2(y, x)
    # علامات الدرجات على الحلقة
    NT = 120
    vt = th / (2 * np.pi) * NT; ft = np.abs(vt - np.round(vt))
    idx = np.round(vt).astype(np.int64) % NT
    major = (idx % 10) == 0; cardinal = (idx % 30) == 0
    tw = np.where(cardinal, 4.2, np.where(major, 3.0, 1.8))
    tick = np.clip(tw + 0.5 - ft * (2 * np.pi * r / NT), 0, 1)
    band = np.where(cardinal, (t > 0.10) & (t < 0.90), np.where(major, (t > 0.22) & (t < 0.78), (t > 0.36) & (t < 0.64))) & (rho >= rin)
    engr = tick * band
    groove = np.clip(1 - np.abs(t - 0.5) / 0.012, 0, 1) * (rho >= rin) * 0.0
    c = c * (1 - 0.82 * engr[..., None]) + lit * (0.35 * engr * diff)[..., None]
    # معينات عند الاتجاهات الأربعة (منقوشة بالمقلوب: فاتحة)
    for ang in (0, 90, 180, 270):
        a = np.radians(ang)
        px, py = np.cos(a) * R * 0.90, np.sin(a) * R * 0.90
        dm = np.abs((x - px)) + np.abs((y - py))
        c = c * (1 - 0.0) + lit * (np.clip(1 - (dm - R * 0.045) / 2.0, 0, 1) * 0.0)[..., None]
    gdx, gdy = x + 0.64 * R * 0.9, y + 0.64 * R * 0.9
    gl = np.exp(-(gdx ** 2 + gdy ** 2) / (2 * 10 ** 2)) + 0.8 * np.exp(-(gdx / 3) ** 2 - (gdy / 70) ** 2) + 0.8 * np.exp(-(gdx / 70) ** 2 - (gdy / 3) ** 2)
    c = c + (np.clip(gl, 0, 1) * (rho >= rin - 0.02))[..., None] * 0.9
    ring = outer * (rho >= rin - 0.004)

    # ---- الوش
    inner = sm((rin - rho) / (1.6 / R))
    teal = hx("#4FD6C8")
    face = np.array([0.018, 0.016, 0.022], np.float32) + teal * 0.06 * (np.clip(1 - rho / rin, 0, 1)[..., None] ** 1.4)
    Rf = rin * R; Lu = 0.40 * Rf
    fx = lambda w: np.clip(w + 0.5, 0, 1)
    for k, a_ in ((0.5, 0.18), (1.0, 0.85), (1.5, 0.18), (2.0, 0.85)):
        face = face + mid * (fx(1.8 - np.abs(r - k * Lu)) * a_)[..., None] * (0.7 if k in (1.0, 2.0) else 0.5)
    # تدريج دقيق قرب الحافة
    thf = th / (2 * np.pi) * 360
    t5 = np.abs(thf / 5 - np.round(thf / 5)) * 5 * (np.pi / 180) * r
    tk = np.clip(1.4 + 0.5 - t5, 0, 1) * (rho > 0.64) * (rho < 0.77)
    face = face + mid * (tk * 0.38)[..., None]
    # وردة الرياح: 4 أذرع طويلة + 4 قصيرة
    star = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(star)
    cx0 = N / 2
    def arm(ang, ln, w):
        a = np.radians(ang); p = np.array([np.cos(a), np.sin(a)]); q = np.array([-np.sin(a), np.cos(a)])
        tip = cx0 + p * ln; base = lambda sg: cx0 + q * sg * w
        dr.polygon([tuple(tip[::1]), tuple(base(1)), tuple(cx0 + np.zeros(2) - p * w * 0.0)], fill=200)
        dr.polygon([tuple(tip), tuple(base(-1)), tuple(cx0 + np.zeros(2))], fill=110)
    for ang in (0, 90, 180, 270):
        arm(ang, 0.96 * Rf, 0.075 * Rf)
    for ang in (45, 135, 225, 315):
        arm(ang, 0.62 * Rf, 0.06 * Rf)
    st = np.asarray(star).astype(np.float32) / 255.0
    st = gaussian_filter(st, 0.8)
    face = face + mid * (st * 0.20)[..., None] * (1 - 0.6 * fx(1.8 - np.abs(r - Lu))[..., None])
    face = face + hx("#FFE9A8") * (np.clip(np.abs(np.gradient(st)[0]) + np.abs(np.gradient(st)[1]), 0, 1) * 0.9 * 0.5)[..., None]
    # انعكاس زجاج
    refl = np.exp(-(((x + 0.32 * Rf) / (0.34 * Rf)) ** 2 + ((y + 0.50 * Rf) / (0.26 * Rf)) ** 2)) * 0.10
    face = face + refl[..., None]
    face = face + teal * (np.exp(-np.abs(rho - (rin - 0.012)) / 0.010) * (rho < rin) * 0.7)[..., None]
    face = face + mid * (np.exp(-np.maximum(rin - rho, 0) / 0.04) * (rho < rin) * 0.22)[..., None]
    rgb = c * ring[..., None] * (1 - inner[..., None]) + face * inner[..., None]
    alpha = np.clip(ring * (1 - inner) + inner * outer, 0, 1)
    halo = gaussian_filter(outer, 28) * (1 - outer)
    rgb = rgb + mid * (halo[..., None] * 0.6) * (1 - alpha[..., None])
    alpha = np.clip(alpha + halo * 0.5, 0, 1)
    return (np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype(np.uint8)


def _make_compass(O, u, accent):
    """بوصلة ذهبية: المتجه إبرة نحاسية (v) على محور مائل. ×2 بيمدّ الإبرة بالأزرق لحد الحلقة الخارجية، ×(−1) بيعكسها بنفسجي،
    و×0 بينهار في جوهرة المركز (إشعاع ذهبي)."""
    s = u / 0.5
    P = lambda x, y: np.array([O[0] + x, O[1] + y, 0.0])
    Dout = 3.55 * s
    Rf = 0.80 * Dout / 2
    L = 0.40 * Rf
    th = np.radians(38.0)
    d = np.array([np.cos(th), np.sin(th)])
    n_l = np.array([-d[1], d[0]])
    n_r = -n_l
    Q = lambda a, b=0.0, nn=n_l: P(*(d * a * L + nn * b))
    glows, hero = [], VGroup()
    glows.append(soft_glow(O, 2.2 * s, GOLD, layers=14, peak=0.07))
    img = ImageMobject(_compass_tex().copy()).set_width(Dout / 0.92).move_to(O).set_z_index(11.95)
    glows.append(img)
    hero.add(Circle(radius=Dout / 2, stroke_width=0, fill_opacity=0).move_to(O))                 # للقياس
    hero.add(Line(Q(-2.15), Q(2.15), color=GOLD, stroke_width=1.8, stroke_opacity=0.45))
    for k in (-2, -1, 1, 2):
        hero.add(Dot(Q(k), radius=0.03 * s, color=IVORY_WHITE))
    TL, TW = 0.24 * s, 0.10
    hero.add(_vec(Q(0), Q(-1), C_NEG, 8, 1.0, TL=TL, TW=TW))
    hero.add(_vec(Q(1), Q(2), C_POS, 8, 1.0, TL=TL, TW=TW))
    hero.add(_vec(Q(0), Q(1), COPPER_TERRA, 11, 1.0, TL=TL, TW=TW * 1.1))
    spokes = VGroup()
    for k in range(12):
        a_ = 2 * PI * k / 12 + 0.2
        w_ = np.array([np.cos(a_), np.sin(a_), 0.0])
        spokes.add(Line(O + w_ * 0.17 * s, O + w_ * (0.36 if k % 2 == 0 else 0.26) * s, color=GOLD_BRIGHT,
                        stroke_width=3.0 if k % 2 == 0 else 2.0, stroke_opacity=0.85 if k % 2 == 0 else 0.55).set_cap_style(CapStyleType.ROUND))
    hero.add(spokes, glow_dot(O, scale=0.85, color=GOLD_BRIGHT))

    def tag2(num, fs, pos):
        """رقم صغير (٦٥٪ من حجم v) جنب v الكبيرة، على نفس خط القاع."""
        dg = MathTex(num, tex_template=mach_math_template, font_size=int(fs * 0.64 * s), color=C_C)
        vv = MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=int(fs * s), color=C_V)
        g = VGroup(dg, vv).arrange(RIGHT, buff=0.03, aligned_edge=DOWN)
        return stroked(g, width=8).move_to(pos)
    vl = stroked(MathTex(r"\mathbf{v}", tex_template=mach_math_template, font_size=int(46 * s), color=C_V), width=8).move_to(Q(0.62, 0.36 * s, n_l))
    hero.add(tag2("2", 44, Q(1.9, 0.30 * s, n_l)), vl,
             tag2("-1", 40, Q(-1.05, 0.30 * s, n_l)),
             tag2("0", 38, P(0.40 * s, -0.38 * s)))
    hero.set_z_index(12)
    return Group(*glows), VGroup(), hero