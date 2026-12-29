import cv2, numpy as np
D='/home/user/project/v2/assets/characters/pedhero/'; import os,shutil
if not os.path.exists(D+'body_color_a.png'): shutil.copy(D+'body_color.png',D+'body_color_a.png')
im=cv2.imread(D+'body_color_a.png'); h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((h[...,0]>78)&(h[...,0]<125)&(h[...,1]>22)).astype(np.float32); m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))),(0,0),2)[...,None]
g=im.astype(np.float32).mean(2,keepdims=True)/255; jean=np.clip(g*np.array([2.35,1.42,0.80])*0.95,0,1)*255; o=(im*(1-m)+jean*m).astype(np.uint8); cv2.imwrite(D+'body_color.png',o); cv2.imwrite('../qc/tex.jpg',cv2.resize(np.hstack([im,o]),(1000,500)))
s=open('pedal_shots.py').read()
s=s.replace("HX_, HZ_ = -0.40, -0.13","HX_, HZ_, LB = -0.24, -0.435, 16\n_pa = rb.pose_add\ndef _pa2(ch, f, rots, **k):\n    r = dict(rots)\n    if ch.name == 'hero' and 'Head' in r:\n        r['Head'] = (r['Head'][0] + 9, r['Head'][1], r['Head'][2])\n    _pa(ch, f, r, **k)\nrb.pose_add = _pa2\n\n\ndef no_legs(ch, sides='R'):\n    \"\"\"hide the body mesh below the knee (the hero sneaker and jeans replace it)\"\"\"\n    for m in ch.meshes:\n        ix = {g.index for g in m.vertex_groups if any(g.name.startswith('Bip01 %s %s' % (q, b)) for q in sides for b in ('Calf', 'Foot', 'Toe'))}; vg = m.vertex_groups.new(name='nolegs'); vg.add([v.index for v in m.data.vertices if sum(g.weight for g in v.groups if g.group in ix) > 0.5], 1.0, 'REPLACE'); md = m.modifiers.new('nl', 'MASK'); md.vertex_group = 'nolegs'; md.invert_vertex_group = True")
s=s.replace("    if not ghosted:\n        hu.upgrade","    R_ = Matrix.Translation((HX_, 0, 0.42)) @ Matrix.Rotation(math.radians(-LB), 4, 'Y') @ Matrix.Translation((-HX_, 0, -0.42)); bpy.context.view_layer.update(); ch.arm.matrix_world = R_ @ ch.arm.matrix_world; rb.pose_add(ch, 1, {'Head': (0, 0, 0)}, ramp=1)\n    if not ghosted:\n        hu.upgrade")
s=s.replace("HEAD = Vector((-0.36, 0.0, 1.10)) ","HEAD = Vector((-0.17, 0.0, 1.13)) ").replace("from mathutils import Quaternion\n","from mathutils import Quaternion, Matrix\n")
s=s.replace("roll=lambda u: 0.0, lens=None, seed=3):","roll=lambda u: 0.0, lens=None, seed=3, dx=0.0):").replace("p, t = Vector(P_(u)), Vector(T_(u)); d","p, t = Vector(P_(u)) + Vector((dx, 0, 0)), Vector(T_(u)) + Vector((dx, 0, 0)); d")
# driver close-ups follow the new seat position
for sh in ('P3','P10','P15','P23'):
    a=s.index("elif SHOT == '%s'"%sh); b=s.index("elif SHOT ==",a+5); q=s[a:b]; i=q.rindex("; go(cam)"); assert q[i-1]==')'; q=q[:i-1]+", dx=0.20)"+q[i:]; s=s[:a]+q+s[b:]
# P4 with the real sneaker
a=s.index("elif SHOT == 'P4'"); b=s.index("elif SHOT ==",a+5); s=s[:a]+'''elif SHOT == 'P4':     # "Nahi!"  the camera drops from his face to his feet
    scenery(18); cabin(coll, near=True); h = driver(); no_legs(h); face_light(); foot_light(0.6); fc = pedals(coll, F, press_a=lambda f: 1.0); right_foot(coll, F, lambda f: on(fc, 'acc', f), knee=lambda f: (0.13, -0.07, 0.42)); footwell(coll, dash=False, left_wall=False, right_wall=False)
    h.face(1, 'worried', w=1.0, ramp=1); hu.act(h, 2, ramp=1, BrowInnerUp=1.0, EyeWide=0.8, JawOpen=0.2); hu.look(h, 1, 0, -0.8, 1); rb.pose_add(h, 1, {'Head': (17, 0, 4)}, ramp=1)
    k = track_keys({0.0: (0.36, -0.14, 1.12), 0.30: (0.33, -0.17, 1.04), 0.62: (0.22, -0.26, 0.74), 1.0: (0.16, 0.10, 0.60)}); t = track_keys({0.0: (-0.16, 0, 1.12), 0.30: (-0.10, 0, 1.03), 0.62: (0.32, 0.0, 0.45), 1.0: (0.60, 0.02, 0.08)}); cam = cam_new(26); zcam(cam, k, t, 0.002, roll=lambda u: 10 * math.sin(3.14 * u)); go(cam)

'''+s[b:]
# car shots: closer, more car, less road
s=s.replace("X = lambda f: -8.6 + v0","X = lambda f: -5.6 + v0").replace("v0, a = 3.0, 20.0","v0, a = 2.0, 17.0")
s=s.replace("zcam(cam, lambda u: (1.6 + 1.5 * sm(u), -0.75 - 0.15 * u, 0.42 + 0.10 * u), lambda u: (X(1 + u * (F - 1)) * 1.0 + 0.9 * (1 - u), 1.7, 0.80)","zcam(cam, lambda u: (-0.6 + 3.2 * sm(u), 0.35 - 0.75 * sm(u * 2), 0.45 + 0.25 * u), lambda u: (X(1 + u * (F - 1)) + 0.9 * (1 - u), 1.75, 1.15)")
s=s.replace("0.5 * 26 * ((f - 7) / 30) ** 2; drive(D, F, X, lambda f: 1.9, pitch=lambda f: 4.5","0.5 * 13 * ((f - 7) / 30) ** 2; drive(D, F, X, lambda f: 1.9, pitch=lambda f: 4.5")
s=s.replace("lambda u: (WX - 0.80 + 0.35 * u, -0.05 + 0.10 * u, 0.24), lambda u: (WX + 0.25 + X(1 + u * (F - 1)) * 0.8, 1.15, 0.42)","lambda u: (WX - 0.75 + X(1 + u * (F - 1)) * 0.75, 0.05 + 0.12 * u, 0.24), lambda u: (WX + 0.15 + X(1 + u * (F - 1)), 1.15, 0.62)")
s=s.replace("C.box('ip', (1.2, 0.05, 0.8)","C.box('ip', (3, 0.05, 3)").replace("(-0.10 + 0.09 * sm(u), -0.36 + 0.15 * sm(u), -0.06 + 0.05 * u)","(-0.09 + 0.08 * sm(u), -0.27 + 0.07 * sm(u), -0.05 + 0.04 * u)")
# brake shots: clean blue studio, look into the caliper window
st="day(0.75, 3.0, (55, 0, -20)); brake_corner"; assert st in s; s=s.replace(st,"studio(); brake_corner").replace("day(0.7, 2.6, (55, 0, -20)); H0 = 3","studio(); H0 = 3")
import re
s=re.sub(r" C\.box\('gd'.*?bump=0\.35\), coll\);","",s)
s=s.replace("0.45: (0.16, -0.36, 0.24), 1.0: (0.215, -0.085, 0.235)})","0.45: (0.27, -0.27, 0.30), 1.0: (0.262, -0.045, 0.205)})").replace("0.45: (0.075, 0, 0.055), 1.0: (0.095, 0, 0.068)})","0.45: (0.085, 0, 0.055), 1.0: (0.112, 0, 0.070)})")
s=s.replace("(0.235 - 0.03 * u, -0.26 + 0.05 * sm(u), 0.27), lambda u: (0.085, 0, 0.060)","(0.275 - 0.02 * u, -0.10 + 0.05 * sm(u), 0.225), lambda u: (0.108, 0, 0.068)")
s=s.replace("def pb(f, f0,",'''def studio():
    """clean sky-blue backdrop for the cutaway parts"""
    C.color_world((0.16, 0.42, 0.62), 1.0); C.box('bgd', (0.1, 6, 6), (-2.2, 0, 0), C.mat('bgd', (0.10, 0.36, 0.58), rough=0.9), coll, rot=(0, math.radians(-25), 0))


def pb(f, f0,''',1)
open('pedal_shots.py','w').write(s)
p=open('pedal_lib.py').read()
p=p.replace("c=(0.27, 0.0, 0.80)","c=(0.235, 0.0, 0.79)")
p=p.replace("    if seat:\n        for y in","    if seat:\n        b4 = set(coll.objects)\n        for y in").replace("    xA0, zA0, xA1","    if seat:\n        for o in set(coll.objects) - b4:\n            o.location.x += 0.20; o.location.z += 0.0\n    xA0, zA0, xA1")
open('pedal_lib.py','w').write(p)
q=open('pedal_sets.py').read()
a=q.index("C.box('cl_b', (0.026"); b=q.index("C.cyl('cl_bl'"); q=q[:a]+"C.box('cl_b', (0.020, 0.110, 0.030), (0.166, 0, 0.060), red, coll, bevel=0.008), C.box('cl_b', (0.020, 0.110, 0.030), (0.166, 0, -0.060), red, coll, bevel=0.008), C.cyl('cl_pin', 0.0045, 0.11, (0.158, 0, 0.028), al, coll, verts=16, rot=(math.pi / 2, 0, 0)), C.cyl('cl_pin', 0.0045, 0.11, (0.158, 0, -0.028), al, coll, verts=16, rot=(math.pi / 2, 0, 0)), "+q[b:]
q=q.replace("parts.append(C.box('cl_s', (0.082, 0.030, 0.150), (0.128, sy * 0.049, 0), red, coll, bevel=0.012))","parts.append(C.box('cl_s', (0.082, 0.026, 0.150), (0.132, sy * 0.054, 0), red, coll, bevel=0.012))")
open('pedal_sets.py','w').write(q)