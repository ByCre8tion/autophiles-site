import bpy, bmesh, math, os
from mathutils import Vector
OUT = os.path.dirname(os.path.abspath(__file__))
# Squarebody Syndicate expansion tuck box: poker deck tuck, 2.6 x 3.6 x 0.8 in
W, H, D = 2.6, 3.6, 0.8
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.samples = 32; scene.cycles.device = 'CPU'
scene.render.resolution_x = 1200; scene.render.resolution_y = 1200
scene.view_settings.view_transform = 'Standard'

def mat_image(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    return m
def mat_color(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m

m_front = mat_image('front', os.path.join(OUT, 'exp_front.png'))
m_side = mat_image('side', os.path.join(OUT, 'exp_side.png'))
m_top = mat_image('top', os.path.join(OUT, 'exp_top.png'))

x0, x1 = -W/2, W/2; y0, y1 = -D/2, D/2; z0, z1 = 0, H
V = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
# faces: front (-y), back (+y), left (-x), right (+x), top (+z), bottom (-z)
F = [(0,1,5,4),(2,3,7,6),(3,0,4,7),(1,2,6,5),(4,5,6,7),(3,2,1,0)]
mats = [m_front, m_side, m_top]
FM = [0,0,1,1,2,2]
UV = [
 [(0,0),(1,0),(1,1),(0,1)],   # front
 [(0,0),(1,0),(1,1),(0,1)],   # back (same art, mirrored is fine)
 [(1,0),(0,0),(0,1),(1,1)],   # left
 [(0,0),(1,0),(1,1),(0,1)],   # right
 [(0,0),(1,0),(1,1),(0,1)],   # top
 [(0,0),(1,0),(1,1),(0,1)],   # bottom
]
me = bpy.data.meshes.new('exp'); me.from_pydata(V, [], F); me.update()
for m in mats: me.materials.append(m)
uvl = me.uv_layers.new(name='UVMap')
for pi, poly in enumerate(me.polygons):
    poly.material_index = FM[pi]
    for li, lo in enumerate(poly.loop_indices): uvl.data[lo].uv = UV[pi][li]
ob = bpy.data.objects.new('Expansion', me); bpy.context.collection.objects.link(ob)
bm = bmesh.new(); bm.from_mesh(me)
for f in bm.faces:
    c = f.calc_center_median(); out = Vector((c.x, c.y, c.z - H/2))
    if f.normal.dot(out) < 0: f.normal_flip()
bm.to_mesh(me); bm.free()
bev = ob.modifiers.new('bevel', 'BEVEL'); bev.width = 0.025; bev.segments = 3

bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; g.data.materials.append(mat_color('grey', (0.55,0.55,0.55)))
for loc, e, sz in [((5,-6,8),700,5),((-6,3,6),400,6),((0,7,4),200,5)]:
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.data.energy = e; L.data.size = sz
    L.rotation_euler = Vector(loc).to_track_quat('Z','Y').to_euler()
world = bpy.data.worlds.new('W'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.6,0.6,0.62,1); world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6

def cam(loc, target, lens, name):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.name = name; c.data.lens = lens
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z','Y').to_euler(); scene.camera = c
def render(p): scene.render.filepath = p; bpy.ops.render.render(write_still=True); print('wrote', p)

cam((4.5, -7, 4.5), (0,0,H/2), 70, 'c1'); render(os.path.join(OUT, 'expansion_standing_34.png'))
cam((0.01, -9, 2.2), (0,0,H/2), 80, 'c2'); render(os.path.join(OUT, 'expansion_front.png'))
ob.rotation_euler = (math.radians(-90), 0, 0); ob.location = (0, 0, 0); ob.location.z = 0  # lying flat face up
# after rotation, the front (-y) faces +z and box extends from z=0..D? front was at y=-D/2; rotate -90 about x maps y->z: (-y) -> +z... adjust position
ob.location.z = D/2 + 0  # center the slab so bottom sits at 0
ob.location.z = 0; ob.location.y = -H/2
cam((5, -7, 7), (0, 0, 0.4), 60, 'c3'); render(os.path.join(OUT, 'expansion_flat_34.png'))
cam((0.01, -0.01, 12), (0, 0, 0), 55, 'c4'); render(os.path.join(OUT, 'expansion_flat_top.png'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'expansion.blend'))
