"""يولّد نسيج واقعي (PNG بشفافية) لخيط قطن ← صوف: قطن = ألياف دقيقة متشابكة + زغب ، صوف = غزل 3-ply مفتول بإضاءة حقيقية."""
import sys
import numpy as np
import cv2

def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0

def lerp(a, b, t):
    return a + (b - a) * t[..., None] if isinstance(t, np.ndarray) else a + (b - a) * t

def render(W, H, r, lam, seed=3, xt_frac=0.5, bw_frac=0.16, n_fib=320, ss=3, fib_w=1.4):
    rng = np.random.RandomState(seed)
    cy = H / 2
    xt = W * xt_frac
    bw = W * bw_frac
    X, Y = np.meshgrid(np.arange(W, dtype=np.float64), np.arange(H, dtype=np.float64))
    m = sm((X - (xt - bw / 2)) / bw)                              # ظهور الغزل تدريجياً
    k = 2 * np.pi / lam
    A = 1.05 * r
    L = np.array([-0.30, -0.72, 0.62]); L /= np.linalg.norm(L)
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    dark, mid, lite = hexc('#35102B'), hexc('#A8467C'), hexc('#E697C0')

    def aniso(angle_deg, sx=4.5, sy=0.6):
        big = int(max(H, W) * 1.5)
        nz_ = rng.randn(big, big).astype(np.float32)
        nz_ = cv2.GaussianBlur(nz_, (0, 0), sigmaX=sx, sigmaY=sy)
        M = cv2.getRotationMatrix2D((big / 2, big / 2), angle_deg, 1.0)
        nz_ = cv2.warpAffine(nz_, M, (big, big), flags=cv2.INTER_LINEAR)
        y0, x0 = (big - H) // 2, (big - W) // 2
        c = nz_[y0:y0 + H, x0:x0 + W]
        c = (c - c.mean()) / (c.std() + 1e-6)
        return np.clip(0.5 + 0.34 * c, 0, 1)
    fibA, fibB = aniso(-50), aniso(50)
    lowN = cv2.GaussianBlur(rng.randn(H, W), (0, 0), 9)
    lowN = lowN / (lowN.std() + 1e-6)
    best_depth = np.full((H, W), -1e9)
    wool = np.zeros((H, W, 3))
    walpha = np.zeros((H, W))
    ply_rr = r * m ** 0.6
    for j in range(3):
        ph = k * X + 2 * np.pi * j / 3
        yc = cy + A * np.sin(ph) * m
        s = A * k * np.cos(ph) * m
        q = np.sqrt(1 + s * s)
        u = (Y - yc) / (ply_rr * q + 1e-6)
        cover = (np.abs(u) < 1.0) & (ply_rr > 1.2)
        nz = np.sqrt(np.clip(1 - u * u, 0, 1))
        zc = A * np.cos(ph) * m
        depth = zc + nz * ply_rr * 0.6
        tex = np.where(s > 0, fibA, fibB) * (0.92 + 0.08 * np.clip(0.5 + 0.4 * lowN, 0, 1))
        N = np.stack([s * u * 0.15 / q, u, nz], -1)
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        diff = np.clip(0.5 + 0.5 * (N @ L), 0, 1) ** 1.3
        spec = np.clip(N @ Hh, 0, 1) ** 28
        shade = 0.20 + 0.85 * diff
        shade *= (0.30 + 0.70 * nz ** 0.9)
        groove = np.clip((1 - np.abs(u)) * ply_rr * q / (0.16 * r + 1), 0, 1)
        shade *= 0.35 + 0.65 * groove ** 0.8
        shade *= 0.72 + 0.28 * (0.5 + 0.5 * np.cos(ph))              # الخلفي أغمق
        v = np.clip(shade * (0.55 + 0.75 * tex), 0, 1.1)
        col = np.where((v < 0.5)[..., None], lerp(dark, mid, np.clip(v * 2, 0, 1)), lerp(mid, lite, np.clip((v - 0.5) * 2, 0, 1)))
        col = col + (spec * 0.05 * tex)[..., None]
        edge = np.clip((1 - np.abs(u)) * ply_rr * q / (4.0 + 2.5 * np.clip(lowN, -1, 1) + 1.0), 0, 1)
        upd = cover & (depth > best_depth)
        best_depth = np.where(upd, depth, best_depth)
        wool = np.where(upd[..., None], col, wool)
        walpha = np.where(upd, np.maximum(edge, 0.0), walpha)
    walpha = cv2.GaussianBlur(np.clip(walpha, 0, 1), (0, 0), 1.1)

    # ---- قطن: ألياف دقيقة (cv2 مع supersample) ----
    Ws, Hs = W * ss, H * ss
    crgb = np.zeros((Hs, Ws, 3), np.float32)
    cmask = np.zeros((Hs, Ws), np.float32)

    def draw_poly(pts, col, wd):
        P = (pts * ss * 16).astype(np.int32)
        tmp_rgb = np.zeros((Hs, Ws, 3), np.uint8) if False else None
        c = tuple(float(x) for x in col[::-1])
        x0, y0 = np.min(pts, 0) - wd - 2, np.min(pts, 0) - wd - 2
        cv2.polylines(crgb, [P.reshape(-1, 1, 2)], False, c, max(1, int(round(wd * ss))), cv2.LINE_AA, 4)
        cv2.polylines(cmask, [P.reshape(-1, 1, 2)], False, 1.0, max(1, int(round(wd * ss))), cv2.LINE_AA, 4)

    cream = [hexc(c) for c in ('#F4EBD0', '#FFF9E6', '#E8DCB8', '#FBF3DA', '#EADFBF', '#FFFDF2', '#EFE4C4')]
    sig = 1.0 * r
    xs0 = W * 0.16
    for f in range(n_fib):
        xa = rng.uniform(0, W * 0.14) if rng.rand() < 0.85 else rng.uniform(W * 0.14, W * 0.3)
        xb = xt + rng.uniform(-0.2, 0.6) * bw
        n = 70
        xx = np.linspace(xa, xb, n)
        yb = rng.randn() * sig
        wv = rng.uniform(0.012, 0.03) * (r / 60) ** 0
        amp = rng.uniform(0.08, 0.35) * r
        taper = 1 - 0.86 * sm((xx - xs0) / max(xt - xs0, 1))
        yy = cy + (yb + amp * np.sin(xx * wv * rng.uniform(0.6, 1.4) + rng.uniform(0, 6.28))) * taper
        pts = np.stack([xx, yy], -1)
        base = cream[f % 7] * rng.uniform(0.8, 1.05)
        wd = fib_w * rng.uniform(0.6, 1.5) * (r / 70)
        wd = max(wd, 0.8)
        for c0 in range(0, n - 1, 10):
            c1 = min(c0 + 11, n)
            tt = float(sm((xx[(c0 + c1) // 2] - (xt - bw)) / bw))
            col = np.clip(lerp(base, hexc('#C98AA8'), 0.85 * tt), 0, 1)
            draw_poly(pts[c0:c1], col, wd)
    # زغب
    for f in range(int(n_fib * 0.55)):
        x0 = rng.uniform(0, W * 0.98)
        mm = float(sm((x0 - (xt - bw / 2)) / bw))
        spread = (1.0 - 0.7 * mm) * sig * (1.15 if mm < 0.5 else 0.9) + A * mm
        y0 = cy + rng.choice([-1, 1]) * rng.uniform(0.3, 1.0) * spread * 0.9
        ang = rng.uniform(0.25, 1.3) * np.sign(y0 - cy) * (1 if rng.rand() < 0.5 else 1)
        ln = rng.uniform(0.25, 0.9) * r * (0.8 if mm < 0.5 else 0.45)
        sgn = rng.choice([-1, 1])
        t = np.linspace(0, 1, 8)
        xx = x0 + sgn * ln * np.cos(ang) * t
        yy = y0 + ln * np.sin(ang) * t + rng.uniform(-0.1, 0.1) * ln * t * t * 3
        col = lerp(hexc('#FFF9E6'), hexc('#F0B3D2'), 0.9 * mm) * rng.uniform(0.75, 1.0)
        draw_poly(np.stack([xx, yy], -1), np.clip(col, 0, 1), max(0.8, 0.9 * (r / 70)))
    for f in range(int(n_fib * 3.2)):                              # زغب الصوف: شعيرات بارزة من حافة الغزل
        x0 = rng.uniform(xt + bw * 0.3, W * 0.99)
        side = rng.choice([-1, 1])
        ph0 = k * x0
        edge_y = cy + side * (A * np.abs(np.sin(ph0 + rng.uniform(0, 6.28))) * 0.0 + (A + r) * rng.uniform(0.78, 1.0)) * float(sm((x0 - (xt - bw / 2)) / bw))
        ang = side * rng.uniform(0.3, 1.2)
        ln = rng.uniform(0.08, 0.38) * r
        sgn = rng.choice([-1, 1])
        t = np.linspace(0, 1, 6)
        xx = x0 + sgn * ln * np.cos(ang) * t
        yy = edge_y + ln * np.sin(ang) * t
        col = np.clip(lerp(hexc('#F6C3DC'), hexc('#C0638F'), rng.uniform(0, 0.5)), 0, 1)
        draw_poly(np.stack([xx, yy], -1), col, max(0.8, 0.9 * (r / 70)))
    cmask_d = cv2.resize(cmask, (W, H), interpolation=cv2.INTER_AREA)
    crgb_d = cv2.resize(crgb[..., ::-1], (W, H), interpolation=cv2.INTER_AREA)   # premult RGB
    # ---- قطن منفوش (سحابة): fbm + ظل/إضاءة ناعمة، بيتجمع ناحية الغزل ----
    def fbm(sigmas, weights):
        acc = np.zeros((H, W))
        for sg, wt in zip(sigmas, weights):
            n_ = cv2.GaussianBlur(rng.randn(H, W), (0, 0), sg)
            acc += wt * n_ / (n_.std() + 1e-9)
        return acc / sum(weights)
    F = fbm([46, 22, 11, 5.5, 2.6], [1.0, 0.9, 0.7, 0.45, 0.25])
    F2 = fbm([30, 12, 5], [1.0, 0.7, 0.4])
    tshape = sm((X - xs0) / max(xt - xs0, 1))
    sg_x = sig * 1.7 * (1 - 0.78 * tshape) * (1 + 0.25 * F2)
    env = np.exp(-((Y - cy) / np.maximum(sg_x, 4)) ** 2) * sm(X / (W * 0.22)) ** 0.8
    dens = env * (0.62 + 0.55 * np.clip(0.5 + 0.5 * F, 0, 1)) * (1 - sm((X - (xt + bw * 0.2)) / (bw * 0.5)))
    ac = sm((dens - 0.12) / 0.62)
    Fb = cv2.GaussianBlur(F, (0, 0), 2.2)
    gx = cv2.Sobel(Fb, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(Fb, cv2.CV_64F, 0, 1, ksize=3)
    light = np.clip(0.5 - 0.9 * (gx * -0.4 + gy * -0.9) / (np.abs(gx).max() + np.abs(gy).max() + 1e-9) * 4, 0, 1)
    br = np.clip(0.80 + 0.16 * light + 0.07 * np.clip(F2, -1.5, 1.5) / 1.5 + 0.06 * (dens - 0.5), 0, 1.0)
    cl_col = lerp(hexc('#C9CFD2'), hexc('#FFFFFF'), np.clip(br, 0, 1) ** 1.6)
    cloud_pm = cl_col * ac[..., None]
    fa = np.clip(cmask_d, 0, 1) * 0.55
    crgb_d = crgb_d * 0.65 + cloud_pm * (1 - fa[..., None])
    cmask_d = np.clip(fa + ac * (1 - fa), 0, 1)

    # ---- دمج ----
    a_w = walpha
    rgb = wool * a_w[..., None] + crgb_d * (1 - a_w[..., None])
    a = a_w + cmask_d * (1 - a_w)
    fade = sm(X / (W * 0.05)) * sm((W - X) / (W * 0.10))
    out = np.zeros((H, W, 4))
    out[..., :3] = np.clip(rgb / np.maximum(a, 1e-4)[..., None], 0, 1)
    out[..., 3] = np.clip(a * fade, 0, 1)
    return (out * 255).astype(np.uint8)

if __name__ == '__main__':
    from PIL import Image
    name = sys.argv[1]
    if name == 'lens':
        img = render(1400, 700, 105, 420, seed=3, n_fib=120)
    else:
        img = render(2400, 260, 34, 190, seed=11, n_fib=70, fib_w=1.0)
    Image.fromarray(img, 'RGBA').save(f'/home/claude/thread_{name}.png')
    bg = Image.new('RGBA', (img.shape[1], img.shape[0]), (13, 10, 7, 255))
    bg.alpha_composite(Image.fromarray(img, 'RGBA'))
    bg.convert('RGB').save(f'/home/claude/tex/{name}_preview.png')
    print('ok', img.shape)