"""فقاعة حية (blob) بتحضن أي محتوى: فكرة، ذكرى، تخيل."""

from manim import *
import numpy as np


def memory_blob(content, color, pad_x=0.75, pad_y=0.5, alive=True):
    """
    content: الحاجات اللي هتبقى جوه (بيتقاس حجمها في مكانها النهائي).
    بترجع VGroup(هالة, جسم). بيتموج بهدوء لو alive=True.
    """
    center = content.get_center().copy()
    a, b = content.width / 2 + pad_x, content.height / 2 + pad_y
    angles = np.linspace(0, TAU, 40, endpoint=False)

    def outline(t, scale=1.0):
        cos, sin = np.cos(angles), np.sin(angles)
        power = 2 / 2.7  # بين البيضاوي والمستطيل المدور
        wave = 1 + 0.022 * np.sin(3 * angles + 1.3 * t) + 0.014 * np.sin(5 * angles - 1.9 * t)
        x = a * np.sign(cos) * np.abs(cos) ** power * wave * scale
        y = b * np.sign(sin) * np.abs(sin) ** power * wave * scale
        points = [center + np.array([px, py, 0.0]) for px, py in zip(x, y)]
        return points + points[:1]

    halo = VGroup(*[VMobject().set_stroke(color, width, opacity) for width, opacity in ((18, 0.04), (9, 0.09))])
    body = VMobject().set_stroke(color, 2.5, 0.85).set_fill(color, 0.07)
    blob = VGroup(halo, body).set_z_index(-1)
    blob.time = 0.0

    def draw(mob):
        points = outline(mob.time)
        for layer in (*mob[0], mob[1]):
            layer.set_points_smoothly(points)

    def breathe(mob, dt):
        # حركات مانيم (زي GrowFromCenter) بتعمل نسخ من الـ blob؛ لو النسخ اتموجت
        # لوحدها، الشكل بيقفز أول ما الحركة تخلص. فالأصل بس هو اللي بيتنفس.
        if mob is not blob:
            return
        mob.time += dt
        draw(mob)

    draw(blob)
    if alive:
        blob.add_updater(breathe)
    return blob