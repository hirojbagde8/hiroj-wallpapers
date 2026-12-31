"""A small drawing kit for layered wallpapers.

Every scene is painted twice at once: what lies behind the clock, and the subject that stands in front of it. That is why
the app can put the time between the two without cutting anything out of a finished picture.
"""
import json, os
import numpy as np
import skia
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

W, H = 1200, 2400
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
U, V = X / W, Y / H


def hexc(s):
    s = s.lstrip('#')
    return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if np.ndim(a) == 1 or np.ndim(b) == 1:
        t = t[..., None] if np.ndim(t) == 2 else t
    elif np.ndim(t) == 2 and np.ndim(a) == 3:
        t = t[..., None]
    return a + (b - a) * t


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(t, *stops):
    """Colours along t (0..1): ramp(t, (0, '#..'), (1, '#..')), eased so that no band shows."""
    t = np.clip(np.asarray(t, np.float32), 0, 1)
    ps = [s[0] for s in stops]
    cs = np.stack([hexc(s[1]) if isinstance(s[1], str) else s[1] for s in stops])
    return np.stack([np.interp(t, ps, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def noise(freq, seed, shape=None, aspect=None):
    """Smooth noise in 0..1; freq is how many blobs fit across the width."""
    h, w = shape or (H, W)
    r = np.random.default_rng(seed)
    fx, fy = freq, (aspect or 1) * freq * h / w
    gw, gh = int(np.ceil(fx)) + 4, int(np.ceil(fy)) + 4
    g = r.random((gh, gw)).astype(np.float32)
    ys, xs = np.linspace(1, 1 + fy, h, dtype=np.float32), np.linspace(1, 1 + fx, w, dtype=np.float32)
    m = nd.map_coordinates(g, np.meshgrid(ys, xs, indexing='ij'), order=3, mode='reflect', prefilter=False)
    return m


def fbm(freq, seed, oct=6, gain=.5, aspect=1, shape=None, ridge=False):
    s, a, n = 0, 1, 0
    for i in range(oct):
        v = noise(freq * 2 ** i, seed + i * 17, shape, aspect)
        if ridge:
            v = 1 - np.abs(v * 2 - 1) * 2.2
        s = s + v * a
        n += a
        a *= gain
    return s / n


def line(freq, seed, oct=7, gain=.5, ridge=False):
    """One row of noise across the width, about 0..1."""
    r = np.random.default_rng(seed)
    x, s, a, n = np.linspace(0, 1, W, dtype=np.float32), 0, 1, 0
    for i in range(oct):
        f = freq * 2 ** i
        g = r.random(int(f) + 6)
        v = nd.map_coordinates(g, [1.5 + x * f], order=3 if i < 3 else 1, prefilter=False)
        if ridge:
            v = 1 - np.abs(v * 2 - 1)
        s, n, a = s + v * a, n + a, a * gain
    return s / n


def warp(img, dx, dy, mode='reflect'):
    c = [Y + dy, X + dx]
    if img.ndim == 2:
        return nd.map_coordinates(img, c, order=1, mode=mode)
    return np.stack([nd.map_coordinates(img[..., k], c, order=1, mode=mode) for k in range(img.shape[-1])], -1)


def blur(a, r):
    if r <= 0:
        return a
    if r > 12:  # big blurs on a small copy
        k = max(2, int(r / 5))
        h, w = a.shape[0] // k, a.shape[1] // k
        s = a[:h * k, :w * k].reshape((h, k, w, k) + a.shape[2:]).mean((1, 3))
        s = nd.gaussian_filter(s, (r / k, r / k) + (0,) * (a.ndim - 2), mode='nearest')
        z = (a.shape[0] / h, a.shape[1] / w) + (1,) * (a.ndim - 2)
        return nd.zoom(s, z, order=1, mode='nearest', grid_mode=True)[:a.shape[0], :a.shape[1]].astype(np.float32)
    return nd.gaussian_filter(a, (r, r) + (0,) * (a.ndim - 2), mode='nearest')


def disc(cx, cy, r, soft=1.2):
    return np.clip((r - np.hypot(X - cx, Y - cy)) / soft + .5, 0, 1)


def halo(cx, cy, r, p=2.):
    """Light falling off from a point, 1 at the middle."""
    return 1 / (1 + (np.hypot(X - cx, Y - cy) / r) ** p)


def stars(n, seed, big=.06, bottom=1., tint=True):
    r = np.random.default_rng(seed)
    o = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        x, y = r.random() * W, r.random() * H * bottom
        a = r.random() ** 3.2 * .9 + .1
        s = .7 + 1.1 * r.random() ** 2 + (2.2 * r.random() if r.random() < big else 0)
        c = np.array([1, 1, 1], np.float32)
        if tint:
            c = mix(np.array([.72, .82, 1], np.float32), np.array([1, .88, .72], np.float32), np.float32(r.random()))
        k = int(s * 7) + 2
        x0, x1, y0, y1 = max(0, int(x) - k), min(W, int(x) + k), max(0, int(y) - k), min(H, int(y) + k)
        if x1 <= x0 or y1 <= y0:
            continue
        d = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y)
        g = np.exp(-(d / s) ** 2) + (.10 * np.exp(-d / (s * 2.2)) if s > 1.6 else 0)
        o[y0:y1, x0:x1] += g[..., None] * c * a
    return o


# ---------------------------------------------------------------- vector shapes

class Pen:
    """Vector drawing (skia) on a clear sheet; .get() gives colour and coverage as arrays."""

    def __init__(self):
        self.s = skia.Surface(W, H)
        self.c = self.s.getCanvas()
        self.c.clear(0)

    @staticmethod
    def col(c, a=1.):
        r = hexc(c) if isinstance(c, str) else c
        return skia.Color4f(float(r[0]), float(r[1]), float(r[2]), float(a))

    def paint(self, c='#ffffff', a=1., stroke=None, blur=0, grad=None, cap=True):
        p = skia.Paint(AntiAlias=True)
        p.setColor4f(self.col(c, a), None)
        if grad:  # ((x0,y0),(x1,y1),[(pos,col[,alpha])])  or  ('r',(cx,cy),r,[...])
            st = grad[-1]
            cs = [self.col(s[1], s[2] if len(s) > 2 else 1).toColor() for s in st]
            ps = [s[0] for s in st]
            p.setShader(skia.GradientShader.MakeRadial(grad[1], grad[2], cs, ps) if grad[0] == 'r' else skia.GradientShader.MakeLinear([grad[0], grad[1]], cs, ps))
        if stroke:
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(stroke)
            if cap:
                p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p

    def path(self, pts, close=True, smooth=False):
        p = skia.Path()
        pts = [(float(a), float(b)) for a, b in pts]
        if smooth:
            n = len(pts)
            g = (lambda i: pts[i % n]) if close else (lambda i: pts[max(0, min(n - 1, i))])
            p.moveTo(*pts[0])
            for i in range(n if close else n - 1):
                a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
                p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])
        else:
            p.moveTo(*pts[0])
            for q in pts[1:]:
                p.lineTo(*q)
        if close:
            p.close()
        return p

    def poly(self, pts, smooth=False, **k):
        self.c.drawPath(self.path(pts, True, smooth), self.paint(**k))
        return self

    def curve(self, pts, w, smooth=True, **k):
        self.c.drawPath(self.path(pts, False, smooth), self.paint(stroke=w, **k))
        return self

    def svg(self, d, x=0, y=0, sx=1, sy=None, rot=0, **k):
        p = skia.Path()
        q = skia.ParsePath.FromSVGString(d) if hasattr(skia, 'ParsePath') else None
        if q is None:
            raise RuntimeError('no svg paths')
        m = skia.Matrix()
        m.setScale(sx, sy if sy is not None else sx)
        m.postRotate(rot)
        m.postTranslate(x, y)
        q.transform(m)
        self.c.drawPath(q, self.paint(**k))
        return self

    def circle(self, x, y, r, **k):
        self.c.drawCircle(float(x), float(y), float(r), self.paint(**k))
        return self

    def oval(self, x, y, rx, ry, rot=0, **k):
        self.c.save(); self.c.translate(float(x), float(y)); self.c.rotate(float(rot))
        self.c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), self.paint(**k)); self.c.restore()
        return self

    def rect(self, x0, y0, x1, y1, r=0, **k):
        self.c.drawRoundRect(skia.Rect.MakeLTRB(float(x0), float(y0), float(x1), float(y1)), r, r, self.paint(**k))
        return self

    def get(self):
        a = self.s.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) / 255
        al = a[..., 3]
        return a[..., :3], al


# ---------------------------------------------------------------- a scene

class Scene:
    def __init__(self, back, depth=0.):
        self.B = np.broadcast_to(np.asarray(back, np.float32), (H, W, 3)).copy()
        self.F = np.zeros((H, W, 3), np.float32)   # colour of the subject, premultiplied
        self.A = np.zeros((H, W), np.float32)
        self.DB = np.full((H, W), depth, np.float32)
        self.DF = np.full((H, W), np.nan, np.float32)

    def back(self, rgb, a=1., depth=None):
        """Paint behind the clock."""
        a = np.broadcast_to(np.asarray(a, np.float32), (H, W))
        self.B = self.B * (1 - a[..., None]) + rgb * a[..., None]
        if depth is not None:
            self.DB = self.DB * (1 - a) + depth * a
        return self

    def front(self, rgb, a=1., depth=.5):
        """Paint in front of the clock."""
        a = np.broadcast_to(np.asarray(a, np.float32), (H, W))
        self.F = self.F * (1 - a[..., None]) + rgb * a[..., None]
        self.A = self.A * (1 - a) + a
        d = np.broadcast_to(np.asarray(depth, np.float32), (H, W))
        self.DF = np.where(a > .5, d, self.DF)
        return self

    def add(self, rgb):
        """Light on the far scene."""
        self.B = 1 - (1 - np.clip(self.B, 0, 1)) * (1 - np.clip(rgb, 0, 1))
        return self

    def shine(self, rgb):
        """Light on the subject only."""
        r = np.clip(rgb, 0, 1) * self.A[..., None]
        self.F = self.F + (self.A[..., None] - self.F) * r
        return self

    def both(self, fn):
        """One change of colour for everything."""
        self.B = fn(self.B)
        a = np.maximum(self.A, 1e-4)[..., None]
        self.F = np.clip(fn(np.clip(self.F / a, 0, 1)), 0, 1) * self.A[..., None]
        return self

    def picture(self):
        return np.clip(self.B * (1 - self.A[..., None]) + self.F, 0, 1)

    def save(self, folder, grain=.012, vignette=.18, seed=1, q=90):
        v = 1 - vignette * sm(.45, 1.05, np.hypot((U - .5) * 1.1, (V - .5) * 1.05))
        n = np.random.default_rng(seed).normal(0, grain, (H, W)).astype(np.float32)
        n = (n + nd.gaussian_filter(n, .7) * 1.4) * .6
        fin = lambda c: np.clip(c * v[..., None] + n[..., None], 0, 1)
        p, b = fin(self.picture()), fin(np.clip(self.B, 0, 1))
        write(folder, p, b, self.A, self.DF, self.DB, q)
        return p


def spread(v, known):
    """Carries values outwards over the unknown part."""
    i = nd.distance_transform_edt(~known, return_distances=False, return_indices=True)
    return v[tuple(i)]


def write(folder, p, b, mask, near, far, q=90):
    """The four pictures the app wants: photo, scene without the subject, masks, depths."""
    os.makedirs(folder, exist_ok=True)
    im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    im(p).save(folder + '/p.webp', quality=q, method=6)
    im(b).resize((1000, 2000), Image.LANCZOS).save(folder + '/b.webp', quality=84, method=6)
    m = np.clip((mask - .02) / .96, 0, 1)
    need = blur((nd.maximum_filter(m, 9) > .04).astype(np.float32), 1.5)
    im(np.concatenate([m, need], 1)).save(folder + '/m.webp', quality=92, method=6)
    small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((300, 600), Image.BILINEAR))
    known = (mask > .5) & np.isfinite(near)
    if known.sum() < 50:
        near, known = np.full(mask.shape, .5, np.float32), np.ones(mask.shape, bool)
    f = spread(np.where(known, near, 0)[::4, ::4], known[::4, ::4])
    f = np.asarray(Image.fromarray(f.astype(np.float32)).resize((300, 600), Image.BILINEAR))
    f = nd.gaussian_filter(.58 + .42 * np.clip(f, 0, 1), 3)
    g = nd.gaussian_filter(small(np.clip(far, 0, 1)) * .52, 3)
    im(np.concatenate([f, g], 1)).save(folder + '/d.webp', quality=95, method=6)
    open(folder + '/x', 'w').write('1')


# ---------------------------------------------------------------- how it looks with the clock

FONTS = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/fonts/')


def argb(v):
    return [(v >> s & 255) / 255 for s in (16, 8, 0)]


def clock(look, w=600, text=('10', '48')):
    """A close stand-in for the app's own clock, for checking a design at the desk."""
    h = w * 2
    f = ImageFont.truetype(FONTS + look['font'] + '.ttf', 400)
    try:
        f.set_variation_by_axes([look.get('weight', 800)])
    except OSError:
        pass
    lay = look.get('layout', 0)
    lines = ['%s' % text[0], text[1]] if lay in (1, 3) else [text[0] + text[1]] if lay == 2 else [text[0] + ':' + text[1]]
    ref = f.getlength({0: '00:00', 2: '0000'}.get(lay, '00'))
    k = look.get('size', .9) * w * (.78 if lay in (1, 3) else 1) / ref
    ims = []
    for s in lines:
        b = f.getbbox(s)
        i = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8))
        ImageDraw.Draw(i).text((4 - b[0], 4 - b[1]), s, font=f, fill=255)
        ims.append(i.resize((max(1, int(i.width * k)), max(1, int(i.height * k * look.get('stretch', 1)))), Image.LANCZOS))
    gap = int(ims[0].height * .12)
    tot = sum(i.height for i in ims) + gap * (len(ims) - 1)
    wide = max(i.width for i in ims)
    if wide > .93 * w:
        z = .93 * w / wide
        ims = [i.resize((int(i.width * z), int(i.height * z)), Image.LANCZOS) for i in ims]
        tot = int(tot * z)
    m = Image.new('L', (w, h))
    y = int(look.get('y', .2) * h - tot / 2)
    for i in ims:
        m.paste(i, (int(look.get('x', .5) * w - i.width / 2), y))
        y += i.height + gap
    cov = np.asarray(m, np.float32) / 255
    ys = np.where(cov.max(1) > .1)[0]
    t = np.clip((np.arange(h) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)[:, None, None]
    c = np.array(argb(look['c1'])) * (1 - t) + np.array(argb(look['c2'])) * t
    return cov, np.broadcast_to(c, (h, w, 3))


def shot(folder, look, w=600):
    """The home screen: scene, clock, subject."""
    op = lambda n, s: np.asarray(Image.open(folder + '/' + n + '.webp').convert('RGB').resize(s, Image.LANCZOS), np.float32) / 255
    p, m = op('p', (w, w * 2)), op('m', (w * 2, w * 2))[:, :w, :1]
    cov, col = clock(look, w)
    a = cov[..., None] * (.55 if look.get('material') == 1 else 1)
    a = a * (1 - look.get('fade', 0) * V[::H // (2 * w), ::W // w][:2 * w, :w, None])
    sh = blur(cov, 9)[..., None] * .28 * (1 - m)
    back = p * (1 - sh)
    o = back * (1 - a) + col * a
    return np.clip(o * (1 - m) + p * m, 0, 1)
