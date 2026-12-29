"""Edit decision list for the XRAY reel (planned timing; retimed to the VO when it arrives)."""
import os as _os
FPS = 30
NSRC = dict(X1=40, X2=35, X3=41, X4=32, X5=37, X6=32, X7=75, X8=105, X9=65, X10=60, X11=75, X12=60, X13=80,
            X14=60, X15=52, X17=150, X19=60, X20=75, X21=82, X22=75)      # rendered frame counts (see RNG in xray_shots)
EDL = [('X1', 0.00, 1.10, 'X1', 1, 'fit'), ('X2', 1.10, 1.95, 'X2', 1, 'fit', 1.0), ('X3', 1.95, 3.00, 'X3', 1, 'fit'),
       ('X19', 3.00, 4.80, 'X19', 1, 'fit'), ('X8', 4.80, 8.00, 'X8', 1, 'fit'), ('X9', 8.00, 10.10, 'X9', 1, 'fit'),
       ('X10', 10.10, 12.50, 'X10', 1, 'fit'), ('X11', 12.50, 13.60, 'X11', 22, 'fit'), ('X12', 13.60, 15.00, 'X12', 12, 'fit'),
       ('X13', 15.00, 17.00, 'X13', 18, 'fit'), ('X15', 17.00, 18.30, 'X15', 1, 'fit'), ('X17', 18.30, 22.30, 'X17', 1, 'fit'),
       ('X14', 22.30, 24.10, 'X14', 1, 'fit'), ('X21', 24.10, 26.20, 'X21', 20, 'fit'), ('X22', 26.20, 28.00, 'X22', 1, 'fit')]
VO = bool(_os.environ.get('XRAY_VO'))
try:
    from short_vo_map import warp as _warp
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
