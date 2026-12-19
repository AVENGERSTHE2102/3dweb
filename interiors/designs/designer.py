"""Designer fit-outs for the 72 West interiors.

Usage (Blender as a Python module):
  python designer.py build <office> <scheme> [--render quick|final] [--bake]
Keeps the architectural shell of interiors/specifications/<office>.json and replaces the fit-out.
Writes blender/, exports/, meta/, renders/ under interiors/designs.
"""
import bpy, json, math, random, sys, time
from math import sin, cos, pi, atan2, hypot, ceil, floor
from mathutils import Vector
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEX = HERE / 'textures'
LIB = HERE / 'furniture'
H = 3.0           # ceiling height (offices)
HD = 2.15         # door head height

SCHEMES = {
 'atelier': dict(label='Atelier', task='#6f6a60', floor=('floor_oak', 2.4), wall=('plaster_warm', 3), wood=('wood_oak', 1.2), fabric=('fabric_boucle', .8),
   accent='#9aa58e', leather='#9c6440', stone=('stone_travertine', 1.6), metal='#1c1c1e', brass='#b8935a', rug='rug_atelier', door=('wood_oak', 1.2),
   sheer='#efe8dc', books=['#d9cdb8', '#b65f3a', '#7c8a6c', '#efe9df', '#8d6e52', '#2f2d2b'], art=[0, 1], light=(1, .86, .72), pendant='pendant_globe',
   seat_desk=1.0, lounge=('sofa', 'lounge_chair'), plants=['olive', 'fiddle', 'snake']),
 'club': dict(label='Club', task='#2f3b33', floor=('floor_herringbone_club', 1.6), wall=('plaster_greige', 3), wood=('wood_walnut_club', 1.2), fabric=('fabric_velvet', .8),
   accent='#8c4a2f', leather='#8a4e2b', stone=('stone_marble', 1.4), metal='#b08a4e', brass='#b08a4e', rug='rug_club', door=('wood_walnut_club', 1.2),
   sheer='#d9cfbf', books=['#2f4a3c', '#8c4a2f', '#c9a46a', '#253244', '#e9e2d6', '#5a3a28'], art=[2, 3], light=(1, .8, .6), pendant='pendant_dome',
   seat_desk=.5, lounge=('sofa', 'lounge_chair'), plants=['fiddle', 'palm', 'olive'], panelling=True),
 'commons': dict(label='Commons', task='#2e4660', floor=('floor_terrazzo', 2.0), wall=('plaster_white', 3), wood=('wood_ash', 1.2), fabric=('fabric_blue', .8),
   accent='#c8923a', leather='#c8923a', stone=('stone_terrazzo_light', 1.6), metal='#3a3f45', brass='#3a3f45', rug='rug_commons', door=('wood_ash', 1.2),
   sheer='#f1eee8', books=['#3e5c7a', '#c8923a', '#c56d4a', '#e7e2d7', '#2f2d2b', '#7c8a6c'], art=[4, 5], light=(1, .9, .8), pendant='pendant_linear',
   seat_desk=1.0, lounge=('sofa', 'pouf'), plants=['snake', 'palm', 'fiddle'], felt=True),
}

# ---------------------------------------------------------------- scene + materials
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    return s

MATS = {}
def rgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

def material(name, color=(1, 1, 1), rough=.5, metal=0., tex=None, emit=0., alpha=1., transmit=0., two=False, ecol=None, tint=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']; I = p.inputs
    col = rgb(color) if isinstance(color, str) else color
    I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    m.diffuse_color = (*col, 1)
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TEX / (tex + '.jpg')), check_existing=True)
        if tint:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
            nt.links.new(t.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (*rgb(tint), 1)
            nt.links.new(mx.outputs['Result'], I['Base Color'])
        else:
            nt.links.new(t.outputs['Color'], I['Base Color'])
    if emit:
        I['Emission Color'].default_value = (*(ecol or col), 1); I['Emission Strength'].default_value = emit
    if transmit: I['Transmission Weight'].default_value = transmit; I['IOR'].default_value = 1.5
    if alpha < 1:
        I['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    m.use_backface_culling = not two
    MATS[name] = m
    return m

TILE = {}
def materials(sc):
    MATS.clear(); TILE.clear()
    f, ft = sc['floor']; material('Floor', tex=f, rough=.45, tint=sc.get('floor_tint')); TILE['Floor'] = ft
    w, wt = sc['wall']; material('Plaster', tex=w, rough=.9); TILE['Plaster'] = wt
    material('Ceiling', '#f4f3ef', .92)
    wd, wdt = sc['wood']; material('Wood', tex=wd, rough=.5, tint=sc.get('wood_tint')); TILE['Wood'] = wdt
    dw, dwt = sc['door']; material('DoorWood', tex=dw, rough=.45, tint=sc.get('wood_tint')); TILE['DoorWood'] = dwt
    fb, fbt = sc['fabric']; material('Fabric', tex=fb, rough=.95, two=True); TILE['Fabric'] = fbt
    st, stt = sc['stone']; material('Stone', tex=st, rough=.3); TILE['Stone'] = stt
    material('Task', sc.get('task', '#3a3936'), .85)
    material('Accent', sc['accent'], .9); material('Leather', sc['leather'], .55)
    material('Metal', sc['metal'], .35, 1. if sc['metal'] == sc['brass'] else .6)
    material('Brass', sc['brass'], .28, 1.)
    material('Frame', '#17181a', .4, .5)
    material('Glass', (.92, .95, .96), .02, transmit=1., alpha=.12, two=True)
    material('LED', '#fff4e6', .3, emit=8.)
    material('Glow', (1, .82, .6), .4, emit=12.)
    material('Shade', '#f4ecdc', .9, emit=1.2, ecol=(1, .8, .58), two=True)
    material('Screen', '#0c1116', .18)
    material('White', '#ecebe7', .35); material('Ceramic', '#e9e4da', .3); material('Terracotta', '#a85d3e', .85)
    material('Soil', '#211912', 1.); material('Leaf', '#3f6b35', .55, two=True); material('LeafDark', '#2a4d2a', .6, two=True)
    material('Bark', '#5a4634', .9); material('Mirror', '#d8dcdc', .05, 1.)
    material('Skirting', sc['metal'] if sc['metal'] != sc['brass'] else '#2a2522', .5)
    material('Tile', tex='tile_zellige', rough=.25); TILE['Tile'] = .8
    material('Sheer', sc['sheer'], .9, alpha=.55, two=True)
    material('Felt', tex='felt_ochre', rough=1.) ; TILE['Felt'] = 1
    material('Rug', tex=sc['rug'], rough=1.)
    for i, c in enumerate(sc['books']): material('Book%d' % i, c, .7)
    for i in range(6): material('Art%d' % i, tex='art_%d' % i, rough=.8, two=True)

# ---------------------------------------------------------------- batched geometry
BATCH = {}
def part(cat, mat, vs, fs, room):
    key = (room, cat, mat)
    V, F = BATCH.setdefault(key, ([], []))
    i = len(V); V.extend(vs); F.extend(tuple(i + a for a in f) for f in fs)

BOXF = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(cat, mat, x, y, z, w, d, h, a=0., room=None):
    """Box centred at x,y,z (z is centre height)."""
    c, t = cos(a), sin(a)
    part(cat, mat, [(x + c * u - t * v, y + t * u + c * v, z + l * h / 2) for l in (-1, 1) for u, v in [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]], BOXF, room or CUR[0])

def rod(cat, mat, a, b, r, n=8, room=None):
    a = Vector(a); b = Vector(b); u = (b - a).normalized(); v = u.orthogonal().normalized(); w = u.cross(v)
    part(cat, mat, [tuple(p + r * (v * cos(j * 2 * pi / n) + w * sin(j * 2 * pi / n))) for p in (a, b) for j in range(n)],
         [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)], room or CUR[0])

def prism(cat, mat, pts, z, h, room=None):
    n = len(pts); p = list(pts)
    if sum(x * v - y * u for (x, y), (u, v) in zip(p, p[1:] + p[:1])) < 0: p.reverse()
    part(cat, mat, [(x, y, a) for a in (z, z + h) for x, y in p], [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], room or CUR[0])

CUR = ['Office']
COLL = {}
def coll(name):
    if name not in COLL:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); COLL[name] = c
    return COLL[name]

def flush():
    for (room, cat, mat), (vs, fs) in BATCH.items():
        if not fs: continue
        me = bpy.data.meshes.new(f'{room} {cat} {mat}'); me.from_pydata(vs, [], fs); me.update()
        me.materials.append(MATS[mat])
        uv = me.uv_layers.new(name='UVMap'); s = TILE.get(mat, 2.4)
        for poly in me.polygons:
            ax = max(range(3), key=lambda i: abs(poly.normal[i])); sg = 1 if poly.normal[ax] > 0 else -1
            for li, vi in zip(poly.loop_indices, poly.vertices):
                v = vs[vi]; uv.data[li].uv = (sg * v[(ax + 1) % 3] / s, v[(ax + 2) % 3] / s)
        o = bpy.data.objects.new(f'{room} {cat} {mat}', me); coll(cat).objects.link(o)
    BATCH.clear()

def quad_obj(name, cat, mat, corners, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    me = bpy.data.meshes.new(name); me.from_pydata(corners, [], [(0, 1, 2, 3)]); me.update()
    l = me.uv_layers.new(name='UVMap')
    for i, c in enumerate(uv): l.data[i].uv = c
    me.materials.append(MATS[mat]); o = bpy.data.objects.new(name, me); coll(cat).objects.link(o); return o

def rug(x, y, w, d, a=0.):
    c, t = cos(a), sin(a)
    G = GRID[0]
    if G:
        ci, cj = G.ij(x, y); lab = G.inside[cj][ci] if G.ok(ci, cj) else None
        def fits(w, d):
            for u in (-.5, 0, .5):
                for v in (-.5, 0, .5):
                    px = x + c * u * w - t * v * d; py = y + t * u * w + c * v * d; i, j = G.ij(px, py)
                    if not G.ok(i, j) or G.inside[j][i] != lab: return False
            return True
        k = 0
        while not fits(w, d) and k < 12: w *= .92; d *= .92; k += 1
        if k == 12 or w < .9: return None
    pts = [(x + c * u - t * v, y + t * u + c * v, .008) for u, v in [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]]
    o = quad_obj(f'{CUR[0]} Decor Rug', 'Decor', 'Rug', pts)
    return o

# ---------------------------------------------------------------- furniture library (Sculta GLBs)
PROTO = {}
def proto(name, remap=None):
    key = (name, tuple(sorted((remap or {}).items())))
    if key in PROTO: return PROTO[key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(LIB / (name + '.glb')))
    objs = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in bpy.data.objects:
        if o not in before and o.type != 'MESH': bpy.data.objects.remove(o)
    for o in objs:
        o.matrix_world = o.matrix_world.copy()
    ctx = bpy.context
    for o in ctx.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    ctx.view_layer.objects.active = objs[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1: bpy.ops.object.join()
    o = ctx.view_layer.objects.active
    me = o.data; me.name = 'proto ' + name + (' ' + '-'.join(f'{a}{b}' for a, b in key[1]) if key[1] else '')
    for i, slot in enumerate(me.materials):
        base = slot.name.split('.')[0]
        base = (remap or {}).get(base, base)
        me.materials[i] = MATS.get(base, MATS['White'])
    # Metric UVs so scheme textures tile at real scale on furniture
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        ax = max(range(3), key=lambda i: abs(poly.normal[i])); sg = 1 if poly.normal[ax] > 0 else -1
        mname = me.materials[poly.material_index].name if me.materials else ''
        s = TILE.get(mname, 1.2)
        for li, vi in zip(poly.loop_indices, poly.vertices):
            v = me.vertices[vi].co; uv.data[li].uv = (sg * v[(ax + 1) % 3] / s, v[(ax + 2) % 3] / s)
    for c in o.users_collection: c.objects.unlink(o)
    bb = [Vector(c) for c in o.bound_box]
    PROTO[key] = (me, Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))), Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb))))
    bpy.data.objects.remove(o)
    return PROTO[key]

COUNT = {}
def place(name, x, y, a=0., sx=1., sy=1., sz=1., z=0., cat='Furniture', remap=None):
    me, lo, hi = proto(name, remap)
    n = COUNT[name] = COUNT.get(name, 0) + 1
    o = bpy.data.objects.new(f'{CUR[0]} {cat} {name}.{n:03d}', me)
    o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.scale = (sx, sy, sz)
    coll(cat).objects.link(o)
    return o

def size_of(name):
    _, lo, hi = proto(name); return hi - lo

# ---------------------------------------------------------------- plants (procedural foliage)
def leaf(cat, mat, base, direction, length, width, bend=.2):
    d = Vector(direction).normalized(); side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3: side = Vector((1, 0, 0))
    side.normalize(); up = side.cross(d)
    p0 = Vector(base); p1 = p0 + d * length * .5 + side * width / 2 + up * bend * length * .2
    p2 = p0 + d * length * .5 - side * width / 2 + up * bend * length * .2
    p3 = p0 + d * length - up * bend * length * .25
    part(cat, mat, [tuple(p0), tuple(p1), tuple(p3), tuple(p2)], [(0, 1, 2), (0, 2, 3)], CUR[0])

def plant(x, y, kind='fiddle', scale=1., pot=None):
    r = random.Random(int(x * 100) * 7 + int(y * 100))
    pot = pot or ('pot_large' if kind in ('olive', 'fiddle', 'palm') else 'pot_ribbed')
    place(pot, x, y, r.uniform(0, 6.28), scale, scale, scale)
    top = size_of(pot).z * scale
    if kind == 'fiddle':
        stems = [(r.uniform(-.06, .06), r.uniform(-.06, .06)) for _ in range(3)]
        for sx, sy in stems:
            hgt = r.uniform(1.0, 1.55) * scale
            rod('Decor', 'Bark', (x + sx, y + sy, top - .05), (x + sx * 2, y + sy * 2, top + hgt), .012, 6)
            for i in range(9):
                t = .3 + .7 * i / 8; ang = r.uniform(0, 6.28)
                base = (x + sx * (1 + t), y + sy * (1 + t), top + hgt * t)
                leaf('Decor', 'Leaf' if i % 2 else 'LeafDark', base, (cos(ang), sin(ang), r.uniform(.1, .6)), .32 * scale, .22 * scale, .5)
    elif kind == 'olive':
        hgt = 1.5 * scale
        rod('Decor', 'Bark', (x, y, top - .05), (x + .04, y, top + hgt * .6), .03, 8)
        for _ in range(9):
            ang = r.uniform(0, 6.28); cx = x + cos(ang) * .25 * scale; cy = y + sin(ang) * .25 * scale; cz = top + hgt * r.uniform(.6, 1.)
            rod('Decor', 'Bark', (x + .03, y, top + hgt * .55), (cx, cy, cz), .012, 5)
            for _ in range(22):
                leaf('Decor', 'Leaf' if r.random() < .5 else 'LeafDark', (cx + r.uniform(-.17, .17), cy + r.uniform(-.17, .17), cz + r.uniform(-.14, .14)),
                     (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.4, .4)), .09, .025, .2)
    elif kind == 'snake':
        for i in range(16):
            ang = r.uniform(0, 6.28); d = r.uniform(0, .08)
            b = (x + cos(ang) * d, y + sin(ang) * d, top - .02)
            leaf('Decor', 'LeafDark' if i % 3 else 'Leaf', b, (cos(ang) * .12, sin(ang) * .12, 1), r.uniform(.5, .85) * scale, .07, .05)
    else:  # palm
        for i in range(11):
            ang = i * 2.4; hgt = r.uniform(.5, 1.0) * scale
            tip = (x + cos(ang) * .45 * scale, y + sin(ang) * .45 * scale, top + hgt)
            rod('Decor', 'Bark', (x, y, top - .02), (x + cos(ang) * .2, y + sin(ang) * .2, top + hgt * .8), .008, 4)
            for j in range(8):
                t = .35 + .65 * j / 8; p = (x + cos(ang) * .2 * t * 2, y + sin(ang) * .2 * t * 2, top + hgt * (.8 * t + .1))
                for sd in (-1, 1):
                    leaf('Decor', 'Leaf', p, (cos(ang + sd * 1.2), sin(ang + sd * 1.2), -.3), .26 * scale, .05, .3)

# ---------------------------------------------------------------- shell
def load_spec(office):
    d = json.loads((ROOT / 'specifications' / (office + '.json')).read_text())
    return d

class Plan:
    def __init__(self, d):
        self.d = d; self.s = d['pixelsPerMeter']; self.flat = 'floor' in d['name']
    def xy(self, x, y): return (x / self.s, -y / self.s)

DOORS = []      # door meta for the web
import os
DZ = float(os.environ.get('DOORZONE', '1'))  # 0 switches the door keep-out off (for comparisons)
OPENINGS = []   # doorless passages: (A, B) across the gap, metres
def door_assembly(A, B, glass, cat, ext, room):
    """A,B: wall line endpoints (m). Builds frame, transom and separate hinged leaves."""
    ax = Vector((B[0] - A[0], B[1] - A[1], 0)); L = ax.length; u = ax.normalized(); nrm = Vector((-u.y, u.x, 0))
    t = .16 if ext else .12
    ang = atan2(u.y, u.x)
    mid = Vector(((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 0))
    for e in (0, 1):  # jambs
        p = Vector(A) .to_3d() + u * (.03 if e == 0 else L - .03)
        box(cat, 'Frame', p.x, p.y, HD / 2, .06, t, HD, ang, room)
    box(cat, 'Frame', mid.x, mid.y, HD + .03, L, t, .06, ang, room)
    if glass:
        box(cat, 'Glass', mid.x, mid.y, (HD + .06 + H) / 2, L, .012, H - HD - .06, ang, room)
        box(cat, 'Frame', mid.x, mid.y, H - .03, L, .08, .06, ang, room)
    else:
        box(cat, 'Plaster', mid.x, mid.y, (HD + .06 + H) / 2, L, t, H - HD - .06, ang, room)
    clear = L - .12
    n = 2 if clear > 1.25 else 1
    lw = clear / n - .004
    for k in range(n):
        hinge = Vector(A).to_3d() + u * .06 if k == 0 else Vector(A).to_3d() + u * (L - .06)
        dirv = u if k == 0 else -u
        a = atan2(dirv.y, dirv.x)
        name = f'Door {len(DOORS) + 1}'
        vs, fs = [], []
        def lbox(mat, cx, cy, cz, w, d, h):
            # local frame: x along leaf from hinge, y along normal, z up
            parts.setdefault(mat, ([], []))
            V, F = parts[mat]; i = len(V)
            V.extend([(cx + sx * w / 2, cy + sy * d / 2, cz + sz * h / 2) for sz in (-1, 1) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
            F.extend(tuple(i + q for q in f) for f in BOXF)
        parts = {}
        th = .045
        if glass:
            lbox('Glass', lw / 2, 0, (HD - .01) / 2 + .005, lw, .012, HD - .02)
            lbox('Frame', lw / 2, 0, .04, lw, .03, .06); lbox('Frame', lw / 2, 0, HD - .04, lw, .03, .05)
            lbox('Brass', lw - .1, .03, 1.05, .022, .022, .9); lbox('Brass', lw - .1, -.03, 1.05, .022, .022, .9)
        else:
            lbox('DoorWood', lw / 2, 0, (HD - .01) / 2 + .005, lw, th, HD - .02)
            for sgn in (1, -1):
                lbox('Brass', lw - .08, sgn * .045, 1.02, .03, .02, .03); lbox('Brass', lw - .14, sgn * .06, 1.02, .14, .018, .018)
        me = bpy.data.meshes.new(name); allv, allf, mats = [], [], []
        for mi, (mat, (V, F)) in enumerate(parts.items()):
            base = len(allv); allv.extend(V); allf.extend(tuple(base + q for q in f) for f in F); mats.extend([mi] * len(F))
        me.from_pydata(allv, [], allf); me.update()
        for mat in parts: me.materials.append(MATS[mat])
        for p, mi in zip(me.polygons, mats): p.material_index = mi
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            axx = max(range(3), key=lambda i: abs(poly.normal[i])); sg = 1 if poly.normal[axx] > 0 else -1
            for li, vi in zip(poly.loop_indices, poly.vertices):
                v = allv[vi]; uvl.data[li].uv = (sg * v[(axx + 1) % 3] / 1.2, v[(axx + 2) % 3] / 1.2)
        o = bpy.data.objects.new(name, me); o.location = hinge; o.rotation_euler = (0, 0, a); coll('Leaves').objects.link(o)
        DOORS.append(dict(name=name, hinge=[hinge.x, hinge.z, -hinge.y], width=lw, glass=glass, normal=[nrm.x, 0, -nrm.y], axis=[dirv.x, 0, -dirv.y],
                          centre=[(hinge + dirv * lw / 2).x, 1.0, -(hinge + dirv * lw / 2).y]))

def window_run(A, B, cat, room):
    ax = Vector((B[0] - A[0], B[1] - A[1], 0)); L = ax.length; u = ax.normalized(); ang = atan2(u.y, u.x)
    mid = (Vector(A).to_3d() + Vector(B).to_3d()) / 2
    box(cat, 'Glass', mid.x, mid.y, H / 2, L, .014, H, ang, room)
    for z, hh in [(.04, .08), (H - .04, .08)]: box(cat, 'Frame', mid.x, mid.y, z, L, .09, hh, ang, room)
    m = max(1, ceil(L / 1.45))
    for k in range(m + 1):
        p = Vector(A).to_3d() + u * (L * k / m)
        box(cat, 'Frame', p.x, p.y, H / 2, .055, .09, H, ang, room)
    WINDOWS.append((Vector(A).to_3d(), Vector(B).to_3d(), room))

def solid_wall(A, B, cat, t, room, mat='Plaster'):
    ax = Vector((B[0] - A[0], B[1] - A[1], 0)); L = ax.length; u = ax.normalized(); ang = atan2(u.y, u.x)
    mid = (Vector(A).to_3d() + Vector(B).to_3d()) / 2
    box(cat, mat, mid.x, mid.y, H / 2, L + (t if cat == 'External' else 0), t, H, ang, room)
    box(cat, 'Skirting', mid.x, mid.y, .045, L, t + .02, .09, ang, room)
    SOLIDS.append((Vector(A).to_3d(), Vector(B).to_3d(), t, room))

def glass_partition(A, B, room):
    ax = Vector((B[0] - A[0], B[1] - A[1], 0)); L = ax.length; u = ax.normalized(); ang = atan2(u.y, u.x)
    mid = (Vector(A).to_3d() + Vector(B).to_3d()) / 2
    box('Partitions', 'Glass', mid.x, mid.y, H / 2, L, .012, H, ang, room)
    for z, hh in [(.04, .08), (H - .03, .06)]: box('Partitions', 'Frame', mid.x, mid.y, z, L, .07, hh, ang, room)
    for e in (0, 1):
        p = Vector(A).to_3d() + u * (L * e)
        box('Partitions', 'Frame', p.x, p.y, H / 2, .05, .07, H, ang, room)
    m = max(1, ceil(L / 1.2))
    for k in range(1, m):
        p = Vector(A).to_3d() + u * (L * k / m); box('Partitions', 'Frame', p.x, p.y, H / 2, .03, .05, H, ang, room)

WINDOWS = []; SOLIDS = []; SEGMENTS = []
def shell(P):
    d = P.d
    for key, poly in d['rooms'].items():
        CUR[0] = key
        pts = [P.xy(*a) for a in poly]
        prism('Slab', 'Floor', pts, -.17, .17, key)
        prism('Ceiling', 'Ceiling', pts, H, .13, key)
        for a, b in zip(poly, poly[1:] + poly[:1]): wall(P, a, b, 0, key)
        for q in d['partitions']:
            if len(q) > 5 and q[5] != key: continue
            wall(P, q[:2], q[2:4], 1 if len(q) > 4 else 2, key)

def wall(P, a, bv, typ, key):
    d = P.d
    vert = a[0] == bv[0]; i = int(vert); j = 1 - i; l, r = sorted([a[i], bv[i]]); c = a[j]
    def at(t): return [c, t] if vert else [t, c]
    def on(seg, t): return seg[j] == seg[j + 2] == c and min(seg[i], seg[i + 2]) <= t <= max(seg[i], seg[i + 2])
    shared = []
    if P.flat and typ == 0:
        for other, points in d['rooms'].items():
            if other == key: continue
            for aa, bb in zip(points, points[1:] + points[:1]):
                if aa[j] == bb[j] == c: shared.append(aa + bb)
    lines = d['windows'] + d['doors'] + shared
    ticks = sorted({l, r} | {v for seg in lines if seg[j] == seg[j + 2] == c for v in [seg[i], seg[i + 2]] if l < v < r})
    for start, end in zip(ticks, ticks[1:]):
        mid = (start + end) / 2
        door = any(on(s, mid) for s in d['doors']); win = any(on(s, mid) for s in d['windows'])
        sh = any(on(s, mid) for s in shared)
        cat = 'External' if typ == 0 and not sh else 'Partitions'
        if shared and typ == 0 and a[i] > bv[i] and sh: continue
        A = P.xy(*at(start)); B = P.xy(*at(end))
        SEGMENTS.append((A, B, typ, door, win, key))
        if door: door_assembly(A, B, typ == 2, 'Frames', typ == 0, key)
        elif win: window_run(A, B, cat, key)
        elif typ == 2: glass_partition(A, B, key)
        else: solid_wall(A, B, cat, .16 if typ == 0 else .1, key)

# ---------------------------------------------------------------- layout grid
class Grid:
    def __init__(self, P, cell=.1):
        self.c = cell
        xs = [P.xy(*p)[0] for poly in P.d['rooms'].values() for p in poly]; ys = [P.xy(*p)[1] for poly in P.d['rooms'].values() for p in poly]
        self.x0, self.y0 = min(xs) - .5, min(ys) - .5
        self.W = int((max(xs) - self.x0 + .5) / cell) + 1; self.Hh = int((max(ys) - self.y0 + .5) / cell) + 1
        self.inside = [[None] * self.W for _ in range(self.Hh)]
        self.block = [[0] * self.W for _ in range(self.Hh)]
        self.reserve = [[0] * self.W for _ in range(self.Hh)]
        self.door = [[0] * self.W for _ in range(self.Hh)]
    def ij(self, x, y): return int((x - self.x0) / self.c), int((y - self.y0) / self.c)
    def xy(self, i, j): return self.x0 + (i + .5) * self.c, self.y0 + (j + .5) * self.c
    def ok(self, i, j): return 0 <= i < self.W and 0 <= j < self.Hh
    def mark_line(self, A, B, arr, rad):
        L = hypot(B[0] - A[0], B[1] - A[1]); n = max(1, int(L / (self.c / 2)))
        r = int(rad / self.c)
        for k in range(n + 1):
            x = A[0] + (B[0] - A[0]) * k / n; y = A[1] + (B[1] - A[1]) * k / n; i, j = self.ij(x, y)
            for di in range(-r, r + 1):
                for dj in range(-r, r + 1):
                    if self.ok(i + di, j + dj) and di * di + dj * dj <= r * r + 1: arr[j + dj][i + di] = 1
    def mark_rect(self, x, y, w, d, a, arr, pad=0.):
        c, t = cos(a), sin(a); W2 = w / 2 + pad; D2 = d / 2 + pad
        R = max(W2, D2) * 1.5; i0, j0 = self.ij(x - R, y - R); i1, j1 = self.ij(x + R, y + R)
        for j in range(max(0, j0), min(self.Hh, j1 + 1)):
            for i in range(max(0, i0), min(self.W, i1 + 1)):
                px, py = self.xy(i, j); dx, dy = px - x, py - y
                u = c * dx + t * dy; v = -t * dx + c * dy
                if abs(u) <= W2 and abs(v) <= D2: arr[j][i] = 1
    def clear_of_doors(self, x, y, w, d, a):
        c, t = cos(a), sin(a); W2 = w / 2; D2 = d / 2
        R = max(W2, D2) * 1.5; i0, j0 = self.ij(x - R, y - R); i1, j1 = self.ij(x + R, y + R)
        for j in range(max(0, j0), min(self.Hh, j1 + 1)):
            for i in range(max(0, i0), min(self.W, i1 + 1)):
                if not self.door[j][i]: continue
                px, py = self.xy(i, j); dx, dy = px - x, py - y
                if abs(c * dx + t * dy) <= W2 and abs(-t * dx + c * dy) <= D2: return False
        return True
    def mark_reach(self, x, y, w, d, a, walls, arrs):
        """Mark the part of a w x d rectangle reachable from its centre line without crossing a wall."""
        c, t = cos(a), sin(a); W2 = w / 2; D2 = d / 2
        def inside(i, j):
            px, py = self.xy(i, j); dx, dy = px - x, py - y
            return abs(c * dx + t * dy) <= W2 and abs(-t * dx + c * dy) <= D2
        seeds = []
        for k in range(-int(W2 / self.c), int(W2 / self.c) + 1):
            for side in (-1, 1):
                px = x + c * k * self.c - t * side * .2; py = y + t * k * self.c + c * side * .2
                i, j = self.ij(px, py)
                if self.ok(i, j) and not walls[j][i] and inside(i, j): seeds.append((i, j))
        seen = set(seeds)
        while seeds:
            i, j = seeds.pop()
            for arr in arrs: arr[j][i] = 1
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (i + di, j + dj)
                if n not in seen and self.ok(*n) and not walls[n[1]][n[0]] and inside(*n): seen.add(n); seeds.append(n)
    def free_rect(self, x, y, w, d, a, region=None, pad=.0):
        c, t = cos(a), sin(a); W2 = w / 2 + pad; D2 = d / 2 + pad
        R = max(W2, D2) * 1.5; i0, j0 = self.ij(x - R, y - R); i1, j1 = self.ij(x + R, y + R)
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                px, py = self.xy(i, j); dx, dy = px - x, py - y
                u = c * dx + t * dy; v = -t * dx + c * dy
                if abs(u) <= W2 and abs(v) <= D2:
                    if not self.ok(i, j): return False
                    if self.block[j][i] or self.reserve[j][i]: return False
                    if region is not None and self.inside[j][i] != region: return False
        return True

def analyse(P, G):
    d = P.d
    def point_in(poly, x, y):
        n = len(poly); inside = False
        for k in range(n):
            (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: inside = not inside
        return inside
    office_rooms = {k: [P.xy(*p) for p in poly] for k, poly in d['rooms'].items() if k.startswith('Office') or k == 'Suite'}
    wallmask = [[0] * G.W for _ in range(G.Hh)]
    for A, B, typ, door, win, key in SEGMENTS: G.mark_line(A, B, wallmask, .05)
    lab = 0; regions = {}
    for j in range(G.Hh):
        for i in range(G.W):
            x, y = G.xy(i, j)
            G.inside[j][i] = None
            if wallmask[j][i]: continue
            for k, poly in office_rooms.items():
                if point_in(poly, x, y): G.inside[j][i] = ('?', k)
    for j in range(G.Hh):
        for i in range(G.W):
            if isinstance(G.inside[j][i], tuple):
                lab += 1; room = G.inside[j][i][1]; stack = [(i, j)]; cells = []
                G.inside[j][i] = lab
                while stack:
                    a, b = stack.pop(); cells.append((a, b))
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        na, nb = a + da, b + db
                        if G.ok(na, nb) and isinstance(G.inside[nb][na], tuple):
                            G.inside[nb][na] = lab; stack.append((na, nb))
                xs = [G.xy(a, b) for a, b in cells]
                regions[lab] = dict(id=lab, room=room, cells=cells, area=len(cells) * G.c ** 2,
                                    cx=sum(p[0] for p in xs) / len(xs), cy=sum(p[1] for p in xs) / len(xs), kind='open', items=[])
    # walls + 15 cm buffer are blocked for furniture
    for A, B, typ, door, win, key in SEGMENTS: G.mark_line(A, B, G.block, .18)
    # door clearance: 1.1 m deep on both sides
    for A, B, typ, door, win, key in SEGMENTS:
        if door:
            u = Vector((B[0] - A[0], B[1] - A[1])); L = u.length; u.normalize(); n = Vector((-u.y, u.x))
            m = Vector(((A[0] + B[0]) / 2, (A[1] + B[1]) / 2))
            G.mark_rect(m.x, m.y, L + .3, 2.3, atan2(u.y, u.x), G.reserve)
            if DZ: G.mark_reach(m.x, m.y, L + .3, 2.4 * DZ, atan2(u.y, u.x), wallmask, (G.door, G.reserve))
    # doorless openings: from each free wall end, the next wall 0.5-2.2 m along its line is the other side of a passage
    segs = [(Vector((A[0], A[1])), Vector((B[0], B[1]))) for A, B, *_ in SEGMENTS]
    def dseg(p, a, b):
        ab = b - a; L2 = ab.length_squared
        t = 0 if L2 < 1e-9 else max(0, min(1, (p - a).dot(ab) / L2)); return (a + ab * t - p).length
    for idx, (a, b) in enumerate(segs):
        for E, O in ((a, b), (b, a)):
            if (E - O).length < .05 or any(dseg(E, *q) < .06 for k, q in enumerate(segs) if k != idx): continue
            u = (E - O).normalized()
            for step in range(10, 45):
                q_ = E + u * step * .05
                if any(dseg(q_, *q) < .07 for k, q in enumerate(segs) if k != idx):
                    if not any((E - o[1]).length < .1 and (q_ - o[0]).length < .15 for o in OPENINGS):
                        OPENINGS.append((E.copy(), q_.copy())); m = (E + q_) / 2
                        if DZ: G.mark_reach(m.x, m.y, (q_ - E).length, 2.0 * DZ, atan2(u.y, u.x), wallmask, (G.door, G.reserve))
                    break
    # circulation route
    route = [P.xy(*p) for p in d.get('route', [])]
    for a, b in zip(route, route[1:]): G.mark_line(a, b, G.reserve, .5)
    # classify by brochure items
    for it in d['items']:
        k, x, y, w, h, *args = it
        X, Y = P.xy(x + w / 2, y + h / 2); i, j = G.ij(X, Y)
        lab = G.inside[j][i] if G.ok(i, j) else None
        if isinstance(lab, int): regions[lab]['items'].append(it)
    for r in regions.values():
        kinds = [it[0] for it in r['items']]
        if 'wc' in kinds: r['kind'] = 'wc'
        elif 'meeting' in kinds and r['area'] < 40 and 'desk' not in kinds: r['kind'] = 'meeting'
        elif 'pantry' in kinds and r['area'] < 6: r['kind'] = 'pantry'
        elif kinds.count('desk') == 1 and r['area'] < 18 and all(it[5][1:] == '1' for it in r['items'] if it[0] == 'desk'): r['kind'] = 'cabin'
        elif r['area'] < 2.5: r['kind'] = 'store'
    return regions

# ---------------------------------------------------------------- designer rules
def facing(a):  # front direction of a piece rotated by a
    return Vector((sin(a), -cos(a)))

def desk_group(P, G, sc, it, region, rnd):
    k, x, y, w, h, arg = it[:6]
    X, Y = P.xy(x + w / 2, y + h / 2); W, D = w / P.s, h / P.s
    a = {'U': pi, 'D': 0., 'L': -pi / 2, 'R': pi / 2}[arg[0]]; n = int(arg[1])
    horiz = abs(sin(a)) < .5  # seats along x
    length = W if horiz else D; depth = D if horiz else W
    keep = max(1, round(n * sc['seat_desk'])) if n > 1 else 1
    f = facing(a)
    G.mark_rect(X, Y, W, D, 0, G.block, .05)
    single = n == 1 and region['kind'] == 'cabin'
    for s in range(keep):
        t = (s + .5) / keep - .5
        cx = X + (t * length if horiz else 0); cy = Y + (0 if horiz else -t * length)
        seg = length / keep
        chair0 = Vector((cx, cy)) + f * (depth / 2 + .32)
        if not (G.clear_of_doors(cx, cy, seg - .06, max(depth, .75), a) and G.clear_of_doors(chair0.x, chair0.y, .6, .6, 0)): continue
        if single:
            dsz = size_of('exec_desk')
            sx = min(1.2, max(.75, (seg - .05) / dsz.x)); sy = min(1.1, max(.7, depth / dsz.y))
            place('exec_desk', cx, cy, a, sx, sy)
        else:
            dsz = size_of('desk')
            place('desk', cx, cy, a, (seg - .04) / dsz.x, max(.75, depth / dsz.y))
        chair = Vector((cx, cy)) + f * (depth / 2 + .32)
        place('task_chair', chair.x, chair.y, a + pi + rnd.uniform(-.25, .25), remap={'Fabric': 'Task'})
        G.mark_rect(chair.x, chair.y, .65, .65, 0, G.block)
        top = .75
        back = Vector((cx, cy)) - f * (depth * .22)
        if rnd.random() < .6 or single:
            place('monitor', back.x, back.y, a, z=top, cat='Decor')
        else:
            p = Vector((cx, cy)) + f * .05; place('laptop', p.x, p.y, a + rnd.uniform(-.15, .15), z=top, cat='Decor')
        side = Vector((-f.y, f.x)) * (seg / 2 - .18)
        p = Vector((cx, cy)) + side - f * .1
        roll = rnd.random()
        if roll < .3: place('pot_small', p.x, p.y, 0, z=top, cat='Decor'); plant_small(p.x, p.y, top + .12, rnd)
        elif roll < .55 and single: place('table_lamp', p.x, p.y, rnd.uniform(0, 6), .8, .8, .8, z=top, cat='Decor')
        elif roll < .8: books_stack(p.x, p.y, top, rnd, sc)
    if single:
        cab_extras(P, G, sc, region, X, Y, a, depth, rnd)
    if sc['label'] == 'Commons' and n >= 3:
        LIGHTS_PENDANT.append(('pendant_linear', X, Y, a + pi / 2 if not horiz else 0, 1.0))

def plant_small(x, y, z, rnd):
    for i in range(7):
        ang = rnd.uniform(0, 6.28)
        leaf('Decor', 'Leaf', (x, y, z), (cos(ang), sin(ang), rnd.uniform(.4, 1.2)), .14, .07, .3)

def books_stack(x, y, z, rnd, sc):
    for i in range(rnd.randint(2, 4)):
        w, d, h = rnd.uniform(.17, .24), rnd.uniform(.12, .17), rnd.uniform(.02, .04)
        box('Decor', 'Book%d' % rnd.randrange(len(sc['books'])), x, y, z + h / 2, w, d, h, rnd.uniform(-.3, .3)); z += h

def cab_extras(P, G, sc, region, X, Y, a, depth, rnd):
    f = facing(a)
    # guests opposite the occupant
    g = Vector((X, Y)) - f * (depth / 2 + .5)
    for side in (-.36, .36):
        p = g + Vector((-f.y, f.x)) * side
        if G.free_rect(p.x, p.y, .55, .55, a, region['id']):
            place('meeting_chair', p.x, p.y, a, remap={'Fabric': 'Leather'} if sc['label'] != 'Commons' else {'Fabric': 'Accent'}); G.mark_rect(p.x, p.y, .6, .6, a, G.block)
    # credenza behind the occupant
    c = Vector((X, Y)) + f * (depth / 2 + .95)
    if G.free_rect(c.x, c.y, 1.7, .46, a, region['id']):
        place('credenza', c.x, c.y, a + pi, .9, 1.); G.mark_rect(c.x, c.y, 1.7, .5, a, G.block)
        run = Vector((cos(a), sin(a))); v_ = c - run * .5; b_ = c + run * .3
        place('vase', v_.x, v_.y, 0, z=.72, cat='Decor'); books_stack(b_.x, b_.y, .72, rnd, sc)
    rr = Vector((X, Y)) - f * .4
    rug(rr.x, rr.y, 2.4, 1.8, a)
    corner_plant(G, region, rnd, sc)

def corner_plant(G, region, rnd, sc):
    best = None
    for (i, j) in region['cells'][::7]:
        x, y = G.xy(i, j)
        if not G.free_rect(x, y, .55, .55, 0, region['id'], .05) or not G.clear_of_doors(x, y, .9, .9, 0): continue
        # prefer spots hugging two walls (corners)
        walls = sum(1 for di, dj in ((5, 0), (-5, 0), (0, 5), (0, -5)) if G.ok(i + di, j + dj) and G.block[j + dj][i + di])
        if best is None or walls > best[0]: best = (walls, x, y)
    if best and best[0] >= 2:
        plant(best[1], best[2], rnd.choice(sc['plants'])); G.mark_rect(best[1], best[2], .6, .6, 0, G.block)

def meeting(P, G, sc, it, region, rnd):
    k, x, y, w, h, n = it[:6]
    X, Y = P.xy(x + w / 2, y + h / 2); W, D = w / P.s, h / P.s
    long_x = W >= D; L = max(W, D); S = min(W, D)
    a = 0 if long_x else pi / 2
    ax_ = Vector((1, 0)) if long_x else Vector((0, 1))
    for cut in (0, .3, .6, .9, 1.2):
        ok = None
        for sh in ((0,) if cut == 0 else (cut / 2, -cut / 2)):
            c = Vector((X, Y)) + ax_ * sh
            if G.clear_of_doors(c.x, c.y, (L - cut + .2) if long_x else (S + 1.4), (S + 1.4) if long_x else (L - cut + .2), 0): ok = c; break
        if ok is not None:
            X, Y = ok.x, ok.y; L -= cut
            if long_x: W = L
            else: D = L
            break
    n = max(1, min(n, int(L / .75)))
    tsz = size_of('meeting_table')
    place('meeting_table', X, Y, a, L / tsz.x, max(.9, S / tsz.y))
    G.mark_rect(X, Y, W, D, 0, G.block, .1)
    for i in range(n):
        t = (i + .5) / n - .5
        for side in (-1, 1):
            off = Vector((t * L, side * (S / 2 + .34))) if long_x else Vector((side * (S / 2 + .34), -t * L))
            ca = (0 if side > 0 else pi) if long_x else (-pi / 2 if side < 0 else pi / 2)
            if long_x: ca = pi if side < 0 else 0
            if G.clear_of_doors(X + off.x, Y + off.y, .6, .6, 0): place('meeting_chair', X + off.x, Y + off.y, ca + rnd.uniform(-.12, .12))
    rug(X, Y, W + 1.5, D + 1.4) if long_x else rug(X, Y, W + 1.4, D + 1.5)
    LIGHTS_PENDANT.append((sc['pendant'] if sc['pendant'] != 'pendant_globe' else 'pendant_linear', X, Y, 0 if long_x else pi / 2, 1.0))
    if sc['pendant'] == 'pendant_dome':
        for t in (-.3, .3):
            LIGHTS_PENDANT.append(('pendant_dome', X + (t * L if long_x else 0), Y + (0 if long_x else t * L), 0, 1.0))
    # credenza / media on a short wall
    for sgn in (1, -1):
        c = Vector((X + sgn * (L / 2 + .95), Y)) if long_x else Vector((X, Y + sgn * (L / 2 + .95)))
        ca = (pi / 2 if sgn > 0 else -pi / 2) if long_x else (0 if sgn > 0 else pi)
        if G.free_rect(c.x, c.y, .5 if long_x else 1.6, 1.6 if long_x else .5, 0, region['id']):
            place('credenza', c.x, c.y, ca + pi, .85, 1.); place('vase', c.x, c.y, 0, z=.72, cat='Decor'); break
    corner_plant(G, region, rnd, sc)

def lounge(P, G, sc, X, Y, along_x, face, region, rnd, big=True):
    """Sofa centred at X,Y; face: unit vector the sofa looks toward."""
    a = atan2(face.x, -face.y)
    sofa = sc['lounge'][0]
    place(sofa, X, Y, a, .9 if not big else 1., 1.)
    ct = Vector((X, Y)) + face * 1.05
    place('coffee_table', ct.x, ct.y, 0, .9, .9); place('bowl', ct.x + .1, ct.y, 0, z=.41, cat='Decor'); books_stack(ct.x - .18, ct.y + .05, .41, rnd, sc)
    side = Vector((-face.y, face.x))
    for sgn in (-1, 1):
        p = Vector((X, Y)) + side * sgn * 1.38 + face * .05
        if G.free_rect(p.x, p.y, .5, .5, 0, region['id']):
            if sgn < 0: place('floor_lamp' if sc['label'] != 'Commons' else 'arc_lamp', p.x, p.y, a if sc['label'] != 'Commons' else atan2(-side.y, -side.x) * 0 + a + pi / 2, cat='Decor'); LAMPS.append((p.x, p.y, 1.45))
            else: place('side_table', p.x, p.y, 0)
    opp = Vector((X, Y)) + face * 2.1
    second = sc['lounge'][1]
    for sgn in ((-1, 1) if big else (0,)):
        p = opp + side * sgn * .5
        if G.free_rect(p.x, p.y, .8 if second == 'lounge_chair' else .6, .8 if second == 'lounge_chair' else .6, 0, region['id'], -.1):
            place(second, p.x, p.y, a + pi + sgn * .35, remap={'Fabric': 'Accent'} if second != 'pouf' else None); G.mark_rect(p.x, p.y, .85, .85, 0, G.block)
    rug(ct.x, ct.y, 3.0 if big else 2.4, 2.2, a)
    G.mark_rect(X, Y, 2.3, 1.0, a, G.block); G.mark_rect(ct.x, ct.y, 1.0, 1.0, 0, G.block)

def sofa_item(P, G, sc, it, region, rnd):
    k, x, y, w, h = it[:5]
    X, Y = P.xy(x + w / 2, y + h / 2); W, D = w / P.s, h / P.s
    along_x = W >= D
    to_c = Vector((region['cx'] - X, region['cy'] - Y))
    face = Vector((0, 1 if to_c.y > 0 else -1)) if along_x else Vector((1 if to_c.x > 0 else -1, 0))
    big = max(W, D) > 1.9 and region['area'] > 14
    run = Vector((1, 0)) if along_x else Vector((0, 1)); a = atan2(face.x, -face.y)
    for k in (0, .4, -.4, .8, -.8, 1.2, -1.2, 1.6, -1.6):
        p = Vector((X, Y)) + run * k; ct = p + face * 1.05
        if G.clear_of_doors(p.x, p.y, 2.3, 1.0, a) and G.clear_of_doors(ct.x, ct.y, 1.0, 1.0, 0):
            lounge(P, G, sc, p.x, p.y, along_x, face, region, rnd, big); return

def shelf_item(P, G, sc, it, region, rnd):
    k, x, y, w, h = it[:5]
    X, Y = P.xy(x + w / 2, y + h / 2); W, D = w / P.s, h / P.s
    along_x = W >= D; L = max(W, D)
    if not G.clear_of_doors(X, Y, W, D, 0): return
    # back against the nearer wall
    probe = [(0, .5), (0, -.5)] if along_x else [(.5, 0), (-.5, 0)]
    best = min(probe, key=lambda o: min(abs(px - (X + o[0])) + abs(py - (Y + o[1])) for (A, B, t, r) in SOLIDS for px, py in [((A.x + B.x) / 2, (A.y + B.y) / 2)]) if SOLIDS else 0)
    face = -Vector(best).normalized()
    a = atan2(face.x, -face.y)
    G.mark_rect(X, Y, W, D, 0, G.block, .05)
    near_window = any(min((Vector((X, Y, 0)) - A).length, (Vector((X, Y, 0)) - B).length) < L for A, B, r in WINDOWS)
    if sc['label'] == 'Club' or near_window or L < .8:
        n = max(1, round(L / 1.8)); seg = L / n
        for s in range(n):
            t = (s + .5) / n - .5; cx = X + (t * L if along_x else 0); cy = Y + (0 if along_x else t * L)
            place('credenza', cx, cy, a, (seg - .05) / 1.8, 1.)
            run = Vector((cos(a), sin(a))); l_ = Vector((cx, cy)) - run * .45; b_ = Vector((cx, cy)) + run * .35
            place('table_lamp' if s % 2 == 0 else 'vase', l_.x, l_.y, 0, .85, .85, .85, z=.72, cat='Decor'); books_stack(b_.x, b_.y, .72, rnd, sc)
    else:
        n = max(1, round(L / 1.2)); seg = L / n
        for s in range(n):
            t = (s + .5) / n - .5; cx = X + (t * L if along_x else 0); cy = Y + (0 if along_x else t * L)
            place('bookcase', cx, cy, a, (seg - .02) / 1.2, 1.)
            fill_shelves(cx, cy, a, seg - .06, rnd, sc)

def fill_shelves(cx, cy, a, width, rnd, sc):
    f = facing(a); side = Vector((-f.y, f.x))
    for level in range(5):
        z = .0625 + level * .39; u = -width / 2 + .03
        while u < width / 2 - .05:
            if rnd.random() < .14:
                obj = rnd.choice(['vase', 'bowl', 'sculpture', 'pot_small'])
                p = Vector((cx, cy)) + side * (u + .1)
                if obj in ('vase', 'sculpture') and level < 4 or obj in ('bowl', 'pot_small'):
                    place(obj, p.x, p.y, rnd.uniform(0, 6), .7, .7, .7, z=z, cat='Decor')
                u += .26; continue
            n = rnd.randint(5, 14)
            for _ in range(n):
                bw = rnd.uniform(.018, .045); bh = rnd.uniform(.2, .3)
                if u + bw > width / 2 - .03: break
                p = Vector((cx, cy)) + side * (u + bw / 2) + f * rnd.uniform(-.02, .02)
                box('Decor', 'Book%d' % rnd.randrange(len(sc['books'])), p.x, p.y, z + bh / 2, bw, .22, bh, a); u += bw + .002
            u += rnd.uniform(.05, .2)

def pantry(P, G, sc, it, region, rnd):
    k, x, y, w, h = it[:5]
    X, Y = P.xy(x + w / 2, y + h / 2); W, D = w / P.s, h / P.s
    along_x = W >= D; L = max(W, D, 1.2)
    a = 0 if along_x else pi / 2
    box('Furniture', 'Wood', X, Y, .44, L if along_x else .6, .6 if along_x else L, .86, 0)
    box('Furniture', 'Stone', X, Y, .89, (L + .02) if along_x else .62, .62 if along_x else (L + .02), .04, 0)
    place('coffee_machine', X - .2 if along_x else X, Y if along_x else Y - .2, a + pi, z=.91, cat='Decor')
    place('bowl', X + .3 if along_x else X, Y if along_x else Y + .3, 0, .7, .7, .7, z=.91, cat='Decor')
    G.mark_rect(X, Y, W + .1, D + .1, 0, G.block)

def wc(P, G, sc, it, region, rnd):
    """WC on the wall facing the door, vanity beside it or on a side wall; both face into the room."""
    pts = [G.xy(i, j) for i, j in region['cells']]
    x0 = min(p[0] for p in pts) - .02; x1 = max(p[0] for p in pts) + .02
    y0 = min(p[1] for p in pts) - .02; y1 = max(p[1] for p in pts) + .02
    box('Slab', 'Tile', (x0 + x1) / 2, (y0 + y1) / 2, .004, x1 - x0 + .1, y1 - y0 + .1, .008)
    # the door serving this room: nearest leaf centre to the room's outline
    def edge_gap(cx, cy): return max(x0 - cx, cx - x1, y0 - cy, cy - y1, 0)
    cand = [(edge_gap(d['centre'][0], -d['centre'][2]), d['centre'][0], -d['centre'][2]) for d in DOORS]
    cand = [c for c in cand if c[0] < .4]
    dx, dy = (min(cand)[1:] if cand else (region['cx'], y0 - 1))
    sides = {'x0': abs(dx - x0), 'x1': abs(dx - x1), 'y0': abs(dy - y0), 'y1': abs(dy - y1)}
    door = min(sides, key=sides.get)
    far = {'x0': 'x1', 'x1': 'x0', 'y0': 'y1', 'y1': 'y0'}[door]
    # frame: n points into the room from the far wall, e runs along it
    if far[0] == 'x':
        wall = x0 if far == 'x0' else x1; n = Vector((1 if far == 'x0' else -1, 0)); e = Vector((0, 1)); lo, hi, dl = y0, y1, dy
    else:
        wall = y0 if far == 'y0' else y1; n = Vector((0, 1 if far == 'y0' else -1)); e = Vector((1, 0)); lo, hi, dl = x0, x1, dx
    depth = (x1 - x0) if far[0] == 'x' else (y1 - y0)
    L = hi - lo; ang = atan2(n.x, -n.y)  # facing(ang) == n
    # washroom doors open outward, so the leaf never sweeps the fixtures
    ov = {'x0': (-1, 0), 'x1': (1, 0), 'y0': (0, -1), 'y1': (0, 1)}[door]
    for d in DOORS:
        if edge_gap(d['centre'][0], -d['centre'][2]) < .4: d['out'] = [ov[0], 0, -ov[1]]
    base = Vector((wall, 0)) if far[0] == 'x' else Vector((0, wall))
    def on_far(t, back):  # t along the wall, back = model's local +y extent
        p = base + n * (back + .02)
        return Vector((p.x, t)) if far[0] == 'x' else Vector((t, p.y))
    wsz = size_of('wc'); _, wlo, whi = proto('wc'); _, vlo, vhi = proto('vanity')
    door_low = dl < (lo + hi) / 2           # door sits towards the low end of the far wall's run
    tw = lo + .42 if not door_low else hi - .42   # WC tucked away from the door line
    p = on_far(tw, whi.y); place('wc', p.x, p.y, ang)
    G.mark_rect(p.x, p.y, .6, .8, ang, G.block)
    vw = vhi.x - vlo.x
    if L >= .84 + vw + .25:
        tv = hi - .2 - vw / 2 if not door_low else lo + .2 + vw / 2
        p = on_far(tv, vhi.y); place('vanity', p.x, p.y, ang)
    else:
        # side wall on the WC's opposite side, between the door swing and the WC
        s_low = door_low  # WC sits at the high end when the door is low, so the vanity takes the low side wall
        side_t = lo if s_low else hi; m = e if s_low else -e
        along = min(depth - 1.05, .55 + vw / 2 + .1)
        if along > vw / 2 + .05:
            c = base + n * along
            c = Vector((c.x, side_t)) if far[0] == 'x' else Vector((side_t, c.y))
            p = c + m * (vhi.y + .02); va = atan2(m.x, -m.y)
            place('vanity', p.x, p.y, va, .85 if depth < 2 else 1.)
def vignettes(P, G, sc, regions, rnd):
    """Fill free open space with designer vignettes, keeping circulation clear."""
    budget = {'Atelier': ['lounge', 'reading', 'reading'], 'Club': ['lounge', 'library', 'reading', 'reading'], 'Commons': ['lounge', 'commons', 'reading', 'lounge']}[sc['label']]
    opens = sorted([r for r in regions.values() if r['kind'] == 'open'], key=lambda r: -r['area'])
    # Large floors get more set pieces: roughly one per 35 m2 of open floor beyond the first 60 m2
    extra = int(max(0, sum(r['area'] for r in opens) - 60) / 22)
    cycle = ['bench', 'commons', 'bench', 'lounge', 'bench', 'library', 'reading', 'bench', 'commons', 'reading']
    budget = budget + [cycle[i % len(cycle)] for i in range(extra)] + ['planters'] * (extra // 3)
    for want in budget:
        size = {'lounge': (3.0, 3.2), 'reading': (1.4, 1.5), 'library': (2.6, .5), 'commons': (4.4, 2.6), 'bench': (4.7, 3.5), 'planters': (1.5, 1.5)}[want]
        best = None
        for r in opens:
            for (i, j) in r['cells'][::4]:
                x, y = G.xy(i, j)
                for a in (0, pi / 2):
                    w, d = size if a == 0 else size[::-1]
                    if not G.free_rect(x, y, w, d, 0, r['id']): continue
                    win = min([((Vector((x, y, 0)) - (A + B) / 2).length) for A, B, rm in WINDOWS] or [9])
                    wallnear = min([((Vector((x, y, 0)) - (A + B) / 2).length) for A, B, t, rm in SOLIDS] or [9])
                    score = -win if want in ('reading', 'lounge', 'bench') else (min(wallnear, 4) - win * .2 if want == 'planters' else -wallnear)
                    if best is None or score > best[0]: best = (score, x, y, a, r)
        if not best: continue
        _, x, y, a, r = best
        if want == 'lounge':
            face = Vector((0, -1)) if a == 0 else Vector((1, 0))
            # sofa back towards the nearest wall/window side
            back = Vector((x, y)) - face * 1.0
            lounge(P, G, sc, back.x, back.y, a == 0, face, r, rnd, True)
            G.mark_rect(x, y, *size, 0, G.block)
        elif want == 'reading':
            place('lounge_chair', x, y, rnd.uniform(-.6, .6) + pi, remap={'Fabric': 'Accent'} if sc['label'] != 'Atelier' else None)
            place('side_table', x + .62, y + .1, 0); place('floor_lamp', x - .55, y + .35, 0, cat='Decor'); LAMPS.append((x - .55, y + .35, 1.45))
            G.mark_rect(x, y, *size, 0, G.block)
        elif want == 'planters':
            for k2, (dx, dy, sz) in enumerate([(-.3, -.25, 1.15), (.35, -.1, .85), (0, .4, .7)]):
                plant(x + dx, y + dy, sc['plants'][k2 % len(sc['plants'])], sz)
            G.mark_rect(x, y, *size, 0, G.block)
        elif want == 'bench':
            ta = 0 if a == 0 else pi / 2
            for i in range(3):
                for sd in (-1, 1):
                    u = (i - 1) * 1.45; v = sd * .37
                    px, py = (x + u, y + v) if ta == 0 else (x + v, y + u)
                    da = (0 if sd > 0 else pi) + ta
                    place('desk', px, py, da)
                    f = facing(da); c = Vector((px, py)) + f * .67
                    place('task_chair', c.x, c.y, da + pi + rnd.uniform(-.2, .2), remap={'Fabric': 'Task'})
                    m = Vector((px, py)) - f * .15
                    if rnd.random() < .7: place('monitor', m.x, m.y, da, z=.75, cat='Decor')
                    else: place('laptop', m.x + f.x * .2, m.y + f.y * .2, da + rnd.uniform(-.15, .15), z=.75, cat='Decor')
                    if rnd.random() < .35: books_stack(px - f.y * .5, py + f.x * .5, .75, rnd, sc)
            if sc['label'] == 'Commons': LIGHTS_PENDANT.append(('pendant_linear', x, y, ta + pi / 2 if ta == 0 else 0, 1.0))
            G.mark_rect(x, y, *(size if a == 0 else size[::-1]), 0, G.block)
        elif want == 'library':
            place('bookcase', x, y, 0 if a == 0 else pi / 2, 2.0, 1.); fill_shelves(x, y, 0 if a == 0 else pi / 2, 2.3, rnd, sc)
            G.mark_rect(x, y, *(size if a == 0 else size[::-1]), 0, G.block)
        elif want == 'commons':
            ta = 0 if a == 0 else pi / 2
            place('communal_table', x, y, ta)
            for k2 in range(4):
                for sd in (-1, 1):
                    t = (k2 + .5) / 4 - .5
                    off = Vector((t * 3.2, sd * .78)) if ta == 0 else Vector((sd * .78, t * 3.2))
                    place('stool' if k2 % 2 else 'meeting_chair', x + off.x, y + off.y, (0 if sd > 0 else pi) if ta == 0 else (pi / 2 if sd < 0 else -pi / 2), remap={'Fabric': 'Accent'})
            LIGHTS_PENDANT.append(('pendant_globe', x - (.9 if ta == 0 else 0), y - (0 if ta == 0 else .9), 0, 1.0))
            LIGHTS_PENDANT.append(('pendant_globe', x + (.9 if ta == 0 else 0), y + (0 if ta == 0 else .9), 0, 1.0))
            G.mark_rect(x, y, *size, 0, G.block)
    for r in opens:
        for _ in range(2 if r['area'] > 20 else 1): corner_plant(G, r, rnd, sc)

def curtains(sc):
    for A, B, room in WINDOWS:
        u = (B - A); L = u.length; u.normalize(); n = Vector((-u.y, u.x, 0))
        mid = (A + B) / 2
        # inward side: test against the room polygon via the grid label
        inward = n
        if not inside_any(mid + n * .4): inward = -n
        panels = [(0, min(1.1, L * .3)), (L - min(1.1, L * .3), L)] if L > 2 else [(0, L * .4)]
        for s0, s1 in panels:
            vs = []; fs = []; k = max(6, int((s1 - s0) / .06))
            for i in range(k + 1):
                t = s0 + (s1 - s0) * i / k
                wob = sin(i * 1.7) * .035
                p = A + u * t + inward * (.14 + wob)
                vs += [(p.x, p.y, .02), (p.x, p.y, H - .04)]
                if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
            part('Decor', 'Sheer', vs, fs, room)
        p0 = A + inward * .14; p1 = B + inward * .14
        rod('Decor', 'Frame', (p0.x, p0.y, H - .05), (p1.x, p1.y, H - .05), .01, 6, room)

GRID = [None]
def inside_any(p):
    G = GRID[0]; i, j = G.ij(p.x, p.y)
    return G.ok(i, j) and isinstance(G.inside[j][i], int)

def art(sc, regions, G, rnd):
    picks = sc['art']; n = 0
    for A, B, t, room in SOLIDS:
        L = (B - A).length
        if L < 1.4: continue
        u = (B - A).normalized(); nrm = Vector((-u.y, u.x, 0)); mid = (A + B) / 2
        for side in (1, -1):
            p = mid + nrm * side * (t / 2 + .012)
            i, j = G.ij(p.x + nrm.x * side * .3, p.y + nrm.y * side * .3)
            if not G.ok(i, j) or not isinstance(G.inside[j][i], int): continue
            reg = regions[G.inside[j][i]]
            if reg['kind'] in ('wc', 'store'): continue
            # skip if a tall bookcase is in front
            q = mid + nrm * side * .4; qi, qj = G.ij(q.x, q.y)
            w = min(1.2, L * .5); h = w * 1.3 if rnd.random() < .5 else w * .75
            if w * 1.3 > 1.5: h = min(h, 1.1)
            a = atan2(u.y, u.x)
            box('Decor', 'Frame' if sc['label'] != 'Club' else 'Brass', p.x, p.y, 1.55, w + .06, .03, h + .06, a)
            c = p + nrm * side * .017
            hw = u * w / 2
            corners = [tuple(c - hw + Vector((0, 0, 1.55 - h / 2))), tuple(c + hw + Vector((0, 0, 1.55 - h / 2))), tuple(c + hw + Vector((0, 0, 1.55 + h / 2))), tuple(c - hw + Vector((0, 0, 1.55 + h / 2)))]
            if side < 0: corners = [corners[1], corners[0], corners[3], corners[2]]
            quad_obj(f'{room} Decor Art', 'Decor', 'Art%d' % picks[n % len(picks)], corners)
            n += 1
            if sc.get('felt') and L > 2.4:
                for k in range(3):
                    q = mid + u * (k - 1) * .62 + nrm * side * (t / 2 + .025)
                    if abs((k - 1) * .62) < w / 2 + .35: continue
                    box('Decor', 'Felt', q.x, q.y, 1.5, .5, .04, 1.2, a)
            if sc.get('panelling') and reg['kind'] in ('cabin', 'meeting'):
                m = int(L / .09)
                for k in range(m):
                    q = A + u * (L * (k + .5) / m) + nrm * side * (t / 2 + .02)
                    box('Decor', 'Wood', q.x, q.y, 1.25, .06, .03, 2.3, a)
            break

LIGHTS_PENDANT = []; LAMPS = []; LIGHTS = []
def ceiling_lights(P, G, sc, regions):
    col = sc['light']
    for r in regions.values():
        if r['kind'] == 'store': continue
        sp = 1.9 if r['kind'] != 'wc' else 9
        xs = [G.xy(i, j) for i, j in r['cells']]
        x0 = min(p[0] for p in xs); x1 = max(p[0] for p in xs); y0 = min(p[1] for p in xs); y1 = max(p[1] for p in xs)
        nx = max(1, round((x1 - x0) / sp)); ny = max(1, round((y1 - y0) / sp))
        for a in range(nx):
            for b in range(ny):
                x = x0 + (x1 - x0) * (a + .5) / nx; y = y0 + (y1 - y0) * (b + .5) / ny
                i, j = G.ij(x, y)
                if not (G.ok(i, j) and G.inside[j][i] == r['id']): continue
                if sc['label'] == 'Commons' and r['kind'] == 'open': continue
                rod('Ceiling', 'Frame', (x, y, H - .002), (x, y, H - .03), .055, 16, r['room'])
                rod('Ceiling', 'LED', (x, y, H - .03), (x, y, H - .032), .045, 16, r['room'])
                LIGHTS.append(dict(kind='down', pos=(x, y, H - .06), color=col, power=38 if r['kind'] != 'wc' else 25))
    for name, x, y, a, s in LIGHTS_PENDANT:
        drop = {'pendant_linear': 2.15, 'pendant_dome': 1.95, 'pendant_globe': 2.0}[name]
        sz = size_of(name)
        place(name, x, y, a, z=drop - .0, cat='Lighting')
        o = bpy.data.objects[f'{CUR[0]} Lighting {name}.{COUNT[name]:03d}']
        o.scale = (1, 1, (H - drop) / max(.01, sz.z))
        if name == 'pendant_linear':
            LIGHTS.append(dict(kind='linear', pos=(x, y, drop - .05), color=col, power=60, angle=a))
        else:
            LIGHTS.append(dict(kind='pendant', pos=(x, y, drop + .08), color=col, power=45))
    if sc['label'] == 'Commons':
        for r in regions.values():
            if r['kind'] != 'open': continue
            xs = [G.xy(i, j) for i, j in r['cells']]
            x0 = min(p[0] for p in xs); x1 = max(p[0] for p in xs); y0 = min(p[1] for p in xs); y1 = max(p[1] for p in xs)
            horiz = (x1 - x0) >= (y1 - y0)
            nx = max(1, round((x1 - x0) / (2.4 if horiz else 2.2))); ny = max(1, round((y1 - y0) / (2.2 if horiz else 2.4)))
            for a in range(nx):
                for b in range(ny):
                    x = x0 + (x1 - x0) * (a + .5) / nx; y = y0 + (y1 - y0) * (b + .5) / ny; i, j = G.ij(x, y)
                    if not (G.ok(i, j) and G.inside[j][i] == r['id']): continue
                    box('Ceiling', 'Frame', x, y, H - .45, 1.4 if horiz else .06, .06 if horiz else 1.4, .05, 0, r['room'])
                    box('Ceiling', 'LED', x, y, H - .476, 1.36 if horiz else .045, .045 if horiz else 1.36, .004, 0, r['room'])
                    for sgn in (-1, 1):
                        rod('Ceiling', 'Frame', (x + sgn * .6 * horiz, y + sgn * .6 * (not horiz), H - .43), (x + sgn * .6 * horiz, y + sgn * .6 * (not horiz), H), .003, 4, r['room'])
                    LIGHTS.append(dict(kind='linear', pos=(x, y, H - .5), color=col, power=55, angle=0 if horiz else pi / 2))
    for x, y, z in LAMPS:
        LIGHTS.append(dict(kind='lamp', pos=(x, y, z), color=(1, .78, .55), power=18))

def blender_lights(P):
    for i, L in enumerate(LIGHTS):
        if L['kind'] == 'linear':
            l = bpy.data.lights.new('L%d' % i, 'AREA'); l.shape = 'RECTANGLE'; l.size = 1.3; l.size_y = .06
        else:
            l = bpy.data.lights.new('L%d' % i, 'POINT'); l.shadow_soft_size = .05 if L['kind'] == 'down' else .12
        l.energy = L['power'] * (1.4 if L['kind'] == 'down' else 1.); l.color = L['color']
        o = bpy.data.objects.new('Light %d' % i, l); o.location = L['pos']
        if L['kind'] == 'linear': o.rotation_euler = (0, 0, L.get('angle', 0))
        coll('Lights').objects.link(o)

# ---------------------------------------------------------------- world, backdrop, sun
def world(sc, mood='day', sun_dir=Vector((0, 1, 0))):
    s = bpy.context.scene
    w = bpy.data.worlds.new('Sky'); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    try:
        sky = nt.nodes.new('ShaderNodeTexSky')
        for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'HOSEK_WILKIE'):
            try: sky.sky_type = t; break
            except Exception: pass
        sky.sun_elevation = math.radians(28 if mood == 'day' else 6)
        sky.sun_rotation = atan2(sun_dir.x, sun_dir.y)
        nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .32 if mood == 'day' else .2
    except Exception:
        bg.inputs[0].default_value = (.6, .72, .9, 1); bg.inputs[1].default_value = 1.
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.2 if mood == 'day' else 1.6; sun.angle = math.radians(1.5)
    sun.color = (1, .95, .88) if mood == 'day' else (1, .62, .35)
    so = bpy.data.objects.new('Sun', sun); coll('Lights').objects.link(so)
    el = math.radians(28 if mood == 'day' else 6)
    dvec = Vector((sun_dir.x * cos(el), sun_dir.y * cos(el), sin(el)))
    so.rotation_euler = (-dvec).to_track_quat('-Z', 'Y').to_euler()

def backdrop(centre):
    from PIL import Image, ImageDraw  # noqa: available when run via system python bridge only
    return None

def skyline(centre, radius=60):
    """Distant city ring seen through the glass in renders (not exported)."""
    rnd = random.Random(72); vs = []; fs = []
    n = 160
    for k in range(n):
        a0 = 2 * pi * k / n; a1 = 2 * pi * (k + 1) / n
        h = rnd.uniform(8, 38) * (1 if rnd.random() < .8 else 1.6); r = radius + rnd.uniform(-6, 10)
        base = -25
        p = [(centre.x + r * cos(a0), centre.y + r * sin(a0), base), (centre.x + r * cos(a1), centre.y + r * sin(a1), base),
             (centre.x + r * cos(a1), centre.y + r * sin(a1), base + h), (centre.x + r * cos(a0), centre.y + r * sin(a0), base + h)]
        i = len(vs); vs += p; fs.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new('Skyline'); me.from_pydata(vs, [], fs); me.update()
    m = bpy.data.materials.new('City'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value = (.32, .34, .37, 1); p['Roughness'].default_value = .8
    me.materials.append(m); o = bpy.data.objects.new('Skyline', me); coll('Backdrop').objects.link(o)
    g = bpy.data.meshes.new('Ground'); g.from_pydata([(centre.x - 200, centre.y - 200, -25), (centre.x + 200, centre.y - 200, -25), (centre.x + 200, centre.y + 200, -25), (centre.x - 200, centre.y + 200, -25)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new('Street'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.18, .19, .19, 1)
    g.materials.append(gm); coll('Backdrop').objects.link(bpy.data.objects.new('Ground', g))

# ---------------------------------------------------------------- build / export / render
def build(office, scheme):
    t0 = time.time()
    s = reset(); sc = SCHEMES[scheme]
    for L in (DOORS, OPENINGS, WINDOWS, SOLIDS, SEGMENTS, LIGHTS, LIGHTS_PENDANT, LAMPS): L.clear()
    PROTO.clear(); COUNT.clear(); COLL.clear(); BATCH.clear()
    materials(sc)
    d = load_spec(office); P = Plan(d)
    shell(P)
    G = Grid(P); GRID[0] = G
    regions = analyse(P, G)
    import zlib; rnd = random.Random(zlib.crc32((office + scheme).encode()))
    random.seed(72)
    for r in sorted(regions.values(), key=lambda r: r['kind'] != 'wc'):
        CUR[0] = r['room']
        for it in r['items']:
            k = it[0]
            if k == 'desk': desk_group(P, G, sc, it, r, rnd)
            elif k == 'meeting': meeting(P, G, sc, it, r, rnd)
            elif k == 'sofa': sofa_item(P, G, sc, it, r, rnd)
            elif k == 'shelf': shelf_item(P, G, sc, it, r, rnd)
            elif k == 'pantry': pantry(P, G, sc, it, r, rnd)
            elif k == 'wc': wc(P, G, sc, it, r, rnd)
            elif k == 'plant':
                X, Y = P.xy(it[1] + it[3] / 2, it[2] + it[4] / 2)
                if G.clear_of_doors(X, Y, .6, .6, 0): plant(X, Y, rnd.choice(sc['plants'])); G.mark_rect(X, Y, .6, .6, 0, G.block)
            elif k == 'column':
                X, Y = P.xy(it[1] + it[3] / 2, it[2] + it[4] / 2); box('Core', 'Plaster', X, Y, H / 2, it[3] / P.s, it[4] / P.s, H)
    # non-office rooms (full floor): core furniture from the brochure items
    for it in d['items']:
        k = it[0]
        if k in ('Stair', 'RearStair', 'Parking', 'column') and len(it) > 5:
            x, y, w, h = [v / P.s for v in it[1:5]]; X, Y = x + w / 2, -y - h / 2; CUR[0] = it[-1]
            if k == 'column': box('Core', 'Plaster', X, Y, H / 2, w, h, H)
            elif k == 'Parking':
                for t in [.11, .315, .685, .89]: box('Core', 'Frame', X, -y - h * t, .09, w * .88, h * .18, .18)
            else:
                for i in range(10):
                    for jj in range(2): box('Core', 'Stone', x + w * (.26 + .48 * jj), -y - h * (.24 + .074 * i), .07 + .14 * (i if jj else 19 - i), w * .46, h * .074, .14)
    CUR[0] = next(iter(d['rooms']))
    vignettes(P, G, sc, regions, rnd)
    curtains(sc)
    art(sc, regions, G, rnd)
    ceiling_lights(P, G, sc, regions)
    flush()
    blender_lights(P)
    print(f'built {office}/{scheme} in {time.time() - t0:.1f}s · regions', {r["id"]: (r["kind"], round(r["area"], 1)) for r in regions.values()}, flush=True)
    return P, G, regions, sc

def out(kind, office, scheme, ext):
    p = HERE / kind; p.mkdir(exist_ok=True); return p / f'{office}-{scheme}.{ext}'

def export(office, scheme, sc):
    s = bpy.context.scene
    for o in s.objects: o.select_set(False)
    keep = [o for o in s.objects if o.type == 'MESH' and not any(c.name == 'Backdrop' for c in o.users_collection)]
    for o in keep: o.select_set(True)
    # glTF has no transmission in the web path; glass reads as tinted alpha
    MATS['Glass'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0
    path = out('exports', office, scheme, 'glb')
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                              export_image_format='WEBP', export_image_quality=82, export_extras=False)
    MATS['Glass'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1
    cams = json.loads((ROOT / 'cameras' / (office + '.json')).read_text())
    meta = dict(office=office, scheme=scheme, label=sc['label'], doors=DOORS, keys=cams['keys'],
                lights=[dict(kind=L['kind'], position=[L['pos'][0], L['pos'][2], -L['pos'][1]], color=list(L['color']), power=L['power']) for L in LIGHTS],
                bytes=path.stat().st_size)
    out('meta', office, scheme, 'json').write_text(json.dumps(meta, indent=1))
    print('exported', path.name, round(path.stat().st_size / 1e6, 2), 'MB', len(DOORS), 'doors', len(LIGHTS), 'lights', flush=True)

def cam_from_key(k, lens_scale=1.):
    p = k['position']; t = k['target']
    loc = Vector((p[0], -p[2], p[1])); tgt = Vector((t[0], -t[2], t[1]))
    return loc, tgt, k['verticalFOV']

def render(office, scheme, sc, P, quality='quick', shots=('hero',)):
    s = bpy.context.scene
    keys = json.loads((ROOT / 'cameras' / (office + '.json')).read_text())['keys']
    xs = [P.xy(*p)[0] for poly in P.d['rooms'].values() for p in poly]; ys = [P.xy(*p)[1] for poly in P.d['rooms'].values() for p in poly]
    centre = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0))
    win = sorted(WINDOWS, key=lambda w: -(w[1] - w[0]).length)
    sun_dir = Vector((0, 1, 0))
    if win:
        A, B, _ = win[0]; m = (A + B) / 2; sun_dir = (m - centre); sun_dir.z = 0; sun_dir.normalize()
    world(sc, 'day', sun_dir); skyline(centre)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera = cam
    s.cycles.samples = 24 if quality == 'quick' else 64; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 16; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02 if quality != 'quick' else .06
    s.view_settings.exposure = .3
    W = 720 if quality == 'quick' else 1440
    res = {}
    for shot in shots:
        ceil_hidden = shot in ('plan', 'iso')
        for o in s.objects:
            if o.type == 'MESH': o.hide_render = ceil_hidden and (' Ceiling ' in o.name or ' Lighting ' in o.name or o.name in ('Skyline', 'Ground'))
        cam.data.type = 'PERSP'
        if shot in ('hero', 'hero2'):
            dg = bpy.context.evaluated_depsgraph_get(); cands = []
            for k in keys:
                if k['position'][1] > 2.4 or k['label'] == 'Enquiry': continue
                loc, tgt, fov = cam_from_key(k); loc.z = 1.45
                base = tgt - loc; base.z = 0; base.normalize()
                for turn in (-.6, -.3, 0, .3, .6):
                    d = Vector((base.x * cos(turn) - base.y * sin(turn), base.x * sin(turn) + base.y * cos(turn), 0))
                    dists = []
                    for off in (-.45, -.2, 0, .2, .45):
                        r = Vector((d.x * cos(off) - d.y * sin(off), d.x * sin(off) + d.y * cos(off), -.05))
                        hit = s.ray_cast(dg, loc, r)
                        dists.append((hit[1] - loc).length if hit[0] else 30)
                    score = min(min(dists), 6) * 2 + sum(min(x, 14) for x in dists) / 5 - abs(turn)
                    cands.append((score, k['label'], loc.copy(), d))
            cands.sort(key=lambda c: -c[0])
            pick = cands[0] if shot == 'hero' else next((c for c in cands if c[1] != cands[0][1]), cands[min(1, len(cands) - 1)])
            _, lab, loc, d = pick
            tgt = loc + d * 3 + Vector((0, 0, -.15))
            cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(58)
            s.render.resolution_x = W; s.render.resolution_y = int(W * .625)
            print('camera', shot, lab, round(pick[0], 2), flush=True)
        elif shot == 'iso':
            span = max(max(xs) - min(xs), max(ys) - min(ys))
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = span * 1.25
            cam.location = centre + Vector((.55, -.75, .95)).normalized() * 60
            cam.rotation_euler = (centre - cam.location).to_track_quat('-Z', 'Y').to_euler()
            s.render.resolution_x = W; s.render.resolution_y = int(W * .75)
        elif shot == 'plan':
            span = max(max(xs) - min(xs), max(ys) - min(ys))
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = span * 1.08
            cam.location = centre + Vector((0, 0, 40)); cam.rotation_euler = (0, 0, 0)
            s.render.resolution_x = W; s.render.resolution_y = int(W * (max(ys) - min(ys) + .8) / (span * 1.08))
        if quality != 'quick':
            s.cycles.samples = 28 if shot in ('plan', 'iso') else 48
            if shot in ('plan', 'iso'):
                k = 1100 / s.render.resolution_x; s.render.resolution_x = 1100; s.render.resolution_y = int(s.render.resolution_y * k)
        s.render.film_transparent = ceil_hidden; s.render.image_settings.color_mode = 'RGBA' if ceil_hidden else 'RGB'
        s.render.filepath = str(out('renders', office, scheme + '-' + shot, 'png'))
        t = time.time(); bpy.ops.render.render(write_still=True)
        res[shot] = round(time.time() - t, 1)
        print('render', shot, res[shot], 's', flush=True)
    return res

def audit_doors(office, scheme):
    """List furnishing that stands in a door's swing or its 0.9 m approach on either side."""
    import numpy as np
    bpy.context.view_layer.update()  # objects made through bpy.data carry no world matrix until the scene updates
    hits = []
    pieces = [o for c in ('Furniture', 'Decor') if c in COLL for o in COLL[c].objects if o.type == 'MESH' and 'Rug' not in o.name]
    pts = {}
    for o in pieces:
        me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        M = np.array(o.matrix_world); w = v @ M[:3, :3].T + M[:3, 3]
        pts[o.name] = w[(w[:, 2] > .05) & (w[:, 2] < .9)]
    walls = np.array([[A[0], A[1], B[0], B[1]] for A, B, typ, door, win, key in SEGMENTS if not door])
    def seen_from(c, q):  # True where the straight line c->q crosses no wall
        if not len(q) or not len(walls): return np.ones(len(q), bool)
        p1 = np.asarray(c)[None, None, :]; p2 = q[:, None, :]; a = walls[None, :, :2]; b = walls[None, :, 2:]
        def cr(o, u, v): return (u[..., 0] - o[..., 0]) * (v[..., 1] - o[..., 1]) - (u[..., 1] - o[..., 1]) * (v[..., 0] - o[..., 0])
        d1 = cr(a, b, p1); d2 = cr(a, b, p2); d3 = cr(p1, p2, a); d4 = cr(p1, p2, b)
        hit = (d1 * d2 < -1e-9) & (d3 * d4 < -1e-9)
        return ~hit.any(axis=1)
    for d in DOORS:
        h = np.array([d['hinge'][0], -d['hinge'][2]]); ax = np.array([d['axis'][0], -d['axis'][2]]); nr = np.array([d['normal'][0], -d['normal'][2]])
        for name, w in pts.items():
            if not len(w): continue
            r = w[:, :2] - h; u = r @ ax; n = r @ nr
            band = (u > .03) & (u < d['width'] - .03)
            if 'out' in d:  # outward-opening: the sweep outside, and only the leaf line inside
                sg = 1 if np.array([d['out'][0], -d['out'][2]]) @ nr > 0 else -1
                m = band & (n * sg > -.15) & (n * sg < 1.2)
            else:
                m = band & (np.abs(n) < 1.2)
            sel = w[m, :2]
            for sgn in (1, -1):
                side = sel[((sel - h) @ nr) * sgn > 0]
                k = int(seen_from(h + ax * d['width'] / 2 + nr * sgn * .15, side).sum())
                if k > 2: hits.append((d['name'], name, k))
    for k, (A, B) in enumerate(OPENINGS):
        h = np.array([A.x, A.y]); ax = np.array([(B - A).x, (B - A).y]); L = np.linalg.norm(ax); ax = ax / L; nr = np.array([-ax[1], ax[0]])
        for name, w in pts.items():
            if not len(w): continue
            r = w[:, :2] - h; u = r @ ax; n = r @ nr
            sel = w[(u > .05) & (u < L - .05) & (np.abs(n) < 1.0), :2]
            for sgn in (1, -1):
                side = sel[((sel - h) @ nr) * sgn > 0]
                c = int(seen_from(h + ax * L / 2 + nr * sgn * .15, side).sum())
                if c > 2: hits.append((f'Opening {k + 1}', name, c))
    chairs = [o.matrix_world.translation.xy for o in COLL['Furniture'].objects if 'task_chair' in o.name]
    bad = 0; lap = [o for o in COLL['Decor'].objects if '.laptop' in o.name or ' laptop.' in o.name]
    for o in lap:
        p = o.matrix_world.translation.xy; c = min(chairs, key=lambda q: (q - p).length)
        front = (o.matrix_world.to_3x3() @ Vector((0, -1, 0))).xy
        if front.dot(c - p) <= 0: bad += 1
    print('SEATS', sum(1 for o in COLL['Furniture'].objects if 'task_chair' in o.name or 'meeting_chair' in o.name), flush=True)
    print('LAPTOPS', len(lap), 'facing away', bad, flush=True)
    hosts = [o for o in COLL['Furniture'].objects if o.type == 'MESH' and any(k in o.name for k in ('bookcase', 'credenza', 'desk', 'table', 'exec'))]
    boxes = []
    for o in hosts:
        M = o.matrix_world.inverted(); bb = [Vector(c) for c in o.bound_box]
        boxes.append((M, Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))) - Vector((.03, .03, .03)), Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb))) + Vector((.03, .03, .35))))
    loose = 0; total = 0
    for o in COLL['Decor'].objects:
        if ' Book' not in o.name: continue
        for v in list(o.data.vertices)[::8]:
            total += 1; w = o.matrix_world @ v.co
            if not any(all(lo[i] <= (M @ w)[i] <= hi[i] for i in range(3)) for M, lo, hi in boxes):
                loose += 1; near = min(hosts, key=lambda h: (h.matrix_world.translation - w).length); print('  loose book', tuple(round(c, 2) for c in w), near.name, flush=True)
    print('BOOKS', total, 'samples', loose, 'off any surface', flush=True)
    print('AUDIT', office, scheme, len(DOORS), 'doors', len(OPENINGS), 'openings', len(hits), 'blockers', flush=True)
    for h_ in hits: print('  ', *h_, flush=True)
    return hits

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'audit':
        for office in args[1].split(','):
            for scheme in args[2].split(','):
                build(office, scheme); audit_doors(office, scheme)
    if args and args[0] == 'build':
        office, scheme = args[1], args[2]
        P, G, regions, sc = build(office, scheme)
        if '--no-export' not in args: export(office, scheme, sc)
        bpy.ops.wm.save_as_mainfile(filepath=str(out('blender', office, scheme, 'blend')))
        if '--render' in args:
            q = args[args.index('--render') + 1]
            shots = args[args.index('--shots') + 1].split(',') if '--shots' in args else ('hero',)
            render(office, scheme, sc, P, q, shots)
