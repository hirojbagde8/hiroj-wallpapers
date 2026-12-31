"""Things made of light and matter: modelled here, rendered with Blender's Cycles (pip install bpy)."""
import colorsys, math, os, tempfile
import bpy
from mathutils import Matrix, Vector
from kit import *
from space import nebula

ALL = {}
CACHE = os.environ.get('RENDERS', os.path.join(tempfile.gettempdir(), 'hiroj-renders'))
os.makedirs(CACHE, exist_ok=True)
SPP = int(os.environ.get('SPP', 56))
DRAFT = int(os.environ.get('DRAFT', 100))  # per cent of the full size, for a quick look


def scene(name, cat='3D', **look):
    def reg(fn):
        ALL[fn.__name__] = (fn, name, cat, look)
        return fn
    return reg


def lin(c):
    r = hexc(c) if isinstance(c, str) else np.asarray(c, np.float32)
    return tuple(float(v) for v in np.where(r <= .04045, r / 12.92, ((r + .055) / 1.055) ** 2.4)) + (1.,)


# ---------------------------------------------------------------- the studio: a frame 5 wide and 10 high round the origin

def studio(dist=22., look_from=(0, 0), world='#000000', power=1., bands=None, view='Khronos PBR Neutral'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = SPP
    s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.max_bounces = 10; s.cycles.transmission_bounces = 10; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_refractive = False; s.cycles.caustics_reflective = False
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
    s.view_settings.view_transform = view
    if view == 'AgX':
        try: s.view_settings.look = 'AgX - Punchy'
        except TypeError: pass
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o)
    az, el = map(math.radians, look_from)
    o.location = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 24 * dist / 10; c.clip_end = 500
    s.camera = o
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(world); b.inputs[1].default_value = power
    if bands:  # a room of light and dark stripes, which is what makes metal look like metal
        t = w.node_tree
        new = lambda kind, **k: _node(t, kind, k)
        tc, mp, sx, nz, ad = new('TexCoord'), new('Mapping'), new('SeparateXYZ'), new('TexNoise'), new('Math')
        mp.inputs['Rotation'].default_value = (.35, .25, 0); nz.inputs['Scale'].default_value = 1.3; nz.inputs['Detail'].default_value = 1
        ml = new('Math', operation='MULTIPLY_ADD'); ml.inputs[1].default_value = .5; ml.inputs[2].default_value = .5
        n2 = new('Math', operation='MULTIPLY_ADD'); n2.inputs[1].default_value = .34; n2.inputs[2].default_value = -.17
        rp = ramp_node(new, bands)
        t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], sx.inputs[0]); t.links.new(tc.outputs['Generated'], nz.inputs[0])
        t.links.new(sx.outputs[2], ml.inputs[0]); t.links.new(nz.outputs[0], n2.inputs[0]); t.links.new(ml.outputs[0], ad.inputs[0]); t.links.new(n2.outputs[0], ad.inputs[1])
        t.links.new(ad.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], b.inputs[0])
    return s


def lamp(x, y, z, size, power, col='#ffffff', at=(0, 0, 0), sy=None, seen=True):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = power; l.color = lin(col)[:3]
    l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size
    o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z); o.rotation_euler = (Vector(at) - o.location).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    o.visible_glossy = seen
    return o


def mat(col='#ffffff', rough=.4, metal=0., **k):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value = lin(col); b['Roughness'].default_value = rough; b['Metallic'].default_value = metal
    names = dict(trans='Transmission Weight', ior='IOR', coat='Coat Weight', coat_rough='Coat Roughness', sheen='Sheen Weight', glow='Emission Strength', sss='Subsurface Weight', film='Thin Film Thickness', film_ior='Thin Film IOR', alpha='Alpha', aniso='Anisotropic', spec='Specular IOR Level')
    for n, v in k.items():
        if n == 'glow_col': b['Emission Color'].default_value = lin(v)
        elif n == 'sss_r': b['Subsurface Radius'].default_value = v
        elif n == 'sheen_col': b['Sheen Tint'].default_value = lin(v)
        else: b[names[n]].default_value = v
    if 'glow' in k and 'glow_col' not in k: b['Emission Color'].default_value = lin(col)
    return m


def nodes(m):
    t = m.node_tree
    return t, t.nodes['Principled BSDF'], (lambda kind, **k: _node(t, kind, k))


def _node(t, kind, k):
    n = t.nodes.new('ShaderNode' + kind)
    for a, v in k.items(): setattr(n, a, v)
    return n


def ramp_node(new, stops):
    r = new('ValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = lin(c)
    return r


def mesh(v, f, m=None, smooth=True, name='o', cols=None):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f]); d.update()
    if smooth: d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    if cols is not None:
        a = d.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.asarray(cols, np.float32).reshape(-1))
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    if m: d.materials.append(m)
    return o


def grid(P_, m=None, wrap_u=False, wrap_v=False, smooth=True, cols=None):
    """A surface from points shaped (n, k, 3)."""
    n, k = P_.shape[:2]
    i, j = np.meshgrid(np.arange(n if wrap_u else n - 1), np.arange(k if wrap_v else k - 1), indexing='ij')
    a, b = (i + 1) % n, (j + 1) % k
    f = np.stack([i * k + j, a * k + j, a * k + b, i * k + b], -1).reshape(-1, 4)
    return mesh(P_.reshape(-1, 3), f, m, smooth, cols=cols)


def ball(x, y, z, r, m, sub=5, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(x, y, z)); o = bpy.context.object
    if smooth: bpy.ops.object.shade_smooth()
    o.data.materials.append(m); return o


def box(x, y, z, sx, sy, sz, m, bevel=.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 3; bpy.ops.object.shade_smooth(); q.harden_normals = False
        o.modifiers.new('n', 'WEIGHTED_NORMAL')
    o.data.materials.append(m); return o


def cyl(x, y, z, r, h, m, r2=None, n=64, rot=(0, 0, 0), bevel=.0, smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z), rotation=rot); o = bpy.context.object
    if bevel:
        q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 3; q.limit_method = 'ANGLE'
    if smooth: bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object, 'shade_auto_smooth') else None
    o.data.materials.append(m); return o


def torus(R, r, m, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=200, minor_segments=40, location=loc, rotation=rot); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o


def tube(P_, r, m, closed=False, n=28, flat=1., twist=0.):
    """A pipe or a flat band along a line of points."""
    P_ = np.asarray(P_, float); k = len(P_); r = np.broadcast_to(r, (k,))
    T = np.gradient(P_, axis=0) if not closed else np.roll(P_, -1, 0) - np.roll(P_, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.zeros_like(P_); v = np.cross(T[0], [0, 0, 1.]); v = v if np.linalg.norm(v) > .1 else np.cross(T[0], [1., 0, 0]); N[0] = v / np.linalg.norm(v)
    for i in range(1, k):
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = v / np.linalg.norm(v)
    B_ = np.cross(T, N)
    if closed:  # spread the leftover turn, so that the ends meet
        e = N[-1] - T[0] * (N[-1] @ T[0]); w = math.atan2(e @ B_[0], e @ N[0])
        a = -w * np.arange(k) / k
        N, B_ = N * np.cos(a)[:, None] + B_ * np.sin(a)[:, None], B_ * np.cos(a)[:, None] - N * np.sin(a)[:, None]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    tw = twist * np.linspace(0, 2 * np.pi, k, endpoint=not closed)
    ca, sa = np.cos(a)[None], np.sin(a)[None] * flat
    x = ca * np.cos(tw)[:, None] - sa * np.sin(tw)[:, None]; y = ca * np.sin(tw)[:, None] + sa * np.cos(tw)[:, None]
    G = P_[:, None] + (x[..., None] * N[:, None] + y[..., None] * B_[:, None]) * r[:, None, None]
    return grid(G, m, closed, True)


def backdrop(img, y=9., dist=22.):
    """The painted background as a far wall, for glass to look through."""
    f = os.path.join(CACHE, 'wall.png'); Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(f)
    k = (dist + y) / dist
    g = 7.  # far wider than the picture, so that its edges never show in the glass
    o = mesh([(-2.5 * k * g, y, -5 * k * g), (2.5 * k * g, y, -5 * k * g), (2.5 * k * g, y, 5 * k * g), (-2.5 * k * g, y, 5 * k * g)], [(0, 1, 2, 3)], None, False, 'wall')
    lo, hi = .5 - g / 2, .5 + g / 2
    u = o.data.uv_layers.new(); u.data.foreach_set('uv', [lo, lo, hi, lo, hi, hi, lo, hi])
    m = bpy.data.materials.new('wall'); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    i, e, q = t.nodes.new('ShaderNodeTexImage'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeOutputMaterial')
    i.image = bpy.data.images.load(f, check_existing=False); i.extension = 'EXTEND'
    t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], q.inputs[0]); o.data.materials.append(m)
    return o


# ---------------------------------------------------------------- rendering

def _read(f):
    i = bpy.data.images.load(f, check_existing=False); i.colorspace_settings.name = 'Non-Color'
    a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[::-1].copy()
    bpy.data.images.remove(i); return a


def _go(f, pct=100, spp=None, denoise=True):
    s = bpy.context.scene; s.render.filepath = f; s.render.resolution_percentage = pct * DRAFT // 100
    old = s.cycles.samples; s.cycles.samples = spp or old; s.cycles.use_denoising = denoise
    bpy.ops.render.render(write_still=True); s.cycles.samples = old; s.cycles.use_denoising = True
    return _read(f)


def shoot(name, build, near=-3., far=4.):
    """Renders once and keeps the passes. build() returns the things in front of the clock and those behind it."""
    keep = os.path.join(CACHE, name + '.npz')
    if os.path.exists(keep):
        z = np.load(keep)
        big = lambda q: q if q.shape[0] == H else nd.zoom(q.astype(np.float32), (H / q.shape[0], W / q.shape[1]) + (1,) * (q.ndim - 2), order=1, grid_mode=True, mode='nearest')
        return big(z['pic']), big(z['a']), big(z['d']), (z['back'] if 'back' in z.files else None)
    front, back = build()
    s = bpy.context.scene
    pic = _go(os.path.join(CACHE, name + '_p.png'))
    out = {}
    if back:
        for o in front: o.visible_camera = False
        out['back'] = _go(os.path.join(CACHE, name + '_b.png'), 60, max(24, SPP // 2)).astype(np.float16)
        for o in front: o.visible_camera = True
        for o in back: o.is_holdout = True
    # Distance and coverage of the subject alone.
    m = bpy.data.materials.new('depth'); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    g, r, e, q = (t.nodes.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'Emission', 'OutputMaterial'))
    mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = far; mr.inputs[2].default_value = near
    t.links.new(g.outputs['Position'], r.inputs[0]); t.links.new(r.outputs[1], mr.inputs[0]); t.links.new(mr.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], q.inputs[0])
    for o in s.objects:
        if o.name.startswith('wall'): o.hide_render = True
    for o in front:
        if o.type in ('MESH', 'META', 'CURVE'):
            for sl in o.material_slots: sl.material = m
            if not o.material_slots: o.data.materials.append(m)
    s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'
    d = _go(os.path.join(CACHE, name + '_d.png'), 100, 24, False)
    a = d[..., 3]
    out.update(pic=pic.astype(np.float16), a=a.astype(np.float16), d=np.where(a > .4, d[..., 0], 0).astype(np.float16))
    np.savez_compressed(keep, **out)
    return shoot(name, None)


def assemble(name, build, bg=None, near=-3., far=4., glow=0., glow_r=26, thr=.8, wall=False):
    pic, a, d, back = (None if q is None else q.astype(np.float32) for q in shoot(name, build, near, far))
    if back is not None:
        b = np.stack([nd.zoom(back[..., k], (H / back.shape[0], W / back.shape[1]), order=1, grid_mode=True, mode='nearest') for k in range(3)], -1)
        s = Scene(b); far_a = pic[..., :3]
        # Outside the subject the full render is the truth.
        s.B = mix(far_a, b, sm(.0, .35, nd.maximum_filter(a, 5))[..., None])
        s.DB[:] = .15 + .5 * sm(.4, 1, V)
        s.front(far_a, a, d)
    else:
        s = Scene(bg)
        c = pic[..., :3]
        s.front(c, a if wall else np.minimum(a, pic[..., 3] + .02) if pic[..., 3].min() < .5 else a, d)
    if glow:
        l = np.clip(s.picture() - thr, 0, 1) / (1 - thr)
        g = np.clip(blur(l, glow_r) + .5 * blur(l, glow_r * 3), 0, 1) * glow
        s.add(g); s.shine(g)
    return s


hsv = lambda h, s_, v: np.array(colorsys.hsv_to_rgb(h % 1, s_, v), np.float32)


# ----------------------------------------------------------------

@scene('Gold Rush', c1=-1, c2=-12432, font='anton', size=.94, stretch=1.45, y=.235, fx=1)
def gold():
    bg = ramp(V, (0, '#120a06'), (.5, '#4a260c'), (1, '#0a0503')) + (halo(600, 1150, 560, 2) * .35)[..., None] * hexc('#c9731f')

    def build():
        studio(power=.9, bands=[(0, '#2a1206'), (.20, '#8a4a18'), (.38, '#2a1408'), (.50, '#ffe8c0'), (.58, '#a86a2a'), (.72, '#2a1408'), (.84, '#fff6e0'), (1, '#c98a3a')])
        lamp(-6, -7, 7, 4, 700, '#fff4e0'); lamp(7, -5, 1, 2, 420, '#ffb45a', sy=9); lamp(-7, 2, -2, 1.2, 380, '#ffe2b0', sy=10); lamp(0, -9, -8, 5, 100, '#ffd8a0')
        r = np.random.default_rng(12)
        ms = [mat('#ffb63c', .07, 1.), mat('#ffb63c', .32, 1.), mat('#ffcf7a', .12, 1.), mat('#0d0a0a', .08, coat=1.), mat('#e07a4a', .16, 1.)]
        o, sp = [], [(-.25, .2, -.35, 1.72, 0), (1.62, -.3, 1.15, .52, 1), (-1.82, -.2, 1.45, .40, 3), (1.92, .5, 2.55, .22, 0), (-1.05, .3, 2.45, .17, 2)]
        # Drop in ball after ball, each one as large as its place allows.
        tries = 0
        while len(sp) < 120 and tries < 60000:
            tries += 1
            x, y, z = r.uniform(-2.9, 2.9), r.uniform(-1.4, 1.6), r.uniform(-5.6, 1.0)
            if z > -1.7 + .55 * abs(x) ** 1.3 - .2: continue
            q = min(np.sqrt((x - a) ** 2 + (y - b_) ** 2 + (z - c) ** 2) - e for a, b_, c, e, _ in sp)
            if q > .12: sp.append((x, y, z, min(q * .995, [.95, .6, .42, .3][int(r.random() * 3.99)]), int(r.choice(5, p=[.42, .20, .16, .14, .08]))))
        for x, y, z, q, k in sp: o.append(ball(x, y, z, q, ms[k], 6 if q > .8 else 5 if q > .3 else 4))
        return o, []
    return assemble('gold', build, bg, glow=.3)


@scene('Glass Orbs', c1=-1, c2=-1, font='outfit', weight=800, size=.94, stretch=1.5, y=.245, fx=1, material=1, glass=.15)
def orbs():
    bg = ramp(np.clip(V * .8 + U * .35 - .08 + (fbm(1.3, 5, 2) - .5) * .35, 0, 1), (0, '#1b2cff'), (.28, '#7a3cff'), (.52, '#ff4fa8'), (.75, '#ff9a5a'), (1, '#ffe08a'))
    bg = bg * (.92 + .16 * disc(860, 1560, 420, 500))[..., None]

    def build():
        studio(world='#b9a6ff', power=.5, view='Standard')
        backdrop(bg)
        lamp(-6, -6, 8, 3, 420); lamp(7, -4, 2, 1.0, 200, '#fff0e0', sy=8)
        bpy.context.scene.cycles.samples = SPP + 30
        g = mat('#ffffff', .0, 0., trans=1., ior=1.42, film=380., film_ior=1.35)
        f = mat('#ffd9f0', .16, 0., trans=1., ior=1.35)
        o = [ball(-.35, 0, -.05, 1.85, g, 6), ball(1.35, -1.2, -2.35, 1.05, f, 6), ball(-1.45, -.9, -2.75, .82, g, 6), ball(1.72, .5, 1.75, .55, g, 6), ball(.35, -1.6, -3.95, .66, g, 6), ball(-1.95, .2, 1.95, .30, g, 5), ball(1.95, -.4, -4.2, .42, f, 5), ball(-.55, -1.3, -3.2, .22, g, 5), ball(.95, .3, 2.55, .17, g, 5), ball(-1.8, -.5, -4.45, .36, g, 5)]
        return o, []
    return assemble('orbs', build, bg, near=-2.6, far=2., glow=.3, wall=True)


@scene('Chrome Knot', c1=-1, c2=-2706689, font='unbounded', weight=800, size=.92, stretch=1.8, y=.235, fx=1)
def knot():
    bg = ramp(np.clip(V + (fbm(1.2, 9, 2) - .5) * .4, 0, 1), (0, '#26204d'), (.4, '#5a4fc4'), (.7, '#c79bff'), (1, '#ffd2e8'))

    def build():
        studio(view='AgX', power=.95, bands=[(0, '#ff9ad0'), (.16, '#7a5cff'), (.28, '#1a1450'), (.42, '#5ad0ff'), (.50, '#ffffff'), (.58, '#8a6aff'), (.70, '#241a66'), (.82, '#ffe6ff'), (.92, '#ffb0e8'), (1, '#6a5fd0')])
        lamp(-6, -6, 7, 3, 400, '#ffffff'); lamp(7, -4, 0, 1.6, 400, '#ffb0e0', sy=11); lamp(-7, 0, -3, 1.6, 600, '#6fd0ff', sy=9); lamp(0, 4, 8, 6, 500, '#b08aff'); lamp(0, -8, -8, 6, 260, '#ffcf9a')
        t = np.linspace(0, 2 * np.pi, 900, endpoint=False)
        p, q = 2, 3
        R = 1.45 + .62 * np.cos(q * t)
        P_ = np.stack([R * np.cos(p * t) * 1.0, 1.15 * np.sin(q * t), R * np.sin(p * t) * 1.28 - .75], -1)
        m = mat('#e9ecff', .06, 1., film=420., film_ior=1.6)
        return [tube(P_, .36, m, True, 48)], []
    return assemble('knot', build, bg, near=-1.4, far=1.4, glow=.3)


@scene('Amethyst', c1=-1, c2=-3696385, font='shoulders', weight=900, size=.94, stretch=1.6, y=.25, fx=1)
def amethyst():
    bg = ramp(V, (0, '#0b0618'), (.5, '#2a1050'), (1, '#0a0414')) + (halo(600, 1350, 520, 2) * .55)[..., None] * hexc('#7a35d8')

    def build():
        studio(view='AgX', world='#1a0c33', power=.8, look_from=(0, 6))
        lamp(-6, -6, 8, 4, 900, '#f0e0ff'); lamp(7, -3, 2, 1.5, 700, '#ff8ae0', sy=9); lamp(-7, 2, -2, 1.5, 600, '#6a9cff', sy=9); lamp(0, 4, -3, 5, 900, '#a04fff')
        r = np.random.default_rng(14)
        ms = [mat(c, .06, 0., trans=.72, ior=1.54, glow=g, glow_col='#7a2fe0', coat=.6) for c, g in (('#b27aff', .10), ('#8a4fe8', .08), ('#e0b0ff', .06), ('#6a35d0', .14))]
        o = []

        def spike(x, y, z, L, w, ax, m):
            n = 6; a = np.linspace(0, 2 * np.pi, n, endpoint=False) + r.random()
            k = w * (1 + .22 * r.normal(size=n)).clip(.7, 1.35)
            v = [(np.cos(t) * q * .78, np.sin(t) * q * .78, 0) for t, q in zip(a, k)] + [(np.cos(t) * q, np.sin(t) * q, L * (.70 + .10 * r.random())) for t, q in zip(a, k)] + [(w * .2 * r.normal(), w * .2 * r.normal(), L)]
            f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
            q = mesh(v, f, m, False); q.location = (x, y, z)
            q.rotation_euler = Vector(ax).to_track_quat('Z', 'Y').to_euler()
            b = q.modifiers.new('b', 'BEVEL'); b.width = .018; b.segments = 2
            o.append(q)
        for x, y, L, w, tx in ((.05, .2, 6.9, .62, .02), (-.95, .0, 5.2, .50, -.22), (1.02, -.1, 5.5, .52, .20), (-1.75, .3, 4.0, .42, -.36), (1.85, .4, 4.3, .44, .34), (.55, -.9, 3.9, .44, .10), (-.50, -1.0, 3.5, .40, -.12), (-1.35, -1.1, 2.7, .34, -.34), (1.45, -1.2, 2.9, .36, .36), (2.3, -.6, 2.6, .32, .6), (-2.35, -.6, 2.5, .32, -.6)):
            spike(x, y, -4.9, L, w, (tx, -.04, 1), ms[int(r.random() * 3.99)])
        for i in range(46):
            x = r.uniform(-2.7, 2.7); spike(x, -1.4 - r.random() * 1.2, -5.2, .8 + 1.5 * r.random(), .13 + .15 * r.random(), (x * .18 + r.normal(0, .2), -.35 * r.random(), 1), ms[int(r.random() * 3.99)])
        return o, []
    return assemble('amethyst', build, bg, near=-2.6, far=1., glow=.4, thr=.7)


@scene('Sky Island', c1=-1, c2=-9549, font='fredoka', weight=700, size=.92, stretch=1.5, y=.225, fx=1)
def island():
    from land import clouds
    bg = ramp(V, (0, '#3f7fd8'), (.45, '#8fc4f0'), (.8, '#ffdcc0'), (1, '#ffc49a'))
    k, n = clouds(61, 1.7, .5, .50, .76)
    bg = mix(bg, hexc('#ffffff'), (k * .75)[..., None])

    def build():
        studio(world='#a9c9f0', power=.75, look_from=(28, 20))
        s = bpy.data.lights.new('sun', 'SUN'); s.energy = 4.2; s.angle = .04; s.color = lin('#ffe6c0')[:3]
        q = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(q); q.rotation_euler = (math.radians(48), math.radians(8), math.radians(-38))
        r = np.random.default_rng(3); o = []
        grass, dirt, stone, snow = mat('#6fbf4a', .8), mat('#9a6a45', .85), mat('#8a8794', .8), mat('#f6f8ff', .6)
        water = mat('#4fc4e8', .08, 0., coat=1.); fall = mat('#d8f4ff', .3, glow=.55)
        leaf = [mat(c, .7) for c in ('#2f8f4f', '#3fae5a', '#23784a')]; pink = [mat(c, .7) for c in ('#ff9ac0', '#ffb8d2')]; wood = mat('#6a4632', .8)

        def isle(cx, cy, cz, R, seed, depth=1.5):
            rr = np.random.default_rng(seed)
            n, k = 40, 13
            a = np.linspace(0, 2 * np.pi, n, endpoint=False)
            edge = R * (1 + .13 * np.sin(3 * a + seed) + .08 * np.sin(5 * a + 2) + .05 * rr.normal(size=n))
            rows = []
            for t in np.linspace(0, 1, k):
                w = edge * (1 - t) ** .62 * (1 + .10 * rr.normal(size=n) * (t > .02))
                z = -depth * R * t ** 1.15 + .10 * rr.normal(size=n) * (t > .02) * R
                rows.append(np.stack([cx + w * np.cos(a), cy + w * np.sin(a), cz + z], -1))
            o.append(grid(np.array(rows), dirt, False, True, False))
            top = [[cx, cy, cz + .16 * R]] ; f = []
            m_ = 6
            for j in range(1, m_ + 1):
                e = edge * j / m_ * (1.03 if j == m_ else 1)
                for i in range(n): top.append([cx + e[i] * np.cos(a[i]), cy + e[i] * np.sin(a[i]), cz + .16 * R * (1 - (j / m_) ** 3) + (.03 * rr.normal() if j < m_ else -.10 * R)])
            for i in range(n): f.append((0, 1 + i, 1 + (i + 1) % n))
            for j in range(m_ - 1):
                for i in range(n): f.append((1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n))
            o.append(mesh(top, f, grass, False))

        def pine(x, y, z, h):
            o.append(cyl(x, y, z + h * .1, h * .05, h * .24, wood, n=6, smooth=False))
            for i in range(3): o.append(cyl(x, y, z + h * (.34 + .24 * i), h * (.27 - .065 * i), h * .38, leaf[int(r.random() * 2.99)], r2=0, n=7, rot=(0, 0, r.random() * 3), smooth=False))

        def round_(x, y, z, h):
            o.append(cyl(x, y, z + h * .25, h * .05, h * .5, wood, n=6, smooth=False))
            for i in range(4): o.append(ball(x + r.normal(0, h * .13), y + r.normal(0, h * .13), z + h * (.62 + .16 * r.random()), h * (.20 + .08 * r.random()), pink[i % 2], 1, False))

        def rocky(x, y, z, h, w):
            n = 9; a = np.linspace(0, 2 * np.pi, n, endpoint=False); lv = [(0, 1), (.30, .74), (.58, .45), (.80, .22)]
            v = [(x + np.cos(t) * w * s_ * (1 + .18 * r.normal()), y + np.sin(t) * w * s_ * (1 + .18 * r.normal()), z + h * (q + .05 * r.normal() * (q > 0))) for q, s_ in lv for t in a] + [(x, y, z + h)]
            f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
            q = mesh(v, f, stone, False); q.data.materials.append(snow)
            for p in q.data.polygons:
                if p.center.z > z + h * .60: p.material_index = 1
            o.append(q)
        isle(0, 0, -1.55, 2.0, 5)
        rocky(-.30, .75, -1.35, 3.6, 1.12); rocky(.85, .85, -1.35, 2.2, .80); rocky(-1.15, .55, -1.38, 1.6, .60)
        for x, y, h in ((1.45, -.1, .95), (1.15, -.55, .72), (1.62, .45, .80), (-1.45, -.35, .85), (-1.20, -.85, .66), (-1.68, .10, .72), (.75, .10, .60)): pine(x, y, -1.36, h)
        round_(-.55, -1.05, -1.36, .95); round_(.95, -1.05, -1.38, .72)
        # A pond that spills over the edge.
        a = np.linspace(0, 2 * np.pi, 30, endpoint=False)
        o.append(mesh([(.18 + .46 * np.cos(t), -.75 + .34 * np.sin(t), -1.205 + 0) for t in a], [tuple(range(30))], water, False))
        w = np.linspace(-.11, .11, 5); t = np.linspace(0, 1, 26)
        path = [(.22, -1.0 - .95 * min(1, q * 5), -1.20 - .10 * min(1, q * 5) - 4.2 * max(0, q - .18) ** 1.4) for q in t]
        o.append(grid(np.array([[(x + u_ * (1 + .8 * i / 26), y - .04 * np.cos(u_ * 9), z) for u_ in w] for i, (x, y, z) in enumerate(path)]), fall))
        # A small house.
        wall_, roof = mat('#fff0dc', .7), mat('#e0584a', .6)
        o.append(box(.52, -.18, -1.02, .40, .36, .42, wall_, .01)); hx, hy, hz_ = .52, -.18, -.81
        o.append(mesh([(hx - .27, hy - .25, hz_), (hx + .27, hy - .25, hz_), (hx + .27, hy + .25, hz_), (hx - .27, hy + .25, hz_), (hx, hy - .25, hz_ + .27), (hx, hy + .25, hz_ + .27)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)], roof, False))
        o.append(box(.52, -.37, -1.08, .11, .03, .24, mat('#7a4a32', .7), .0)); o.append(box(.66, -.365, -.98, .08, .02, .10, mat('#ffd76a', .5, glow=1.5), .0))
        isle(1.75, .4, -3.75, .52, 11, 1.7); pine(1.75, .4, -3.69, .62); isle(-1.75, -.6, -3.95, .66, 21, 1.7); round_(-1.75, -.6, -3.88, .74); isle(1.95, .9, 1.55, .34, 8, 1.8); pine(1.95, .9, 1.58, .46)
        cl = mat('#ffffff', .9, sheen=.4)
        for x, y, z, q in ((-1.85, -1.2, -2.35, .42), (1.7, -1.6, -2.75, .5), (-.4, -1.9, -4.75, .62), (1.95, 1.4, .25, .36)):
            for i in range(6): o.append(ball(x + (i - 2.5) * q * .48, y + r.normal(0, q * .12), z + r.normal(0, q * .10), q * (.62 - .11 * abs(i - 2.5)), cl, 3))
        return o, []
    return assemble('island', build, bg, near=-2.2, far=2.2)


@scene('Pastel Arches', c1=-7459003, c2=-2596785, font='outfit', weight=800, size=.70, stretch=1.7, x=.62, y=.17, fx=1)
def arches():
    def build():
        studio(world='#ffd9d0', power=.55, look_from=(0, 5), dist=26)
        s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.4; s.angle = .015; s.color = lin('#ffe2c4')[:3]
        q = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(q); q.rotation_euler = (math.radians(50), 0, math.radians(-42))
        pink, peach, teal, cream, gold_ = mat('#f2a2a0', .75), mat('#ffc9a8', .75), mat('#4fa9a6', .7), mat('#fff0e0', .75), mat('#ffc04a', .18, 1.)
        back, front = [], []

        def wall(x0, x1, z0, z1, y0, y1, holes, m, to):
            """A wall with round-topped doorways: (middle, half width, height of the straight part, foot)."""
            bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(scale=True, location=False)
            o.data.materials.append(m)
            for cx, w, h, f in holes:
                a = np.linspace(0, np.pi, 40); pr = [(cx + w, f - .01)] + [(cx + w * np.cos(t), f + h + w * np.sin(t)) for t in a] + [(cx - w, f - .01)]
                n = len(pr); v = [(x, y0 - .5, z) for x, z in pr] + [(x, y1 + .5, z) for x, z in pr]
                c = mesh(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m, False)
                b = o.modifiers.new('h', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; c.hide_render = True; c.hide_viewport = True
            to.append(o); return o
        g = mesh([(-30, -8, -4.2), (30, -8, -4.2), (30, 60, -4.2), (-30, 60, -4.2)], [(0, 1, 2, 3)], peach, False); back.append(g)
        sky = mesh([(-60, 58, -10), (60, 58, -10), (60, 58, 40), (-60, 58, 40)], [(0, 1, 2, 3)], mat('#000000', 1., glow=.95, glow_col='#f7a9a8'), False); back.append(sky)
        t, bs, new = nodes(sky.data.materials[0]); c = new('TexCoord'); x = new('SeparateXYZ'); rp = ramp_node(new, [(0, '#ffd9b8'), (.42, '#ffb6a8'), (1, '#8fb8d8')])
        t.links.new(c.outputs['Generated'], x.inputs[0]); t.links.new(x.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bs.inputs['Emission Color'])
        back.append(ball(1.2, 40, 6.4, 3.3, mat('#fff3d8', .5, glow=1.1, glow_col='#ffeccc'), 6))
        wall(-3.4, .35, -4.2, 2.35, .4, 1.5, [(-1.45, .88, 3.1, -4.2)], pink, front)
        wall(.35, 3.6, -4.2, .35, 1.2, 2.2, [(1.55, .62, 1.55, -4.2)], teal, front)
        front.append(box(-1.5, .95, 2.45, 3.9, 1.4, .2, cream, .03)); front.append(box(1.95, 1.7, .43, 3.3, 1.25, .16, cream, .03))
        for i in range(11): front.append(box(1.35 + .0, -1.6 + i * .25, -4.1 + i * .22 / 2, 1.5, .25, .2 + i * .22, cream, .012))
        front.append(cyl(-1.45, -.85, -3.95, .78, .5, cream, bevel=.03)); front.append(ball(-1.45, -.85, -3.02, .68, gold_, 6))
        front.append(cyl(-.10, -1.7, -3.65, .24, 1.1, teal, bevel=.02)); front.append(ball(-.10, -1.7, -2.86, .25, mat('#f2787a', .35, coat=.6), 5))
        front.append(ball(.35 + 1.35, 1.6, .98, .46, mat('#ffffff', .2, coat=.8), 6)); front.append(torus(.62, .085, gold_, (-2.1, .9, 3.18), (math.radians(90), 0, 0)))
        return front, back
    return assemble('arches', build, near=-2.5, far=2.5)


@scene('Dahlia', c1=-1, c2=-18230, font='playfair', weight=900, size=.94, stretch=1.9, y=.275, fx=5)
def dahlia():
    bg = ramp(V, (0, '#1c0a24'), (.5, '#4a1238'), (1, '#14060f')) + (halo(600, 1400, 620, 2) * .35)[..., None] * hexc('#ff5a7a')

    def build():
        studio(world='#5a2a4a', power=.8)
        lamp(-5, -9, 7, 3, 1500, '#fff0e8'); lamp(6, -5, -2, 2, 420, '#ffb08a', sy=8); lamp(-6, -2, -5, 3, 300, '#d07aff'); lamp(0, -13, 0, 4, 420)
        o = []; n = 330; ga = math.pi * (3 - math.sqrt(5))
        u, v = np.linspace(0, 1, 20), np.linspace(-1, 1, 11)
        stops = [(0, '#fff0c0'), (.12, '#ffc46a'), (.35, '#ff7a5a'), (.65, '#f0386a'), (1, '#8a1a6a')]
        ms = []
        for k in range(12):
            c = ramp(np.array([k / 11]), *stops)[0]; m = mat(c, .42, 0., sss=.25, sss_r=(.4, .12, .08), sheen=.25, coat=.12); ms.append(m)
        for i in range(n):
            t = i / n; a = i * ga; R = .10 + 1.05 * math.sqrt(t)
            L = .30 + 1.70 * t ** .80; w = .10 + .30 * t ** .65
            open_ = math.radians(8 + 80 * t ** .72)
            U_, V_ = np.meshgrid(u, v, indexing='ij')
            wid = w * np.sin(np.pi * np.clip(U_ ** 1.25 * .93 + .07, 0, 1)) ** .75
            x = V_ * wid; cup = (.62 - .30 * t) * wid * (1 - V_ ** 2) ** 1 * -1
            y = U_ * L; bend = .30 * L * U_ ** 2 * (1 - .4 * t)
            # Along the petal, out from the middle; the cup faces the eye.
            ro = R * .55 + y * math.sin(open_); fz = -(y * math.cos(open_)) - bend * .55 + cup * -1 * .7
            P_ = np.stack([ro * math.cos(a) - x * math.sin(a), fz + .85 * (1 - t) * -1 + .9 * t, ro * math.sin(a) + x * math.cos(a)], -1)
            q = grid(P_, ms[min(11, int(t * 12))]); q.location = (0, 0, -.95); o.append(q)
        return o, []
    return assemble('dahlia', build, bg, near=-2.6, far=1.)


@scene('Neon Halo', c1=-1, c2=-8519681, font='orbitron', weight=800, size=.94, stretch=1.9, y=.235, fx=1)
def halos():
    def build():
        studio(view='AgX', world='#05060f', power=.4, look_from=(0, 7), dist=24)
        r = []
        cols = [('#ff2f9a', 3.4), ('#7a3cff', 4.2), ('#22d8ff', 3.4), ('#ff8a2a', 3.2)]
        for i, (R, c, y) in enumerate(((1.95, 0, .9), (1.52, 1, .35), (1.10, 2, -.2), (.70, 3, -.75))):
            r.append(torus(R, .055, mat('#000000', .5, glow=cols[c][1] * 2.2, glow_col=cols[c][0]), (0, y, -.05), (math.radians(90), 0, 0)))
            r.append(torus(R + .13, .035, mat('#c9d0e8', .12, 1.), (0, y + .02, -.05), (math.radians(90), 0, 0)))
        r.append(ball(0, -.9, -.05, .40, mat('#e8ecff', .04, 1.), 6))
        fl = mat('#0b0d18', .16, 0., coat=1., coat_rough=.05, spec=.8)
        t, bs, new = nodes(fl); nz = new('TexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 6; bp = new('Bump'); bp.inputs['Strength'].default_value = .06
        rp = ramp_node(new, [(.35, '#161616'), (.7, '#5a5a5a')]); t.links.new(nz.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], bs.inputs['Roughness']); t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], bs.inputs['Normal'])
        g = mesh([(-30, -14, -2.75), (30, -14, -2.75), (30, 30, -2.75), (-30, 30, -2.75)], [(0, 1, 2, 3)], fl, False)
        w = mesh([(-30, 12, -3), (30, 12, -3), (30, 12, 20), (-30, 12, 20)], [(0, 1, 2, 3)], mat('#12132a', .7), False)
        pr = [box(x, 6 + abs(x) * .3, 1, .5, .5, 9, mat('#0e1024', .35), .04) for x in (-5.2, -3.6, 3.6, 5.2)]
        lamp(0, 8, 9, 6, 160, '#4a3cff', (0, 0, 0))
        return r, [g, w] + pr
    return assemble('halos', build, near=-1.4, far=1.4, glow=.9, glow_r=30, thr=.62)


@scene('Marble & Gold', c1=-14079703, c2=-7704777, font='bodoni', weight=800, size=.94, stretch=1.8, y=.255, fx=1)
def marble():
    def build():
        studio(world='#f4ece2', power=.75, look_from=(0, 5), dist=26)
        lamp(-8, -7, 9, 6, 1700, '#fff4e4'); lamp(8, -3, 3, 3, 260, '#ffe0c0', sy=8)
        m = mat('#ffffff', .12, coat=.7); t, bs, new = nodes(m)
        tc = new('TexCoord'); n1 = new('TexNoise'); n1.inputs['Scale'].default_value = 1.1; n1.inputs['Detail'].default_value = 9; n1.inputs['Distortion'].default_value = 1.8
        n2 = new('TexNoise'); n2.inputs['Scale'].default_value = 2.3; n2.inputs['Detail'].default_value = 10; n2.inputs['Distortion'].default_value = 2.6
        r1 = ramp_node(new, [(0, '#fbf8f4'), (.46, '#f1ece6'), (.495, '#6d6a70'), (.52, '#efe9e2'), (1, '#ffffff')]); r2 = ramp_node(new, [(.485, '#000000'), (.5, '#ffffff'), (.512, '#000000')])
        mx = new('MixRGB'); mx.inputs[2].default_value = lin('#c9963c')
        t.links.new(tc.outputs['Object'], n1.inputs[0]); t.links.new(tc.outputs['Object'], n2.inputs[0]); t.links.new(n1.outputs[0], r1.inputs[0]); t.links.new(n2.outputs[0], r2.inputs[0])
        t.links.new(r2.outputs[0], mx.inputs[0]); t.links.new(r1.outputs[0], mx.inputs[1]); t.links.new(mx.outputs[0], bs.inputs['Base Color']); t.links.new(r2.outputs[0], bs.inputs['Metallic'])
        g, blk = mat('#ffbf55', .13, 1.), mat('#1b1b20', .16, coat=.8)
        f = [ball(-.15, .3, -.35, 1.75, m, 6), torus(2.12, .06, g, (-.15, .3, -.35), (math.radians(68), math.radians(18), 0)), torus(2.32, .03, g, (-.15, .3, -.35), (math.radians(112), math.radians(-24), 0)),
             cyl(-.15, .3, -2.75, 1.25, 1.3, blk, bevel=.04, n=96), cyl(-.15, .3, -2.06, 1.32, .10, g, bevel=.02, n=96), cyl(0, .3, -4.0, 2.1, 1.25, m, bevel=.05, n=128),
             ball(1.35, -1.5, -3.02, .40, g, 6), ball(-1.55, -1.3, -3.08, .32, blk, 6), ball(.62, -1.75, -3.18, .20, m, 5), ball(1.95, .2, 1.75, .26, g, 5), ball(-2.0, .4, 1.45, .17, blk, 5)]
        w = mat('#e9d9c8', .8)
        b = [mesh([(-30, -10, -4.62), (30, -10, -4.62), (30, 9, -4.62), (-30, 9, -4.62)], [(0, 1, 2, 3)], w, False)]
        a = np.linspace(-np.pi / 2, 0, 24); P_ = np.array([[(x, 9 + 3 * np.cos(t), -1.62 + 3 * np.sin(t)) for x in (-30, 30)] for t in a] + [[(-30, 12, 25), (30, 12, 25)]]); b.append(grid(P_, w))
        return f, b
    return assemble('marble', build, near=-1.8, far=2.2)


@scene('Asteroid Belt', cat='Space', c1=-1, c2=-15253, font='bebas', size=.96, stretch=1.55, y=.245, fx=4)
def rocks():
    from land import stars as _  # noqa: F401
    bg = nebula(23, [(0, '#0a1440'), (.42, '#234aa8'), (.58, '#c0508a'), (.75, '#ffb06a'), (1, '#fff0d0')], 1.2, 1.5, .75) * 1.05 + hexc('#04050e')
    bg = bg + (halo(950, 420, 210, 2.1) * .8)[..., None] * hexc('#ffd9a8') + stars(1500, 5)

    def build():
        studio(view='AgX', world='#101a3a', power=.5)
        s = bpy.data.lights.new('sun', 'SUN'); s.energy = 6.5; s.angle = .01; s.color = lin('#ffdcb0')[:3]
        q = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(q); q.rotation_euler = Vector((-.62, .12, -.75)).to_track_quat('-Z', 'Y').to_euler()
        lamp(-8, -3, -4, 5, 420, '#4a7aff')
        m = mat('#8d7a6c', .92); t, bs, new = nodes(m); tc = new('TexCoord'); n = new('TexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 12; n.inputs['Roughness'].default_value = .68
        rp = ramp_node(new, [(.3, '#3f3733'), (.55, '#8d7a6c'), (.8, '#d0b89c')]); bp = new('Bump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .12
        t.links.new(tc.outputs['Object'], n.inputs[0]); t.links.new(n.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], bs.inputs['Base Color']); t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], bs.inputs['Normal'])
        o, r = [], np.random.default_rng(8)
        from mathutils import noise as mn

        def rock_(x, y, z, R, sub, seed):
            b = ball(0, 0, 0, 1, m, sub); rr = np.random.default_rng(seed)
            k = np.empty(len(b.data.vertices) * 3, np.float32); b.data.vertices.foreach_get('co', k); k = k.reshape(-1, 3)
            off = Vector(rr.random(3) * 50); disp = np.array([1 + .42 * mn.noise(Vector(p) * 1.1 + off) + .20 * mn.noise(Vector(p) * 2.4 + off) + .09 * mn.noise(Vector(p) * 5.5 + off) for p in k])
            for i in range(int(7 + 12 * (sub > 5))):
                c = rr.normal(size=3); c /= np.linalg.norm(c); q = .13 + .34 * rr.random() ** 1.6
                d = np.arccos(np.clip(k @ c, -1, 1)) / q
                disp += np.where(d < 1, (d ** 2 - 1) * q * .30, 0) + np.exp(-((d - 1.05) / .16) ** 2) * q * .07
            k = k * disp[:, None] * (np.array([1.15, .95, .85]) * (1 + .15 * rr.normal(size=3)))
            b.data.vertices.foreach_set('co', k.astype(np.float32).reshape(-1)); b.data.update(); b.scale = (R,) * 3; b.location = (x, y, z); b.rotation_euler = rr.random(3) * 6; o.append(b)
        rock_(-.35, 0, -.35, 1.95, 7, 4); rock_(1.65, -1.3, -3.2, 1.05, 6, 9); rock_(-1.75, -1.0, -3.75, .80, 6, 12); rock_(2.0, .8, 1.0, .42, 5, 15); rock_(-2.05, .6, 1.95, .30, 5, 18); rock_(.35, -1.8, -4.7, .55, 6, 22)
        for i in range(44):
            u = r.random(); rock_(r.uniform(-2.7, 2.7), r.uniform(-2, 3), -1.9 - 1.0 * r.normal() - 1.1 * u, .04 + .16 * r.random() ** 2.4, 3, 100 + i)
        return o, []
    return assemble('rocks', build, bg, near=-2.6, far=2.)


@scene('Cube Field', c1=-1, c2=-15253, font='unbounded', weight=900, size=.92, stretch=1.7, y=.235, fx=1)
def cubes():
    bg = ramp(V / .6, (0, '#0c1a3a'), (.6, '#1d4a7a'), (1, '#2f8fa8'))

    def build():
        s = studio(world='#2a4a7a', power=.5, look_from=(45, 33), dist=60)
        s.camera.data.type = 'ORTHO'; s.camera.data.ortho_scale = 10; s.camera.data.sensor_fit = 'VERTICAL'
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.0; l.angle = .05; l.color = lin('#fff0dc')[:3]
        q = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(q); q.rotation_euler = (math.radians(42), math.radians(6), math.radians(20))
        r = np.random.default_rng(5); o = []
        ms = [mat(c, .28, coat=.5) for c in ('#0e2a5a', '#14508a', '#1c86a8', '#3fc4b8', '#ffd27a', '#ff8a5a', '#f0486a')]
        lit = [mat('#000000', .5, glow=5., glow_col=c) for c in ('#ffb84a', '#ff5a7a', '#5af0ff')]
        n = .52
        for i in range(-13, 14):
            for j in range(-16, 13):
                x, y = i * n, j * n
                sx = (x + y) / math.sqrt(2) ; dep = (-x + y) / math.sqrt(2)   # across and away on the screen
                if abs(sx) > 3.4 or dep > 4.6 or dep < -11: continue
                ridge = 4.7 * math.exp(-((sx + .1) / 1.05) ** 2 - ((dep - 1.6) / 1.5) ** 2) + 1.9 * math.exp(-((sx - 1.9) / .7) ** 2 - ((dep - .2) / 1.2) ** 2) + 1.5 * math.exp(-((sx + 2.0) / .6) ** 2 - ((dep + .4) / 1.1) ** 2)
                h = .5 + ridge * (.72 + .5 * r.random()) + .55 * r.random() ** 2
                k = min(6, int(1.1 * h + 1.3 * r.random()))
                b = box(x, y, -4.2 + h / 2, n * .95, n * .95, h, ms[k], .028); o.append(b)
                if r.random() < .06: o.append(box(x, y, -4.2 + h + .02, n * .62, n * .62, .05, lit[int(r.random() * 2.99)], .01))
        return o, []
    return assemble('cubes', build, bg, near=-7., far=4., glow=.5, thr=.75)


@scene('Silk Ribbon', c1=-1, c2=-14910, font='outfit', weight=900, size=.92, stretch=1.45, y=.225, fx=1)
def ribbon():
    bg = ramp(np.clip(V * .9 + U * .2 - .05, 0, 1), (0, '#fbb8c8'), (.5, '#f58aa8'), (1, '#c24a86'))

    def build():
        studio(world='#ffc4d4', power=.7)
        lamp(-6, -7, 7, 4, 900, '#fff4f0'); lamp(7, -4, -1, 1.6, 560, '#ffd0a0', sy=10); lamp(-6, 3, -5, 3, 420, '#a06aff')
        t = np.linspace(0, 1, 420); o = []
        for k, (ph, w, c, y0) in enumerate(((0., .78, '#ff4f7e', 0.), (2.2, .60, '#ffb04a', .7), (4.1, .52, '#7a4fe0', -.55))):
            a = t * (3.5 + .3 * k) * np.pi + ph
            P_ = np.stack([(1.25 + .25 * np.sin(t * 7 + ph)) * np.sin(a), y0 + .75 * np.cos(a), 1.95 - .25 * k - 8.6 * t + .25 * np.sin(a * 2)], -1)
            T = np.gradient(P_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
            side = np.stack([.35 * np.cos(a * .8 + 1), .55 * np.sin(a * .7), np.ones_like(a)], -1); side -= T * (side * T).sum(1, keepdims=True); side /= np.linalg.norm(side, axis=1, keepdims=True)
            nrm = np.cross(T, side); u = np.linspace(-1, 1, 40)
            wd = w * np.clip(np.minimum(t * 14, 1), .02, 1) ** .5
            G = P_[:, None] + side[:, None] * (u[None, :, None] * wd[:, None, None]) + nrm[:, None] * ((.10 * np.sin(u[None] * 5 + a[:, None] * 2) + .05 * np.sin(u[None] * 13 + t[:, None] * 60))[..., None] * w)
            q = grid(G, mat(c, .30, .12, sheen=.7, sheen_col='#ffe8f0', coat=.35, coat_rough=.2, aniso=.6))
            s = q.modifiers.new('s', 'SOLIDIFY'); s.thickness = .018; o.append(q)
        for x, y, z, q, c in ((1.75, -.8, 1.35, .20, '#ffd27a'), (-1.85, -.4, .55, .15, '#ffffff'), (1.9, -.9, -2.2, .26, '#ffffff'), (-1.7, -1.1, -3.1, .22, '#ffd27a'), (-1.35, .2, 2.05, .11, '#ff4f7e'), (.9, -1.4, -4.2, .15, '#7a4fe0')): o.append(ball(x, y, z, q, mat(c, .15, coat=1.), 5))
        return o, []
    return assemble('ribbon', build, bg, near=-1.6, far=1.6)


@scene('Candy Pop', c1=-1, c2=-8531, font='bungee', size=.90, stretch=1.45, y=.225, fx=1)
def candy():
    bg = ramp(V, (0, '#39c4d8'), (.55, '#8fe8dc'), (1, '#ffe9a8'))
    bg = mix(bg, hexc('#ffffff'), (.10 * ((((X + Y) / 150) % 1) < .5))[..., None])

    def build():
        studio(world='#d8f8ff', power=.7)
        lamp(-6, -7, 8, 4, 850); lamp(7, -5, 0, 2, 360, '#fff0d0', sy=8); lamp(0, -5, -8, 5, 220, '#ffd0f0')
        r = np.random.default_rng(6); o = []
        cols = ['#ff4f7e', '#ffc83a', '#7a5cff', '#ff8a3c', '#3fd08a', '#ffffff', '#ff9ad0']
        ms = [mat(c, .12, coat=1., sss=.08) for c in cols]; choc = mat('#6a3a22', .3, coat=.7)

        def donut(x, y, z, R, k, rot):
            a = torus(R, R * .42, mat('#e8b070', .55), (x, y, z), rot); o.append(a)
            n, q = 160, 40
            t, p = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-.06, np.pi + .06, q)
            drip = 1 + .10 * np.sin(5 * t + 1) + .07 * np.sin(9 * t)
            G = np.array([[((R + R * .455 * np.cos(v_ * 1)) * np.cos(u_), (R + R * .455 * np.cos(v_ * 1)) * np.sin(u_), R * .455 * np.sin(v_) * (1 if np.sin(v_) > 0 else d_)) for v_ in np.pi / 2 + (p - np.pi / 2) * d_] for u_, d_ in zip(t, drip)])
            g = grid(G, ms[k], True); g.location = (x, y, z); g.rotation_euler = rot; o.append(g)
            M = Matrix.Translation((x, y, z)) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4()
            for i in range(int(70)):
                u_, v_ = r.random() * 6.283, np.pi * (.18 + .64 * r.random())
                p0 = Vector(((R + R * .47 * math.cos(v_)) * math.cos(u_), (R + R * .47 * math.cos(v_)) * math.sin(u_), R * .47 * math.sin(v_)))
                w = M @ p0; nrm = (M.to_3x3() @ Vector((math.cos(v_) * math.cos(u_), math.cos(v_) * math.sin(u_), math.sin(v_))))
                d_ = nrm.cross(Vector(r.normal(size=3))).normalized(); L = R * .055
                P_ = [w - d_ * L + d_ * L * 2 * e for e in np.linspace(0, 1, 5)]
                o.append(tube(P_, R * .022, ms[int(r.random() * 6.99)], n=8)); 
        donut(-.35, .2, .0, 1.35, 0, (math.radians(72), math.radians(16), 0)); donut(1.35, -1.0, -2.65, .82, 2, (math.radians(62), math.radians(-24), 0)); donut(-1.45, -.9, -3.35, .72, 1, (math.radians(58), math.radians(30), 0))

        def lolly(x, y, z, R, c0, c1, lean):
            n, q = 420, 14; t = np.linspace(0, 5.2 * 2 * np.pi, n); rad = .03 + R * t / t[-1]
            for ph, m in ((0, ms[c0]), (np.pi, ms[c1])): 
                P_ = np.stack([rad * np.cos(t + ph), np.zeros(n), rad * np.sin(t + ph)], -1); k = tube(P_, R * .052, m, n=16); k.scale = (1, 1.6, 1); k.location = (x, y, z); k.rotation_euler = (0, lean, 0); o.append(k)
            o.append(cyl(x - math.sin(-lean) * -R * 2.1 * 0 + math.sin(lean) * -R * 2.0, y, z - math.cos(lean) * R * 2.0, R * .07, R * 2.2, ms[5], rot=(0, lean, 0), n=24))
        lolly(1.42, .4, .95, .82, 0, 5, .30); lolly(-1.75, .6, -1.35, .62, 3, 5, -.30)
        for i in range(34):
            x, z = r.uniform(-2.4, 2.4), r.uniform(-4.9, -1.6) - .2
            o.append(ball(x, r.uniform(-.2, 2.0), z, .12 + .20 * r.random(), ms[int(r.random() * 6.99)], 4))
        for x, y, z, q, k in ((-1.8, -.4, 1.9, .20, 1), (.55, -.6, 2.15, .15, 2), (2.05, -.7, -.65, .24, 4), (-2.0, -.6, .35, .15, 6), (.15, -1.6, -4.35, .36, 0), (.2, -1.5, -2.15, .17, 3)): o.append(ball(x, y, z, q, ms[k], 5))
        return o, []
    return assemble('candy', build, bg, near=-2.2, far=2.)


@scene('Black Halo', c1=-1, c2=-7566196, font='inter', weight=800, size=.92, stretch=1.5, y=.215, fx=0)
def noir():
    """True black for OLED screens: the pixels round it stay off."""
    bg = np.zeros((H, W, 3), np.float32)

    def build():
        studio(view='AgX', world='#000000', power=0.)
        lamp(-4.4, 4.5, 4.5, 5, 3200, '#ffffff', (0, 0, -.7)); lamp(4.8, 4.0, -3.5, 3, 1800, '#7aa0ff', (0, 0, -.7)); lamp(5, -6, 7, 1.0, 60, '#ffffff', (0, 0, 0), sy=5)
        m = mat('#08080a', .20, coat=1., coat_rough=.03)
        o = [ball(0, 0, -.75, 2.0, m, 7), ball(1.55, -1.5, -3.3, .52, m, 6), ball(-1.75, -.8, -3.75, .30, m, 6), ball(1.95, .4, 1.55, .20, m, 5)]
        o.append(torus(2.45, .018, mat('#dfe6ff', .15, 1.), (0, 0, -.75), (math.radians(76), math.radians(20), 0)))
        return o, []
    return assemble('noir', build, bg, near=-2.2, far=2.2)


noir.finish = dict(grain=0., vignette=0.)


@scene('Paper Cranes', cat='Art', c1=-1, c2=-9549, font='righteous', size=.90, stretch=1.45, y=.23, fx=5)
def cranes():
    bg = ramp(np.clip(V + (U - .5) * .25, 0, 1), (0, '#12324f'), (.45, '#2f7a8a'), (.8, '#f2c48f'), (1, '#f7a07a'))
    bg = mix(bg, hexc('#fff0d0'), (disc(640, 1150, 330, 3) * .92)[..., None])

    def build():
        studio(world='#cfe0e8', power=.65)
        s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.4; s.angle = .05; s.color = lin('#fff0d8')[:3]
        q = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(q); q.rotation_euler = (math.radians(38), math.radians(-16), math.radians(-30)); lamp(6, -6, -4, 4, 200, '#ffb090')
        ms = {}
        def paper_(c):
            if c in ms: return ms[c]
            m = mat(c, .72, sheen=.1); t, bs, new = nodes(m); n = new('TexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 5; b = new('Bump'); b.inputs['Strength'].default_value = .12; b.inputs['Distance'].default_value = .02
            t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], bs.inputs['Normal']); ms[c] = m; return m
        o = []

        def crane(x, y, z, k, rot, c, flap=.55):
            v = [(0, 0, -.42), (.52, 0, .02), (-.52, 0, .02), (0, .30, .06), (0, -.30, .06), (0, 0, .34),            # body: keel, front, back, sides, hump
                 (1.02, 0, .92), (1.38, 0, .70), (.60, .05, .10), (.60, -.05, .10),                                      # neck, beak
                 (-1.40, 0, .98), (-.60, .06, .08), (-.60, -.06, .08),                                                    # tail
                 (.12, 1.75, .30 + 1.35 * flap), (-.42, 1.00, .22 + .62 * flap), (.40, .16, .04), (-.44, .16, .06),       # one wing
                 (.12, -1.75, .30 + 1.35 * flap), (-.42, -1.00, .22 + .62 * flap), (.40, -.16, .04), (-.44, -.16, .06)]
            f = [(0, 1, 3), (0, 3, 2), (0, 4, 1), (0, 2, 4), (5, 3, 1), (5, 2, 3), (5, 1, 4), (5, 4, 2), (1, 6, 8), (1, 9, 6), (8, 6, 3), (4, 6, 9), (6, 7, 8), (6, 9, 7), (2, 11, 10), (2, 10, 12), (11, 3, 10), (12, 10, 4), (15, 13, 14), (15, 14, 16), (3, 15, 16), (19, 18, 17), (19, 20, 18), (4, 20, 19)]
            q = mesh(v, f, paper_(c), False); q.location = (x, y, z); q.scale = (k,) * 3; q.rotation_euler = rot
            s_ = q.modifiers.new('s', 'SOLIDIFY'); s_.thickness = .012; o.append(q)
        R = math.radians
        crane(-.15, 0, .25, 1.42, (R(16), R(-10), R(-52)), '#ff5a4a', .62); crane(1.25, -.8, -2.2, .86, (R(12), R(-16), R(-38)), '#ffc24a', .30); crane(-1.35, -.6, -2.75, .78, (R(20), R(-6), R(-66)), '#f7f2e8', .72)
        crane(.35, -1.2, -4.0, .62, (R(8), R(-14), R(-44)), '#3fa8a0', .15); crane(1.85, .9, 1.55, .40, (R(14), R(-12), R(-50)), '#f7f2e8', .45); crane(-1.75, .8, 2.15, .30, (R(14), R(-12), R(-50)), '#ffc24a', .60); crane(-1.95, .3, -.95, .36, (R(18), R(-8), R(-40)), '#ff9ab0', .2)
        return o, []
    return assemble('cranes', build, bg, near=-2., far=1.8)
