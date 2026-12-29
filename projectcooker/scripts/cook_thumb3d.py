"""still for the thumbnail: python3 cook_thumb3d.py -- shot=TH res=1 spp=.. probe pq=0.5 out=.."""
_t = open('/home/user/projectcooker/scripts/cook_shots.py').read(); exec(_t[:_t.index("if SHOT in ('A1', 'I1')")])
M = km(); kitchen(light=.8); cook_light(k=.95); r = cooker(lid=False)
r2 = cooker(loc=ck(-.03, .02, .375), body=False, weight=True); bpy.data.objects[r2['lid']].rotation_euler = (math.radians(16), math.radians(-24), .3)
yx = (.09, .30); h = maa(yx, 4, offset=40, bend=(-4, 0, 0)); act(h, 1, ramp=1, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=.62); hu.look(h, 1, -.1, -.35, 1)
for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: V((yx[0] + sg * .118, yx[1] - .135, 1.325)), (-sg * .16, .16, .96), (-sg * .92, .32, .05), (sg * 1.0, -.45, -.55), curl=(.20, .18))
C.area('mk', (-.35, -.35, 1.95), .5, 15, color=(1, .92, .84), target=(yx[0], yx[1], 1.45)); C.area('mr', (.9, 1.3, 1.9), .3, 12, color=(1, .62, .30), target=(yx[0], yx[1], 1.45))
cam = lens_cam(lambda u: (-.09, -1.05, 1.24), lambda u: (.045, .0, 1.345), 42, foc=lambda u: V((.05, .25, 1.35)), fstop=11.0, shake=0, roll=lambda u: -4)
f0 = -8
for i, a in enumerate(np.arange(.1, 6.3, .42)):          # steam sprays out sideways between pot and lid, face stays clear
    if abs(math.sin(a)) > .40: continue
    smoke(cam, lambda f, a=a: ck(.10 * math.cos(a), .10 * math.sin(a), .165), f0, f0 + 7, per=1.6, vel=lambda f, a=a: V((3.0 * math.cos(a), 1.6 * math.sin(a), .75)), s0=.03, s1=.26, life=18, alpha=.52, up=.3, spread=.22, mat=WST(), seed=60 + i, drag=2.6)

drops(ck(0, 0, .18), (0, -.12, .95), f0, f0 + 5, 170, v=3.4, spread=.62, size=(.005, .015), m=M['dal'], grav=6, life=26, seed=4)
lamp('fp', ck(0, 0, .22), (1, .55, .20), lambda f: 30, .05); C.area('key2', (yx[0] - .05, -.25, 1.05), .3, 5, color=(1, .60, .25), target=(yx[0], yx[1], 1.42))
go(cam)
