"""Writes app/src/main/assets/catalog.json and the little pictures for the Browse page."""
from build import *

# The order in the app: a different kind each time you swipe.
ORDER = '''taj azure lotus island sail neon frost gold aurora peacock earthrise orbs sakura retro diwali amethyst dunes corona ribbon alpine
           kitsune shikara jelly kites knot sealink mars balloons halos palm paper lighthouse dahlia ghats comet arches pines crimson suns
           candy cabin morpho marble volcano ember cubes cranes penguin rocks noir'''.split()

# Designs around the three Creative Commons pictures (see THIRD_PARTY.md); the settings come from Bloom, MIT.
ANIME = dict(
    frost=dict(name='Frost', cat='Anime', pack=['wolf'] * 3, c1=-1, c2=-4201729, font='anton', size=.92, stretch=1.4, material=1, y=.215, fx=2),
    crimson=dict(name='Crimson', cat='Anime', pack=['wolf'] * 3, c1=-1, c2=-1, weight=900, b1=-1895137, b2=-15464950, font='shoulders', size=.92, stretch=1.6, material=0, fade=.6, y=.215, back=4, fx=1),
    kitsune=dict(name='Kitsune', cat='Anime', pack=['kitsune'] * 3, c1=-3620, c2=-20377, font='sixcaps', layout=2, size=.8, spacing=.05, material=0, y=.27, above=7, below=8, place=1, fx=1),
    penguin=dict(name='Root', cat='Anime', pack=['penguin'] * 3, c1=-16051168, c2=-16051168, b1=-14043402, b2=-16441298, font='anton', size=.94, stretch=1.5, material=0, y=.27, back=5, fx=2),
)


def plain(p, m, look):
    """The backdrops the app can put behind a subject: 4 plain, 5 halo."""
    h, w = p.shape[:2]
    v, u = np.mgrid[0:h, 0:w].astype(np.float32)
    v, u = v / h, u / w
    a, b = np.array(argb(look['b1'])), np.array(argb(look['b2']))
    grain = (.93 + .14 * (p @ np.array([.299, .587, .114])))[..., None]
    if look['back'] == 4:
        return mix(a.astype(np.float32), b.astype(np.float32), sm(0, 1, v)) * grain
    r = np.hypot(u - .5, (v - .42) * 2)
    return mix((a * 1.06).astype(np.float32), b.astype(np.float32), sm(.10, .78, r)) + a * (.35 * sm(.012, 0, np.abs(r - .40)))[..., None]


def card(look, w=360):
    f = os.path.join(WALLS, look['pack'][0])
    if look.get('back'):
        op = lambda n, s: np.asarray(Image.open(f + '/' + n + '.webp').convert('RGB').resize(s, Image.LANCZOS), np.float32) / 255
        p, m = op('p', (w, 2 * w)), op('m', (2 * w, 2 * w))[:, :w, :1]
        b = plain(p, m, look)
        cov, col = clock(look, w)
        k = cov[..., None] * (1 - look.get('fade', 0) * np.linspace(0, 1, 2 * w)[:, None, None])
        return np.clip((b * (1 - k) + col * k) * (1 - m) + p * m, 0, 1)
    return shot(f, look, w)


if __name__ == '__main__':
    al, out = every(), []
    assert sorted(ORDER) == sorted(list(al) + list(ANIME)), set(ORDER) ^ set(list(al) + list(ANIME))
    th = os.path.join(ROOT, 'app/src/main/assets/thumbs')
    os.makedirs(th, exist_ok=True)
    for n in ORDER:
        if n in ANIME:
            look = dict(id=n, **ANIME[n])
        else:
            _, name, cat, k = al[n]
            look = dict(id=n, name=name, cat=cat, pack=[n] * 3, **k)
        look = {**look, **{k: v for k, v in BASE.items() if k not in look}}
        for k in range(4):
            assert os.path.exists(os.path.join(WALLS, look['pack'][0], 'pbmd'[k] + '.webp')), (n, 'pbmd'[k])
        out.append(look)
        Image.fromarray((card(look) * 255 + .5).astype(np.uint8)).save(os.path.join(th, n + '.webp'), quality=82, method=6)
    with open(os.path.join(ROOT, 'app/src/main/assets/catalog.json'), 'w') as f:
        f.write('[' + ',\n '.join(json.dumps(l) for l in out) + ']\n')
    print(len(out), 'wallpapers')
