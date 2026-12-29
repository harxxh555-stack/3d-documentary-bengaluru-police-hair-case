"""Edit decision list for the last-coach X reel (planned timing; retimed to the VO when it arrives)."""
import os as _os
FPS = 30
NSRC = dict(T1=76, T2=54, T3=66, T4=84, T5=60, T6=84, T7=66, T8=96, T9=66, T10=84)
_L = [('T1', 2.5), ('T2', 1.7), ('T3', 2.1), ('T4', 2.7), ('T5', 1.9), ('T6', 2.7), ('T7', 2.1), ('T9', 2.1), ('T8', 3.1), ('T10', 2.7)]
EDL = []; _t = 0.0
for _n, _d in _L:
    EDL.append((_n, round(_t, 3), round(_t + _d, 3), _n, 1, 'fit')); _t += _d
VO = bool(_os.environ.get('TRAIN_VO'))
try:
    from train_vo_map import warp as _warp
except Exception:
    _warp = lambda t: t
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
    return max(FLOOR, min(1.0, (NSRC[e[3]] - e[4] + 1) / ((e[2] - e[1]) * FPS)))
ST = {e[0]: e[1] for e in EDL}
EN = {e[0]: e[2] for e in EDL}
def t_of(shot, f=1):
    e = _e(shot)
    return e[1] + (f - e[4]) / FPS / speed(e[0])
SNAP = t_of('T5', 26); SEEN = t_of('T4', 42); GONE = t_of('T7', 34); SHOCK = t_of('T9', 11)
