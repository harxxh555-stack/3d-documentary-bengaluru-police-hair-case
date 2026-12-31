"""still for the thumbnail: python3 fire_thumb3d.py -- shot=TH res=1 spp=.. probe pq=0.55 out=.."""
_t = open('/home/user/projectfire/scripts/fire_shots.py').read(); exec(_t[:_t.index("if SHOT in ('S01', 'TH')")])
night_sky(); ground(); tower(fire=((7, 1), (7, 2), (7, 3), (6, 1), (6, 2), (6, 3)), lit=.3); cam = cam_new(23); ext_light(.6); engine((.8, -8.5, 0), .9)
for o in list(coll.objects):          # the canopy over his window and the open window leaves would hide him
    p = o.matrix_world.translation
    if o.type == 'MESH' and p.z > HZ + 2.2 and p.y < 0 and p.z < HZ + 6: o.hide_render = True
h = at_window(y=.36); fear(h, jaw=.62); act(h, 1, ramp=1, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=.78, MouthFrown=.3); rb.pose_add(h, 1, {'Spine': (13, 0, 0), 'Spine1': (11, 0, 0), 'Spine2': (6, 0, 0), 'Neck': (-30, 0, 0), 'Head': (-44, 0, 0)}, ramp=1); hu.look(h, 1, .0, .55, 1)
for sd, sg in (('R', -1), ('L', 1)): hand(h, sd, lambda f, sg=sg: V((sg * .40, -.02, HZ + 1.03)), (sg * .1, -.98, .1), (0, -.1, -1), (sg * .9, .2, -.5), curl=(.3, .4))
for i, x in enumerate((-3, 0, 3)):
    for fl in (6, 7, 8): z = fl * FH + 1.5; fire(cam, lambda r, x=x, z=z: (x + r.uniform(-.7, .7), -.3, z + r.uniform(-.3, .4)), -24, 120, v=(.0, -.8, 1), sp=4.6, spread=.28, s=(.8, 2.8), life=26, per=2.6, cool=.98, up=4.0, jit=.16, seed=20 + i + 5 * fl, a=.95); lamp('tl%d%d' % (i, fl), (x, -1.8, z + 1), (1, .45, .12), lambda f: 1300, .6)
embers((0, -2.2, HZ - 9), -30, 170, v=5, size=(.014, .04), aim=(0, -.05, 1), spread=.5, grav=-1.5, life=60, seed=9)
hd = V((0, -.10, HZ + 1.55)); aim((.6, -1.1, HZ + 2.7), 62, hd, .5, (1, .93, .86)); aim((-1.0, -.9, HZ + .7), 55, hd, .4, OR); aim((1.1, -.8, HZ + .6), 45, hd, .4, OR)
cam_on(cam, lambda u: (.14, -.46, HZ + 2.20), lambda u: (.0, -.26, HZ + 1.05), shake=0, roll=lambda u: -8); cam.data.clip_start = .02
print('HEAD', h.arm.matrix_world @ h.arm.pose.bones['Bip01 Head'].head); s.render.use_motion_blur = False; go(cam)
