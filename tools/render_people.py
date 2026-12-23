"""Blender script: render a walking person into an impostor sheet: V views around it (columns) by F walk frames (rows).

Run: blender -b -P tools/render_people.py -- avatar.fbx walk.fbx out_prefix views frames width
The avatar takes the walk from the animation file (same skeleton). The person is turned to walk toward -Y and the camera
follows the body each frame, so the walk stays in place. View 0 looks at the front; views go round toward the person's left.
Writes out_prefix_f{f}_v{v}.png and out_prefix.json (size in metres, views, frames).
"""
import bpy, sys, math, json
import numpy as np

av, anim, out, views, frames, width = sys.argv[sys.argv.index('--') + 1:][:6]
views, frames, width = int(views), int(frames), int(width)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=av)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
meshes = [o for o in sc.objects if o.type == 'MESH']
hi = [o for o in meshes if 'hipoly' in o.name.lower()]
if hi:
    for o in meshes:
        if o not in hi: bpy.data.objects.remove(o, do_unlink=True)
    meshes = hi
print('meshes', [o.name for o in meshes])
# the files point at textures on the machine they were made on: find each by name in the avatar's own folder
import os, glob
root = os.path.dirname(os.path.dirname(os.path.abspath(av)))
files = {os.path.splitext(os.path.basename(f))[0].lower(): f for f in glob.glob(root + '/**/*.*', recursive=True) if f.lower().endswith(('.tga', '.png', '.jpg', '.jpeg', '.dds'))}
for im in bpy.data.images:
    base = os.path.splitext(os.path.basename(im.filepath.replace('\\', '/')))[0].lower()
    if base in files: im.filepath = files[base]; im.reload(); print('texture', base)
    else: print('texture missing', im.filepath)
# hair cards: let the opacity picture cut them out
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf: continue
    bsdf.inputs['Roughness'].default_value = .7
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image and 'opacity' in n.image.name.lower() and 'color' in n.image.name.lower():
            nt.links.new(n.outputs['Alpha'], bsdf.inputs['Alpha']); m.blend_method = 'HASHED'
before = set(sc.objects)
bpy.ops.import_scene.fbx(filepath=anim)
new = [o for o in sc.objects if o not in before]
B = next((o for o in new if o.type == 'ARMATURE' and o.animation_data and o.animation_data.action), None)
act = B.animation_data.action if B else None
for o in new:
    if o is not B: bpy.data.objects.remove(o, do_unlink=True)
print('action', act.name if act else None, act.frame_range if act else None)
# the walk was recorded on a skeleton whose resting pose differs from each avatar's, so playing its keys on the avatar
# bends the body wrongly (arms stuck out, leaning back). Instead the avatar's bones copy the walking skeleton's bones in world space.
B.hide_render = True
n = 0
for pb in A.pose.bones:
    if pb.name not in B.pose.bones: continue
    c = pb.constraints.new('COPY_ROTATION'); c.target = B; c.subtarget = pb.name; c.target_space = c.owner_space = 'WORLD'; n += 1
    if pb.parent is None or pb.name in ('Bip01', 'Bip01 Pelvis'):
        c = pb.constraints.new('COPY_LOCATION'); c.target = B; c.subtarget = pb.name; c.target_space = c.owner_space = 'WORLD'
print('bones copied', n, 'of', len(A.pose.bones))
if A.animation_data: A.animation_data.action = None
f0, f1 = act.frame_range

def pts():
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in meshes:
        me = o.evaluated_get(dg).to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        M = np.array(o.matrix_world, np.float32); P.append(co @ M[:3, :3].T + M[:3, 3]); o.evaluated_get(dg).to_mesh_clear()
    return np.concatenate(P)
def fr(f): return f0 + 1 + (f1 - f0 - 1) * f / frames  # skip the first frame, in case it holds the resting pose
# which way does it walk? turn it to walk toward -Y
sc.frame_set(int(fr(0))); a = pts(); sc.frame_set(int(f1)); b = pts()
d = np.median(b[:, :2], 0) - np.median(a[:, :2], 0)
if np.hypot(*d) > .3:
    ang = math.atan2(d[1], d[0]); B.rotation_euler[2] += -math.pi / 2 - ang
    print('walks', np.hypot(*d), 'turned', -math.pi / 2 - ang)
else: print('in place')
bpy.context.view_layer.update()
cent, allp = [], []
for f in range(frames):
    sc.frame_set(int(round(fr(f)))); P = pts(); c = np.median(P[:, :2], 0); cent.append(c); P[:, :2] -= c; allp.append(P)
P = np.concatenate(allp)
z0, z1 = float(P[:, 2].min()), float(P[:, 2].max())
R = float(np.quantile(np.hypot(P[:, 0], P[:, 1]), .999)) * 1.08
H = (z1 - z0) * 1.03; W = 2 * R
print('size', W, H)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = width; sc.render.resolution_y = round(width * H / W); sc.render.resolution_percentage = 100
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.9, 0.93, 1.0, 1); bg.inputs[1].default_value = 1.0
target = bpy.data.objects.new('t', None); sc.collection.objects.link(target)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H); cd.clip_end = 1000
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
con = cam.constraints.new('TRACK_TO'); con.target = target; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
sd = bpy.data.lights.new('s', 'SUN'); sd.energy = 2.6; sd.angle = .25
sun = bpy.data.objects.new('s', sd); sc.collection.objects.link(sun)
D = max(W, H) * 6
for f in range(frames):
    sc.frame_set(int(round(fr(f)))); cx, cy = cent[f]; target.location = (cx, cy, z0 + H / 2)
    for v in range(views):
        a = 2 * math.pi * v / views
        cam.location = (cx + D * math.sin(a), cy - D * math.cos(a), z0 + H / 2)
        sun.rotation_euler = (math.radians(40), 0, a - .7)
        sc.render.filepath = f'{out}_f{f}_v{v}.png'
        bpy.ops.render.render(write_still=True)
json.dump({'w': W, 'h': H, 'views': views, 'frames': frames}, open(out + '.json', 'w'))
