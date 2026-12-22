"""Blender script: render a plant model into an impostor strip (N views around it).

Run: blender -b -P tools/render_trees.py -- model.gltf out_prefix frames size
Writes out_prefix_k.png for each view and out_prefix.json with the model's size in metres.
"""
import bpy, sys, math, json
import numpy as np
from mathutils import Vector

gltf, out, frames, size = sys.argv[sys.argv.index('--') + 1:][:4]
frames, size = int(frames), int(size)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=gltf)
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in meshes:
    m = o.evaluated_get(dg).to_mesh()
    co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world, np.float32)
    co = co @ M[:3, :3].T + M[:3, 3]
    if len(co) > 400000: co = co[:: len(co) // 400000 + 1]
    pts.append(co)
    o.evaluated_get(dg).to_mesh_clear()
P = np.concatenate(pts)
z0, z1 = float(P[:, 2].min()), float(P[:, 2].max())
# trunk centre: mean of the lowest 3% of points
low = P[P[:, 2] < z0 + (z1 - z0) * .03]
cx, cy = float(low[:, 0].mean()), float(low[:, 1].mean())
R = float(np.quantile(np.hypot(P[:, 0] - cx, P[:, 1] - cy), .995)) * 1.03
H = (z1 - z0) * 1.02
W = 2 * R
print('size', W, H)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.transparent_max_bounces = 24
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = size
sc.render.resolution_y = max(64, min(size * 2, round(size * H / W)))
sc.render.resolution_percentage = 100

world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.9, 0.93, 1.0, 1); bg.inputs[1].default_value = 0.9

target = bpy.data.objects.new('t', None); sc.collection.objects.link(target); target.location = (cx, cy, z0 + H / 2)
cam_data = bpy.data.cameras.new('c'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = max(W, H); cam_data.clip_end = 10000
cam = bpy.data.objects.new('c', cam_data); sc.collection.objects.link(cam); sc.camera = cam
con = cam.constraints.new('TRACK_TO'); con.target = target; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
sun_data = bpy.data.lights.new('s', 'SUN'); sun_data.energy = 2.2; sun_data.angle = .2
sun = bpy.data.objects.new('s', sun_data); sc.collection.objects.link(sun)
D = max(W, H) * 4
info = {'w': W, 'h': H, 'frames': frames}
for k in range(frames):
    a = 2 * math.pi * k / frames
    cam.location = (cx + D * math.sin(a), cy - D * math.cos(a), z0 + H / 2)
    # light from above and a little to the camera's left, so every view is lit alike
    la = a - .7
    sun.rotation_euler = (math.radians(40), 0, la)
    sc.render.filepath = f'{out}_{k}.png'
    bpy.ops.render.render(write_still=True)
json.dump(info, open(out + '.json', 'w'))
