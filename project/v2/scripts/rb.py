"""Rocketbox character + motion-capture pipeline for Blender 5.x (bpy).

Characters: Microsoft Rocketbox avatars (MIT), recoloured by char_textures.py.
Motion: Rocketbox mocap clips (same Bip01 skeleton) layered in the NLA, one track per
clip so each new clip cross-fades over the previous one (blend_in).

    ch = Char('sonu', coll)
    ch.place((0, 0, 0), yaw_deg)
    ch.play('f_idle_neutral_01', 1, 60)
    ch.walk([(0,0),(2,0)], start=60)         # root moves at the clip's measured speed
    ch.play('f_gestic_talk_angry_01', ch.t, 90)
    ch.face(1, 'angry', 1.0); ch.blinks(1, 300)
"""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler

RB = '/home/user/assets_src/rocketbox/Assets/'
TEX = '/home/user/project/v2/assets/characters/'
ANIM_DIRS = ['all_animations_max_motextr_xy', 'all_animations_max_motextr_static', 'all_animations_max_motextr_xyz']

SRC = {
    'sonu': 'Adults/Female_Adult_12', 'narayan': 'Professions/Police_Male_01', 'cop2': 'Adults/Male_Adult_14',
    'lady': 'Adults/Female_Adult_09', 'employee': 'Professions/Business_Male_02', 'judge': 'Adults/Male_Adult_03',
    'byst1': 'Adults/Male_Adult_15', 'byst2': 'Adults/Male_Adult_17', 'lawyer': 'Professions/Business_Male_01',
    'guest': 'Adults/Male_Adult_08', 'recep': 'Professions/Business_Female_01', 'jeweller': 'Adults/Male_Adult_05', 'cust': 'Adults/Female_Adult_03',
    'tman': 'Adults/Male_Adult_06', 'twoman': 'Adults/Female_Adult_08',
}
SEX = dict(sonu='f', lady='f', recep='f', cust='f', twoman='f')
# height (m) and build (x/y scale of the whole body) per character
BUILD = dict(sonu=(1.60, 1.0), narayan=(1.72, 1.10), cop2=(1.76, 0.98), lady=(1.62, 1.04), employee=(1.78, 1.0),
             judge=(1.70, 1.04), byst1=(1.70, 1.0), byst2=(1.74, 1.0), lawyer=(1.72, 1.02),
             guest=(1.74, 1.02), recep=(1.62, 1.0), jeweller=(1.68, 1.08), cust=(1.58, 1.02), tman=(1.76, 1.07), twoman=(1.62, 1.0))

_ACT = {}
# measured lowest-vertex height in the idle clip -> pulled down so feet touch the floor
GROUND = dict(sonu=0.070, narayan=0.044, cop2=0.0205, lady=0.0638, employee=0.0234, judge=0.0552, byst1=0.0605, byst2=0.0357, lawyer=0.03, guest=0.04, recep=0.05, jeweller=0.04, cust=0.05, tman=0.04, twoman=0.05)
_RT = {}


def _img(path, colorspace='sRGB'):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def _material(role, part):
    name = f'{role}_{part}'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nd, ln = nt.nodes, nt.links
    p = nd['Principled BSDF']
    d = TEX + role + '/'
    if part in ('body', 'head'):
        col = nd.new('ShaderNodeTexImage'); col.image = _img(d + f'{part}_color.png')
        ln.new(col.outputs['Color'], p.inputs['Base Color'])
        if os.path.exists(d + f'{part}_specular.png'):
            sp = nd.new('ShaderNodeTexImage'); sp.image = _img(d + f'{part}_specular.png', 'Non-Color')
            mr = nd.new('ShaderNodeMapRange')
            mr.inputs[3].default_value = 0.78; mr.inputs[4].default_value = 0.42
            ln.new(sp.outputs['Color'], mr.inputs[0]); ln.new(mr.outputs[0], p.inputs['Roughness'])
        if os.path.exists(d + f'{part}_normal.png'):
            nm = nd.new('ShaderNodeTexImage'); nm.image = _img(d + f'{part}_normal.png', 'Non-Color')
            nn = nd.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = 0.8
            ln.new(nm.outputs['Color'], nn.inputs['Color']); ln.new(nn.outputs['Normal'], p.inputs['Normal'])
            if os.path.exists(d + f'{part}_bump.png'):      # baked muscle relief
                bm = nd.new('ShaderNodeTexImage'); bm.image = _img(d + f'{part}_bump.png', 'Non-Color')
                bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0
                bp.inputs['Distance'].default_value = 0.02
                ln.new(bm.outputs['Color'], bp.inputs['Height']); ln.new(nn.outputs['Normal'], bp.inputs['Normal'])
                ln.new(bp.outputs['Normal'], p.inputs['Normal'])
        if part == 'head':
            p.inputs['Subsurface Weight'].default_value = 0.12
            p.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.28)
            p.inputs['Subsurface Scale'].default_value = 0.006
        p.inputs['Specular IOR Level'].default_value = 0.35
    elif part == 'opacity':          # hair cards / lashes
        col = nd.new('ShaderNodeTexImage'); col.image = _img(d + 'opacity_color.png')
        col.image.alpha_mode = 'STRAIGHT'
        hsv = nd.new('ShaderNodeHueSaturation')
        if role in ('sonu', 'lady'):
            hsv.inputs['Value'].default_value = 0.45; hsv.inputs['Saturation'].default_value = 0.8
        ln.new(col.outputs['Color'], hsv.inputs['Color']); ln.new(hsv.outputs['Color'], p.inputs['Base Color'])
        ln.new(col.outputs['Alpha'], p.inputs['Alpha'])
        p.inputs['Roughness'].default_value = 0.5
        p.inputs['Specular IOR Level'].default_value = 0.3
    else:                            # equipment / pistol
        fn = d + f'{part}_color.png'
        if part in ('pistol', 'equipment') or not os.path.exists(fn):
            p.inputs['Alpha'].default_value = 0.0      # hide sidearm
        else:
            col = nd.new('ShaderNodeTexImage'); col.image = _img(fn)
            ln.new(col.outputs['Color'], p.inputs['Base Color'])
            p.inputs['Roughness'].default_value = 0.5
    return m


def _new_objs(fn):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fn, use_anim=True, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]


def action(clip):
    """Import a Rocketbox mocap clip once; returns (action, frames, helper_track)."""
    if clip in _ACT:
        return _ACT[clip]
    fn = None
    for d in ANIM_DIRS:
        p = f'{RB}Animations/{d}/{clip}.max.fbx'
        if os.path.exists(p):
            fn = p; break
    if fn is None:
        raise FileNotFoundError(clip)
    acts_before = set(bpy.data.actions)
    objs = _new_objs(fn)
    arm = [o for o in objs if o.type == 'ARMATURE'][0]
    act = arm.animation_data.action
    act.name = clip; act.use_fake_user = True
    # drop object-level transform curves (the clip must only drive bones)
    for lay in act.layers:
        for sp in lay.strips:
            for cb in sp.channelbags:
                for fc in [fc for fc in cb.fcurves if not fc.data_path.startswith('pose.')]:
                    cb.fcurves.remove(fc)
    f0, f1 = act.frame_range
    helper = None
    h = [o for o in objs if o.name.startswith('MotionExtractionHelper')]
    if h and h[0].animation_data and h[0].animation_data.action:
        sc = bpy.context.scene; keep = sc.frame_current
        helper = []
        for f in range(int(f0), int(f1) + 1):
            sc.frame_set(f)
            mw = h[0].matrix_world
            helper.append((mw.translation.copy(), mw.to_euler().z))
        sc.frame_set(keep)
    rest = {}
    for b in arm.data.bones:
        rel = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local.copy()
        rest[b.name] = rel
    for a in set(bpy.data.actions) - acts_before:
        if a is not act:
            bpy.data.actions.remove(a)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    _ACT[clip] = (act, int(f1 - f0), helper, rest)
    return _ACT[clip]


def speed(clip):
    act, n, hl, _r = action(clip)
    if not hl:
        return 0.0
    return (hl[-1][0] - hl[0][0]).length / (n / 30.0)


class Char:
    def __init__(self, role, coll, name=None):
        self.role = role; self.name = name or role
        self.sex = SEX.get(role, 'm')
        objs = _new_objs(RB + f'Avatars/{SRC[role]}/Export/{os.path.basename(SRC[role])}_facial.fbx')
        self.arm = [o for o in objs if o.type == 'ARMATURE'][0]
        self.meshes = [o for o in objs if o.type == 'MESH']
        for o in objs:
            for c in o.users_collection:
                c.objects.unlink(o)
            coll.objects.link(o)
        self.arm.name = self.name + '_rig'
        for o in self.meshes:
            o.name = self.name + '_' + o.name.split('_')[-1]
            for i, ms in enumerate(o.material_slots):
                part = ms.material.name.split('_')[-1].split('.')[0]
                o.material_slots[i].material = _material(role, part)
            o.data.shape_keys and setattr(o.data.shape_keys, 'name', self.name + '_keys')
        # root empty carries world placement; armature is its child
        self.root = bpy.data.objects.new(self.name + '_root', None); coll.objects.link(self.root)
        self.arm.parent = self.root
        h, w = BUILD.get(role, (1.7, 1.0))
        self.base_scale = self.arm.scale.copy()
        cur_h = max(o.dimensions.z for o in self.meshes)
        k = h / cur_h if cur_h > 0.5 else 1.0
        self.arm.scale = (self.base_scale.x * k * w, self.base_scale.y * k * w, self.base_scale.z * k)
        self.k = k
        self.arm.location.z -= GROUND.get(role, 0.0)
        self.ad = self.arm.animation_data_create()
        self.ad.action = None
        self.t = 1
        self.loc = Vector((0, 0, 0)); self.yaw = 0.0
        self.face_mesh = max(self.meshes, key=lambda o: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)

    # ---------------- placement -----------------
    def place(self, f, xy, yaw_deg=None, z=0.0):
        self.loc = Vector((xy[0], xy[1], z))
        if yaw_deg is not None:
            self.yaw = math.radians(yaw_deg)
        self.root.location = self.loc; self.root.rotation_euler = (0, 0, self.yaw)
        self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)

    def face_dir(self, f, target_xy, frames=12):
        """Turn on the spot to face a point (keys root yaw)."""
        d = Vector((target_xy[0] - self.loc.x, target_xy[1] - self.loc.y))
        yaw = math.atan2(d.x, -d.y)
        while yaw - self.yaw > math.pi: yaw -= 2 * math.pi
        while yaw - self.yaw < -math.pi: yaw += 2 * math.pi
        self.root.rotation_euler = (0, 0, self.yaw); self.root.keyframe_insert('rotation_euler', frame=f)
        self.yaw = yaw
        self.root.rotation_euler = (0, 0, yaw); self.root.keyframe_insert('rotation_euler', frame=f + frames)

    # ---------------- clips -----------------
    def retarget(self, clip):
        key = (self.role, clip)
        if key in _RT:
            return _RT[key]
        src, n, hl, rest_an = action(clip)
        act = src.copy(); act.name = f'{clip}__{self.role}'; act.use_fake_user = True
        cb = act.layers[0].strips[0].channelbags[0]
        bones = self.arm.data.bones
        by = {}
        for fc in cb.fcurves:
            bn = fc.data_path.split('"')[1]; prop = fc.data_path.split('.')[-1]
            by.setdefault(bn, {}).setdefault(prop, {})[fc.array_index] = fc
        drop = []
        for bn, props in by.items():
            b = bones.get(bn)
            if b is None:
                drop += [fc for p in props.values() for fc in p.values()]; continue
            rel_av = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local.copy()
            C = rel_av.to_quaternion().inverted() @ rest_an[bn].to_quaternion()
            q = props.get('rotation_quaternion')
            if q and len(q) == 4:
                pts = [list(q[i].keyframe_points) for i in range(4)]
                for k in range(len(pts[0])):
                    from mathutils import Quaternion
                    qq = C @ Quaternion([pts[i][k].co[1] for i in range(4)])
                    for i in range(4):
                        pts[i][k].co[1] = qq[i]; pts[i][k].handle_left[1] = qq[i]; pts[i][k].handle_right[1] = qq[i]
                    for i in range(4):
                        pts[i][k].interpolation = 'LINEAR'
            loc = props.get('location')
            if loc:
                if bn in ('Bip01', 'Bip01 Pelvis'):
                    Cm = C.to_matrix()
                    off = rest_an[bn].translation - rel_av.translation
                    pts = [list(loc[i].keyframe_points) for i in range(3)]
                    for k in range(len(pts[0])):
                        v = Cm @ (Vector([pts[i][k].co[1] for i in range(3)]))
                        v = rel_av.to_3x3().inverted() @ (rest_an[bn].to_3x3() @ Vector([pts[i][k].co[1] for i in range(3)]) + off)
                        for i in range(3):
                            pts[i][k].co[1] = v[i]; pts[i][k].handle_left[1] = v[i]; pts[i][k].handle_right[1] = v[i]
                            pts[i][k].interpolation = 'LINEAR'
                else:
                    drop += list(loc.values())
            if 'scale' in props:
                drop += list(props['scale'].values())
        for fc in drop:
            cb.fcurves.remove(fc)
        _RT[key] = act
        return act

    def play(self, clip, f, length=None, blend=8, speed_mul=1.0, offset=0):
        _a, n, hl, _r = action(clip)
        act = self.retarget(clip)
        tr = self.ad.nla_tracks.new(); tr.name = f'{clip}@{f}'
        st = tr.strips.new(clip, int(f), act)
        st.action_frame_start = act.frame_range[0] + offset
        st.action_frame_end = act.frame_range[1]
        st.scale = 1.0 / speed_mul
        L = length or n
        cyc = (st.action_frame_end - st.action_frame_start) * st.scale
        st.repeat = max(1.0, L / max(1, cyc))
        st.blend_in = min(blend, L / 2)
        st.extrapolation = 'HOLD_FORWARD'
        st.use_auto_blend = False
        self.t = int(f + L)
        return st

    def walk(self, pts, start, clip=None, blend=8, ease=10):
        """Walk along 2D points at the clip's natural speed (no foot sliding)."""
        clip = clip or ('f_walk_neutral_01' if self.sex == 'f' else 'm_walk_neutral_01')
        v = speed(clip) or 1.2
        P = [Vector((p[0], p[1], p[2] if len(p) > 2 else self.loc.z)) for p in pts]
        if (P[0] - self.loc).length > 0.01:
            P = [self.loc.copy()] + P
        segs = [(P[i], P[i + 1]) for i in range(len(P) - 1)]
        total = sum((b - a).length for a, b in segs)
        nfr = int(round(total / v * 30)) + ease // 2
        self.play(clip, start, nfr, blend=blend)
        # key the root along the path; ease in/out over `ease` frames
        f = start; dist_at = 0.0
        def pos_at(s):
            for a, b in segs:
                L = (b - a).length
                if s <= L or (a, b) == segs[-1]:
                    return a + (b - a) * (min(s, L) / max(L, 1e-6)), (b - a)
                s -= L
        for i in range(nfr + 1):
            tt = i / max(1, nfr)
            # smooth speed ramp at start and stop
            e = ease / max(1, nfr)
            if tt < e:
                s = total * (tt * tt / (2 * e)) / (1 - e)
            elif tt > 1 - e:
                s = total * (1 - ((1 - tt) ** 2) / (2 * e) / (1 - e))
            else:
                s = total * ((tt - e / 2) / (1 - e))
            p, d = pos_at(max(0, min(total, s)))
            yaw = math.atan2(d.x, -d.y)
            while yaw - self.yaw > math.pi: yaw -= 2 * math.pi
            while yaw - self.yaw < -math.pi: yaw += 2 * math.pi
            # limit turn rate for natural turning
            dy = max(-0.12, min(0.12, yaw - self.yaw)); self.yaw += dy
            self.root.location = p; self.root.rotation_euler = (0, 0, self.yaw)
            self.root.keyframe_insert('location', frame=start + i)
            self.root.keyframe_insert('rotation_euler', frame=start + i)
        self.loc = P[-1].copy()
        self.t = start + nfr
        return self.t

    # ---------------- face -----------------
    def key_shape(self, name, f, v):
        kb = self.face_mesh.data.shape_keys.key_blocks.get(name)
        if kb is None:
            return
        kb.value = v; kb.keyframe_insert('value', frame=f)

    EXPR = {
        'neutral': {},
        'angry': {'AK_01_BrowDownLeft': 0.8, 'AK_02_BrowDownRight': 0.8, 'AK_50_NoseSneerLeft': 0.35, 'AK_51_NoseSneerRight': 0.35,
                  'AK_19_EyeSquintLeft': 0.3, 'AK_20_EyeSquintRight': 0.3, 'AK_30_MouthFrownLeft': 0.4, 'AK_31_MouthFrownRight': 0.4},
        'shout': {'AK_01_BrowDownLeft': 0.9, 'AK_02_BrowDownRight': 0.9, 'AK_25_JawOpen': 0.45, 'AK_46_MouthStretchLeft': 0.4,
                  'AK_47_MouthStretchRight': 0.4, 'AK_50_NoseSneerLeft': 0.4, 'AK_51_NoseSneerRight': 0.4},
        'worried': {'AK_03_BrowInnerUp': 0.8, 'AK_30_MouthFrownLeft': 0.35, 'AK_31_MouthFrownRight': 0.35, 'AK_36_MouthPressLeft': 0.3, 'AK_37_MouthPressRight': 0.3},
        'shock': {'AK_03_BrowInnerUp': 0.6, 'AK_04_BrowOuterUpLeft': 0.6, 'AK_05_BrowOuterUpRight': 0.6, 'AK_21_EyeWideLeft': 0.7,
                  'AK_22_EyeWideRight': 0.7, 'AK_25_JawOpen': 0.25},
        'pain': {'AK_01_BrowDownLeft': 0.6, 'AK_02_BrowDownRight': 0.6, 'AK_03_BrowInnerUp': 0.5, 'AK_19_EyeSquintLeft': 0.7,
                 'AK_20_EyeSquintRight': 0.7, 'AK_46_MouthStretchLeft': 0.5, 'AK_47_MouthStretchRight': 0.5},
        'stern': {'AK_01_BrowDownLeft': 0.45, 'AK_02_BrowDownRight': 0.45, 'AK_36_MouthPressLeft': 0.4, 'AK_37_MouthPressRight': 0.4},
        'smile': {'AK_44_MouthSmileLeft': 0.8, 'AK_45_MouthSmileRight': 0.8, 'AK_19_EyeSquintLeft': 0.2, 'AK_20_EyeSquintRight': 0.2},
        'sleep': {'AK_09_EyeBlinkLeft': 1.0, 'AK_10_EyeBlinkRight': 1.0, 'AK_25_JawOpen': 0.12},
        'sad': {'AK_03_BrowInnerUp': 0.9, 'AK_30_MouthFrownLeft': 0.6, 'AK_31_MouthFrownRight': 0.6, 'AK_11_EyeLookDownLeft': 0.5, 'AK_12_EyeLookDownRight': 0.5},
    }
    _used = set()

    def face(self, f, expr, w=1.0, ramp=8):
        keys = set().union(*[set(v) for v in self.EXPR.values()])
        for k in keys:
            kb = self.face_mesh.data.shape_keys.key_blocks.get(k)
            if kb is None:
                continue
            fc = None
            # hold previous value at f-ramp, then go to new
            kb.keyframe_insert('value', frame=max(1, f - ramp))
            kb.value = self.EXPR[expr].get(k, 0.0) * w
            kb.keyframe_insert('value', frame=f)

    def talk(self, f0, f1, energy=0.6, seed=1):
        """Shouting / talking mouth motion with visemes."""
        rnd = random.Random(seed)
        vis = ['AA_VI_10_aa', 'AA_VI_11_E', 'AA_VI_12_ih', 'AA_VI_13_oh', 'AA_VI_14_U', 'AA_VI_02_FF', 'AA_VI_07_SS']
        kbs = self.face_mesh.data.shape_keys.key_blocks
        vis = [v for v in vis if v in kbs]
        f = f0; prev = None
        while f < f1:
            v = rnd.choice(vis)
            for k in vis:
                kbs[k].value = (energy * rnd.uniform(0.6, 1.0)) if k == v else 0.0
                kbs[k].keyframe_insert('value', frame=f)
            f += rnd.randint(3, 6)
        for k in vis:
            kbs[k].value = 0.0; kbs[k].keyframe_insert('value', frame=f1 + 3)

    def blinks(self, f0, f1, seed=0):
        rnd = random.Random(seed + hash(self.name) % 1000)
        kbs = self.face_mesh.data.shape_keys.key_blocks
        names = [n for n in ('AK_09_EyeBlinkLeft', 'AK_10_EyeBlinkRight') if n in kbs]
        f = f0 + rnd.randint(10, 60)
        while f < f1:
            for n in names:
                for df, v in ((-2, 0), (0, 1), (3, 0)):
                    kbs[n].value = v; kbs[n].keyframe_insert('value', frame=f + df)
            f += rnd.randint(55, 130)

    def bone_world(self, bone, f):
        bpy.context.scene.frame_set(f)
        pb = self.arm.pose.bones[bone]
        return self.arm.matrix_world @ pb.head


# ---------------------------------------------------------------- extras (IK, additive pose, props)
def _key_quat_curves(act, slot_holder, bone, frames_quats):
    pass


class _Extras:
    pass


def ik_hand(ch, side, target, f_on, f_off, ramp=6, chain=2, pole=None, wrist=False):
    """IK on the forearm so the hand reaches `target` (object) between f_on and f_off.
    wrist=True: IK on the hand bone's head (the real wrist), chain hand+forearm+upperarm."""
    if wrist:
        pb = ch.arm.pose.bones[f'Bip01 {side} Hand']
        c = pb.constraints.new('IK'); c.target = target; c.chain_count = 3; c.use_tail = False
    else:
        pb = ch.arm.pose.bones[f'Bip01 {side} Forearm']
        c = pb.constraints.new('IK'); c.target = target; c.chain_count = chain
        c.use_tail = True
    if pole is not None:
        c.pole_target = pole; c.pole_angle = math.radians(-90)
    for f, v in ((f_on - ramp, 0.0), (f_on, 1.0), (f_off, 1.0), (f_off + ramp, 0.0)):
        c.influence = v; c.keyframe_insert('influence', frame=f)
    return c


def pose_add(ch, f, rots, ramp=8, hold=None):
    """Additive rotations (degrees, bone-local XYZ) layered on top of the mocap.
    rots: {bone_suffix: (x,y,z)}; keys identity at f-ramp, value at f, and back at hold (if given)."""
    from mathutils import Quaternion
    if not hasattr(ch, '_add'):
        ch._add = {}
    for b, r in rots.items():
        bn = b if b.startswith('Bip01') else 'Bip01 ' + b
        # intent order: spine/neck/head/pelvis (fwd_bend, side_tilt, twist); upper arm (raise(-=fwd), twist, abduct)
        # Rocketbox pose-bone local axes: X along bone (twist), Z lateral (bend), Y the remaining axis
        if any(k in bn for k in ('Spine', 'Neck', 'Head', 'Pelvis')):
            r = (r[2], r[1], r[0])
        elif 'UpperArm' in bn:
            r = (r[1], r[2], r[0])
        q = Euler([math.radians(a) for a in r]).to_quaternion()
        ks = ch._add.setdefault(bn, {})
        ks.setdefault(f - ramp, Quaternion())
        ks[f] = q
        if hold is not None:
            ks[hold] = q
            ks[hold + ramp] = Quaternion()


def finalize(ch):
    """Build the additive layer as the top NLA track (COMBINE)."""
    if not getattr(ch, '_add', None):
        return
    act = bpy.data.actions.new(ch.name + '_add')
    ch.ad.action = act
    for bn, ks in ch._add.items():
        pb = ch.arm.pose.bones[bn]
        for f in sorted(ks):
            pb.rotation_quaternion = ks[f]
            pb.keyframe_insert('rotation_quaternion', frame=f, group=bn)
    ch.ad.action = None
    tr = ch.ad.nla_tracks.new(); tr.name = 'additive'
    st = tr.strips.new('add', int(act.frame_range[0]), act)
    st.blend_type = 'COMBINE'; st.extrapolation = 'HOLD'
    for pb in ch.arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)


def hold(ch, obj, side, offset=(0, 0, 0), rot=(0, 0, 0)):
    """Parent a prop to the hand bone."""
    obj.parent = ch.arm; obj.parent_type = 'BONE'; obj.parent_bone = f'Bip01 {side} Hand'
    bone = ch.arm.data.bones[f'Bip01 {side} Hand']
    # bone parenting puts the child at the bone tail; offsets are in bone space (metres / armature scale)
    s = 1.0 / ch.arm.scale.x
    obj.location = (offset[0] * s, offset[1] * s - bone.length, offset[2] * s)
    obj.rotation_euler = [math.radians(a) for a in rot]
    obj.scale = (s, s, s)


def bone_empty(ch, bone, name, offset=(0, 0, 0)):
    """Empty that follows a bone (e.g. a hair-grab target on Sonu's head)."""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    c = e.constraints.new('CHILD_OF'); c.target = ch.arm; c.subtarget = bone
    c.set_inverse_pending = False
    c.inverse_matrix = Matrix.Identity(4)
    e.location = offset
    return e
