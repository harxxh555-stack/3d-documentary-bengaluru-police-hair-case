"""Khan Sir accident v2 asset library (generic, no logos).
fortuner(): white 7-seat body-on-frame SUV in the Fortuner style (high flat bonnet, big trapezoid grille with a chrome bar
            into swept headlamps, kinked rear quarter window, roof rails, skid plate); front fascia is merged into one
            deformable mesh so the crash crumples it as a whole (no loose slabs).
crumple2(): accordion crush + tented bonnet + wing bulge + noise, as a shape key on every front-zone mesh.
fog_world(): homogeneous volume scatter in the world (headlight / sodium halos).
toll_plaza(), divider(), airbag(), crack_plane(), cabin(), sparks_mat()...
"""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/scripts')
from kslib import *
from kslib import _section, _lerp_table
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise

V2 = '/home/user/projectks/v2'
OUT2 = V2 + '/renders/frames'
FA, RA, WR = 1.40, -1.35, 0.38          # axle x, wheel radius


# ------------------------------------------------------------------ helpers
def prism(name, pts_yz, x0, x1, m, coll):
    """extrude a closed (y,z) polygon between x0 and x1"""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in pts_yz]
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll); C.assign(o, m)
    return o


def merge(objs, name, coll, cuts=4):
    """Bake modifiers + transforms of objs into one mesh (materials kept, faces subdivided for deformation)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); mats = []
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        tmp = bmesh.new(); tmp.from_mesh(me)
        tmp.transform(o.matrix_world)
        slot_map = []
        for ms in o.material_slots:
            if ms.material not in mats:
                mats.append(ms.material)
            slot_map.append(mats.index(ms.material))
        for f in tmp.faces:
            f.material_index = slot_map[f.material_index] if slot_map else 0
        if cuts:
            bmesh.ops.subdivide_edges(tmp, edges=tmp.edges[:], cuts=cuts, use_grid_fill=True)
        me2 = bpy.data.meshes.new('tmp'); tmp.to_mesh(me2); tmp.free()
        bm.from_mesh(me2); bpy.data.meshes.remove(me2)
        oe.to_mesh_clear()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    o = C.new_obj(name, me, coll)
    return o


# ------------------------------------------------------------------ Fortuner-style SUV
def fortuner(name, coll, color=(0.90, 0.91, 0.90)):
    root = empty(name, (0, 0, 0), coll)
    body_m = paint(name + '_paint', color, rough=0.22, coat=1.0)
    blk = C.mat('f_black', (0.015, 0.015, 0.017), rough=0.4, coat=0.4)
    plast = C.mat('f_plastic', (0.03, 0.03, 0.032), rough=0.75)
    chrome = C.mat('f_chrome', (0.9, 0.9, 0.92), metal=1.0, rough=0.1)
    silver = C.mat('f_silver', (0.62, 0.63, 0.65), metal=1.0, rough=0.3)
    glass = C.mat('f_glass', (0.015, 0.02, 0.025), rough=0.02, coat=1.0, spec=0.9)
    # lower body stations: x, half width, z bottom, z top(belt/bonnet).  bonnet high and flat, belt rises to the rear
    tab = [(2.30, 0.74, 0.50, 1.00), (2.28, 0.84, 0.43, 1.05), (2.22, 0.90, 0.39, 1.085), (2.05, 0.93, 0.38, 1.10),
           (1.4, 0.935, 0.38, 1.12), (0.9, 0.935, 0.38, 1.14), (0.0, 0.935, 0.38, 1.15), (-1.35, 0.935, 0.38, 1.17),
           (-1.62, 0.935, 0.38, 1.31), (-2.2, 0.93, 0.40, 1.32), (-2.34, 0.91, 0.45, 1.29), (-2.40, 0.86, 0.55, 1.24)]

    def arch_z(x):
        z = 0.0
        for ax in (FA, RA):
            dx = x - ax
            if abs(dx) < 0.48:
                z = max(z, WR + math.sqrt(0.48 ** 2 - dx * dx) * 0.95)
        return z

    def lower(x):
        w, zb, zt = _lerp_table(tab, x)
        zb = max(zb, arch_z(x))
        return _section(w, w - 0.035, zb, zt, 0.06, 0.10, nc=6, ne=6)
    xs = [-2.40 + i * 0.025 for i in range(int(4.70 / 0.025) + 1)]
    body = loft(name + '_body', xs, lower, coll, body_m)

    def roof_z(x):
        if x >= 0.0:                       # windscreen rake
            return 1.84 - (x - 0.0) / 0.92 * (1.84 - 1.15)
        if x >= -2.15:
            return 1.84 - 0.08 * (-x) / 2.15
        return 1.78 - (-2.15 - x) / 0.2 * 0.5

    def gh(x):
        w, zb, zt = _lerp_table(tab, x)
        zr = max(roof_z(x), zt + 0.02)
        return _section(0.90, 0.75, zt - 0.02, zr, 0.0, 0.09)
    xg = [0.92 - i * 0.03 for i in range(int((0.92 + 2.30) / 0.03) + 1)]
    green = loft(name + '_glass', sorted(xg), gh, coll, glass)
    green.data.materials.append(body_m)
    for p in green.data.polygons:
        c = p.center
        if c.z > 1.74 and -2.16 < c.x < 0.02 and p.normal.z > 0.5:
            p.material_index = 1
    # split the roof skin into its own object (interior shots hide only the glass)
    roof = green.copy(); roof.data = green.data.copy(); roof.name = name + '_roof'
    for c_ in green.users_collection:
        c_.objects.link(roof)
    for ob_, keep in ((green, 0), (roof, 1)):
        bm_ = bmesh.new(); bm_.from_mesh(ob_.data)
        bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.material_index != keep], context='FACES')
        bm_.to_mesh(ob_.data); bm_.free()
    # inner headliner so the roof reads from inside
    C.box(name + '_headliner', (2.2, 1.45, 0.02), (-1.05, 0, 1.80), C.mat('f_headliner', (0.55, 0.52, 0.48), rough=0.9), coll)
    rail = C.mat('f_rail', (0.55, 0.56, 0.58), metal=0.9, rough=0.3)
    for s in (-1, 1):
        bar(name + '_Apil%d' % s, (0.92, s * 0.905, 1.14), (0.0, s * 0.755, 1.84), 0.07, blk, coll, depth=0.05)
        bar(name + '_Dpil%d' % s, (-2.30, s * 0.905, 1.22), (-2.15, s * 0.76, 1.78), 0.12, blk, coll, depth=0.06)
        for px in (-0.55, -1.45):
            bar(name + '_pil%.1f_%d' % (px, s), (px, s * 0.912, 1.16), (px + 0.03, s * 0.765, 1.83), 0.08, blk, coll, depth=0.04)
        # rear-quarter kink: body-colour fill under the rising window line
        C.box(name + '_rail%d' % s, (2.2, 0.05, 0.05), (-1.05, s * 0.64, 1.86), rail, coll, bevel=0.012)
        for ax in (FA, RA):
            arc_curve(name + '_arch%.1f_%d' % (ax, s), (ax, WR), 0.49, 0.05, math.pi - 0.05, s * 0.935, 0.04, plast, coll)
        for dx in (0.86, -0.55, -1.48):
            C.box(name + '_seam%.2f_%d' % (dx, s), (0.006, 0.004, 0.66), (dx, s * 0.938, 0.84), blk, coll)
        for hx in (0.2, -0.85):
            C.box(name + '_hdl%.2f_%d' % (hx, s), (0.2, 0.02, 0.035), (hx, s * 0.944, 1.05), chrome, coll, bevel=0.008)
        C.box(name + '_step%d' % s, (1.85, 0.16, 0.05), (-0.0, s * 0.97, 0.37), silver, coll, bevel=0.01)
        C.box(name + '_chstrip%d' % s, (2.6, 0.01, 0.02), (-0.4, s * 0.94, 0.55), chrome, coll)
        C.box(name + '_mirror%d' % s, (0.17, 0.21, 0.14), (0.74, s * 1.05, 1.26), body_m, coll, bevel=0.035)
        C.box(name + '_mirglass%d' % s, (0.01, 0.18, 0.11), (0.66, s * 1.06, 1.26), chrome, coll)
    # ---- front fascia parts (merged later into one deformable mesh)
    fr = []
    # big trapezoid grille (wider at the bottom): dark mesh + chrome surround + thick chrome bar running into the lamps
    gpts = [(-0.46, 0.60), (0.46, 0.60), (0.40, 0.99), (-0.40, 0.99)]
    fr.append(prism(name + '_grille', gpts, 2.305, 2.335, C.mat('f_grille', (0.03, 0.03, 0.035), metal=0.6, rough=0.35), coll))
    for i in range(6):
        z = 0.64 + i * 0.058
        hw = 0.46 - (z - 0.60) / 0.39 * 0.06
        fr.append(C.box(name + '_gbar%d' % i, (0.015, hw * 2 - 0.04, 0.014), (2.34, 0, z), C.mat('f_gbar', (0.12, 0.12, 0.13), metal=0.8, rough=0.3), coll))
    fr.append(C.box(name + '_chbar', (0.035, 0.90, 0.055), (2.35, 0, 0.955), chrome, coll, bevel=0.014))
    for s_ in (-1, 1):
        fr.append(bar(name + '_gside%d' % s_, (2.34, s_ * 0.47, 0.60), (2.34, s_ * 0.41, 0.99), 0.035, chrome, coll, depth=0.03))
    head = {}
    for s in (-1, 1):
        hm = emit_mat('f_head%d' % s, (1.0, 0.97, 0.92), 26.0)
        head[s] = hm
        # swept headlamp wrapping round the corner (dark housing, clear lens, projector + LED DRL strip)
        hl = C.box(name + '_hl%d' % s, (0.10, 0.40, 0.12), (2.31, s * 0.66, 0.955), C.mat('f_hlhouse', (0.04, 0.04, 0.045), metal=0.5, rough=0.3), coll,
                   bevel=0.02, rot=(0, 0, s * math.radians(14)))
        fr.append(hl)
        fr.append(C.box(name + '_lens%d' % s, (0.02, 0.38, 0.10), (2.365, s * 0.66, 0.955), C.mat('f_hlglass', (0.9, 0.92, 0.95), rough=0.03, coat=1, alpha=0.3), coll,
                        bevel=0.008, rot=(0, 0, s * math.radians(14))))
        fr.append(C.cyl(name + '_proj%d' % s, 0.045, 0.04, (2.36, s * 0.58, 0.965), hm, coll, verts=16, rot=(0, math.pi / 2, 0)))
        fr.append(C.cyl(name + '_proj2%d' % s, 0.04, 0.04, (2.345, s * 0.72, 0.965), hm, coll, verts=16, rot=(0, math.pi / 2, 0)))
        fr.append(C.box(name + '_drl%d' % s, (0.02, 0.36, 0.016), (2.36, s * 0.66, 0.905), emit_mat('f_drl', (0.9, 0.95, 1.0), 14.0), coll,
                        rot=(0, 0, s * math.radians(14))))
        fr.append(C.box(name + '_foghouse%d' % s, (0.07, 0.24, 0.13), (2.31, s * 0.68, 0.52), plast, coll, bevel=0.02))
        fr.append(C.box(name + '_fog%d' % s, (0.02, 0.10, 0.05), (2.345, s * 0.68, 0.52), C.mat('f_fogl', (0.9, 0.9, 0.85), rough=0.1), coll))
    fr.append(C.box(name + '_bump', (0.16, 1.82, 0.22), (2.25, 0, 0.50), body_m, coll, bevel=0.06))
    fr.append(prism(name + '_dam', [(-0.50, 0.42), (0.50, 0.42), (0.46, 0.58), (-0.46, 0.58)], 2.30, 2.345, plast, coll))
    fr.append(C.box(name + '_skid', (0.07, 1.0, 0.07), (2.33, 0, 0.40), silver, coll, bevel=0.015))
    fr.append(C.box(name + '_fplate', (0.01, 0.50, 0.11), (2.352, 0, 0.50), C.mat('plate_w', (0.92, 0.92, 0.9), rough=0.4), coll))
    front = merge(fr, name + '_front', coll, cuts=3)
    # ---- rear
    tail = emit_mat('f_tail', (1.0, 0.02, 0.01), 6.0)
    for s in (-1, 1):
        C.box(name + '_tl%d' % s, (0.06, 0.30, 0.14), (-2.37, s * 0.72, 1.05), tail, coll, bevel=0.02, rot=(0, 0, -s * math.radians(20)))
    C.box(name + '_rchrome', (0.02, 1.0, 0.05), (-2.42, 0, 1.05), chrome, coll)
    C.box(name + '_rplate', (0.01, 0.5, 0.11), (-2.42, 0, 0.78), C.mat('plate_w', (0.92, 0.92, 0.9), rough=0.4), coll)
    C.box(name + '_rbump', (0.16, 1.80, 0.20), (-2.33, 0, 0.52), body_m, coll, bevel=0.05)
    C.cyl(name + '_spare', 0.0, 0.0, (0, 0, -5), None, coll) if False else None
    # interior (seen through glass and in POV shots)
    seat = C.mat('f_seat', (0.10, 0.08, 0.065), rough=0.75)
    for sx in (0.05, -0.85):
        for s in (-1, 1):
            C.box(name + '_seat%.1f_%d' % (sx, s), (0.14, 0.52, 0.62), (sx - 0.35, s * 0.42, 1.18), seat, coll, bevel=0.05)
            C.box(name + '_cush%.1f_%d' % (sx, s), (0.5, 0.52, 0.12), (sx - 0.05, s * 0.42, 0.86), seat, coll, bevel=0.04)
    dash = C.box(name + '_dash', (0.5, 1.72, 0.16), (0.72, 0, 0.97), C.mat('f_dash', (0.05, 0.045, 0.04), rough=0.7), coll, bevel=0.06)
    wheels = []
    for ax in (FA, RA):
        for s in (-1, 1):
            wpiv = wheel(name + '_w%.1f_%d' % (ax, s), WR, 0.27, coll, rim_r=0.26, spokes=6, rim_col=(0.7, 0.71, 0.73))
            wpiv.location = (ax, s * 0.80, WR)
            wheels.append(wpiv)
    beams = []
    for s in (-1, 1):
        sp = C.spot(name + '_beam%d' % s, (2.36, s * 0.62, 0.97), (30, s * 0.9, -0.5), 2800, size_deg=46, blend=0.6, color=(1.0, 0.95, 0.85), radius=0.05)
        beams.append(sp)
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    return dict(root=root, body=body, glass=green, front=front, wheels=wheels, beams=beams, paint=body_m, r=WR, head=head, dash=dash)


# ------------------------------------------------------------------ crumple v2
def _tri(x):
    """triangle wave in [-1,1] (sharp creases)"""
    return 1 - 4 * abs((x / (2 * math.pi)) % 1 - 0.5)


def _crush(co, depth, rnd_seed, xf=2.36, zone=1.15):
    u = (co.x - (xf - zone)) / zone
    if u <= 0:
        return co.copy()
    u = min(u, 1.1)
    hz = max(0.0, min(1.0, (co.z - 0.45) / 0.7))           # upper front goes further back (under-ride)
    dx = -depth * (u ** 1.15) * (0.7 + 0.45 * hz)
    fold = _tri(u * math.pi * 6.0 + co.y * 1.5 + co.z * 3) * 0.035 * u      # accordion creases
    dz = fold
    if co.z > 0.98:                                                       # bonnet buckles into a sharp inverted V
        k = max(0.0, 1 - abs(co.y) / 1.0) ** 0.5
        peak = 1 - abs(2 * min(1.0, u * 1.2) - 1)                         # 0 at hinge, 1 mid, 0 at nose
        dz += 0.24 * peak * k + 0.04 * _tri(co.y * 9 + u * 4) * u
    dy = math.copysign(0.08 * u, co.y) * (0.5 + 0.5 * _tri(co.z * 13 + co.x * 5))
    nv = noise.noise_vector(Vector((co.x * 5 + rnd_seed, co.y * 5, co.z * 5))) * 0.035 * u
    return Vector((co.x + dx + nv.x, co.y + dy + nv.y, co.z + dz + nv.z))


def crumple2(car, f_impact, frames=4, depth=0.62, seed=3):
    """shape key 'crash' on body + merged front + glass (A-pillar area), keyed with an inertial ease-out."""
    sks = []
    for ob in (car['body'], car['front'], car['glass']):
        if not ob.data.shape_keys:
            ob.shape_key_add(name='Basis')
        sk = ob.shape_key_add(name='crash')
        mw = ob.matrix_basis  # objects are parented to root with identity local, coords are car-local
        for i, v in enumerate(ob.data.vertices):
            co = v.co
            sk.data[i].co = _crush(co, depth * (0.5 if ob is car['glass'] else 1.0), seed)
        sk.value = 0.0; sk.keyframe_insert('value', frame=f_impact)
        for j, val in enumerate((0.55, 0.85, 0.97, 1.0)[:frames]):
            sk.value = val; sk.keyframe_insert('value', frame=f_impact + 1 + j)
        sks.append(sk)
    return sks


def crumple2_static(car, depth=0.62, seed=3):
    """already-crashed car (aftermath shots)"""
    for sk in crumple2(car, -10, 4, depth, seed):
        pass


# ------------------------------------------------------------------ fog
def fog_world(world, density=0.02, color=(0.62, 0.64, 0.66), anis=0.35):
    nt = world.node_tree; nd, ln = nt.nodes, nt.links
    out = [n for n in nd if n.type == 'OUTPUT_WORLD'][0]
    vs = nd.new('ShaderNodeVolumeScatter')
    vs.inputs['Color'].default_value = tuple(color) + (1,)
    vs.inputs['Density'].default_value = density
    vs.inputs['Anisotropy'].default_value = anis
    ln.new(vs.outputs['Volume'], out.inputs['Volume'])
    bpy.context.scene.cycles.volume_bounces = 1
    return vs


def fog_box(name, coll, center, size, density=0.03, color=(0.62, 0.64, 0.66), anis=0.3, height_fall=True):
    """localized fog volume (cheaper than a world volume, and can thin with height)"""
    o = C.box(name, size, center, None, coll)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    nd.remove(nd['Principled BSDF'])
    vs = nd.new('ShaderNodeVolumeScatter')
    vs.inputs['Color'].default_value = tuple(color) + (1,)
    vs.inputs['Anisotropy'].default_value = anis
    if height_fall:
        tc = nd.new('ShaderNodeTexCoord'); sep = nd.new('ShaderNodeSeparateXYZ')
        ln.new(tc.outputs['Generated'], sep.inputs['Vector'])
        nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 2
        ln.new(tc.outputs['Object'], nz.inputs['Vector'])
        mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 1.0
        mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.25
        ln.new(sep.outputs['Z'], mr.inputs[0])
        mm = nd.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
        ln.new(mr.outputs[0], mm.inputs[0])
        m2 = nd.new('ShaderNodeMapRange'); m2.inputs[3].default_value = 0.6; m2.inputs[4].default_value = 1.4
        ln.new(nz.outputs['Fac'], m2.inputs[0]); ln.new(m2.outputs[0], mm.inputs[1])
        m3 = nd.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = density
        ln.new(mm.outputs[0], m3.inputs[0]); ln.new(m3.outputs[0], vs.inputs['Density'])
    else:
        vs.inputs['Density'].default_value = density
    ln.new(vs.outputs['Volume'], nd['Material Output'].inputs['Volume'])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------ toll plaza
def toll_plaza(coll, x=0.0, name='SAKADDI TOLL PLAZA', lanes_left=4, lanes_right=4):
    """Generic Indian NH toll plaza: wide canopy on columns, lit fascia sign, booths on islands, lane signals, booms.
    Road runs along +x; our carriageway y>-4 (left-hand traffic, median at y -3.95..-6.35)."""
    conc = C.mat('tp_conc', (0.62, 0.62, 0.6), rough=0.8)
    steel = C.mat('tp_steel', (0.55, 0.57, 0.6), metal=0.7, rough=0.35)
    fascia = C.mat('tp_fascia', (0.06, 0.20, 0.45), rough=0.4)
    white = C.mat('tp_white', (0.85, 0.86, 0.86), rough=0.5)
    yb = C.mat('tp_stripe', (0.95, 0.75, 0.05), rough=0.5)
    blk = C.mat('tp_blk', (0.03, 0.03, 0.03), rough=0.6)
    glass = C.mat('tp_glass', (0.6, 0.7, 0.75), rough=0.05, transmission=0.6, alpha=0.5)
    y0, y1 = -24.0, 12.3
    W = y1 - y0
    if 'asphalt' in bpy.data.materials:
        C.box('tp_slab', (90.0, W + 4, 0.02), (x, (y0 + y1) / 2, 0.0), bpy.data.materials['asphalt'], coll)
    # canopy slab + underside LED panels
    C.box('tp_roof', (12.0, W, 0.7), (x, (y0 + y1) / 2, 7.4), white, coll, bevel=0.05)
    led = emit_mat('tp_led', (1.0, 0.98, 0.95), 2.2)
    for i in range(10):
        for j in range(3):
            C.box('tp_led%d_%d' % (i, j), (1.6, 0.5, 0.02), (x - 3.5 + j * 3.5, y0 + 2 + i * (W - 4) / 9, 7.04), led, coll)
    for i in range(6):
        C.area('tp_light%d' % i, (x, y0 + 3 + i * (W - 6) / 5, 6.9), 6.0, 260, color=(1.0, 0.97, 0.92), size_y=2.0, rot=(math.pi, 0, 0))
    # fascia band facing approaching traffic (-x side) with sign text
    for side in (-1, 1):
        C.box('tp_fascia%d' % side, (0.25, W, 1.5), (x + side * 6.1, (y0 + y1) / 2, 7.4), fascia, coll)
    sign_m = emit_mat('tp_sign', (1.0, 1.0, 1.0), 4.0)
    t = C.text3d('tp_sign_txt', name, (x - 6.25, (y0 + y1) / 2 + 6, 7.42), size=0.85, m=sign_m, coll=coll,
                 rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.02, font='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf')
    t2 = C.text3d('tp_sign_txt2', 'BHOJPUR  •  BIHAR', (x - 6.25, (y0 + y1) / 2 - 9.5, 7.42), size=0.55, m=emit_mat('tp_sign2', (1.0, 0.85, 0.1), 5.0),
                  coll=coll, rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.02)
    # islands + booths between lanes (lane width 3.5)
    lane_w = 3.4
    ys = [y1 - 1.2 - k * lane_w for k in range(int(W / lane_w))]
    for k, yy in enumerate(ys):
        if -6.6 < yy < -3.6:        # median line
            continue
        C.box('tp_isl%d' % k, (14.0, 0.9, 0.22), (x, yy, 0.11), conc, coll)
        for q in range(7):
            C.box('tp_isls%d_%d' % (k, q), (0.9, 0.92, 0.23), (x - 6.5 + q * 2.0, yy, 0.115), yb if q % 2 else blk, coll)
        C.box('tp_booth%d' % k, (2.0, 0.8, 2.4), (x + 1.0, yy, 1.42), white, coll, bevel=0.03)
        C.box('tp_boothwin%d' % k, (1.4, 0.82, 0.9), (x + 1.0, yy, 1.9), C.mat('tp_win', (0.9, 0.85, 0.6), emit=(1.0, 0.85, 0.55), emit_strength=1.2), coll)
        C.box('tp_boothroof%d' % k, (2.3, 1.0, 0.12), (x + 1.0, yy, 2.68), fascia, coll)
        C.box('tp_col%d' % k, (0.5, 0.5, 7.0), (x - 3.5, yy, 3.6), steel, coll)
        C.box('tp_col2_%d' % k, (0.5, 0.5, 7.0), (x + 3.5, yy, 3.6), steel, coll)
        # lane signal (green arrow) on the canopy edge
        sig = emit_mat('tp_sig_g', (0.1, 1.0, 0.3), 12.0) if k % 3 else emit_mat('tp_sig_r', (1.0, 0.1, 0.05), 12.0)
        C.box('tp_sig%d' % k, (0.06, 0.5, 0.5), (x - 6.3, yy - lane_w / 2, 6.3), sig, coll)
        # boom barrier (raised)
        if False: C.box('tp_boom%d' % k, (0.08, 2.8, 0.08), (x + 2.4, yy - 1.4, 1.1), C.mat('tp_boomm', (0.95, 0.1, 0.05), rough=0.4), coll,
                    rot=(math.radians(80), 0, 0))
    # speed humps / rumble before the plaza
    for q in range(4):
        C.box('tp_rumble%d' % q, (0.25, W, 0.025), (x - 30 - q * 1.2, (y0 + y1) / 2, 0.012), yb, coll)
    return dict(sign=t)


# ------------------------------------------------------------------ raised divider (median kerb) people can sit on
def divider(coll, x0, x1, y=-3.95, h=0.42, w=0.35):
    conc = C.mat('div_conc', (0.55, 0.55, 0.52), rough=0.85)
    yel = C.mat('div_yel', (0.95, 0.78, 0.08), rough=0.6)
    blk = C.mat('div_blk', (0.04, 0.04, 0.04), rough=0.7)
    L = x1 - x0
    C.box('divider', (L, w, h), ((x0 + x1) / 2, y - w / 2, h / 2), conc, coll, bevel=0.02)
    n = int(L / 1.0)
    for i in range(n):
        C.box('div_paint%d' % i, (1.0, 0.012, h * 0.9), (x0 + 0.5 + i, y + 0.006, h / 2), yel if i % 2 else blk, coll)


# ------------------------------------------------------------------ airbag
def airbag(name, coll, loc, r=0.30, f_pop=1, axis=(-1, 0, 0), flat=0.55):
    m = C.mat('airbag_m', (0.92, 0.92, 0.9), rough=0.8, sheen=0.3)
    o = C.sphere(name, r, loc, m, coll, seg=24, rings=16, scale=(flat, 1, 0.9))
    d = o.modifiers.new('d', 'DISPLACE')
    tx = bpy.data.textures.new(name + '_t', 'CLOUDS'); tx.noise_scale = 0.12
    d.texture = tx; d.strength = 0.03
    o.scale = (0.02, 0.02, 0.02); o.keyframe_insert('scale', frame=f_pop)
    o.scale = (flat * 1.1, 1.08, 0.98); o.keyframe_insert('scale', frame=f_pop + 2)
    o.scale = (flat, 1.0, 0.9); o.keyframe_insert('scale', frame=f_pop + 4)
    o.scale = (flat * 0.8, 0.9, 0.8); o.keyframe_insert('scale', frame=f_pop + 30)
    return o


# ------------------------------------------------------------------ spider-crack windscreen overlay (procedural PNG)
def crack_png(path, seed=4, size=1024, cx=0.38, cy=0.45):
    from PIL import Image, ImageDraw, ImageFilter
    if os.path.exists(path):
        return path
    rnd = random.Random(seed)
    im = Image.new('L', (size, size), 0); d = ImageDraw.Draw(im)
    c = (cx * size, cy * size)
    rays = []
    for i in range(26):
        a = i / 26 * 2 * math.pi + rnd.uniform(-0.1, 0.1)
        pts = [c]; r = 0; aa = a
        while r < size * rnd.uniform(0.35, 0.9):
            r += rnd.uniform(10, 40); aa += rnd.uniform(-0.12, 0.12)
            pts.append((c[0] + r * math.cos(aa), c[1] + r * math.sin(aa)))
        rays.append(pts)
        d.line(pts, fill=255, width=rnd.choice((2, 2, 3)))
    # concentric rings connecting rays
    for ring in range(1, 9):
        rr = ring * rnd.uniform(18, 30) * (1 + ring * 0.25)
        prev = None
        for pts in rays:
            k = min(len(pts) - 1, max(1, int(rr / 25)))
            p = pts[k]
            if prev and rnd.random() < 0.85:
                d.line([prev, p], fill=200, width=2)
            prev = p
    # pulverized centre
    for i in range(300):
        rr = rnd.uniform(0, 40); aa = rnd.uniform(0, 6.283)
        p = (c[0] + rr * math.cos(aa), c[1] + rr * math.sin(aa))
        d.line([p, (p[0] + rnd.uniform(-9, 9), p[1] + rnd.uniform(-9, 9))], fill=255, width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(path)
    return path


def crack_mat(name, png, f_on=None, cx=0.38, cy=0.45, spread_frames=6, strength=1.0):
    """white crack lines (alpha) that spread radially from the impact point starting at f_on"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.9, 0.92, 0.95, 1)
    p.inputs['Roughness'].default_value = 0.25
    p.inputs['Emission Color'].default_value = (0.8, 0.85, 0.9, 1)
    p.inputs['Emission Strength'].default_value = 0.08
    tc = nd.new('ShaderNodeTexCoord')
    im = nd.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png, check_existing=True)
    im.image.colorspace_settings.name = 'Non-Color'
    ln.new(tc.outputs['UV'], im.inputs['Vector'])
    a = im.outputs['Color']
    if f_on is not None:
        # radial reveal: dist(uv, c) < r(t)
        sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['UV'], sep.inputs['Vector'])
        dx = nd.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = cx; ln.new(sep.outputs['X'], dx.inputs[0])
        dy = nd.new('ShaderNodeMath'); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = cy; ln.new(sep.outputs['Y'], dy.inputs[0])
        vl = nd.new('ShaderNodeCombineXYZ'); ln.new(dx.outputs[0], vl.inputs[0]); ln.new(dy.outputs[0], vl.inputs[1])
        ln_ = nd.new('ShaderNodeVectorMath'); ln_.operation = 'LENGTH'; ln.new(vl.outputs[0], ln_.inputs[0])
        cmp = nd.new('ShaderNodeMath'); cmp.operation = 'LESS_THAN'
        ln.new(ln_.outputs['Value'], cmp.inputs[0])
        cmp.inputs[1].default_value = 0.0; cmp.inputs[1].keyframe_insert('default_value', frame=f_on)
        cmp.inputs[1].default_value = 1.2; cmp.inputs[1].keyframe_insert('default_value', frame=f_on + spread_frames)
        mul = nd.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
        ln.new(im.outputs['Color'], mul.inputs[0]); ln.new(cmp.outputs[0], mul.inputs[1])
        a = mul.outputs[0]
    mul2 = nd.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = strength
    ln.new(a, mul2.inputs[0]); ln.new(mul2.outputs[0], p.inputs['Alpha'])
    return m


def windscreen_overlay(car, coll, m, name='ws_crack'):
    """quad lying on the windscreen (car-local), UV 0..1, parented to the car root"""
    # windscreen runs from (0.92, z1.14) up to (0.0, z1.84); half width ~0.80 bottom, ~0.74 top
    bm = bmesh.new()
    p = [(0.905, -0.80, 1.155), (0.905, 0.80, 1.155), (0.03, 0.73, 1.815), (0.03, -0.73, 1.815)]
    vs = [bm.verts.new(Vector(q) + Vector((0.012, 0, 0.012))) for q in p]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for lp, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = (u, v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll); o.data.materials.append(m)
    o.parent = car['root']
    return o


# ------------------------------------------------------------------ small debris: irregular glass + plastic chips + sparks
def chip_obj(name, coll, m, size=0.012, seed=1):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=size)
    for v in bm.verts:
        v.co = Vector((v.co.x * rnd.uniform(0.6, 1.4), v.co.y * rnd.uniform(0.6, 1.4), v.co.z * 0.25))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll); o.data.materials.append(m)
    o.location = (0, 0, -50)
    return o


def spark_obj(name, coll):
    m = emit_mat('spark_m', (1.0, 0.55, 0.15), 60.0)
    o = C.cyl(name, 0.0035, 0.05, (0, 0, -50), m, coll, verts=4, rot=(0, math.pi / 2, 0))
    return o


def steam_grey(name, coll, loc, size=(1.4, 1.6, 2.2), density=1.1, speed=0.5):
    """steam() with a neutral grey-white tint and a faint self-glow so coloured lamps don't turn it pink"""
    o = steam(name, coll, loc, size, density, speed)
    m = o.data.materials[0]
    vol = [n for n in m.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME'][0]
    vol.inputs['Color'].default_value = (0.85, 0.86, 0.88, 1)
    vol.inputs['Emission Color'].default_value = (0.7, 0.72, 0.75, 1)
    # emission follows density (linked via same density socket)
    dens_link = [l for l in m.node_tree.links if l.to_socket == vol.inputs['Density']][0]
    mm = m.node_tree.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.02
    m.node_tree.links.new(dens_link.from_socket, mm.inputs[0])
    m.node_tree.links.new(mm.outputs[0], vol.inputs['Emission Strength'])
    return o
