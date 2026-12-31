"""Streets, bridges, balloons and quiet places."""
from kit import *
from land import clouds, peaks, below, rock, line, forest, mist, mirror
from space import sphere, on_ball, nebula

ALL = {}


def scene(name, cat='City', **look):
    def reg(fn):
        ALL[fn.__name__] = (fn, name, cat, look)
        return fn
    return reg


@scene('Neon Skyline', c1=-1, c2=-45096, font='orbitron', weight=900, size=.94, stretch=1.9, y=.225, fx=3)
def neon():
    hz = 1720
    s = Scene(ramp(V / (hz / H), (0, '#070618'), (.5, '#1b1147'), (.82, '#5a1f78'), (1, '#ff4f9a')))
    s.add(stars(350, 6, bottom=.35) * .6)
    k, n = clouds(41, 2.2, .3, .45, .78)
    s.back(hexc('#3a1c6e'), k * .5 * sm(1300, 300, Y), .05)
    s.add((halo(600, 1500, 480, 2) * .6)[..., None] * hexc('#ff4f9a'))
    r = np.random.default_rng(11)
    lit = ['#ffd27a', '#7af0ff', '#ff7ad0', '#fff2cf']

    def tower(p, x, w, top, base, c0, c1, win, glow, step, kind=0):
        p.rect(x, top, x + w, base, 0, grad=((x, 0), (x + w, 0), [(0, c0), (.5, c1), (1, c0)]))
        if kind == 1:
            p.poly([(x, top + 1), (x + w * .5, top - w * .8), (x + w, top + 1)], grad=((x, 0), (x + w, 0), [(0, c0), (.5, c1), (1, c0)]))
        if kind == 2:
            for i in range(1, 4):
                p.rect(x + w * .12 * i, top - 34 * i, x + w * (1 - .12 * i), top - 34 * (i - 1) + 1, 0, grad=((x, 0), (x + w, 0), [(0, c0), (.5, c1), (1, c0)]))
        if kind:
            tip = top - (w * .8 if kind == 1 else 102)
            p.curve([(x + w / 2, tip), (x + w / 2, tip - 90 - 60 * r.random())], 4, smooth=False, c=c1)
            p.circle(x + w / 2, tip - 100, 5, c='#ff4f6a')
        col = lit[int(r.random() * 3.99)]
        m = max(5, step * .30)
        for yy in np.arange(top + step, base, step):
            row = r.random()
            for xx in np.arange(x + m, x + w - step * .55, step * .82):
                if r.random() < win * (1.5 if row > .8 else .8):
                    cc = col if r.random() < .75 else lit[int(r.random() * 3.99)]
                    p.rect(xx, yy, xx + step * .46, yy + step * .56, 1, c=cc, a=.35 + .6 * r.random())
        if glow:
            g = lit[1 + int(r.random() * 1.99)]
            side = x + (3 if r.random() < .5 else w - 3)
            p.curve([(side, top + 6), (side, base)], 5, smooth=False, c=g, a=.95)

    layers = [(26, 62, 105, 1330, 210, '#2e1760', '#43217c', .22, 0, 15, .2), (15, 88, 150, 1210, 330, '#1a1048', '#2c1a66', .30, .35, 19, .0), (9, 130, 215, 1120, 480, '#0c0a2c', '#1c1450', .36, .7, 25, .5)]
    for i, (n_, w0, w1, y0, amp, c0, c1, win, gl, st, dep) in enumerate(layers):
        p = Pen()
        xs = np.linspace(-60, W - 40, n_) + r.normal(0, 16, n_)
        for j, x in enumerate(xs):
            w = w0 + (w1 - w0) * r.random()
            mid = 1 - abs((x + w / 2 - 600) / 700)
            top = y0 + 120 - amp * mid * (.55 + .9 * r.random()) + (0 if i < 2 else 330 * (1 - (abs(x + w / 2 - 600) / 600)) ** 1)
            tower(p, x, w, top, hz + 6, c0, c1, win, r.random() < gl, st, int(r.random() * 3) if i else 0)
        if i == 1:
            tower(p, 505, 178, 700, hz + 6, '#120c38', '#2a1a68', .42, True, 20, 2)
            p.curve([(505 + 3, 706), (508, hz)], 6, smooth=False, c='#5ff2ff'); p.curve([(680, 706), (680, hz)], 6, smooth=False, c='#ff4fc0')
        q, a = p.get()
        gw = blur(np.clip(q - .45, 0, 1) * a[..., None], 12) * 1.5
        if i == 0:
            s.back(q, a, dep); s.back(hexc('#c23a8c'), a * sm(1100, hz, Y) * .55); s.add(gw * .5)
        else:
            s.front(q, a, dep); s.shine(gw); s.front(hexc('#a02c86'), s.A * sm(1200, hz, Y) * (.45 if i == 1 else .18) * (a > .5), dep)
    f = mirror(s.picture(), hz, 13, 11, .95, 34)
    d = np.clip((Y - hz) / (H - hz), 0, 1)
    streak = nd.gaussian_filter1d(f, 26, axis=0)
    g = f * .35 + streak * .75
    s.front(np.clip(mix(g, hexc('#060414'), (d ** .8 * .62)[..., None]), 0, 1), sm(hz - 1, hz + 1, Y), .7 + .3 * d)
    s.front(hexc('#ff8fc8'), np.exp(-np.abs(Y - hz) / 2.4) * .7, .7)
    return s


@scene('Retro Sun', c1=-6225921, c2=-45135, font='audiowide', size=.92, stretch=1.7, y=.27, fx=4)
def retro():
    hz = 1500
    s = Scene(ramp(V / (hz / H), (0, '#0a0322'), (.45, '#2b0a57'), (.8, '#8a1b86'), (1, '#ff4f8b')))
    s.add(stars(800, 4, bottom=.45))
    cx, cy, r = 600, 1130, 430
    s.add((halo(cx, cy, 430, 2.4) * .55)[..., None] * hexc('#ff3f9a'))
    t = (Y - cy + r) / (2 * r)
    cut = np.ones((H, W), np.float32)
    for i in range(9):
        y0 = .46 + i * .062
        w = .006 + i * .0042
        cut *= 1 - (sm(-.0012, .0012, t - y0) * sm(.0012, -.0012, t - y0 - w))
    s.back(ramp(t, (0, '#fff27a'), (.4, '#ffb13d'), (.7, '#ff4f7a'), (1, '#d41f9c')), disc(cx, cy, r, 2.4) * cut, .08)
    h = 1500 - 330 * line(3.2, 17, 7, .55, True) ** 1.2 * (.35 + .9 * np.abs(np.linspace(-1, 1, W)) ** 1.1)
    s.back(ramp((Y - h[None]) / 300, (0, '#3b1a80'), (1, '#12083a')), below(h), .3)
    e = np.exp(-np.abs(Y - h[None]) / 2.2) + .35 * np.exp(-np.abs(Y - h[None]) / 14)
    s.add((np.clip(e, 0, 1) * .9)[..., None] * hexc('#46e6ff'))
    # Glass pyramids in front of the sun.
    def tri(x, y0, w, hh, dep, c0, c1, edge):
        p = Pen()
        ap, L, R, M = (x, y0 - hh), (x - w, y0), (x + w, y0), (x + w * .28, y0 + w * .10)
        p.poly([ap, L, M], grad=(ap, L, [(0, c1), (1, c0)])); p.poly([ap, M, R], grad=(ap, R, [(0, c0), (1, '#070219')]))
        for a_, b_ in ((ap, L), (ap, M), (ap, R), (L, M), (M, R)):
            p.curve([a_, b_], 5, smooth=False, c=edge)
        q, a = p.get()
        s.front(q, a, dep)
        l = Pen()
        for a_, b_ in ((ap, L), (ap, M), (ap, R)):
            l.curve([a_, b_], 6, smooth=False, c=edge)
        q, a = l.get()
        g = blur(q * a[..., None], 14)
        s.shine(np.clip(g * 2.0, 0, 1)); s.add(np.clip(g * 1.6, 0, 1))
    tri(255, 1530, 250, 520, .15, '#16093f', '#5a2a9a', '#ff5fd0'); tri(960, 1530, 235, 460, .15, '#16093f', '#5a2a9a', '#ff5fd0')
    tri(600, 1600, 390, 960, .4, '#12082f', '#3b2a9a', '#5ff0ff')
    # The endless floor.
    d = np.maximum(Y - hz, .5) / (H - hz)
    gy = np.log(d + .004) * 5.2
    lx = np.abs(((X - 600) / (90 * (d * 3.1 + .10))) % 1 - .5)
    ly = np.abs(gy % 1 - .5)
    wx, wy = .010 + .010 / (d * 8 + .3), .030
    g = np.clip(np.exp(-((.5 - lx) / wx) ** 2) + np.exp(-((.5 - ly) / wy) ** 2), 0, 1)
    gg = np.clip(np.exp(-(.5 - lx) / (wx * 5)) + np.exp(-(.5 - ly) / (wy * 4)), 0, 1)
    base = ramp(d, (0, '#7a1f8f'), (.12, '#2a0c55'), (1, '#0a0322'))
    path = np.exp(-((X - 600) / (170 + 700 * d)) ** 2) * (1 - d) * .55
    fl = base + path[..., None] * hexc('#ff5f9a') + gg[..., None] * hexc('#c02fd0') * .35 + g[..., None] * mix(hexc('#ff6fd8'), hexc('#58e8ff'), sm(0, .9, d)) * .95
    a = sm(hz - 1, hz + 1, Y)
    keep = s.A.copy()
    tri_c, tri_a, tri_d = s.F.copy(), s.A.copy(), s.DF.copy()
    s.front(np.clip(fl, 0, 1), a * (1 - keep), .6 + .4 * np.clip(d, 0, 1))
    return s


@scene('Sea Link', c1=-1, c2=-15489, font='bebas', size=.96, stretch=1.5, y=.215, fx=4)
def sealink():
    hz = 1690
    s = Scene(ramp(V / (hz / H), (0, '#0a1230'), (.45, '#2b2f66'), (.78, '#a0506f'), (1, '#ffad72')))
    s.add(stars(420, 8, bottom=.35) * .6)
    k, n = clouds(66, 1.7, .16, .48, .76)
    s.back(ramp(V / .65, (0, '#2f2f62'), (.65, '#b95a72'), (1, '#ffc58c')), k * .8 * sm(1650, 500, Y), .06)
    r = np.random.default_rng(3)
    p = Pen()
    x = -10
    while x < W:
        w, hh = 14 + 34 * r.random(), 40 + 200 * r.random() ** 2.2 * (1 + .7 * np.sin(x / 200))
        p.rect(x, hz - hh, x + w, hz, 1, c='#5b3560')
        for yy in np.arange(hz - hh + 7, hz - 5, 10):
            for xx in np.arange(x + 4, x + w - 4, 8):
                if r.random() < .33:
                    p.rect(xx, yy, xx + 3.2, yy + 4, 0, c='#ffdca0', a=.8)
        x += w + 2 + 9 * r.random()
    q, a = p.get()
    s.back(mix(q, hexc('#e58a78'), (sm(hz - 260, hz, Y) * .45)[..., None]), a, .2)
    # The bridge: two towers and their fans of cables, seen from the water.
    p, g = Pen(), Pen()
    deck = lambda x: 1500 + (np.asarray(x) - 600) * .055 - 40 * np.cos((np.asarray(x) - 600) / 760)
    for cx, z, top in ((445, 1.0, 545), (1010, .60, 950)):
        dy = float(deck(cx))
        for sd in (-1, 1):
            for i in range(1, 21):
                xx = cx + sd * (26 + i * 27 * z)
                yy = float(deck(xx))
                t0 = top + 120 * z + i * 7.2 * z - 7.2 * z
                p.curve([(cx + sd * 5 * z, t0), (xx, yy)], 2.6 * z + .6, smooth=False, c='#ffd9b0', a=.85)
        for sd in (-1, 1):
            p.poly([(cx + sd * 3 * z, top), (cx + sd * 24 * z, top + 10 * z), (cx + sd * 92 * z, dy - 40 * z), (cx + sd * 74 * z, hz + 10), (cx + sd * 40 * z, hz + 10), (cx + sd * 62 * z, dy - 30 * z), (cx - sd * 1 * z, top + 330 * z)], grad=((cx - 90 * z, 0), (cx + 90 * z, 0), [(0, '#fff0da'), (.45, '#d9a08a'), (.6, '#7a4a68'), (1, '#4b2c55')]))
        p.rect(cx - 70 * z, dy - 90 * z, cx + 70 * z, dy - 66 * z, 2, c='#a86a74')
        p.rect(cx - 120 * z, hz - 26 * z, cx + 120 * z, hz + 8, 5, grad=((cx - 120 * z, 0), (cx + 120 * z, 0), [(0, '#caa08e'), (1, '#4b2c55')]))
        g.circle(cx, top - 6, 7 * z + 2, c='#ff5a5a')
    xs = np.linspace(-20, W + 20, 60)
    yy = deck(xs)
    p.poly([(a_, b_) for a_, b_ in zip(xs, yy)] + [(a_, b_ + 34 - 10 * a_ / W) for a_, b_ in zip(xs[::-1], yy[::-1])], grad=((0, 1430), (0, 1560), [(0, '#8a5a72'), (1, '#3a2148')]))
    p.curve([(a_, b_) for a_, b_ in zip(xs, yy)], 5, smooth=False, c='#ffe2b8')
    for xx in np.arange(20, W, 178):
        if min(abs(xx - 445), abs(xx - 1010)) > 90:
            y0 = float(deck(xx)) + 24
            p.poly([(xx - 15, y0), (xx + 15, y0), (xx + 11, hz + 6), (xx - 11, hz + 6)], grad=((xx - 14, 0), (xx + 14, 0), [(0, '#c08a80'), (1, '#40264e')]))
    for xx in np.arange(10, W, 37):
        g.circle(xx, float(deck(xx)) - 15, 3.4, c='#fff0c4')
        g.circle(xx + 18, float(deck(xx)) - 3, 2.6, c='#ff5a4a' if int(xx) % 2 else '#fff6da')
    q, a = p.get()
    s.front(q, a, .4)
    q, a = g.get()
    s.front(q, a, .42); gl = np.clip(blur(q * a[..., None], 7) * 2.6, 0, 1); s.add(gl); s.shine(gl)
    f = mirror(s.picture(), hz, 23, 9, 1.0, 30)
    d = np.clip((Y - hz) / (H - hz), 0, 1)
    f = f * .4 + nd.gaussian_filter1d(f, 20, axis=0) * .65
    w_ = mix(f * .95, hexc('#0d1433'), (d ** .8 * .72)[..., None])
    s.front(np.clip(w_, 0, 1), sm(hz - 1, hz + 1, Y), .55 + .45 * d)
    # Rocks on the shore.
    h = 2330 - 170 * np.abs(np.linspace(-1, 1, W) + .1) ** 1.5 - 90 * (line(5, 6, 6, .55, True) - .5)
    s.front(rock(h, 5, '#07081a', '#5a3a52', scale=1.8), below(h), .95)
    return s


@scene('Paper Canyon', cat='Art', c1=-1, c2=-9549, font='fredoka', weight=700, size=.90, stretch=1.45, y=.25, fx=1)
def paper():
    s = Scene(ramp(V, (0, '#ffe6b8'), (.5, '#ffc98f'), (1, '#ff9f7a')))
    tex = (fbm(130, 3, 3, .7) - .5) * .05
    s.B += tex[..., None]
    s.back(hexc('#fff6e0'), disc(600, 1010, 250, 1.6), .05)
    cols = ['#ffb27a', '#f98e6a', '#e8695f', '#c94a5e', '#9c3560', '#6c2759', '#431c4a', '#25123a']
    x = np.linspace(-1, 1, W)
    for i, c in enumerate(cols):
        t = i / (len(cols) - 1)
        gap = 300 + 40 * i
        y = 760 + 175 * i
        g = 330 * (1 - .35 * t) * sm(.10 + .05 * i, 1.0, np.abs(x + .16 * np.sin(i * 1.9))) ** .9
        w = 30 * np.sin(x * (5 + i) + i * 1.7) + 16 * np.sin(x * (13 + 2 * i) + i)
        h = y - g + w + 60
        if i == 1:
            h = np.minimum(h, 1240 - 560 * np.exp(-((x + .34) / .17) ** 4) - 380 * np.exp(-((x + .05) / .13) ** 4) + 12 * np.sin(x * 40))
        a = below(h, 1.4)
        sh = nd.gaussian_filter(np.roll(a, -16, 0), 15) * .42 * (1 - a)
        (s.front if i else s.back)(hexc(cols[i]) * .25, sh * (s.A if i else 1), None if not i else (i - 1) / 6.5)
        if i:
            s.back(hexc('#7a2f3a'), sh * .55)
        col = hexc(c) * (1 + tex[..., None] * 1.6) + (np.exp(-np.abs(Y - h[None] - 2) / 2.4) * .16)[..., None]
        (s.front if i else s.back)(np.clip(col, 0, 1), a, (i - 1) / 6.5 if i else .3)
        if i in (2, 4, 6):
            p = Pen()
            r = np.random.default_rng(i)
            for j in range(3 if i < 6 else 2):
                xx = {2: (415, 900, 640), 4: (610, 1055, 200), 6: (170, 990)}[i][j] + 30 * r.normal()
                b = h[int(xx)] + 14; z = 46 + 22 * i
                p.curve([(xx, b), (xx, b - z * 1.9)], z * .30, smooth=False, c=cols[min(7, i + 1)])
                p.curve([(xx, b - z * .75), (xx - z * .55, b - z * .80), (xx - z * .55, b - z * 1.45)], z * .20, smooth=False, c=cols[min(7, i + 1)])
                p.curve([(xx, b - z * .55), (xx + z * .50, b - z * .60), (xx + z * .50, b - z * 1.15)], z * .20, smooth=False, c=cols[min(7, i + 1)])
            q, a2 = p.get()
            a2 = a2 * (1 - 0)
            sh = nd.gaussian_filter(np.roll(a2, 10, 0), 9) * .35
            s.front(hexc('#1a0a24'), sh * s.A, (i - 1) / 6.5); s.front(q * (1 + tex[..., None]), a2, i / 6.5)
    return s


@scene('Balloon Valley', cat='Nature', c1=-1, c2=-15253, font='fredoka', weight=700, size=.92, stretch=1.45, y=.23, fx=1)
def balloons():
    s = Scene(ramp(V / .65, (0, '#4a7fc4'), (.45, '#a9c4e0'), (.8, '#ffd9b8'), (1, '#ffe9c9')))
    s.add((halo(960, 1180, 330, 2) * .5)[..., None] * hexc('#ffe0a8'))
    k, n = clouds(51, 1.9, .22, .48, .74)
    s.back(hexc('#fff4e8'), k * .7 * sm(1250, 250, Y), .05)
    for i, (y, amp, dk, lt, sd) in enumerate(((1430, 150, '#c99a8a', '#f7d3b4', 4), (1580, 230, '#a5685e', '#efb088', 14), (1790, 300, '#7a4550', '#dc8c68', 25), (2080, 340, '#4a2a3e', '#b9654e', 37))):
        g = line(5 - i * .6, sd, 7, .5, True)
        g = (g - g.min()) / (g.max() - g.min())
        h = y - amp * g ** .9
        c = rock(h, sd, dk, lt, scale=1.3, contrast=.9)
        lay = .5 + .5 * np.sin((Y + (fbm(2, sd, 4) - .5) * 160) / (13 + 3 * i))
        c = c * (.93 + .09 * lay)[..., None]
        c = mix(c, hexc('#ffdfbf'), sm(60, 420, Y - h[None])[..., None] * (.80 - .16 * i))
        (s.back if i == 0 else s.front)(c, below(h), .3 if i == 0 else .1 + .2 * i)
    s.front(hexc('#20122a'), sm(2060, 2420, Y) * .75 * s.A, .8)

    def balloon(p, x, y, R, cols, n=11):
        t = np.linspace(0, 1, 26)
        prof = lambda q: np.where(q < .52, np.sqrt(np.clip(1 - ((q - .52) / .52) ** 2, 0, 1)), np.cos((q - .52) / .48 * 1.30) ** .92)
        ys = y - R * 1.05 + 2.35 * R * t
        ws = R * prof(t)
        edges = np.sin(np.linspace(-np.pi / 2, np.pi / 2, n + 1))
        for j in range(n):
            a_, b_ = edges[j], edges[j + 1]
            l = [(x + ws[i] * a_, ys[i]) for i in range(26)]; r_ = [(x + ws[i] * b_, ys[i]) for i in range(26)]
            p.poly(l + r_[::-1], c=cols[j % len(cols)])
        o = [(x - ws[i], ys[i]) for i in range(26)] + [(x + ws[i], ys[i]) for i in range(25, -1, -1)]
        p.poly(o, grad=('r', (x + R * .38, y - R * .42), R * 1.9, [(0, '#ffffff', .50), (.35, '#ffffff', .05), (.62, '#2a1030', .10), (1, '#2a1030', .72)]))
        yb = y + R * 1.30
        bw = R * .15
        for k_ in (-1, -.35, .35, 1):
            p.curve([(x + ws[-1] * k_, yb - 2), (x + bw * k_, yb + R * .34)], max(1, R * .014), smooth=False, c='#4a2f33')
        p.rect(x - bw, yb + R * .33, x + bw, yb + R * .58, R * .03, grad=((x - bw, 0), (x + bw, 0), [(0, '#5a3524'), (.6, '#c08a52'), (1, '#8a5a35')]))
        p.oval(x, yb + R * .05, R * .06, R * .10, c='#ffd76a')

    p = Pen()
    sets = [['#e8455a', '#ffd08a'], ['#2f7f9a', '#f4f0df'], ['#f08a3c', '#fff0cf', '#b8344e'], ['#6a4fa0', '#f7b0c0'], ['#f4c24a', '#c9414f', '#2d5f8a']]
    r = np.random.default_rng(2)
    for x, y, R, c in ((170, 950, 42, 1), (415, 1120, 34, 3), (1060, 1040, 38, 0), (820, 1190, 27, 2), (610, 1010, 24, 4), (1130, 1230, 22, 1), (70, 1210, 26, 2)):
        balloon(p, x, y, R, sets[c], 9)
    q, a = p.get()
    s.back(mix(q, hexc('#ffe0c0'), .22), a, .25)
    p = Pen(); balloon(p, 935, 905, 128, sets[1], 11)
    q, a = p.get(); s.front(q, a, .2)
    p = Pen(); balloon(p, 385, 905, 262, sets[2], 13)
    q, a = p.get(); s.front(q, a, .6)
    p = Pen(); balloon(p, 905, 1570, 150, sets[0], 11)
    q, a = p.get(); s.front(q, a, .75)
    return s


@scene('Jellyfish', cat='Nature', c1=-1, c2=-8265729, font='outfit', weight=800, size=.92, stretch=1.5, y=.235, fx=1)
def jelly():
    s = Scene(ramp(V, (0, '#0f5a8c'), (.3, '#0b2f6b'), (.65, '#0a1440'), (1, '#050618')))
    for i in range(7):
        x0 = 120 + i * 175
        a = np.exp(-((X - x0 - (Y * .28)) / (46 + Y * .05)) ** 2) * sm(1500, 0, Y) * (.10 + .16 * noise(2, i + 3, aspect=.2))
        s.add(a[..., None] * hexc('#7fe0ff'))
    k = fbm(3, 44, 6)
    s.add((sm(.45, .8, k) * .25)[..., None] * hexc('#2f4fc0'))

    def one(cx, cy, R, seed, hue, front, dep, alpha=1.):
        r = np.random.default_rng(seed)
        c0, c1, c2 = hue
        out, cov = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
        p = Pen()
        for i in range(15):
            t = (i / 14 - .5) * 1.72
            L = R * (2.6 + 2.6 * r.random()); ph = r.random() * 6
            pts = [(cx + t * R * (1 - .25 * u) + np.sin(u * 5 + ph) * R * .13 * (.3 + u), cy + R * .10 + u * L) for u in np.linspace(0, 1, 22)]
            for j in range(21):
                p.curve(pts[j:j + 2], max(1., R * .018 * (1 - j / 23)), smooth=False, c=c1, a=.75 * (1 - j / 22))
        q, a = p.get(); out = out * (1 - a[..., None]) + q * a[..., None]; cov = cov * (1 - a) + a
        p = Pen()
        for i in range(6):
            t = (i / 5 - .5) * .78; ph = r.random() * 6
            L = R * (1.9 + .9 * r.random())
            l, rr = [], []
            for u in np.linspace(0, 1, 40):
                x = cx + t * R * (1 - .1 * u) + np.sin(u * 4.2 + ph) * R * .12 * (.2 + u); w = R * .10 * (1 - u) ** .7 * (1 + .55 * np.sin(u * 46 + ph))
                l.append((x - w, cy + R * .02 + u * L)); rr.append((x + w, cy + R * .02 + u * L))
            p.poly(l + rr[::-1], smooth=True, grad=((0, cy), (0, cy + L), [(0, c0, .85), (.5, c1, .55), (1, c2, .05)]))
        q, a = p.get(); out = out * (1 - a[..., None]) + q * a[..., None]; cov = cov * (1 - a) + a
        # The bell: thin in the middle, bright at its rim.
        u, v = (X - cx) / R, (Y - cy) / R
        wav = .055 * np.cos(np.clip(u, -1, 1) * 24)
        dome_ = np.sqrt(np.clip(1 - np.abs(u) ** 2.3, 0, 1)) * .98
        inside = sm(-.006, .012, v + dome_) * sm(.012, -.006, v - .10 - wav - .06 * (1 - u * u)) * (np.abs(u) < 1)
        rim = np.exp(-np.maximum(v + dome_, 0) / .11) + np.exp(-np.abs(v - .10 - wav) / .05) * .9
        ribs = .5 + .5 * np.cos(np.arcsin(np.clip(u / np.maximum(dome_, .05), -1, 1) * .999) * 22)
        glow = np.exp(-((u / .50) ** 2 + ((v + .42) / .30) ** 2))
        b = mix(hexc(c2), hexc(c1), np.clip(rim * .8 + .22 * ribs + .2, 0, 1)); b = mix(b, hexc(c0), np.clip(glow * .85 + rim ** 2 * .35, 0, 1)[..., None])
        spots = np.zeros_like(cov)
        for i in range(40):
            a_, q_ = r.random() * 2 - 1, r.random()
            sx, sy = a_ * .82, -np.sqrt(max(0, 1 - abs(a_ * .82) ** 2.3)) * (.25 + .65 * q_)
            spots += np.exp(-((u - sx) ** 2 + (v - sy) ** 2) / (.012 + .012 * q_) ** 2)
        b = b + spots[..., None] * .35
        ba = inside * np.clip(.62 + rim * .35 + glow * .3, 0, .97)
        out = out * (1 - ba[..., None]) + np.clip(b, 0, 1) * ba[..., None]; cov = cov * (1 - ba) + ba
        c = np.clip(out / np.maximum(cov, 1e-3)[..., None], 0, 1)
        lum = halo(cx, cy - R * .2, R * .95, 2.3)[..., None] * hexc(c1) * .5
        s.add(lum * alpha)
        (s.front if front else s.back)(c, cov * alpha, dep)
        if front:
            s.shine(blur(out, 14) * .35)
    one(1010, 420, 82, 3, ('#d8fbff', '#58b9f0', '#1f3f9a'), False, .15, .6)
    one(170, 1180, 118, 5, ('#e2d8ff', '#8f7af0', '#2f2f9a'), False, .3, .75)
    one(960, 1640, 150, 7, ('#ffd8f0', '#e070d0', '#5a2f9a'), True, .25, .92)
    one(560, 960, 345, 9, ('#fff0fb', '#ff8fd0', '#5a3fc8'), True, .7)
    r = np.random.default_rng(6)
    b = np.zeros((H, W, 3), np.float32) + stars(420, 71, .12, tint=False) * hexc('#9fe8ff') * .55
    s.add(b)
    return s


@scene('Sakura Moon', cat='Nature', c1=-1, c2=-18751, font='shoulders', weight=900, size=.94, stretch=1.6, y=.215, fx=5)
def sakura():
    s = Scene(ramp(V, (0, '#101638'), (.4, '#35336e'), (.7, '#8a5a90'), (1, '#e79aa8')))
    s.add(stars(500, 9, bottom=.5) * .8)
    a, lam, z, *_, n = sphere(640, 900, 380, (0, 0, 1))
    k = on_ball(n, 1.5, 12, 7, .55)
    s.add((halo(640, 900, 430, 2.4) * .5)[..., None] * hexc('#ffe2c0'))
    s.back(ramp(k, (.25, '#f3cfae'), (.5, '#ffeed2'), (.75, '#fffdf2')), a, .04)
    for i, (y, c0, c1, sd) in enumerate(((1720, '#5a4a84', '#b27fa4', 3), (1860, '#443a72', '#9c6c98', 13))):
        h = peaks(y, 230, 2 + i, sd, .9)
        s.back(mix(hexc(c0), hexc(c1), sm(0, 260, Y - h[None])), below(h, 2), .2 + .1 * i)
    s.back(hexc('#f0b6b8'), mist(3, 1960, 90) * .6, .35)
    r = np.random.default_rng(12)
    wood, blo = [], []

    def grow(x, y, ang, L, w, lev):
        pts = [(x, y)]
        for i in range(6):
            ang += r.normal(0, .13); x += np.cos(ang) * L / 6; y += np.sin(ang) * L / 6
            pts.append((x, y))
            if lev >= 2 and r.random() < .75 or lev >= 3:
                blo.append((x, y, lev))
        wood.append((pts, w, lev))
        if lev < 5:
            for k_ in range(2 + (r.random() < .6)):
                grow(x, y, ang + r.normal(0, .55) + (.38 if k_ % 2 else -.38), L * (.66 + .18 * r.random()), w * .60, lev + 1)
            if lev < 4:
                q = pts[3]; grow(q[0], q[1], ang + (.85 if r.random() < .5 else -.85), L * .62, w * .42, lev + 2)

    grow(150, 2330, -1.35, 560, 92, 0)
    p = Pen()
    for pts, w, lev in sorted(wood, key=lambda q: q[2]):
        for j in range(len(pts) - 1):
            p.curve([pts[j], pts[j + 1]], max(2, w * (1 - .40 * j / 6)), smooth=False, c='#2a1a34')
        if w > 10:
            p.curve([(a_ + w * .22, b_ - w * .10) for a_, b_ in pts], w * .16, c='#6a4660', a=.8)
    q, a = p.get()
    s.front(q, a, .5)

    def petals(p, x, y, z, c, a=1.):
        t0 = r.random() * 6.28
        for i in range(5):
            t = t0 + i * 1.2566
            p.oval(x + np.cos(t) * z * .52, y + np.sin(t) * z * .52, z * .52, z * .38, np.degrees(t), c=c, a=a)
        p.circle(x, y, z * .17, c='#c23f70', a=a)

    for lay, (cnt, sp, z0, cols, dep) in enumerate(((5, 44, 13, ['#a85a8c', '#c26a98'], .45), (6, 40, 15, ['#e88fb4', '#f4a6c4', '#d979a6'], .6), (4, 34, 16, ['#ffd3e0', '#ffe8ee', '#ffb9d0'], .75))):
        p = Pen()
        for x, y, lev in blo:
            for i in range(cnt):
                if r.random() < (.55 + .1 * lev) * (.8 if lay else 1):
                    petals(p, x + r.normal(0, sp), y + r.normal(0, sp) - 10 * lay, z0 * (.7 + .7 * r.random()), cols[int(r.random() * len(cols) * .999)])
        q, a = p.get()
        sh = nd.gaussian_filter(np.roll(a, 10, 0), 9) * .35
        s.front(hexc('#3a1f4a'), sh * s.A, dep - .05); s.front(q, a, dep)
    h = 2270 - 150 * np.exp(-((np.linspace(-1, 1, W) + .72) / .55) ** 2)
    s.front(mix(hexc('#3a2a52'), hexc('#120d24'), sm(0, 160, Y - h[None])), below(h, 3), .85)
    p = Pen()
    for i in range(1300):
        x = r.random() * W; y0 = h[int(x)] + r.random() ** 1.5 * 130; L = 14 + 34 * r.random()
        p.curve([(x, y0), (x + r.normal(0, 7), y0 - L)], 2.6, smooth=False, c=['#4a3866', '#2c2145', '#6a4a78'][int(r.random() * 2.99)])
    for i in range(240):
        x = r.random() * W; petals(p, x, h[int(x)] + 10 + r.random() * 130, 5 + 5 * r.random(), '#ffc3d6', .9)
    q, a = p.get()
    s.front(q, a, .95)
    return s


@scene('Winter Cabin', cat='Nature', c1=-1, c2=-15253, font='bebas', size=.96, stretch=1.5, y=.225, fx=2)
def cabin():
    s = Scene(ramp(V / .65, (0, '#0b1433'), (.5, '#223a70'), (.85, '#6a7fb4'), (1, '#b9b6d8')))
    s.add(stars(900, 19, bottom=.5))
    k, n = clouds(3, 2, .2, .5, .8)
    s.back(hexc('#4f659c'), k * .4 * sm(1300, 400, Y), .05)
    q_ = np.linspace(-1, 1, W)
    h = 1420 - 900 * np.exp(-np.abs(q_ - .24) ** 1.12 * 2.7) - 420 * np.exp(-np.abs(q_ + .70) ** 1.1 * 3.4) - 150 * (line(6, 52, 8, .55, True) - .5)
    s.front(mix(rock(h, 9, '#27407a', '#8fa9d6', ('#5f7fbc', '#f2f6ff'), .8, contrast=1.2), hexc('#8f9cc8'), sm(260, 800, Y - h[None])[..., None] * .8), below(h), .05)
    r = np.random.default_rng(4)

    def snowtree(p, x, y, hh, dk, sn):
        w = hh * .27
        n_ = 7
        for i in range(n_):
            t0, t1 = i / n_, (i + 1.55) / n_
            y0, y1 = y - hh + hh * t0 * .93, y - hh + hh * min(1.0, t1) * .93
            ww = w * (.28 + .80 * min(1, t1))
            sk = r.normal(0, w * .03)
            p.poly([(x, y0), (x + ww * .55, (y0 + y1) / 2 + 4), (x + ww + sk, y1), (x + ww * .4, y1 - hh * .014), (x, y1 + hh * .016), (x - ww * .4, y1 - hh * .014), (x - ww + sk, y1), (x - ww * .55, (y0 + y1) / 2 + 4)], c=dk)
        for i in range(n_):
            t0, t1 = i / n_, (i + 1.55) / n_
            y0, y1 = y - hh + hh * t0 * .93, y - hh + hh * min(1.0, t1) * .93
            ww = w * (.28 + .80 * min(1, t1))
            p.poly([(x, y0 - 2), (x + ww * .45, (y0 + y1) / 2), (x + ww * .90, y1 - hh * .012), (x + ww * .42, y1 - hh * .052), (x + ww * .12, y1 - hh * .030), (x - ww * .20, y1 - hh * .060), (x - ww * .72, y1 - hh * .022), (x - ww * .42, (y0 + y1) / 2)], smooth=False, c=sn)

    for lay, (y, hh, gap, dk, sn, dep, haze) in enumerate(((1500, 190, 44, '#2f4a7c', '#9fb4dc', .2, .45), (1640, 300, 78, '#1b3260', '#c5d3f0', .35, .2))):
        g = y + 40 * np.sin(np.linspace(0, 5, W) + lay) - 30
        p = Pen()
        for x in np.arange(-30, W + 40, gap):
            snowtree(p, x + r.normal(0, gap * .25), g[int(np.clip(x, 0, W - 1))] + 16, hh * (.7 + .6 * r.random()), dk, sn)
        q, a = p.get()
        s.front(mix(q, hexc('#8f9cc8'), haze), a, dep); s.front(mix(hexc('#b9c8ea'), hexc('#7f94c8'), sm(0, 300, Y - g[None])), below(g, 3), dep + .03)
    # The hut.
    p = Pen(); cx, b = 600, 1880
    p.poly([(cx - 230, b), (cx - 230, b - 190), (cx - 20, b - 400), (cx + 190, b - 190), (cx + 190, b)], grad=((cx - 230, 0), (cx + 190, 0), [(0, '#6b3f2c'), (1, '#43261f')]))
    p.poly([(cx + 190, b), (cx + 190, b - 190), (cx + 330, b - 170), (cx + 330, b - 6)], c='#2c1a1c')
    for i in range(10):
        p.curve([(cx - 230, b - 19 * i), (cx + 190, b - 19 * i)], 3, smooth=False, c='#2c1814', a=.6)
    p.rect(cx + 66, b - 462, cx + 112, b - 318, 2, c='#4a3a44'); p.rect(cx + 58, b - 474, cx + 120, b - 452, 7, c='#eaf0ff')
    p.poly([(cx - 285, b - 158), (cx - 20, b - 432), (cx + 236, b - 176), (cx + 206, b - 150), (cx - 20, b - 372), (cx - 262, b - 130)], smooth=False, c='#eef3ff')
    p.poly([(cx - 20, b - 432), (cx + 128, b - 408), (cx + 372, b - 160), (cx + 236, b - 176)], grad=((cx, b - 430), (cx + 340, b - 160), [(0, '#ffffff'), (1, '#b3c3ea')]))
    p.circle(cx - 20, b - 268, 34, c='#2c1814'); p.circle(cx - 20, b - 268, 27, c='#ffd98a')
    for x0 in (cx - 190, cx + 72):
        p.rect(x0, b - 150, x0 + 86, b - 62, 3, c='#2c1814'); p.rect(x0 + 7, b - 143, x0 + 79, b - 69, 1, grad=((0, b - 143), (0, b - 69), [(0, '#fff3c4'), (1, '#ffb44a')]))
        p.curve([(x0 + 43, b - 146), (x0 + 43, b - 66)], 5, smooth=False, c='#2c1814'); p.curve([(x0 + 5, b - 106), (x0 + 81, b - 106)], 5, smooth=False, c='#2c1814')
    p.rect(cx - 66, b - 158, cx + 28, b, 3, c='#2c1814'); p.rect(cx - 58, b - 150, cx + 20, b, 2, c='#8a4f2f'); p.rect(cx - 44, b - 134, cx + 6, b - 84, 2, c='#ffd07a')
    q, a = p.get()
    s.front(q, a, .6)
    sm_ = np.zeros((H, W), np.float32)
    nn = fbm(3, 77, 5, aspect=.8) - .5
    up = np.maximum(b - 470 - Y, 0)
    sm_ = np.exp(-((X - (cx + 90) - up * .22 - nn * up * .8) / (14 + up * .16)) ** 2) * sm(0, 30, up) * sm(560, 60, up) * .6
    s.front(hexc('#cdd6f0'), sm_ * (s.A > .3), .58); s.back(hexc('#cdd6f0'), sm_ * .9, .3)
    gx = 1850 + 50 * np.sin(np.linspace(-1, 3.4, W)) - 14
    sn = mix(mix(hexc('#e3eaff'), hexc('#93a8dc'), sm(0, 480, Y - gx[None])), hexc('#4a62a4'), sm(300, 620, Y - gx[None])[..., None])
    nz = nd.gaussian_filter(fbm(3.4, 21, 5, .5, aspect=2.2), 3)
    sn = sn + (np.clip((np.roll(nz, 9, 0) - nz) * 3.6, -.2, .2))[..., None]
    s.front(np.clip(sn, 0, 1), below(gx, 3), .75)
    for x0, dx in ((cx - 147, -50), (cx - 19, 0), (cx + 115, 44)):
        d = np.maximum(Y - 1860, 0)
        g = np.exp(-((X - x0 - dx * d / 160) / (46 + d * .42)) ** 2) * np.exp(-d / 165) * (Y > gx[None])
        s.shine((g * .62)[..., None] * hexc('#ffb45a'))
    s.shine((halo(cx - 20, b - 110, 170, 2.6) * .28)[..., None] * hexc('#ffb45a'))
    p = Pen()
    for x, y, hh in ((70, 2250, 820), (1130, 2300, 900), (250, 2420, 520), (930, 2440, 460)):
        snowtree(p, x, y, hh, '#0a1838', '#c9d6f4')
    q, a = p.get()
    s.front(q * np.array([.86, .90, 1.0]), a, 1.)
    return s


@scene('Morpho', cat='Art', c1=-1, c2=-9449473, font='anton', size=.94, stretch=1.4, y=.185, fx=1)
def morpho():
    s = Scene(ramp(V, (0, '#0a1f1c'), (.5, '#0f3a34'), (1, '#050f12')))
    r = np.random.default_rng(3)
    for i in range(26):
        x, y, q = r.random() * W, r.random() * H, 60 + 150 * r.random()
        s.add((disc(x, y, q, q * .22) * (.05 + .10 * r.random()))[..., None] * mix(hexc('#2fae7a'), hexc('#c9f07a'), np.float32(r.random())))
    s.B = blur(s.B, 9)

    def wing(p, sd, cx, cy, z, tilt):
        co, si = np.cos(tilt), np.sin(tilt)
        q = lambda a, b: (cx + (a * sd * co - b * si) * z, cy + (a * sd * si + b * co) * z)
        up = [(.03, -.10), (.20, -.46), (.52, -.86), (.92, -1.04), (1.10, -.98), (1.10, -.78), (.98, -.48), (.86, -.20), (.62, .00), (.30, .08), (.05, .06)]
        lo = [(.04, .02), (.34, .04), (.66, .08), (.84, .30), (.80, .56), (.62, .78), (.46, .84), (.34, .72), (.18, .46), (.05, .20)]
        for shp, veins in ((lo, [(.80, .30), (.80, .50), (.66, .72), (.48, .80), (.32, .66)]), (up, [(.98, -.98), (1.08, -.86), (1.0, -.56), (.88, -.24), (.62, -.02), (.62, -.90)])):
            pts = [q(*k) for k in shp]
            p.poly(pts, smooth=True, c='#05070f')
            mx, my = np.mean([k[0] for k in shp]), np.mean([k[1] for k in shp])
            inn = [q(mx + (a - mx) * .86 - .02, my + (b - my) * .86) for a, b in shp]
            p.poly(inn, smooth=True, grad=('r', q(.10, -.05), z * 1.15, [(0, '#0a3a8c'), (.25, '#1579e0'), (.55, '#3fc0ff'), (.80, '#2a7ff0'), (1, '#10309a')]))
            root = (.06, -.04) if shp is up else (.08, .08)
            for a, b in veins:
                p.curve([q(*root), q((root[0] + a) / 2 + .02, (root[1] + b) / 2 - .03), q(a, b)], z * .013, c='#06102e', a=.8)
            for t in np.linspace(.12, .88, 9):
                i = t * (len(shp) - 1); k = int(i); f = i - k
                a, b = shp[k][0] * (1 - f) + shp[k + 1][0] * f, shp[k][1] * (1 - f) + shp[k + 1][1] * f
                if np.hypot(a, b) > .55:
                    a, b = mx + (a - mx) * .935, my + (b - my) * .935
                    p.circle(*q(a, b), z * .013, c='#dff4ff', a=.95)

    def fly(cx, cy, z, tilt, front, dep, soft=0.):
        p = Pen()
        wing(p, -1, cx, cy, z, tilt); wing(p, 1, cx, cy, z, tilt)
        q, a = p.get()
        an = np.arctan2(Y - cy, np.abs(X - cx)); d = np.hypot(X - cx, Y - cy) / z
        irid = .5 + .5 * np.sin(d * 9 - an * 3 + tilt * 4)
        lum = q[..., 2:3]
        q = np.clip(q + (lum > .3) * (irid[..., None] ** 3 * hexc('#8ff0ff') * .42) + (lum > .3) * (.05 * np.sin(d * 420))[..., None], 0, 1)
        b = Pen()
        co, si = np.cos(tilt), np.sin(tilt)
        g = lambda x, y: (cx + (x * co - y * si) * z, cy + (x * si + y * co) * z)
        b.poly([g(0, -.24), g(.035, -.16), g(.040, .02), g(.028, .30), g(0, .44), g(-.028, .30), g(-.040, .02), g(-.035, -.16)], smooth=True, grad=(g(-.05, 0), g(.05, 0), [(0, '#0a0a14'), (.4, '#4a4a66'), (1, '#0a0a14')]))
        for sd in (-1, 1):
            b.curve([g(sd * .012, -.22), g(sd * .08, -.42), g(sd * .17, -.56)], max(2, z * .009), c='#0a0a14'); b.circle(*g(sd * .17, -.56), z * .015, c='#0a0a14')
        q2, a2 = b.get()
        q = q * (1 - a2[..., None]) + q2 * a2[..., None]; a = np.maximum(a, a2)
        if soft:
            m = blur(q * a[..., None], soft); a = blur(a, soft); q = m / np.maximum(a, 1e-3)[..., None]
        if front:
            sh = blur(np.roll(a, (int(z * .10), int(z * .04)), (0, 1)), 24) * .45
            s.front(hexc('#02100e'), sh * s.A, dep); s.back(hexc('#02100e'), sh)
        (s.front if front else s.back)(np.clip(q, 0, 1), a, dep)
    fly(985, 330, 120, .5, False, .2, 2.2); fly(170, 760, 90, -.6, False, .2, 2.6)
    # Leaves around the edge.
    def leaf(p, x, y, L, w, ang, c0, c1):
        co, si = np.cos(ang), np.sin(ang)
        g = lambda a, b: (x + a * co - b * si, y + a * si + b * co)
        p.poly([g(0, 0), g(L * .25, -w * .8), g(L * .55, -w), g(L * .85, -w * .5), g(L, 0), g(L * .85, w * .5), g(L * .55, w), g(L * .25, w * .8)], smooth=True, grad=(g(0, -w), g(0, w), [(0, c0), (.49, c1), (.51, c0), (1, c1)]))
        p.curve([g(0, 0), g(L, 0)], max(2, w * .05), c='#a9e89a', a=.6)
        for t in np.linspace(.12, .85, 9):
            e = w * .9 * np.sin(np.pi * min(1, t * .95 + .05))
            for sd in (-1, 1):
                p.curve([g(L * t, 0), g(L * (t + .10), sd * e * .85)], max(1, w * .02), smooth=False, c='#a9e89a', a=.35)
    p = Pen()
    for x, y, L, w, t in ((-60, 1750, 620, 150, .30), (1260, 1650, 640, 150, 2.75), (-90, 2080, 760, 180, .10), (1280, 2010, 760, 180, 3.0), (60, 2480, 720, 170, -.75), (1140, 2500, 740, 180, -2.4), (560, 2540, 620, 160, -1.6)):
        leaf(p, x, y, L, w, t, '#1d6a4a', '#0c3a30')
    q, a = p.get()
    s.front(q * sm(2700, 1500, Y)[..., None], a, .3)
    fly(600, 1180, 590, .16, True, .8)
    fly(900, 2010, 190, -.45, True, .9)
    return s


@scene('Palm Cove', cat='Nature', c1=-1, c2=-10842625, font='pacifico', size=.86, stretch=1.35, y=.25, fx=1)
def palm():
    hz = 1500
    s = Scene(ramp(V / (hz / H), (0, '#133a7c'), (.4, '#2f8fc4'), (.75, '#8fd8e0'), (1, '#e6f7e0')))
    k, n = clouds(27, 1.8, .45, .52, .76)
    s.back(mix(hexc('#cfe8f4'), hexc('#ffffff'), sm(.55, .8, n)), k * .92 * sm(1450, 700, Y), .06)
    h = hz + 4 - 170 * np.exp(-((X[0] - 1010) / 210) ** 2) - 90 * np.exp(-((X[0] - 700) / 150) ** 2) - 18 * line(9, 4)
    s.back(mix(rock(h, 4, '#3f7f86', '#8fc4a8', contrast=.7), hexc('#bfe6de'), .35), below(h) * (Y < hz + 2), .2)
    sh = 1960 - 330 * sm(-.2, 1.2, 1 - U[0] * 1.35) + 46 * np.sin(U[0] * 7)
    d = np.clip((Y - hz) / np.maximum(sh[None] - hz, 1), 0, 1)
    c = ramp(d, (0, '#1b6fa8'), (.35, '#1f9fc0'), (.75, '#5fd8d0'), (1, '#c9f5e0'))
    w = fbm(28, 5, 5, .6, aspect=.10)
    c = c + (sm(.55, .8, w) * .30 * (1 - d))[..., None] + (sm(.55, .80, noise(46, 15, aspect=.10)) * .16 * sm(.35, .95, d))[..., None]
    s.back(np.clip(c, 0, 1), sm(hz - 1, hz + 1, Y), .25)
    sand = mix(hexc('#ffe9c0'), hexc('#d9a878'), sm(0, 520, Y - sh[None])) + ((fbm(110, 7, 3, .7) - .5) * .09 + (fbm(5, 17, 4, aspect=1.7) - .5) * .12)[..., None]
    s.front(np.clip(sand, 0, 1), below(sh, 5), .5)
    wet = np.exp(-np.maximum(Y - sh[None], 0) / 46)
    s.front(hexc('#b98a68'), wet * .5 * below(sh, 5), .5)
    fo = np.exp(-((Y - sh[None] + 4) / 13) ** 2) * (.6 + .5 * noise(40, 3)) + .7 * np.exp(-((Y - sh[None] + 62 + 14 * np.sin(X / 90)) / 7) ** 2) * sm(.42, .62, noise(26, 8))
    s.front(hexc('#ffffff'), np.clip(fo, 0, 1) * (Y > hz), .48)
    r = np.random.default_rng(7)

    def tree(bx, by, tx, ty, w, z, dep, seed):
        rr = np.random.default_rng(seed)
        p = Pen()
        mxx, myy = (bx + tx) / 2 + (tx - bx) * .28, (by + ty) / 2 + abs(tx - bx) * .10
        P_ = [((1 - t) ** 2 * bx + 2 * t * (1 - t) * mxx + t * t * tx, (1 - t) ** 2 * by + 2 * t * (1 - t) * myy + t * t * ty) for t in np.linspace(0, 1, 40)]
        for i in range(39):
            ww = w * (1.25 - .62 * i / 39)
            p.curve([P_[i], P_[i + 1]], ww, smooth=False, c=['#5a3d2c', '#6d4b34'][i % 2])
            p.curve([(P_[i][0] - ww * .22, P_[i][1]), (P_[i + 1][0] - ww * .22, P_[i + 1][1])], ww * .32, smooth=False, c='#b98a5a', a=.75)
        leaves = [(-168, 1.0), (-140, 1.04), (-112, .92), (-78, .92), (-48, 1.0), (-20, 1.04), (8, .92), (-190, .90), (-95, .70), (24, .74), (-206, .72)]
        for j, (deg, L) in enumerate(leaves):
            t = np.radians(deg + rr.normal(0, 5)); L = L * z
            q = []
            for u in np.linspace(0, 1, 26):
                q.append((tx + np.cos(t) * L * u, ty + np.sin(t) * L * u + (.62 + .16 * rr.random() * 0) * L * u * u))
            dark = j % 3 == 2
            for i in range(1, 25):
                x0, y0 = q[i]; dx, dy = q[i + 1][0] - q[i - 1][0], q[i + 1][1] - q[i - 1][1]
                m = np.hypot(dx, dy); dx, dy = dx / m, dy / m
                ll = z * .30 * np.sin(np.pi * min(1, i / 25 * .92 + .06)) ** .7
                for sd in (-1, 1):
                    ex = x0 + (dx * .55 - sd * dy * .80) * ll; ey = y0 + (dy * .55 + sd * dx * .80) * ll + ll * .30
                    nx, ny = -(ey - y0) / ll * z * .017, (ex - x0) / ll * z * .017
                    p.poly([(x0 - nx, y0 - ny), (ex, ey), (x0 + nx, y0 + ny)], c=('#0f4a3a' if dark else ['#1f7a4a', '#2f9a56', '#176344'][i % 3]) if sd > 0 else ('#0c3b32' if dark else ['#57b85e', '#3fa75a', '#7ccf68'][i % 3]))
            p.curve(q, z * .013, c='#c9e88a', a=.8)
        for a_, b_ in ((-14, 14), (16, 18), (2, 30)):
            p.circle(tx + a_ * z / 300, ty + b_ * z / 300, z * .040, c='#5a3a22'); p.circle(tx + a_ * z / 300 - z * .012, ty + b_ * z / 300 - z * .012, z * .014, c='#b98a5a', a=.8)
        q, a = p.get()
        s.front(q, a, dep)
    s.front(hexc('#7a5a4a'), np.exp(-(((X - 420) / 330) ** 2 + ((Y - 2160) / 34) ** 2)) * .45, .5)
    tree(140, 2130, 690, 930, 50, 440, .75, 3)
    tree(60, 2170, 250, 1240, 44, 360, .9, 9)
    return s
