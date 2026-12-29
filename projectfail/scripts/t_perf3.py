"""cost per kind of object: hides one group at a time.   python3 t_perf3.py SHOT FRAME RES"""
import sys, time, collections
SH, FR, RES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); sys.argv = ['fail_shots.py', '--', 'shot=' + SH]
sys.path.insert(0, '/home/user/projectfail/scripts'); import fail_base, bpy
def rs(s, cam, name, n, args, **k):
    c = s.cycles; s.camera = cam; c.volume_bounces = 0; c.use_light_tree = False; s.render.use_persistent_data = True; s.render.resolution_percentage = RES; s.frame_set(FR)
    G = collections.defaultdict(list)
    for o in s.objects:
        if o.type != 'MESH' or o.hide_render: continue
        m = o.active_material.name if o.active_material else '-'; G[m.split('.')[0]].append(o)
    print('GROUPS', {k_: (len(v), sum(len(o.data.polygons) for o in v[:1])) for k_, v in sorted(G.items(), key=lambda z: -len(z[1]))[:45]}, flush=True)
    def rt():
        t = time.time(); s.render.filepath = '/tmp/claude-0/s/085283295325/scratchpad/p3.png'; bpy.ops.render.render(write_still=False); return time.time() - t
    rt(); b = min(rt(), rt()); print('BASE %.1f' % b, flush=True); big = sorted(G.items(), key=lambda z: -sum(len(o.data.polygons) * 1 for o in z[1]))
    ov = bpy.data.materials.new('plain'); vl = bpy.context.view_layer; vl.material_override = ov; t = rt(); print('plain material on everything: %.1f' % t, flush=True); vl.material_override = None
    s.render.use_motion_blur = False; print('no motion blur: %.1f' % rt(), flush=True); s.render.use_motion_blur = True
    for k_, v in big[:9]:
        for o in v: o.hide_render = True
        print('without %-24s n=%d  %.1f' % (k_, len(v), rt()), flush=True)
        for o in v: o.hide_render = False
fail_base.render_shot = rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(), 'fail_shots.py', 'exec'), {'__name__': '__main__'})
