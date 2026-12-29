"""
أوترو MACH-MATH (12 ثانية) مجهز لشاشة نهاية يوتيوب (من غير إطارات).

    PYTHONPATH=. python -m channel.brand.outro [ملف.mp4] [--4k] [--fps 60] [--after الحلقة.mp4]
    PYTHONPATH=. manim -qk channel/brand/outro.py OutroScene

--after: ياخد آخر فريم من فيديو الحلقة ويسحبه في النقطة، فتلزق الملفين من غير أي قطع.

في آخر أي حلقة:   from channel.brand.outro import play_outro;  play_outro(self)
(اللي على الشاشة بيتسحب في النقطة وبعدين تظهر شاشة النهاية.)

المشهد الأخير ← يتلف ويغوص في النقطة ← الاسم يطلع منها ← المدار يظهر ← النقطة تفتح عينيها وتبص عليهم وعلى زرار الاشتراك.
"""

import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manim import Scene
from PIL import Image, ImageDraw

from channel.brand.intro import (BOTH, DEPTH, H, S, W, add_light, arguments, backdrop, face, lamps, line, overlay, parts,
                                 play, put, render, smooth, span, stamp, title)

DURATION = 12.0         # يوتيوب بيسمح بشاشة نهاية من 5 لـ 20 ثانية

# مواعيد المراحل (ثانية)
ABSORB = (0.2, 2.1)     # (وقفة صغيرة الأول عشان اللزق ما يبانش)
NAME = (1.7, 2.9)       # الاسم يطلع منها
CARDS = (2.5, 3.7)      # المدار يظهر
AWAKE = (3.2, 3.7)      # النقطة تكبر
EYES = (3.7, 4.0)
BLINKS = (4.3, 6.9, 9.4)
# بتبص فين: (من، إلى، الاتجاه)
LOOKS = ((4.6, 5.6, (-1.0, 0.2)), (5.8, 6.8, (1.0, 0.2)), (7.2, 8.4, (0.0, 1.0)),
         (9.8, 10.6, (0.0, 1.0)))
FADE = (11.5, DURATION)

# أماكن عناصر يوتيوب: كلها على مدار واحد مركزه النقطة
RADII = np.array([593.0, 304.0]) * S
ANGLES = (np.pi - 0.212, 0.212)     # الفيديو الشمال واليمين
NAME_UP = 165 * S                   # الاسم مرفوع قد إيه عن مكانه في الإنترو
GOLD = (247, 205, 90)


def on_orbit(centre, angle, stretch=1.0):
    return centre + RADII * stretch * (np.cos(angle), np.sin(angle))


@lru_cache(maxsize=1)
def name_layer():
    """الاسم النهائي كله: (حروف، لوجوهين، لون، خيوط، أماكن نقط الـ M) متشالين لفوق."""
    text, marks = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for index, piece in enumerate(parts()):
        put(marks if index in (0, 5) else text, *piece)
    _, _, places, threads, colour = title()
    up = lambda a: np.roll(a, -NAME_UP, axis=0)
    return (up(text), up(marks), up(colour), up(threads),
            [np.array(p, float) - (0, NAME_UP) for p in places])


def grown(mask, centre, scale):
    """القناع متصغر ناحية centre."""
    k = 1 / max(scale, 1e-3)
    image = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
    moved = image.transform((W, H), Image.AFFINE,
                            (k, 0, centre[0] * (1 - k), 0, k, centre[1] * (1 - k)), Image.BILINEAR)
    return np.asarray(moved, float) / 255


def add_name(image, t, point):
    born = span(t, NAME)
    if born <= 0:
        return image, []
    text, marks, colour, threads, places = name_layer()
    scale = 1 + 2.2 * (born - 1) ** 3 + 1.2 * (born - 1) ** 2        # يعدي حجمه سنة ويرجع
    if born < 1:
        text, marks = grown(text, point, scale), grown(marks, point, scale)
    image = image.astype(np.float32)                                 # نسخة: الخلفية متخزنة
    pulled = smooth(span(born, (0.7, 1.0)))
    if pulled > 0:
        add_light(image, threads, np.array((247, 220, 111), np.float32) / 255 * np.float32(0.9 * pulled))
    stamp(image, text, marks, colour, min(born * 3, 1))
    spots = [(tuple(point + (p - point) * scale), min(born * 3, 1)) for p in places]
    return image, spots


def orbit_line(t, point):
    """المدار نفسه خافت، وعليه مذنب بيلف."""
    shown = smooth(span(t, (CARDS[0], CARDS[1] + 0.4)))
    if shown <= 0:
        return None
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    path = [tuple(on_orbit(point, a)) for a in np.linspace(0, 2 * np.pi, 181)]
    draw.line(path, fill=(*GOLD, int(95 * shown)), width=2 * S)
    head = 1.15 * t
    tail = [tuple(on_orbit(point, a)) for a in np.linspace(head - 1.1, head, 40)]
    for i in range(39):
        age = (i + 1) / 39
        draw.line(tail[i:i + 2], fill=(255, 230, 150, int(255 * age ** 2 * shown)), width=max(int(7 * age * S), 1))
    x, y = tail[-1]
    draw.ellipse([x - 6 * S, y - 6 * S, x + 6 * S, y + 6 * S], fill=(255, 248, 220, int(255 * shown)))
    return layer


def absorbed(page, last, t, point):
    """آخر فريم من الحلقة بيتلف وبيغوص في النقطة."""
    u = span(t, ABSORB)
    if u >= 1:
        return
    pull = u * u * u * (u * (6 * u - 15) + 10)                     # بيبدأ على مهله خالص
    scale = max((1 - pull) ** 1.3, 0.004)
    bright = np.asarray(last, float).max(2) / 255                    # الخلفية الغامقة تبقى شفافة
    key = np.clip((bright - 0.06) * 3, 0, 1) * (1 - smooth(span(u, (0.7, 1.0))))
    ground = 1 - smooth(span(u, (0.0, 0.6)))                        # خلفية الحلقة بتدوب على مهلها
    alpha = key + (1 - key) * ground
    image = Image.fromarray(last).convert("RGBA")
    image.putalpha(Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8)))
    cos, sin = np.cos(3.0 * pull ** 2), np.sin(3.0 * pull ** 2)
    inverse = np.array([[cos, sin], [-sin, cos]]) / scale
    offset = point - inverse @ point
    moved = image.transform((W, H), Image.AFFINE, (inverse[0, 0], inverse[0, 1], offset[0],
                                                   inverse[1, 0], inverse[1, 1], offset[1]), Image.BILINEAR)
    page.alpha_composite(moved)


def gaze(t):
    look = np.zeros(2)
    for start, end, direction in LOOKS:
        hold = smooth(span(t, (start, start + 0.18))) * (1 - smooth(span(t, (end - 0.18, end))))
        look = look + np.array(direction) * hold
    return look


def frame(t, last=None):
    """الفريم في اللحظة t. last: آخر صورة من الحلقة (RGB) عشان تتسحب في النقطة."""
    hit = span(t, (ABSORB[1] - 0.25, ABSORB[1] + 0.9))       # موجة لما المشهد يوصل للنقطة
    ripple = round(12.0 * hit, 1) if 0 < hit < 1 else -1.0
    power = round(float(0.9 + 0.8 * np.exp(-((t - ABSORB[1]) / 0.16) ** 2)), 2)
    background, point = backdrop(DEPTH, 0.0, ripple, power)
    image, spots = add_name(background, t, point)
    page = Image.fromarray((np.clip(image, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    line_born = smooth(span(t, (NAME[1] - 0.3, NAME[1] + 0.3)))
    if line_born > 0:
        overlay(page, line(BOTH), (W / 2, 395 * S), line_born)
    orbit = orbit_line(t, point)
    if orbit is not None:
        page.alpha_composite(orbit)

    big, small, halo = lamps()
    overlay(page, big, point)
    for place, strength in spots:
        overlay(page, small, place, strength)
    awake = smooth(span(t, AWAKE))
    if awake > 0:
        overlay(page, halo, point, 0.6 * awake)
    blink = 1 - 0.9 * max(np.sin(np.pi * span(t, (b, b + 0.2))) for b in BLINKS)
    face(page, point, awake, smooth(span(t, EYES)), blink, gaze(t))
    if last is not None:
        absorbed(page, last, t, point)

    if t < FADE[0] and (last is not None or t >= 0.5):
        return np.asarray(page.convert("RGB"))
    out = np.asarray(page.convert("RGB"), np.float32) / 255
    if last is None:
        out = out * smooth(span(t, (0.0, 0.5)))
    out = out * (1 - smooth(span(t, FADE)))
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def play_outro(scene):
    """يسحب اللي على الشاشة دلوقتي في النقطة، ويكمل بشاشة النهاية."""
    scene.renderer.update_frame(scene)
    shot = Image.fromarray(np.array(scene.renderer.get_frame())).convert("RGB")
    last = np.asarray(shot.resize((W, H), Image.LANCZOS))
    scene.clear()
    play(scene, lambda t: frame(t, last), DURATION)


class OutroScene(Scene):
    def construct(self):
        play_outro(self)


def last_frame(video):
    """آخر فريم في فيديو، بمقاس الرسم."""
    with tempfile.TemporaryDirectory() as folder:
        shot = Path(folder) / "last.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-1", "-i", str(video),
                        "-update", "1", str(shot)], check=True)
        return np.asarray(Image.open(shot).convert("RGB").resize((W, H), Image.LANCZOS))


def main():
    args = arguments("media/brand/outro.mp4", [("--after", "فيديو الحلقة اللي هييجي قبل الأوترو")])
    last = last_frame(args.after) if args.after else None
    render(lambda t: frame(t, last), DURATION, args.path, args.fps, args.jobs)


if __name__ == "__main__":
    main()