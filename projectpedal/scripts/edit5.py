s=open('pedal_shots.py').read()
a=s.index("    before = set(bpy.data.objects); cabin(coll, near=False"); b=s.index("    ln_ = tube('nerve'"); s=s[:a]+'''    before = set(bpy.data.objects); cabin(coll, near=False, far=False, roof=False, passenger=False); fc = pedals(coll, F, press_a=lambda f: 1.0 if f > 50 else 0.35 + 0.65 * sm((f - 44) / 5), glow_a=lambda f: 3.0 * sm((f - 47) / 4), glow_b=lambda f: 0.15); h = driver(turn=lambda f: 4 * math.sin(f * 0.2), foot=lambda f: tuple(Vector(ball_on(fc['acc'], f)[0])), ghosted=True)
    for o in set(bpy.data.objects) - before:
        if o.type in ('MESH', 'CURVE') and o.name.startswith(('cb_', 'sw_')):
            [o.data.materials.__setitem__(i, gs) for i in range(len(o.data.materials))]
    for m_ in h.meshes:
        for i, sl in enumerate(m_.material_slots):
            nm = sl.material.name; sl.material = gb if ('body' in nm or 'head' in nm) else ghost('g_none', (0, 0, 0), 0, 0, 0.0)
    bpy.context.view_layer.update(); bw = lambda n: Vector(h.bone_world('Bip01 ' + n, 5)); hd = bw('Head') + Vector((0.030, 0, 0.098)); br, bp_ = brain(coll, hd, 0.86); A0 = Vector(ball_on(fc['acc'], 1)[0]); print('HD', hd, bw('R Thigh')); off_ = Vector((-0.03, 0, 0)); th = bw('R Thigh'); kn = Vector((0.135, -0.080, 0.365))
    pts = [hd + Vector((-0.036, 0, -0.082)), bw('Neck') + off_, bw('Spine2') + off_, bw('Spine1') + off_, bw('Spine') + off_, bw('Pelvis') + Vector((-0.02, 0, 0.0)), th, th.lerp(kn, 0.5), kn, kn.lerp(A0, 0.5), (A0.x + .01, YA, A0.z - 0.02), (A0.x + .13, YA, A0.z + 0.045)]
'''+s[b:]
s=s.replace("C.color_world((0.010, 0.045, 0.10), 1.0)","C.color_world((0.022, 0.105, 0.21), 1.0)").replace("inputs[4].default_value = 14.0; lk","inputs[4].default_value = 30.0; lk")
s=s.replace("{0.0: (-0.05, -0.62, 1.24), q * 0.75: (-0.10, -0.50, 1.19)","{0.0: (0.16, -0.60, 1.20), q * 0.75: (0.02, -0.47, 1.17)").replace("t = track_keys({0.0: (-0.36, 0, 1.13), q * 0.75: (-0.37, 0, 1.15), q * 0.75 + 0.30: (0.02, -0.05, 0.50)","t = track_keys({0.0: tuple(hd + Vector((0.02, 0, -0.03))), q * 0.75: tuple(hd + Vector((0, 0, -0.01))), q * 0.75 + 0.30: (0.06, -0.05, 0.50)")
s=s.replace("knee=lambda f: (0.12, 0.04 - 0.07 * sm((f - g + 4) / 7), 0.58)); cam = cam_new(24); zcam(cam, lambda u: (0.06 + 0.10 * sm(u), 0.06, 0.70 - 0.06 * u), lambda u: (0.56, 0.015, 0.105)","knee=lambda f: (0.00, 0.03 - 0.05 * sm((f - g + 4) / 7), 0.52)); cam = cam_new(23); zcam(cam, lambda u: (0.285 + 0.05 * sm(u), 0.015, 0.62 - 0.07 * u), lambda u: (0.585, 0.015, 0.125)")
s=s.replace("k = track_keys({0.0: (0.30, 0.33, 0.42), 0.5: (0.86, 0.05, 0.30)","k = track_keys({0.0: (0.24, -0.27, 0.50), 0.5: (0.50, -0.315, 0.27)")
s=s.replace("(0.74 - 0.12 * sm(u), -0.31, 0.10 + 0.08 * sm(u))","(0.665 - 0.06 * sm(u), -0.315, 0.115 + 0.07 * sm(u))")
s=s.replace("(0.17 + 0.03 * sm((f - H0) / 2), -0.02, 0.56 - 0.02","(0.07 + 0.03 * sm((f - H0) / 2), -0.02, 0.66 - 0.02")
s=s.replace("day(0.7, 2.0); footwell(coll); foot_light();","day(0.7, 2.0); footwell(coll); foot_light(); C.box('fw_back', (0.05, 1.6, 1.8), (-1.18, 0.05, 0.7), C.mat('fw_plast2', (0.60, 0.55, 0.48), rough=0.6), coll); C.box('fw_top', (0.9, 1.0, 0.04), (-0.75, 0.05, 1.25), C.mat('fw_plast2', (0.60, 0.55, 0.48), rough=0.6), coll); SHOT in ('P1', 'P11', 'P18', 'P24', 'TH') and C.area('cf', (0.42, -0.31, 0.40), 0.12, 3.2, color=(1, 0.95, 0.88), target=(0.50, -0.05, 0.13));")
open('pedal_shots.py','w').write(s)
