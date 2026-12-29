"""Small hand props."""
import bpy, math
from . import common as C, sets as S


def phone(name='phone', screen='phone_lock.jpg', coll=None):
    body = C.box(name, (0.072, 0.008, 0.150), (0, 0, 0), C.mat('phone_body', (0.08, 0.09, 0.11), rough=0.25, metal=0.6), coll, bevel=0.006)
    scr = C.plane(name + '_scr', 0.066, 0.142, (0, -0.0045, 0), S.img(name + '_scrm', screen, rough=0.1, emit=1.2), coll, rot=(math.pi / 2, 0, 0))
    scr.parent = body
    return body, scr


def card(coll=None):
    return C.box('card', (0.054, 0.002, 0.086), (0, 0, 0), C.mat('card_blue', (0.1, 0.25, 0.6), rough=0.3, coat=0.5), coll, bevel=0.002)


def stone(coll=None):
    o = C.sphere('stone', 0.035, (0, 0, 0), C.mat('stone', (0.45, 0.42, 0.38), rough=0.9, bump=0.8, bump_scale=60, noise_var=0.5), coll,
                 scale=(1.0, 0.8, 0.7), seg=12, rings=8)
    md = o.modifiers.new('d', 'DISPLACE')
    t = bpy.data.textures.new('stonetex', 'VORONOI'); t.noise_scale = 0.03
    md.texture = t; md.strength = 0.01
    return o
