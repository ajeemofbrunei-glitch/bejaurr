"""Blender script: render a walking person into an impostor sheet: V views around it (columns) by F walk frames (rows).

Run: blender -b -P tools/render_people.py -- model.glb out_prefix views frames width
Writes out_prefix_f{f}_v{v}.png and out_prefix.json (size in metres, views, frames).
The person faces -Y in Blender (glTF +Z forward); view 0 looks at the front, views go round towards the person's left.
"""
import bpy, sys, math, json
import numpy as np

glb, out, views, frames, width = sys.argv[sys.argv.index('--') + 1:][:5]
views, frames, width = int(views), int(frames), int(width)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene
arms = [o for o in sc.objects if o.type == 'ARMATURE']
acts = list(bpy.data.actions)
print('actions', [a.name for a in acts])
walk = next((a for a in acts if 'walk' in a.name.lower()), acts[0] if acts else None)
f0, f1 = (walk.frame_range if walk else (1, 2))
print('walk', walk.name if walk else None, f0, f1)
for o in arms:
    if o.animation_data is None: o.animation_data_create()
    o.animation_data.action = walk
    # drop NLA strips so only the walk plays
    for t in list(o.animation_data.nla_tracks): o.animation_data.nla_tracks.remove(t)
meshes = [o for o in sc.objects if o.type == 'MESH']
for m in bpy.data.materials: print('material', m.name)

def bounds():
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in meshes:
        me = o.evaluated_get(dg).to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        M = np.array(o.matrix_world, np.float32); pts.append(co @ M[:3, :3].T + M[:3, 3]); o.evaluated_get(dg).to_mesh_clear()
    return np.concatenate(pts)
allp = []
for f in range(frames):
    sc.frame_set(int(f0 + (f1 - f0) * f / frames)); allp.append(bounds())
P = np.concatenate(allp)
z0, z1 = float(P[:, 2].min()), float(P[:, 2].max())
cx, cy = float(np.median(P[:, 0])), float(np.median(P[:, 1]))
R = float(np.quantile(np.hypot(P[:, 0] - cx, P[:, 1] - cy), .999)) * 1.08
H = (z1 - z0) * 1.03; W = 2 * R
print('size', W, H)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = width; sc.render.resolution_y = round(width * H / W); sc.render.resolution_percentage = 100
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.9, 0.93, 1.0, 1); bg.inputs[1].default_value = 0.9
target = bpy.data.objects.new('t', None); sc.collection.objects.link(target); target.location = (cx, cy, z0 + H / 2)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H); cd.clip_end = 1000
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
con = cam.constraints.new('TRACK_TO'); con.target = target; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
sd = bpy.data.lights.new('s', 'SUN'); sd.energy = 2.4; sd.angle = .2
sun = bpy.data.objects.new('s', sd); sc.collection.objects.link(sun)
D = max(W, H) * 6
for f in range(frames):
    sc.frame_set(int(f0 + (f1 - f0) * f / frames))
    for v in range(views):
        a = 2 * math.pi * v / views
        cam.location = (cx + D * math.sin(a), cy - D * math.cos(a), z0 + H / 2)
        sun.rotation_euler = (math.radians(40), 0, a - .7)
        sc.render.filepath = f'{out}_f{f}_v{v}.png'
        bpy.ops.render.render(write_still=True)
json.dump({'w': W, 'h': H, 'views': views, 'frames': frames}, open(out + '.json', 'w'))
