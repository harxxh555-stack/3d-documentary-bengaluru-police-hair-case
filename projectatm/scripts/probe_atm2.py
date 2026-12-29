import sys; sys.path.insert(0,'/home/user/projectpm/scripts')
from pm_base import *
C.reset(); s = C.setup_render(res_scale=1, samples=16)
s.render.resolution_x, s.render.resolution_y = 900, 900
C.sky_world(sun_elev=40, sun_rot=200, strength=0.8)
bpy.ops.import_scene.gltf(filepath='/home/user/projectatm/assets/src/atm.glb')
cam = C.camera('c', lens=50); s.camera=cam
cam.location=(5.5,1.2,3.6); cam.rotation_euler=look_euler(cam.location, Vector((0.6,0,3.3)))
s.render.filepath='/home/user/projectatm/qc/atm_panel.jpg'; bpy.ops.render.render(write_still=True)
for m in bpy.data.materials:
    if m.use_nodes:
        print('MAT', m.name, [(n.type, getattr(getattr(n,'image',None),'name',None)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
