"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs these repositories in folders beside this one: calfskin, paper-rag and canvas.
Change the shape in bound_book.py, or the ready-made books in BOOKS below. Don't edit the .blend files by hand.
"""
import bmesh, bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bound_book as model
NAME = 'Bound book'; BESIDE = os.path.dirname(os.path.dirname(HERE))
BOOKS = {   # name: leather, paper, settings
    'Ledger': ('Reverse calf', 'Rag paper', dict(Width=.200, Height=.320, Thickness=.036, Leaves=190, Raised_bands=0, Roundness=.25, Pressed_lines=.3, Seed=5)),
    'Calf book': ('Calf', 'Rag paper', dict(Width=.145, Height=.230, Thickness=.030, Leaves=170, Board=.0028, Overhang=.003, Seed=3)),
    'Old volume': ('Old calf', 'Old rag paper', dict(Width=.120, Height=.195, Thickness=.026, Leaves=190, Board=.0026, Overhang=.0028, Edge_wear=.8, Dirt=.65, Warp=.45, Seed=8)),
    'Pocket book': ('Sprinkled calf', 'Rag paper', dict(Width=.095, Height=.160, Thickness=.018, Leaves=130, Board=.0022, Overhang=.0024, Raised_bands=4, Band_height=.0013, Seed=11))}
READY_MADE = {'Ledger, closed': ('Ledger', {}), 'Ledger, open': ('Ledger', dict(Opening=math.pi, Open_at=.35)), 'Calf book, closed': ('Calf book', {}), 'Calf book, open': ('Calf book', dict(Opening=math.pi, Open_at=.45)),
              'Old volume, closed': ('Old volume', {}), 'Pocket book, closed': ('Pocket book', {})}


def load(path, names):   # linked, so there is one copy of each material
    path = os.path.join(BESIDE, path + '.blend')
    if not os.path.exists(path): sys.exit(f'Missing {os.path.basename(path)}. Get it with asset_tool.py fetch, from the asset-format repository.')
    with bpy.data.libraries.load(path, link=True) as (src, dst):
        lost = set(names) - set(src.materials)
        if lost: sys.exit(f'{os.path.basename(path)} has no {sorted(lost)}')
        dst.materials = list(names)
    return dict(zip(names, dst.materials))


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'
    return s, load('calfskin/Calfskin', sorted({b[0] for b in BOOKS.values()})) | load('paper-rag/Rag paper', ['Rag paper', 'Old rag paper', 'Smooth rag paper']) | load('canvas/Canvas', ['Linen thread'])


def book(s, g, m, name, kind, level, extra):
    leather, paper, k = BOOKS[kind]; return model.new(name, g, s.collection, Detail=level, Leather=m[leather], Left_page=m[paper], Right_page=m[paper], Endpapers=m[paper], Edges=m['Old rag paper' if paper == 'Old rag paper' else 'Smooth rag paper'], Thread=m['Linen thread'], **{**k, **extra})


def bake(o):   # swaps the modifier for the mesh it makes
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.name = o.name
    bm = bmesh.new(); bm.from_mesh(me); gaps = sum(len(e.link_faces) != 2 for e in bm.edges); vol = bm.calc_volume(signed=True); bm.free()
    if gaps or vol <= 0: sys.exit(f'{o.name} is not a closed surface: {gaps} gaps')
    if any(not me.materials[f.material_index] for f in me.polygons): sys.exit(f'{o.name} has faces with no material')
    keep = [x for x in me.materials if x]; to = []; at = 0
    for x in me.materials: to.append(at if x else 0); at += bool(x)
    idx = [to[f.material_index] for f in me.polygons]; me.materials.clear(); [me.materials.append(x) for x in keep]; me.polygons.foreach_set('material_index', idx)
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.name = o.name; me.uv_layers.active = me.uv_layers['UVMap']; return [x.name for x in keep]


def save(name): bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True, relative_remap=True)


s, m = fresh(); g = model.build(); g.asset_mark(); x = 0.
for n in BOOKS: o = book(s, g, m, n, n, 'Standard', {}); o.location.x = x; x += BOOKS[n][2]['Width'] + .08; o.asset_mark()
save(NAME)
for level, names, file in [('Hero', [n], f'{n.replace(",", "")} - Hero') for n in READY_MADE] + [(v, list(READY_MADE), f'{NAME} - {v}') for v in ('Standard', 'Background')]:
    s, m = fresh(); g = model.build(); x = 0.
    for n in names:
        kind, extra = READY_MADE[n]; o = book(s, g, m, n, kind, level, extra); slots = bake(o); flat = 'Opening' in extra; x += BOOKS[kind][2]['Width'] * flat; o.location.x = x if len(names) > 1 else 0.; x += BOOKS[kind][2]['Width'] + .08; o.asset_mark(); print('BOOK', level, n, len(o.data.polygons), [round(v * 1000) for v in o.dimensions], slots)
    bpy.data.node_groups.remove(g); save(file)
