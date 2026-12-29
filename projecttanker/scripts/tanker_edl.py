FPS = 30
NSRC = dict(T1B=75, T1=120, T2=105, T4=170, T6A=50, T6B=50, T6C=50, T7=140, T10=160, T11=100)
# (name, t0, t1, src, src_f0, mode[, fixed_speed])   planned timing (retime to VO when it arrives)
# modes: fit (play, slow to FLOOR), freeze (hold src_f0), hold (play 1:1 then hold), map1/map2 (2D top-down), card (2D over src frame)
EDL = [('T1', 0.0, 1.70, 'T1', 1, 'fit'), ('T1B', 1.70, 3.35, 'T1B', 1, 'fit'), ('T2', 3.35, 6.0, 'T2', 1, 'fit'), ('FRZ', 6.0, 8.9, 'T2', 105, 'freeze'),
       ('T4', 8.9, 22.5, 'T4', 1, 'fit', 0.42), ('MAP1', 22.5, 26.85, 'T4', 170, 'map1'),
       ('T6A', 26.85, 28.3, 'T6A', 1, 'fit'), ('T6B', 28.3, 30.0, 'T6B', 1, 'fit'), ('T6C', 30.0, 31.34, 'T6C', 1, 'fit'),
       ('T7', 31.34, 37.2, 'T7', 1, 'fit'), ('MAP2', 37.2, 42.0, 'T7', 140, 'map2'),
       ('SAD', 42.0, 47.6, 'T7', 96, 'fit', 0.27), ('BHW', 47.6, 54.4, 'T7', 140, 'card'),
       ('T10', 54.4, 66.0, 'T10', 1, 'fit', 0.5), ('T11', 66.0, 73.2, 'T11', 1, 'hold')]
# retimed to user VO audio/vo/tanker_vo.mp3 (73.17 s); FOOOSH frame 30 of T7 lands on the shout at 32.56 s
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


def t_of(shot, f=1):
    c = [e for e in EDL if (e[0] == shot or e[0].startswith(shot + '_')) and e[4] <= f]
    e = c[-1] if c else _e(shot)
    return e[1] + (f - e[4]) / FPS / speed(e[0])
