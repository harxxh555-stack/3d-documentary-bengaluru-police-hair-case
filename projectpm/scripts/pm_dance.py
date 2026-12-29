"""funny little dance on top of the PM walk clip (NLA COMBINE layer). Character frame at root yaw 0: facing -Y, his right = -X."""
import math, bpy
from mathutils import Matrix, Quaternion, Vector

FWD = Vector((0, -1, 0)); RIGHT = Vector((-1, 0, 0)); UP = Vector((0, 0, 1))


def _local(r, bname, axis, deg):
    pb = r.pb(bname)
    rest = (r.arm.matrix_world.to_3x3().normalized() @ pb.bone.matrix_local.to_3x3()).normalized()
    if r.root.rotation_euler.z:
        rest = (Matrix.Rotation(-r.root.rotation_euler.z, 3, 'Z') @ rest)
    q = Quaternion(axis, math.radians(deg)).to_matrix()
    return (rest.inverted() @ q @ rest).to_quaternion()


def dance(r, f0, f_stop, sign=None, bpm=120, look=(66, 96)):
    """f0..f_stop: groove (bounce, hip sway, arm pumps, a disco point, a twirl handled by caller); then freeze + double-take"""
    sign = sign or {}
    S = lambda k: sign.get(k, 1)
    ad = r.arm.animation_data
    act = bpy.data.actions.new(r.name + '_dance'); ad.action = act
    beat = 60.0 / bpm * 30
    names = ['Hips', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand']
    f_end = max(look[1] + 10, f_stop + 40)
    for f in list(range(f0, f_end + 1, 2)):
        ph = (f - f0) / beat * math.pi          # one half-cycle per beat
        g = 1.0 if f <= f_stop else max(0.0, 1 - (f - f_stop) / 3.0)   # freeze when the hum cuts
        g *= min(1.0, (f - f0) / 6.0 + 0.2)
        s = math.sin(ph); c = abs(math.sin(ph))
        rot = {}
        rot['Hips'] = [(FWD, 10 * s), (UP, 10 * s)]
        rot['Spine1'] = [(FWD, -5 * s)]
        rot['Spine2'] = [(FWD, 6 * s), (UP, -12 * s)]
        rot['Head'] = [(FWD, 14 * s), (RIGHT, -10 * c + 5)]
        # arms: elbows bent up, fists pumping alternately; disco point with the right arm on beats 4-6
        pump_l = 70 + 25 * math.sin(ph * 2)
        pump_r = 70 - 25 * math.sin(ph * 2)
        disco = max(0.0, math.sin(math.pi * min(1, max(0, ((f - f0) - 3.3 * beat) / (2.4 * beat)))))
        rot['LeftArm'] = [(RIGHT, S('arm') * -(25 + 10 * s)), (FWD, S('abd') * 10)]
        rot['RightArm'] = [(RIGHT, S('arm') * -(25 - 10 * s) * (1 - disco)), (FWD, S('abd') * (-10 - 120 * disco))]
        rot['LeftForeArm'] = [(RIGHT, S('elb') * -pump_l)]
        rot['RightForeArm'] = [(RIGHT, S('elb') * -pump_r * (1 - disco))]
        if f > f_stop:      # double-take: freeze, head snaps left then right
            u = (f - look[0]) / (look[1] - look[0])
            lk = 0 if u < 0 or u > 1 else (35 * math.sin(u * math.pi * 2))
            rot['Head'] = [(UP, lk), (RIGHT, 4)]
        for k in names:
            pb = r.pb(k + '_')
            q = Quaternion()
            for ax, dg in rot.get(k, []):
                q = _local(r, k + '_', ax, dg * (g if f <= f_stop + 3 or k != 'Head' else 1)) @ q
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f)
    ad.action = None
    tr = ad.nla_tracks.new(); st = tr.strips.new('dance', f0, act); st.blend_type = 'COMBINE'
    return st


def dance_ik(r, f0, f_stop, bpm=120, twirl=(22, 38), look=(66, 96)):
    """IK-driven hand moves (fist pumps, disco point x2, a twirl) + body sway, then freeze and a double-take."""
    import sys
    sys.path.insert(0, '/home/user/projectpm/scripts')
    from pmlib import empty
    beat = 60.0 / bpm * 30
    sw = dance(r, f0, f_stop, bpm=bpm, look=look, sign=dict(arm=0, abd=0, elb=0))   # body sway + head only
    # make the sway bigger
    sw.influence = 1.0
    coll = r.root.users_collection[0]
    bpy.context.scene.frame_set(f0); bpy.context.view_layer.update()
    inv = r.root.matrix_world.inverted()
    shR = inv @ r.bone_world('RightArm_'); shL = inv @ r.bone_world('LeftArm_')
    k = r.k
    tg, cons = {}, {}
    for sd, sh, sx in (('Right', shR, -1), ('Left', shL, 1)):
        t = empty(r.name + '_ik' + sd, (0, 0, 0), coll); t.parent = r.root
        p = empty(r.name + '_pole' + sd, tuple(sh + Vector((sx * 0.25, 0.5, -0.7)) / k), coll); p.parent = r.root
        c = r.pb(sd + 'ForeArm_').constraints.new('IK'); c.target = t; c.chain_count = 2; c.pole_target = None
        tg[sd] = (t, sh, sx); cons[sd] = c
    for f in range(f0, f_stop + 12):
        b = (f - f0) / beat
        for sd, (t, sh, sx) in tg.items():
            ph = math.pi * b + (0 if sd == 'Left' else math.pi)
            pump = 0.5 + 0.5 * math.sin(ph)
            sway = 0.2 * math.sin(math.pi * b)
            pos = sh + Vector((sx * 0.16 + sway, -0.2 - 0.06 * pump, -0.56 + 0.1 * pump))          # fists at chest, pumping
            if sd == 'Right' and 3 <= b < 7:                                      # disco point: up-out, down-across, twice
                u = (b - 3) % 2
                up = sh + Vector((-0.12, -0.55, 0.22)); dn = sh + Vector((0.02, -0.25, -0.55))
                pos = up.lerp(dn, 0.5 - 0.5 * math.cos(math.pi * u)) if u < 1 else dn.lerp(up, 0.5 - 0.5 * math.cos(math.pi * (u - 1)))
            if sd == 'Left' and 3 <= b < 7:
                pos = sh + Vector((0.2, -0.12, -0.58))
            t.location = pos / k; t.keyframe_insert('location', frame=f)
        for c in cons.values():
            c.influence = min(1.0, (f - f0) / 4.0 + 0.3) if f <= f_stop else max(0.0, 1 - (f - f_stop) / 5.0)
            c.keyframe_insert('influence', frame=f)
    for c in cons.values():
        c.influence = 0; c.keyframe_insert('influence', frame=f_stop + 12)
    # twirl: extra 360 deg on the root yaw while walking
    if twirl:
        z0 = r.root.rotation_euler.z
        for f, extra in ((twirl[0], 0), (twirl[1], 2 * math.pi)):
            r.root.rotation_euler.z = z0 + extra; r.root.keyframe_insert('rotation_euler', frame=f)
