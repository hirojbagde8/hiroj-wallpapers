"""India: light, water, colour and stone."""
from kit import *
from land import clouds, peaks, below, rock, line, forest, mist, mirror
from space import sphere, on_ball

ALL = {}


def scene(name, cat='India', **look):
    def reg(fn):
        ALL[fn.__name__] = (fn, name, cat, look)
        return fn
    return reg


def dome(p, x, y, r, cols, light=-1, neck=.92, tall=1.15, fin=1.):
    """An onion dome standing on y, with its lotus tip and finial."""
    L = [(0, -tall * 1.18), (.08, -tall * 1.05), (.34, -tall * .93), (.80, -tall * .70), (1.02, -tall * .40), (1.0, -tall * .16), (neck, 0)]
    pts = [(x + a * r, y + b * r) for a, b in L] + [(x - a * r, y + b * r) for a, b in L[::-1]]
    g = ((x - r, 0), (x + r, 0), [(0, cols[1]), (.30, cols[0]), (.62, cols[1]), (1, cols[2])] if light < 0 else [(0, cols[2]), (.45, cols[1]), (.74, cols[0]), (1, cols[1])])
    path = p.path(pts[:7], False, True)
    q = p.path(pts[7:], False, True)
    path.lineTo(*pts[7]); path.addPath(q, 0, 0, skia.Path.kExtend_AddPathMode) if hasattr(skia.Path, 'kExtend_AddPathMode') else None
    p.poly(pts, smooth=False, grad=g)
    p.c.drawPath(p.path(sum([[pt] for pt in pts], []), True, True), p.paint(grad=g))
    t = y - tall * 1.18 * r
    p.curve([(x, t + 4), (x, t - r * .42 * fin)], max(2.4, r * .035), smooth=False, c=cols[3])
    for k, w in ((.10, .055), (.22, .040), (.33, .028)):
        p.circle(x, t - r * k * fin, max(2, r * w), c=cols[3])


def arch(p, x, y, w, h, **k):
    """A pointed Mughal arch, open at the bottom."""
    pts = [(x - w, y), (x - w, y - h * .58), (x - w * .92, y - h * .74), (x - w * .55, y - h * .90), (x, y - h), (x + w * .55, y - h * .90), (x + w * .92, y - h * .74), (x + w, y - h * .58), (x + w, y)]
    p.poly(pts, **k)


@scene('Moonlit Taj', c1=-1, c2=-6697985, font='bebas', size=.96, stretch=1.5, y=.25, fx=4)
def taj():
    hz = 1600
    s = Scene(ramp(V / (hz / H), (0, '#070b2b'), (.45, '#16275f'), (.8, '#3f5fa5'), (1, '#8fa8d6')))
    s.add(stars(900, 5, bottom=.5))
    mx, my, r = 600, 900, 330
    s.add((halo(mx, my, 360, 2.2) * .55)[..., None] * hexc('#a9c4ff'))
    a, lam, z, *_, n = sphere(mx, my, r, (0, 0, 1))
    k = on_ball(n, 1.5, 12, 7, .55)
    s.back(ramp(k, (.25, '#aebfe6'), (.5, '#dfe8fb'), (.75, '#ffffff')), a, .04)
    k, n = clouds(9, 1.8, .16, .5, .8)
    s.back(hexc('#5d78b8'), k * .55 * sm(500, 1250, Y) * (Y < hz), .08)
    c = ['#ffffff', '#c9d5f0', '#6f86bd', '#e6cf96']
    p = Pen()
    B = 1590
    # Four minarets.
    for x, h, w in ((118, 640, 25), (1082, 640, 25), (268, 540, 19), (932, 540, 19)):
        g = ((x - w, 0), (x + w, 0), [(0, c[1]), (.35, c[0]), (1, c[2])])
        p.poly([(x - w * 1.12, B), (x - w * .78, B - h), (x + w * .78, B - h), (x + w * 1.12, B)], grad=g)
        for t in (.34, .67, 1.0):
            yy = B - h * t
            p.rect(x - w * 1.45, yy - 8, x + w * 1.45, yy + 5, 3, grad=((x - w * 1.4, 0), (x + w * 1.4, 0), [(0, c[1]), (.35, c[0]), (1, c[2])]))
        for i in (-.8, -.27, .27, .8):
            p.curve([(x + i * w, B - h - 8), (x + i * w, B - h - 52)], 5, smooth=False, c=c[1])
        dome(p, x, B - h - 50, w * 1.05, c, fin=1.2)
    # Drum and the great dome.
    p.rect(600 - 150, 1130, 600 + 150, 1265, 4, grad=((450, 0), (750, 0), [(0, c[1]), (.3, c[0]), (1, c[2])]))
    for i in range(9):
        p.rect(462 + i * 32, 1150, 480 + i * 32, 1162, 2, c='#8ea4d4', a=.6)
    dome(p, 600, 1140, 172, c, tall=1.42, fin=.95)
    for x in (398, 802):
        for i in (-46, -16, 16, 46):
            p.rect(x + i - 5, 1186, x + i + 5, 1268, 2, c=c[1])
        p.rect(x - 62, 1172, x + 62, 1190, 3, grad=((x - 60, 0), (x + 60, 0), [(0, c[1]), (.3, c[0]), (1, c[2])]))
        dome(p, x, 1174, 56, c, tall=1.25)
    # The front.
    p.poly([(300, B), (300, 1300), (345, 1262), (855, 1262), (900, 1300), (900, B)], grad=((300, 0), (900, 0), [(0, '#aebde2'), (.075, '#aebde2'), (.076, '#f7faff'), (.5, '#e6edfb'), (.924, '#cbd7f0'), (.925, '#8b9fce'), (1, '#7a8fc3')]))
    p.rect(478, 1215, 722, B, 2, grad=((0, 1215), (0, B), [(0, '#ffffff'), (1, '#dbe5f8')]))
    p.rect(494, 1232, 706, B, 0, c='#b9c8e8', a=.55); p.rect(502, 1240, 698, B, 0, c='#f4f8ff')
    arch(p, 600, B, 80, 316, grad=((0, 1270), (0, B), [(0, '#3d5593'), (.7, '#6f87c0'), (1, '#93a7d6')]))
    arch(p, 600, B, 52, 200, grad=((0, 1380), (0, B), [(0, '#16234f'), (1, '#2b3d78')]))
    for x in (478, 722, 345, 855, 300, 900):
        y1 = 1180 if x in (478, 722) else 1240
        p.curve([(x, B), (x, y1)], 9 if x in (478, 722) else 7, smooth=False, c='#eef3ff')
        p.circle(x, y1 - 6, 8, c=c[0]); p.curve([(x, y1 - 10), (x, y1 - 30)], 3, smooth=False, c=c[3])
    for x in (412, 788):
        for y1, y2 in ((1448, 1300), (1588, 1462)):
            p.rect(x - 48, y2 - 10, x + 48, y1 + 2, 2, c='#c3d0ec', a=.6)
            arch(p, x, y1, 36, y1 - y2, grad=((0, y2), (0, y1), [(0, '#4a62a0'), (1, '#8a9fd0')]))
            arch(p, x, y1, 20, (y1 - y2) * .62, c='#1c2a5a')
    for x in (322, 878):
        for y1, y2 in ((1448, 1322), (1588, 1476)):
            arch(p, x, y1, 13, y1 - y2, c='#5a71ad')
    p.rect(40, B - 4, 1160, B + 34, 2, grad=((0, B), (0, B + 34), [(0, '#eaf0fd'), (1, '#8ea3d2')]))
    for i in range(44):
        arch(p, 60 + i * 25, B + 32, 7, 20, c='#7c92c6', a=.7)
    q, a = p.get()
    tex = (fbm(60, 3, 3) - .5) * .05
    s.front(np.clip(q + tex[..., None], 0, 1), a, .45)
    s.shine((np.exp(-((X - 600) / 420) ** 2) * sm(1600, 900, Y) * .18)[..., None] * hexc('#cfdcff'))
    # Trees at the sides, and the long pool with the whole scene in it.
    r = np.random.default_rng(2)
    p = Pen()
    for i in range(70):
        x = r.random() * 330 * (1 if i % 2 else -1); x = x if x > 0 else W + x
        w = 16 + 24 * r.random()
        p.oval(x, B + 26 - w * .9, w, w * 1.4, c='#14264e' if r.random() < .5 else '#1b3160')
    q, a = p.get()
    s.front(q, a, .5)
    f = s.picture()
    y0 = B + 32
    m = mirror(f, y0, 4, 2.6, .92, 30)
    d = np.clip((Y - y0) / (H - y0), 0, 1)
    m = mix(m * hexc('#8fa6da') * 1.05, hexc('#0a1436'), (d ** .8 * .72)[..., None])
    pool = 210 + 760 * d
    lawn = mix(ramp(fbm(40, 8, 4), (.2, '#0e2148'), (.8, '#1c3a66')), hexc('#050a1f'), d[..., None])
    side = np.abs(X - 600) - pool
    c = mix(m, lawn, sm(0, 3, side - 34 * (1 + 2 * d)))
    edge = sm(0, 3, side) * sm(3, 0, side - 34 * (1 + 2 * d))
    c = mix(c, mix(hexc('#d9e3f8'), hexc('#5067a3'), d ** .6), edge)
    s.front(c, sm(y0 - 1, y0 + 1, Y), .55 + .4 * d)
    p = Pen()
    for i in range(7):
        t = (i / 6) ** 1.9
        y = y0 + 40 + 640 * t; w = 15 + 74 * t
        off = 210 + 760 * (y - y0) / (H - y0) + 34 * (1 + 2 * (y - y0) / (H - y0)) + w * 1.3
        for sd in (-1, 1):
            x = 600 + sd * off
            p.poly([(x, y - w * 4.6), (x + w * .5, y - w * 2.6), (x + w * .62, y - w * .9), (x + w * .28, y), (x - w * .28, y), (x - w * .62, y - w * .9), (x - w * .5, y - w * 2.6)], smooth=True, grad=((x - w * .6, 0), (x + w * .6, 0), [(0, '#0b1a3c' if sd > 0 else '#091534'), (.5, '#24437a'), (1, '#0a1738')]))
    q, a = p.get()
    s.front(q, a, .85)
    return s


@scene('Diwali Lights', c1=-1, c2=-16026, font='anton', size=.94, stretch=1.4, y=.235, fx=1)
def diwali():
    s = Scene(ramp(V, (0, '#0a0820'), (.4, '#241044'), (.62, '#5b1f4e'), (.8, '#7a2c3e'), (1, '#1d0a1c')))
    s.add(stars(500, 3, bottom=.5) * .7)
    s.add((halo(600, 1650, 620, 2) * .55)[..., None] * hexc('#ff8a3c'))
    r = np.random.default_rng(8)

    def lantern(p, x, y, w, sway, glow):
        t = 1.32 * w
        q = lambda a, b: (x + a * w + sway * (b + 1) * -6, y + b * t)
        top, bot = [(-.62, -.95), (-.30, -1.12), (.30, -1.12), (.62, -.95)], [(.80, -.45), (.74, .1), (.52, .62), (-.52, .62), (-.74, .1), (-.80, -.45)]
        p.poly([q(*k) for k in top + bot], smooth=True, grad=('r', (x, y + t * .42), w * 1.75, [(0, '#fff6cf'), (.22, '#ffd873'), (.55, '#ff9a3a'), (1, '#c2451f')]))
        for i in (-.45, 0, .45):
            p.curve([q(i * .7, -1.08), q(i * 1.55, -.3), q(i * 1.0, .62)], max(1, w * .022), c='#a83a18', a=.45)
        p.oval(*q(0, .62), .52 * w, .10 * w, c='#7a2a14')
        p.oval(*q(0, .60), .36 * w, .06 * w, c='#fff3c4')

    for lay, (n, w0, w1, dep) in enumerate(((60, 7, 16, .12), (26, 20, 34, .3))):
        p = Pen()
        for i in range(n):
            lantern(p, r.random() * W, 60 + r.random() * 1500, w0 + (w1 - w0) * r.random(), r.normal(0, .5), 1)
        q, a = p.get()
        s.back(q * (.70 + .22 * lay), a, dep)
        s.add(blur(q * a[..., None], 16) * .9)
    p = Pen()
    for x, y, w in ((215, 800, 88), (985, 705, 104), (610, 925, 118), (1070, 1180, 74), (118, 1240, 82), (415, 1300, 58), (800, 1370, 66)):
        lantern(p, x, y, w, r.normal(0, .4), 1)
    q, a = p.get()
    s.add(blur(q * a[..., None], 46) * .75)
    s.front(q, a, .3)
    # Diyas on a wet floor.
    fl = 1760
    d = np.clip((Y - fl) / (H - fl), 0, 1)
    f = mirror(s.picture(), fl, 9, 5, 1.0, 26)
    s.front(mix(blur(f, 5) * .62, hexc('#0d0512'), (sm(0, 1, d) * .7)[..., None]), sm(fl - 90, fl + 90, Y), .5)
    # Rangoli drawn in light on the floor.
    u, v = (X - 600) / 620, (Y - 2140) / 230
    rr, an = np.hypot(u, v), np.arctan2(v, u)
    pat = np.zeros((H, W), np.float32)
    for k, r0, amp, w in ((16, .92, .05, .010), (16, .80, .07, .009), (8, .62, .11, .012), (8, .44, .08, .011), (16, .28, .03, .010)):
        for ph in (0, np.pi / k):
            pat += np.exp(-((rr - r0 - amp * np.cos(an * k + ph * k)) / w) ** 2)
    dots = np.exp(-(((an * 32 / (2 * np.pi)) % 1 - .5) / .14) ** 2) * np.exp(-((rr - 1.03) / .014) ** 2)
    s.shine((np.clip(pat + dots, 0, 1) * .8)[..., None] * mix(hexc('#ffb04a'), hexc('#ff4f8a'), .5 + .5 * np.cos(rr * 14)))
    p, gl = Pen(), np.zeros((H, W), np.float32)
    lamps = [(600, 2140, 128)] + [(600 + np.cos(t) * 640 * .84, 2140 + np.sin(t) * 236 * .84, 58 + 20 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]
    for x, y, w in sorted(lamps, key=lambda k: k[1]):
        g = ((x - w, 0), (x + w, 0), [(0, '#7a2f1c'), (.35, '#d8743c'), (1, '#4b1812')])
        p.oval(x, y + w * .40, w * 1.0, w * .16, c='#000000', a=.45)
        p.poly([(x - w, y - w * .04), (x - w * .62, y + w * .36), (x, y + w * .47), (x + w * .62, y + w * .36), (x + w, y - w * .04), (x, y + w * .1)], smooth=True, grad=g)
        p.oval(x, y, w * .98, w * .22, grad=((0, y - w * .2), (0, y + w * .2), [(0, '#5a1f14'), (1, '#e58a4a')]))
        p.oval(x, y + 1, w * .82, w * .155, c='#ffb648')
        fx, fy = x, y - w * .06
        p.poly([(fx, fy - w * .98), (fx + w * .13, fy - w * .52), (fx + w * .19, fy - w * .20), (fx, fy), (fx - w * .19, fy - w * .20), (fx - w * .11, fy - w * .52)], smooth=True, grad=((0, fy - w), (0, fy), [(0, '#ff9a2a'), (.35, '#ffd766'), (.75, '#fffbe0'), (1, '#ffb545')]))
        gl += halo(fx, fy - w * .4, w * .62, 2.2)
    q, a = p.get()
    s.shine((np.clip(gl, 0, 1) * .55)[..., None] * hexc('#ff9a3c'))
    s.front(q, a, .85)
    s.shine((np.clip(gl - .35, 0, 1) * .45)[..., None] * hexc('#ffc46a'))
    return s


@scene('Peacock', c1=-1, c2=-10560332, font='shoulders', weight=900, size=.94, stretch=1.6, y=.27, fx=1)
def peacock():
    s = Scene(ramp(V, (0, '#031a26'), (.5, '#063a44'), (1, '#02141c')))
    s.add((halo(600, 1300, 620, 2) * .5)[..., None] * hexc('#0c8f8a'))
    k = fbm(3, 8, 5)
    s.B *= (.75 + .5 * k)[..., None]

    def feather(x0, y0, x1, y1, w, seed, bright=1., eye=1.):
        """One plume from its foot to its tip: loose barbs, then the eye."""
        L = np.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        a_, b_ = (X - x0) * ux + (Y - y0) * uy, -(X - x0) * uy + (Y - y0) * ux
        t = a_ / L
        b_ = b_ + np.sin(np.clip(t, 0, 1.2) * 3) * 16
        e = np.hypot((a_ - L) / (w * 1.32), b_ / w)
        an = np.arctan2(b_, a_ - L)
        # Barbs run forward and outward; noise breaks them up.
        ph = (a_ - np.abs(b_) * 1.5) / 7.5
        barb = .5 + .5 * np.sin(ph * 2 * np.pi * .5 + noise(40, seed) * 2.5)
        reach = w * (.42 + .70 * sm(.15, .92, t)) * (.86 + .28 * noise(26, seed + 1))
        body = sm(1., .55, np.abs(b_) / np.maximum(reach, 1)) * sm(-.02, .06, t) * (t < 1.0)
        cov = body * (.25 + .85 * barb ** 1.5)
        fr = sm(1.16 + .10 * np.sin(an * 46 + seed), .96, e)
        cov = np.maximum(cov * (e > .9), fr)
        c = ramp(np.clip(np.abs(b_) / np.maximum(reach, 1), 0, 1), (0, '#c9a349'), (.12, '#3f8f3e'), (.55, '#0fa06f'), (1, '#0b5e6e')) * (.55 + .65 * barb)[..., None]
        ring_ = [(1.10, '#1c8a4c'), (.92, '#b7a23a'), (.76, '#c97a2c'), (.60, '#16b7b0'), (.44, '#0d6fd0')]
        for q, col in ring_:
            c = mix(c, hexc(col) * (1 + .28 * np.sin(an * 70 + e * 20))[..., None], sm(q, q - .055, e)[..., None])
        heart = np.hypot((a_ - L + w * .10) / (w * .50), b_ / (w * .36)) + .28 * np.exp(-(b_ / (w * .12)) ** 2) * (a_ - L > w * .1)
        c = mix(c, hexc('#160a55'), sm(.86, .74, heart)[..., None])
        c = c + (np.exp(-(((a_ - L - w * .18) / (w * .34)) ** 2 + ((b_ + w * .22) / (w * .22)) ** 2)) * .25 * (e < .9))[..., None]
        sh = np.exp(-(b_ / 3.2) ** 2) * (t > -.02) * (t < .93)
        c = mix(c, hexc('#f1dfa0'), sh[..., None] * .9)
        return np.clip(c * bright, 0, 1), np.clip(np.maximum(cov, sh), 0, 1)

    fx, fy = 600, 2560
    r = np.random.default_rng(5)
    for row, (n, R, w, br, sp) in enumerate(((11, 1560, 86, .34, 66), (10, 1330, 98, .52, 60), (9, 1100, 112, .74, 56), (6, 840, 126, .95, 46), (5, 560, 132, 1.08, 40))):
        for i in range(n):
            t = np.radians((i / (n - 1) - .5) * 2 * sp)
            RR = R * (1 + .02 * r.normal())
            c, a = feather(fx + np.sin(t) * 90, fy, fx + np.sin(t) * RR * .82, fy - np.cos(t) * RR, w, 10 * row + i, br)
            if row < 1:
                s.back(c, a, .3)
            else:
                s.front(c, a, (row - 1) / 3.2)
        if row < 4:
            (s.back if row < 1 else s.front)(hexc('#02222c'), (.20 * (np.ones((H, W)) if row < 1 else s.A)), None if row < 1 else (row - 1) / 3.2)
    return s


@scene('Lotus Pond', c1=-1, c2=-22076, font='playfair', weight=900, size=.92, stretch=1.8, y=.345, fx=5)
def lotus():
    s = Scene(ramp(V, (0, '#1b2350'), (.35, '#5b4a8a'), (.55, '#c77fa6'), (.68, '#ffc3b0'), (1, '#33295e')))
    s.add((halo(600, 1180, 300, 2.2) * .6)[..., None] * hexc('#ffd9b8'))
    s.back(hexc('#fff0dc'), disc(600, 1130, 205, 3), .04)
    h = peaks(1420, 210, 2, 6, .9)
    s.back(mix(hexc('#8d6a9c'), hexc('#dba0ae'), sm(0, 200, Y - h[None])), below(h, 2), .2)
    h = peaks(1470, 160, 2.8, 16, .9)
    s.back(mix(hexc('#6d558c'), hexc('#c98fae'), sm(0, 160, Y - h[None])), below(h, 2), .25)
    y0 = 1480
    f = mirror(s.B.copy(), y0, 5, 6)
    d = np.clip((Y - y0) / (H - y0), 0, 1)
    s.back(mix(f * .92, hexc('#1c1846'), (d ** .7 * .85)[..., None]), sm(y0 - 2, y0 + 2, Y), .35)

    def pad(p, x, y, w, c0, c1, rot):
        p.c.save(); p.c.translate(x, y); p.c.scale(1, .30)
        path = skia.Path(); path.moveTo(0, 0); path.arcTo(skia.Rect.MakeLTRB(-w, -w, w, w), rot + 13, 334, False); path.close()
        p.c.drawPath(path, p.paint(grad=('r', (-w * .2, -w * .3), w * 1.4, [(0, c0), (1, c1)])))
        for i in range(14):
            t = np.radians(rot + 24 + i * 24)
            p.c.drawLine(0, 0, float(np.cos(t) * w * .93), float(np.sin(t) * w * .93), p.paint(c='#d9f0c0', a=.22, stroke=w * .014))
        p.c.drawPath(path, p.paint(c='#c9e8b0', a=.35, stroke=w * .02))
        p.c.restore()

    def petal(p, x, y, L, w, ang, c0, c1, c2, curl=0.):
        co, si = np.cos(ang), np.sin(ang)
        q = lambda a, b: (x + a * co + b * si, y + a * si * 1 - b * co)
        o = [(0, 0), (w * .62, L * .22), (w * .98, L * .52), (w * .62 + curl, L * .82), (curl * 1.4, L), (-w * .62 + curl, L * .82), (-w * .98, L * .52), (-w * .62, L * .22)]
        pts = [q(a, b) for a, b in o]
        tip, foot = q(curl, L), q(0, 0)
        p.poly(pts, smooth=True, grad=(foot, tip, [(0, c0), (.45, c1), (1, c2)]))
        for k in (-.6, -.3, 0, .3, .6):
            p.curve([q(k * w * .5, L * .10), q(k * w * 1.1, L * .5), q(k * w * .55 + curl, L * .86)], max(1.2, L * .004), c=c2, a=.35)
        p.curve(pts[4:] + pts[:1], max(1.2, L * .006), c='#fff4f4', a=.45)

    def flower(p, x, y, z, open_=1.):
        rows = [(9, 92, 1.00, .235, '#f7a7c4', '#f58ab4', '#d9417f'), (8, 70, 1.04, .25, '#ffc6d8', '#f99cc0', '#e2518c'), (7, 47, 1.02, .25, '#ffdfe8', '#fdb2cd', '#ec6a9d'), (5, 25, .96, .25, '#fff2f4', '#ffcadb', '#f388b0'), (3, 9, .84, .24, '#fffafa', '#ffdfe8', '#f8a3c1')]
        for n, sp, l, w, c0, c1, c2 in rows:
            o = np.linspace(-1, 1, n)
            for t in sorted(o, key=lambda k: -abs(k)):
                a = np.radians(t * sp * open_)
                petal(p, x + np.sin(a) * z * .10, y - abs(t) * 0 + z * .02, z * l * (1 - .20 * abs(t) ** 2), z * w, a, c0, c1, c2, curl=t * z * .03)
        for t in sorted(np.linspace(-1, 1, 7), key=lambda k: -abs(k)):
            petal(p, x + t * z * .05, y + z * .05, z * (.52 - .10 * abs(t)), z * .17, np.radians(t * 82), '#ffd6e2', '#fba6c5', '#e0588f', curl=0)

    r = np.random.default_rng(4)
    p = Pen()
    for i in range(18):
        t = (i / 17) ** 1.2
        y = 1540 + 250 * t
        pad(p, r.random() * W, y, 40 + 100 * t, '#5a8a86', '#24505e', r.random() * 360)
    q, a = p.get()
    s.front(mix(q, hexc('#b78fb0'), (sm(1800, 1500, Y) * .5)[..., None]), a, .1)
    p = Pen()
    for x, y, w, ro in ((1010, 1880, 260, 200), (160, 1950, 300, 330), (640, 2060, 380, 250), (1080, 2230, 330, 170), (190, 2320, 360, 20), (680, 2420, 330, 280)):
        pad(p, x, y + 16, w * 1.0, '#0e2a3a', '#0a1c30', ro)
        pad(p, x, y, w, '#6fb38a', '#1c5a58', ro)
    p.curve([(208, 1935), (190, 1800), (214, 1660)], 15, c='#3f7f68'); p.curve([(1030, 1870), (1050, 1760), (1030, 1690)], 13, c='#3f7f68')
    q, a = p.get()
    s.front(q, a, .35)
    p = Pen()
    flower(p, 214, 1690, 210, .55); flower(p, 1030, 1712, 170, .42)
    q, a = p.get()
    s.front(q, a, .5)
    p = Pen()
    flower(p, 610, 2020, 1000, 1.)
    for x, y, w, ro in ((470, 2110, 250, 40), (800, 2120, 270, 130)):
        pad(p, x, y + 14, w, '#0e2a3a', '#0a1c30', ro); pad(p, x, y, w, '#79bd90', '#1f6560', ro)
    q, a = p.get()
    soft = blur(q * a[..., None], 30)
    s.front(q, a, .85)
    s.shine((halo(600, 1950, 260, 2) * .30)[..., None] * hexc('#ffd3a0'))
    return s


@scene('Monsoon Ghats', c1=-1, c2=-5180477, font='anton', size=.94, stretch=1.4, y=.24, fx=3)
def ghats():
    s = Scene(ramp(V / .55, (0, '#3d5866'), (.4, '#7b98a0'), (.8, '#c3d3cc'), (1, '#e3e8d8')))
    k, n = clouds(14, 2.0, .34, .40, .72)
    s.back(ramp(n, (.3, '#4a6470'), (.6, '#a9bdbe'), (.8, '#eef1e6')), k * .85 * sm(1100, 250, Y), .05)
    cols = [('#7fa29a', '#a8c4b2'), ('#4f7f70', '#8fb893'), ('#2c6450', '#6fa66e'), ('#17493a', '#4f9150'), ('#0b3329', '#377a3c')]
    fall = None
    for i, (dk, lt) in enumerate(cols):
        y = 1010 + i * 235
        x = np.linspace(-1, 1, W)
        sd = -1 if i % 2 else 1
        h = y - 330 * np.exp(-((x - sd * (.52 - .05 * i)) / .62) ** 2) - 190 * line(2.1 + .2 * i, 90 + i, 6) + 60
        if i == 1:
            h = 1190 - 660 * np.exp(-np.abs((x + .22) / .46) ** 1.7) - 330 * np.exp(-np.abs((x - .62) / .42) ** 1.8) + 150 * (np.abs(x) ** 2) - 190 * (line(4, 12, 7) - .5)
        c = rock(h, 70 + i, dk, lt, scale=1.2, contrast=.75)
        tree = fbm(34, 80 + i, 4, .6)
        tg = nd.gaussian_filter(tree, 1.2)
        c = c * (.80 + .45 * np.clip(.5 + (np.roll(tg, 4, 0) - tg) * 5, 0, 1))[..., None]
        d = Y - h[None]
        if i in (1, 2):
            for x0, w0, y1 in (((505, 13, 760), (735, 8, 560)) if i == 1 else ((930, 14, 620), (842, 6, 480))):
                yy = np.maximum(d, 0)
                cx = x0 + 16 * np.sin(yy / 90) + 10 * np.sin(yy / 37)
                f = np.exp(-((X - cx) / (w0 * (1 + yy / 420))) ** 2) * sm(150 if i == 1 else 30, 190 if i == 1 else 60, d) * sm(y1, y1 * .5, d) * (.65 + .5 * noise(120, 5 + i, aspect=.05))
                c = mix(c, hexc('#f6fbf6'), np.clip(f, 0, 1)[..., None])
        c = mix(c, hexc('#dbe5da'), sm(60, 480, d)[..., None] * (.82 - .15 * i))
        (s.back if i == 0 else s.front)(c, below(h, 2), .25 if i == 0 else .12 + .2 * (i - 1))
        if 0 < i < 4:
            s.front(hexc('#eaf0e6'), mist(120 + i, h.mean() + 200, 60, 2.6) * (.70 - .12 * i) * s.A, .15 + .2 * (i - 1))
    h = 2210 - 100 * line(2, 7, 4)
    r = np.random.default_rng(6)
    p = Pen()
    for i in range(900):
        x = r.random() * W; y0 = h[int(x)] + r.random() * 230 + 14
        L = 34 + 90 * r.random(); b = r.normal(0, .35)
        g = r.random()
        p.curve([(x, y0), (x + b * L * .4, y0 - L * .6), (x + b * L, y0 - L)], 3 + 4 * r.random(), c=['#0a2c20', '#134a2b', '#2a7434', '#5aa545'][int(g * 3.99)])
    q, a = p.get()
    s.front(hexc('#08251c'), below(h, 2), .9); s.front(q, a, .95)
    return s


@scene('Shikara Morning', c1=-1, c2=-9549, font='outfit', weight=800, size=.92, stretch=1.5, y=.245, fx=1)
def shikara():
    hz = 1380
    s = Scene(ramp(V / (hz / H), (0, '#3a5a8c'), (.4, '#8fa3c4'), (.72, '#f4c2ae'), (1, '#ffe2b8')))
    s.add((halo(820, 1180, 260, 2.2) * .5)[..., None] * hexc('#ffd9a0'))
    k, n = clouds(23, 1.8, .18, .5, .8)
    s.back(hexc('#ffeede'), k * .55 * sm(1200, 300, Y), .05)
    u_ = np.linspace(-1, 1, W)
    h = 1330 - 800 * np.exp(-np.abs(u_ + .30) ** 1.15 * 3.0) - 560 * np.exp(-np.abs(u_ - .62) ** 1.1 * 3.2) - 150 * (line(6, 34, 8, .55, True) - .5)
    s.front(mix(rock(h, 3, '#5a6fa0', '#c9a9b8', ('#8ea2cc', '#fff2e6'), .62), hexc('#f0c8b8'), sm(120, 560, Y - h[None])[..., None] * .85), below(h) * (Y < hz + 3), .05)
    h = 1330 - 130 * line(2.2, 9, 5)
    s.front(mix(hexc('#6d7c98'), hexc('#d9b8b0'), sm(0, 160, Y - h[None])), below(h, 2) * (Y < hz + 3), .12)
    r = np.random.default_rng(5)
    p = Pen()
    x = -20
    while x < W + 30:
        hh = 90 + 170 * r.random()
        w = 13 + 9 * r.random()
        p.poly([(x, hz - hh), (x + w * .7, hz - hh * .55), (x + w, hz - hh * .15), (x + w * .5, hz + 4), (x - w * .5, hz + 4), (x - w, hz - hh * .15), (x - w * .7, hz - hh * .55)], smooth=True, c=['#3f5a68', '#4c6a70', '#5d7a78'][int(r.random() * 2.99)])
        x += 16 + 46 * r.random()
    q, a = p.get()
    s.front(mix(q, hexc('#e9c6b4'), (sm(hz - 130, hz + 10, Y) * .55)[..., None]), a, .15)
    s.front(hexc('#ffe7cf'), np.exp(-((Y - hz + 8) / 26) ** 2) * .55 * (.5 + noise(4, 6)), .16)
    f = mirror(s.picture(), hz, 8, 4, 1.0, 26)
    d = np.clip((Y - hz) / (H - hz), 0, 1)
    w_ = mix(f * .95, hexc('#2c4a72'), (d ** .9 * .72)[..., None])
    s.front(w_, sm(hz - 1, hz + 1, Y), .2 + .6 * d)
    # The boat with its canopy.
    p = Pen()
    B, cx = 1830, 590
    g = lambda q: [(cx + a, B + b) for a, b in q]
    p.poly(g([(-520, -92), (-400, -28), (-200, -2), (120, 2), (360, -18), (520, -74), (560, -98), (470, 14), (300, 62), (-220, 62), (-400, 26)]), smooth=False, grad=((0, B - 90), (0, B + 62), [(0, '#e2a35a'), (.4, '#a8622f'), (1, '#4c2618')]))
    p.curve(g([(-520, -92), (-400, -28), (-200, -2), (120, 2), (360, -18), (555, -98)]), 8, c='#ffd894')
    for x in (-215, -90, 70, 195):
        p.curve(g([(x, 0), (x, -232)]), 10, smooth=False, c='#8a4a26'); p.curve(g([(x - 2, 0), (x - 2, -232)]), 3, smooth=False, c='#ffcf8a')
    p.rect(cx - 210, B - 92, cx + 190, B + 2, 16, grad=((0, B - 92), (0, B), [(0, '#d63a4e'), (1, '#8c1c38')]))
    for i in range(6):
        p.circle(cx - 180 + i * 68, B - 56, 22, c='#ffb64a'); p.circle(cx - 180 + i * 68, B - 56, 11, c='#1f7f7a')
    p.poly(g([(-272, -226), (-214, -330), (190, -330), (250, -226)]), grad=((0, B - 330), (0, B - 226), [(0, '#ffc04d'), (1, '#e8762e')]))
    for i in range(12):
        x = -262 + i * 43
        p.poly(g([(x, -228), (x + 43, -228), (x + 21, -188)]), c=['#d6304a', '#ffe08a', '#1f8f88'][i % 3])
    p.curve(g([(-272, -226), (250, -226)]), 8, smooth=False, c='#8c1c38'); p.curve(g([(-214, -330), (190, -330)]), 7, smooth=False, c='#fff0c0')
    # The boatman and his paddle.
    p.poly(g([(332, -8), (322, -96), (346, -142), (392, -142), (412, -92), (420, -8)]), smooth=True, c='#2b3a5e')
    p.circle(cx + 368, B - 172, 24, c='#7a4a36'); p.poly(g([(342, -180), (352, -204), (386, -204), (396, -180)]), smooth=True, c='#f3e6d2')
    p.curve(g([(388, -110), (446, -60)]), 15, smooth=False, c='#33456e'); p.curve(g([(356, -116), (468, 40)]), 8, smooth=False, c='#7a4322')
    p.poly(g([(458, 26), (486, 18), (512, 84), (492, 96)]), smooth=True, c='#8f5028')
    for x, y, c_ in ((-330, -46, '#ff6f9a'), (-296, -40, '#ffd24a'), (-362, -52, '#ff9a3c'), (-318, -66, '#ffffff'), (-348, -76, '#e8456a'), (-280, -58, '#ff8fb0')):
        p.circle(cx + x, B + y, 22, c=c_); p.circle(cx + x, B + y, 9, c='#fff1b0')
    q, a = p.get()
    q = np.clip(q * (.90 + .18 * fbm(30, 5, 4, aspect=.4))[..., None], 0, 1)
    s.front(q, a, .7)
    ry = B + 50
    n = fbm(26, 41, 4, .6, aspect=.08) - .5
    src = [ry - (Y - ry) * 1.05 + n * 34, X + n * 90 * sm(ry, H, Y)]
    qa = nd.map_coordinates(a, src, order=1) * (Y > ry) * sm(ry + 460, ry + 40, Y) * .8
    qc = np.stack([nd.map_coordinates(q[..., i], src, order=1) for i in range(3)], -1)
    s.front(mix(qc, hexc('#3a5074'), .35), qa, .6)
    w2 = sm(.60, .80, fbm(34, 61, 4, .6, aspect=.06)) * d
    s.front(hexc('#ffe6cc'), w2 * .28, None or .5 + .4 * d)
    return s


@scene('Kite Festival', c1=-1, c2=-12640, font='righteous', size=.92, stretch=1.45, y=.215, fx=1)
def kites():
    """Uttarayan: the sky full of kites over old rooftops."""
    s = Scene(ramp(V / .8, (0, '#1f6fb8'), (.35, '#6db8dc'), (.65, '#ffd9a0'), (.88, '#ff9a5c'), (1, '#e8604f')))
    s.add((halo(820, 1500, 330, 2.1) * .7)[..., None] * hexc('#ffe0a0'))
    s.back(hexc('#fff4d0'), disc(820, 1500, 130, 3), .04)
    k, n = clouds(33, 1.8, .2, .5, .78)
    s.back(ramp(V / .7, (0, '#dff0fa'), (1, '#ffe2bd')), k * .6 * sm(1650, 500, Y), .06)
    r = np.random.default_rng(21)
    sets = [('#e8344e', '#ffd23f'), ('#1f9e8f', '#fff3d6'), ('#7a3fc0', '#ffb02e'), ('#ff7a1f', '#ffffff'), ('#1f5fc4', '#ff5f8a'), ('#d62f7f', '#7fe0d0')]

    def kite(p, x, y, z, rot, c, kind, wire=True):
        co, si = np.cos(rot), np.sin(rot)
        q = lambda a, b: (x + (a * co - b * si) * z, y + (a * si + b * co) * z)
        T, R, B, L = (0, -1.0), (.92, -.02), (0, 1.0), (-.92, -.02)
        c0, c1 = c
        if wire:
            ex, ey = x + r.uniform(-260, 260) - 120, 2330
            p.curve([q(0, .1), ((x + ex) / 2 + 60, (y + ey) / 2 + 120), (ex, ey)], max(1.2, z * .010), c='#fff6e4', a=.55)
        p.poly([q(*T), q(*R), q(*B), q(*L)], c=c0)
        if kind == 0:
            p.poly([q(*T), q(*R), q(0, 0)], c=c1); p.poly([q(*B), q(*L), q(0, 0)], c=c1)
        elif kind == 1:
            p.poly([q(0, -.62), q(.56, 0), q(0, .62), q(-.56, 0)], c=c1); p.poly([q(0, -.30), q(.27, 0), q(0, .30), q(-.27, 0)], c=c0)
        elif kind == 2:
            p.poly([q(*L), q(-.46, -.51), q(.46, .49), q(*B)], c=c1); p.circle(*q(.30, -.34), z * .15, c=c1)
        else:
            p.poly([q(*T), q(*B), q(*L)], c=c1); p.circle(*q(0, -.05), z * .26, c='#fff3d6'); p.circle(*q(0, -.05), z * .15, c=c0)
        p.poly([q(0, .80), q(.24, 1.22), q(0, 1.12), q(-.24, 1.22)], c=c1)
        # The light comes through the paper; the two sticks show.
        p.poly([q(*T), q(*R), q(*B), q(*L)], grad=(q(-.5, -.7), q(.6, .7), [(0, '#ffffff', .34), (.5, '#ffffff', .0), (1, '#3a0f3a', .30)]))
        p.curve([q(*T), q(*B)], max(1.4, z * .022), smooth=False, c='#6b3a22', a=.8)
        p.curve([q(*L), q(-.5, -.30), q(0, -.42), q(.5, -.30), q(*R)], max(1.4, z * .020), c='#6b3a22', a=.8)
        pts = []
        for i in range(24):
            t = i / 23
            a, b = np.sin(t * 9) * .13 * t, 1.12 + t * 1.5
            pts.append(q(a, b))
        p.curve(pts, max(1.2, z * .014), c=c0, a=.9)
        for i in range(5, 24, 5):
            a, b = pts[i]
            p.poly([(a, b), (a - z * .11, b - z * .07), (a - z * .11, b + z * .07)], c=c1); p.poly([(a, b), (a + z * .11, b - z * .07), (a + z * .11, b + z * .07)], c=c1)

    p = Pen()
    for i in range(34):
        kite(p, r.random() * W, 120 + 1350 * r.random() ** 1.1, 12 + 20 * r.random(), r.normal(.15, .4), sets[int(r.random() * 5.99)], int(r.random() * 3.99), False)
    q, a = p.get()
    s.back(mix(q, hexc('#cfe6f2'), .25), a, .2)
    p = Pen()
    for x, y, z, rot, c, kd in ((1040, 980, 92, .50, 1, 1), (150, 1010, 78, -.35, 2, 2), (930, 1290, 60, -.2, 4, 0), (330, 1420, 52, .3, 3, 3), (90, 480, 46, .25, 5, 1)):
        kite(p, x, y, z, rot, sets[c], kd)
    q, a = p.get()
    s.front(q, a, .3)
    # Rooftops, tier on tier.
    def row(y, c0, c1, win, sd, dep, z):
        rr = np.random.default_rng(sd)
        p = Pen()
        x = -30
        while x < W + 20:
            w = (120 + 130 * rr.random()) * z; t = y - (30 + 170 * rr.random()) * z
            g = ((x, 0), (x + w, 0), [(0, c0), (.8, c1), (1, c0)])
            p.rect(x, t, x + w + 2, H, 0, grad=g)
            p.rect(x - 5 * z, t - 9 * z, x + w + 5 * z, t + 5 * z, 2, c=c1)
            for i in range(int(w / (13 * z))):
                arch(p, x + (i + .5) * 13 * z, t - 8 * z, 4.6 * z, 17 * z, c=c0)
            kd = rr.random()
            if kd < .55:
                cx = x + w * (.3 + .4 * rr.random()); m = 30 * z
                for q_ in (-1, -.34, .34, 1):
                    p.curve([(cx + q_ * m, t - 8 * z), (cx + q_ * m, t - 66 * z)], 6 * z, smooth=False, c=c1)
                p.rect(cx - m * 1.3, t - 74 * z, cx + m * 1.3, t - 64 * z, 2, c=c1)
                dome(p, cx, t - 72 * z, m * 1.1, [c1, c1, c0, '#ffe2a0'], light=1, tall=1.0)
            n = int(w / (46 * z))
            for i in range(n):
                for j in range(int(5 / z) + 2):
                    bx, by = x + (i + .5) * w / n, t + (74 + 84 * j) * z
                    if by < H:
                        arch(p, bx, by, 13 * z, 46 * z, c=win if rr.random() < .36 else c0)
                        p.rect(bx - 17 * z, by, bx + 17 * z, by + 5 * z, 1, c=c1)
            x += w + 3
        q, a = p.get()
        s.front(q, a, dep)
    row(1900, '#a8504e', '#e08a62', '#ffe2a0', 4, .35, .8)
    s.front(hexc('#ffb67e'), sm(1700, 2150, Y) * .45 * s.A * (s.DF < .4), .36)
    row(2060, '#6b2c4a', '#b0504f', '#ffd98a', 9, .55, 1.1)
    row(2290, '#35163a', '#6e2a4c', '#ffcf70', 15, .8, 1.5)
    s.front(hexc('#1a0a24'), sm(2150, 2500, Y) * .6 * s.A, .85)
    p = Pen()
    kite(p, 470, 1010, 330, .30, sets[0], 1)
    q, a = p.get()
    s.front(q, a, .95)
    return s
