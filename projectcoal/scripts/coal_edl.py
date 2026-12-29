FPS = 30
NSRC = dict(K1A=75, K1B=100, K2=80, K3=210, K4=200, K5=150, K6A=80, K6B=70, K7=200, K8=150, K9A=45, K9B=96,
            K10A=90, K10B=90, K10C=75, K11A=130, K11B=110, K12=240)
# (name, t0, t1, src, src_f0, mode[, fixed_speed])   planned timing from the doc script (retime to VO when it arrives)
# modes: fit (play, slow to FLOOR), hold (play 1:1 then hold), freeze, map (2D India map), white (flash -> black silence)
EDL = [('K1A', 0.0, 2.5, 'K1A', 1, 'fit'), ('K1B', 2.5, 6.0, 'K1B', 1, 'fit'),
       ('MAP', 6.0, 8.4, 'K2', 1, 'map'), ('K2', 8.4, 11.0, 'K2', 1, 'fit'),
       ('K3', 11.0, 19.0, 'K3', 18, 'fit'),
       ('K4', 19.0, 26.0, 'K4', 1, 'fit'),
       ('K5', 26.0, 31.0, 'K5', 1, 'fit'),
       ('K6A', 31.0, 33.7, 'K6A', 1, 'fit'), ('K6B', 33.7, 36.0, 'K6B', 1, 'fit'),
       ('K7', 36.0, 43.0, 'K7', 1, 'fit'),
       ('K8', 43.0, 48.0, 'K8', 1, 'fit'),
       ('K9A', 48.0, 49.5, 'K9A', 1, 'fit'), ('K9B', 49.5, 52.6, 'K9B', 1, 'fit', 1.0), ('WHT', 52.6, 53.4, 'K9B', 93, 'white'),
       ('K10A', 53.4, 56.2, 'K10A', 1, 'fit'), ('K10B', 56.2, 58.6, 'K10B', 1, 'fit'), ('K10C', 58.6, 61.0, 'K10C', 12, 'fit'),
       ('K11A', 61.0, 65.4, 'K11A', 1, 'fit'), ('K11B', 65.4, 69.0, 'K11B', 1, 'fit'),
       ('K12', 69.0, 78.0, 'K12', 1, 'fit')]
import os as _os
VO = bool(_os.environ.get('COAL_VO'))      # COAL_VO=1 -> every time moves onto the voiceover timeline (vo_map.py)
from vo_map import warp as _warp
def W(t):
    return _warp(t) if VO else t
if VO:
    EDL = [(e[0], round(_warp(e[1]), 3), round(_warp(e[2]), 3)) + tuple(e[3:]) for e in EDL]
TOTAL_S = EDL[-1][2]
FLOOR = 0.6


def _e(name):
    return [x for x in EDL if x[0] == name][0]


def speed(name):
    e = _e(name)
    if e[5] not in ('fit',):
        return 1.0
    if len(e) > 6:
        return e[6]
    return max(FLOOR, min(1.0, (NSRC[e[3]] - e[4] + 1) / ((e[2] - e[1]) * FPS)))


ST = {e[0]: e[1] for e in EDL}
EN = {e[0]: e[2] for e in EDL}


def t_of(shot, f=1):
    e = _e(shot)
    return e[1] + (f - e[4]) / FPS / speed(e[0])
