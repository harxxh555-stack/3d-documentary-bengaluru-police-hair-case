FPS = 30
NSRC = dict(L1=80, L2=56, L3=50, L5=220, L6=136, L7=196, L8=76, L9=105, L10=105, L10B=90, L11=105, L12=200, L13=195)
# (name, t0, t1, src, src_f0, mode[, fixed_speed])   timed to user VO (71.7 s, 33 phrases)
EDL = [('L1', 0.0, 4.15, 'L1', 1, 'fit'), ('L2', 4.15, 5.75, 'L2', 1, 'fit'), ('L3', 5.75, 7.6, 'L3', 1, 'fit'),
       ('FRZ', 7.6, 10.45, 'L3', 50, 'freeze'), ('TZ', 10.45, 13.75, 'L10', 18, 'fit', 0.85),
       ('L5', 13.75, 25.6, 'L5', 1, 'fit'), ('L6', 25.6, 31.0, 'L6', 1, 'fit'),
       ('L7', 31.0, 37.53, 'L7', 1, 'fit'), ('L8', 37.53, 41.6, 'L8', 1, 'fit'), ('L9', 41.6, 45.5, 'L9', 1, 'fit'),
       ('L10', 45.5, 49.1, 'L10', 1, 'fit'), ('L10B', 49.1, 52.0, 'L10B', 1, 'fit'), ('L11', 52.0, 55.5, 'L11', 1, 'fit'),
       ('L12', 55.5, 62.3, 'L12', 1, 'fit', 0.5), ('L12_2', 62.3, 64.6, 'L12', 103, 'fit', 1.0),
       ('L13', 64.6, 72.6, 'L13', 1, 'hold')]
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


def t_of(shot, f=1):
    c = [e for e in EDL if (e[0] == shot or e[0].startswith(shot + '_')) and e[4] <= f]
    e = c[-1] if c else _e(shot)
    return e[1] + (f - e[4]) / FPS / speed(e[0])
