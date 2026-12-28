import bpy, sys, math
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def box(p, s, c):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[(a + b / 2) / 100 for a, b in zip(p, s)]); o = bpy.context.object; o.scale = [b / 100 for b in s]; m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); o.data.materials.append(m)
W, R = (.75, .68, .55), (.35, .03, .02)
for p, s, c in (((0, 0, 0), (82, 26, 190), W), ((178, 0, 0), (82, 26, 190), W), ((82, 0, 150), (96, 26, 40), W), ((74, -4, 0), (112, 34, 8), W), ((68, -2, 78), (8, 2, 26), R), ((184, -2, 78), (8, 2, 26), R), ((116, -2, 158), (28, 2, 8), R)): box(p, s, c)
bpy.ops.object.camera_add(location=(-1.2, -5.6, 2.4), rotation=(math.radians(77), 0, math.radians(-24))); sc.camera = bpy.context.object
bpy.ops.object.light_add(type='SUN', rotation=(.7, -.4, .3)); bpy.context.object.data.energy = 3
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .9, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'; sc.render.resolution_x, sc.render.resolution_y = 800, 700; sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
