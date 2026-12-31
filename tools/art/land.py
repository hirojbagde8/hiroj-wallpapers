"""Landscapes, drawn from noise and light."""
from kit import *

ALL = {}


def scene(name, cat, **look):
    def reg(fn):
        ALL[fn.__name__] = (fn, name, cat, look)
        return fn
    return reg


def peaks(y, amp, freq, seed, sharp=1.25, tilt=0):
    """A mountain line: heights in pixels from the top."""
    h = line(freq, seed, 8, .5, ridge=True)
    h = (h - h.min()) / (h.max() - h.min())
    return y - amp * h ** sharp + tilt * (np.linspace(-1, 1, W))


def below(h, soft=1.4):
    return np.clip((Y - h[None, :]) / soft + .5, 0, 1)


def rock(h, seed, dark, lit, snow=None, snowline=.35, sun=1, scale=1., contrast=1.):
    """Faces of a mountain under a low sun; snow keeps to the upper slopes."""
    d = np.maximum(Y - h[None, :], 0)
    # The slant of the faces follows a softened outline, or a steep summit would smear them.
    slant = np.maximum(Y - nd.gaussian_filter1d(h, 130, mode='nearest')[None, :], 0) * .22 * sun
    wx = (fbm(3 * scale, seed + 5, 4) - .5) * 160
    n = fbm(5 * scale, seed, 7, .55, aspect=.62, ridge=True)
    n = warp(n, wx + slant, wx * .6)
    g = nd.gaussian_filter(n, 1.2)
    l = (np.roll(g, 5 * sun, 1) - g) * 9 * contrast + (np.roll(g, 5, 0) - g) * 4 * contrast
    l = np.clip(.48 + l, 0, 1)
    c = mix(hexc(dark), hexc(lit), l)
    if snow:
        k = sm(snowline + .10, snowline - .10, d / H * 3 + (fbm(14 * scale, seed + 9, 5) - .5) * .5 + (.5 - l) * .30)
        c = mix(c, mix(hexc(snow[0]), hexc(snow[1]), sm(.25, .75, l)), k)
    return c


def pine(p, x, y, h, c, r, lean=0, a=1., thin=1.):
    """One conifer, branch by branch."""
    n = int(9 + h / 26)
    pts_l, pts_r = [], []
    w = h * .20 * thin
    for i in range(n):
        t = (i + 1) / n
        yy = y - h + h * .95 * t
        ww = w * t ** .85 * (.80 + .4 * r.random())
        pts_l += [(x - ww + lean * (1 - t), yy + h * .018 * r.random()), (x - ww * .42 + lean * (1 - t), yy - h * .004)]
        ww = w * t ** .85 * (.80 + .4 * r.random())
        pts_r += [(x + ww + lean * (1 - t), yy + h * .018 * r.random()), (x + ww * .42 + lean * (1 - t), yy - h * .004)]
    pts = [(x + lean, y - h)] + pts_r + [(x + w * .1, y), (x - w * .1, y)] + pts_l[::-1]
    # Left side was collected as outer,inner pairs from the top; reversed it runs inner,outer from the ground up.
    p.poly(pts, c=c, a=a)


def forest(h, seed, size, gap, c, spread_=.5, x0=-40, x1=W + 40, skip=None):
    r = np.random.default_rng(seed)
    p = Pen()
    x = x0
    while x < x1:
        s = size * (1 - spread_ + 2 * spread_ * r.random())
        i = int(np.clip(x, 0, W - 1))
        if skip is None or not skip(x):
            pine(p, x, h[i] + size * .16, s, c, r)
        x += gap * (.45 + 1.1 * r.random())
    return p.get()


def mist(seed, y, thick, freq=2.2):
    """A sheet of fog around one height."""
    n = fbm(freq, seed, 5, aspect=.28)
    return np.exp(-((Y - y - (n - .5) * thick * 1.6) / thick) ** 2) * sm(.22, .72, n + .12)


def clouds(seed, freq=2.4, aspect=.42, lo=.48, hi=.74, oct=7):
    n = fbm(freq, seed, oct, .52, aspect)
    q = fbm(freq * 1.7, seed + 40, 5, .5, aspect)
    n = warp(n, (q - .5) * 260, (q - .5) * 90)
    return sm(lo, hi, n), n


def mirror(img, y, seed, wave=9., squash=1., freq=30):
    """The part above y, upside down on moving water."""
    d = np.clip((Y - y) / (H - y), 0, 1)
    n = fbm(freq, seed, 4, .6, aspect=.10 + 0) - .5
    big = fbm(5, seed + 3, 3, .5, aspect=.12) - .5
    src = y - (Y - y) * squash + n * wave * (1 + 7 * d) + big * wave * 3 * d
    return np.stack([nd.map_coordinates(img[..., k], [np.clip(src, 0, y - 2), X + n * wave * (1 + 5 * d)], order=1, mode='nearest') for k in range(3)], -1)


# ----------------------------------------------------------------

@scene('Aurora Peaks', 'Nature', c1=-1, c2=-7208999, font='anton', size=.94, stretch=1.45, y=.235, fx=4)
def aurora():
    s = Scene(ramp(V / .62, (0, '#050a24'), (.45, '#0a2145'), (.8, '#12466a'), (1, '#2a7f8c')))
    s.add(stars(900, 3, bottom=.5) * .9)
    out = np.zeros((H, W, 3), np.float32)
    for i, (c1, c2, y0, amp, ph) in enumerate([('#37ffb0', '#7a4dff', 900, 190, .3), ('#19e6c0', '#d04dff', 760, 230, 2.1), ('#7dffcf', '#3f7bff', 1010, 150, 4.2)]):
        xs = np.linspace(0, 1, W)
        foot = y0 + amp * np.sin(xs * 5.2 + ph) + amp * .45 * np.sin(xs * 11 + ph * 2) + 40 * (line(4, 60 + i) - .5) * 4
        ray = line(46, 80 + i, 4, .6)
        ray = (ray - ray.min()) / (ray.max() - ray.min())
        up = foot[None] - Y
        tall = 560 + 420 * line(5, 90 + i)[None]
        k = np.where(up > 0, np.exp(-up / (tall * (.35 + .5 * ray[None]))), np.exp(up / 26))
        k = k * (.35 + .85 * ray[None] ** 1.3) * (.5 + .8 * line(3, 70 + i)[None])
        out += mix(hexc(c1), hexc(c2), np.clip(up / 620, 0, 1)) * k[..., None] * .82
    s.add(blur(out, 3)); s.add(blur(out, 60) * .55)
    h1 = peaks(1190, 330, 2.2, 21)
    c = rock(h1, 4, '#0d2140', '#2c6a8c', ('#3b7a9c', '#c8fff0'), .42)
    s.back(mix(c, hexc('#1f6178'), sm(0, 600, Y - h1[None])[..., None] * .75), below(h1), .25)
    h2 = peaks(1500, 640, 1.5, 47, 1.5)
    c = rock(h2, 11, '#071327', '#1c4766', ('#28577a', '#d6fff4'), .55, contrast=1.2)
    s.front(mix(c, hexc('#0f3a4f'), sm(200, 900, Y - h2[None])[..., None] * .8), below(h2), .15)
    lake = 1700
    full = s.picture()
    f = mirror(full, 1690, 5, 7)
    k = sm(lake - 8, lake + 8, Y)
    s.front(mix(f * .72, hexc('#03101f'), sm(lake, H * 1.05, Y)[..., None] * .75), k, .45)
    hb = 1690 + 26 * (line(3, 5) - .5)
    q, a = forest(np.full(W, 1706.) + 10 * line(3, 8), 9, 150, 26, '#041019', .55)
    s.front(q, a, .5)
    hf = 2230 - 210 * np.abs(np.linspace(-1, 1, W)) ** 1.8 + 60 * (line(4, 31) - .5)
    q, a = forest(hf, 12, 430, 74, '#01070d', .45, skip=lambda x: 330 < x < 860)
    s.front(q, a, .9); s.front(hexc('#01070d'), below(hf), .95)
    return s


@scene('Golden Dunes', 'Nature', c1=-1, c2=-10359, font='bebas', size=.96, stretch=1.6, y=.255, fx=1)
def dunes():
    s = Scene(ramp(V / .6, (0, '#3a2352'), (.35, '#a5486a'), (.65, '#f0835a'), (.88, '#ffc27a'), (1, '#ffe3ae')))
    s.add(halo(820, 1080, 190, 2.4)[..., None] * hexc('#ffd9a0') * .75)
    s.back(hexc('#fff3d2'), disc(820, 1080, 118, 2.5), 0.05)
    k, n = clouds(12, 1.6, .16, .52, .80)
    s.back(ramp(V / .5, (0, '#8f4a74'), (1, '#ffd2a0')), k * .45 * sm(1000, 500, Y), .05)
    far = 1240 - 150 * line(1.6, 4, 3) ** 1.5
    s.back(mix(hexc('#d9806a'), hexc('#f0a573'), sm(0, 160, Y - far[None])[..., None]), below(far, 3), .3)
    r = np.random.default_rng(6)
    xs = np.linspace(0, 1, W)
    data = [(1290, 200, .30, .9, '#ffbf7d', '#8e3f58'), (1500, 260, .72, 1.1, '#ffb16b', '#7a3252'), (1790, 330, .22, 1.3, '#ff9f58', '#5d2547'), (2140, 360, .86, 1.2, '#f08a4b', '#3f1a3a')]
    for i, (y, amp, cx, sh, lit, dark) in enumerate(data):
        d = xs - cx
        prof = np.exp(-np.abs(d) ** 1.35 * (3.2 + i * .3)) + .16 * np.sin(xs * 5 + i * 2.2)
        h = y - amp * prof
        rel = Y - h[None]
        # The crest runs down towards the eye in an S and parts light from shade.
        crest = cx + (.10 + .05 * i) * np.sin(rel / (330 + 60 * i)) * np.minimum(1, rel / 140) + rel / H * (.55 if i % 2 else -.45)
        side = sm(-.006, .010 + rel / 9000, (U - crest) * (1 if i % 2 else -1))
        rip = np.sin((rel * .16 + (U - cx) * 60 + (fbm(6, 30 + i, 4, aspect=.5) - .5) * 26)) * .5 + .5
        L = side * (.80 + .20 * rip) * (1 - .25 * sm(0, 900, rel))
        c = mix(hexc(dark), hexc(lit), L)
        c = mix(c, hexc('#ffb787'), (np.exp(-rel / (90 + 20 * i)) * .35 * (1 - .15 * i))[..., None])
        c = c + ((fbm(90, 50 + i, 3) - .5) * .05)[..., None]
        (s.back if i == 0 else s.front)(c, below(h, 1.8), .36 if i == 0 else .1 + .28 * i)
    p = Pen()
    # A small caravan on the second crest.
    for j in range(5):
        x, z = 742 + j * 78, 1.0
        i = int(x)
        d = xs - .72
        y = (1500 - 260 * (np.exp(-np.abs(d) ** 1.35 * 3.5) + .16 * np.sin(xs * 5 + 2.2)))[i] + 6
        body = [(-26, -40), (-20, -52), (-10, -50), (-4, -66), (6, -66), (12, -50), (22, -48), (27, -40), (34, -58), (40, -74), (52, -74), (54, -68), (44, -64), (38, -42), (28, -28), (24, -24), (22, 2), (18, 2), (17, -22), (-14, -22), (-16, 2), (-20, 2), (-22, -26), (-28, -30)]
        p.poly([(x + a * z, y + b * z) for a, b in body], c='#3b1836')
    q, a = p.get()
    s.front(q, a, .35)
    return s


@scene('Misty Pines', 'Nature', c1=-15778235, c2=-11629426, font='shoulders', weight=900, size=.94, stretch=1.65, y=.27, fx=1)
def pines():
    s = Scene(ramp(V, (0, '#8fb6b8'), (.25, '#bcd6cf'), (.5, '#e6ead6'), (1, '#dfe7d6')))
    s.add(halo(700, 620, 320, 2)[..., None] * hexc('#fff2cf') * .5)
    tone = ['#a9c6c2', '#86adab', '#5f8f90', '#3d7073', '#245458', '#123c42', '#08262c']
    for i, c in enumerate(tone):
        y = 860 + i * 205
        h = y - 190 * line(1.8 + .3 * i, 70 + i, 4) + 130 * (np.linspace(-1, 1, W) * (1 if i % 2 else -1)) * (.55 + .1 * i)
        q, a = forest(h, 40 + i, 130 + i * 72, 17 + i * 11, c, .42)
        put = s.back if i < 2 else s.front
        dep = .12 + .12 * i if i < 2 else (i - 2) / 5
        put(q, a, dep)
        put(mix(hexc(c), hexc('#e3ebdb'), sm(20, 330, Y - h[None])[..., None] * [.80, .74, .60, .42, .24, .10, 0][i]), below(h, 30), dep)
        if 1 < i < 6:
            s.front(hexc('#dfe9dd'), mist(100 + i, h.mean() + 170, 60) * [0, 0, .55, .42, .28, .14][i] * s.A, dep + .05)
        elif i < 2:
            s.back(hexc('#eef3e4'), mist(100 + i, h.mean() + 190, 80) * .7, dep)
    p = Pen()
    r = np.random.default_rng(4)
    for i in range(11):
        t = i / 10
        x, y = 330 + 250 * t + 26 * r.random(), 470 + 120 * abs(t - .35) + 30 * r.random()
        w = 15 + 7 * r.random()
        p.curve([(x - w, y - w * .5), (x - w * .4, y - w * .55), (x, y), (x + w * .4, y - w * .55), (x + w, y - w * .45)], 3.2, c='#3f6669', a=.85)
    q, a = p.get()
    s.back(q, a, .2)
    return s


@scene('Alpine Dawn', 'Nature', c1=-1, c2=-17505, font='anton', size=.94, stretch=1.4, y=.225, fx=2)
def alpine():
    s = Scene(ramp(V / .55, (0, '#1c2a5e'), (.4, '#5a5a9c'), (.72, '#e08e9b'), (1, '#ffd0a6')))
    s.add(stars(220, 8, bottom=.16) * .5)
    k, n = clouds(77, 1.9, .22, .50, .78)
    s.back(ramp(V / .5, (0, '#6f6fae'), (.6, '#ffb0a0'), (1, '#ffe2bd')), k * .7 * sm(1150, 350, Y), .05)
    h0 = peaks(1230, 300, 3, 5)
    s.back(mix(rock(h0, 3, '#6a6499', '#e79c9c', ('#8d86b8', '#ffc9b4'), .5, scale=1.3), hexc('#f3b6a8'), sm(0, 420, Y - h0[None])[..., None] * .8), below(h0), .3)
    x = np.linspace(-1, 1, W)
    main = 1560 - 1010 * np.exp(-np.abs(x + .12) ** 1.12 * 2.3) - 150 * (line(5, 14, 8, .55, True) - .5) * 1.6 - 70 * (line(16, 19, 6, .6, True) - .5)
    c = rock(main, 22, '#2d3266', '#c9728a', ('#5563a4', '#ffd9c0'), .80, sun=1, contrast=1.5)
    s.front(mix(c, hexc('#c98fa6'), sm(500, 1050, Y - main[None])[..., None] * .75), below(main), .1)
    h2 = 1800 - 330 * line(2.4, 33, 8, .5, True) ** 1.3 - 120 * np.abs(x) ** 1.5
    s.front(mix(rock(h2, 31, '#1d2450', '#6b5688', ('#3b4a8c', '#e7b8c4'), .42), hexc('#8b7aa8'), sm(80, 520, Y - h2[None])[..., None] * .7), below(h2), .35)
    s.front(hexc('#d8b3c4'), mist(9, 1830, 80) * .75 * s.A, .4)
    h3 = 2080 - 120 * line(2, 6, 4) - 60 * np.abs(x)
    q, a = forest(h3, 17, 250, 30, '#101a3a', .5)
    s.front(q, a, .7); s.front(mix(hexc('#101a3a'), hexc('#070d22'), sm(0, 300, Y - h3[None])[..., None]), below(h3), .8)
    return s


@scene('Volcano', 'Nature', c1=-1, c2=-32448, font='anton', size=.94, stretch=1.4, y=.24, fx=1)
def volcano():
    s = Scene(ramp(V / .7, (0, '#0a0716'), (.5, '#2a0f2b'), (.85, '#6d1d2c'), (1, '#b8401f')))
    s.add(stars(500, 4, bottom=.4) * .6)
    cx, top = 600, 990
    k, n = clouds(8, 3.2, .8, .36, .70)
    plume = np.exp(-((X - cx - (top - Y) * .16 - (n - .5) * 260) / (70 + np.maximum(top - Y, 0) * .30)) ** 2) * (Y < top + 40) * sm(0, 260, Y)
    fire = np.exp(-np.maximum(top - Y, 0) / 330)
    s.back(mix(mix(hexc('#1a1220'), hexc('#5b3a48'), n), ramp(n, (0, '#c2300d'), (.6, '#ff8a2a'), (1, '#ffe08a')), fire[..., None] * .95), np.clip(plume * (.35 + 1.1 * k), 0, 1), .15)
    s.add((halo(cx, top - 30, 210, 2.2) * .85)[..., None] * hexc('#ff6a24'))
    x = X[0] - cx
    r = np.random.default_rng(9)
    out = np.zeros((H, W, 3), np.float32)
    p = Pen()
    for i in range(130):
        a = r.normal(0, .55); v = 14 + 17 * r.random(); t0 = r.random() * 30
        q = [(cx + np.sin(a) * v * t * 1.0, top - np.cos(a) * v * t + .40 * t * t) for t in np.linspace(t0, t0 + 2.2, 5)]
        if q[-1][1] < 1500:
            p.curve(q, 1.4 + 3.2 * r.random(), c='#ffd27a' if r.random() < .5 else '#ff8b35', a=.9)
    q, a = p.get()
    s.back(q, a, .3); s.add(blur(q * a[..., None], 9) * 1.5)
    cone = top + .80 * np.maximum(np.abs(x) - 70, 0.) ** 1.0 + 26 * (line(9, 4) - .5) + 10 * np.cos(x / 22) * (np.abs(x) < 80)
    c = rock(cone, 6, '#120a14', '#50252c', contrast=1.2)
    d = np.maximum(Y - cone[None], 0)
    n1 = fbm(7, 91, 5, aspect=.4)
    lava = np.zeros((H, W), np.float32)
    for i, (sl, w0, ln) in enumerate([(-.42, 15, 900), (.10, 24, 1250), (.55, 13, 760), (-.12, 12, 1020), (.30, 9, 640)]):
        yy = Y - top
        px = cx + sl * yy * .9 + (np.sin(yy / 90 + i * 2) * 26 + (nd.gaussian_filter1d(np.random.default_rng(i).normal(0, 1, H), 40) * 300)[:, None] * .5) * sm(0, 300, yy)
        lava = np.maximum(lava, np.exp(-((X - px) / (w0 * (1 + np.maximum(yy, 0) / 900))) ** 2) * sm(-20, 20, yy) * sm(ln, ln * .55, yy) * (.65 + .7 * n1))
    c = mix(c, ramp(lava, (0, '#5a1010'), (.45, '#ff4a12'), (.8, '#ffb040'), (1, '#fff0b0')), sm(.10, .45, lava)[..., None])
    c = c + blur(lava, 26)[..., None] * hexc('#ff4a18') * .85
    s.front(mix(c, hexc('#2a0f1e'), sm(650, 1300, d)[..., None] * .7), below(cone), .15)
    h2 = 1930 - 190 * line(3, 15, 7, .5, True)
    s.front(rock(h2, 16, '#0a0610', '#34161f', scale=1.4), below(h2), .5)
    s.front(hexc('#7a2a22'), mist(6, 1880, 60) * .5 * s.A, .5)
    h3 = 2190 - 90 * line(2.4, 25, 4)
    q, a = forest(h3, 27, 270, 34, '#050309', .5)
    s.front(q, a, .85); s.front(hexc('#050309'), below(h3), .9)
    return s


@scene('Sail Away', 'Nature', c1=-1, c2=-14709, font='outfit', weight=800, size=.92, stretch=1.5, y=.27, fx=1)
def sail():
    hz = 1330
    s = Scene(ramp(V / (hz / H), (0, '#26315f'), (.35, '#7a4d86'), (.65, '#ea6d6a'), (.88, '#ffab63'), (1, '#ffdf9a')))
    s.add(halo(600, hz - 150, 260, 2.2)[..., None] * hexc('#ffd08a') * .7)
    s.back(hexc('#fff1c6'), disc(600, hz - 150, 190, 3), .05)
    k, n = clouds(31, 1.7, .14, .50, .76)
    s.back(ramp(V / .55, (0, '#4c3f77'), (.6, '#e0626c'), (1, '#ffc07a')), k * .75 * sm(hz, hz - 500, Y), .1)
    full = s.B.copy()
    w = mirror(full, hz, 14, 8, freq=26)
    d = np.clip((Y - hz) / (H - hz), 0, 1)
    gl = fbm(40, 21, 4, .6, aspect=.07)
    w = mix(w * .86, hexc('#1b2149'), (d ** .8 * .85)[..., None])
    path = np.exp(-((X - 600) / (90 + 330 * d)) ** 2) * sm(.52, .72, gl + .10 * (1 - d))
    w = 1 - (1 - np.clip(w, 0, 1)) * (1 - path[..., None] * hexc('#ffd890') * .95)
    s.back(w, sm(hz - 1, hz + 1, Y), .3)
    isl = hz + 4 - 60 * np.exp(-((X[0] - 180) / 170) ** 2) - 36 * np.exp(-((X[0] - 1030) / 190) ** 2) + 5 * line(14, 3)
    s.back(hexc('#7a3f6a'), below(isl) * (Y < hz + 2), .2)
    p = Pen()
    X0, Y0 = 600, 1690
    f = lambda q: [(X0 + a, Y0 + b) for a, b in q]
    p.curve(f([(0, -20), (6, -1040)]), 13, smooth=False, c='#2b1a33')
    p.poly(f([(16, -1030), (70, -760), (180, -420), (318, -130), (16, -116)]), grad=((X0, 0), (X0 + 330, 0), [(0, '#ffe9c9'), (.55, '#ffc48f'), (1, '#e97f63')]))
    p.poly(f([(-8, -960), (-60, -640), (-160, -330), (-268, -110), (-8, -96)]), grad=((X0 - 270, 0), (X0, 0), [(0, '#b04a5c'), (.6, '#f08a68'), (1, '#ffd0a0')]))
    for j in range(1, 6):
        t = j / 6
        p.curve(f([(16, -1030 + 900 * t), (150 * t + 20, -1000 + 905 * t), (300 * t, -1015 + 890 * t)]), 2.2, c='#a8505a', a=.35)
    p.poly(f([(-330, -78), (-250, -62), (0, -56), (250, -66), (372, -96), (300, 20), (210, 58), (-190, 58), (-280, 16)]), smooth=False, grad=((0, Y0 - 90), (0, Y0 + 60), [(0, '#7d3142'), (.35, '#4a1d38'), (1, '#1f1230')]))
    p.curve(f([(-322, -66), (-240, -50), (0, -44), (250, -54), (362, -84)]), 7, c='#ffb679', a=.9)
    p.curve(f([(-10, -108), (330, -128)]), 8, smooth=False, c='#2b1a33')
    p.poly(f([(8, -1040), (74, -1022), (8, -1002)]), c='#ff5a4f')
    q, a = p.get()
    q = q * (.93 + .07 * fbm(60, 5, 3, aspect=.3))[..., None]
    s.front(q, a, .65)
    # Its reflection breaks up in the waves.
    ry = Y0 + 50
    n = fbm(24, 41, 4, .6, aspect=.09) - .5
    src = [ry - (Y - ry) * 1.25 + n * 60, X + n * 210 * sm(ry, H, Y)]
    qa = nd.map_coordinates(a, src, order=1) * (Y > ry) * sm(ry + 640, ry, Y) * .72
    qc = np.stack([nd.map_coordinates(q[..., i], src, order=1) for i in range(3)], -1)
    s.front(mix(qc, hexc('#2a2350'), .42), qa, .55)
    foam = np.exp(-((Y - Y0 - 54 - 9 * np.sin(X / 40)) / 8) ** 2) * np.exp(-((X - X0) / 330) ** 4) * sm(.40, .62, fbm(50, 7, 3, aspect=.4))
    s.front(hexc('#ffe2c4'), foam * .9, .66)
    return s


@scene('Lighthouse', 'Nature', c1=-1, c2=-9250561, font='bebas', size=.96, stretch=1.5, y=.215, fx=4)
def lighthouse():
    hz = 1560
    s = Scene(ramp(V / (hz / H), (0, '#050b22'), (.5, '#0e2750'), (.85, '#24587f'), (1, '#4d8fa3')))
    s.add(stars(1100, 21, bottom=.6))
    mw = np.exp(-((X * .55 + Y * .83 - 1130 + (fbm(3, 2, 5) - .5) * 420) / 190) ** 2)
    s.add((mw * (.25 + 1.1 * fbm(6, 13, 6)))[..., None] * mix(hexc('#5a78d8'), hexc('#e6a6d0'), fbm(3, 19, 3)) * .62)
    lx, ly = 700, 905
    k, n = clouds(3, 2, .2, .52, .8)
    s.back(hexc('#2f6388'), k * .5 * sm(900, 1500, Y) * (Y < hz), .1)
    ang = np.arctan2(Y - ly, X - lx)
    dist = np.hypot(X - lx, Y - ly)
    for a0, w in [(np.pi - .16, .050), (-.10, .046)]:
        d = np.abs((ang - a0 + np.pi) % (2 * np.pi) - np.pi)
        s.add((np.exp(-(d / w) ** 2) * np.exp(-dist / 900) * .85 * (.8 + .4 * fbm(4, 6, 4)))[..., None] * hexc('#ffe9a8'))
    d = np.clip((Y - hz) / (H - hz), 0, 1)
    gl = fbm(30, 3, 5, .6, aspect=.09)
    sea = mix(ramp(d, (0, '#3a7a92'), (.3, '#163e63'), (1, '#06142c')), hexc('#9fe0e6'), (sm(.56, .78, gl) * (1 - d) * .55)[..., None])
    s.back(sea, sm(hz - 1, hz + 1, Y), .25)
    x = X[0]
    cl = 1665 - 330 * sm(300, 640, x) + 60 * (line(6, 5, 7, .55, True) - .5) + 200 * sm(1010, 1260, x)
    cl = np.where(x < 330, 1665 + (330 - x) * 1.4, cl)
    p = Pen()
    b = 1385
    p.poly([(lx - 96, b), (lx - 62, ly + 88), (lx + 62, ly + 88), (lx + 96, b)], grad=((lx - 96, 0), (lx + 96, 0), [(0, '#8fa9c4'), (.35, '#ffffff'), (1, '#42587c')]))
    for i in range(3):
        t0, t1 = .10 + i * .32, .25 + i * .32
        q = lambda t: (ly + 88 + (b - ly - 88) * t, 62 + 34 * t)
        (y0, w0), (y1, w1) = q(t0), q(t1)
        p.poly([(lx - w0, y0), (lx + w0, y0), (lx + w1, y1), (lx - w1, y1)], grad=((lx - 96, 0), (lx + 96, 0), [(0, '#8e1f36'), (.35, '#f2455a'), (1, '#4c1230')]))
    p.rect(lx - 88, ly + 72, lx + 88, ly + 92, 4, c='#22304f')
    for i in range(-4, 5):
        p.curve([(lx + i * 20, ly + 72), (lx + i * 20, ly + 40)], 3, smooth=False, c='#22304f')
    p.curve([(lx - 84, ly + 40), (lx + 84, ly + 40)], 4, smooth=False, c='#22304f')
    p.rect(lx - 48, ly - 42, lx + 48, ly + 72, 6, grad=((0, ly - 42), (0, ly + 72), [(0, '#fff7cf'), (1, '#ffc65a')]))
    for i in (-48, -16, 16, 48):
        p.curve([(lx + i, ly - 42), (lx + i, ly + 72)], 4, smooth=False, c='#22304f')
    p.poly([(lx - 66, ly - 40), (lx, ly - 118), (lx + 66, ly - 40)], grad=((lx - 66, 0), (lx + 66, 0), [(0, '#8e1f36'), (.4, '#f2455a'), (1, '#4c1230')]))
    p.circle(lx, ly - 124, 9, c='#22304f')
    for y, w in ((1120, 11), (1240, 12)):
        p.rect(lx - 14, y, lx - 14 + w * 2, y + 38, 10, c='#ffd98a')
    p.rect(lx + 60, b - 96, lx + 250, b + 20, 3, grad=((0, b - 90), (0, b + 10), [(0, '#c9d8e6'), (1, '#6b83a4')]))
    p.poly([(lx + 40, b - 92), (lx + 90, b - 160), (lx + 226, b - 160), (lx + 270, b - 92)], c='#7f2036')
    for i in (92, 160):
        p.rect(lx + i, b - 68, lx + i + 36, b - 26, 3, c='#ffd98a')
    q, a = p.get()
    s.front(q, a, .35)
    s.shine((halo(lx, ly + 10, 60, 2) * .55)[..., None] * hexc('#ffe6a0'))
    c = rock(cl, 44, '#0a1730', '#3a6484', scale=1.5, contrast=1.3)
    grass = sm(46, 6, Y - cl[None] - 30 * fbm(20, 9, 3))
    c = mix(c, hexc('#2d6a62'), grass[..., None] * .8)
    s.front(mix(c, hexc('#071127'), sm(300, 950, Y - cl[None])[..., None] * .8), below(cl), .5)
    fo = np.exp(-np.maximum(Y - 2010 - 60 * fbm(5, 8, 3), 0) / 60) * (Y > 2010) * sm(.45, .7, fbm(16, 77, 5, aspect=.5))
    h3 = 2140 + 50 * np.sin(np.linspace(0, 7, W)) + 40 * (line(5, 61) - .5)
    wv = mix(hexc('#123a5c'), hexc('#040c1e'), sm(0, 260, Y - h3[None]))
    s.front(wv, below(h3, 3), .85)
    fm = np.exp(-((Y - h3[None] - 12) / 15) ** 2) * sm(.38, .62, fbm(24, 71, 4, aspect=.5))
    s.front(hexc('#c9eef0'), fm * .85, .88)
    return s
