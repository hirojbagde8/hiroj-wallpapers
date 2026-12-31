"""Worlds and stars. The planets are real spheres, lit and shaded point by point."""
from kit import *
from land import scene as _s, clouds, peaks, below, rock, line
import land

ALL = {}


def scene(name, cat='Space', **look):
    def reg(fn):
        ALL[fn.__name__] = (fn, name, cat, look)
        return fn
    return reg


def nebula(seed, cols, power=1.6, freq=2.2, dark=.9):
    """Clouds of coloured gas with darker lanes in front."""
    a = fbm(freq, seed, 7, .55)
    q = fbm(freq * 1.4, seed + 7, 5) - .5
    r = fbm(freq * 1.4, seed + 8, 5) - .5
    a = warp(a, q * 420, r * 420)
    b = warp(fbm(freq * 1.2, seed + 9, 7, .55), r * 380, q * 380)
    lane = sm(.42, .66, warp(fbm(freq * 1.8, seed + 21, 6, .55, ridge=True), q * 300, r * 300))
    c = ramp(b, *cols)
    k = np.clip((a - .30) * 2.1, 0, 1.2) ** power
    return c * (k * (1 - dark * lane * .75))[..., None]


def sphere(cx, cy, r, light, tilt=0., spin=0.):
    """Coverage, light and surface position (longitude, latitude in radians) of a ball."""
    x, y = (X - cx) / r, (Y - cy) / r
    d2 = x * x + y * y
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    a = np.clip((1 - np.sqrt(d2)) * r / 1.3 + .5, 0, 1)
    l = np.array(light, np.float32); l /= np.linalg.norm(l)
    n = np.stack([x, y, z], -1)
    lam = n @ l
    ct, st = np.cos(tilt), np.sin(tilt)
    xx, yy = x * ct + y * st, -x * st + y * ct
    lat = np.arcsin(np.clip(yy, -1, 1))
    lon = np.arctan2(xx, np.maximum(z, 1e-4)) + spin
    return a, lam, z, lon, lat, n


def on_ball(n, freq, seed, oct=6, gain=.55, stretch=(1, 1, 1)):
    """Noise that wraps round a ball without stretching at its edge."""
    r = np.random.default_rng(seed)
    g = r.random((40, 40, 40)).astype(np.float32)
    s, a, t = 0, 1, 0
    for i in range(oct):
        f = freq * 2 ** i
        c = [(n[..., k] * stretch[k] * f + 11.3 * (i + 1) + k * 5) for k in range(3)]
        s, t, a = s + a * nd.map_coordinates(g, c, order=1, mode='grid-wrap'), t + a, a * gain
    return s / t


def ring(cx, cy, r, tilt, flat, r0, r1, seed):
    """A flat ring round a planet: coverage, brightness and which half is nearer."""
    ct, st = np.cos(tilt), np.sin(tilt)
    x, y = (X - cx) * ct + (Y - cy) * st, (-(X - cx) * st + (Y - cy) * ct) / flat
    d = np.hypot(x, y) / r
    t = np.clip((d - r0) / (r1 - r0), 0, 1)
    rr = np.random.default_rng(seed)
    prof = sum(np.interp(np.linspace(0, 1, 2048), np.linspace(0, 1, k), rr.random(k)) * w for k, w in ((14, .5), (60, .3), (260, .2)))
    v = np.interp(t, np.linspace(0, 1, 2048), prof)
    a = sm(r0, r0 + .02, d) * sm(r1, r1 - .03, d)
    gap = 1 - .92 * np.exp(-((t - .64) / .022) ** 2)
    return a * gap * np.clip(.15 + v * 1.25, 0, 1), v, y > 0, d


def mesa(s, seed, ground, dk, lt_, haze, dep, blocks, lay_=.34, hi='#ffd0a0'):
    """Flat-topped rocks with layered walls, lit from the left. A block is left, right, top, slope."""
    xs = X[0]
    jag = (line(9, seed, 7, .6) - .5) * 46
    h = np.full(W, float(ground)) - 20 * line(4, seed + 1)
    for x0, x1, top, sl in blocks:
        q = xs + jag * 1.2
        up = sm(x0 - sl, x0 + sl * .3, q) * sm(x1 + sl, x1 - sl * .3, q)
        h = np.minimum(h, ground - (ground - top) * up ** .8 + (line(14, seed + int(x0) % 7, 5) - .5) * 40)
    d = Y - h[None]
    n = nd.gaussian_filter(fbm(4, seed + 2, 7, .56, aspect=.22, ridge=True), (3, 1))   # upright cracks
    fine = nd.gaussian_filter(fbm(14, seed + 5, 6, .6), 1)
    l = .5 + (np.roll(n, 7, 1) - n) * 2.8 + (np.roll(fine, 3, 1) - fine) * 2.6 - np.gradient(nd.gaussian_filter1d(h, 7))[None] * .12 * np.exp(-np.maximum(d, 0) / 900)
    lay = np.interp((Y + (fbm(3, seed, 4) - .5) * 46) % 420, np.arange(420), nd.gaussian_filter1d(np.random.default_rng(seed).random(420), 3) * 2.6 - .8)
    c = mix(hexc(dk), hexc(lt_), np.clip(l * .82 + (np.clip(lay, 0, 1) - .5) * lay_, 0, 1))
    c = mix(c, hexc(hi), (np.exp(-np.maximum(d, 0) / 7) * .55)[..., None])
    c = mix(c, hexc(haze), sm(ground - 460, ground + 20, Y)[..., None] * .85)
    s.front(np.clip(c, 0, 1), below(h), dep)


@scene('Azure Giant', c1=-1, c2=-7025409, font='anton', size=.96, stretch=1.5, y=.265, fx=4)
def azure():
    s = Scene(hexc('#03050f'))
    s.B += nebula(5, [(0, '#0a1550'), (.45, '#1c3fa8'), (.62, '#7a3fc0'), (1, '#e36ab0')]) * .75
    s.add(stars(1500, 2))
    cx, cy, r = 600, 1310, 450
    lt = (-.75, -.42, .50)
    a, lam, z, lon, lat, n = sphere(cx, cy, r, lt, -.32)
    turb = on_ball(n, 2.2, 3, 6) - .5
    b = lat * 1.0 + turb * .16
    band = np.interp(b, np.linspace(-1.7, 1.7, 90), nd.gaussian_filter1d(np.random.default_rng(12).random(90), .8))
    fine = on_ball(np.stack([n[..., 0] * .3, b, n[..., 2] * .3], -1), 7, 9, 5)
    c = ramp(np.clip(band * .75 + fine * .45 - .1, 0, 1), (0, '#0d2f86'), (.35, '#2f78d8'), (.6, '#7cc4f4'), (.8, '#d6f1ff'), (1, '#ffffff'))
    storm = np.exp(-(((lon - .32) / .23) ** 2 + ((lat - .30) / .11) ** 2) * 1.6)
    c = mix(c, hexc('#0a256e'), storm[..., None] * .8)
    day = sm(-.18, .85, lam) ** 1.1
    c = c * (day * 1.12 + .012)[..., None]
    rim = (1 - z) ** 2.6 * sm(-.25, .5, lam)
    c = c + rim[..., None] * hexc('#7fd0ff') * .85
    ra, rv, nearer, rd = ring(cx, cy, r, -.32, .26, 1.32, 2.15, 5)
    rc = ramp(rv, (0, '#4a5c9a'), (.5, '#a9c2ec'), (1, '#f4f8ff'))
    # The planet throws its shadow over the far side of the ring.
    ux, uy = (X - cx) / r, (Y - cy) / r
    along = ux * lt[0] + uy * lt[1]; across = np.abs(ux * lt[1] - uy * lt[0]) / .86
    shade = 1 - .93 * sm(1.03, .95, across) * (along < 0)
    s.back(rc * (shade * .95)[..., None], ra * (~nearer) * .92, .75)
    s.add((np.exp(-np.maximum(np.hypot(X - cx, Y - cy) - r, 0) / 46) * sm(-.6, .8, along) * (np.hypot(X - cx, Y - cy) > r - 3) * .5)[..., None] * hexc('#4aa6ff'))
    s.front(np.clip(c, 0, 1), a, .35 + .35 * z)
    sr = ring(cx, cy + 58, r, -.32, .26, 1.32, 2.15, 5)[0] * sm(-.1, .3, lam)
    s.shine(np.zeros(3)); s.F *= (1 - .0 * sr[..., None])
    s.front(rc * .98, ra * nearer * .95, .85)
    a, lam, z, *_, n = sphere(250, 2010, 92, lt)
    k = on_ball(n, 3, 8, 6)
    s.front(ramp(k, (.25, '#6d7690'), (.7, '#e6ebf8')) * (sm(-.08, .9, lam))[..., None], a, .95)
    return s


@scene('Red Horizon', c1=-1, c2=-22144, font='shoulders', weight=900, size=.94, stretch=1.6, y=.255, fx=1)
def mars():
    s = Scene(ramp(V / .58, (0, '#1c0d1c'), (.35, '#5a2330'), (.75, '#c96a4a'), (1, '#f2b184')))
    s.add(stars(420, 6, bottom=.28) * .7)
    for cx, cy, r, sd in ((905, 330, 74, 3), (250, 555, 40, 5)):
        a, lam, z, *_, n = sphere(cx, cy, r, (.7, .5, .35))
        k = on_ball(n, 2.4, sd, 5)
        s.back(mix(hexc('#5a2330'), ramp(k, (.2, '#b98a7c'), (.8, '#ffe3cf')), (sm(-.1, .8, lam) * .95)[..., None]), a * .95, .02)
    k, n = clouds(6, 1.6, .16, .5, .8)
    s.back(hexc('#f0a583'), k * .35 * sm(400, 1200, Y), .05)
    h0 = peaks(1290, 190, 2.5, 8, .8)
    s.back(mix(rock(h0, 3, '#a4553f', '#e59a72'), hexc('#eaa27b'), sm(0, 300, Y - h0[None])[..., None] * .8), below(h0), .3)
    for seed, ground, dk, lt_, haze, dep, blocks in (
            (4, 1520, '#7a3630', '#f09a68', '#eaa27b', .15, ((60, 330, 1010, 60), (905, 1300, 1120, 70))),
            (15, 1700, '#4b1c22', '#e2794c', '#d98058', .35, ((470, 730, 610, 70), (400, 860, 930, 90), (300, 960, 1330, 110))),
            (23, 1850, '#33121a', '#b9553a', '#a2523c', .55, ((-200, 200, 1290, 70), (-200, 330, 1560, 90), (1030, 1500, 1500, 90)))):
        mesa(s, seed, ground, dk, lt_, haze, dep, blocks)
    s.front(hexc('#e39a72'), land.mist(9, 1730, 80) * .55 * s.A, .45)
    h2 = 1900 - 100 * line(1.6, 41, 4)
    rip = np.sin((Y - h2[None]) * .10 / (.35 + 1.4 * sm(1850, 2400, Y)) + fbm(3.5, 8, 5, aspect=.55) * 30) * .5 + .5
    c = mix(mix(hexc('#6b2a28'), hexc('#cf7148'), rip * .75), hexc('#2b0f18'), sm(60, 560, Y - h2[None])[..., None])
    s.front(c, below(h2, 3), .7)
    return s


@scene('Earthrise', c1=-1, c2=-10842625, font='bebas', size=.96, stretch=1.55, y=.24, fx=4)
def earthrise():
    s = Scene(hexc('#010207'))
    s.B += nebula(31, [(0, '#050a22'), (.5, '#101f55'), (1, '#40306a')], 1.8) * .45
    s.add(stars(1700, 12))
    cx, cy, r = 600, 1240, 500
    lt = (.55, -.62, .42)
    a, lam, z, lon, lat, n = sphere(cx, cy, r, lt)
    m = n @ np.array([[.86, .1, -.5], [0, .98, .2], [.5, -.17, .84]], np.float32)
    k = on_ball(m, 1.25, 25, 8, .56)
    land_ = sm(.505, .53, k)
    hgt = on_ball(m, 4, 27, 6)
    sea = ramp(k, (.25, '#04123c'), (.5, '#0f4d94'))
    soil = ramp(np.clip(hgt * 1.2 - .1 + np.abs(lat) * .15, 0, 1), (.2, '#2d5a2f'), (.5, '#7c8a4b'), (.7, '#c3a56f'), (1, '#efe6d2'))
    c = mix(sea, soil, land_)
    c = mix(c, hexc('#f3f8ff'), sm(1.05, 1.22, np.abs(lat) + (hgt - .5) * .3))
    half = np.array(lt, np.float32) / np.linalg.norm(lt) + np.array([0, 0, 1], np.float32); half /= np.linalg.norm(half)
    c = c + ((np.clip(n @ half, 0, 1) ** 60) * (1 - land_) * .6)[..., None]
    w = on_ball(m, 1.7, 41, 3) - .5
    cl = on_ball(m + np.stack([w, -w, w], -1) * .6, 2.6, 43, 8, .6, (1, 1.9, 1))
    cl = sm(.50, .70, cl)
    c = mix(c, hexc('#ffffff'), cl[..., None] * .93)
    day = sm(-.12, .75, lam)
    night = (1 - sm(-.2, .05, lam)) * land_ * sm(.60, .72, on_ball(m, 26, 9, 2)) * (1 - cl)
    c = c * (day * 1.1 + .006)[..., None] + night[..., None] * hexc('#ffc46a') * .9
    c = c + ((1 - z) ** 2.4 * sm(-.3, .4, lam))[..., None] * hexc('#6bb8ff')
    d = np.hypot(X - cx, Y - cy) - r
    side = ((X - cx) * lt[0] + (Y - cy) * lt[1]) / (np.hypot(X - cx, Y - cy) + 1) / np.hypot(lt[0], lt[1])
    s.add((np.exp(-np.maximum(d, 0) / 30) * sm(-.35, .7, side))[..., None] * hexc('#3f9bff') * .95)
    s.front(np.clip(c, 0, 1), a, .1 + .2 * z)
    # The ground of the moon, with craters that catch the light.
    g = np.zeros((H, W), np.float32)
    rr = np.random.default_rng(7)
    top = 1720 + 130 * ((np.linspace(-1, 1, W) - .15) ** 2) + 46 * (line(4, 9, 7) - .5)
    dep = np.clip((Y - top[None]) / (H - 1720), 0, 1)
    for i in range(150):
        t = rr.random() ** 1.5
        y0 = 1735 + 700 * t; x0 = rr.random() * (W + 200) - 100; q = (7 + 120 * t) * (.25 + .9 * rr.random() ** 2.2)
        e = np.hypot((X - x0) / q, (Y - y0) / (q * (.24 + .30 * t)))
        g += np.where(e < 1, (e ** 2.4 - 1) * .55, 0) * q * .5 + np.exp(-((e - 1.04) / .16) ** 2) * q * .16
    g += (fbm(5, 61, 8, .56, aspect=2.2) - .5) * 60 * (.3 + dep)
    gx, gy = np.gradient(nd.gaussian_filter(g, 1.0), axis=(1, 0))
    l = np.clip(.42 + gx * -.52 + gy * .62, 0, 1.25)
    soil = mix(hexc('#0b0e18'), hexc('#c9ccd6'), l * (.92 - .5 * dep))
    s.front(np.clip(soil, 0, 1), below(top), .5 + .5 * dep)
    return s


@scene('Binary Suns', c1=-1, c2=-12640, font='anton', size=.94, stretch=1.4, y=.23, fx=1)
def suns():
    s = Scene(ramp(V / .62, (0, '#14123a'), (.4, '#4b2a6e'), (.72, '#c2577f'), (1, '#ffb27c')))
    s.add(stars(500, 31, bottom=.3) * .7)
    s.add((halo(430, 1020, 260, 2.2) * .7)[..., None] * hexc('#ffb36b'))
    s.add((halo(850, 830, 120, 2.2) * .6)[..., None] * hexc('#ff7f8e'))
    s.back(ramp((Y - 850) / 340, (0, '#fff7da'), (1, '#ffc27a')), disc(430, 1020, 172, 2.5), .03)
    s.back(ramp((Y - 760) / 140, (0, '#ffe0d8'), (1, '#ff9a96')), disc(850, 830, 76, 2), .03)
    k, n = clouds(19, 1.5, .12, .50, .78)
    s.back(ramp(V / .5, (0, '#6a3f80'), (1, '#ffc394')), k * .7 * sm(500, 900, Y), .08)
    a, lam, z, lon, lat, n = sphere(1010, 330, 250, (-.6, .75, .3), .5)
    b = np.interp(lat + (on_ball(n, 2, 3, 5) - .5) * .2, np.linspace(-1.6, 1.6, 40), np.random.default_rng(4).random(40))
    s.back(mix(hexc('#33225c'), ramp(b, (0, '#a5648f'), (1, '#ffd2b5')), (sm(-.15, .8, lam) * .85)[..., None]), a * .9, .02)
    # Stone needles of an old sea floor.
    mesa(s, 31, 1640, '#6b3f74', '#d98596', '#ffb08c', .12, ((95, 165, 930, 34), (300, 352, 1120, 30), (930, 1010, 1010, 40), (1090, 1300, 1190, 50)), .16, '#ffd9b0')
    mesa(s, 42, 1760, '#3a1f52', '#c06482', '#e98a86', .35, ((585, 690, 560, 46), (545, 760, 980, 60), (500, 800, 1320, 80), (-60, 90, 1180, 50), (-90, 190, 1450, 70)), .16, '#ffd0a8')
    mesa(s, 57, 1960, '#24103a', '#8e4470', '#a9516a', .6, ((985, 1105, 1010, 46), (930, 1170, 1400, 70), (870, 1300, 1700, 90), (150, 262, 1420, 46), (90, 330, 1690, 70)), .16, '#ffb794')
    h = 1990 - 130 * line(1.5, 22, 4)
    rip = np.sin((Y - h[None]) * .11 + fbm(4, 8, 4, aspect=.5) * 24) * .5 + .5
    s.front(mix(mix(hexc('#7a3a63'), hexc('#a9516a'), rip * .6), hexc('#160b26'), sm(20, 420, Y - h[None])[..., None]), below(h, 3), .85)
    return s


@scene('First Light', c1=-1, c2=-18297, font='unbounded', weight=800, size=.92, stretch=1.7, y=.27, fx=4)
def ember():
    s = Scene(hexc('#04030b'))
    s.B += nebula(71, [(.2, '#1a2f8f'), (.42, '#7a2fa8'), (.56, '#ff5a5f'), (.72, '#ffb45c'), (1, '#fff0c0')], 1.1, 1.7, .7) * 1.35
    s.add(stars(1700, 9, .1))
    cx, cy, r = 470, 2290, 1420
    sx, sy = 905, 940
    lt = (sx - cx, sy - cy, -330.)
    s.add((halo(sx, sy, 200, 2) * .8)[..., None] * hexc('#ffa25c')); s.add((halo(sx, sy, 46, 2.2))[..., None] * hexc('#fff2d8'))
    a, lam, z, lon, lat, n = sphere(cx, cy, r, lt, .4)
    d = np.hypot(X - cx, Y - cy) - r
    near = np.exp(-(np.hypot(X - sx, Y - sy) / 560) ** 2)
    s.add((np.exp(-np.maximum(d, 0) / (16 + 60 * near)) * (.16 + 1.0 * near))[..., None] * mix(hexc('#4a7dff'), hexc('#ffd0a0'), near))
    k = on_ball(n, 5, 25, 8, .56)
    cl = sm(.50, .70, on_ball(n, 7, 43, 8, .6, (1, 2.4, 1)))
    c = mix(mix(hexc('#0a1c4a'), hexc('#5a4a3a'), sm(.5, .54, k)), hexc('#e8e2f0'), cl * .9)
    day = sm(-.42, .30, lam)
    c = c * (day ** 1.6 * 1.0 + .015)[..., None] * mix(hexc('#8fa4ff'), hexc('#ffb880'), near)
    night = sm(.63, .76, on_ball(n, 60, 9, 2)) * sm(.5, .54, k) * (1 - day) ** 2 * (1 - cl)
    c = c + night[..., None] * hexc('#ffb350') * .9
    e = np.exp(np.minimum(d, 0) / 26)
    c = c + (e * (.22 + 1.1 * near))[..., None] * mix(hexc('#5a8cff'), hexc('#ffe0b8'), near)
    s.front(np.clip(c, 0, 1), a, .2 + .7 * sm(900, 2400, Y))
    a, lam, z, *_, n = sphere(255, 830, 118, (sx - 255, sy - 830, -60.))
    c = ramp(on_ball(n, 2.6, 8, 7), (.2, '#6a4a5c'), (.8, '#ffd9bd')) * (sm(-.05, .9, lam) + .012)[..., None]
    s.front(c, a, .1)
    return s


@scene('Total Eclipse', c1=-1, c2=-9040, font='outfit', weight=700, size=.90, stretch=1.45, y=.205, fx=4, material=1, glass=.2)
def corona():
    s = Scene(hexc('#030308'))
    s.add(stars(1000, 15) * .8)
    cx, cy, r = 600, 1050, 330
    d = np.hypot(X - cx, Y - cy) / r
    an = np.arctan2(Y - cy, X - cx)
    rr = np.random.default_rng(3)
    ray = np.zeros_like(d)
    for k, w in ((7, .5), (19, .32), (47, .2), (120, .12)):
        g = rr.random(k); g = np.append(g, g[0])
        t = (an + np.pi) / (2 * np.pi) * k + (d - 1) * .5 * np.sin(k)
        i = np.floor(t).astype(int) % k; f_ = t - np.floor(t); f_ = f_ * f_ * (3 - 2 * f_)
        ray += w * (g[i] * (1 - f_) + g[(i + 1) % k] * f_)
    cor = np.exp(-(d - 1) * (4.6 - 3.0 * ray)) * (d > .97) * (.55 + .7 * ray)
    s.add(cor[..., None] * ramp(np.clip((d - 1) / 1.5, 0, 1), (0, '#fffaf0'), (.25, '#ffdca0'), (.6, '#e08a50'), (1, '#5b3a86')))
    s.add((np.exp(-np.maximum(d - 1, 0) * 26) * (d > .9))[..., None] * hexc('#ff7a5a'))
    a, lam, z, *_, n = sphere(cx, cy, r, (0, 1, .2))
    k = on_ball(n, 2.6, 5, 7)
    s.front(ramp(k, (.2, '#050509'), (.8, '#15151f')) + ((1 - z) ** 5 * .10)[..., None], a, .5)
    fl = np.exp(-(((X - cx - r * .70) / 13) ** 2 + ((Y - cy + r * .70) / 13) ** 2)) + .6 * halo(cx + r * .7, cy - r * .7, 26, 2.4)
    star = np.exp(-np.abs(Y - cy + r * .70) / 3) * np.exp(-np.abs(X - cx - r * .70) / 90) + np.exp(-np.abs(X - cx - r * .70) / 3) * np.exp(-np.abs(Y - cy + r * .7) / 90)
    g = np.clip(fl + star * .8, 0, 1)
    s.front(hexc('#fff6e0'), g * (d < 1.03), .52); s.add(g[..., None] * hexc('#fff0d0'))
    x = X[0]
    h = peaks(2060, 330, 2.4, 14, 1.2)
    s.front(mix(rock(h, 3, '#04040a', '#2b2438', contrast=.9), hexc('#1b1526'), sm(0, 380, Y - h[None])[..., None] * .7), below(h), .75)
    s.front(hexc('#6b4a58'), land.mist(3, 2120, 70) * .38 * s.A * (Y > 1800), .8)
    q, al = land.forest(2290 - 60 * line(2, 8, 4), 5, 230, 27, '#020205', .5)
    s.front(q, al, .95); s.front(hexc('#020205'), sm(2262, 2285, Y), 1.)
    return s


@scene('Comet Night', c1=-1, c2=-8265729, font='bebas', size=.96, stretch=1.5, y=.33, fx=4)
def comet():
    s = Scene(ramp(V / .75, (0, '#04081f'), (.45, '#0d2354'), (.8, '#2c5a94'), (1, '#6f9fc0')))
    s.add(stars(1500, 77, bottom=.7))
    cx, cy = 770, 385
    ang = np.radians(-128)
    ux, uy = -np.cos(ang), np.sin(ang)
    al = (X - cx) * np.cos(ang) + (Y - cy) * np.sin(ang)
    ac = -(X - cx) * np.sin(ang) + (Y - cy) * np.cos(ang)
    t = np.maximum(al, 0)
    dust = np.exp(-((ac - t * t / 3800) / (16 + t * .16)) ** 2) * np.exp(-t / 520) * (al > -20)
    ion = np.exp(-((ac + t * .05) / (7 + t * .035)) ** 2) * np.exp(-t / 760) * (al > -10) * (.6 + .7 * np.interp(ac / (t * .05 + 9), np.linspace(-3, 3, 60), np.random.default_rng(1).random(60)))
    s.add((dust * .95)[..., None] * hexc('#ffe7c0')); s.add((ion * .85)[..., None] * hexc('#6fb8ff'))
    s.add((halo(cx, cy, 20, 2.1))[..., None] * hexc('#ffffff')); s.add((halo(cx, cy, 90, 2.4) * .5)[..., None] * hexc('#a9d8ff'))
    h0 = peaks(1420, 230, 2.6, 4)
    s.back(mix(rock(h0, 8, '#274a78', '#6f9cc4', ('#5d88b4', '#dff0ff'), .4), hexc('#6f9fc0'), sm(0, 330, Y - h0[None])[..., None] * .7), below(h0), .3)
    x = np.linspace(-1, 1, W)
    h = 1800 - 960 * np.exp(-np.abs(x - .34) ** 1.05 * 2.5) - 520 * np.exp(-np.abs(x + .62) ** 1.1 * 3) - 130 * (line(6, 27, 8, .55, True) - .5)
    s.front(mix(rock(h, 12, '#0c1d3e', '#3f6fa0', ('#2f5a8c', '#e4f4ff'), .75, contrast=1.3), hexc('#24507f'), sm(300, 950, Y - h[None])[..., None] * .75), below(h), .15)
    s.front(hexc('#7fa9cc'), land.mist(4, 1830, 90) * .55 * s.A, .4)
    for i, (y, sz, c) in enumerate(((1900, 170, '#0c2444'), (2060, 260, '#071730'), (2260, 400, '#030a19'))):
        hh = y - 90 * line(2.3, 50 + i, 4)
        q, a = land.forest(hh, 60 + i, sz, 22 + 20 * i, c, .45)
        s.front(q, a, .5 + .2 * i); s.front(hexc(c), below(hh), .55 + .2 * i)
    return s
