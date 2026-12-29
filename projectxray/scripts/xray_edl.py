"""Edit decision list for the XRAY reel (planned timing; retimed to the VO when it arrives)."""
import os as _os
FPS = 30
NSRC = dict(X1=40, X2=35, X3=41, X4=32, X5=37, X6=32, X7=75, X8=105, X9=65, X10=60, X11=75, X12=60, X13=80,
            X14=60, X15=52, X17=150, X19=60, X20=75, X21=82, X22=75)      # rendered frame counts (see RNG in xray_shots)
# (name, t0, t1, src, src_f0, mode[, fixed_speed]); modes: fit (play, never slower than FLOOR), card (dark blurred bg)
EDL = [('X1', 0.00, 1.30, 'X1', 1, 'fit'), ('X2', 1.30, 2.40, 'X2', 1, 'fit', 1.0), ('X3', 2.40, 3.70, 'X3', 1, 'fit'),
       ('X4', 3.70, 4.70, 'X4', 1, 'fit'), ('X19', 4.70, 6.90, 'X19', 1, 'fit'),
       ('X5', 6.90, 8.10, 'X5', 1, 'fit'), ('X6', 8.10, 9.10, 'X6', 1, 'fit'), ('X7', 9.10, 10.10, 'X7', 1, 'fit', 1.0),
       ('X8', 10.10, 13.50, 'X8', 1, 'fit'), ('X9', 13.50, 15.60, 'X9', 1, 'fit'), ('X10', 15.60, 18.50, 'X10', 1, 'fit'),
       ('X11', 18.50, 21.00, 'X11', 1, 'fit'), ('X12', 21.00, 23.60, 'X12', 1, 'fit'), ('X13', 23.60, 26.30, 'X13', 1, 'fit'),
       ('X7B', 26.30, 28.70, 'X7', 31, 'fit'), ('X15', 28.70, 30.40, 'X15', 1, 'fit'), ('X17', 30.40, 35.40, 'X17', 1, 'fit'),
       ('X14', 35.40, 37.40, 'X14', 1, 'fit'), ('GRID', 37.40, 40.60, 'X8', 1, 'card'),
       ('X20', 40.60, 43.10, 'X20', 1, 'fit'), ('X21', 43.10, 45.80, 'X21', 1, 'fit'), ('X22', 45.80, 48.30, 'X22', 1, 'fit'),
       ('END', 48.30, 51.00, 'X8', 1, 'card')]
VO = bool(_os.environ.get('XRAY_VO'))
try:
    from xray_vo_map import warp as _warp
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
    if e[5] != 'fit':
        return 1.0
    if len(e) > 6:
        return e[6]
    return max(FLOOR, min(1.0, (NSRC[e[3]] - e[4] + 1) / ((e[2] - e[1]) * FPS)))


ST = {e[0]: e[1] for e in EDL}
EN = {e[0]: e[2] for e in EDL}


def t_of(shot, f=1):
    e = _e(shot)
    return e[1] + (f - e[4]) / FPS / speed(e[0])
