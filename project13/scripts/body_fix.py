"""Turn the Rocketbox T-shirt body (tman) into a believable bare, athletic torso:
- remove the sleeve step on the upper arms (radial re-profile along the bone)
- relax the boxy shirt silhouette of the torso (Laplacian smoothing, rest pose)
- broaden chest/shoulders a little, taper the waist (V shape)
- Subdivision surface so the low-poly body is not faceted
- body skin shaded like the face (subsurface), so it does not read as a suit
All edits are applied to every shape key so facial keys keep working."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector

ARM_GROUPS = ('Bip01 L UpperArm', 'Bip01 R UpperArm')
TORSO = ('Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 L Clavicle', 'Bip01 R Clavicle', 'Bip01 Pelvis')


def _dominant(o):
    names = {g.index: g.name for g in o.vertex_groups}
    dom = []
    for v in o.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        dom.append(names[best.group] if best else '')
    return dom


def deshirt(ch, sss=True, subd=True):
    o = max(ch.meshes, key=lambda m: len(m.data.vertices))
    me = o.data
    body_mat = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name.endswith('_body')]
    dom = _dominant(o)
    on_body = np.zeros(len(me.vertices), bool)
    for p in me.polygons:
        if p.material_index in body_mat:
            on_body[list(p.vertices)] = True
    P0 = np.array([tuple(v.co) for v in me.vertices])
    P = P0.copy()
    # bones in the mesh's local space (rest)
    Minv = o.matrix_world.inverted(); A = ch.arm.matrix_world
    def bh(n, tail=False):
        b = ch.arm.data.bones[n]
        return np.array(tuple(Minv @ (A @ (b.tail_local if tail else b.head_local))))
    up = np.array(tuple((Minv.to_3x3() @ Vector((0, 0, 1))).normalized()))

    # --- 1. limbs: smooth muscular radial profile along each bone (kills sleeve / trouser shapes)
    def reprofile(gname, h0, h1, nxt, r0f, r1f, bulge, bpos):
        a = bh(h0); b = bh(h1)
        ax = b - a; L = np.linalg.norm(ax); d = ax / L
        idx = np.where([(g == gname) and on_body[i] for i, g in enumerate(dom)])[0]
        if len(idx) < 8:
            return
        t = ((P[idx] - a) @ d) / L
        foot = a + np.outer(t, ax); rv = P[idx] - foot; r = np.linalg.norm(rv, axis=1)
        fidx = np.where([(g == nxt) and on_body[i] for i, g in enumerate(dom)])[0]
        tf = ((P[fidx] - a) @ d) / L; rf = np.linalg.norm(P[fidx] - (a + np.outer(tf, ax)), axis=1)
        mm = (tf > 1.0) & (tf < 1.2)
        r_end = np.median(rf[mm]) if mm.any() else (np.median(r[t > 0.8]) if (t > 0.8).any() else np.nan)
        r_top = np.median(r[(t > 0.05) & (t < 0.2)]) if ((t > 0.05) & (t < 0.2)).any() else np.nan
        print('reprofile', gname, len(idx), round(float(r_top), 4), round(float(r_end), 4))
        if not (np.isfinite(r_top) and np.isfinite(r_end)):
            return
        tt = np.clip(t, 0, 1)
        target = (r_top * r0f * (1 - tt) + r_end * r1f * tt) * (1 + bulge * np.exp(-((tt - bpos) / 0.25) ** 2))
        bins = np.clip((tt * 12).astype(int), 0, 11)
        scale = np.ones(len(idx))
        for k in range(12):
            m = bins == k
            if m.sum() > 2:
                scale[m] = target[m].mean() / max(r[m].mean(), 1e-4)
        w = np.clip((tt - 0.02) / 0.10, 0, 1)
        s_ = 1 + (np.clip(scale, 0.7, 1.15) - 1) * w
        P[idx] = foot + rv * s_[:, None]
    for sd in ('L', 'R'):
        reprofile(f'Bip01 {sd} UpperArm', f'Bip01 {sd} UpperArm', f'Bip01 {sd} Forearm', f'Bip01 {sd} Forearm', 0.97, 1.08, 0.10, 0.45)
        reprofile(f'Bip01 {sd} Forearm', f'Bip01 {sd} Forearm', f'Bip01 {sd} Hand', f'Bip01 {sd} Hand', 1.0, 1.15, 0.08, 0.25)
        reprofile(f'Bip01 {sd} Thigh', f'Bip01 {sd} Thigh', f'Bip01 {sd} Calf', f'Bip01 {sd} Calf', 0.95, 1.0, 0.04, 0.3)
        reprofile(f'Bip01 {sd} Calf', f'Bip01 {sd} Calf', f'Bip01 {sd} Foot', f'Bip01 {sd} Foot', 0.80, 1.25, 0.18, 0.28)

    # --- 2. torso: relax shirt folds/box shape, then V-taper
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    tor = np.array([(g in TORSO or g in ARM_GROUPS) and on_body[i] for i, g in enumerate(dom)])
    for it in range(6):
        Q = P.copy()
        for i in np.where(tor)[0]:
            nb = [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges]
            if len(nb) >= 3:
                Q[i] = P[i] * 0.5 + P[nb].mean(0) * 0.5
        # keep volume: push back along the original normal-ish direction (Taubin step)
        D = Q - P
        P = P + D
        Q2 = P.copy()
        for i in np.where(tor)[0]:
            nb = [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges]
            if len(nb) >= 3:
                Q2[i] = P[i] - 0.53 * (P[nb].mean(0) - P[i])
        P[tor] = Q2[tor]
    bm.free()
    pel = bh('Bip01 Pelvis'); nk = bh('Bip01 Neck')
    h = np.clip(((P - pel) @ up) / max(((nk - pel) @ up), 1e-3), 0, 1.2)
    c = (bh('Bip01 L UpperArm') + bh('Bip01 R UpperArm')) / 2
    side_dir = bh('Bip01 L UpperArm') - bh('Bip01 R UpperArm'); side_dir -= up * (side_dir @ up); side_dir /= np.linalg.norm(side_dir)
    x = (P - c) @ side_dir
    tor_only = np.array([(g in TORSO) and on_body[i] for i, g in enumerate(dom)])
    # chest wider (h ~ 0.75), waist narrower (h ~ 0.3)
    k = 1 + 0.06 * np.exp(-((h - 0.78) / 0.15) ** 2) - 0.05 * np.exp(-((h - 0.30) / 0.15) ** 2)
    P[tor_only] += np.outer(x[tor_only] * (k[tor_only] - 1), side_dir)
    delta = np.nan_to_num(P - P0)
    print('max delta', np.abs(delta).max())
    delta[~on_body] = 0
    # write into every shape key (basis included) so facial keys stay valid
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            arr = np.zeros(len(me.vertices) * 3); kb.data.foreach_get('co', arr)
            kb.data.foreach_set('co', (arr.reshape(-1, 3) + delta).ravel())
    arr = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', arr)
    me.vertices.foreach_set('co', (arr.reshape(-1, 3) + delta).ravel())
    me.update()
    if subd:
        m = o.modifiers.new('subd', 'SUBSURF'); m.levels = 1; m.render_levels = 1
        m.uv_smooth = 'PRESERVE_BOUNDARIES'
    if sss:
        mat = o.material_slots[body_mat[0]].material
        p = mat.node_tree.nodes['Principled BSDF']
        p.inputs['Subsurface Weight'].default_value = 0.12
        p.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.28)
        p.inputs['Subsurface Scale'].default_value = 0.006
    return o
