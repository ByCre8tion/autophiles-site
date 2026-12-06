import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
DIE = os.path.join(OUT, 'dieline.png')
CARD = os.path.join(OUT, 'cardback.png')
W, D, H = 2.75, 8.25, 2.0          # width (x), length (y), depth (z) in inches
T = 0.06                            # board thickness
IMGW, IMGH = 898, 1585
# dieline panel pixel boxes (x0,y0,x1,y1), y measured from top of image
FRONT = (256, 252, 638, 1336)
LEFT  = (0, 252, 256, 1336)
RIGHT = (638, 252, 898, 1336)
TOP   = (256, 0, 638, 252)
BOT   = (256, 1336, 638, 1585)

def uv(px, py):
    return (px / IMGW, 1 - py / IMGH)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = 'CPU'
scene.render.resolution_x = 1200
scene.render.resolution_y = 1200
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'

def mat_image(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.75
    return m

def mat_color(name, rgb, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m

NAVY = (0.012, 0.025, 0.05)
m_die = mat_image('dieline', DIE)
m_navy = mat_color('navy', NAVY)
m_cream = mat_color('cream', (0.9, 0.86, 0.78), 0.9)
m_card = mat_image('card', CARD) if os.path.exists(CARD) else mat_color('card', (0.05, 0.3, 0.55))

def add_mesh(name, verts, faces, uvs, mats, face_mat):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for m in mats: me.materials.append(m)
    uvl = me.uv_layers.new(name='UVMap')
    for pi, poly in enumerate(me.polygons):
        poly.material_index = face_mat[pi]
        for li, loop_index in enumerate(poly.loop_indices):
            uvl.data[loop_index].uv = uvs[pi][li]
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob

def lid(name='Lid'):
    # lid as 5 outer panels (quads), each with its own UV rectangle from the dieline.
    x0, x1 = -W/2, W/2; y0, y1 = -D/2, D/2; z0, z1 = H - 0.0, H  # z1 top, walls go down to 0.1
    zb = 0.10
    V = []; F = []; U = []; FM = []
    def quad(p, uvrect, flip=False):
        i = len(V); V.extend(p); F.append((i, i+1, i+2, i+3))
        (a, b, c, d) = uvrect
        U.append([uv(a, d), uv(c, d), uv(c, b), uv(a, b)] if not flip else [uv(c, b), uv(a, b), uv(a, d), uv(c, d)])
        FM.append(0)
    # TOP face: image front panel; image top of panel (TOP wall side) maps to +y end
    i = len(V); V.extend([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]); F.append((i, i+1, i+2, i+3))
    fx0, fy0, fx1, fy1 = FRONT
    U.append([uv(fx0, fy1), uv(fx1, fy1), uv(fx1, fy0), uv(fx0, fy0)]); FM.append(0)
    # +y short wall (TOP flap): crease at image y=252 (bottom of TOP box), rim at y=0
    i = len(V); V.extend([(x1, y1, z1), (x0, y1, z1), (x0, y1, zb), (x1, y1, zb)]); F.append((i, i+1, i+2, i+3))
    tx0, ty0, tx1, ty1 = TOP
    U.append([uv(tx0, ty0), uv(tx1, ty0), uv(tx1, ty1), uv(tx0, ty1)]); FM.append(0)
    # -y short wall (BOT flap): crease at image y=1336, rim at 1585
    i = len(V); V.extend([(x0, y0, z1), (x1, y0, z1), (x1, y0, zb), (x0, y0, zb)]); F.append((i, i+1, i+2, i+3))
    bx0, by0, bx1, by1 = BOT
    U.append([uv(bx0, by0), uv(bx1, by0), uv(bx1, by1), uv(bx0, by1)]); FM.append(0)
    # -x long wall (LEFT flap): crease at image x=256, rim at x=0; image y runs along box y (top of image = +y)
    i = len(V); V.extend([(x0, y1, z1), (x0, y0, z1), (x0, y0, zb), (x0, y1, zb)]); F.append((i, i+1, i+2, i+3))
    lx0, ly0, lx1, ly1 = LEFT
    U.append([uv(lx0, ly1), uv(lx0, ly0), uv(lx1, ly0), uv(lx1, ly1)]); FM.append(0)
    # +x long wall (RIGHT flap): crease at x=638, rim at 898
    i = len(V); V.extend([(x1, y0, z1), (x1, y1, z1), (x1, y1, zb), (x1, y0, zb)]); F.append((i, i+1, i+2, i+3))
    rx0, ry0, rx1, ry1 = RIGHT
    U.append([uv(rx1, ry0), uv(rx1, ry1), uv(rx0, ry1), uv(rx0, ry0)]); FM.append(0)
    ob = add_mesh(name, V, F, U, [m_die], FM)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for f in bm.faces:
        c = f.calc_center_median(); out = Vector((c.x, c.y, c.z - H/2))
        if f.normal.dot(out) < 0: f.normal_flip()
    bm.to_mesh(ob.data); bm.free()
    # give it thickness
    mod = ob.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = T; mod.offset = -1
    mod.use_rim = True; mod.material_offset = 1; mod.material_offset_rim = 1
    ob.data.materials.append(m_cream)
    bev = ob.modifiers.new('bevel', 'BEVEL'); bev.width = 0.03; bev.segments = 3
    return ob

def base(name='Base'):
    w, d, h = W - 2*T - 0.02, D - 2*T - 0.02, H - 0.05
    bpy.ops.mesh.primitive_cube_add(size=1); ob = bpy.context.object; ob.name = name
    ob.scale = (w/2, d/2, h/2); ob.location = (0, 0, h/2)
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(m_navy)
    mod = ob.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = T; mod.offset = -1
    # open top: delete top face
    bm = bmesh.new(); bm.from_mesh(ob.data)
    top = [f for f in bm.faces if f.normal.z > 0.9]
    bmesh.ops.delete(bm, geom=top, context='FACES'); bm.to_mesh(ob.data); bm.free()
    bev = ob.modifiers.new('bevel', 'BEVEL'); bev.width = 0.03; bev.segments = 3
    return ob

def cards(name='Cards', count=110, z0=0.1):
    # a stack of poker cards standing on edge along y inside the tray, back facing +y end
    cw, ch, ct = 2.5, 3.5, 0.012
    # cards lie flat? In a long box 8.25 long, cards stand on their long edge? 3.5 tall > 2 in depth, so they lie flat in a long stack? Real CAH: cards stand on edge along the length. 2.5 wide fits 2.75; 3.5 tall exceeds 2.0 depth, so they lie flat stacked: 110*0.012=1.3 in tall. Use flat stack of poker cards, two stacks end to end.
    objs = []
    for s in range(2):
        bpy.ops.mesh.primitive_cube_add(size=1); ob = bpy.context.object; ob.name = f'{name}{s}'
        stack_h = count/2 * ct
        ob.scale = (cw/2, ch/2, stack_h/2); ob.location = (0, (-1 if s == 0 else 1) * (ch/2 + 0.15), z0 + stack_h/2)
        bpy.ops.object.transform_apply(scale=True)
        me = ob.data; me.materials.append(m_card); me.materials.append(m_cream)
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            poly.material_index = 0 if poly.normal.z > 0.9 else 1
            if poly.normal.z > 0.9:
                for li, lo in enumerate(poly.loop_indices):
                    v = me.vertices[me.loops[lo].vertex_index].co
                    uvl.data[lo].uv = ((v.x + cw/2) / cw, (v.y - ob.location.y + ch/2) / ch) if False else ((v.x/cw + 0.5), ((v.y)/ch + 0.5))
        objs.append(ob)
    return objs

def light_and_ground():
    bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; g.name = 'Ground'
    g.data.materials.append(mat_color('grey', (0.55, 0.55, 0.55), 0.9))
    for loc, e, sz in [((6, -6, 9), 900, 6), ((-7, 4, 7), 500, 7), ((0, 8, 4), 250, 5)]:
        bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object
        L.data.energy = e; L.data.size = sz
        L.rotation_euler = (Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    world = bpy.data.worlds.new('W'); scene.world = world; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.6, 0.6, 0.62, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6

def cam(loc, target=(0, 0, 1), lens=60, name='cam'):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.name = name
    c.data.lens = lens
    d = Vector(target) - Vector(loc); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = c; return c

def render(path):
    scene.render.filepath = path; bpy.ops.render.render(write_still=True); print('wrote', path)

light_and_ground()
L = lid(); B = base(); C = cards()
views = {}
# 1 closed box lying flat, three quarter
views['closed_34'] = dict(loc=(9, -11, 8), target=(0, 0, 0.8), lens=60)
# 2 closed, top down
views['closed_top'] = dict(loc=(0.01, -0.01, 18), target=(0, 0, 0), lens=50)
# 3 closed, long side straight on
views['closed_side'] = dict(loc=(14, 0, 2.5), target=(0, 0, 1), lens=70)
# 4 closed, short end three quarter
views['closed_end'] = dict(loc=(5, -12, 5), target=(0, 0, 1), lens=60)
for k, v in views.items():
    cam(**v, name=k); render(os.path.join(OUT, f'starter_{k}.png'))
# 5 standing on end (rotate everything)
for ob in (L, B) + tuple(C):
    ob.rotation_euler = (math.radians(90), 0, 0); ob.location.z += D/2
    ob.location.y = 0
cam((11, -9, 6), (0, 0, D/2), 60, 'stand_34'); render(os.path.join(OUT, 'starter_standing_34.png'))
cam((0.01, -16, 4.2), (0, 0, D/2), 70, 'stand_front'); render(os.path.join(OUT, 'starter_standing_front.png'))
# 6 lid off: reset, move lid beside base
for ob in (L, B) + tuple(C):
    ob.rotation_euler = (0, 0, 0); ob.location = (0, 0, 0)
L.location = (-W - 0.8, 0, 0); L.rotation_euler = (0, 0, 0)
cam((7, -13, 9), (-1.5, 0, 0.5), 55, 'open_34'); render(os.path.join(OUT, 'starter_open_34.png'))
cam((-1.5, -0.01, 19), (-1.5, 0, 0), 50, 'open_top'); render(os.path.join(OUT, 'starter_open_top.png'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'starter_deck.blend'))
