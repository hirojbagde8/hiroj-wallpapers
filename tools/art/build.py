"""Draws the wallpapers: python tools/art/build.py [names...]   Without names, all of them."""
import importlib, json, os, sys, tempfile, time
from kit import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
WALLS = os.path.join(ROOT, 'app/src/main/assets/walls')
BASE = dict(angle=90, weight=800, home=0, tilt=0, material=0)


def every():
    o = {}
    for m in ('land', 'space', 'india', 'city', 'form'):
        if os.path.exists(os.path.join(os.path.dirname(__file__), m + '.py')):
            o.update(importlib.import_module(m).ALL)
    return o


if __name__ == '__main__':
    al = every()
    todo = sys.argv[1:] or list(al)
    for n in todo:
        t = time.time()
        fn, name, cat, look = al[n]
        out = fn().save(os.path.join(WALLS, n), **getattr(fn, 'finish', {}))
        look = {**BASE, **look}
        Image.fromarray((shot(os.path.join(WALLS, n), look) * 255).astype(np.uint8)).save(os.path.join(os.environ.get('SHOTS', tempfile.gettempdir()), 'shot_%s.png' % n))
        print(n, round(time.time() - t, 1), 's', flush=True)
