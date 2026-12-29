"""Builds the Bound book node group: a leather-covered book that opens. Imported by build.py."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


# A book seen from its end. Every leaf is the same length and starts on the rounded spine. As the book opens, each half leans over with its cover,
# and its leaves climb out of the middle and bend over. X runs across the pages, Y up the page, and the back cover lies on Z = 0.

def build():
    g, I, S = group('Bound book'); mm = lambda p, n, d, lo, hi, tip='': S(p, n, 'Float', d, lo, hi, 'DISTANCE', tip); part = lambda p, n, d, tip='': S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    S(None, 'Opening', 'Float', 0., 0, math.pi, 'ANGLE', '0 is closed, and 180 degrees lies flat'); part(None, 'Open at', .5, 'Which page. 0 is the front cover and 1 is the back')
    p = I.new_panel('Pages'); mm(p, 'Width', .200, .04, .6, 'Of a page'); mm(p, 'Height', .320, .05, .9, 'Of a page'); mm(p, 'Thickness', .024, .003, .2, 'Of all the pages together'); S(p, 'Leaves', 'Int', 150, 8, 700, tip='How many show at the edges'); part(p, 'Rough edges', .3, 'From neatly trimmed to handmade'); part(p, 'Curl', .3, 'Lifts the corners of the open pages')
    p = I.new_panel('Cover'); mm(p, 'Board', .0032, .001, .012, 'Thickness of the covers'); mm(p, 'Overhang', .0035, 0, .015, 'How far the covers reach past the pages'); part(p, 'Roundness', .5, 'Of the spine'); S(p, 'Raised bands', 'Int', 5, 0, 9, tip='Ridges across the spine'); mm(p, 'Band height', .0018, 0, .006); part(p, 'Pressed lines', .6, 'A border pressed into the covers')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different book for each number'); part(p, 'Edge wear', .4, 'Rubbed edges, corners and bands'); part(p, 'Dirt', .4); part(p, 'Warp', .25, 'Bent covers and wavy pages')
    p = I.new_panel('Materials'); [S(p, n, 'Material') for n in ('Leather', 'Left page', 'Right page', 'Edges', 'Endpapers', 'Thread')]
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, pw, cl, sw, ease, pick, noise, xyz, sep, gauss = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.pw, q.cl, q.sw, q.ease, q.pick, q.noise, q.xyz, q.sep, q.gauss
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); W, H, B, Tb = gi['Width'], gi['Height'], gi['Thickness'], gi['Board']; wear, dirt, warp = gi['Edge wear'], gi['Dirt'], gi['Warp']; SPINE = .0016
    th = mul(gi['Opening'], .5); sn, cs = m('SINE', th), m('COSINE', th); lean = m('TANGENT', mul(th, .5)); far = div(th, math.pi / 2); half = mul(B, .5); sag = mul(B, sw(far, mul(gi['Roundness'], .42), -.09)); joint = mul(Tb, 1.)
    def lay(x, y, z): a = sub(x, half); return xyz(add(mul(a, sn), mul(z, cs)), y, add(mul(a, cs, -1.), mul(z, sn), Tb))   # turns the book so that its back cover lies flat
    round_ = lambda a: m('ROUND', a); floor = lambda a: m('FLOOR', a); root = lambda a: m('SQRT', mx(a, 0.))

    def cube(nx, ny, nz): n = q.N('GeometryNodeMeshCube'); n.inputs[0].default_value = (1., 1., 1.); [q.put(v, n.inputs[i + 1]) for i, v in enumerate((nx, ny, nz))]; return n.outputs[0]
    def facing(geo): c = q.N('GeometryNodeCaptureAttribute', domain='FACE'); c.capture_items.new('VECTOR', 'n'); q.L(geo, c.inputs[0]); q.L(q.normal(), c.inputs['n']); return c.outputs[0], sep(c.outputs['n'])
    def blur(v, n, w): f = q.N('GeometryNodeBlurAttribute', data_type='FLOAT_VECTOR'); q.L(v, next(s for s in f.inputs if s.name == 'Value' and s.enabled)); q.put(n, f.inputs['Iterations']); q.L(w, f.inputs['Weight']); return next(o for o in f.outputs if o.enabled)

    # ---- the cover: one skin over the front board, the spine and the back board
    nS, nB = pick(lvl, 64., 16., 6.), pick(lvl, 150., 56., 4.); reach = add(W, gi['Overhang']); whole = add(nS, mul(nB, 2.)); mid = mul(whole, .5)
    zones = lambda t, a, za, b, zb, full: sw(q.lt(t, a), sw(q.lt(t, b), sub(full, mul(div(sub(1., t), 1. - b), zb)), add(za, mul(div(sub(t, a), b - a), sub(full, add(za, zb))))), mul(t, 1. / a, za))   # packs rows close together where the pressed lines are
    ln = q.N('GeometryNodeMeshLine', mode='OFFSET'); q.L(add(whole, 1.), ln.inputs['Count']); idx = sub(q.index(), mid); si = m('SIGN', idx); ai = ab(idx); hs = mul(nS, .5); u = cl(div(ai, hs)); f = cl(div(sub(ai, hs), nB)); r = zones(f, .36, mn(.0145, mul(reach, .3)), .70, mn(.0105, mul(reach, .25)), reach); spine = q.lt(ai, add(hs, .5))
    along = sub(r, mul(cs, SPINE)); bow = mul(warp, .012, reach, pw(div(r, reach), 2.), .8)
    bx = add(half, mul(cs, Tb, .5), mul(sn, along), mul(cs, bow, -1.)); bz = add(mul(sn, Tb, -.5), mul(cs, along), mul(sn, bow)); sx = mul(u, add(half, mul(cs, Tb, .5))); sz = sub(mul(sag, sub(mul(u, u), 1.)), add(mul(SPINE, .62), mul(sn, Tb, .5, u, u), mul(sn, .0008)))
    path = q.vm('ADD', xyz(mul(si, sw(spine, bx, sx)), 0., sw(spine, bz, sz)), (0., 0., 0.)); soft = blur(path, pick(lvl, 26., 6., 0.), cl(add(gauss(div(r, .010)), mul(-1., q.lt(u, .8))))); line, held = q.hold(ln.outputs[0], p=soft, c=xyz(mul(si, add(mul(u, half, 1.12), r)), 0., 0.))
    def there(what, i): n = q.N('GeometryNodeSampleIndex', data_type='FLOAT_VECTOR', domain='POINT'); q.L(line, n.inputs['Geometry']); q.L(what, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); q.L(cl(i, 0., whole), n.inputs['Index']); return n.outputs[0]
    geo = cube(add(whole, 1.), pick(lvl, 600., 150., 6.), pick(lvl, 7., 4., 2.)); geo, fn = facing(geo); x, y, w = sep(q.here()); i = round_(mul(add(x, .5), whole)); w = mul(w, 2.); tall = add(H, mul(gi['Overhang'], 2.)); ay = mul(ab(y), 2.); y0 = mul(m('SIGN', y), sw(q.lt(ay, .7), sub(mul(tall, .5), mul(sub(1., ay), 1 / .3, mn(.0105, mul(tall, .12)))), mul(ay, 1 / .7, sub(mul(tall, .5), mn(.0105, mul(tall, .12))))))
    at = there(held['p'], i); tang = q.vm('NORMALIZE', q.vm('SUBTRACT', there(held['p'], add(i, 1.)), there(held['p'], sub(i, 1.)))); tx, _, tz = sep(tang); c = sep(there(held['c'], i))[0]; k = sub(i, mid); side = m('SIGN', k); out_ = sub(ab(c), mul(half, 1.12)); r = mx(out_, 0.); on_board = ease(r, .0035, .0085); on_spine = sub(1., ease(out_, -.0005, .0045))
    dx, dy = sub(reach, r), sub(mul(tall, .5), ab(y0)); rim = mn(dx, dy)
    R = add(.0016, mul(wear, .0045)); a, b = mx(sub(R, dx), 0.), mx(sub(R, dy), 0.); pull = sub(1., div(mx(a, b), mx(root(add(mul(a, a), mul(b, b))), 1e-6))); corner = q.gt(mn(a, b), 1e-6); inx, iny = mul(corner, pull, a), mul(corner, pull, b)   # rounds the corners off
    lip = mul(w, w, .32, Tb); y1 = mul(m('SIGN', y0), sub(ab(y0), add(iny, mul(q.lt(dy, 1e-5), lip)))); back = mul(side, add(inx, mul(q.lt(dx, 1e-5), lip)))
    n1 = add(gi['Raised bands'], 1.); v = mul(add(div(y0, tall), .5), n1); near = cl(round_(v), 1., mx(gi['Raised bands'], 1.)); bd = div(mul(ab(sub(v, near)), tall), n1); has = q.gt(gi['Raised bands'], .5); band = mul(has, on_spine, gauss(pw(div(bd, .0021), 2.2))); valley = mul(has, on_spine, gauss(div(sub(bd, .0036), .0007)))
    thick = sw(on_board, mul(SPINE, .5), mul(Tb, .5)); outer = q.lt(w, -.99); inner = q.gt(w, .99); p3 = (c, y0, mul(w, .01)); tool = mul(gi['Pressed lines'], on_board, add(gauss(div(sub(rim, .0050), .00036)), gauss(div(sub(rim, .0073), .00036))), q.gt(r, .0095)); inside_line = add(gauss(div(sub(r, .0098), .00036)), gauss(div(sub(r, .0121), .00036))); tool = mx(tool, mul(gi['Pressed lines'], inside_line, q.gt(dy, .0050))); tool = mx(tool, mul(gi['Pressed lines'], on_spine, add(gauss(div(sub(dy, .0050), .00036)), gauss(div(sub(dy, .0073), .00036)))))
    knock = mul(wear, cl(sub(noise(p3, 34., 2., 7.), .55)), gauss(div(rim, .004)), .0022); bump = add(mul(band, gi['Band height']), mul(noise(p3, 45., 2., 3.), .00013), mul(noise(p3, 9., 2., 5.), warp, .0005, on_board), mul(tool, -.00022), mul(knock, -1.))
    d = add(mul(w, thick), mul(outer, bump, -1., close), mul(on_board, warp, noise((c, y0, 0.), 4., 1., 9.), .0022, pw(div(r, reach), 1.5)))
    pos = sep(at); X, Z_ = add(pos[0], mul(tz, -1., d), mul(tx, back, -1.)), add(pos[2], mul(tx, d), mul(tz, back, -1.))
    endpaper = mul(inner, q.gt(r, .010), q.gt(rim, .0115)); geo, F = q.keep(geo, dict(X=X, Y=y1, Z=Z_, end=endpaper, c=c, w=w, y=y1, rim=rim, r=r, band=band, valley=valley, tool=mul(tool, outer), spine=on_spine, knock=knock, inner=inner, corner=mul(ease(add(dx, dy), .034, .004), on_board), high=noise(p3, 30., 3., 21.), slow=noise(p3, 7., 2., 25.)))
    geo = q.move(geo, lay(F['X'], F['Y'], F['Z'])); crack = mul(gauss(div(sub(F['r'], .0032), .0013)), sub(1., F['inner'])); rub = cl(mul(wear, add(mul(gauss(div(F['rim'], .0018)), .78, add(1., mul(F['slow'], .5))), mul(F['corner'], 1.1), mul(F['band'], .85), mul(cl(sub(F['high'], .35)), .35), mul(crack, .35)), add(1., mul(F['high'], .7)), 1.35))
    near_ = lambda v: q.gt(q.on_face(v), .9)
    for n, v in dict(wear=rub, cavity=cl(add(mul(F['tool'], 1.15), mul(F['valley'], .75), mul(crack, .5, dirt))), grime=cl(mul(dirt, add(.12, mul(F['slow'], .45), mul(F['valley'], .5), mul(crack, .5), mul(F['spine'], .15)))), tone=cl(add(.5, mul(F['slow'], .35))), edge=mul(gauss(div(F['rim'], .0012)), .35), crease=mul(F['end'], 0.)).items(): geo = q.store(geo, n, v)
    geo = q.store(geo, 'UVMap', xyz(add(F['c'], mul(F['w'], Tb, .5), 1.), add(F['y'], mul(F['w'], Tb, .5), 1.), 0.), 'FLOAT2', 'CORNER'); cover = q.paint(q.paint(geo, 'Leather'), 'Endpapers', near_(F['end']))

    # ---- the pages, in two halves
    def leaf(o, s, sign):   # where a leaf is, o in from its cover and s along from the spine
        x0 = sub(half, o); u = div(x0, half); z0 = mul(sag, sub(mul(u, u), 1.)); rise = mul(o, lean); a = mx(sub(rise, z0), 0.); b = mul(rise, 1.75); ex, ez = mul(sn, b), add(a, mul(cs, b)); size = mx(div(add(mul(root(add(mul(ex, ex), mul(ez, ez))), 2.), a, b), 3.), 1e-5)
        t = cl(div(s, size)); on = mx(sub(s, size), 0.); bend = mul(2., t, sub(1., t)); end = mul(t, t); return mul(sign, add(x0, mul(end, ex), mul(sn, on))), add(z0, mul(bend, a), mul(end, ez), mul(cs, on))
    def block(sign, share, page):
        h = mul(B, share); count = mx(round_(mul(gi['Leaves'], share, pick(lvl, 1., .16, 1.))), 1.); rows = sw(close, 2., mul(count, 3.)); geo = cube(pick(lvl, 96., 26., 9.), pick(lvl, 150., 26., 3.), rows); geo, fn = facing(geo); x, y, z = sep(q.here()); f = add(x, .5); row = round_(mul(add(z, .5), sub(rows, 1.))); n = floor(add(div(row, 3.), .001)); part_ = sub(row, mul(n, 3.)); dt = div(h, count)
        o = sw(close, mul(row, h), mul(dt, add(n, .02, mul(part_, .48)))); top = div(o, mx(h, 1e-6)); f = add(mul(f, .35), mul(f, f, .65)); r3 = lambda k, a=1.: noise((mul(n, 3.77 * a), mul(y, 1.2), k), 1., 1., k)
        rough = add(.00007, mul(gi['Rough edges'], .0007)); notch = mul(ab(sub(part_, 1.)), mn(mul(dt, .8), .0004)); gather = noise((mul(floor(div(n, mx(mul(8., pick(lvl, 1., .16, 1.)), 1.))), 5.3), 0., 0.), 1., 1., 31.)
        long = sub(W, mul(close, add(notch, mul(rough, add(.6, r3(3.), mul(gather, .5)))))); tallp = sub(H, mul(close, 2., add(notch, mul(rough, add(.6, r3(8.), mul(gather, .5)))))); s = mul(f, long); y1 = mul(y, tallp)
        dy = sub(mul(H, .5), ab(y1)); dx = sub(W, s); lift = mul(gi['Curl'], sn, pw(top, 7.), .055, W, pw(cl(sub(1., div(root(add(mul(dx, dx), mul(dy, dy, .5))), mul(W, .55)))), 2.)); wave = mul(warp, sn, pw(top, 2.), add(mul(noise((s, y1, 0.), 9., 1., 41.), .0060), mul(noise((s, y1, 0.), (26., 9., 1.), 1., 43.), .0022)), ease(s, .01, .07))
        px, pz = leaf(add(o, mul(close, add(lift, wave))), s, sign); d = {'x': px, 'y': y1, 'z': pz, 's': s, 'o': o, 'dx': dx, 'dy': dy, 'page': q.gt(row, sub(rows, 1.5)), 'slow': noise((s, y1, o), 11., 3., 47.), 'line': mul(notch, 2500., close), 'lf': r3(12.)}; geo, F = q.keep(geo, d); geo = q.move(geo, lay(F['x'], F['y'], F['z']))
        geo = q.flip(geo) if sign < 0 else geo; is_page = q.gt(fn[2], .5); margin = mn(F['dx'], F['dy']); thumb = gauss(div(root(add(pw(F['dx'], 2.), pw(mx(sub(F['dy'], .02), 0.), 2.))), .045))
        for n_, v_ in dict(edge=mul(gauss(div(margin, .0030)), .55), grime=cl(mul(dirt, add(mul(thumb, .45), mul(gauss(div(margin, .010)), .35, add(1., F['slow'])), mul(cl(F['slow']), .20)))), crease=cl(mul(F['line'], .35)), wear=mul(F['x'], 0.), cavity=mul(gauss(div(F['s'], .004)), .5), tone=cl(add(.5, mul(F['lf'], .4)))).items(): geo = q.store(geo, n_, v_)
        flat = xyz(F['s'] if sign > 0 else sub(W, F['s']), add(F['y'], mul(H, .5)), 0.); edges = xyz(add(F['o'], mul(F['s'], q.gt(ab(fn[1]), .5))), F['y'], 0.); mixv = q.N('ShaderNodeMix', data_type='VECTOR'); q.L(q.gt(ab(fn[2]), .5), mixv.inputs[0]); vs = [s for s in mixv.inputs if s.type == 'VECTOR']; q.L(edges, vs[0]); q.L(flat, vs[1]); geo = q.store(geo, 'UVMap', next(o for o in mixv.outputs if o.type == 'VECTOR'), 'FLOAT2', 'CORNER')
        return q.paint(q.paint(geo, 'Edges'), page, is_page)
    share = cl(gi['Open at'], .004, .996); right = block(1., sub(1., share), 'Right page'); left = block(-1., share, 'Left page')

    # ---- the sewn bands at the two ends of the spine
    def sewn(end):
        geo = cube(pick(lvl, 200., 40., 2.), pick(lvl, 7., 4., 2.), pick(lvl, 7., 4., 2.)); x, a, b = sep(q.here()); big = mx(ab(a), ab(b)); long = mx(root(add(mul(a, a), mul(b, b))), 1e-6); size = mul(.0013, 2., div(big, long), add(1., mul(m('SINE', mul(x, B, 2 * math.pi / .0011)), .10, hero))); u = mul(x, 1.86); X = mul(u, half); Z = add(mul(sag, sub(mul(u, u), 1.)), .0022)
        geo, F = q.keep(geo, dict(x=X, y=add(mul(end, add(mul(H, .5), .0009)), mul(a, size)), z=add(Z, mul(b, size)), u=mul(x, B), v=b)); geo = q.move(geo, lay(F['x'], F['y'], F['z'])); geo = q.store(geo, 'grime', mul(dirt, .5)); geo = q.store(geo, 'UVMap', xyz(F['u'], mul(F['v'], .004), 0.), 'FLOAT2', 'CORNER')
        for n in ('wear', 'cavity', 'edge', 'crease'): geo = q.store(geo, n, mul(F['x'], 0.))
        return q.paint(q.store(geo, 'tone', cl(add(.5, mul(F['x'], 0.)))), 'Thread')
    geo = join(q, cover, right, left, swap(q, close, None, join(q, sewn(1.), sewn(-1.))))
    box = q.N('GeometryNodeBoundBox'); q.L(geo, box.inputs[0]); low = sep(box.outputs['Min'])[2]; hx, hy, hz = sep(q.here()); geo = q.move(geo, xyz(hx, hy, sub(hz, low)))   # rests on its lowest point
    q.finish(geo, q.gt(W, 0.), .75); menu.default_value = 'Hero'; return g
